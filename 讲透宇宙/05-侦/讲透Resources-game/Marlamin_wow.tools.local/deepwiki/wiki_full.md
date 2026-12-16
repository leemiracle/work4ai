# Page: Overview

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

# Page: What is wow.tools.local

# What is wow.tools.local

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This document explains the purpose, scope, and core functionality of wow.tools.local (WTL), a local World of Warcraft data exploration tool. For detailed installation instructions, see [Installation and Setup](#2.1). For API documentation, see [API Reference](#4). For frontend usage, see [Frontend Components](#5).

## Purpose and Overview

wow.tools.local is a standalone, locally-hosted web application that provides comprehensive access to World of Warcraft game data without requiring an internet connection after initial setup. It serves as a local alternative to the online WoW.tools website, offering file browsing, database exploration, 3D model viewing, and advanced data analysis capabilities directly from WoW installation files.

The application is designed for WoW developers, modders, researchers, and data miners who need reliable, fast access to game assets and databases without depending on external services or internet connectivity.

**Core Features Overview:**
```mermaid
graph TB
    subgraph "Data Sources"
        WoWInstall["WoW Installation Files<br/>(CASC Archives)"]
        WoWDBDefs["WoWDBDefs Repository<br/>(Database Definitions)"]
        Listfile["wow-listfile Repository<br/>(File Name Mappings)"]
        TACTKeys["TACTKeys Repository<br/>(Encryption Keys)"]
    end
    
    subgraph "WTL Core Features"
        FileBrowser["File Browser<br/>(Search, Download, Preview)"]
        DBCBrowser["Database Browser<br/>(DBC/DB2 Tables, Hotfixes)"]
        ModelViewer["3D Model Viewer<br/>(M2, WMO, ADT Files)"]
        BuildManager["Build Management<br/>(Version Comparison, Diffs)"]
        FileHistory["File History Tracking<br/>(Version Changes)"]
        FileLinking["Asset Relationship Discovery<br/>(Texture->Model Links)"]
        AutoNaming["Automatic File Naming<br/>(Unknown File Analysis)"]
    end
    
    WoWInstall --> FileBrowser
    WoWInstall --> DBCBrowser
    WoWInstall --> ModelViewer
    WoWDBDefs --> DBCBrowser
    Listfile --> FileBrowser
    TACTKeys --> FileBrowser
    
    FileBrowser --> BuildManager
    FileBrowser --> FileHistory
    FileBrowser --> FileLinking
    FileBrowser --> AutoNaming
```

Sources: [README.md:1-95]()

## Key Capabilities

### File System Access
WTL provides comprehensive access to WoW's CASC (Content Addressable Storage Container) file system, enabling users to browse, search, download, and analyze any file within WoW installations. The system supports both local installations and online streaming from Blizzard's CDN servers.

### Database Exploration
The application offers full browsing capabilities for WoW's database files (DBC/DB2 format), including schema-aware table viewing, data export, hotfix application, and build-to-build comparison. Database definitions are automatically synchronized from the WoWDBDefs repository.

### 3D Visualization
Built-in 3D model viewer supports WoW's native formats including M2 (creatures, items), WMO (buildings), and ADT (terrain) files, powered by WebWowViewerCpp technology.

### Advanced Analysis Features

| Feature | Description | Storage |
|---------|-------------|---------|
| File History | Tracks when files were added, modified, or removed across builds | WTL.db SQLite database |
| File Linking | Discovers relationships between assets (textures used by models, etc.) | WTL.db SQLite database |
| Auto Naming | Analyzes unknown files to determine content type and suggest names | Memory + disk cache |
| Build Diffing | Compares file changes between different WoW versions | Manifest comparison |
| Hotfix Tracking | Monitors and displays server-side database patches | DBCache files |

Sources: [README.md:40-83]()

## Architecture and Core Components

### Application Structure
```mermaid
graph LR
    subgraph "Entry Point"
        ProgramCs["Program.cs<br/>(Application Entry)"]
        SettingsManager["SettingsManager<br/>(Configuration)"]
    end
    
    subgraph "Core Services"
        CASCService["CASC Service<br/>(Primary Data Access)"]
        DBCManager["DBC Manager<br/>(Database Files)"]
        WTLKeyService["WTL Key Service<br/>(Encryption Handling)"]
        HotfixManager["Hotfix Manager<br/>(Game Patches)"]
    end
    
    subgraph "Processing Systems"
        NamingService["Naming Service<br/>(File Analysis)"]
        FileLinker["File Linker<br/>(Asset Relationships)"]
        SQLiteDatabase["SQLite Database<br/>(WTL.db)"]
    end
    
    subgraph "Web Layer"
        CASCController["CASC Controller<br/>(/casc/*)"]
        ListfileController["Listfile Controller<br/>(/listfile/*)"]
        DBCControllers["DBC Controllers<br/>(/dbc/*)"]
        NamingController["Naming Controller<br/>(/naming/*)"]
        ModelController["Model Controller<br/>(/model/*)"]
    end
    
    subgraph "Frontend"
        IndexHtml["index.html<br/>(File Browser)"]
        ModelViewerHtml["mv/index.html<br/>(3D Viewer)"]
        DBCBrowserHtml["dbc/index.html<br/>(Database Browser)"]
        BuildsHtml["builds/index.html<br/>(Build Management)"]
    end
    
    ProgramCs --> SettingsManager
    SettingsManager --> CASCService
    CASCService --> DBCManager
    CASCService --> WTLKeyService
    DBCManager --> HotfixManager
    
    CASCService --> NamingService
    CASCService --> FileLinker
    NamingService --> SQLiteDatabase
    FileLinker --> SQLiteDatabase
    
    CASCService --> CASCController
    DBCManager --> DBCControllers
    NamingService --> NamingController
    FileLinker --> ModelController
    SQLiteDatabase --> ListfileController
    
    CASCController --> IndexHtml
    DBCControllers --> DBCBrowserHtml
    ModelController --> ModelViewerHtml
    CASCController --> BuildsHtml
    ListfileController --> IndexHtml
```

Sources: [README.md:1-95]()

### Data Access Modes

WTL operates in two primary modes:

**Local Mode:** Directly accesses WoW installation files through CASCLib, providing fastest performance and full offline capability after initial dependency downloads.

**Online Mode:** Streams files from Blizzard's CDN using TACTSharp when no local installation is available, enabling access to any WoW build without local storage requirements.

```mermaid
flowchart TD
    subgraph "Configuration"
        ConfigJson["config.json<br/>(wowFolder setting)"]
    end
    
    subgraph "Data Access Decision"
        InitCheck{"Local WoW<br/>Installation?"}
    end
    
    subgraph "Local Mode"
        CASCLib["CASCLib<br/>(Direct File Access)"]
        LocalFiles["Local CASC Files<br/>(Installation Directory)"]
    end
    
    subgraph "Online Mode" 
        TACTSharp["TACTSharp<br/>(CDN Streaming)"]
        BlizzardCDN["Blizzard CDN<br/>(Remote Files)"]
    end
    
    subgraph "Common Services"
        CASCService["CASC Service<br/>(Unified Interface)"]
        WebAPI["Web API Layer<br/>(REST Endpoints)"]
    end
    
    ConfigJson --> InitCheck
    InitCheck -->|"wowFolder set"| CASCLib
    InitCheck -->|"wowFolder empty"| TACTSharp
    
    CASCLib --> LocalFiles
    TACTSharp --> BlizzardCDN
    
    CASCLib --> CASCService
    TACTSharp --> CASCService
    
    CASCService --> WebAPI
```

Sources: [README.md:12-18](), [README.md:89-90]()

## External Dependencies and Ecosystem Integration

WTL integrates with several community-maintained repositories and libraries to provide comprehensive WoW data access:

### Community Data Sources

| Repository | Purpose | Update Frequency | Local Cache |
|------------|---------|------------------|-------------|
| **WoWDBDefs** | Database schema definitions for DBC/DB2 files | Daily automatic | 1 day cache |
| **wow-listfile** | File ID to filename mappings | Daily automatic | listfile.csv |
| **TACTKeys** | Encryption keys for protected files | Daily automatic | TactKey.csv |
| **wago.tools** | Historical build file downloads | On-demand | Per-request |

### Core Libraries

**Data Access:**
- `CASCLib` - Primary CASC archive reading (local mode)
- `TACTSharp` - Alternative CASC implementation (online mode)

**File Processing:**
- `DBCD` - DBC/DB2 database file parsing
- `WoWFormatLib` - WoW-specific file format parsing (M2, WMO, etc.)
- `BLPSharp` - BLP texture conversion to PNG

**Visualization:**
- `WebWowViewerCpp` (Emscripten) - 3D model rendering engine

Sources: [README.md:71-95]()

## User Interface and Access Patterns

WTL provides a web-based interface accessible through a local HTTP server, typically running on `http://localhost:5000`. The interface consists of specialized pages for different data exploration tasks:

### Primary Interface Pages

```mermaid
graph TB
    subgraph "Main Navigation"
        MainURL["http://localhost:5000"]
    end
    
    subgraph "Core Interfaces"
        FileBrowser["Files Browser<br/>(index.html)<br/>Search, download, preview"]
        ModelViewer["Model Viewer<br/>(mv/index.html)<br/>3D visualization"]
        DBCBrowser["Database Browser<br/>(dbc/index.html)<br/>Table exploration"]
        BuildsPage["Builds Management<br/>(builds/index.html)<br/>Version comparison"]
        NamingTool["Naming Tool<br/>(naming.html)<br/>File analysis"]
        MapViewer["Map Viewer<br/>(maps/index.html)<br/>World maps"]
    end
    
    subgraph "API Endpoints"
        CASCAPIs["/casc/* endpoints<br/>(File operations)"]
        ListfileAPIs["/listfile/* endpoints<br/>(Search operations)"] 
        DBCAPIs["/dbc/* endpoints<br/>(Database operations)"]
        ModelAPIs["/model/* endpoints<br/>(3D model data)"]
        NamingAPIs["/naming/* endpoints<br/>(Analysis operations)"]
    end
    
    MainURL --> FileBrowser
    MainURL --> ModelViewer
    MainURL --> DBCBrowser
    MainURL --> BuildsPage
    MainURL --> NamingTool
    MainURL --> MapViewer
    
    FileBrowser --> CASCAPIs
    FileBrowser --> ListfileAPIs
    ModelViewer --> ModelAPIs
    DBCBrowser --> DBCAPIs
    NamingTool --> NamingAPIs
    
    CASCAPIs --> CASCAPIs
    ListfileAPIs --> ListfileAPIs
    DBCAPIs --> DBCAPIs
    ModelAPIs --> ModelAPIs
    NamingAPIs --> NamingAPIs
```

Sources: [README.md:36-38]()

## Data Storage and Persistence

WTL maintains several types of local data storage for performance optimization and feature enhancement:

### Storage Components

| Storage Type | Location | Purpose | Persistence |
|--------------|----------|---------|-------------|
| **WTL.db** | Application directory | File history, asset relationships, naming data | SQLite database |
| **Cache Directory** | Application directory | Downloaded manifests, temporary files | File system |
| **Extracted Files** | User-specified | Manual file exports and DBC extractions | File system |
| **DBCache Files** | WoW directory or caches/ | Hotfix data from game client | Binary files |

### WTL.db Database Schema
The SQLite database stores critical metadata for advanced features:
- File history across builds (when files were added/modified/removed)
- Asset relationship mappings (texture-to-model links, dependencies)
- Automatic naming results and content type analysis
- Build manifest caching for performance

Sources: [README.md:40-70]()

---

# Page: Project Structure and Dependencies

# Project Structure and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [wow.tools.local.csproj](wow.tools.local.csproj)
- [wow.tools.local.sln](wow.tools.local.sln)

</details>



This document provides a comprehensive overview of the wow.tools.local solution structure, git submodules, external library dependencies, and build configuration. It covers the organization of projects within the Visual Studio solution and how the various components work together to provide WoW data access functionality.

For information about core system initialization and service dependencies, see [Core Architecture](#3). For details about external data source integration, see [CASC Service](#3.1).

## Solution Architecture

The wow.tools.local solution is organized as a multi-project .NET 9.0 solution with the main web application referencing several specialized libraries for handling World of Warcraft data formats.

### Solution Structure

```mermaid
graph TB
    subgraph "Visual Studio Solution"
        MainApp["wow.tools.local<br/>(ASP.NET Core Web App)"]
        
        subgraph "Core Data Access Libraries"
            CascLib["CascLib<br/>(CASC Archive Access)"]
            TACTSharp["TACTSharp<br/>(Alternative CASC Access)"]
        end
        
        subgraph "Database Libraries"
            DBCD["DBCD<br/>(DBC/DB2 Reader)"]
            DBCDIO["DBCD.IO<br/>(Database I/O)"]
            DBDiffer["DBDiffer<br/>(Database Comparison)"]
        end
        
        subgraph "Format & Analysis Libraries"
            WoWFormatLib["WoWFormatLib<br/>(File Format Parsing)"]
            WoWNamingLib["WoWNamingLib<br/>(Automatic File Naming)"]
        end
    end
    
    MainApp --> CascLib
    MainApp --> TACTSharp
    MainApp --> DBCD
    MainApp --> DBDiffer
    MainApp --> WoWFormatLib
    MainApp --> WoWNamingLib
    
    DBCD --> DBCDIO
```

**Sources:** [wow.tools.local.sln:6-21](), [wow.tools.local.csproj:101-107]()

### Project Dependencies

The main application uses a layered dependency structure where specialized libraries handle different aspects of WoW data processing:

```mermaid
graph LR
    subgraph "Main Application Layer"
        WebApp["wow.tools.local<br/>ASP.NET Core Host"]
    end
    
    subgraph "Data Access Layer"
        CascLib["CascLib<br/>CASC Archives"]
        TACTSharp["TACTSharp<br/>Online CASC"]
    end
    
    subgraph "Database Layer"
        DBCD["DBCD<br/>Database Reader"]
        DBDiffer["DBDiffer<br/>Database Comparison"]
    end
    
    subgraph "Processing Layer"
        WoWFormatLib["WoWFormatLib<br/>File Parsing"]
        WoWNamingLib["WoWNamingLib<br/>Auto Naming"]
    end
    
    subgraph "External NuGet Packages"
        ImageSharp["SixLabors.ImageSharp<br/>Image Processing"]
        SQLite["Microsoft.Data.Sqlite<br/>Local Database"]
        BLPSharp["BLPSharp<br/>Blizzard Image Format"]
        RibbitNET["Ribbit.NET<br/>Version Detection"]
        NewtonsoftJson["Newtonsoft.Json<br/>JSON Serialization"]
    end
    
    WebApp --> CascLib
    WebApp --> TACTSharp
    WebApp --> DBCD
    WebApp --> DBDiffer
    WebApp --> WoWFormatLib
    WebApp --> WoWNamingLib
    
    WebApp --> ImageSharp
    WebApp --> SQLite
    WebApp --> BLPSharp
    WebApp --> RibbitNET
    WebApp --> NewtonsoftJson
```

**Sources:** [wow.tools.local.csproj:93-98](), [wow.tools.local.csproj:101-107]()

## Git Submodules and External Libraries

The project uses git submodules to include specialized libraries for handling WoW data formats. Each submodule is maintained in separate repositories and provides specific functionality.

### Submodule Organization

| Submodule | Repository | Purpose |
|-----------|------------|---------|
| `CascLib` | https://github.com/Marlamin/CascLib | CASC archive reading and file extraction |
| `DBCD` | https://github.com/wowdev/DBCD | DBC/DB2 database file parsing |
| `DBDiffer` | https://github.com/Marlamin/DBDiffer | Database comparison and diff generation |
| `WoWFormatLib` | https://github.com/Marlamin/WoWFormatLib | WoW file format parsing (M2, WMO, ADT, etc.) |
| `WoWNamingLib` | https://github.com/Marlamin/WoWNamingLib | Automatic file naming based on content analysis |
| `TACTSharp` | https://github.com/Marlamin/TACTSharp | Alternative CASC implementation for online access |

**Sources:** [.gitmodules:1-18]()

### Submodule Integration

```mermaid
graph TB
    subgraph "Git Repository Structure"
        Root["wow.tools.local<br/>(Root Repository)"]
        
        subgraph "Submodules"
            SM1["CascLib/<br/>Marlamin/CascLib"]
            SM2["DBCD/<br/>wowdev/DBCD"]
            SM3["DBDiffer/<br/>Marlamin/DBDiffer"]
            SM4["WoWFormatLib/<br/>Marlamin/WoWFormatLib"]
            SM5["WoWNamingLib/<br/>Marlamin/WoWNamingLib"]
            SM6["TACTSharp/<br/>Marlamin/TACTSharp"]
        end
        
        subgraph "Build Exclusions"
            Excluded["Excluded from Compilation:<br/>• CascLib/**<br/>• DBCD/**<br/>• DBDiffer/**<br/>• WoWFormatLib/**<br/>• WoWNamingLib/**<br/>• TACTSharp/**"]
        end
        
        subgraph "Project References"
            Refs["Referenced as Projects:<br/>• CascLib/CascLib/CascLib.csproj<br/>• DBCD/DBCD/DBCD.csproj<br/>• DBDiffer/DBDiffer/DBDiffer.csproj<br/>• WoWFormatLib/WoWFormatLib/WoWFormatLib.csproj<br/>• WoWNamingLib/WoWNamingLib/WoWNamingLib.csproj<br/>• TACTSharp/TACTSharp/TACTSharp.csproj"]
        end
    end
    
    Root --> SM1
    Root --> SM2
    Root --> SM3
    Root --> SM4
    Root --> SM5
    Root --> SM6
    
    SM1 -.-> Excluded
    SM2 -.-> Excluded
    SM3 -.-> Excluded
    SM4 -.-> Excluded
    SM5 -.-> Excluded
    SM6 -.-> Excluded
    
    Excluded --> Refs
```

**Sources:** [wow.tools.local.csproj:14-49](), [wow.tools.local.csproj:101-107]()

## NuGet Package Dependencies

The main application relies on several NuGet packages for core functionality:

### Core Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `Microsoft.AspNetCore.Mvc.NewtonsoftJson` | 9.0.3 | JSON serialization for ASP.NET Core APIs |
| `Microsoft.Data.Sqlite` | 9.0.3 | SQLite database access for metadata storage |
| `SixLabors.ImageSharp` | 3.1.7 | Image processing and format conversion |
| `BLPSharp` | 0.1.0 | Blizzard BLP image format support |
| `Ribbit.NET` | 2.0.0 | Battle.net version detection and build information |

**Sources:** [wow.tools.local.csproj:93-98]()

### Package Functionality Mapping

```mermaid
graph LR
    subgraph "Application Features"
        WebAPI["Web API Endpoints"]
        ImageProcessing["Image Processing"]
        MetadataStorage["Metadata Storage"]
        VersionDetection["Build Version Detection"]
        FileFormats["Specialized File Formats"]
    end
    
    subgraph "NuGet Packages"
        NewtonsoftJson["Microsoft.AspNetCore.Mvc.NewtonsoftJson"]
        SQLite["Microsoft.Data.Sqlite"]
        ImageSharp["SixLabors.ImageSharp"]
        RibbitNET["Ribbit.NET"]
        BLPSharp["BLPSharp"]
    end
    
    WebAPI --> NewtonsoftJson
    MetadataStorage --> SQLite
    ImageProcessing --> ImageSharp
    VersionDetection --> RibbitNET
    FileFormats --> BLPSharp
    
    ImageProcessing --> BLPSharp
```

**Sources:** [wow.tools.local.csproj:93-98]()

## Build Configuration and File Organization

The project uses specific build configurations to handle the complex structure of submodules and generated content.

### File Exclusions and Inclusions

The build configuration excludes submodule directories from compilation while including them as project references:

| Category | Pattern | Purpose |
|----------|---------|---------|
| **Excluded Directories** | `cache/**`, `temp/**`, `dbcs/**` | Runtime-generated content and temporary files |
| **Submodule Exclusions** | `CascLib/**`, `DBCD/**`, etc. | Prevent duplicate compilation of submodule source |
| **Web Content** | `wwwroot/**` | Static web assets copied to output directory |
| **Excluded Content** | Various HTML files and data files | Development or obsolete content |

**Sources:** [wow.tools.local.csproj:13-50](), [wow.tools.local.csproj:52-67]()

### Runtime File Organization

```mermaid
graph TB
    subgraph "Build Output Structure"
        OutputDir["Output Directory"]
        
        subgraph "Application Files"
            MainApp["wow.tools.local.dll"]
            Dependencies["Referenced DLLs"]
            Config["Configuration Files"]
        end
        
        subgraph "Web Assets"
            StaticFiles["wwwroot/ (Copied)"]
            HTML["HTML Pages"]
            JS["JavaScript Files"]
            CSS["CSS Stylesheets"]
        end
        
        subgraph "Runtime Data"
            Cache["cache/ (Generated)"]
            Temp["temp/ (Generated)"]
            DBCs["dbcs/ (Generated)"]
            Database["WTL.db (SQLite)"]
        end
    end
    
    OutputDir --> MainApp
    OutputDir --> Dependencies
    OutputDir --> Config
    OutputDir --> StaticFiles
    OutputDir --> Cache
    OutputDir --> Temp
    OutputDir --> DBCs
    OutputDir --> Database
    
    StaticFiles --> HTML
    StaticFiles --> JS
    StaticFiles --> CSS
```

**Sources:** [wow.tools.local.csproj:52-56](), [wow.tools.local.csproj:69-90]()

### Target Framework and Version

The project targets `.NET 9.0` with the following configuration:

- **Target Framework**: `net9.0`
- **Application Version**: `0.7.3`
- **Nullable Reference Types**: Enabled
- **Implicit Usings**: Enabled
- **Project Type**: ASP.NET Core Web Application

**Sources:** [wow.tools.local.csproj:3-11]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [SettingsManager.cs](SettingsManager.cs)
- [config.json](config.json)

</details>



This guide covers the essential steps to install, configure, and run wow.tools.local for the first time. It focuses on getting a basic working installation that can browse WoW game files and databases.

For detailed information about specific subsystems, see [Core Architecture](#3), [API Reference](#4), or [Configuration](#2.2) for advanced configuration options.

## System Requirements and Prerequisites

wow.tools.local requires significant system resources due to the large amount of WoW game data it processes:

| Requirement | Specification |
|-------------|---------------|
| RAM | Minimum 6-8GB free (more for global DB2 search features) |
| Storage | Several GB for cached data and extracted files |
| WoW Installation | Local WoW installation (optional but recommended) |
| Network | Internet connection for initial setup and external dependencies |

The application can run in two modes:
- **Local Mode**: Uses local WoW installation files for fast access
- **Online Mode**: Streams files from internet (slower but doesn't require local WoW)

Sources: [README.md:5-5]()

## Installation Process

The installation process involves downloading the release, setting up configuration, and optionally obtaining the pre-built database.

```mermaid
flowchart TD
    Download["Download Release<br/>wow.tools.local.exe"] 
    Extract["Extract to Directory"]
    ConfigSetup["Create/Edit config.json"]
    OptionalDB["Download WTL.db<br/>(Optional)"]
    FirstRun["First Run<br/>wow.tools.local.exe"]
    
    Download --> Extract
    Extract --> ConfigSetup
    ConfigSetup --> OptionalDB
    OptionalDB --> FirstRun
    
    style Download fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style FirstRun fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
```

**Step 1: Download Release**
Download the latest version from the GitHub releases page. The release includes all required dependencies.

**Step 2: Extract and Setup**
Extract the downloaded archive to your preferred directory. Ensure `wow.tools.local.exe` and `config.json` are in the same folder.

**Step 3: Optional Database Download**
For full File History and File Links features, download `WTL.db` from the latest GitHub release to the same directory as the executable.

Sources: [README.md:7-10](), [README.md:33-34]()

## Essential Configuration

Configuration is handled through `config.json` and the `SettingsManager` class. The minimum required configuration involves setting the WoW installation path and product.

```mermaid
flowchart LR
    ConfigFile["config.json"]
    SettingsManager["SettingsManager.cs"]
    CommandLine["Command Line Args"]
    
    ConfigFile --> SettingsManager
    CommandLine --> SettingsManager
    
    SettingsManager --> CASCService["CASC Service"]
    SettingsManager --> WebHost["ASP.NET Core Host"]
    
    style SettingsManager fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

### Core Configuration Settings

Edit `config.json` with these essential settings:

| Setting | Description | Example Value |
|---------|-------------|---------------|
| `wowFolder` | Path to WoW installation root | `"C:\\World of Warcraft"` |
| `wowProduct` | WoW product to load | `"wow"`, `"wow_classic"`, `"wowt"` |
| `region` | Your region | `"us"`, `"eu"`, `"tw"`, `"cn"` |
| `locale` | Game locale | `"enUS"`, `"deDE"`, `"zhCN"` |

**Critical Configuration Rules:**
- Use `\\` or `/` for path separators, never `\`
- Point `wowFolder` to the main "World of Warcraft" directory, not subdirectories like `_retail_`
- Leave `wowFolder` empty for online-only mode (slower)

Sources: [README.md:12-18](), [config.json:1-18](), [SettingsManager.cs:67-126]()

### Command Line Override

The `SettingsManager` supports command line arguments to override `config.json` settings:

```bash
wow.tools.local.exe -wowFolder "D:\Games\World of Warcraft" -product wow_classic
```

Available command line flags include:
- `-wowFolder` - Override WoW installation path  
- `-product` - Override WoW product
- `-region` - Override region setting
- `-locale` - Override locale setting

Sources: [SettingsManager.cs:20-40](), [README.md:20-29]()

## Startup and Initialization Flow

The application follows a specific initialization sequence that loads external dependencies, configures services, and starts the web server.

```mermaid
flowchart TD
    ProgramStart["Program.cs<br/>Application Entry"]
    LoadSettings["SettingsManager.LoadSettings()<br/>config.json + CLI args"]
    ValidateWoW["ValidateWowFolder()<br/>Check .build.info"]
    
    InitChoice{"wowFolder<br/>configured?"}
    CASCLibInit["CASCLib Initialization<br/>Local Files"]
    TACTSharpInit["TACTSharp Initialization<br/>Online Mode"]
    
    ExternalDeps["Download External Dependencies<br/>WoWDBDefs, Listfile, TACTKeys"]
    CASCService["CASC Service Ready"]
    WebServer["ASP.NET Core Host<br/>Port 5000"]
    Ready["Ready: http://localhost:5000"]
    
    ProgramStart --> LoadSettings
    LoadSettings --> ValidateWoW
    ValidateWoW --> InitChoice
    InitChoice -->|Local Mode| CASCLibInit
    InitChoice -->|Online Mode| TACTSharpInit
    CASCLibInit --> ExternalDeps
    TACTSharpInit --> ExternalDeps
    ExternalDeps --> CASCService
    CASCService --> WebServer
    WebServer --> Ready
    
    style ProgramStart fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style CASCService fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    style Ready fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
```

**Key Initialization Steps:**

1. **Settings Loading**: `SettingsManager.LoadSettings()` processes `config.json` and command line arguments
2. **WoW Validation**: Checks for `.build.info` file to verify WoW installation
3. **CASC Backend**: Initializes either `CASCLib` (local) or `TACTSharp` (online) 
4. **External Dependencies**: Downloads `WoWDBDefs`, community listfile, and `TACTKeys`
5. **Web Server**: Starts ASP.NET Core host on `http://localhost:5000`

Sources: [SettingsManager.cs:52-65](), [SettingsManager.cs:295-315](), [README.md:36-38]()

## First Run and Verification

### Starting the Application

1. Close WoW and Battle.net applications to avoid file locking issues
2. Run `wow.tools.local.exe` from command line or file explorer  
3. Monitor console output for initialization progress
4. Wait for "Now listening on: http://localhost:5000" message

**Expected Startup Output:**
- Configuration loading confirmation
- External dependency downloads (first run only)
- CASC initialization progress  
- Web server startup confirmation

### Verification Steps

Once startup completes, verify functionality by accessing these endpoints:

| URL | Purpose | Expected Result |
|-----|---------|-----------------|
| `http://localhost:5000` | Main file browser | File listing interface |
| `http://localhost:5000/builds` | Build management | Current build information |
| `http://localhost:5000/dbc` | Database browser | DBC/DB2 table list |

**Troubleshooting Common Issues:**

- **Long startup times**: Normal for mainline builds due to file volume
- **Memory usage warnings**: Expected with large datasets
- **Missing external files**: Check internet connection for dependency downloads

Sources: [README.md:31-38](), [README.md:71-79]()

## Key Concepts for New Users

### File Access Modes
- **Named Files**: Files with known names from the community listfile
- **Unknown Files**: Files identified by FileDataID only
- **Encrypted Files**: Require TACT keys for access

### Database Systems  
- **DBC/DB2**: Game database files containing structured data
- **Hotfixes**: Runtime patches applied to database content
- **WoWDBDefs**: External schema definitions for reading database files

### Caching and Performance
- **Manifest Caching**: Build manifests cached locally for faster subsequent loads
- **SQLite Database**: `WTL.db` stores file links and history data
- **Memory Usage**: Significant RAM required for full functionality

Sources: [README.md:40-69](), [README.md:71-82]()

## Next Steps

After successful installation and verification:

1. **Explore the Interface**: Use the main file browser to navigate WoW files
2. **Configure Advanced Features**: See [Configuration](#2.2) for detailed settings
3. **Learn the APIs**: Review [API Reference](#4) for programmatic access
4. **Understand Core Systems**: Read [Core Architecture](#3) for deeper knowledge

For specialized features like file linking or voiceover management, see [Specialized Systems](#6).

Sources: [README.md:1-95]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dotnet.yml](.github/workflows/dotnet.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This page covers the complete installation and initial configuration process for wow.tools.local. It includes downloading the application, configuring data sources, and verifying successful startup. For detailed configuration options and advanced settings, see [Configuration](#2.2). For information about the core CASC service initialization that occurs during startup, see [CASC Service](#3.1).

## System Requirements

wow.tools.local requires significant system resources due to the volume of World of Warcraft data it processes:

| Requirement | Specification |
|-------------|---------------|
| RAM | Minimum 6-8GB free, significantly more for features like DB2 global search |
| Storage | Variable based on WoW installation size and extracted data |
| .NET Runtime | .NET 9.0 (included in releases) |
| Operating System | Windows (x64), Linux (x64), macOS (x64) |

The application loads substantial amounts of game data into memory during operation, particularly when analyzing unknown files or performing comprehensive database searches.

Sources: [README.md:5-5]()

## Download and Installation

### Obtaining the Application

The latest release can be downloaded from the GitHub releases page. The application is distributed as self-contained executables for multiple platforms, eliminating the need for separate .NET runtime installation.

#### Installation Workflow

```mermaid
flowchart TD
    Download["Download release archive<br/>from GitHub releases"]
    Extract["Extract to target directory"]
    ConfigCheck{"config.json<br/>exists?"}
    CreateConfig["Create config.json<br/>with required settings"]
    OptionalDB["Download WTL.db<br/>(optional but recommended)"]
    PlaceDB["Place WTL.db in executable directory"]
    Ready["Ready to run"]
    
    Download --> Extract
    Extract --> ConfigCheck
    ConfigCheck -->|No| CreateConfig
    ConfigCheck -->|Yes| OptionalDB
    CreateConfig --> OptionalDB
    OptionalDB --> PlaceDB
    PlaceDB --> Ready
```

### Platform-Specific Executables

The build system generates platform-specific releases through automated GitHub Actions:

| Platform | Target | Executable |
|----------|--------|------------|
| Windows | `win-x64` | `wow.tools.local.exe` |
| Linux | `linux-x64` | `wow.tools.local` |
| macOS | `osx-x64` | `wow.tools.local` |

Sources: [README.md:7-8](), [.github/workflows/dotnet.yml:26-36]()

## Configuration

### Primary Configuration File

The application uses `config.json` for core settings. This file must be created in the same directory as the executable before first run.

#### Essential Configuration Parameters

```mermaid
graph TB
    subgraph "config.json Structure"
        wowFolder["wowFolder<br/>WoW installation path"]
        wowProduct["wowProduct<br/>Product identifier"]
        dbcFolder["dbcFolder<br/>Historical DBC storage"]
        region["region<br/>Geographic region"]
        locale["locale<br/>Language setting"]
    end
    
    subgraph "Data Sources"
        WoWInstall["WoW Installation Directory"]
        OnlineMode["Online Streaming Mode"]
        HistoricalDBCs["Historical DBC Files"]
    end
    
    wowFolder --> WoWInstall
    wowFolder -->|Empty| OnlineMode
    wowProduct --> WoWInstall
    dbcFolder --> HistoricalDBCs
    region --> OnlineMode
    locale --> WoWInstall
```

#### Required Settings

| Setting | Purpose | Example Value |
|---------|---------|---------------|
| `wowFolder` | Path to WoW installation root | `"C:\\Program Files (x86)\\World of Warcraft"` |
| `wowProduct` | Product to load on startup | `"wow"`, `"wowt"`, `"wow_classic"` |

#### Optional Settings

| Setting | Purpose | Default Behavior |
|---------|---------|------------------|
| `dbcFolder` | Path for historical DBC files | No historical data available |
| `region` | Region for online mode | Affects download servers |
| `locale` | Language/localization | English (enUS) |

Sources: [README.md:12-18]()

### Command Line Override System

The application supports command-line arguments that override `config.json` settings, implemented through the `SettingsManager` system:

```mermaid
flowchart LR
    subgraph "Configuration Priority"
        CLI["Command Line Arguments<br/>Highest Priority"]
        ConfigFile["config.json<br/>Current Directory"]
        FallbackConfig["config.json<br/>Executable Directory"]
        Defaults["Built-in Defaults<br/>Lowest Priority"]
    end
    
    subgraph "SettingsManager Processing"
        Parse["Argument Parsing"]
        Merge["Setting Merge Logic"]
        Validate["Configuration Validation"]
    end
    
    CLI --> Parse
    ConfigFile --> Parse
    FallbackConfig --> Parse
    Defaults --> Parse
    Parse --> Merge
    Merge --> Validate
```

#### Available Command Line Arguments

| Argument | Override Target | Example |
|----------|----------------|---------|
| `-wowFolder` | `wowFolder` setting | `-wowFolder "C:\WoW"` |
| `-product` | `wowProduct` setting | `-product "wowt"` |
| `-dbcFolder` | `dbcFolder` setting | `-dbcFolder "C:\DBCs"` |
| `-region` | `region` setting | `-region "eu"` |
| `-locale` | `locale` setting | `-locale "deDE"` |

Sources: [README.md:20-29]()

## First Run Process

### Application Startup Sequence

The initialization process involves multiple systems that must be configured and started in the correct order:

```mermaid
sequenceDiagram
    participant Main as "Program.cs"
    participant Settings as "SettingsManager"
    participant CASC as "CASCService"
    participant External as "External Dependencies"
    participant WebHost as "ASP.NET Host"
    
    Main->>Settings: Load configuration
    Settings->>Main: Configuration ready
    Main->>External: Download/update dependencies
    External->>Main: Dependencies ready
    Main->>CASC: Initialize with product
    CASC->>Main: CASC service ready
    Main->>WebHost: Start web server
    WebHost->>Main: Server listening on port 5000
    
    Note over Main,WebHost: Application ready for browser access
```

### External Dependency Management

During first run, the application automatically downloads required external data:

| Dependency | Source | Update Frequency | Purpose |
|------------|--------|------------------|---------|
| WoWDBDefs | GitHub repository | Daily | Database structure definitions |
| Listfile | wow-listfile repository | Daily | File name mappings |
| TACTKeys | TACTKeys repository | Daily | Encryption key database |

These dependencies are cached locally and automatically updated when older than one day.

Sources: [README.md:72-79]()

## Optional Components

### WTL.db Database

The `WTL.db` SQLite database provides enhanced functionality for file history and relationship analysis:

```mermaid
graph TB
    subgraph "WTL.db Features"
        FileHistory["File History Tracking<br/>Build-to-build changes"]
        FileLinks["File Relationship Data<br/>Asset dependencies"]
    end
    
    subgraph "Installation Options"
        Download["Download pre-built WTL.db<br/>from releases"]
        Generate["Generate from local data<br/>using API endpoints"]
    end
    
    subgraph "Generation Process"
        API1["/casc/generateFileHistory"]
        API2["/casc/importAllFileHistory"]  
        API3["/casc/startLinking"]
    end
    
    Download --> FileHistory
    Download --> FileLinks
    Generate --> API1
    API1 --> API2
    API2 --> API3
    API3 --> FileHistory
    API3 --> FileLinks
```

### Database Generation Workflow

For users who prefer to generate their own database from cached data:

1. Start WTL once to create initial directory structure
2. Shut down WTL and remove any existing `WTL.db`
3. Restart WTL and access generation endpoints in sequence:
   - `/casc/generateFileHistory`
   - `/casc/importAllFileHistory`
   - `/casc/startLinking`

Each endpoint must complete before proceeding to the next, with progress visible in the console window.

Sources: [README.md:40-51]()

## Verification and First Access

### Successful Startup Indicators

When properly configured and started, the application displays:

```
Now listening on: http://localhost:5000
```

### Web Interface Access

Navigate to the displayed URL (typically `http://localhost:5000`) to access the web interface. The main files browser should load, indicating successful initialization of:

- CASC service for file access
- Database systems for metadata
- Web API controllers for frontend communication
- Static file serving for the user interface

### Common Startup Issues

| Issue | Symptom | Resolution |
|-------|---------|------------|
| Invalid WoW path | CASC initialization failure | Verify `wowFolder` points to main WoW directory, not subdirectories |
| Missing dependencies | Download errors on startup | Ensure internet connectivity for first run |
| File locks | Access denied errors | Close WoW and Battle.net before starting WTL |
| Port conflicts | Web server start failure | Ensure port 5000 is available |

Sources: [README.md:31-38]()

## Post-Installation Considerations

### Data Mode Selection

The application supports two primary data access modes:

| Mode | Configuration | Advantages | Disadvantages |
|------|---------------|------------|---------------|
| Local | `wowFolder` configured | Fast access, offline capable | Requires local WoW installation |
| Online | `wowFolder` empty | No installation required | Slower, requires internet |

### Build and Product Management

After initial setup, users can switch between different WoW products and builds through the Builds page interface, though the initially configured product will always load first during startup.

Sources: [README.md:14-15](), [README.md:32-33]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SettingsManager.cs](SettingsManager.cs)
- [config.json](config.json)

</details>



This page covers the configuration system used by wow.tools.local, including the `config.json` file structure, the `SettingsManager` class, and command-line argument overrides. The configuration system controls how the application connects to WoW installations, loads external resources, and manages runtime behavior.

For information about CASC service initialization that uses these settings, see [CASC Service](#3.1). For details about the startup process, see [Installation and Setup](#2.1).

## Configuration System Overview

The configuration system in wow.tools.local uses a two-tier approach: a primary JSON configuration file with optional command-line overrides. The `SettingsManager` class serves as the central configuration manager, loading settings during application startup and providing static access throughout the codebase.

### Configuration Flow

```mermaid
flowchart TD
    ConfigFile["config.json"]
    CommandLine["Command Line Arguments"]
    SettingsManager["SettingsManager.LoadSettings()"]
    Validation["ValidateWowFolder()"]
    StaticProps["Static Properties"]
    CASCService["CASC Service"]
    Controllers["API Controllers"]
    
    ConfigFile --> SettingsManager
    CommandLine --> SettingsManager
    SettingsManager --> Validation
    SettingsManager --> StaticProps
    StaticProps --> CASCService
    StaticProps --> Controllers
```

**Sources:** [SettingsManager.cs:67-126](), [SettingsManager.cs:287-293]()

## Configuration File Structure

The `config.json` file contains all application settings organized under a single `config` object. The file must be present in either the current working directory or the application's base directory.

### Core Configuration Settings

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `wowFolder` | string | Required | Path to WoW installation directory |
| `wowProduct` | string | "wow" | WoW product identifier |
| `region` | string | "eu" | Battle.net region |
| `locale` | string | "enUS" | Game locale for file filtering |
| `useTACTSharp` | boolean | true | Use TACTSharp instead of CASCLib |

### Directory Configuration

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `dbcFolder` | string | "dbcs" | Directory for cached DBC files |
| `manifestFolder` | string | "manifests" | Directory for build manifests |
| `extractionDir` | string | "extract" | Directory for file extractions |
| `definitionDir` | string | "" | Custom directory for DBD definitions |
| `cdnFolder` | string | "" | Custom CDN cache directory |

### External Resource URLs

| Setting | Type | Description |
|---------|------|-------------|
| `listfileURL` | string | URL to download community listfile |
| `tactKeyURL` | string | URL to download TACT encryption keys |

### Feature Flags

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `showAllFiles` | boolean | false | Show unnamed files in browsers |
| `preferHighResTextures` | boolean | false | Prefer high-resolution texture variants |
| `additionalCDNs` | string | "" | Comma-separated additional CDN URLs |

**Sources:** [config.json:1-19](), [SettingsManager.cs:85-125]()

## SettingsManager Class

The `SettingsManager` class provides centralized configuration management through static properties and methods. It handles loading from JSON, command-line parsing, and configuration validation.

### Initialization Process

```mermaid
sequenceDiagram
    participant App as "Application Startup"
    participant SM as "SettingsManager"
    participant CB as "ConfigurationBuilder"
    participant Validation as "ValidateWowFolder()"
    
    App->>SM: Static constructor called
    SM->>SM: LoadSettings()
    SM->>CB: SetBasePath(cwd)
    CB->>CB: AddJsonFile("config.json")
    CB-->>SM: IConfigurationRoot
    SM->>SM: Parse config sections
    SM->>SM: SetLocale()
    App->>SM: ParseCommandLineArguments()
    SM->>SM: ProcessFlags()
    SM->>Validation: ValidateWowFolder()
    Validation-->>SM: Validation complete
```

**Sources:** [SettingsManager.cs:52-65](), [SettingsManager.cs:67-126](), [SettingsManager.cs:287-293]()

### Static Properties

The `SettingsManager` exposes configuration values through static properties that other components can access directly:

```csharp
// Core path settings
SettingsManager.wowFolder
SettingsManager.dbcFolder
SettingsManager.extractionDir

// External resource URLs
SettingsManager.listfileURL
SettingsManager.tactKeyURL

// Locale settings
SettingsManager.cascLocale
SettingsManager.tactLocale

// Feature flags
SettingsManager.showAllFiles
SettingsManager.useTACTSharp
```

**Sources:** [SettingsManager.cs:7-22]()

## Command-Line Arguments

The configuration system supports command-line arguments that override `config.json` settings. Arguments can use either space-separated (`-flag value`) or equals-separated (`-flag=value`) syntax.

### Supported Flags

| Flag | Override Setting | Example |
|------|------------------|---------|
| `-wowFolder` | `wowFolder` | `-wowFolder "C:\Games\WoW"` |
| `-product` | `wowProduct` | `-product wow_beta` |
| `-region` | `region` | `-region us` |
| `-locale` | `locale` | `-locale deDE` |
| `-dbcFolder` | `dbcFolder` | `-dbcFolder "cache/dbcs"` |
| `-extractionDir` | `extractionDir` | `-extractionDir "exports"` |
| `-useTACTSharp` | `useTACTSharp` | `-useTACTSharp true` |
| `-showAllFiles` | `showAllFiles` | `-showAllFiles true` |

### Special Switches

| Switch | Description |
|--------|-------------|
| `--debug` | Sets `ASPNETCORE_ENVIRONMENT` to "Development" |

### Command-Line Processing

```mermaid
flowchart TD
    Args["Command Line Args"]
    ProcessFlags["ProcessFlags()"]
    SwitchCheck{"Starts with '--'?"}
    EqualsCheck{"Contains '='?"}
    HandleSwitch["HandleSwitch()"]
    SplitEquals["Split on '='"]
    NextArg["Use next argument"]
    HandleFlag["HandleFlag()"]
    
    Args --> ProcessFlags
    ProcessFlags --> SwitchCheck
    SwitchCheck -->|Yes| HandleSwitch
    SwitchCheck -->|No| EqualsCheck
    EqualsCheck -->|Yes| SplitEquals
    EqualsCheck -->|No| NextArg
    SplitEquals --> HandleFlag
    NextArg --> HandleFlag
```

**Sources:** [SettingsManager.cs:244-285](), [SettingsManager.cs:176-228](), [SettingsManager.cs:231-242]()

## Locale Configuration

The configuration system supports multiple WoW locales through the `SetLocale()` method, which maps locale strings to both CASCLib and TACTSharp locale flags.

### Supported Locales

| Locale Code | Language | Region |
|-------------|----------|--------|
| `enUS` | English | United States |
| `enGB` | English | Great Britain |
| `deDE` | German | Germany |
| `frFR` | French | France |
| `esES` | Spanish | Spain |
| `esMX` | Spanish | Mexico |
| `itIT` | Italian | Italy |
| `ptBR` | Portuguese | Brazil |
| `ptPT` | Portuguese | Portugal |
| `ruRU` | Russian | Russia |
| `koKR` | Korean | Korea |
| `zhCN` | Chinese | China |
| `zhTW` | Chinese | Taiwan |
| `enTW` | English | Taiwan |

**Sources:** [SettingsManager.cs:128-174]()

## Configuration Validation

The system performs validation to ensure configuration integrity, particularly for critical paths and external dependencies.

### WoW Folder Validation

The `ValidateWowFolder()` method ensures the specified WoW directory exists and contains the required `.build.info` file:

```mermaid
flowchart TD
    Start["ValidateWowFolder()"]
    EmptyCheck{"wowFolder empty?"}
    SetNull["Set wowFolder = null"]
    DirExists{"Directory exists?"}
    BuildInfoExists{"\.build.info exists?"}
    ThrowDirNotFound["Throw DirectoryNotFoundException"]
    ThrowFileNotFound["Throw FileNotFoundException"]
    Success["Validation passed"]
    
    Start --> EmptyCheck
    EmptyCheck -->|Yes| SetNull
    EmptyCheck -->|No| DirExists
    DirExists -->|No| ThrowDirNotFound
    DirExists -->|Yes| BuildInfoExists
    BuildInfoExists -->|No| ThrowFileNotFound
    BuildInfoExists -->|Yes| Success
    SetNull --> Success
```

**Sources:** [SettingsManager.cs:295-315]()

## Error Handling

The configuration system includes error handling for common configuration issues:

- **JSON parsing errors**: Caught during `LoadSettings()` with user-friendly error messages
- **Missing configuration files**: Automatic fallback from current directory to application directory
- **Invalid locale values**: Exception thrown with list of valid locales
- **Invalid WoW directory**: Validation with specific error messages for missing directory or `.build.info` file

**Sources:** [SettingsManager.cs:54-64](), [SettingsManager.cs:74-83](), [SettingsManager.cs:153-173](), [SettingsManager.cs:295-315]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Controllers/KeyController.cs](Controllers/KeyController.cs)
- [Program.cs](Program.cs)
- [Services/CASC.cs](Services/CASC.cs)
- [Services/KeyMetadata.cs](Services/KeyMetadata.cs)
- [Services/WTLKeyService.cs](Services/WTLKeyService.cs)

</details>



This document covers the fundamental architectural components and data flow patterns that form the backbone of wow.tools.local. It focuses on the core services, initialization processes, and integration patterns that enable access to World of Warcraft game data.

For information about specific API endpoints, see [API Reference](#4). For details about frontend components and user interfaces, see [Frontend Components](#5). For specialized data processing systems, see [Specialized Systems](#6).

## System Overview and Data Flow

The wow.tools.local application follows a layered architecture centered around the `CASC` service, which provides the primary interface for accessing World of Warcraft game files. The system supports two operational modes: local file access through an installed WoW client, and online access through Blizzard's content delivery network.

### Primary Data Flow

```mermaid
flowchart TB
    subgraph "Initialization"
        ProgramMain["Program.Main()"]
        SettingsManager["SettingsManager"]
        Init{"useTACTSharp?"}
    end
    
    subgraph "Data Access Libraries"
        CASCLib["CASCLib<br/>(cascHandler)"]
        TACTSharp["TACTSharp<br/>(buildInstance)"]
    end
    
    subgraph "Core Services"
        CASCService["CASC Service<br/>(Static Class)"]
        WTLKeyService["WTLKeyService"]
        KeyMetadata["KeyMetadata"]
    end
    
    subgraph "Data Processing"
        DBCManager["DBCManager"]
        HotfixManager["HotfixManager"]
        SQLiteDB["SQLiteDB"]
    end
    
    subgraph "Web Layer"
        Controllers["API Controllers"]
        StaticFiles["Static Files<br/>(wwwroot)"]
    end
    
    ProgramMain --> SettingsManager
    SettingsManager --> Init
    Init -->|"true"| TACTSharp
    Init -->|"false"| CASCLib
    
    TACTSharp --> CASCService
    CASCLib --> CASCService
    
    CASCService --> WTLKeyService
    CASCService --> KeyMetadata
    CASCService --> DBCManager
    
    DBCManager --> HotfixManager
    CASCService --> SQLiteDB
    
    CASCService --> Controllers
    Controllers --> StaticFiles
```

**Sources:** [Program.cs:14-17](), [Services/CASC.cs:74-449](), [Services/CASC.cs:451-735]()

## CASC Service Architecture

The `CASC` service acts as the central data access facade, abstracting the underlying TACT (Tools for Archive and Content Transfer) implementations. It maintains critical system state and provides unified access to game files regardless of the underlying library.

### CASC Service Core Components

```mermaid
flowchart TB
    subgraph "CASC Static Class"
        cascHandler["cascHandler<br/>(CASCHandler)"]
        buildInstance["buildInstance<br/>(BuildInstance)"]
        InitFlags["IsCASCLibInit<br/>IsTACTSharpInit"]
    end
    
    subgraph "File Management"
        Listfile["Listfile<br/>(Dictionary<int, string>)"]
        AvailableFDIDs["AvailableFDIDs<br/>(List<int>)"]
        LookupMap["LookupMap<br/>(Dictionary<int, ulong>)"]
    end
    
    subgraph "Encryption Tracking"
        EncryptedFDIDs["EncryptedFDIDs<br/>(Dictionary<int, List<ulong>>)"]
        EncryptionStatuses["EncryptionStatuses<br/>(Dictionary<int, EncryptionStatus>)"]
    end
    
    subgraph "Build Information"
        BuildName["BuildName<br/>(string)"]
        FullBuildName["FullBuildName<br/>(string)"]
        AvailableBuilds["AvailableBuilds<br/>(List<AvailableBuild>)"]
    end
    
    subgraph "File Type Analysis"
        Types["Types<br/>(Dictionary<int, string>)"]
        TypeMap["TypeMap<br/>(Dictionary<string, HashSet<int>>)"]
        DB2Map["DB2Map<br/>(Dictionary<string, int>)"]
    end
    
    cascHandler --> Listfile
    buildInstance --> Listfile
    InitFlags --> AvailableFDIDs
    
    AvailableFDIDs --> EncryptedFDIDs
    EncryptedFDIDs --> EncryptionStatuses
    
    cascHandler --> BuildName
    buildInstance --> BuildName
    BuildName --> AvailableBuilds
    
    Listfile --> Types
    Types --> TypeMap
    Types --> DB2Map
```

**Sources:** [Services/CASC.cs:12-42](), [Services/CASC.cs:314-353](), [Services/CASC.cs:596-607]()

## Initialization and Configuration

The system initialization process is handled through the `Program.Main()` method, which determines the operational mode and initializes the appropriate TACT library based on configuration settings.

### Initialization Decision Flow

```mermaid
flowchart TD
    Main["Program.Main()"]
    ParseArgs["SettingsManager.ParseCommandLineArguments()"]
    CheckTACT{"SettingsManager.useTACTSharp?"}
    
    InitTACT["CASC.InitTACT()<br/>(TACTSharp mode)"]
    InitCASC["CASC.InitCasc()<br/>(CASCLib mode)"]
    
    LoadConfigs["Load Build Configs"]
    AnalyzeFiles["Analyze File Encryption"]
    LoadKeys["Load Encryption Keys"]
    LoadHotfixes["HotfixManager.LoadCaches()"]
    
    WebHost["CreateWebHostBuilder().Build().Run()"]
    
    Main --> ParseArgs
    ParseArgs --> CheckTACT
    CheckTACT -->|"true"| InitTACT
    CheckTACT -->|"false"| InitCASC
    
    InitTACT --> LoadConfigs
    InitCASC --> LoadConfigs
    LoadConfigs --> LoadKeys
    LoadKeys --> AnalyzeFiles
    AnalyzeFiles --> LoadHotfixes
    LoadHotfixes --> WebHost
```

**Sources:** [Program.cs:8-24](), [Services/CASC.cs:74-449](), [Services/CASC.cs:451-735]()

The initialization process performs several critical operations:

| Operation | Purpose | Implementation |
|-----------|---------|----------------|
| **Config Loading** | Establishes build configuration and CDN settings | [Services/CASC.cs:183-206]() |
| **Key Loading** | Loads encryption keys from multiple sources | [Services/CASC.cs:222](), [Services/CASC.cs:529]() |
| **File Analysis** | Analyzes available files and encryption status | [Services/CASC.cs:375-434](), [Services/CASC.cs:627-721]() |
| **Manifest Generation** | Creates file manifests for build tracking | [Services/CASC.cs:317-340](), [Services/CASC.cs:550-594]() |

## Encryption Key Management

The encryption key management system is built around the `WTLKeyService` and `KeyMetadata` classes, which provide a unified interface for managing TACT encryption keys across both CASCLib and TACTSharp implementations.

### Key Service Architecture

```mermaid
flowchart TB
    subgraph "Key Sources"
        WoWTxt["WoW.txt<br/>(Local file)"]
        TactKeyDB["TactKey.db2<br/>(Game database)"]
        TactKeyLookupDB["TactKeyLookup.db2<br/>(Game database)"]
        KeyRings["KeyRing files<br/>(CDN)"]
        DBCache["DBCache.bin<br/>(Client cache)"]
    end
    
    subgraph "WTLKeyService"
        KnownKeys["KnownKeys<br/>(List<ulong>)"]
        HasKey["HasKey()"]
        GetKey["GetKey()"]
        SetKey["SetKey()"]
        TryGetKey["TryGetKey()"]
    end
    
    subgraph "Backend Libraries"
        CASCLibKeys["CASCLib.KeyService"]
        TACTSharpKeys["TACTSharp.KeyService"]
    end
    
    subgraph "Key Metadata"
        KeyInfo["KeyInfo<br/>(Dictionary<ulong, (int, string, string)>)"]
        LoadKeys["LoadKeys()"]
    end
    
    WoWTxt --> SetKey
    TactKeyDB --> SetKey
    TactKeyLookupDB --> SetKey
    KeyRings --> SetKey
    DBCache --> SetKey
    
    SetKey --> KnownKeys
    HasKey --> CASCLibKeys
    HasKey --> TACTSharpKeys
    GetKey --> CASCLibKeys
    GetKey --> TACTSharpKeys
    
    LoadKeys --> KeyInfo
    KnownKeys --> KeyInfo
```

**Sources:** [Services/WTLKeyService.cs:1-79](), [Services/KeyMetadata.cs:1-12](), [Controllers/KeyController.cs:23-181]()

### Key Discovery Process

The system discovers encryption keys through multiple channels:

1. **Static Key Files**: Local `WoW.txt` file loaded via `WTLKeyService.LoadKeys()` [Services/WTLKeyService.cs:62-77]()
2. **Game Databases**: TactKey and TactKeyLookup tables accessed through `DBCManager` [Controllers/KeyController.cs:29-68]()
3. **Client Caches**: DBCache.bin files parsed for embedded keys [Controllers/KeyController.cs:70-160]()
4. **KeyRing Files**: Downloaded from CDN during build loading [Services/CASC.cs:268-311](), [Services/CASC.cs:482-526]()

## File Type Detection and Analysis

The system performs automated file type detection and maintains relationships between files through several analysis processes initiated during startup.

### File Analysis Pipeline

```mermaid
flowchart LR
    subgraph "Input Sources"
        AvailableFDIDs["AvailableFDIDs<br/>(File Data IDs)"]
        Listfile["Listfile<br/>(Filename mappings)"]
    end
    
    subgraph "Analysis Process"
        EncryptionAnalysis["Encryption Analysis<br/>(eKey processing)"]
        TypeDetection["Type Detection<br/>(Extension analysis)"]
        CachedUnknowns["LoadCachedUnknowns()<br/>(Restore known types)"]
    end
    
    subgraph "Output Collections"
        EncryptedFDIDs["EncryptedFDIDs<br/>(Per-file key mapping)"]
        Types["Types<br/>(File type mapping)"]
        TypeMap["TypeMap<br/>(Type to files mapping)"]
    end
    
    AvailableFDIDs --> EncryptionAnalysis
    AvailableFDIDs --> TypeDetection
    Listfile --> TypeDetection
    
    EncryptionAnalysis --> EncryptedFDIDs
    TypeDetection --> Types
    Types --> TypeMap
    CachedUnknowns --> Types
```

**Sources:** [Services/CASC.cs:375-434](), [Services/CASC.cs:627-721](), [Services/CASC.cs:743-768]()

## Service Integration Patterns

The core architecture follows several key integration patterns that enable loose coupling between components while maintaining system coherence.

### Static Service Pattern

The `CASC` class implements a static service pattern, providing global access to file system operations while encapsulating the complexity of multiple TACT library implementations:

```mermaid
flowchart TB
    subgraph "Static CASC Service"
        StaticMethods["Static Methods<br/>(InitTACT, InitCasc, etc.)"]
        StaticState["Static State<br/>(cascHandler, buildInstance, etc.)"]
        LibraryFlags["Library Flags<br/>(IsCASCLibInit, IsTACTSharpInit)"]
    end
    
    subgraph "Dependent Services"
        Controllers["API Controllers"]
        DBCManager["DBCManager"]
        SQLiteDB["SQLiteDB"]
        NamingService["Naming Service"]
    end
    
    StaticMethods --> StaticState
    StaticState --> LibraryFlags
    
    Controllers --> StaticMethods
    Controllers --> StaticState
    DBCManager --> StaticState
    SQLiteDB --> StaticState
    NamingService --> StaticState
```

**Sources:** [Services/CASC.cs:12-42](), [Controllers/KeyController.cs:29-43]()

### Adapter Pattern for TACT Libraries

The `WTLKeyService` implements an adapter pattern to provide consistent key management operations across different underlying TACT implementations:

```mermaid
flowchart TB
    subgraph "WTLKeyService Interface"
        PublicAPI["Public API<br/>(HasKey, GetKey, SetKey, etc.)"]
    end
    
    subgraph "Implementation Selection"
        CheckInit{"Library Check<br/>(IsCASCLibInit vs IsTACTSharpInit)"}
    end
    
    subgraph "Concrete Implementations"
        CASCLibImpl["CASCLib.KeyService<br/>(CASC.IsCASCLibInit)"]
        TACTSharpImpl["TACTSharp.KeyService<br/>(CASC.IsTACTSharpInit)"]
    end
    
    PublicAPI --> CheckInit
    CheckInit -->|"CASCLib"| CASCLibImpl
    CheckInit -->|"TACTSharp"| TACTSharpImpl
```

**Sources:** [Services/WTLKeyService.cs:7-60]()

## Build and Version Management

The system maintains comprehensive build information to support version switching and historical file tracking.

### Build Information Structure

| Component | Type | Purpose |
|-----------|------|---------|
| `BuildName` | `string` | Short build identifier (e.g., "10.1.0.48480") |
| `FullBuildName` | `string` | Complete build name from game config |
| `AvailableBuilds` | `List<AvailableBuild>` | All builds found in .build.info |
| `VersionHistory` | `Dictionary<int, List<Version>>` | Per-file version tracking |
| `InstallEntries` | `List<InstallEntry>` | Install manifest entries |

**Sources:** [Services/CASC.cs:18-42](), [Services/CASC.cs:787-833]()

The build loading process extracts configuration from the WoW installation's `.build.info` file and processes flavor configurations to determine available game variants (retail, PTR, beta, etc.) [Services/CASC.cs:787-833]().

---

# Page: CASC Service

# CASC Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Services/CASC.cs](Services/CASC.cs)

</details>



The CASC Service is the core data access layer responsible for initializing, configuring, and providing access to World of Warcraft game files. It serves as the primary interface between the application and WoW's CASC (Content Addressable Storage Container) file system, supporting both local installations and online CDN access through multiple backend libraries.

For information about encryption key discovery and management, see [Encryption Key Management](#3.2). For database file handling and hotfix management, see [Database Management](#3.3).

## Architecture Overview

The CASC service acts as a unified facade over two possible backend implementations: CASCLib for local file access and TACTSharp for both local and online access. It maintains extensive caching and metadata about available files, their types, encryption status, and version history.

```mermaid
graph TB
    subgraph "CASC Service Static Class"
        cascHandler["cascHandler<br/>(CASCHandler)"]
        buildInstance["buildInstance<br/>(BuildInstance)"]
        initFlags["IsCASCLibInit<br/>IsTACTSharpInit"]
    end
    
    subgraph "Core Data Structures"
        Listfile["Listfile<br/>Dictionary<int, string>"]
        Types["Types<br/>Dictionary<int, string>"]
        TypeMap["TypeMap<br/>Dictionary<string, HashSet<int>>"]
        EncryptedFDIDs["EncryptedFDIDs<br/>Dictionary<int, List<ulong>>"]
        EncryptionStatuses["EncryptionStatuses<br/>Dictionary<int, EncryptionStatus>"]
    end
    
    subgraph "Backend Libraries"
        CASCLib["CASCLib<br/>(Local Access)"]
        TACTSharp["TACTSharp<br/>(Local + Online)"]
    end
    
    subgraph "External Services"
        WTLKeyService["WTLKeyService<br/>(Encryption Keys)"]
        SQLiteDB["SQLiteDB<br/>(Metadata Storage)"]
        HotfixManager["HotfixManager<br/>(Database Patches)"]
    end
    
    cascHandler --> CASCLib
    buildInstance --> TACTSharp
    
    CASC --> WTLKeyService
    CASC --> SQLiteDB
    CASC --> HotfixManager
    
    Listfile --> CASC
    Types --> CASC
    EncryptedFDIDs --> CASC
```

**Sources:** [Services/CASC.cs:12-42]()

## Initialization Process

The CASC service supports two initialization paths depending on the desired backend and access mode. The choice between `InitCasc()` and `InitTACT()` determines both the underlying library and available features.

```mermaid
flowchart TD
    Start["Application Startup"]
    CheckMode{"Access Mode?"}
    
    subgraph "CASCLib Path"
        InitCasc["InitCasc()"]
        ConfigCascLib["Configure CASCLib<br/>CASCConfig settings"]
        OpenStorage["Open Storage<br/>Local or Online"]
        LoadBuildInfo1["LoadBuildInfo()"]
        SetupCascHandler["Setup cascHandler"]
    end
    
    subgraph "TACTSharp Path"
        InitTACT["InitTACT()"]
        CreateBuildInstance["Create BuildInstance"]
        LoadConfigs["LoadConfigs()"]
        LoadBuild["buildInstance.Load()"]
        ProcessInstall["Process Install Entries"]
    end
    
    subgraph "Common Initialization"
        LoadKeys1["LoadKeys()"]
        LoadListfile1["LoadListfile()"]
        AnalyzeFiles["Analyze Files<br/>Encryption & Types"]
        LoadHotfixes["HotfixManager.LoadCaches()"]
        Complete["Initialization Complete"]
    end
    
    Start --> CheckMode
    CheckMode -->|"CASCLib"| InitCasc
    CheckMode -->|"TACTSharp"| InitTACT
    
    InitCasc --> ConfigCascLib
    ConfigCascLib --> OpenStorage
    OpenStorage --> LoadBuildInfo1
    LoadBuildInfo1 --> SetupCascHandler
    
    InitTACT --> CreateBuildInstance
    CreateBuildInstance --> LoadConfigs
    LoadConfigs --> LoadBuild
    LoadBuild --> ProcessInstall
    
    SetupCascHandler --> LoadKeys1
    ProcessInstall --> LoadKeys1
    
    LoadKeys1 --> LoadListfile1
    LoadListfile1 --> AnalyzeFiles
    AnalyzeFiles --> LoadHotfixes
    LoadHotfixes --> Complete
```

**Sources:** [Services/CASC.cs:74-449](), [Services/CASC.cs:451-735]()

### CASCLib Initialization

The `InitCasc()` method configures the service for CASCLib-based access, supporting both local installations and online CDN access with simpler configuration options.

| Configuration | Purpose | Code Reference |
|---------------|---------|----------------|
| `CASCConfig.ValidateData` | Disable data validation for performance | [Services/CASC.cs:457]() |
| `CASCConfig.ThrowOnFileNotFound` | Prevent exceptions on missing files | [Services/CASC.cs:458]() |
| `CASCConfig.LoadFlags` | Set to Install mode only | [Services/CASC.cs:460]() |
| Build config overrides | Use fake configs for flexibility | [Services/CASC.cs:461-462]() |

**Sources:** [Services/CASC.cs:451-735]()

### TACTSharp Initialization

The `InitTACT()` method provides more advanced features including online mode with CDN fallback, keyring loading, and detailed build configuration management.

Key initialization steps include:
- `BuildInstance` creation and configuration [Services/CASC.cs:78-100]()
- Build config resolution from `.build.info` or online sources [Services/CASC.cs:105-162]()
- Install entry conversion between TACTSharp and CASCLib formats [Services/CASC.cs:224-260]()
- Keyring processing for encryption key discovery [Services/CASC.cs:266-311]()

**Sources:** [Services/CASC.cs:74-449]()

## Core Data Structures

The CASC service maintains several critical data structures that cache file metadata and enable efficient access patterns.

### File Identification and Naming

| Data Structure | Type | Purpose |
|----------------|------|---------|
| `Listfile` | `Dictionary<int, string>` | Maps FileDataIDs to filenames |
| `DB2Map` | `Dictionary<string, int>` | Maps DB2 filenames to FileDataIDs |
| `AvailableFDIDs` | `List<int>` | All available FileDataIDs in current build |
| `PlaceholderFiles` | `List<int>` | Files with generated/placeholder names |

**Sources:** [Services/CASC.cs:23-41]()

### File Type Detection

```mermaid
graph LR
    subgraph "Type System"
        Types["Types<br/>Dictionary<int, string>"]
        TypeMap["TypeMap<br/>Dictionary<string, HashSet<int>>"]
        SetFileType["SetFileType()"]
    end
    
    subgraph "Type Sources"
        ListfileExt["Listfile Extensions"]
        ContentAnalysis["Content Analysis"]
        CachedUnknowns["cachedUnknowns.txt"]
    end
    
    ListfileExt --> SetFileType
    ContentAnalysis --> SetFileType
    CachedUnknowns --> SetFileType
    
    SetFileType --> Types
    SetFileType --> TypeMap
    
    Types --> FileQueries["File Type Queries"]
    TypeMap --> BulkOperations["Bulk Type Operations"]
```

The `SetFileType()` method manages bidirectional type mappings while preventing overwriting of known types with "unk" placeholders.

**Sources:** [Services/CASC.cs:1250-1266](), [Services/CASC.cs:743-768]()

### Encryption Management

| Structure | Purpose |
|-----------|---------|
| `EncryptedFDIDs` | Maps FileDataIDs to lists of required encryption keys |
| `EncryptionStatuses` | Categorizes files by encryption key availability |
| `EncryptionStatus` enum | Defines encryption states (Known/Unknown/Mixed/None) |

The `RefreshEncryptionStatus()` method categorizes encrypted files based on key availability in `WTLKeyService`:

**Sources:** [Services/CASC.cs:1041-1067](), [Services/CASC.cs:49-55]()

## File Access Operations

The service provides unified file access methods that abstract over the underlying backend implementation.

### Primary Access Methods

```mermaid
graph TB
    subgraph "Public File Access API"
        GetFileByID["GetFileByID(uint filedataid, string build)"]
        GetFileByEKey["GetFileByEKey(MD5Hash EKey, long decodedSize)"]
        GetDB2ByName["GetDB2ByName(string filename)"]
        FileExists["FileExists(uint filedataid)"]
    end
    
    subgraph "Backend Routing"
        CheckBackend{"Backend Type?"}
        CASCLibPath["cascHandler.OpenFile()"]
        TACTSharpPath["buildInstance operations"]
        OnlineFallback["wago.tools API"]
    end
    
    subgraph "Content Resolution"
        TryGetEKeysByCKey["TryGetEKeysByCKey()"]
        PreferredEntry["Locale/Content Flag Selection"]
        EncodingLookup["Encoding Table Lookup"]
    end
    
    GetFileByID --> CheckBackend
    GetFileByEKey --> CheckBackend
    
    CheckBackend -->|"CASCLib"| CASCLibPath
    CheckBackend -->|"TACTSharp"| TACTSharpPath
    CheckBackend -->|"Different Build"| OnlineFallback
    
    TACTSharpPath --> PreferredEntry
    PreferredEntry --> EncodingLookup
    EncodingLookup --> TryGetEKeysByCKey
```

**Sources:** [Services/CASC.cs:1127-1213](), [Services/CASC.cs:1069-1125](), [Services/CASC.cs:1215-1243]()

### Content Hash Management

The service provides content hash (CHash) operations for file deduplication and version tracking:

- `EnsureCHashesLoaded()` - Lazy loads all FDID to CHash mappings [Services/CASC.cs:1268-1382]()
- `GetSameFiles()` - Finds files with identical content hashes [Services/CASC.cs:1384-1395]()

**Sources:** [Services/CASC.cs:34-37]()

## Build and Version Management

The CASC service manages multiple build information sources and maintains file version history across builds.

### Build Information Loading

The `LoadBuildInfo()` method processes `.build.info` and `.flavor.info` files to populate the `AvailableBuilds` list with complete build metadata including KeyRing information for encryption key discovery.

**Sources:** [Services/CASC.cs:787-833]()

### File History Tracking

```mermaid
graph LR
    subgraph "History Generation"
        GenerateFileHistory["GenerateFileHistory()"]
        ManifestFiles["Manifest Files<br/>(*.txt)"]
        VersionHistory["VersionHistory<br/>Dictionary<int, List<Version>>"]
    end
    
    subgraph "Persistence"
        JSONExport["versionHistory.json"]
        SQLiteImport["ImportAllFileHistory()"]
        DatabaseTable["wow_rootfiles_chashes"]
    end
    
    ManifestFiles --> GenerateFileHistory
    GenerateFileHistory --> VersionHistory
    VersionHistory --> JSONExport
    JSONExport --> SQLiteImport
    SQLiteImport --> DatabaseTable
```

**Sources:** [Services/CASC.cs:1397-1516](), [Services/CASC.cs:43-47]()

## Integration Points

The CASC service integrates with several other system components to provide complete functionality:

| Service | Integration Point | Purpose |
|---------|-------------------|---------|
| `WTLKeyService` | `LoadKeys()`, encryption operations | Encryption key management |
| `SQLiteDB` | `ImportBuildIntoFileHistory()` | Metadata persistence |
| `HotfixManager` | `LoadCaches()` | Database patch application |
| `DBDManifest` | `Load()` | Additional DB2 discovery |

The service maintains initialization flags (`IsCASCLibInit`, `IsTACTSharpInit`) to coordinate with dependent services and ensure proper initialization order.

**Sources:** [Services/CASC.cs:15-16](), [Services/CASC.cs:222](), [Services/CASC.cs:439](), [Services/CASC.cs:975]()

---

# Page: Encryption Key Management

# Encryption Key Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Controllers/KeyController.cs](Controllers/KeyController.cs)
- [Program.cs](Program.cs)
- [Services/KeyMetadata.cs](Services/KeyMetadata.cs)
- [Services/WTLKeyService.cs](Services/WTLKeyService.cs)

</details>



This document covers the encryption key discovery, storage, and management systems used to decrypt encrypted files within World of Warcraft's CASC archives. The system handles TACT (The Archive Control Technology) encryption keys that protect premium content, cinematics, and other sensitive game assets.

For general CASC file access functionality, see [CASC Service](#3.1). For database file management, see [Database Management](#3.3).

## Overview

The encryption key management system operates across multiple discovery sources and provides a unified interface for key operations. Keys are identified by 64-bit lookup values and contain 16-byte encryption keys used to decrypt specific file data within CASC archives.

## Key Discovery Architecture

```mermaid
graph TB
    subgraph "Key Sources"
        StaticMeta["KeyMetadata<br/>(Static Dictionary)"]
        TKL["TactKeyLookup.db2"]
        TK["TactKey.db2"]
        DBCache["DBCache.bin Files"]
        WoWTxt["WoW.txt"]
    end
    
    subgraph "Key Service Layer"
        WTLKeyService["WTLKeyService<br/>(Unified Interface)"]
    end
    
    subgraph "Backend Libraries"
        CASCLib["CASCLib.KeyService"]
        TACTSharp["TACTSharp.KeyService"]
    end
    
    subgraph "API Layer"
        KeyController["KeyController<br/>(/keys/info)"]
    end
    
    subgraph "CASC Access"
        EncryptedFiles["Encrypted FDIDs<br/>(File Decryption)"]
    end
    
    StaticMeta --> KeyController
    TKL --> KeyController
    TK --> KeyController
    DBCache --> KeyController
    WoWTxt --> WTLKeyService
    
    KeyController --> WTLKeyService
    WTLKeyService --> CASCLib
    WTLKeyService --> TACTSharp
    
    CASCLib --> EncryptedFiles
    TACTSharp --> EncryptedFiles
```

Sources: [Services/KeyMetadata.cs:1-10](), [Controllers/KeyController.cs:23-181](), [Services/WTLKeyService.cs:1-79]()

## Key Service Interface

The `WTLKeyService` class provides a unified interface that abstracts the underlying CASC library implementations:

```mermaid
graph LR
    subgraph "WTLKeyService Methods"
        TryGetKey["TryGetKey(keyName, out key)"]
        GetKey["GetKey(keyName)"]
        HasKey["HasKey(keyName)"]
        SetKey["SetKey(keyName, key)"]
        LoadKeys["LoadKeys()"]
    end
    
    subgraph "Backend Detection"
        CASCLibCheck["CASC.IsCASCLibInit"]
        TACTSharpCheck["CASC.IsTACTSharpInit"]
    end
    
    subgraph "Library Backends"
        CASCLibMethods["CASCLib.KeyService.*"]
        TACTSharpMethods["TACTSharp.KeyService.*"]
    end
    
    TryGetKey --> CASCLibCheck
    TryGetKey --> TACTSharpCheck
    GetKey --> CASCLibCheck
    GetKey --> TACTSharpCheck
    HasKey --> CASCLibCheck
    HasKey --> TACTSharpCheck
    SetKey --> CASCLibCheck
    SetKey --> TACTSharpCheck
    
    CASCLibCheck --> CASCLibMethods
    TACTSharpCheck --> TACTSharpMethods
```

Sources: [Services/WTLKeyService.cs:7-76]()

## Key Discovery Process

The key discovery process runs through multiple phases to collect encryption keys from various sources:

```mermaid
sequenceDiagram
    participant KC as KeyController
    participant KM as KeyMetadata
    participant DB as DBCManager
    participant WK as WTLKeyService
    participant FS as FileSystem
    
    KC->>KM: ReloadKeys()
    KC->>DB: GetOrLoad("TactKeyLookup")
    KC->>KC: Process TKL entries
    KC->>DB: GetOrLoad("TactKey")
    KC->>KC: Match TK entries with metadata
    KC->>WK: SetKey() for found keys
    KC->>FS: Scan caches/*.bin files
    KC->>KC: Parse DBCache hotfixes
    KC->>WK: SetKey() for cache keys
    KC->>FS: Scan WoW folder DBCache.bin
    KC->>KC: Parse installation cache
    KC->>WK: SetKey() for installation keys
```

Sources: [Controllers/KeyController.cs:25-180]()

## Key Metadata System

The `KeyMetadata` class maintains static information about known encryption keys:

| Field | Type | Description |
|-------|------|-------------|
| ID | int | Unique key identifier from game databases |
| FirstSeen | string | Build version where key was first discovered |
| Description | string | Human-readable description of encrypted content |

The metadata includes over 400 known keys covering content from Legion (7.0) through current builds, with descriptions ranging from cinematics to store items to battle pets.

Sources: [Services/KeyMetadata.cs:5-469]()

## Cache File Processing

The system processes hotfix data from cache files to discover embedded TACT keys:

```mermaid
graph TD
    subgraph "Cache Sources"
        LocalCache["caches/*.bin<br/>(Local Application)"]
        WoWCache["WoW/*/DBCache.bin<br/>(Game Installation)"]
    end
    
    subgraph "Processing Steps"
        ParseCache["DBCacheParser"]
        FilterHotfix["Filter tableHash 0x021826BB"]
        ExtractKey["Extract TACT Key Data"]
        ValidateKey["Validate extraTableHash 0xDF2F53CF"]
    end
    
    subgraph "Key Storage"
        SetKeyCall["WTLKeyService.SetKey()"]
        UpdateStatus["CASC.RefreshEncryptionStatus()"]
    end
    
    LocalCache --> ParseCache
    WoWCache --> ParseCache
    ParseCache --> FilterHotfix
    FilterHotfix --> ExtractKey
    ExtractKey --> ValidateKey
    ValidateKey --> SetKeyCall
    SetKeyCall --> UpdateStatus
```

The cache processing looks for broadcast text hotfixes that contain embedded TACT key data, extracting 8-byte lookup values and 16-byte encryption keys.

Sources: [Controllers/KeyController.cs:70-160]()

## REST API Interface

The key management system exposes a single REST endpoint for retrieving key information:

**Endpoint:** `GET /keys/info`

**Response Format:**
```json
[
  {
    "ID": 15,
    "Lookup": "FA505078126ACB3E",
    "Key": "A1B2C3D4E5F6789...",
    "FirstSeen": "WOW-20740patch7.0.1_Beta",
    "Description": "not used between 7.0 and 7.3"
  }
]
```

The endpoint performs real-time key discovery, updates the key service with newly found keys, and returns a complete inventory of known keys with their availability status.

Sources: [Controllers/KeyController.cs:14-21](), [Controllers/KeyController.cs:162-180]()

## Integration with CASC System

The encryption key management integrates tightly with the CASC file access system:

```mermaid
graph LR
    subgraph "File Access Request"
        FileRequest["File Access by FDID"]
        EncryptionCheck["Check CASC.EncryptedFDIDs"]
    end
    
    subgraph "Key Resolution"
        KeyLookup["Extract Key Lookup"]
        WTLService["WTLKeyService.GetKey()"]
        KeyAvailable{"Key Available?"}
    end
    
    subgraph "Decryption Process"
        DecryptFile["Decrypt File Content"]
        ReturnData["Return Decrypted Data"]
        AccessDenied["Return Access Denied"]
    end
    
    FileRequest --> EncryptionCheck
    EncryptionCheck --> KeyLookup
    KeyLookup --> WTLService
    WTLService --> KeyAvailable
    KeyAvailable -->|Yes| DecryptFile
    KeyAvailable -->|No| AccessDenied
    DecryptFile --> ReturnData
```

The system maintains a mapping of encrypted file data IDs to their required encryption keys, enabling automatic decryption when keys are available.

Sources: [Controllers/KeyController.cs:42](), [Controllers/KeyController.cs:177-178]()

---

# Page: Database Management

# Database Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Services/DBCManager.cs](Services/DBCManager.cs)
- [Services/DBCProvider.cs](Services/DBCProvider.cs)
- [Services/DBDManifest.cs](Services/DBDManifest.cs)
- [Services/DBDProvider.cs](Services/DBDProvider.cs)
- [Services/HotfixManager.cs](Services/HotfixManager.cs)

</details>



This document covers the DBC/DB2 database file management system in wow.tools.local, including file loading, memory caching, hotfix application, and database definition handling. For file processing and analysis features, see [File Processing and Analysis](#3.4). For database browsing APIs, see [Database API](#4.4).

## Database Architecture Overview

The database management system consists of several interconnected services that handle loading, caching, and processing of World of Warcraft's database files (DBC/DB2 format).

### Core Database Services

```mermaid
graph TB
    subgraph "Database Management Layer"
        DBCManager["DBCManager<br/>Main database service"]
        HotfixManager["HotfixManager<br/>Patch management"]
        MemoryCache["MemoryCache<br/>In-memory storage"]
    end
    
    subgraph "Data Providers"
        DBCProvider["DBCProvider<br/>File access"]
        DBDProvider["DBDProvider<br/>Definition loader"]
        DBDManifest["DBDManifest<br/>File mappings"]
    end
    
    subgraph "Data Sources"
        CASC["CASC Service<br/>Game archives"]
        DiskCache["Local DBC files<br/>Disk storage"]
        RemoteAPI["wago.tools API<br/>Online fallback"]
        GitHubDefs["GitHub DBDefs<br/>Table definitions"]
    end
    
    DBCManager --> DBCProvider
    DBCManager --> DBDProvider
    DBCManager --> MemoryCache
    DBCManager --> HotfixManager
    
    DBCProvider --> CASC
    DBCProvider --> DiskCache
    DBCProvider --> RemoteAPI
    
    DBDProvider --> GitHubDefs
    DBDManifest --> GitHubDefs
    
    HotfixManager --> DiskCache
```

**Sources:** [Services/DBCManager.cs:1-196](), [Services/HotfixManager.cs:1-123](), [Services/DBCProvider.cs:1-163](), [Services/DBDProvider.cs:1-203](), [Services/DBDManifest.cs:1-91]()

## Database File Loading Process

The `DBCManager` serves as the primary interface for loading database files with automatic caching and hotfix application.

### Load Flow with Caching

```mermaid
flowchart TD
    LoadRequest["GetOrLoad(name, build, useHotfixes)"]
    CacheCheck{"Cache contains<br/>(name, build, useHotfixes)?"}
    AcquireLock["SemaphoreSlim.WaitAsync()"]
    DoubleCheck{"Double-check<br/>cache after lock"}
    LoadDBC["LoadDBC()"]
    ApplyHotfixes["storage.ApplyingHotfixes()"]
    CacheSet["Cache.Set() with size limit"]
    ReturnStorage["Return IDBCDStorage"]
    
    LoadRequest --> CacheCheck
    CacheCheck -->|Yes| ReturnStorage
    CacheCheck -->|No| AcquireLock
    AcquireLock --> DoubleCheck
    DoubleCheck -->|Found| ReturnStorage
    DoubleCheck -->|Not found| LoadDBC
    LoadDBC --> ApplyHotfixes
    ApplyHotfixes --> CacheSet
    CacheSet --> ReturnStorage
```

**Sources:** [Services/DBCManager.cs:19-59](), [Services/DBCManager.cs:61-114]()

### File Source Resolution

The `DBCProvider` implements a fallback strategy for locating database files:

| Priority | Source | Implementation |
|----------|--------|----------------|
| 1 | CASC Archives | `CASC.GetDB2ByName()` if build matches current |
| 2 | Local Disk Cache | Files in `SettingsManager.dbcFolder/{build}/dbfilesclient/` |
| 3 | Remote API | `https://wago.tools/api/casc/{fileDataID}` with disk caching |

**Sources:** [Services/DBCProvider.cs:48-161]()

## Memory Caching System

The `DBCManager` uses a size-limited memory cache to store loaded database files and prevent redundant loading operations.

### Cache Configuration

```csharp
private MemoryCache Cache = new(new MemoryCacheOptions() { SizeLimit = 250 });
private readonly ConcurrentDictionary<(string, string, bool), SemaphoreSlim> Locks = [];
```

### Cache Key Structure

Cache keys use a tuple format: `(tableName, buildVersion, useHotfixes)`

- **tableName**: Database table name (e.g., "Creature", "Item")
- **buildVersion**: WoW build version (e.g., "10.2.0.51313") 
- **useHotfixes**: Boolean indicating whether hotfixes should be applied

### Concurrency Control

The system uses `SemaphoreSlim` instances to prevent multiple threads from loading the same database file simultaneously. Each unique cache key gets its own semaphore stored in `Locks`.

**Sources:** [Services/DBCManager.cs:16-17](), [Services/DBCManager.cs:39-56]()

## Hotfix Management

The `HotfixManager` handles game patches that modify database content after release, applying them on top of the base database files.

### Hotfix Loading Process

```mermaid
flowchart LR
    LoadCaches["HotfixManager.LoadCaches()"]
    ScanCaches["Scan 'caches' directory<br/>for *.bin files"]
    ScanWoW["Scan WoW folder<br/>for DBCache.bin"]
    CreateReaders["Create HotfixReader<br/>for each build"]
    ParseCaches["Parse with DBCacheParser"]
    DetectPushIDs["Detect new Push IDs"]
    SavePushIDs["Save to knownPushIDs.json"]
    
    LoadCaches --> ScanCaches
    LoadCaches --> ScanWoW
    ScanCaches --> CreateReaders
    ScanWoW --> CreateReaders
    CreateReaders --> ParseCaches
    ParseCaches --> DetectPushIDs
    DetectPushIDs --> SavePushIDs
```

### Push ID Tracking

The system tracks when new hotfix push IDs are detected:

```csharp
public static Dictionary<int, DateTime> pushIDDetected = [];
```

New push IDs are automatically detected during cache loading and saved to `knownPushIDs.json` for persistence.

**Sources:** [Services/HotfixManager.cs:17-94](), [Services/HotfixManager.cs:13-15]()

### Hotfix Application

When `useHotfixes` is enabled in `DBCManager.GetOrLoad()`, hotfixes are applied using:

```csharp
storage.ApplyingHotfixes(hotfixReaders);
```

The system supports push ID filtering for selective hotfix application.

**Sources:** [Services/DBCManager.cs:88-113]()

## Database Definitions

The `DBDProvider` manages database table structure definitions required for parsing DBC/DB2 files.

### Definition Sources

```mermaid
graph LR
    SettingsCheck{"SettingsManager.definitionDir<br/>configured?"}
    LocalDefs["Load from local<br/>DBD directory"]
    DownloadBDBD["Download all.bdbd<br/>from GitHub"]
    CacheBDBD["Cache for 1 day"]
    LoadBDBD["Load from BDBD file"]
    
    SettingsCheck -->|Yes| LocalDefs
    SettingsCheck -->|No| DownloadBDBD
    DownloadBDBD --> CacheBDBD
    CacheBDBD --> LoadBDBD
```

### Definition Storage

Definitions are stored in `definitionLookup` with the structure:

```csharp
Dictionary<string, (string FilePath, Structs.DBDefinition Definition)> definitionLookup
```

The provider also maintains a `relationshipMap` for foreign key relationships between tables.

**Sources:** [Services/DBDProvider.cs:60-122](), [Services/DBDProvider.cs:149-174]()

### Manifest Integration

The `DBDManifest` loads table-to-fileID mappings from GitHub:

```csharp
public static Dictionary<string, ManifestEntry> DB2Map = new(StringComparer.InvariantCultureIgnoreCase);
```

This enables the system to resolve table names to specific file data IDs for download.

**Sources:** [Services/DBDManifest.cs:8-76]()

## Integration Points

The database management system integrates with other components through well-defined interfaces:

### Service Registration

The system is registered as dependency injection services:
- `IDBCManager` → `DBCManager`  
- `IDBDProvider` → `DBDProvider`
- `IDBCProvider` → `DBCProvider`

### API Controllers

Database functionality is exposed through several API controllers that depend on these services:
- **DBC Controllers**: Browse and export database tables
- **Naming Controllers**: Use database relationships for file naming
- **Model Controllers**: Query creature and model data

### Cache Management

The system provides cache management methods:

| Method | Purpose |
|--------|---------|
| `ClearCache()` | Clears all cached database files |
| `ClearHotfixCache()` | Clears hotfix-enabled caches |
| `HotfixManager.Clear()` | Clears hotfix readers |

**Sources:** [Services/DBCManager.cs:116-127](), [Services/HotfixManager.cs:96-100]()

---

# Page: File Processing and Analysis

# File Processing and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Controllers/ModelController.cs](Controllers/ModelController.cs)
- [Controllers/NamingController.cs](Controllers/NamingController.cs)
- [Services/FileLinker.cs](Services/FileLinker.cs)
- [wwwroot/files/naming.html](wwwroot/files/naming.html)

</details>



This document covers the systems responsible for analyzing game file contents, automatically generating filenames, and discovering relationships between assets. These systems work together to provide intelligent file organization and metadata extraction from World of Warcraft's CASC archives.

For information about basic file access and storage, see [CASC Service](#3.1). For database file handling, see [Database Management](#3.3). For asset relationship browsing, see [File Linking System](#6.1).

## Overview

The file processing and analysis system consists of three main components:

- **Automatic Naming System** - Generates meaningful filenames based on content analysis and database relationships
- **File Linking System** - Discovers and tracks dependencies between game assets  
- **Content Analysis** - Extracts metadata and structural information from specific file types

## Automatic Naming System

The automatic naming system uses the `WoWNamingLib` library to generate meaningful filenames for game assets. The system is managed through the `NamingController` and supports multiple specialized naming algorithms.

### Architecture

```mermaid
graph TB
    NamingController["NamingController<br/>/naming/"]
    WoWNamingLib["WoWNamingLib.Namer<br/>Core naming engine"]
    
    subgraph "Data Sources"
        DBCManager["DBCManager<br/>Database access"]
        CreatureCache["creaturecache.wdb<br/>Live game data"]
        GameObjectCache["gameobjectcache.wdb<br/>Live game data"]
        BroadcastTextDB["BroadcastText.db2<br/>Dialog text mapping"]
    end
    
    subgraph "Naming Algorithms"
        M2Namer["M2 models<br/>Model naming"]
        WMONamer["WMO models<br/>Building naming"]
        MapNamer["Map files<br/>Zone naming"]
        VONamer["Voice Over<br/>Dialog naming"]
        TextureNamer["Textures<br/>Asset textures"]
        SoundNamer["Sound files<br/>Audio naming"]
        InterfaceNamer["Interface<br/>UI elements"]
        ContentHashNamer["Content hashes<br/>Shared assets"]
    end
    
    NamingController --> WoWNamingLib
    WoWNamingLib --> DBCManager
    WoWNamingLib --> CreatureCache
    WoWNamingLib --> GameObjectCache
    WoWNamingLib --> BroadcastTextDB
    
    WoWNamingLib --> M2Namer
    WoWNamingLib --> WMONamer
    WoWNamingLib --> MapNamer
    WoWNamingLib --> VONamer
    WoWNamingLib --> TextureNamer
    WoWNamingLib --> SoundNamer
    WoWNamingLib --> InterfaceNamer
    WoWNamingLib --> ContentHashNamer
```

Sources: [Controllers/NamingController.cs:11-46](), [Controllers/NamingController.cs:190-525]()

### Initialization Process

The naming system initializes when accessed through the `NamingController`:

1. **Provider Setup** - Configures DBC and DBD providers for database access
2. **CASC Integration** - Links with either CASCLib or TACTSharp for file access  
3. **Function Registration** - Sets callback functions for expansion detection and creature naming
4. **Listfile Merging** - Combines known filenames with discovered files

```mermaid
sequenceDiagram
    participant Client
    participant NamingController
    participant Namer
    participant CASC
    participant SQLiteDB
    
    Client->>NamingController: Request naming operation
    NamingController->>Namer: Check if initialized
    alt Not initialized
        NamingController->>Namer: SetProviders(dbcProvider, dbdProvider)
        NamingController->>Namer: SetCASC/SetTACT(cascHandler)
        NamingController->>Namer: SetGetExpansionFunction()
        NamingController->>Namer: SetSetCreatureNameForFDIDFunction()
        NamingController->>CASC: GetListfileLines()
        NamingController->>Namer: SetInitialListfile()
    end
    NamingController->>Namer: Execute naming algorithm
    Namer->>SQLiteDB: Store results
    NamingController-->>Client: Return new filenames
```

Sources: [Controllers/NamingController.cs:21-45](), [Controllers/NamingController.cs:48-78]()

### Available Naming Algorithms

The system supports multiple specialized naming algorithms:

| Algorithm | Description | Primary Data Sources |
|-----------|-------------|---------------------|
| `DB2` | Database files based on manifest | WoWDBDefs definitions |
| `Map` | World maps, ADTs, minimaps | Map.db2, UiMapXMapArt.db2 |
| `M2` | 3D models and related files | CreatureDisplayInfo.db2, GameObject cache |
| `WMO` | World model objects | GameObjectDisplayInfo.db2 |
| `VO` | Voice over dialog files | BroadcastText.db2, Creature cache |
| `Interface` | UI elements and textures | ManifestInterfaceData.db2 |
| `Music` | Background music files | ZoneMusic.db2, SceneScript packages |
| `SoundKits` | Sound effect files | SoundKit.db2, various DB2 references |
| `ContentHashes` | Shared textures by content | File content analysis |

Sources: [Controllers/NamingController.cs:173-174](), [Controllers/NamingController.cs:194-521]()

### Voice Over Naming

The voice over naming system is particularly complex, requiring multiple data sources:

1. **Creature Cache Processing** - Extracts creature names from live game data files
2. **BroadcastText Analysis** - Maps dialog text to sound kit IDs
3. **Cross-Reference Building** - Links creatures to their voice files via display IDs

Sources: [Controllers/NamingController.cs:346-507](), [Controllers/NamingController.cs:363-450]()

## File Linking System

The file linking system discovers and tracks dependencies between game assets, storing relationships in a SQLite database for efficient querying.

### Link Types and Relationships

```mermaid
graph LR
    subgraph "M2 Models"
        M2["M2 Model<br/>Primary file"]
        M2Tex["Textures<br/>m2 texture"]
        M2Anim["Animations<br/>m2 anim"] 
        M2Skin["Skins<br/>m2 skin"]
        M2Bone["Bones<br/>m2 bone"]
        M2Skel["Skeleton<br/>m2 skel"]
        M2Phys["Physics<br/>m2 phys"]
        M2Part["Particles<br/>m2 recursive particle"]
    end
    
    subgraph "WMO Models"
        WMO["WMO Model<br/>Primary file"]
        WMOGroup["Group files<br/>wmo group"]
        WMODoodad["Doodads<br/>wmo doodad"]
        WMOTex["Textures<br/>wmo texture"]
    end
    
    subgraph "Map Files"
        WDT["WDT Map<br/>Primary file"]
        ADT["ADT Tiles<br/>root adt"]
        ADTTex["Terrain textures<br/>adt diffuse texture"]
        ADTHeight["Height textures<br/>adt height texture"]
        Minimap["Minimap<br/>minimap texture"]
    end
    
    M2 --> M2Tex
    M2 --> M2Anim
    M2 --> M2Skin
    M2 --> M2Bone
    M2 --> M2Skel
    M2 --> M2Phys
    M2 --> M2Part
    
    WMO --> WMOGroup
    WMO --> WMODoodad  
    WMO --> WMOTex
    
    WDT --> ADT
    WDT --> Minimap
    ADT --> ADTTex
    ADT --> ADTHeight
```

Sources: [Services/FileLinker.cs:9-13](), [Services/FileLinker.cs:113-162](), [Services/FileLinker.cs:217-300]()

### Database Schema

The linking system uses the `wow_rootfiles_links` table to store relationships:

| Column | Type | Description |
|--------|------|-------------|
| `parent` | INTEGER | Parent file's FileDataID |
| `child` | INTEGER | Child file's FileDataID |
| `type` | TEXT | Relationship type (e.g., "m2 texture", "wmo group") |

Sources: [Services/FileLinker.cs:20-24]()

### Linking Process

The linking system processes files in batches to maintain performance:

```mermaid
sequenceDiagram
    participant Linker
    participant FileReader
    participant SQLiteDB
    participant CASC
    
    loop For each file type
        Linker->>CASC: Get file list by type
        loop For each file
            Linker->>SQLiteDB: Check if already processed
            alt Not processed
                Linker->>FileReader: Parse file structure
                FileReader-->>Linker: Return referenced FileDataIDs
                loop For each reference
                    Linker->>SQLiteDB: INSERT INTO wow_rootfiles_links
                end
            end
        end
    end
```

Sources: [Services/FileLinker.cs:459-543](), [Services/FileLinker.cs:468-490]()

## Content Analysis

The content analysis system extracts detailed metadata from specific file types, particularly 3D models and world objects.

### Model Information Extraction

The `ModelController` provides detailed analysis of WMO (World Model Object) files:

```mermaid
graph TB
    ModelController["ModelController<br/>/model/info"]
    WMOReader["WMOReader<br/>File parser"]
    
    subgraph "WMO Structure"
        Groups["Group Information<br/>Flags, LOD data"]
        GroupNames["Group Names<br/>Descriptive labels"]
        GroupFDIDs["Group FileDataIDs<br/>Referenced files"]
        Materials["Material Data<br/>Shaders, textures, colors"]
    end
    
    ModelController --> WMOReader
    WMOReader --> Groups
    WMOReader --> GroupNames  
    WMOReader --> GroupFDIDs
    WMOReader --> Materials
```

Sources: [Controllers/ModelController.cs:9-129]()

### Material Analysis

The system provides detailed material information including:

- **Shader Types** - Identifies rendering techniques used
- **Texture References** - Links to diffuse, normal, and specialty textures
- **Color Properties** - ARGB values for various material properties
- **Blend Modes** - Transparency and mixing behaviors

Sources: [Controllers/ModelController.cs:83-126](), [Controllers/ModelController.cs:144-152]()

## Frontend Integration

The naming system integrates with a web interface for both automated and manual naming operations:

### Automatic Naming Interface

The automatic naming interface allows users to:

- Select multiple naming algorithms to run
- Configure options like case-sensitive renaming
- Upload custom creature cache files
- Monitor progress through console output

Sources: [wwwroot/files/naming.html:100-176](), [wwwroot/files/naming.html:322-347]()

### Manual Naming Interface

The manual naming interface provides:

- File browser filtered to placeholder files
- 3D model preview integration
- Naming prefix shortcuts for different expansions
- Real-time filename validation

Sources: [wwwroot/files/naming.html:185-259](), [wwwroot/files/naming.html:498-536]()

### Results Management

The system provides tools for managing naming results:

- Export results as text files for community submission
- Clear naming cache to start fresh
- Real-time result counting and display

Sources: [wwwroot/files/naming.html:262-270](), [wwwroot/files/naming.html:349-361]()

---

# Page: API Reference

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

# Page: CASC API

# CASC API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Controllers/CASCController.cs](Controllers/CASCController.cs)

</details>



The CASC API provides REST endpoints for accessing and managing World of Warcraft game files through the CASC (Content Addressable Storage Container) system. This API serves as the primary interface for file retrieval, build management, and content analysis operations.

For information about the underlying CASC service implementation, see [CASC Service](#3.1). For file browsing and search functionality, see [File Management API](#4.2).

## API Endpoint Overview

The CASC API is implemented in the `CASCController` class and provides endpoints under the `/casc/` route prefix. The controller handles file access, build switching, content analysis, and various utility operations.

```mermaid
graph TB
    subgraph "File Access Endpoints"
        fdid["/casc/fdid<br/>File by ID"]
        chash["/casc/chash<br/>File by Content Hash"]
        dumpInstall["/casc/dumpInstall<br/>Extract Install Files"]
    end
    
    subgraph "Build Management"
        buildname["/casc/buildname<br/>Current Build"]
        builds["/casc/builds<br/>List Builds"]
        switchProduct["/casc/switchProduct<br/>Switch Product"]
        switchConfigs["/casc/switchConfigs<br/>Switch Configs"]
    end
    
    subgraph "Content Analysis"
        analyzeUnknown["/casc/analyzeUnknown<br/>Analyze File Types"]
        moreinfo["/casc/moreinfo<br/>File Metadata"]
        samehashes["/casc/samehashes<br/>Find Duplicates"]
    end
    
    subgraph "Diff Operations"
        diff["/casc/diff<br/>Manifest Diff"]
        diffFile["/casc/diffFile<br/>File Diff UI"]
        diffText["/casc/diffText<br/>Text Diff"]
        diffJSON["/casc/diffJSON<br/>JSON Diff"]
        diffHex["/casc/diffHex<br/>Hex Diff"]
    end
    
    subgraph "Format Conversion"
        blp2png["/casc/blp2png<br/>BLP to PNG"]
        json["/casc/json<br/>File to JSON"]
        hex["/casc/hex<br/>Hex Dump"]
    end
    
    subgraph "Maintenance"
        updateListfile["/casc/updateListfile<br/>Update Listfile"]
        updateTACTKeys["/casc/updateTACTKeys<br/>Update Keys"]
        reloadBuilds["/casc/reloadBuilds<br/>Reload Builds"]
    end
```

**Sources:** [Controllers/CASCController.cs:21-23](), [Controllers/CASCController.cs:29-54](), [Controllers/CASCController.cs:122-224]()

## File Access Operations

### File Download by FileDataID

The primary file access endpoint accepts a `fileDataID` parameter and optional `filename` and `build` parameters. Files are streamed directly from the CASC storage without loading into memory.

| Parameter | Type | Description |
|-----------|------|-------------|
| `fileDataID` | uint | Unique file identifier |
| `filename` | string | Optional download filename |
| `build` | string | Optional build version |

```mermaid
sequenceDiagram
    participant Client
    participant CASCController
    participant CASC
    participant FileProvider
    
    Client->>CASCController: GET /casc/fdid?fileDataID=123
    CASCController->>CASC: FileExists(fileDataID)
    CASC-->>CASCController: true/false
    CASCController->>CASC: GetFileByID(fileDataID, build)
    CASC->>FileProvider: OpenFile(fileDataID)
    FileProvider-->>CASC: Stream
    CASC-->>CASCController: FileStream
    CASCController-->>Client: FileStreamResult
```

**Sources:** [Controllers/CASCController.cs:29-54](), [Controllers/CASCController.cs:46-53]()

### File Download by Content Hash

Files can also be accessed using their MD5 content hash, useful for retrieving specific versions when the FileDataID maps to different content across builds.

**Sources:** [Controllers/CASCController.cs:56-85](), [Controllers/CASCController.cs:68-77]()

## Build Management

### Build Listing and Information

The `/casc/builds` endpoint provides comprehensive build information for both local and remote builds. It supports DataTables format for the frontend build management interface.

```mermaid
graph LR
    subgraph "Local Builds"
        buildInfo[".build.info<br/>Local Build Data"]
        availableBuilds["CASC.AvailableBuilds"]
    end
    
    subgraph "Remote Builds"
        ribbitClient["Ribbit.Protocol.Client<br/>Battle.net API"]
        ribbitCache["RibbitCache<br/>Static Dictionary"]
    end
    
    subgraph "Build Response"
        dataTablesResult["DataTablesResult<br/>Frontend Format"]
        buildRecord["[patch, build, product,<br/>buildConfig, cdnConfig,<br/>isActive, hasManifest, hasDBCs]"]
    end
    
    buildInfo --> availableBuilds
    availableBuilds --> dataTablesResult
    ribbitClient --> ribbitCache
    ribbitCache --> dataTablesResult
    dataTablesResult --> buildRecord
```

**Sources:** [Controllers/CASCController.cs:122-224](), [Controllers/CASCController.cs:133-155](), [Controllers/CASCController.cs:157-222]()

### Product and Configuration Switching

The API supports switching between different WoW products (retail, classic, ptr) and specific build/CDN configurations when using TACTSharp mode.

**Sources:** [Controllers/CASCController.cs:227-245](), [Controllers/CASCController.cs:247-262]()

## Content Analysis and Metadata

### Unknown File Type Analysis

The `/casc/analyzeUnknown` endpoint performs comprehensive file type detection by examining file headers and cross-referencing with game databases.

```mermaid
graph TB
    subgraph "Database Analysis"
        ModelFileData["ModelFileData DBC<br/>→ M2 files"]
        TextureFileData["TextureFileData DBC<br/>→ BLP files"] 
        MovieFileData["MovieFileData DBC<br/>→ AVI files"]
        SoundKitEntry["SoundKitEntry DBC<br/>→ OGG files"]
    end
    
    subgraph "Magic Byte Detection"
        fileHeader["File Header<br/>First 4+ bytes"]
        magicMap["Magic → Type Mapping<br/>MD21→m2, BLP2→blp, etc"]
    end
    
    subgraph "Result Storage"
        cascTypes["CASC.Types<br/>In-memory cache"]
        cachedUnknowns["cachedUnknowns.txt<br/>Persistent storage"]
    end
    
    ModelFileData --> cascTypes
    TextureFileData --> cascTypes
    MovieFileData --> cascTypes
    SoundKitEntry --> cascTypes
    fileHeader --> magicMap
    magicMap --> cascTypes
    cascTypes --> cachedUnknowns
```

**Sources:** [Controllers/CASCController.cs:311-699](), [Controllers/CASCController.cs:342-363](), [Controllers/CASCController.cs:523-647]()

### File Metadata and Information

The `/casc/moreinfo` endpoint provides comprehensive file metadata including encryption status, version history, and file relationships.

| Information Type | Description |
|------------------|-------------|
| Basic Info | FileDataID, filename, lookup hash, file type |
| Content Hash | MD5 hash and file size |
| Encryption | Key status, encrypted records for DB2 files |
| Version History | Available versions across builds |
| File Links | Parent/child relationships |
| Spell Data | For M2 models, associated spell information |

**Sources:** [Controllers/CASCController.cs:847-1120](), [Controllers/CASCController.cs:979-1009](), [Controllers/CASCController.cs:1011-1024]()

## Diff Operations

### Manifest Comparison

The diff system compares file manifests between builds to identify added, removed, and modified files. It includes special handling for DB2 files to ignore header timestamps.

```mermaid
graph LR
    subgraph "Input Manifests"
        fromManifest["from.txt<br/>FDID;ContentHash"]
        toManifest["to.txt<br/>FDID;ContentHash"]
    end
    
    subgraph "Diff Processing"
        setOps["Set Operations<br/>Intersect/Except"]
        db2Special["DB2 Special Handling<br/>Skip header bytes"]
        buildDiffCache["BuildDiffCache<br/>Results caching"]
    end
    
    subgraph "Diff Results"
        apiDiff["ApiDiff<br/>{Added, Removed, Modified}"]
        diffEntry["DiffEntry<br/>{action, filename, id, md5, type}"]
    end
    
    fromManifest --> setOps
    toManifest --> setOps
    setOps --> db2Special
    db2Special --> buildDiffCache
    buildDiffCache --> apiDiff
    apiDiff --> diffEntry
```

**Sources:** [Controllers/CASCController.cs:701-827](), [Controllers/CASCController.cs:736-803](), [Controllers/CASCController.cs:758-796]()

### File Content Diffing

Multiple diff formats are supported for comparing file content between builds:

- **Text Diff**: For readable file formats (HTML, Lua, JSON, etc.)
- **JSON Diff**: For structured game files (M2, WMO, ADT, WDT)
- **Hex Diff**: Raw binary comparison
- **BLP Image Diff**: Side-by-side and toggle image comparison

**Sources:** [Controllers/CASCController.cs:1129-1348](), [Controllers/CASCController.cs:1368-1416](), [Controllers/CASCController.cs:1734-1804]()

## Format Conversion and Utilities

### JSON Export

The API can convert various game file formats to JSON for inspection and analysis. Supported formats include M2, WMO, ADT, WDT, and BLS files.

**Sources:** [Controllers/CASCController.cs:1569-1660](), [Controllers/CASCController.cs:1609-1659]()

### Image Conversion

BLP texture files can be converted to PNG format using the BLPSharp library for web display.

**Sources:** [Controllers/CASCController.cs:1350-1366](), [Controllers/CASCController.cs:1358-1365]()

### File Integrity and Validation

The API provides endpoints for file validation, duplicate detection, and filename verification to maintain data integrity.

**Sources:** [Controllers/CASCController.cs:829-845](), [Controllers/CASCController.cs:1552-1557](), [Controllers/CASCController.cs:1508-1530]()

## Integration with Core Services

The CASC API integrates closely with several core services and uses dependency injection for database operations.

```mermaid
graph TB
    subgraph "CASCController Dependencies"
        idbcManager["IDBCManager<br/>Database operations"]
        idbcProvider["IDBCProvider<br/>Database file access"]
    end
    
    subgraph "Static Service Dependencies"
        cascService["CASC (static)<br/>File operations"]
        sqliteDB["SQLiteDB (static)<br/>Metadata storage"]
        linker["Linker (static)<br/>File relationships"]
        namer["Namer (static)<br/>Auto-naming"]
    end
    
    subgraph "External Libraries"
        cascLib["CASCLib<br/>Archive access"]
        tactSharp["TACTSharp<br/>Online access"]
        wowFormatLib["WoWFormatLib<br/>File parsing"]
    end
    
    idbcManager --> cascService
    idbcProvider --> cascService
    cascService --> cascLib
    cascService --> tactSharp
    linker --> wowFormatLib
    sqliteDB --> linker
    namer --> cascService
```

**Sources:** [Controllers/CASCController.cs:23-26](), [Controllers/CASCController.cs:1-17](), [Controllers/CASCController.cs:1426-1447]()

---

# Page: File Management API

# File Management API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Controllers/ListfileController.cs](Controllers/ListfileController.cs)

</details>



This document covers the REST API endpoints provided by the `ListfileController` for file searching, listing, extraction, and metadata retrieval operations. These endpoints enable programmatic access to WoW game files through the CASC system and provide the backend functionality for the web-based file browser interface.

For file access operations and build management, see [CASC API](#4.1). For automatic file naming operations, see [Naming System API](#4.3).

## Overview

The File Management API is implemented in the `ListfileController` class and provides comprehensive file management capabilities through HTTP endpoints. The controller integrates with the CASC service, DBC manager, and SQLite database to deliver file search, metadata retrieval, and bulk extraction functionality.

```mermaid
graph TB
    subgraph "Frontend Interfaces"
        FilesBrowser["Files Browser UI"]
        ModelViewer["Model Viewer UI"]
    end
    
    subgraph "ListfileController Endpoints"
        FilesEndpoint["/listfile/files<br/>DataTables API"]
        DatatablesEndpoint["/listfile/datatables<br/>Model-specific listing"]
        InfoEndpoint["/listfile/info<br/>File metadata"]
        ExtractEndpoint["/listfile/extractFiles<br/>Bulk extraction"]
        InstallEndpoint["/listfile/installFiles<br/>Install file listing"]
        DB2Endpoint["/listfile/db2s<br/>Database listing"]
        LookupEndpoint["/listfile/dumpLookups<br/>Lookup export"]
    end
    
    subgraph "Core Services"
        CASCService["CASC Service<br/>File access"]
        DBCManager["DBC Manager<br/>Database files"]
        SQLiteDB["SQLite Database<br/>File metadata"]
    end
    
    subgraph "Data Sources"
        Listfile["CASC.Listfile<br/>File mappings"]
        TypeMap["CASC.TypeMap<br/>File types"]
        LookupMap["CASC.LookupMap<br/>Hash lookups"]
    end
    
    FilesBrowser --> FilesEndpoint
    FilesBrowser --> InfoEndpoint
    FilesBrowser --> ExtractEndpoint
    ModelViewer --> DatatablesEndpoint
    
    FilesEndpoint --> CASCService
    FilesEndpoint --> DBCManager
    DatatablesEndpoint --> CASCService
    ExtractEndpoint --> CASCService
    DB2Endpoint --> DBCManager
    
    CASCService --> Listfile
    CASCService --> TypeMap
    CASCService --> LookupMap
    DBCManager --> SQLiteDB
```

Sources: [Controllers/ListfileController.cs:1-20]()

## Search and Filtering System

The API provides a sophisticated search system that supports multiple filter types and search criteria. The core search logic is implemented in the `DoSearch` method, which processes various search patterns and returns filtered file collections.

### Search Filter Types

| Filter Type | Syntax | Description |
|-------------|--------|-------------|
| File Type | `type:extension` | Filter by file extension (e.g., `type:m2`, `type:wmo`) |
| Build Added | `added:build1\|build2` | Files added between two builds |
| Unnamed Files | `unnamed` | Files without assigned names |
| Placeholder Files | `isplaceholder` | Files marked as placeholders |
| Encrypted Files | `encrypted` | All encrypted files |
| Specific Encryption | `encrypted:keyid` | Files encrypted with specific key |
| Known Keys | `knownkey` | Encrypted files with known decryption keys |
| Unknown Keys | `unknownkey` | Encrypted files with unknown keys |
| FDID Range | `range:min-max` | Files within FileDataID range |
| Has Lookup | `haslookup` | Files with hash lookup values |
| Other Locale | `otherlocaleonly` | Non-native locale files |
| Text Search | `searchtext` | Filename or ID contains text |

```mermaid
flowchart TD
    SearchInput["Search Query Input"]
    ParseSearch{"Parse Search<br/>DoSearch()"}
    
    subgraph "Filter Types"
        TypeFilter["type: filter<br/>CASC.TypeMap lookup"]
        AddedFilter["added: filter<br/>SQLiteDB.newFilesBetweenVersion"]
        UnnamedFilter["unnamed filter<br/>Empty filename check"]
        EncryptedFilter["encrypted filters<br/>CASC.EncryptedFDIDs"]
        RangeFilter["range: filter<br/>FDID bounds check"]
        TextFilter["Text search<br/>Filename contains"]
    end
    
    FilteredResults["Filtered Results<br/>Dictionary<int, string>"]
    
    SearchInput --> ParseSearch
    ParseSearch --> TypeFilter
    ParseSearch --> AddedFilter
    ParseSearch --> UnnamedFilter
    ParseSearch --> EncryptedFilter
    ParseSearch --> RangeFilter
    ParseSearch --> TextFilter
    
    TypeFilter --> FilteredResults
    AddedFilter --> FilteredResults
    UnnamedFilter --> FilteredResults
    EncryptedFilter --> FilteredResults
    RangeFilter --> FilteredResults
    TextFilter --> FilteredResults
```

Sources: [Controllers/ListfileController.cs:27-122]()

## File Listing Endpoints

### Files DataTables Endpoint

The `/listfile/files` endpoint provides comprehensive file listing with rich metadata for the main file browser interface. This endpoint supports pagination, sorting, and filtering through DataTables parameters.

**Endpoint:** `GET /listfile/files`

**Parameters:**
- `draw` - DataTables draw counter
- `start` - Starting record index
- `length` - Number of records to return
- `search[value]` - Search filter string
- `order[0][column]` - Sort column index
- `order[0][dir]` - Sort direction

**Response:** Returns `DataTablesResult` with file information including:
- FileDataID and filename
- Lookup hash values
- File type and encryption status
- Database relationship mappings (SoundKit, ModelFileData, TextureFileData, CreatureModelData)

### Model DataTables Endpoint

The `/listfile/datatables` endpoint provides filtered listings specifically for 3D model files (M2 and WMO), used by the model viewer interface.

**Endpoint:** `GET /listfile/datatables`

**Parameters:**
- Standard DataTables parameters
- `showM2` - Include M2 model files
- `showWMO` - Include WMO world model files

Sources: [Controllers/ListfileController.cs:125-401]()

### Install Files Endpoint

The `/listfile/installFiles` endpoint lists files from the CASC install manifest, providing information about game installation files.

**Endpoint:** `GET /listfile/installFiles`

**Response:** Install file entries with name, size, tags, and MD5 hash information.

Sources: [Controllers/ListfileController.cs:403-434]()

## File Information and Metadata

### File Info Endpoint

The `/listfile/info` endpoint retrieves filename information for specific FileDataIDs.

**Endpoint:** `GET /listfile/info`

**Parameters:**
- `filedataid` - Single FileDataID or comma-separated list

**Response:** Returns the filename for the first available FileDataID in the list.

Sources: [Controllers/ListfileController.cs:436-458]()

### Database and Build Information

The API provides several endpoints for accessing database and build version information:

| Endpoint | Purpose |
|----------|---------|
| `GET /listfile/db2s` | List available DBC/DB2 database names |
| `GET /listfile/db2/{databaseName}/versions` | Get available versions for a database |
| `GET /listfile/db2/builds` | List all available builds |

Sources: [Controllers/ListfileController.cs:460-536]()

## File Extraction Operations

### Basic File Extraction

The `/listfile/extractFiles` endpoint performs bulk file extraction based on search criteria.

**Endpoint:** `GET /listfile/extractFiles`

**Parameters:**
- `search` - Search filter string (supports all filter types)

The extraction process:
1. Applies search filters to identify target files
2. Retrieves each file through `CASC.GetFileByID`
3. Determines output filename (uses type-based naming for unnamed files)
4. Writes files to the configured extraction directory

```mermaid
sequenceDiagram
    participant API as "Extract API"
    participant Search as "Search Filter"
    participant CASC as "CASC Service"
    participant FS as "File System"
    
    API->>Search: Apply search filters
    Search-->>API: Filtered file list
    
    loop For each file
        API->>CASC: GetFileByID(fdid)
        CASC-->>API: File stream
        API->>FS: Write to extraction directory
    end
```

Sources: [Controllers/ListfileController.cs:538-595]()

### Advanced File List Extraction

The `/listfile/extractFileList` endpoint provides advanced extraction capabilities with relationship discovery and build filtering.

**Endpoint:** `GET /listfile/extractFileList`

**Parameters:**
- `listfile` - Path to file containing FDID;filename pairs
- `related` - Include related files (textures, animations, etc.)
- `exceptInBuild` - Exclude files present in specified build

When `related=true`, the extraction process analyzes WMO and M2 files to automatically include:
- WMO group files and doodad references
- M2 texture, animation, and skeleton files
- Material and lighting cookie files

Sources: [Controllers/ListfileController.cs:597-851]()

## Lookup Management

### Lookup Export Operations

The API provides two endpoints for exporting lookup hash data:

**Dump Lookups:** `GET /listfile/dumpLookups`
- Exports all known FileDataID to hash mappings
- Merges with existing meta lookup files if available
- Outputs to `lookups.txt` in extraction directory

**Dump Unknown Lookups:** `GET /listfile/dumpUnkLookups`
- Exports lookups for files without known filenames
- Optional type filtering
- Identifies filename/hash mismatches
- Outputs to `unk_listfile.txt`

Sources: [Controllers/ListfileController.cs:853-962]()

## Data Structures

### DataTablesResult Structure

The `DataTablesResult` structure is used by DataTables endpoints to provide pagination and metadata:

```csharp
public struct DataTablesResult
{
    public int draw { get; set; }           // Request sequence number
    public int recordsFiltered { get; set; } // Filtered record count
    public int recordsTotal { get; set; }    // Total record count
    public List<List<string>> data { get; set; } // Table row data
}
```

### Database Mapping Integration

The controller maintains several static dictionaries populated from DBC files:
- `SoundKitMap` - FileDataID to SoundKit mappings
- `MFDMap` - FileDataID to ModelFileData mappings  
- `TFDMap` - FileDataID to TextureFileData mappings
- `CMDMap` - FileDataID to CreatureModelData mappings

These mappings are lazily loaded and cached for performance, with thread-safe initialization using `dbcLock`.

Sources: [Controllers/ListfileController.cs:965-972](), [Controllers/ListfileController.cs:21-26](), [Controllers/ListfileController.cs:129-256]()

---

# Page: Naming System API

# Naming System API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Controllers/NamingController.cs](Controllers/NamingController.cs)
- [wwwroot/files/naming.html](wwwroot/files/naming.html)

</details>



The Naming System API provides automated and manual file naming capabilities for World of Warcraft game assets. This system discovers meaningful filenames for game files using database relationships, content analysis, and manual naming operations. The API handles bulk automatic naming operations across multiple file types as well as individual file naming through a web interface.

For database-related operations, see [Database API](#4.4). For general file access operations, see [File Management API](#4.2).

## System Architecture

The naming system integrates with multiple components to provide comprehensive file naming capabilities:

```mermaid
graph TB
    subgraph "Frontend Interface"
        NamingHTML["naming.html<br/>Web Interface"]
        AutoTab["Automatic Namers Tab"]
        ManualTab["Manual Models Tab"]
        LookupTab["Filename Checks Tab"]
    end
    
    subgraph "API Layer"
        NamingController["NamingController<br/>/naming/*"]
        StartEndpoint["/naming/start"]
        SingleFileEndpoint["/naming/singleFile"]
        SingleVOEndpoint["/naming/singleVO"]
        ClearEndpoint["/naming/clear"]
        GetNewFilesEndpoint["/naming/getNewFiles"]
    end
    
    subgraph "Naming Library"
        NamerLib["WoWNamingLib.Namer<br/>Core Naming Engine"]
        NameM2s["NameM2s()"]
        NameWMO["NameWMO()"]
        NameVO["NameVO()"]
        NameMap["NameMap()"]
        NameInterface["NameInterface()"]
    end
    
    subgraph "Data Sources"
        DBCManager["DBCManager<br/>Database Access"]
        CASCService["CASC Service<br/>File Access"]
        SQLiteDB["SQLiteDB<br/>Metadata Storage"]
        WDBCache["WDB Cache Files<br/>Game Client Data"]
    end
    
    NamingHTML --> NamingController
    AutoTab --> StartEndpoint
    ManualTab --> SingleFileEndpoint
    
    NamingController --> NamerLib
    NamerLib --> DBCManager
    NamerLib --> CASCService
    NamerLib --> SQLiteDB
    NamerLib --> WDBCache
    
    StartEndpoint --> NameM2s
    StartEndpoint --> NameWMO
    StartEndpoint --> NameVO
    StartEndpoint --> NameMap
    StartEndpoint --> NameInterface
```

Sources: [Controllers/NamingController.cs:1-528](), [wwwroot/files/naming.html:1-595]()

## API Endpoints

### Automatic Naming Operations

**POST /naming/start**

Executes selected automatic naming operations on the current build. Accepts form data with namer selections and configuration options.

| Parameter | Type | Description |
|-----------|------|-------------|
| `namers` | string[] | Array of selected namer types |
| `overrideVO` | boolean | Whether to override existing voiceover names |
| `allowCaseRenames` | boolean | Allow case-only filename changes |
| `creatureCacheWDBFilename` | string | Override path for creature cache file |

Response: Newline-separated list of `fileDataID;filename` pairs representing newly named files.

**Available Namer Types:**
- `DB2` - Database files from manifest
- `Map` - World maps and terrain files  
- `WMO` - World Model Objects
- `M2` - 3D Model files
- `VO` - Voiceover dialog files
- `Music` - Music and sound files
- `Interface` - UI interface files
- `ContentHashes` - Files identified by content signatures

Sources: [Controllers/NamingController.cs:164-526]()

### Individual File Operations

**GET /naming/singleFile**

Names a single file with a provided filename and triggers related naming operations.

| Parameter | Type | Description |
|-----------|------|-------------|
| `id` | int | FileDataID of the file to name |
| `name` | string | Desired filename for the file |

For M2 files, automatically triggers `NameM2s()` and `NameCreatureDisplayInfo()`. For WMO files, triggers `NameWMO()`.

**GET /naming/singleVO**

Names a single voiceover file using the voiceover naming system.

| Parameter | Type | Description |
|-----------|------|-------------|
| `id` | int | FileDataID of the voiceover file |
| `name` | string | Base name for voiceover naming |

Sources: [Controllers/NamingController.cs:97-146]()

### Cache Management

**GET /naming/clear**

Clears the new files cache and reinitializes the listfile for fresh naming operations.

**GET /naming/getNewFiles**

Returns the current cache of newly named files as newline-separated `fileDataID;filename` pairs.

Sources: [Controllers/NamingController.cs:149-161]()

### Debug Operations

**GET /naming/ssDebug**

Returns scene script debug information for a given package ID.

**GET /naming/ssCompileDebug**

Returns compiled scene script package data in JSON format.

Sources: [Controllers/NamingController.cs:81-94]()

## Naming System Initialization

The naming system requires complex initialization to integrate with multiple data sources:

```mermaid
flowchart TD
    Init["NamingController Constructor"]
    CheckInit{"Namer.isInitialized &&<br/>Namer.build == CASC.BuildName"}
    
    SetConfig["Set Namer Configuration<br/>wowDir, localProduct, build, cacheDir"]
    
    ProviderCheck{"DBDProvider.isUsingBDBD"}
    SetBDBD["Namer.SetProviders()<br/>with BDBD Stream"]
    SetStandard["Namer.SetProviders()<br/>with Standard Providers"]
    
    CASCCheck{"CASC.IsCASCLibInit"}
    TACTCheck{"CASC.IsTACTSharpInit"}
    SetCASC["Namer.SetCASC()<br/>cascHandler, AvailableFDIDs"]
    SetTACT["Namer.SetTACT()<br/>buildInstance, AvailableFDIDs"]
    
    SetFunctions["Set Database Functions<br/>GetExpansionFunction<br/>SetCreatureNameForFDIDFunction<br/>GetCreatureNameByDisplayIDFunction"]
    
    MergeLookups["Namer.MergeLookups()<br/>CASC.LookupMap"]
    
    InitListfile["InitListfile()<br/>Merge CASC and Type Data"]
    
    Init --> CheckInit
    CheckInit -->|false| SetConfig
    CheckInit -->|true| End["Initialization Complete"]
    
    SetConfig --> ProviderCheck
    ProviderCheck -->|true| SetBDBD
    ProviderCheck -->|false| SetStandard
    
    SetBDBD --> CASCCheck
    SetStandard --> CASCCheck
    
    CASCCheck -->|true| SetCASC
    CASCCheck -->|false| TACTCheck
    TACTCheck -->|true| SetTACT
    TACTCheck -->|false| SetFunctions
    
    SetCASC --> SetFunctions
    SetTACT --> SetFunctions
    
    SetFunctions --> MergeLookups
    MergeLookups --> InitListfile
    InitListfile --> End
```

Sources: [Controllers/NamingController.cs:17-46](), [Controllers/NamingController.cs:48-78]()

## Frontend Interface Components

The naming interface provides three main interaction modes through tabbed navigation:

### Automatic Namers Tab

Provides checkboxes for selecting naming operations and configuration options. Each namer type corresponds to a specific case in the `/naming/start` endpoint's switch statement.

### Manual Models Tab

Interactive interface for manually naming individual model files:
- DataTable showing placeholder model files filtered by `type:m2,isplaceholder`
- 3D model preview iframe
- Filename input with validation and autocomplete
- Preset naming buttons for expansion-specific prefixes

### Filename Checks Tab  

Text area for bulk filename validation against known lookup tables, primarily for Classic WoW content.

Sources: [wwwroot/files/naming.html:101-176](), [wwwroot/files/naming.html:185-258](), [wwwroot/files/naming.html:178-184]()

## Automatic Naming Process Flow

The automatic naming system processes different file types through specialized naming functions:

```mermaid
graph LR
    subgraph "Data Loading Phase"
        LoadCreatureCache["Load WDB Cache Files<br/>creaturecache.wdb<br/>gameobjectcache.wdb"]
        LoadBroadcastText["Load BroadcastText.db2<br/>Text to SoundKit mapping"]
        LoadDisplayInfo["Load CreatureXDisplayInfo<br/>DisplayID to CreatureID"]
    end
    
    subgraph "M2 Naming Process"
        M2Start["Namer.NameM2s()"]
        M2CreatureInfo["Namer.NameCreatureDisplayInfo()"]
        PlaceholderCheck["Check if placeholder<br/>models/, autogen-names, unk_exp"]
        UpdatePlaceholders["Update CASC.PlaceholderFiles"]
    end
    
    subgraph "VO Naming Process"  
        VOStart["Namer.NameVO()"]
        CreatureNames["SQLiteDB.GetCreatureNames()"]
        TextToSound["SQLiteDB.GetTextToSoundKitIDs()"]
        CreatureToFDID["SQLiteDB.GetCreatureToFDIDMap()"]
    end
    
    subgraph "Other Naming Operations"
        WMONaming["Namer.NameWMO()"]
        MapNaming["Namer.NameMap()"]
        InterfaceNaming["Namer.NameInterface()"]
        MusicNaming["Namer.NameMusic()"]
    end
    
    LoadCreatureCache --> M2Start
    LoadBroadcastText --> VOStart
    LoadDisplayInfo --> VOStart
    
    M2Start --> M2CreatureInfo
    M2CreatureInfo --> PlaceholderCheck
    PlaceholderCheck --> UpdatePlaceholders
    
    CreatureNames --> VOStart
    TextToSound --> VOStart
    CreatureToFDID --> VOStart
```

Sources: [Controllers/NamingController.cs:194-525]()

## Integration with Game Data Systems

The naming system integrates deeply with World of Warcraft's data structures:

| Data Source | Purpose | Integration Method |
|-------------|---------|-------------------|
| `CreatureXDisplayInfo.db2` | Maps creature IDs to display models | `SQLiteDB.InsertOrUpdateDisplayIDToCreatureID()` |
| `BroadcastText.db2` | Links dialog text to sound kits | `SQLiteDB.InsertOrUpdateBroadcastText()` |
| `GameObjectDisplayInfo.db2` | GameObject model references | Direct DB2 access for M2 naming |
| `creaturecache.wdb` | Client-side creature names | `WDBReader.Read()` for cache processing |
| `gameobjectcache.wdb` | Client-side object names | Cache file processing for official names |

The system maintains build-specific data through `SQLiteDB` persistence and uses `CASC.FDIDToCHash` for content-based naming operations.

Sources: [Controllers/NamingController.cs:352-450](), [Controllers/NamingController.cs:234-329]()

---

# Page: Database API

# Database API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Controllers/DBC/ExportController.cs](Controllers/DBC/ExportController.cs)
- [Controllers/DBC/HotfixController.cs](Controllers/DBC/HotfixController.cs)
- [Controllers/DBC/InfoController.cs](Controllers/DBC/InfoController.cs)
- [Services/DBCacheParser.cs](Services/DBCacheParser.cs)
- [wwwroot/dbc/hotfixes.html](wwwroot/dbc/hotfixes.html)

</details>



The Database API provides REST endpoints for accessing, browsing, and exporting World of Warcraft DBC/DB2 database files. This includes retrieving file metadata, exporting data in various formats, and managing game hotfixes. For information about the underlying database management system, see [Database Management](#3.3). For the web interface that consumes these APIs, see [Database Browser](#5.3).

## API Endpoint Overview

The Database API is organized into three main controller groups, each handling different aspects of database file access and management.

### Database Information API

The `InfoController` provides metadata about DBC/DB2 files available in the system.

```mermaid
graph TB
    subgraph "InfoController Routes"
        InfoGet["/dbc/info"]
    end
    
    subgraph "Operations"
        GetMetadata["Get Database Metadata"]
        ParseHeaders["Parse File Headers"]
        BuildList["Build File List"]
    end
    
    subgraph "Data Sources"
        CASCFiles["CASC Archive Files"]
        DiskFiles["Extracted DB2/DBC Files"]
    end
    
    InfoGet --> GetMetadata
    GetMetadata --> ParseHeaders
    GetMetadata --> BuildList
    
    ParseHeaders --> CASCFiles
    ParseHeaders --> DiskFiles
    BuildList --> CASCFiles
    BuildList --> DiskFiles
```

**Sources:** [Controllers/DBC/InfoController.cs:1-226]()

The info endpoint returns detailed metadata for all available database files in a specified build, including record counts, field information, and file format details.

### Database Export API

The `ExportController` handles exporting database content in various formats, primarily CSV and raw DB2 files.

```mermaid
graph TB
    subgraph "ExportController Routes"
        ExportCSV["/dbc/export/csv"]
        ExportAll["/dbc/export/all"]
        ExportDB2["/dbc/export/db2"]
        ExportDisk["/dbc/export/alltodisk"]
    end
    
    subgraph "Export Operations"
        GenerateCSV["GenerateCSVStream"]
        GetStorage["GetStorage"]
        ApplyFilters["DBCViewFilter"]
    end
    
    subgraph "Data Processing"
        DBCManager["DBCManager.GetOrLoad"]
        HotfixApplication["Apply Hotfixes"]
        LocaleFiltering["Locale Filtering"]
    end
    
    ExportCSV --> GenerateCSV
    ExportAll --> GenerateCSV
    ExportDB2 --> GetStorage
    ExportDisk --> GetStorage
    
    GenerateCSV --> GetStorage
    GetStorage --> DBCManager
    GenerateCSV --> ApplyFilters
    
    DBCManager --> HotfixApplication
    DBCManager --> LocaleFiltering
```

**Sources:** [Controllers/DBC/ExportController.cs:1-288]()

Key export features include:
- **CSV Export**: Individual tables or all tables as ZIP archive
- **Raw DB2 Export**: Original binary format files
- **Hotfix Integration**: Optional application of live game updates
- **Locale Support**: Multi-language data filtering
- **Disk Export**: Batch extraction to filesystem

### Hotfix Management API

The `HotfixController` provides access to game hotfix data parsed from DBCache files.

```mermaid
graph TB
    subgraph "HotfixController Routes"
        HotfixList["/dbc/hotfixes/list"]
    end
    
    subgraph "Hotfix Processing"
        LoadCaches["HotfixManager.LoadCaches"]
        ParseDBCache["DBCacheParser"]
        GroupPushes["Group by PushID"]
        FormatOutput["DataTablesResult"]
    end
    
    subgraph "Data Sources"
        DBCacheFiles["DBCache Files"]
        TableNameMap["HotfixManager.tableNames"]
        PushIDTimes["HotfixManager.pushIDDetected"]
    end
    
    HotfixList --> LoadCaches
    LoadCaches --> ParseDBCache
    ParseDBCache --> DBCacheFiles
    
    LoadCaches --> GroupPushes
    GroupPushes --> TableNameMap
    GroupPushes --> PushIDTimes
    GroupPushes --> FormatOutput
```

**Sources:** [Controllers/DBC/HotfixController.cs:1-64](), [Services/DBCacheParser.cs:1-54]()

## Data Structures and Models

### HotfixEntry Structure

The `HotfixEntry` struct represents individual hotfix records parsed from DBCache files:

| Field | Type | Description |
|-------|------|-------------|
| `regionID` | `uint` | Game region identifier |
| `pushID` | `int` | Hotfix deployment identifier |
| `uniqueID` | `uint` | Unique hotfix identifier |
| `tableHash` | `uint` | Target database table hash |
| `recordID` | `uint` | Target record identifier |
| `dataSize` | `int` | Hotfix data payload size |
| `status` | `byte` | Hotfix status (valid/invalid) |
| `data` | `byte[]` | Raw hotfix data |

**Sources:** [Services/DBCacheParser.cs:3-13]()

### DataTablesResult Format

API responses use the `DataTablesResult` structure for compatibility with DataTables frontend components:

| Field | Type | Description |
|-------|------|-------------|
| `draw` | `int` | Request sequence number |
| `recordsFiltered` | `int` | Filtered record count |
| `recordsTotal` | `int` | Total available records |
| `data` | `List<string[]>` | Tabular result data |
| `error` | `string` | Error message if applicable |

**Sources:** [Controllers/DBC/InfoController.cs:10-17]()

## Database File Format Support

The Info API supports multiple database file formats across different WoW client versions:

```mermaid
graph LR
    subgraph "Legacy Formats"
        WDBC["WDBC<br/>(Classic)"]
        WDB2["WDB2/WDB3<br/>(TBC/WotLK)"]
        WDB4["WDB4<br/>(Cata)"]
        WDB5["WDB5<br/>(MoP)"]
    end
    
    subgraph "Modern Formats"
        WDB6["WDB6<br/>(WoD)"]
        WDC1["WDC1<br/>(Legion)"]
        WDC2["WDC2<br/>(BfA)"]
        WDC3["WDC3<br/>(SL)"]
        WDC4["WDC4<br/>(DF)"]
        WDC5["WDC5<br/>(TWW)"]
    end
    
    subgraph "Supported Features"
        BasicMeta["Basic Metadata<br/>(all formats)"]
        LayoutHash["Layout Hash<br/>(WDB4+)"]
        SectionCount["Section Count<br/>(WDC2+)"]
        TotalFields["Total Fields<br/>(WDB6+)"]
    end
    
    WDBC --> BasicMeta
    WDB2 --> BasicMeta
    WDB4 --> LayoutHash
    WDB6 --> TotalFields
    WDC2 --> SectionCount
```

**Sources:** [Controllers/DBC/InfoController.cs:88-213]()

## Export Filtering and Processing

The export system includes sophisticated filtering capabilities through the `DBCViewFilter` class:

```mermaid
graph TB
    subgraph "Filter Parameters"
        BuildParam["build parameter"]
        LocaleParam["locale parameter"]
        HotfixParam["useHotfixes parameter"]
        CustomParams["custom filter parameters"]
    end
    
    subgraph "DBCViewFilter Processing"
        LoadStorage["Load IDBCDStorage"]
        ApplyHotfixes["Apply Hotfix Data"]
        FilterLocale["Filter by Locale"]
        FilterCustom["Apply Custom Filters"]
        FormatOutput["Format Output Strings"]
    end
    
    subgraph "Output Formats"
        CSVSingleLine["CSV (single line strings)"]
        CSVMultiLine["CSV (preserve newlines)"]
        ZipArchive["ZIP Archive (all tables)"]
        RawDB2["Raw DB2 Binary"]
    end
    
    BuildParam --> LoadStorage
    LocaleParam --> FilterLocale
    HotfixParam --> ApplyHotfixes
    CustomParams --> FilterCustom
    
    LoadStorage --> ApplyHotfixes
    ApplyHotfixes --> FilterLocale
    FilterLocale --> FilterCustom
    FilterCustom --> FormatOutput
    
    FormatOutput --> CSVSingleLine
    FormatOutput --> CSVMultiLine
    FormatOutput --> ZipArchive
    LoadStorage --> RawDB2
```

**Sources:** [Controllers/DBC/ExportController.cs:21-52](), [Controllers/DBC/ExportController.cs:245-248]()

## Hotfix System Integration

The hotfix system processes live game updates from DBCache files and integrates them with database queries:

```mermaid
graph TB
    subgraph "DBCache Sources"
        ClientCache["WoW Client DBCache"]
        UploadedCache["User Uploaded DBCache"]
    end
    
    subgraph "Parsing Layer"
        DBCacheParser["DBCacheParser"]
        HotfixEntry["HotfixEntry Records"]
    end
    
    subgraph "Management Layer"
        HotfixManager["HotfixManager"]
        TableNameMap["tableNames Map"]
        PushIDTracker["pushIDDetected Map"]
        LoadCaches["LoadCaches Method"]
    end
    
    subgraph "Integration Points"
        ExportAPI["Export Controller"]
        InfoAPI["Info Controller"]
        FrontendDiff["Frontend Diff Viewer"]
    end
    
    ClientCache --> DBCacheParser
    UploadedCache --> DBCacheParser
    DBCacheParser --> HotfixEntry
    
    HotfixEntry --> HotfixManager
    HotfixManager --> TableNameMap
    HotfixManager --> PushIDTracker
    HotfixManager --> LoadCaches
    
    HotfixManager --> ExportAPI
    HotfixManager --> InfoAPI
    HotfixManager --> FrontendDiff
```

**Sources:** [Services/DBCacheParser.cs:15-53](), [Controllers/DBC/HotfixController.cs:14-29]()

## API Usage Patterns

### Single Table Export
```
GET /dbc/export/csv?name=Spell&build=10.2.7.54577&useHotfixes=true&locale=enUS
```

### Bulk Export
```
GET /dbc/export/all?build=10.2.7.54577&useHotfixes=false&newLinesInStrings=false
```

### Database Metadata
```
GET /dbc/info?build=10.2.7.54577
```

### Hotfix Listing
```
GET /dbc/hotfixes/list?draw=1&start=0&length=25
```

**Sources:** [Controllers/DBC/ExportController.cs:57-90](), [Controllers/DBC/InfoController.cs:22-41](), [Controllers/DBC/HotfixController.cs:11-22]()

---

# Page: Model and Map APIs

# Model and Map APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Controllers/MapController.cs](Controllers/MapController.cs)
- [Controllers/ModelController.cs](Controllers/ModelController.cs)
- [Services/FileLinker.cs](Services/FileLinker.cs)
- [wwwroot/css/maps.css](wwwroot/css/maps.css)
- [wwwroot/js/maps.js](wwwroot/js/maps.js)

</details>



This document covers the REST API endpoints for retrieving 3D model information and serving map tiles. These APIs provide access to WoW's 3D assets including M2 models, WMO (World Model Objects), and world map data through a web interface.

For file access and download operations, see [CASC API](#4.1). For database browsing of model-related tables, see [Database API](#4.4).

## Model Information API

The Model API provides detailed information about 3D model files, particularly WMO (World Model Object) files. The system extracts and presents structural data including materials, textures, and group information.

### ModelController Endpoints

The `ModelController` class exposes model-specific endpoints under the `/model/` route prefix:

| Endpoint | Method | Parameters | Purpose |
|----------|--------|------------|---------|
| `/model/info` | GET | `fileDataID` (int) | Returns detailed HTML information about a model file |

The `/model/info` endpoint currently focuses on WMO files and returns structured HTML containing:

- **Group Information**: WMO group metadata including flags and properties
- **Materials**: Complete material definitions with textures, colors, and shader information  
- **Group File Data IDs**: References to associated group files
- **Texture Mappings**: Links between materials and texture files

**Model Information API Flow**
```mermaid
sequenceDiagram
    participant Client
    participant ModelController
    participant FileProvider
    participant WMOReader
    participant CASC

    Client->>ModelController: "GET /model/info?fileDataID=123"
    ModelController->>FileProvider: "SetProvider(CASC.BuildName)"
    ModelController->>CASC: "Types.TryGetValue(fileDataID)"
    alt type == "wmo"
        ModelController->>WMOReader: "LoadWMO(fileDataID)"
        WMOReader->>FileProvider: "Load WMO data"
        WMOReader-->>ModelController: "WMO struct"
        ModelController->>ModelController: "Generate HTML response"
    end
    ModelController-->>Client: "HTML string with model info"
```

Sources: [Controllers/ModelController.cs:1-154]()

## Map Tile API

The Map API serves interactive world map functionality through tile-based rendering and map metadata endpoints. The system processes game map files (WDT, ADT) and minimap textures (BLP) to provide a web-based map viewer.

### MapController Endpoints

The `MapController` class provides map-related functionality under the `/map/` route prefix:

| Endpoint | Method | Parameters | Purpose |
|----------|--------|------------|---------|
| `/map/tile` | GET | `fileDataID` (uint), `targetSize` (int) | Returns processed map tile as binary image data |
| `/map/list` | GET | None | Returns list of available maps with metadata |
| `/map/wdtMask` | GET | `mapID` (string), `directory` (string), `wdtFileDataID` (uint) | Returns tile availability mask for a map |

**Map Tile Processing Pipeline**
```mermaid
flowchart TD
    TileRequest["Tile Request<br/>/map/tile"] --> FileExists{"File Exists?"}
    FileExists -->|No| DefaultTile["Use Default Tile<br/>fileDataID=189076"]
    FileExists -->|Yes| LoadBLP["BLPSharp.BLPFile<br/>Load from CASC"]
    DefaultTile --> LoadBLP
    LoadBLP --> ExtractPixels["GetPixels(0, w, h)"]
    ExtractPixels --> CreateImage["Image.LoadPixelData<Bgra32>"]
    CreateImage --> ConvertFormat["CloneAs<Rgba32>"]
    ConvertFormat --> CheckSize{"Size == targetSize?"}
    CheckSize -->|Yes| CopyPixels["CopyPixelDataTo(pixelBytes)"]
    CheckSize -->|No| ResizeImage["Mutate.Resize(targetSize)"]
    ResizeImage --> CopyPixels
    CopyPixels --> ReturnBinary["FileContentResult<br/>application/octet-stream"]
```

Sources: [Controllers/MapController.cs:24-48]()

### Map Discovery and Metadata

The system discovers available maps through multiple sources:

1. **Database Integration**: Queries the `Map` DBC table for official map entries
2. **Listfile Analysis**: Scans minimap directory structure for additional maps
3. **WDT Processing**: Extracts tile availability from World Definition Table files

**Map List Generation Process**
```mermaid
flowchart LR
    MapListRequest["/map/list"] --> DBCManager["dbcManager.GetOrLoad('Map')"]
    DBCManager --> ProcessMapDB["Process Map DBC entries"]
    ProcessMapDB --> ScanMinimaps["Scan world/minimaps/* directories"]
    ScanMinimaps --> CombineLists["Combine official + discovered maps"]
    CombineLists --> MapInfoList["List<MapInfo> response"]
    
    subgraph "MapInfo Structure"
        MapInfoStruct["ID: string<br/>internalName: string<br/>displayName: string<br/>wdtFileDataID: uint"]
    end
    
    MapInfoList --> MapInfoStruct
```

Sources: [Controllers/MapController.cs:52-92]()

### WDT Mask Processing

The `/map/wdtMask` endpoint determines which map tiles are available for a given map by parsing World Definition Table (WDT) files:

```mermaid
flowchart TD
    MaskRequest["/map/wdtMask"] --> CheckWDT{"wdtFileDataID == 0?"}
    CheckWDT -->|Yes| ListfileFallback["Scan listfile for<br/>minimap BLP files"]
    CheckWDT -->|No| LoadWDT["Load WDT file from CASC"]
    
    LoadWDT --> ParseChunks["Parse WDT chunks<br/>Find MAID chunk"]
    ParseChunks --> ExtractFDIDs["Extract minimap FDIDs<br/>64x64 grid"]
    
    ListfileFallback --> BuildMask["Build 64x64 mask array"]
    ExtractFDIDs --> BuildMask
    BuildMask --> ReturnMask["Return List<int> mask"]
```

Sources: [Controllers/MapController.cs:94-173]()

## File Relationship Discovery

The `Linker` class in `FileLinker.cs` discovers and stores relationships between 3D model files and their dependencies. This system supports the Model and Map APIs by understanding file interconnections.

### Linking System Architecture

**File Linking Database Schema**
```mermaid
erDiagram
    wow_rootfiles_links {
        int parent
        int child  
        string type
    }
    
    SQLiteDB ||--o{ wow_rootfiles_links : "stores"
    M2Files ||--o{ wow_rootfiles_links : "parent"
    WMOFiles ||--o{ wow_rootfiles_links : "parent"
    WDTFiles ||--o{ wow_rootfiles_links : "parent"
    TextureFiles ||--o{ wow_rootfiles_links : "child"
    AnimFiles ||--o{ wow_rootfiles_links : "child"
    SkinFiles ||--o{ wow_rootfiles_links : "child"
```

### File Type Linking Methods

The system provides specialized linking methods for different file types:

| Method | Purpose | Dependencies Discovered |
|--------|---------|------------------------|
| `LinkM2` | Process M2 model files | Textures, animations, skins, bones, particles, skel/phys files |
| `LinkWMO` | Process WMO world objects | Group files, doodads, textures, materials |
| `LinkWDT` | Process world definition tables | ADT files, map textures, minimaps, world models |

**M2 Model Linking Process**
```mermaid
flowchart TD
    LinkM2Start["LinkM2(fileDataID)"] --> CheckExists{"CASC.FileExists(fileDataID)"}
    CheckExists -->|No| Return["Return early"]
    CheckExists -->|Yes| CheckCache{"existingParents.Contains(fileDataID)"}
    CheckCache -->|Yes, !forceRecheck| Return
    CheckCache -->|No or forceRecheck| LoadM2["M2Reader.LoadM2(fileDataID)"]
    
    LoadM2 --> ExtractRefs["Extract file references"]
    ExtractRefs --> InsertTextures["InsertEntry(textureFileDataIDs, 'm2 texture')"]
    ExtractRefs --> InsertAnims["InsertEntry(animFileDataIDs, 'm2 anim')"]
    ExtractRefs --> InsertSkins["InsertEntry(skinFileDataIDs, 'm2 skin')"]
    ExtractRefs --> InsertBones["InsertEntry(boneFileDataIDs, 'm2 bone')"]
    ExtractRefs --> InsertParticles["InsertEntry(particleModelFileIDs, 'm2 particle')"]
    ExtractRefs --> InsertSkel["InsertEntry(skelFileID, 'm2 skel')"]
    ExtractRefs --> InsertPhys["InsertEntry(physFileID, 'm2 phys')"]
    
    InsertTextures --> CommitTransaction["transaction.Commit()"]
    InsertAnims --> CommitTransaction
    InsertSkins --> CommitTransaction
    InsertBones --> CommitTransaction
    InsertParticles --> CommitTransaction
    InsertSkel --> CommitTransaction
    InsertPhys --> CommitTransaction
```

Sources: [Services/FileLinker.cs:81-171]()

## Frontend Integration

The map viewer frontend provides an interactive canvas-based interface for exploring game world maps using the Map API endpoints.

### Map Viewer Architecture

**Frontend Map System Components**
```mermaid
graph TD
    MapJS["maps.js"] --> MapCanvas["HTML5 Canvas<br/>map-canvas"]
    MapJS --> MapController_API["/map/* endpoints"]
    MapJS --> CacheSystem["Tile Cache Array<br/>CONSTANTS.MAP_SIZE_SQ"]
    
    MapCanvas --> RenderLoop["render() function"]
    RenderLoop --> TileQueue["state.tileQueue"]
    TileQueue --> LoadTile["loadTile() async"]
    LoadTile --> FetchAPI["fetch('/map/tile')"]
    FetchAPI --> ImageData["new ImageData()"]
    ImageData --> CanvasRender["ctx.putImageData()"]
    
    MapController_API --> TileEndpoint["/map/tile"]
    MapController_API --> ListEndpoint["/map/list"] 
    MapController_API --> MaskEndpoint["/map/wdtMask"]
    
    CacheSystem --> TileState["Tile States:<br/>undefined | true | ImageData"]
```

### Map Viewer State Management

The frontend maintains several key state objects for map interaction:

| State Object | Purpose | Key Properties |
|--------------|---------|----------------|
| `state` | Core viewer state | `offsetX/Y`, `zoomFactor`, `cache`, `mask` |
| `Current` | Active map context | `Map`, `InternalMap`, `wdtFileDataID` |
| `CONSTANTS` | Map coordinate system | `MAP_SIZE`, `MAP_COORD_BASE`, `TILE_SIZE` |

**Map Tile Loading and Caching**
```mermaid
sequenceDiagram
    participant Render as "render()"
    participant Queue as "TileQueue"
    participant Loader as "loadTile()"
    participant API as "Map API"
    participant Cache as "state.cache"

    Render->>Cache: "Check cache[index]"
    alt Cache Miss
        Render->>Cache: "cache[index] = true"
        Render->>Queue: "queueTile(x, y, index, size)"
        Queue->>Loader: "loadTile(tile)"
        Loader->>API: "fetch('/map/tile?fileDataID=X&targetSize=Y')"
        API-->>Loader: "ArrayBuffer (image data)"
        Loader->>Cache: "cache[index] = new ImageData()"
        Loader->>Render: "Trigger re-render"
    end
    
    alt Cache Hit  
        Render->>Cache: "Get ImageData"
        Render->>Render: "ctx.putImageData(cached, x, y)"
    end
```

Sources: [wwwroot/js/maps.js:1-569](), [wwwroot/css/maps.css:1-217]()

## API Integration Patterns

The Model and Map APIs follow consistent patterns for integration with the core CASC system and frontend interfaces.

**API Request Flow Pattern**
```mermaid
flowchart LR
    HTTPRequest["HTTP Request"] --> ControllerRoute["Controller Route"]
    ControllerRoute --> ProviderCheck["FileProvider.HasProvider(CASC.BuildName)"]
    ProviderCheck -->|No| InitProvider["Initialize CASC/TACT Provider"]
    ProviderCheck -->|Yes| FileAccess["Access file via CASC"]
    InitProvider --> FileAccess
    FileAccess --> ProcessFile["Process with WoWFormatLib"]
    ProcessFile --> FormatResponse["Format Response (HTML/JSON/Binary)"]
    FormatResponse --> HTTPResponse["HTTP Response"]
```

Both APIs integrate with the core CASC service for file access and use specialized readers from WoWFormatLib for processing game file formats. The Model API focuses on extracting structured metadata, while the Map API emphasizes real-time tile serving and interactive map functionality.

Sources: [Controllers/ModelController.cs:16-32](), [Controllers/MapController.cs:10-13]()

---

# Page: Voiceover and Metadata APIs

# Voiceover and Metadata APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Controllers/VOController.cs](Controllers/VOController.cs)
- [Services/SQLiteDB.cs](Services/SQLiteDB.cs)
- [wwwroot/db/broadcasttext.html](wwwroot/db/broadcasttext.html)

</details>



This document covers the voiceover data management system and associated metadata APIs in wow.tools.local. These APIs provide functionality for linking audio files to creatures, managing broadcast text associations, and browsing voiceover content through both programmatic interfaces and web UI.

For general file metadata operations, see [File Management API](#4.2). For broader database browsing capabilities, see [Database API](#4.4).

## System Overview

The voiceover system manages relationships between game audio files, creature names, sound kits, and broadcast text entries. It provides both automated discovery mechanisms and manual curation tools for organizing World of Warcraft's extensive voiceover content.

### Core Components

The system consists of three primary layers:

```mermaid
graph TB
    subgraph "Data Storage Layer"
        SQLiteDB["SQLiteDB Service"]
        Tables["Database Tables<br/>• wow_creatures<br/>• wow_broadcasttext<br/>• wow_files_creature<br/>• wow_displayids_creature"]
        Caches["Memory Caches<br/>• VOFDIDToCreatureNameCache<br/>• displayIDToCreatureIDCache<br/>• broadcastTextCache"]
    end
    
    subgraph "API Layer"
        VOController["VOController<br/>/vo/*"]
        Endpoints["API Endpoints<br/>• /vo/list<br/>• /vo/update<br/>• /vo/startBackfill<br/>• /vo/clearCache"]
    end
    
    subgraph "Frontend Layer"
        BroadcastTextHTML["broadcasttext.html"]
        DataTables["DataTables Integration"]
        InlineEditing["Inline Editing"]
        AudioPreview["Audio Preview"]
    end
    
    subgraph "External Data Sources"
        SoundKitDB["SoundKit DBC"]
        SoundKitEntryDB["SoundKitEntry DBC"] 
        CASCListfile["CASC Listfile"]
    end
    
    SoundKitDB --> VOController
    SoundKitEntryDB --> VOController
    CASCListfile --> VOController
    
    SQLiteDB --> Tables
    SQLiteDB --> Caches
    
    VOController --> Endpoints
    VOController --> SQLiteDB
    
    Endpoints --> BroadcastTextHTML
    BroadcastTextHTML --> DataTables
    BroadcastTextHTML --> InlineEditing
    BroadcastTextHTML --> AudioPreview
```

**Sources:** [Controllers/VOController.cs:1-70](), [Services/SQLiteDB.cs:8-119](), [wwwroot/db/broadcasttext.html:40-50]()

## Database Schema and Caching

The voiceover system uses several SQLite tables with corresponding in-memory caches for performance optimization:

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| `wow_creatures` | Creature name storage | `creatureID`, `name`, `LastUpdatedBuild` |
| `wow_broadcasttext` | Broadcast text entries | `broadcastTextID`, `Text_lang`, `SoundKitID0`, `SoundKitID1` |
| `wow_files_creature` | File-to-creature mappings | `fileDataID`, `creature` |
| `wow_displayids_creature` | Display ID relationships | `displayID`, `creatureID` |

### Caching Strategy

```mermaid
graph LR
    subgraph "Memory Caches"
        VOFDIDCache["VOFDIDToCreatureNameCache<br/>Dictionary&lt;int, string&gt;"]
        DisplayCache["displayIDToCreatureIDCache<br/>Dictionary&lt;int, List&lt;int&gt;&gt;"]
        BroadcastCache["broadcastTextCache<br/>Dictionary&lt;int, int&gt;"]
        CreatureCache["creatureCache<br/>Dictionary&lt;int, int&gt;"]
    end
    
    subgraph "Database Tables"
        FilesCreature["wow_files_creature"]
        DisplayCreature["wow_displayids_creature"] 
        BroadcastText["wow_broadcasttext"]
        Creatures["wow_creatures"]
    end
    
    FilesCreature --> VOFDIDCache
    DisplayCreature --> DisplayCache
    BroadcastText --> BroadcastCache
    Creatures --> CreatureCache
```

**Sources:** [Services/SQLiteDB.cs:11-14](), [Services/SQLiteDB.cs:91-119]()

## API Endpoints

### VOController Routes

The `VOController` provides several REST endpoints under the `/vo/` route prefix:

#### `/vo/list` - Voiceover Browse API

Server-side DataTables endpoint that supports filtering and pagination for voiceover data.

**Parameters:**
- `draw` - DataTables draw counter
- `start` - Pagination start index  
- `length` - Number of records per page
- `columns[0][search][value]` - Sound kit ID filter
- `columns[1][search][value]` - File ID or filename filter
- `columns[2][search][value]` - Broadcast text ID or content filter

**Response Structure:**
```json
{
  "draw": 1,
  "recordsTotal": 12500,
  "recordsFiltered": 250,
  "data": [
    [
      "12345",
      "[{\"fileDataID\": 555666, \"name\": \"sound/creature/...\", \"available\": true, \"creatureName\": \"Thrall\", \"addedIn\": 70300}]",
      "[{\"id\": 98765, \"text\": \"For the Horde!\"}]"
    ]
  ]
}
```

**Sources:** [Controllers/VOController.cs:137-236]()

#### `/vo/update` - Creature Name Update

Updates the creature name association for a specific file.

**Parameters:**
- `fileDataID` (uint) - Target file data ID
- `name` (string) - New creature name

**Returns:** Boolean indicating success

**Sources:** [Controllers/VOController.cs:238-243]()

#### `/vo/startBackfill` - Automated Discovery

Initiates automated creature name discovery by analyzing file paths in the CASC listfile.

**Process:**
1. Extracts creature names from `sound/creature/` file paths
2. Matches extracted names against known creature database
3. Updates file-to-creature mappings for matches
4. Reports statistics on additions, conflicts, and skips

**Sources:** [Controllers/VOController.cs:82-135]()

#### `/vo/clearCache` - Cache Management

Clears all in-memory caches, forcing reload from database on next access.

**Sources:** [Controllers/VOController.cs:71-80]()

## Data Flow and Processing

The system processes voiceover data through several interconnected workflows:

```mermaid
flowchart TD
    subgraph "Initialization Phase"
        SoundKitLoad["Load SoundKit DBC<br/>Filter DialogType = 1"]
        SoundKitEntryLoad["Load SoundKitEntry DBC<br/>Build FDID mappings"]
        CacheLoad["Load SQLite Caches"]
    end
    
    subgraph "Request Processing"
        APIRequest["API Request<br/>/vo/list"]
        FilterApply["Apply Column Filters"]
        DataJoin["Join Sound Kits with<br/>Files & Broadcast Text"]
        Paginate["Apply Pagination"]
    end
    
    subgraph "Response Generation"
        VOFileStruct["Build VOFile Structs"]
        BCTextStruct["Build BCText Structs"] 
        JSONSerialize["Serialize to JSON"]
        DataTablesFormat["Format for DataTables"]
    end
    
    subgraph "Updates & Maintenance"
        NameUpdate["Update Creature Names"]
        AutoBackfill["Automated Backfill"]
        CacheRefresh["Cache Refresh"]
    end
    
    SoundKitLoad --> SoundKitEntryLoad
    SoundKitEntryLoad --> CacheLoad
    CacheLoad --> APIRequest
    
    APIRequest --> FilterApply
    FilterApply --> DataJoin
    DataJoin --> Paginate
    
    Paginate --> VOFileStruct
    Paginate --> BCTextStruct
    VOFileStruct --> JSONSerialize
    BCTextStruct --> JSONSerialize
    JSONSerialize --> DataTablesFormat
    
    NameUpdate --> CacheRefresh
    AutoBackfill --> CacheRefresh
```

**Sources:** [Controllers/VOController.cs:18-69](), [Controllers/VOController.cs:139-236]()

## Frontend Integration

The web interface provides comprehensive voiceover browsing and editing capabilities:

### DataTables Integration

The frontend uses server-side DataTables processing with custom column renderers:

- **Column 0:** Sound kit ID with direct filtering
- **Column 1:** File information with play buttons and inline creature name editing
- **Column 2:** Associated broadcast text with ID and content

### Interactive Features

```mermaid
graph LR
    subgraph "User Interactions"
        PlayButton["Audio Play Button<br/>fillPreviewModal()"]
        EditCreature["Inline Creature Edit<br/>Click → Input Field"]
        FilterColumns["Column Filtering<br/>FDID, Filename, Text"]
    end
    
    subgraph "AJAX Operations"
        AudioPreview["Audio Preview Modal"]
        NameUpdate["Name Update API<br/>/vo/update"]
        NamingAPI["Naming API<br/>/naming/singleVO"]
    end
    
    subgraph "UI Updates"
        TableRefresh["Table Cell Update"]
        FilenameUpdate["Filename Display Update"]
        ModalDisplay["Audio Modal Display"]
    end
    
    PlayButton --> AudioPreview
    EditCreature --> NameUpdate
    NameUpdate --> NamingAPI
    FilterColumns --> TableRefresh
    
    AudioPreview --> ModalDisplay
    NamingAPI --> FilenameUpdate
    NameUpdate --> TableRefresh
```

**Sources:** [wwwroot/db/broadcasttext.html:158-254](), [wwwroot/db/broadcasttext.html:87-121]()

### Keyboard Controls

The interface supports several keyboard shortcuts for efficient editing:
- **Enter** - Save creature name changes
- **Escape** - Cancel editing or reset all active edit fields
- **Column filters** - Real-time search across sound kit IDs, file names, and broadcast text

**Sources:** [wwwroot/db/broadcasttext.html:168-174](), [wwwroot/db/broadcasttext.html:202-208]()

## Data Relationships and Queries

The system maintains complex relationships between multiple data sources:

### Key Database Operations

| Operation | Purpose | Implementation |
|-----------|---------|----------------|
| `GetTextToSoundKitIDs()` | Text-to-audio mapping | [Services/SQLiteDB.cs:285-322]() |
| `GetBroadcastTextIDToSoundKitIDs()` | Broadcast text linking | [Services/SQLiteDB.cs:356-378]() |
| `GetSoundKitToBCTextIDs()` | Reverse audio-to-text lookup | [Services/SQLiteDB.cs:380-418]() |
| `SearchBroadcastText()` | Full-text search capability | [Services/SQLiteDB.cs:575-596]() |

### Creature Name Resolution

The system provides multiple pathways for resolving creature names:

1. **Direct FDID lookup** via `getCreatureNameByFileDataID()`
2. **Display ID resolution** via `GetCreatureNameByDisplayID()`
3. **Automated path extraction** via backfill process

**Sources:** [Services/SQLiteDB.cs:598-608](), [Services/SQLiteDB.cs:752-760](), [Controllers/VOController.cs:94-132]()

---

# Page: Frontend Components

# Frontend Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wwwroot/files/index.html](wwwroot/files/index.html)
- [wwwroot/js/modelviewer.js](wwwroot/js/modelviewer.js)
- [wwwroot/mv/index.html](wwwroot/mv/index.html)

</details>



This document covers the web-based frontend interfaces that provide user interaction with wow.tools.local. These components handle file browsing, 3D model viewing, and various specialized data exploration interfaces.

For information about the backend API endpoints that power these interfaces, see [API Reference](#4). For database browsing components specifically, see [Database Browser](#5.3).

## Architecture Overview

The frontend architecture consists of several specialized single-page applications, each serving different data exploration needs. All interfaces share common libraries and styling but implement distinct interaction patterns optimized for their specific use cases.

### Frontend Component Structure

```mermaid
graph TB
    subgraph "Common Frontend Infrastructure"
        Bootstrap["Bootstrap CSS/JS<br/>UI Framework"]
        jQuery["jQuery<br/>DOM Manipulation"]
        DataTables["DataTables<br/>Table Management"]
        FontAwesome["Font Awesome<br/>Icons"]
    end
    
    subgraph "Main Interface Components"
        FileBrowser["index.html<br/>File Browser"]
        ModelViewer["mv/index.html<br/>3D Model Viewer"]
        DBCBrowser["dbc/index.html<br/>Database Browser"]
        BuildsPage["builds/index.html<br/>Build Management"]
        NamingTool["naming.html<br/>Naming Interface"]
        MapViewer["maps/index.html<br/>Map Viewer"]
    end
    
    subgraph "JavaScript Modules"
        FilesJS["files.js<br/>File Operations"]
        ModelViewerJS["modelviewer.js<br/>3D Rendering"]
        MainJS["main.js<br/>Shared Utilities"]
        AnimsJS["anims.js<br/>Animation Data"]
        BufoJS["bufo.js<br/>Buffer Operations"]
    end
    
    Bootstrap --> FileBrowser
    Bootstrap --> ModelViewer
    Bootstrap --> DBCBrowser
    jQuery --> FilesJS
    jQuery --> ModelViewerJS
    DataTables --> FileBrowser
    DataTables --> ModelViewer
    
    FileBrowser --> FilesJS
    ModelViewer --> ModelViewerJS
    ModelViewer --> AnimsJS
    FileBrowser --> MainJS
    ModelViewer --> MainJS
```

Sources: [wwwroot/files/index.html:20-40](), [wwwroot/mv/index.html:20-40](), [wwwroot/js/modelviewer.js:1-50]()

### Client-Side Data Flow

```mermaid
flowchart LR
    subgraph "User Interactions"
        Search["Search Input<br/>#dt-search-0"]
        FileSelect["File Selection<br/>DataTable Rows"]
        ModelLoad["Model Loading<br/>loadModel()"]
        Settings["Settings Forms<br/>localStorage"]
    end
    
    subgraph "Data Processing"
        DataTable["DataTable AJAX<br/>/listfile/files"]
        FileInfo["File Metadata<br/>/listfile/info"]
        ModelData["Model Loading<br/>/casc/fdid"]
        DisplayInfo["Display Data<br/>/dbc/peek/*"]
    end
    
    subgraph "Rendering & Output"
        TableView["File Listing<br/>DataTable render"]
        ModelRender["3D Rendering<br/>WebAssembly Module"]
        PreviewModal["File Preview<br/>#previewModal"]
        Downloads["File Downloads<br/>Direct Links"]
    end
    
    Search --> DataTable
    FileSelect --> FileInfo
    FileSelect --> PreviewModal
    ModelLoad --> ModelData
    ModelLoad --> DisplayInfo
    
    DataTable --> TableView
    ModelData --> ModelRender
    DisplayInfo --> ModelRender
    FileInfo --> Downloads
    
    Settings --> DataTable
    Settings --> ModelRender
```

Sources: [wwwroot/files/index.html:345-370](), [wwwroot/js/modelviewer.js:578-660](), [wwwroot/js/modelviewer.js:231-255]()

## File Browser Interface

The file browser serves as the primary interface for exploring WoW game files, implemented in `index.html` with supporting JavaScript in `files.js`.

### Core Functionality

The interface centers around a DataTables-powered file listing with server-side processing:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| DataTable | File listing with pagination | Server-side processing via `/listfile/files` |
| Search System | Advanced filtering syntax | Client-side parsing with special operators |
| Preview System | In-browser file preview | Modal-based with type detection |
| Download Queue | Bulk file operations | Client-side queue management |

### Search Functionality

The search system supports specialized operators for filtering files:

- `type:extension` - Filter by file type
- `unnamed` - Files without known names
- `encrypted` - Files requiring decryption keys
- `range:start-end` - FileDataID ranges
- `haslookup` - Files with filename hashes

Sources: [wwwroot/files/index.html:115-127]()

### DataTable Configuration

```mermaid
graph TB
    subgraph "DataTable Setup"
        ServerSide["serverSide: true<br/>AJAX Processing"]
        Columns["Column Definitions<br/>FDID, Filename, Lookup, Versions"]
        Rendering["Custom Renderers<br/>Icons, Links, Tooltips"]
        Pagination["Pagination<br/>inputPaging layout"]
    end
    
    subgraph "AJAX Integration"
        Endpoint["/listfile/files<br/>Server Endpoint"]
        Parameters["Request Parameters<br/>search, page, sort"]
        Response["JSON Response<br/>File Data Arrays"]
    end
    
    subgraph "UI Updates"
        URLHash["URL Hash Updates<br/>locationHashChanged()"]
        Popovers["Bootstrap Popovers<br/>Metadata Display"]
        Icons["Status Icons<br/>Encryption, Locale, Usage"]
    end
    
    ServerSide --> Endpoint
    Parameters --> Response
    Response --> Rendering
    Rendering --> URLHash
    Rendering --> Popovers
    Columns --> Icons
```

Sources: [wwwroot/files/index.html:345-569](), [wwwroot/files/index.html:571-593]()

### Modal System

The interface uses Bootstrap modals for various functions:

- **Settings Modal** (`#settingsModal`) - User preferences stored in localStorage
- **Help Modal** (`#helpModal`) - Search syntax documentation  
- **Preview Modal** (`#previewModal`) - File content preview
- **More Info Modal** (`#moreInfoModal`) - Detailed file metadata
- **Content Hash Modal** (`#chashModal`) - Hash-based file lookup

Sources: [wwwroot/files/index.html:85-179]()

## 3D Model Viewer

The model viewer provides WebGL-based 3D rendering of WoW assets, implemented across `mv/index.html` and `modelviewer.js`.

### WebAssembly Integration

The viewer relies on a WebAssembly module for 3D rendering:

```mermaid
graph TB
    subgraph "Module Initialization"
        ModuleSetup["Module Configuration<br/>onRuntimeInitialized"]
        CanvasSetup["Canvas Element<br/>#wowcanvas"]
        URLSetup["URL Configuration<br/>allocateUTF8()"]
        SceneInit["Scene Creation<br/>Module._createWebJsScene()"]
    end
    
    subgraph "Rendering Loop"
        RequestFrame["requestAnimationFrame<br/>renderfunc()"]
        GameLoop["Module._gameloop()<br/>Delta Time Processing"]
        StatsUpdate["Performance Stats<br/>stats.begin/end()"]
    end
    
    subgraph "Asset Loading"
        ModelLoad["Model Loading<br/>Module._setScene()"]
        TextureLoad["Texture Loading<br/>Module._setTextures()"]
        AnimationLoad["Animation Control<br/>Module._setAnimationId()"]
    end
    
    ModuleSetup --> CanvasSetup
    CanvasSetup --> URLSetup
    URLSetup --> SceneInit
    SceneInit --> RequestFrame
    RequestFrame --> GameLoop
    GameLoop --> StatsUpdate
    StatsUpdate --> RequestFrame
    
    ModelLoad --> GameLoop
    TextureLoad --> GameLoop
    AnimationLoad --> GameLoop
```

Sources: [wwwroot/js/modelviewer.js:3-10](), [wwwroot/js/modelviewer.js:231-255](), [wwwroot/js/modelviewer.js:443-465]()

### Model Loading System

The model loading system handles different asset types:

```javascript
// M2 Models (creatures, props)
Module._setScene(0, ptrName, -1);
Module._setSceneFileDataId(0, Current.fileDataID, -1);

// WMO Models (buildings, dungeons)  
Module._setScene(1, ptrName, -1);
Module._setSceneFileDataId(1, Current.fileDataID, -1);

// ADT Terrain
Module._setScene(2, ptrName, -1);
Module._setSceneFileDataId(2, Current.fileDataID, -1);
```

Sources: [wwwroot/js/modelviewer.js:618-658]()

### Display ID Management

The viewer supports both legacy texture arrays and modern DisplayID-based appearance systems:

```mermaid
flowchart LR
    subgraph "Display ID Resolution"
        CreatureDisplayInfo["/dbc/peek/CreatureDisplayInfo<br/>CDI Lookup"]
        ItemDisplayInfo["/dbc/peek/ItemDisplayInfo<br/>IDI Lookup"]
        ModelFileData["/dbc/peek/ModelFileData<br/>Resource Mapping"]
    end
    
    subgraph "Asset Resolution"
        TextureFileData["/dbc/peek/TextureFileData<br/>Material Resources"]
        ParticleColor["/dbc/peek/ParticleColor<br/>Effect Colors"]
        GeosetData["/dbc/find/CreatureDisplayInfoGeosetData<br/>Mesh Visibility"]
    end
    
    subgraph "Rendering Application"
        SetTextures["setModelTextures()<br/>Texture Array"]
        SetGeosets["updateEnabledGeosets()<br/>Mesh Array"]
        SetParticles["Module._setReplaceParticleColors()<br/>Effect Colors"]
    end
    
    CreatureDisplayInfo --> TextureFileData
    ItemDisplayInfo --> TextureFileData
    ModelFileData --> TextureFileData
    CreatureDisplayInfo --> ParticleColor
    CreatureDisplayInfo --> GeosetData
    
    TextureFileData --> SetTextures
    ParticleColor --> SetParticles  
    GeosetData --> SetGeosets
```

Sources: [wwwroot/js/modelviewer.js:668-789](), [wwwroot/js/modelviewer.js:1077-1199]()

### Control Interface

The model viewer provides several control interfaces:

| Control Type | Purpose | Implementation |
|--------------|---------|----------------|
| Animation Select | Animation playback | `#animationSelect` with animation IDs |
| Skin Select | Texture/Display selection | `#skinSelect` with DisplayID options |
| Geoset Controls | Mesh visibility | Dynamic form generation |
| Texture Override | Manual texture assignment | Form inputs for each texture slot |
| Screenshot Combos | Batch screenshot generation | Automated texture/geoset combinations |

Sources: [wwwroot/mv/index.html:109-151](), [wwwroot/js/modelviewer.js:336-441]()

## Common Frontend Patterns

### Settings Management

Both interfaces use localStorage for persistent settings:

```javascript
// Settings loading pattern
function loadSettings() {
    var storedValue = localStorage.getItem('settings[key]');
    if (storedValue) {
        Settings.key = (storedValue == "1");
    }
    document.getElementById("checkboxId").checked = Settings.key;
}

// Settings saving pattern  
function saveSettings() {
    if (document.getElementById("checkboxId").checked) {
        localStorage.setItem('settings[key]', '1');
    } else {
        localStorage.setItem('settings[key]', '0');
    }
}
```

Sources: [wwwroot/files/index.html:235-318](), [wwwroot/js/modelviewer.js:66-170]()

### AJAX Error Handling

Standard error handling pattern across interfaces:

```javascript
$.ajax({
    url: endpoint,
    data: parameters
})
.done(function(data) {
    // Success handling
})
.fail(function(xhr, status, error) {
    // Error handling
});
```

Sources: [wwwroot/js/modelviewer.js:591-659](), [wwwroot/js/modelviewer.js:872-934]()

### URL State Management

Both main interfaces maintain URL state for bookmarking and navigation:

```javascript
// URL hash updates
var url = "search=" + searchString + "&page=" + pageNumber;
window.location.hash = url;

// Hash change handling
window.onhashchange = function() {
    var params = parseHashParameters();
    updateInterfaceState(params);
};
```

Sources: [wwwroot/files/index.html:580-587](), [wwwroot/files/index.html:604-641]()

### Performance Monitoring

The model viewer includes performance monitoring via the Stats library:

```javascript
var stats = new Stats();
stats.showPanel(1); // FPS panel

// In render loop
function renderfunc(now) {
    stats.begin();
    // Rendering operations
    stats.end();
    requestAnimationFrame(renderfunc);
}
```

Sources: [wwwroot/js/modelviewer.js:59-80](), [wwwroot/js/modelviewer.js:443-465]()

---

# Page: File Browser Interface

# File Browser Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wwwroot/files/index.html](wwwroot/files/index.html)
- [wwwroot/js/files.js](wwwroot/js/files.js)

</details>



The File Browser Interface serves as the primary web-based frontend for exploring, searching, and downloading World of Warcraft game files from CASC archives. This interface provides a comprehensive data table view of files with advanced search capabilities, preview functionality, and batch download operations. For information about the underlying file access APIs, see [CASC API](#4.1). For details about the model viewer component, see [3D Model Viewer](#5.2).

## Interface Architecture

The file browser is built around a server-side DataTables implementation that communicates with the backend listfile and CASC APIs to provide real-time file browsing capabilities.

```mermaid
graph TB
    subgraph "Frontend Components"
        IndexHTML["index.html<br/>Main Interface"]
        FilesJS["files.js<br/>JavaScript Logic"]
        DataTable["DataTables Component<br/>#files table"]
        SearchBox["Search Input<br/>#dt-search-0"]
        ButtonPanel["Control Buttons<br/>#files_buttons"]
        PreviewPane["Preview Pane<br/>#files_preview"]
    end
    
    subgraph "Modal Dialogs"
        SettingsModal["Settings Modal<br/>#settingsModal"]
        HelpModal["Help Modal<br/>#helpModal"]
        PreviewModal["Preview Modal<br/>#previewModal"]
        InfoModal["More Info Modal<br/>#moreInfoModal"]
    end
    
    subgraph "Backend APIs"
        ListfileAPI["/listfile/files<br/>DataTables Endpoint"]
        CASCFileAPI["/casc/fdid<br/>File Download"]
        PreviewAPI["/casc/json<br/>File Preview"]
        InfoAPI["/casc/moreInfo<br/>File Details"]
    end
    
    IndexHTML --> DataTable
    IndexHTML --> ButtonPanel
    IndexHTML --> PreviewPane
    FilesJS --> DataTable
    FilesJS --> SearchBox
    DataTable --> ListfileAPI
    ButtonPanel --> CASCFileAPI
    PreviewPane --> PreviewAPI
    InfoModal --> InfoAPI
    
    style DataTable fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ListfileAPI fill:#e1f5fe,stroke:#01579b,stroke-width:2px
```

**Sources:** [wwwroot/files/index.html:1-180](), [wwwroot/js/files.js:1-50]()

## DataTable Configuration

The core of the interface is a server-side DataTable that handles pagination, sorting, and searching through the backend API.

```mermaid
graph LR
    subgraph "DataTable Structure"
        FDID["FDID Column<br/>targets: 0"]
        Filename["Filename Column<br/>targets: 1"]
        Lookup["Lookup Column<br/>targets: 2"]
        Versions["Versions Column<br/>targets: 3"]
        Type["Type Column<br/>targets: 4"]
        Info["Info Button<br/>targets: 5"]
        Preview["Preview Button<br/>targets: 6"]
    end
    
    subgraph "Column Renderers"
        FilenameRenderer["cellData renderer<br/>background coloring"]
        LookupRenderer["monospace display<br/>Settings.showFileLookup"]
        VersionsRenderer["download links<br/>encryption status"]
        TypeRenderer["file extension<br/>Settings.showFileType"]
        InfoRenderer["fillModal function"]
        PreviewRenderer["fillPreviewModal function"]
    end
    
    FDID --> FilenameRenderer
    Filename --> FilenameRenderer
    Lookup --> LookupRenderer
    Versions --> VersionsRenderer
    Type --> TypeRenderer
    Info --> InfoRenderer
    Preview --> PreviewRenderer
    
    style FDID fill:#f0f0f0,stroke:#333,stroke-width:1px
    style Filename fill:#f0f0f0,stroke:#333,stroke-width:1px
```

**Sources:** [wwwroot/files/index.html:345-569](), [wwwroot/files/index.html:374-567]()

## Search System

The interface implements a sophisticated search system with special syntax for advanced filtering operations.

### Search Syntax

| Syntax | Purpose | Example |
|--------|---------|---------|
| `type:extension` | Filter by file type | `type:m2` |
| `unnamed` | Files without filenames | `unnamed` |
| `haslookup` | Files with lookup hashes | `haslookup` |
| `encrypted` | All encrypted files | `encrypted` |
| `encrypted:KEY` | Files encrypted with specific key | `encrypted:SOMEKEY` |
| `knownkey` | Files with known encryption keys | `knownkey` |
| `unknownkey` | Files with unknown encryption keys | `unknownkey` |
| `range:start-end` | Search within FileDataID range | `range:1000-2000` |

Multiple search terms can be combined using commas: `unnamed,type:wmo`

**Sources:** [wwwroot/files/index.html:115-127]()

```mermaid
flowchart TD
    SearchInput["Search Input<br/>#dt-search-0"]
    ParseSearch["Search Parser<br/>Backend Logic"]
    FilterTypes["Filter Types"]
    
    subgraph "Filter Categories"
        TypeFilter["type: filter"]
        NameFilter["unnamed filter"]
        EncryptFilter["encrypted filters"]
        LookupFilter["haslookup filter"]
        RangeFilter["range: filter"]
    end
    
    SearchInput --> ParseSearch
    ParseSearch --> FilterTypes
    FilterTypes --> TypeFilter
    FilterTypes --> NameFilter
    FilterTypes --> EncryptFilter
    FilterTypes --> LookupFilter
    FilterTypes --> RangeFilter
    
    TypeFilter --> DataTableRefresh["DataTable.draw()"]
    NameFilter --> DataTableRefresh
    EncryptFilter --> DataTableRefresh
    LookupFilter --> DataTableRefresh
    RangeFilter --> DataTableRefresh
```

**Sources:** [wwwroot/files/index.html:612-637](), [wwwroot/js/files.js:406-409]()

## File Operations

### Download Queue System

The interface supports both individual file downloads and batch operations through a queue system managed in localStorage.

```mermaid
graph TB
    subgraph "Download Actions"
        SingleDL["Single Download<br/>Direct link click"]
        QueueDL["Queue Download<br/>Alt/Shift + click"]
        BatchDL["Batch Download<br/>Download selected files"]
    end
    
    subgraph "Queue Management"
        AddToQueue["addFileToDownloadQueue()<br/>files.js:61-92"]
        ShowButtons["showButtons()<br/>files.js:94-98"]
        UpdateButton["updateButton()<br/>files.js:100-104"]
        ResetQueue["resetQueue()<br/>files.js:106-114"]
    end
    
    subgraph "Storage"
        LocalStorage["localStorage<br/>queue[fdids]"]
        QueueButton["Download Button<br/>#multipleFileDLButton"]
    end
    
    SingleDL --> CASCDownload["/casc/fdid endpoint"]
    QueueDL --> AddToQueue
    AddToQueue --> LocalStorage
    AddToQueue --> UpdateButton
    UpdateButton --> QueueButton
    BatchDL --> ZipEndpoint["/casc/zip/fdids endpoint"]
    
    style AddToQueue fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LocalStorage fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
```

**Sources:** [wwwroot/js/files.js:1-24](), [wwwroot/js/files.js:61-120]()

### Control Button Functions

The interface provides several utility functions accessed through control buttons:

| Button | Function | API Endpoint |
|--------|----------|--------------|
| Analyze unknown files | `analyzeFiles()` | `/casc/analyzeUnknown` |
| Update listfile | `updateListfile()` | `/casc/updateListfile` |
| Export listfile | `exportListfile()` | `/casc/exportListfile` |
| Update TACTKeys | `updateTACTKeys()` | `/casc/updateTACTKeys` |
| Extract all | `extractSearch()` | `/listfile/extractFiles` |

**Sources:** [wwwroot/files/index.html:198-234](), [wwwroot/files/index.html:44-61]()

## Preview System

The file browser includes an integrated preview system that supports multiple file types and can operate in both modal and side-panel modes.

```mermaid
graph TB
    subgraph "Preview Modes"
        ModalPreview["Modal Preview<br/>#previewModal"]
        PanePreview["Side Pane Preview<br/>#files_preview"]
        ToggleButton["Toggle Button<br/>#togglePreviewWindow"]
    end
    
    subgraph "Supported File Types"
        AudioFiles["Audio: mp3, ogg<br/>HTML5 audio element"]
        ImageFiles["Images: blp<br/>Canvas rendering"]
        ModelFiles["Models: m2, wmo<br/>Iframe to modelviewer"]
        TextFiles["Text: lua, txt, srt<br/>Syntax highlighted code"]
        DataFiles["Data: bls<br/>JSON display"]
    end
    
    subgraph "Preview Functions"
        FillPreview["fillPreviewModal()<br/>files.js:212-293"]
        TogglePane["togglePreviewPane()<br/>files.js:26-59"]
        RenderBLP["renderBLPToCanvasElement()<br/>js-blp.js"]
    end
    
    ToggleButton --> TogglePane
    TogglePane --> ModalPreview
    TogglePane --> PanePreview
    
    FillPreview --> AudioFiles
    FillPreview --> ImageFiles
    FillPreview --> ModelFiles
    FillPreview --> TextFiles
    FillPreview --> DataFiles
    
    ImageFiles --> RenderBLP
    ModelFiles --> ModelViewerIframe["/mv/ iframe"]
    
    style FillPreview fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TogglePane fill:#fff3e0,stroke:#e65100,stroke-width:2px
```

**Sources:** [wwwroot/js/files.js:212-293](), [wwwroot/js/files.js:26-59](), [wwwroot/files/index.html:551-563]()

## Settings and Customization

The interface provides user-configurable display options stored in localStorage:

```mermaid
graph LR
    subgraph "Settings"
        ShowLookup["showFileLookup<br/>Lookup column visibility"]
        ShowType["showFileType<br/>Type column visibility"]
        ShowBranch["showFileBranch<br/>Branch in versions"]
        ShowTree["showFileTree<br/>File tree view"]
    end
    
    subgraph "Storage Functions"
        LoadSettings["loadSettings()<br/>index.html:235-290"]
        SaveSettings["saveSettings()<br/>index.html:292-318"]
        LocalStorageAPI["localStorage API"]
    end
    
    subgraph "UI Updates"
        ColumnVisibility["DataTable columnDefs"]
        TreeDisplay["Tree panel toggle"]
    end
    
    LoadSettings --> LocalStorageAPI
    SaveSettings --> LocalStorageAPI
    ShowLookup --> ColumnVisibility
    ShowType --> ColumnVisibility
    ShowTree --> TreeDisplay
    
    style LoadSettings fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LocalStorageAPI fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
```

**Sources:** [wwwroot/files/index.html:235-318](), [wwwroot/files/index.html:437-444](), [wwwroot/files/index.html:519-523]()

## URL State Management

The interface maintains browsing state in the URL hash for bookmarking and sharing:

```mermaid
flowchart LR
    URLHash["URL Hash<br/>location.hash"]
    StateParams["State Parameters"]
    
    subgraph "URL Parameters"
        SearchParam["search=query"]
        PageParam["page=number"]
        SortParam["sort=column"]
        DescParam["desc=direction"]
        BuildParam["build=config"]
    end
    
    subgraph "Event Handlers"
        HashChange["locationHashChanged()<br/>index.html:604-638"]
        TableDraw["DataTable draw event<br/>index.html:571-591"]
    end
    
    URLHash --> StateParams
    StateParams --> SearchParam
    StateParams --> PageParam
    StateParams --> SortParam
    StateParams --> DescParam
    StateParams --> BuildParam
    
    HashChange --> DataTableUpdate["DataTable state sync"]
    TableDraw --> URLUpdate["URL hash update"]
    
    style HashChange fill:#f9f9f9,stroke:#333,stroke-width:2px
    style URLHash fill:#e1f5fe,stroke:#01579b,stroke-width:2px
```

**Sources:** [wwwroot/files/index.html:571-591](), [wwwroot/files/index.html:604-638](), [wwwroot/files/index.html:640]()

---

# Page: 3D Model Viewer

# 3D Model Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wwwroot/js/modelviewer.js](wwwroot/js/modelviewer.js)
- [wwwroot/mv/index.html](wwwroot/mv/index.html)

</details>



## Purpose and Scope

The 3D Model Viewer is a WebGL-based component that provides real-time visualization of World of Warcraft 3D assets including character models (M2), building models (WMO), and terrain (ADT). It integrates with the CASC service to load game files and provides interactive controls for textures, animations, and model variants. The viewer runs in the browser using WebAssembly technology and offers both standalone and embedded viewing modes.

For information about the file browsing interface that feeds models to this viewer, see [File Browser Interface](#5.1). For database browsing of model metadata, see [Database Browser](#5.3).

## Architecture Overview

The model viewer consists of a WebAssembly-based rendering engine controlled by JavaScript, integrated with the backend CASC and DBC services for data access.

```mermaid
graph TB
    subgraph "Frontend Layer"
        HTML["index.html<br/>Main Interface"]
        ModelViewerJS["modelviewer.js<br/>Main Controller"]
        StatsJS["Stats.js<br/>Performance Monitor"]
        Canvas["wowcanvas<br/>WebGL Canvas"]
    end
    
    subgraph "WebAssembly Layer"
        WASMModule["Module<br/>Emscripten Runtime"]
        RenderEngine["WebWowViewerCpp<br/>3D Rendering Engine"]
        SceneManager["Scene Management<br/>Model Loading"]
    end
    
    subgraph "Backend APIs"
        CASCService["/casc/*<br/>File Access"]
        DBCService["/dbc/*<br/>Database Queries"]
        ListfileService["/listfile/*<br/>File Metadata"]
    end
    
    subgraph "Data Sources"
        GameFiles["WoW Game Files<br/>M2, WMO, ADT"]
        DBCFiles["Database Files<br/>Display Info, Textures"]
        Textures["Texture Files<br/>BLP Images"]
    end
    
    HTML --> ModelViewerJS
    ModelViewerJS --> WASMModule
    ModelViewerJS --> StatsJS
    WASMModule --> RenderEngine
    RenderEngine --> Canvas
    ModelViewerJS --> CASCService
    ModelViewerJS --> DBCService
    ModelViewerJS --> ListfileService
    CASCService --> GameFiles
    DBCService --> DBCFiles
    CASCService --> Textures
    
    style WASMModule fill:#f9f,stroke:#333,stroke-width:2px
    style RenderEngine fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: [wwwroot/mv/index.html](), [wwwroot/js/modelviewer.js:1-50]()

## Model Types and Loading Process

The viewer supports three primary model types, each with distinct loading and rendering characteristics:

| Model Type | File Extension | Use Case | Camera Type | Controls Available |
|------------|---------------|----------|-------------|-------------------|
| M2 | .m2 | Creatures, props, foliage | Rotational | Textures, animations, geosets |
| WMO | .wmo | Buildings, dungeons, raids | Free-roam | View only |
| ADT | .adt | Terrain tiles | Free-roam | View only |

```mermaid
flowchart TD
    Start["loadModel(type, filedataid)"] --> GetFilename["/listfile/info API<br/>Resolve filename"]
    GetFilename --> UpdateURL["updateURLs()<br/>Set CASC endpoints"]
    UpdateURL --> CheckType{"Model Type?"}
    
    CheckType -->|M2| LoadM2["Module._setScene(0, filename, -1)<br/>or Module._setSceneFileDataId(0, fdid, -1)"]
    CheckType -->|WMO| LoadWMO["Module._setScene(1, filename, -1)<br/>or Module._setSceneFileDataId(1, fdid, -1)"]
    CheckType -->|ADT| LoadADT["Module._setScene(2, filename, -1)<br/>or Module._setSceneFileDataId(2, fdid, -1)"]
    
    LoadM2 --> ShowControls["Show texture/animation controls"]
    LoadWMO --> HideControls["Hide controls"]
    LoadADT --> HideControls
    
    ShowControls --> LoadDisplayInfo{"Settings.newDisplayInfo?"}
    LoadDisplayInfo -->|true| LoadModelDisplays["loadModelDisplays()<br/>Query CreatureDisplayInfo/ItemDisplayInfo"]
    LoadDisplayInfo -->|false| LoadModelTextures["loadModelTextures()<br/>Query texture mappings"]
    
    LoadModelDisplays --> SetupUI["Setup skin selection UI"]
    LoadModelTextures --> SetupUI
    SetupUI --> EnableCallbacks["Setup animation/geoset callbacks"]
```

Sources: [wwwroot/js/modelviewer.js:578-661](), [wwwroot/js/modelviewer.js:612-658]()

## User Interface Components

The viewer interface consists of several overlapping panels that provide different control mechanisms:

```mermaid
graph TB
    subgraph "Main Interface"
        Navbar["navbar<br/>Top navigation"]
        Sidebar["js-sidebar<br/>File browser overlay"]
        Canvas["wowcanvas<br/>3D viewport"]
        SidebarButton["js-sidebar-button<br/>Hamburger menu"]
    end
    
    subgraph "Model Controls"
        ModelControl["js-model-control<br/>Model settings panel"]
        Controls["js-controls<br/>Animation/skin selection"]
        ModelControlButton["modelControlButton<br/>Toggle control panel"]
    end
    
    subgraph "Control Tabs"
        TexturesTab["#textures<br/>Texture slot editor"]
        GeosetsTab["#geosets<br/>Mesh variant selector"]
        ScreenshotsTab["#screenshots<br/>Batch screenshot tool"]
    end
    
    subgraph "Modals"
        SettingsModal["settingsModal<br/>Viewer configuration"]
        HelpModal["helpModal<br/>Documentation"]
    end
    
    subgraph "Dynamic Elements"
        AnimationSelect["animationSelect<br/>Animation dropdown"]
        SkinSelect["skinSelect<br/>Display variant dropdown"]
        TextureForm["textureForm<br/>Generated texture inputs"]
        GeosetSelections["geosetSelection-*<br/>Generated geoset dropdowns"]
    end
    
    Canvas --> ModelControl
    Canvas --> Controls
    SidebarButton --> Sidebar
    ModelControlButton --> ModelControl
    ModelControl --> TexturesTab
    ModelControl --> GeosetsTab
    ModelControl --> ScreenshotsTab
    Controls --> AnimationSelect
    Controls --> SkinSelect
    TexturesTab --> TextureForm
    GeosetsTab --> GeosetSelections
```

Sources: [wwwroot/mv/index.html:63-156](), [wwwroot/js/modelviewer.js:20-28](), [wwwroot/js/modelviewer.js:263-334]()

## Texture and Material System

The texture system handles both legacy texture mappings and modern DisplayInfo-based material assignments:

```mermaid
flowchart LR
    subgraph "Display Info System"
        CreatureDisplay["CreatureDisplayInfo<br/>Creature appearances"]
        ItemDisplay["ItemDisplayInfo<br/>Item appearances"] 
        MaterialRes["TextureFileData<br/>Material resources"]
    end
    
    subgraph "Texture Assignment"
        TextureSlots["NUM_TEXTURE_SLOTS = 27<br/>Configurable slots"]
        SlotMapping["Texture slot mapping<br/>11,12,13,5 for creatures<br/>2,3,4,24 for items"]
    end
    
    subgraph "Rendering"
        WASMTextures["Module._setTextures()<br/>Pass to WebAssembly"]
        MaterialMap["materialResourceMap<br/>Cache material lookups"]
        FilenameMap["filenameMap<br/>Cache texture names"]
    end
    
    CreatureDisplay --> SlotMapping
    ItemDisplay --> MaterialRes
    MaterialRes --> SlotMapping
    SlotMapping --> TextureSlots
    TextureSlots --> WASMTextures
    MaterialRes --> MaterialMap
    TextureSlots --> FilenameMap
```

Sources: [wwwroot/js/modelviewer.js:1-1](), [wwwroot/js/modelviewer.js:691-787](), [wwwroot/js/modelviewer.js:1227-1243]()

## Animation and Geoset Control

The viewer provides dynamic control over model animations and geoset variants:

### Animation System
The `animationArrayCallback` function receives available animations from the WebAssembly module and populates the animation selector with named animations from the `animationNames` mapping.

### Geoset System  
The `meshIdArrayCallback` function processes available mesh variants and creates dynamic dropdown controls grouped by geoset family (calculated as `Math.round(meshID / 100)`).

```mermaid
graph LR
    subgraph "WASM Callbacks"
        AnimCallback["animationArrayCallback<br/>Receive animation list"]
        MeshCallback["meshIdArrayCallback<br/>Receive geoset list"]
    end
    
    subgraph "UI Generation"
        AnimSelect["animationSelect<br/>Dropdown population"]
        GeosetControls["Dynamic geoset dropdowns<br/>geosetSelection-{group}"]
    end
    
    subgraph "User Interaction"
        AnimChange["Animation selection<br/>Module._setAnimationId()"]
        GeosetChange["Geoset selection<br/>updateEnabledGeosets()"]
    end
    
    subgraph "WASM Commands"
        SetAnim["Module._setAnimationId(id)"]
        SetMeshes["Module._setMeshIdArray(buffer, length)"]
    end
    
    AnimCallback --> AnimSelect
    MeshCallback --> GeosetControls
    AnimSelect --> AnimChange
    GeosetControls --> GeosetChange
    AnimChange --> SetAnim
    GeosetChange --> SetMeshes
```

Sources: [wwwroot/js/modelviewer.js:336-368](), [wwwroot/js/modelviewer.js:370-441](), [wwwroot/js/modelviewer.js:549-552](), [wwwroot/js/modelviewer.js:1201-1209]()

## Backend Integration

The model viewer integrates with multiple backend services to load model data and metadata:

### API Endpoints Used

| Endpoint | Purpose | Response Format |
|----------|---------|-----------------|
| `/casc/buildname` | Get current build version | Plain text |
| `/casc/fname` | Load file by filename | Binary data |
| `/casc/fdid` | Load file by FileDataID | Binary data |
| `/listfile/info` | Get filename for FileDataID | Plain text |
| `/dbc/peek/{table}` | Get single database row | JSON |
| `/dbc/find/{table}` | Find matching database rows | JSON array |
| `/dbc/texture/{fdid}` | Get legacy texture mappings | JSON object |

### Display Info Integration
The `loadModelDisplays` function queries both creature and item display databases to find all valid appearances for a model:

```mermaid
sequenceDiagram
    participant UI as "Model Viewer"
    participant API as "Backend APIs"
    participant DBC as "Database Files"
    
    UI->>API: GET /dbc/find/CreatureModelData/?col=FileDataID&val={fdid}
    API->>DBC: Query CreatureModelData
    DBC-->>API: Model metadata rows
    API-->>UI: JSON array
    
    loop For each CreatureModelData row
        UI->>API: GET /dbc/find/CreatureDisplayInfo/?col=ModelID&val={modelId}
        API->>DBC: Query CreatureDisplayInfo
        DBC-->>API: Display info rows
        API-->>UI: JSON array
    end
    
    UI->>API: GET /dbc/peek/ModelFileData/?col=FileDataID&val={fdid}
    API->>DBC: Query ModelFileData
    DBC-->>API: Model resources data
    API-->>UI: JSON object
    
    UI->>API: GET /dbc/find/ItemDisplayInfo/?col=ModelResourcesID[0]&val={resourceId}
    API->>DBC: Query ItemDisplayInfo
    DBC-->>API: Item display rows
    API-->>UI: JSON array
```

Sources: [wwwroot/js/modelviewer.js:668-789](), [wwwroot/js/modelviewer.js:791-854](), [wwwroot/js/modelviewer.js:1077-1199]()

## Technical Implementation Details

### WebAssembly Integration
The viewer uses Emscripten to compile a C++ rendering engine to WebAssembly. The `Module` object provides the interface between JavaScript and the compiled code:

- `Module._createWebJsScene()` - Initialize the 3D scene
- `Module._gameloop()` - Main rendering loop  
- `Module._setScene()` / `Module._setSceneFileDataId()` - Load models
- `Module._setTextures()` - Update texture assignments
- `Module._createScreenshot()` - Generate screenshots

### Performance Monitoring
The viewer integrates `Stats.js` to display FPS, frame time, and memory usage when enabled in settings.

### Settings Management
User preferences are persisted to `localStorage` with keys like `settings[showFPS]`, `settings[customClearColor]`, etc. The `loadSettings()` and `saveSettings()` functions handle persistence.

### Export Functionality
The `exportScene()` function triggers glTF export for M2 models via `Module._startExport()`.

Sources: [wwwroot/js/modelviewer.js:3-10](), [wwwroot/js/modelviewer.js:231-465](), [wwwroot/js/modelviewer.js:66-170](), [wwwroot/js/modelviewer.js:1258-1262]()

---

# Page: Database Browser

# Database Browser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wwwroot/dbc/diff.html](wwwroot/dbc/diff.html)
- [wwwroot/dbc/index.html](wwwroot/dbc/index.html)
- [wwwroot/dbc/info.html](wwwroot/dbc/info.html)
- [wwwroot/maps/index.html](wwwroot/maps/index.html)

</details>



The Database Browser provides a web-based interface for exploring World of Warcraft's DBC/DB2 database files. It enables users to browse game database tables, view their contents with proper field definitions, search across data, compare versions between builds, and export data in various formats. The browser integrates with the backend DBC management system to provide real-time access to database content with hotfix support.

For information about the backend database management system, see [Database Management](#3.3). For details about the database comparison API endpoints, see [Database API](#4.4).

## Main Interface Architecture

The Database Browser is centered around the main interface at [wwwroot/dbc/index.html:1-255]() and consists of several key components that work together to provide database exploration capabilities.

```mermaid
graph TB
    subgraph "Main Interface"
        FileFilter["fileFilter<br/>DB2 Table Selector"]
        BuildFilter["buildFilter<br/>Build/Version Selector"] 
        HotfixToggle["hotfixToggle<br/>Hotfix Enable/Disable"]
        DataTable["dbtable<br/>DataTables Display"]
    end
    
    subgraph "Action Controls"
        DownloadCSV["downloadCSVButton<br/>CSV Export"]
        DownloadDB2["downloadDB2Link<br/>Raw DB2 Export"]
        GlobalSearch["globalSearchButton<br/>Cross-table Search"]
        Compare["compareButton<br/>Version Comparison"]
        Settings["settingsModal<br/>User Preferences"]
    end
    
    subgraph "Search Features"
        FKSearch["foreignKeySearchModal<br/>FK Relationship Search"]
        GlobalModal["globalSearchModal<br/>Global Value Search"]
        TableFilters["Column Filters<br/>Per-column Filtering"]
    end
    
    FileFilter --> DataTable
    BuildFilter --> DataTable
    HotfixToggle --> DataTable
    DataTable --> TableFilters
    GlobalSearch --> GlobalModal
    FKSearch --> GlobalModal
    Settings --> FileFilter
    Settings --> DataTable
```

Sources: [wwwroot/dbc/index.html:43-87](), [wwwroot/dbc/index.html:89-249]()

## Data Loading and Display Flow

The Database Browser follows a specific data flow pattern to load and display database content, handling table selection, build filtering, and data rendering.

```mermaid
flowchart TD
    UserSelect["User Selects Table"] --> RefreshFiles["refreshFiles()<br/>Load Available DB2s"]
    RefreshFiles --> PopulateDropdown["Populate fileFilter<br/>with DB2 names"]
    PopulateDropdown --> RefreshVersions["refreshVersions()<br/>Load Build Versions"]
    RefreshVersions --> LoadTable["loadTable()<br/>Load Table Data"]
    
    LoadTable --> HeaderAPI["/dbc/header API<br/>Get Column Definitions"]
    LoadTable --> DataAPI["/dbc/{name} API<br/>Get Table Data"]
    
    HeaderAPI --> ProcessHeaders["Process Headers<br/>FK Relations & Comments"]
    DataAPI --> ProcessData["Process Data<br/>Apply Hotfixes"]
    
    ProcessHeaders --> RenderTable["Render DataTable<br/>with Columns"]
    ProcessData --> RenderTable
    
    RenderTable --> EnableFilters["Enable Column Filters<br/>if configured"]
    RenderTable --> ApplyTooltips["Apply Tooltips<br/>& FK Links"]
```

Sources: [wwwroot/dbc/index.html:534-564](), [wwwroot/dbc/index.html:566-645](), [wwwroot/dbc/index.html:888-1100]()

## Search and Filtering Capabilities

The Database Browser provides multiple search mechanisms for finding data across database tables and within specific tables.

| Feature | Function | API Endpoint | Description |
|---------|----------|--------------|-------------|
| Global Search | `globalDBSearch()` | `/dbc/find/?name={table}&value={term}` | Search across all DB2 tables for a value |
| Foreign Key Search | `fkDBSearch()` | `/dbc/find/{table}?col={column}&val={value}` | Find related records via FK relationships |
| Column Filters | `toggleFilters()` | Client-side DataTables | Per-column text filtering |
| Table Search | DataTables built-in | Client-side | Standard table search within current view |

The filtering system integrates with DataTables to provide real-time search capabilities:

```mermaid
graph LR
    subgraph "Search Types"
        Global["globalSearchModal<br/>Cross-table Search"]
        FK["foreignKeySearchModal<br/>FK Relationship Search"] 
        Column["Column Filters<br/>Per-field Filtering"]
        Standard["DataTables Search<br/>Table-wide Search"]
    end
    
    subgraph "Search Processing"
        GlobalFunc["globalDBSearch()<br/>Batch API Calls"]
        FKFunc["fkDBSearch()<br/>Related Table Lookup"]
        FilterFunc["toggleFilters()<br/>Dynamic Filter UI"]
    end
    
    subgraph "Result Display"
        TabResults["Tabbed Results<br/>Multiple Tables"]
        InlineResults["Inline Highlighting<br/>Current Table"]
        FilteredView["Filtered DataTable<br/>Reduced Rows"]
    end
    
    Global --> GlobalFunc --> TabResults
    FK --> FKFunc --> TabResults  
    Column --> FilterFunc --> FilteredView
    Standard --> FilteredView
```

Sources: [wwwroot/dbc/index.html:672-886](), [wwwroot/dbc/index.html:466-510](), [wwwroot/dbc/index.html:182-249]()

## Export and Data Management

The Database Browser supports multiple export formats and data management operations, providing both individual table exports and bulk operations.

| Export Type | Element ID | API Endpoint | Format |
|-------------|------------|--------------|--------|
| CSV Export | `downloadCSVButton` | `/dbc/export/?name={table}&build={build}` | Comma-separated values |
| Raw DB2 | `downloadDB2Link` | `/dbc/export/db2/?tableName={table}&fullBuild={build}` | Binary DB2 file |
| Bulk CSV | `downloadallCSVLink` | `/dbc/export/all/?build={build}` | ZIP archive of all tables |

The export functionality integrates with the hotfix system and build selection:

```mermaid
graph TB
    subgraph "Export Controls"
        CSVBtn["downloadCSVButton<br/>Individual CSV"]
        DB2Btn["downloadDB2Link<br/>Raw Binary"]
        BulkBtn["downloadallCSVLink<br/>All Tables ZIP"]
    end
    
    subgraph "Export Processing"
        BuildURL["buildURL()<br/>Generate Export URL"]
        HotfixCheck["Check hotfixToggle<br/>Include Hotfixes"]
        APICall["Backend Export API<br/>Generate Files"]
    end
    
    subgraph "Data Sources"
        CurrentTable["Selected Table<br/>Current Build"]
        HotfixData["Hotfix Manager<br/>Applied Changes"]
        AllTables["All DB2s<br/>Current Build"]
    end
    
    CSVBtn --> BuildURL
    DB2Btn --> BuildURL
    BulkBtn --> BuildURL
    BuildURL --> HotfixCheck
    HotfixCheck --> APICall
    
    CurrentTable --> APICall
    HotfixData --> APICall
    AllTables --> APICall
```

Sources: [wwwroot/dbc/index.html:50-57](), [wwwroot/dbc/index.html:902-918](), [wwwroot/dbc/index.html:512-532]()

## Database Version Comparison

The Database Browser includes a dedicated comparison interface at [wwwroot/dbc/diff.html:1-405]() for analyzing differences between database versions across builds.

```mermaid
graph TB
    subgraph "Comparison Interface"
        DiffForm["dbcform<br/>Build Selection Form"]
        OldBuild["oldbuild<br/>Previous Version"]
        NewBuild["newbuild<br/>Current Version"]
        DiffTable["dbtable<br/>Difference Display"]
    end
    
    subgraph "Diff Processing"
        HeaderCompare["Compare Headers<br/>Field Changes"]
        DataCompare["/dbc/diff API<br/>Record Differences"]
        DiffRender["Custom Cell Rendering<br/>Added/Removed/Changed"]
    end
    
    subgraph "Diff Visualization"
        AddedRows["Added Records<br/>Green Highlighting"]
        RemovedRows["Removed Records<br/>Red Highlighting"] 
        ChangedCells["Modified Values<br/>Inline Diffs"]
        TextDiffs["diff_match_patch<br/>Text Comparisons"]
    end
    
    DiffForm --> HeaderCompare
    DiffForm --> DataCompare
    HeaderCompare --> DiffRender
    DataCompare --> DiffRender
    
    DiffRender --> AddedRows
    DiffRender --> RemovedRows
    DiffRender --> ChangedCells
    ChangedCells --> TextDiffs
```

The comparison system uses specialized rendering logic to highlight differences:

```mermaid
flowchart LR
    DiffAPI["/dbc/diff API<br/>Build1 vs Build2"] --> DiffData["Difference Objects<br/>Added/Removed/Replaced"]
    DiffData --> CellRender["Custom Cell Renderer<br/>DataTables columnDefs"]
    
    CellRender --> CheckOp{"Check row.op"}
    CheckOp -->|Added| AddedStyle["Green Insert Styling<br/>&lt;ins class='diff-added'&gt;"]
    CheckOp -->|Removed| RemovedStyle["Red Delete Styling<br/>&lt;del class='diff-removed'&gt;"]  
    CheckOp -->|Replaced| ReplacedLogic["Determine Data Type"]
    
    ReplacedLogic --> NumberDiff["Numeric: Before → After"]
    ReplacedLogic --> TextDiff["Text: diff_match_patch<br/>Semantic Highlighting"]
```

Sources: [wwwroot/dbc/diff.html:203-387](), [wwwroot/dbc/diff.html:256-369](), [wwwroot/dbc/diff.html:404]()

## Settings and Configuration Management

The Database Browser provides a comprehensive settings system that persists user preferences and controls interface behavior.

| Setting | Storage Key | Default | Function |
|---------|-------------|---------|----------|
| Enable Tooltips | `settings[tooltipToggle]` | `true` | Show/hide field tooltips |
| Always Show Filters | `settings[alwaysEnableFilters]` | `true` | Auto-enable column filters |
| Show DBD Button | `settings[showDBDButton]` | `false` | Display link to DBD definitions |
| Show FK Button | `settings[showFKButton]` | `false` | Display foreign key search |
| Locked Build | `settings[lockedBuild]` | `null` | Force specific build selection |

```mermaid
graph TB
    subgraph "Settings Interface"
        SettingsModal["settingsModal<br/>Configuration Dialog"]
        TooltipToggle["tooltipToggle<br/>Tooltip Enable/Disable"]
        FiltersToggle["alwaysEnableFilters<br/>Auto-filters"]
        DBDToggle["showDBDButton<br/>DBD Link Visibility"]
        FKToggle["showFKButton<br/>FK Search Visibility"]
    end
    
    subgraph "Settings Persistence"
        LocalStorage["localStorage<br/>Browser Storage"]
        LoadSettings["loadSettings()<br/>Read Preferences"]
        SaveSettings["saveSettings()<br/>Store Preferences"]
    end
    
    subgraph "Settings Application"
        InterfaceUpdate["Update UI Elements<br/>Show/Hide Controls"]
        BehaviorUpdate["Update Behavior<br/>Auto-enable Features"]
        ValidationUpdate["Update Validation<br/>Build Constraints"]
    end
    
    SettingsModal --> SaveSettings
    SaveSettings --> LocalStorage
    LocalStorage --> LoadSettings
    LoadSettings --> InterfaceUpdate
    LoadSettings --> BehaviorUpdate
    LoadSettings --> ValidationUpdate
```

Sources: [wwwroot/dbc/index.html:257-453](), [wwwroot/dbc/index.html:327-380](), [wwwroot/dbc/index.html:382-453]()

## Backend API Integration

The Database Browser integrates with multiple backend API endpoints to provide comprehensive database access and manipulation capabilities.

| API Category | Endpoints | Purpose |
|--------------|-----------|---------|
| Metadata | `/listfile/db2s`, `/listfile/db2/{name}/versions` | Table discovery and version listing |
| Structure | `/dbc/header/{name}/?build={build}` | Field definitions, foreign keys, comments |
| Data Access | `/dbc/{name}/?build={build}` | Table content with hotfix application |
| Search | `/dbc/find/`, `/dbc/find/{table}` | Cross-table and targeted searches |
| Export | `/dbc/export/`, `/dbc/export/db2/`, `/dbc/export/all/` | Data export in various formats |
| Comparison | `/dbc/diff` | Version difference analysis |
| Management | `/dbc/reloadDefs`, `/dbc/updateDefs` | Definition cache management |

```mermaid
graph LR
    subgraph "Frontend Components"
        TableSelector["File/Build Selectors"]
        DataDisplay["DataTables Display"]
        SearchUI["Search Interfaces"]
        ExportUI["Export Controls"]
    end
    
    subgraph "API Layer"
        MetadataAPI["/listfile APIs<br/>Table Discovery"]
        StructureAPI["/dbc/header<br/>Field Definitions"]
        DataAPI["/dbc/{name}<br/>Table Data"]
        SearchAPI["/dbc/find<br/>Search Operations"]
        ExportAPI["/dbc/export<br/>Data Export"]
        ManagementAPI["/dbc/updateDefs<br/>Cache Management"]
    end
    
    subgraph "Backend Services"
        DBCManager["DBC Manager<br/>Table Loading"]
        HotfixManager["Hotfix Manager<br/>Patch Application"]
        DBDProvider["DBD Provider<br/>Field Definitions"]
        ExportService["Export Service<br/>Format Conversion"]
    end
    
    TableSelector --> MetadataAPI --> DBCManager
    DataDisplay --> StructureAPI --> DBDProvider
    DataDisplay --> DataAPI --> HotfixManager
    SearchUI --> SearchAPI --> DBCManager
    ExportUI --> ExportAPI --> ExportService
```

Sources: [wwwroot/dbc/index.html:534-644](), [wwwroot/dbc/index.html:888-1100](), [wwwroot/dbc/index.html:290-306]()

---

# Page: Build Management Interface

# Build Management Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wwwroot/builds/diff.html](wwwroot/builds/diff.html)
- [wwwroot/builds/index.html](wwwroot/builds/index.html)

</details>



This document covers the frontend web interface for managing World of Warcraft game builds, including build listing, switching, comparison, and administrative operations. The interface provides both local and remote build management capabilities through a web-based dashboard.

For information about the underlying CASC service and build data management, see [CASC Service](#3.1). For details about the CASC API endpoints used by this interface, see [CASC API](#4.1).

## Overview and Architecture

The Build Management Interface consists of two main HTML pages that provide comprehensive build management functionality:

- **Main builds page**: Lists available builds and provides switching/management controls
- **Build diff page**: Compares files between two different builds

## Main Builds Interface

The primary build management interface is located at [wwwroot/builds/index.html]() and provides a comprehensive dashboard for build operations.

### Build Listing Tables

The interface displays builds in two separate DataTables:

#### Local Builds Table
Uses the `/casc/builds` API endpoint to display locally available builds with server-side processing enabled [wwwroot/builds/index.html:114-117](). The table includes:

| Column | Description |
|--------|-------------|
| Patch | Game patch version |
| Build | Build number |
| Branch | Product branch identifier |
| Folder | Local folder path |
| Build config | Build configuration hash |
| CDN config | CDN configuration hash |
| Actions | Switch/reload controls |
| Status | Manifest and DBC availability |

#### Remote Builds Table  
Fetches remote builds via `/casc/builds?remote=true` [wwwroot/builds/index.html:184]() and displays similar information for builds available from remote sources.

### Build Operations

#### Build Switching
The `switchToProduct()` function [wwwroot/builds/index.html:287-297]() handles switching between different builds:

```mermaid
flowchart TD
    A["User clicks Switch"] --> B["switchToProduct(product, remote)"]
    B --> C["Update button UI"]
    C --> D["POST /casc/switchProduct"]
    D --> E{"Response == 'true'?"}
    E -->|Yes| F["location.reload()"]
    E -->|No| G["Display error"]
```

#### Custom Config Loading
The interface supports loading specific build and CDN configurations through the `loadConfigs()` function [wwwroot/builds/index.html:299-319]():

- Validates 32-character hash format for both configs
- Calls `/casc/switchConfigs` endpoint
- Reloads the page on successful switch

### Administrative Functions

The admin section [wwwroot/builds/index.html:92-101]() provides maintenance operations:

| Operation | Endpoint | Purpose |
|-----------|----------|---------|
| Clear file types | `/casc/clearFileTypes` | Reset file type cache |
| Analyze file types | `/casc/analyzeUnknown` | Determine unknown file types |
| Clear file links | `/casc/clearFileLinks` | Reset file relationship data |
| Start linking | `/casc/startLinking` | Begin file relationship analysis |
| Clear file history | `/casc/clearFileHistory` | Reset build history data |
| Generate file history | `/casc/generateFileHistory` | Create new history records |
| Import file history | `/casc/importAllFileHistory` | Import external history data |

### DBC Management

Database file (DBC) extraction is handled through the `extractDBCs()` function [wwwroot/builds/index.html:321-331](), which calls the `/dbc/export/alltodisk` endpoint to extract all database files for the current build.

**Sources:** [wwwroot/builds/index.html]()

## Build Comparison Interface

The build diff interface at [wwwroot/builds/diff.html]() provides detailed comparison between two builds.

### Diff Form Integration

The main builds page includes a form for initiating build comparisons [wwwroot/builds/index.html:42-57]():

```mermaid
flowchart LR
    A["Available Builds"] --> B["Populate Diff Form"]
    B --> C["From/To Selectors"]
    C --> D["Submit to diff.html"]
    D --> E["Build Comparison View"]
```

The form is populated by fetching manifest data via `/casc/listManifests` [wwwroot/builds/index.html:258-264]().

### Diff Results Display

The diff page displays comparison results in a DataTable with the following structure:

#### Diff Table Columns

| Column | Description | Rendering |
|--------|-------------|-----------|
| Action | Change type (added/modified/removed) | Color-coded badges |
| FDID | File Data ID | Direct display |
| Filename | File path | Highlighted if missing |
| Type | File extension | Direct display |
| Info | Additional details | Modal trigger |
| Preview | File preview/diff | Context-dependent actions |

#### Action-Based Rendering

The interface provides different preview options based on file changes [wwwroot/builds/diff.html:145-242]():

**Added Files:**
- Preview for supported types (ogg, mp3, blp, wmo, m2, xml, lua, txt, srt)
- Placeholder audio detection and warning

**Modified Files:**
- DBC diff preview for database files
- Text diff for readable formats (html, lua, json, txt, xml)
- Binary diff for models (wmo, m2)
- Raw diff for unsupported types

**Removed Files:**
- Links to view original file in source build

### Modal Components

The diff interface includes three modal dialogs:

1. **More Info Modal** [wwwroot/builds/diff.html:311-325](): Displays detailed file information
2. **Preview Modal** [wwwroot/builds/diff.html:326-340](): Shows file previews and diffs
3. **Content Hash Modal** [wwwroot/builds/diff.html:341-355](): Content hash lookup functionality

### Diff Summary Statistics

The interface displays summary statistics showing total counts of added, modified, and removed files [wwwroot/builds/diff.html:284-287]().

**Sources:** [wwwroot/builds/diff.html](), [wwwroot/builds/index.html:42-57](), [wwwroot/builds/index.html:258-264]()

## API Integration Flow

```mermaid
sequenceDiagram
    participant "User" as U
    participant "builds/index.html" as BI
    participant "builds/diff.html" as BD
    participant "CASC API" as API
    participant "DBC API" as DBC

    U->>BI: "Load builds page"
    BI->>API: "POST /casc/builds"
    API-->>BI: "Local builds data"
    BI->>API: "POST /casc/builds?remote=true"
    API-->>BI: "Remote builds data"
    
    U->>BI: "Select build switch"
    BI->>API: "GET /casc/switchProduct"
    API-->>BI: "Success response"
    BI->>BI: "location.reload()"
    
    U->>BI: "Configure diff"
    BI->>API: "GET /casc/listManifests"
    API-->>BI: "Available manifests"
    
    U->>BD: "Submit diff form"
    BD->>API: "GET /casc/diff?from=X&to=Y"
    API-->>BD: "File differences"
    
    U->>BI: "Extract DBCs"
    BI->>DBC: "GET /dbc/export/alltodisk"
    DBC-->>BI: "Extraction complete"
```

**Sources:** [wwwroot/builds/index.html:114-117](), [wwwroot/builds/index.html:184](), [wwwroot/builds/index.html:287-297](), [wwwroot/builds/diff.html:94-95]()

## JavaScript Utility Functions

### Debounce Implementation
The diff page includes a `debounce()` function [wwwroot/builds/diff.html:50-64]() for optimizing search input performance.

### Badge Rendering
The `actionToBadge()` function [wwwroot/builds/diff.html:66-75]() maps change actions to Bootstrap badge classes:
- `added` → `success` (green)
- `removed` → `danger` (red)  
- `modified` → `warning` (yellow)

### String Extensions
A `capitalize()` prototype extension [wwwroot/builds/diff.html:77-79]() formats action strings for display.

**Sources:** [wwwroot/builds/diff.html:50-79]()

---

# Page: Game Data Enumerations

# Game Data Enumerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wwwroot/js/enums.js](wwwroot/js/enums.js)
- [wwwroot/js/flags.js](wwwroot/js/flags.js)

</details>



This document covers the frontend enumeration definitions that provide human-readable labels for numerical game data constants used throughout the web interface. These enumerations translate raw database values into user-friendly text for display in the various browsing and analysis tools.

For information about backend database file processing and DBC data structures, see [Database Management](#3.3). For details about the web API endpoints that serve this data, see [API Reference](#4).

## Overview

The frontend enumeration system consists of JavaScript objects that map numerical identifiers from World of Warcraft's game data to descriptive text strings. These enumerations serve as the primary translation layer between raw database values and the user interface, enabling readable display of complex game mechanics and data relationships.

```mermaid
graph TB
    subgraph "Game Data Sources"
        DBC["DBC/DB2 Files"]
        Hotfixes["Hotfix Data"]
    end
    
    subgraph "Backend Processing"
        DBCManager["DBC Manager"]
        HotfixManager["Hotfix Manager"]
    end
    
    subgraph "API Layer"
        Controllers["API Controllers"]
        JSON["JSON Responses"]
    end
    
    subgraph "Frontend Translation"
        EnumsJS["enums.js"]
        Display["UI Display"]
    end
    
    DBC --> DBCManager
    Hotfixes --> HotfixManager
    DBCManager --> Controllers
    HotfixManager --> Controllers
    Controllers --> JSON
    JSON --> EnumsJS
    EnumsJS --> Display
    
    JSON -.->|"Numerical IDs"| EnumsJS
    EnumsJS -.->|"Human-readable text"| Display
```

Sources: [wwwroot/js/enums.js:1-2785]()

## Enumeration Categories

The enumeration system is organized into several major categories based on game data types and usage contexts.

### Core Game Mechanics

#### Reputation and Standing
The `reputationLevels` enumeration maps the standard reputation progression system used throughout World of Warcraft:

| ID | Level |
|---|---|
| 0 | None/Hated |
| 1 | Hostile |
| 2 | Unfriendly |
| 3 | Neutral |
| 4 | Friendly |
| 5 | Honored |
| 6 | Revered |
| 7 | Exalted |

#### Expansion Content
The `expansionLevels` enumeration provides both short and long names for game expansions, supporting display of content categorization and level scaling information.

Sources: [wwwroot/js/enums.js:3-28]()

### Item and Equipment Data

#### Item Statistics
Two complementary enumerations handle item statistics:
- `itemStatType` - Technical stat identifiers matching database values
- `itemPrettyStatType` - User-friendly stat names for display

The system covers primary stats (Strength, Agility, Intellect), secondary stats (Critical Strike, Haste, Mastery), resistances, and specialized stats like profession bonuses.

#### Item Classification
The `itemClassEnum` and `itemSubClass` arrays provide hierarchical item categorization:

```mermaid
graph TB
    ItemClass["itemClassEnum"]
    SubClass0["itemSubClass[0]<br/>Consumable"]
    SubClass2["itemSubClass[2]<br/>Weapon"] 
    SubClass4["itemSubClass[4]<br/>Armor"]
    
    ItemClass --> SubClass0
    ItemClass --> SubClass2
    ItemClass --> SubClass4
    
    SubClass0 --> Potions["Potions"]
    SubClass0 --> Food["Food & Drink"]
    SubClass2 --> Swords["Swords"]
    SubClass2 --> Bows["Bows"]
    SubClass4 --> Cloth["Cloth"]
    SubClass4 --> Plate["Plate"]
```

Sources: [wwwroot/js/enums.js:481-637](), [wwwroot/js/enums.js:2514-2785]()

### Spell and Magic Systems

#### Spell Effects
The `spellEffectName` enumeration contains over 300 spell effect types, mapping effect IDs to descriptive names like "SCHOOL_DAMAGE", "HEAL", "APPLY_AURA", and "TELEPORT_UNITS_FACE_CASTER".

#### Aura Types  
The `effectAuraType` enumeration defines aura mechanics with over 600 different aura types, from basic effects like "MOD_DAMAGE_DONE" to complex mechanics like "MOD_AZERITE_ESSENCE_RANK_GREATER".

#### Spell Labels
The `spellLabelName` enumeration provides semantic groupings for spells, including class-specific labels (Mage: 17, Priest: 18, etc.) and functional categories like "Torghast" (627) and "Anima Power" (630).

Sources: [wwwroot/js/enums.js:649-929](), [wwwroot/js/enums.js:1044-1670](), [wwwroot/js/enums.js:1737-2284]()

### Achievement and Criteria Systems

#### Criteria Conditions
The `criteriaAdditionalCondition` enumeration is one of the most comprehensive, containing nearly 500 different condition types for achievement criteria. Each entry includes both a technical name and a descriptive template with placeholder variables.

Example conditions:
- `SOURCE_DRUNK_VALUE`: "Player inebriation level is {#Drunkenness} or more"
- `GARRISON_LEVEL_ABOVE`: "Garrison is tier {#Tier} or higher for garrison type {GarrType}"
- `MYTHIC_PLUS_RATING_EQ_OR_HIGHER`: "Player has Mythic+ Rating of at least {#DungeonScore}"

#### Tree Operators
The `criteriaTreeOperator` and `modifierTreeOperator` enumerations define logical relationships between criteria, supporting complex achievement requirements and conditional modifiers.

Sources: [wwwroot/js/enums.js:74-101](), [wwwroot/js/enums.js:103-477]()

### Character and Customization

#### Character Models and Races
The system includes comprehensive character data mappings:
- `tempChrModelIDEnum` - Maps model IDs to race/gender combinations
- `tempChrRaceIDEnum` - Maps race IDs to race names including allied races
- `charSectionType` - Defines customization categories (Skin, Face, Hair, etc.)
- `uiCustomizationType` - UI-specific customization types

#### Visual Systems
Enumerations support the character customization interface:
- `componentSection` - Body component mapping for equipment visualization
- `geosetType` - 3D model geometry set types for equipment rendering
- `textureType` - Texture classification for asset management

Sources: [wwwroot/js/enums.js:931-1042](), [wwwroot/js/enums.js:2313-2479]()

## Integration Patterns

### Database Value Translation

The enumeration system follows a consistent pattern for translating database values:

```mermaid
graph LR
    DBValue["Database Value<br/>(e.g., 32)"]
    EnumLookup["Enum Lookup<br/>itemStatType[32]"]
    DisplayValue["Display Value<br/>'Critical Strike'"]
    
    DBValue --> EnumLookup
    EnumLookup --> DisplayValue
```

### Conditional Display Logic

Many enumerations support conditional display based on context. For example, `itemSubClass` is accessed as a two-dimensional array where the first index corresponds to the item class:

```javascript
// Access weapon subclass
const weaponSubclass = itemSubClass[2][7]; // "Sword"
// Access armor subclass  
const armorSubclass = itemSubClass[4][4];  // "Plate"
```

### Placeholder Template System

Advanced enumerations like `criteriaAdditionalCondition` use template strings with placeholder variables that get replaced with actual values during display:

- `{#Variable}` - Numeric values
- `{TableName}` - References to other database tables
- `{$EnumName}` - References to other enumerations
- `{@CONSTANT}` - System constants

Sources: [wwwroot/js/enums.js:1-2785]()

## Usage in Frontend Components

The enumerations integrate with multiple frontend components to provide consistent data presentation across the interface. They serve as the primary mechanism for making raw database values meaningful to end users while maintaining the technical precision required for data analysis and exploration.

Sources: [wwwroot/js/enums.js:1-2785]()

---

# Page: Specialized Systems

# Specialized Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Controllers/ModelController.cs](Controllers/ModelController.cs)
- [Controllers/VOController.cs](Controllers/VOController.cs)
- [Services/FileLinker.cs](Services/FileLinker.cs)
- [Services/SQLiteDB.cs](Services/SQLiteDB.cs)
- [wwwroot/db/broadcasttext.html](wwwroot/db/broadcasttext.html)

</details>



This document covers advanced features in wow.tools.local that handle specific data types and provide specialized workflows beyond basic file access. These systems include automatic asset relationship discovery, voiceover data management, 3D model information extraction, and persistent metadata storage. For basic file browsing and extraction functionality, see [File Browser Interface](#5.1). For database browsing capabilities, see [Database Browser](#5.3).

## File Linking System

The file linking system automatically discovers and tracks relationships between game assets by analyzing file contents and extracting references to other files. This creates a comprehensive dependency map that helps users understand how game assets are interconnected.

### Architecture and Core Components

The `Linker` class in [Services/FileLinker.cs:7-544]() serves as the central component for asset relationship discovery. It processes different file types and extracts FileDataIDs of referenced assets, storing these relationships in the SQLite database.

```mermaid
graph TB
    subgraph "File Type Processors"
        LinkM2["LinkM2()"]
        LinkWMO["LinkWMO()"]
        LinkWDT["LinkWDT()"]
        LinkDB2["LinkDB2()"]
    end
    
    subgraph "File Readers"
        M2Reader["M2Reader<br/>WoWFormatLib"]
        WMOReader["WMOReader<br/>WoWFormatLib"]
        WDTReader["WDTReader<br/>WoWFormatLib"]
        ADTReader["ADTReader<br/>WoWFormatLib"]
    end
    
    subgraph "Storage"
        SQLiteDB["SQLiteDB.dbConn"]
        LinksTable["wow_rootfiles_links<br/>table"]
    end
    
    subgraph "Data Structures"
        LinkedFile["LinkedFile struct<br/>fileDataID + linkType"]
        ExistingParents["existingParents<br/>HashSet<int>"]
    end
    
    LinkM2 --> M2Reader
    LinkWMO --> WMOReader
    LinkWDT --> WDTReader
    LinkWDT --> ADTReader
    
    M2Reader --> LinksTable
    WMOReader --> LinksTable
    WDTReader --> LinksTable
    ADTReader --> LinksTable
    
    LinksTable --> SQLiteDB
    SQLiteDB --> LinkedFile
    SQLiteDB --> ExistingParents
```

Sources: [Services/FileLinker.cs:1-544](), [Services/SQLiteDB.cs:610-658]()

### M2 Model Linking

The `LinkM2` method processes 3D model files and extracts references to textures, animations, skeletal data, and particle effects. This creates a complete dependency tree for character and object models.

The system tracks the following M2 relationships:
- Texture FileDataIDs (`textureFileDataIDs`)
- Animation FileDataIDs (`animFileDataIDs`) 
- Skin FileDataIDs (`skinFileDataIDs`)
- Bone FileDataIDs (`boneFileDataIDs`)
- Particle model FileDataIDs (`recursiveParticleModelFileIDs`, `geometryParticleModelFileIDs`)
- Skeletal and physics FileDataIDs (`skelFileID`, `physFileID`)

Sources: [Services/FileLinker.cs:81-171]()

### WMO Building Linking

The `LinkWMO` method processes World Model Object files, which represent buildings and complex environmental structures. It extracts group files, doodad references, and material textures.

```mermaid
graph LR
    WMO["WMO Root File"] --> Groups["Group Files<br/>groupFileDataIDs"]
    WMO --> Doodads["Doodad Models<br/>doodadIds"]
    WMO --> Materials["Material Textures<br/>texture1, texture2, texture3"]
    
    Groups --> GWMO["GWMO Files<br/>(Group WMO)"]
    Doodads --> M2Models["M2 Model Files"]
    Materials --> Textures["BLP Texture Files"]
```

Sources: [Services/FileLinker.cs:173-309]()

### World Map Linking

The `LinkWDT` method processes World Data Table files, which define world maps and their associated terrain tiles (ADT files). This creates comprehensive maps of world content including terrain, objects, and textures.

The system links:
- Root ADT files (`rootADT`)
- Texture ADT files (`tex0ADT`) 
- Level-of-detail ADT files (`lodADT`)
- Object ADT files (`obj0ADT`, `obj1ADT`)
- Map textures (`mapTexture`, `mapTextureN`, `minimapTexture`)
- World models and doodads within ADT files

Sources: [Services/FileLinker.cs:311-439]()

## Voiceover Data Management

The voiceover system manages creature dialogue audio files and their associations with broadcast text and creature names. It provides functionality for organizing, searching, and maintaining voiceover data across game builds.

### Data Flow Architecture

```mermaid
graph TB
    subgraph "Database Tables"
        SoundKit["SoundKit DBC<br/>DialogType filtering"]
        SoundKitEntry["SoundKitEntry DBC<br/>SoundKit to FileData mapping"]
        BroadcastText["BroadcastText DBC<br/>Text and SoundKit references"]
    end
    
    subgraph "SQLite Storage"
        CreatureTable["wow_creatures"]
        BroadcastTextTable["wow_broadcasttext"]
        FileCreatureTable["wow_files_creature"]
        DisplayIDTable["wow_displayids_creature"]
    end
    
    subgraph "Controller Logic"
        VOController["VOController"]
        VOList["VOList endpoint"]
        UpdateCreature["updateCreatureName endpoint"]
    end
    
    SoundKit --> VOController
    SoundKitEntry --> VOController
    BroadcastText --> BroadcastTextTable
    
    VOController --> VOList
    VOController --> UpdateCreature
    
    UpdateCreature --> FileCreatureTable
    VOList --> CreatureTable
    VOList --> BroadcastTextTable
    VOList --> FileCreatureTable
```

Sources: [Controllers/VOController.cs:1-268](), [Services/SQLiteDB.cs:11-119]()

### Voiceover File Processing

The `VOController` initializes by filtering SoundKit entries where `DialogType` equals 1, identifying them as voiceover audio. It then maps these SoundKits to their constituent audio files through the SoundKitEntry table.

Key data structures:
- `voSoundKitIDs`: List of SoundKit IDs marked as dialogue
- `soundKitIDToFDID`: Maps SoundKit IDs to FileData IDs  
- `fdidToSoundKitID`: Reverse mapping for file lookups
- `soundKitToBroadcastTextID`: Links SoundKits to dialogue text

Sources: [Controllers/VOController.cs:11-69]()

### Creature Name Management

The system provides automated creature name extraction from file paths and manual correction capabilities. The `StartBackfill` method analyzes filenames in the `sound/creature/` directory to automatically associate audio files with creature names.

The process:
1. Extracts creature names from file paths (`sound/creature/creaturename/...`)
2. Normalizes names by removing underscores and version tags
3. Matches against known creature names from the database
4. Stores associations in the `wow_files_creature` table

Sources: [Controllers/VOController.cs:82-135](), [Services/SQLiteDB.cs:324-354]()

## Model Information System

The model information system extracts and presents detailed metadata from 3D model files, particularly WMO (World Model Object) files. This system provides structured access to model properties for debugging and content analysis.

### WMO Information Extraction

The `ModelController.Info` method provides comprehensive WMO analysis including group information, material properties, and texture references. It generates HTML tables displaying:

- Group flags and properties
- Group names and FileDataIDs
- Material shader types and blend modes
- Texture references with FileDataID mappings
- Color values with visual representations

Sources: [Controllers/ModelController.cs:12-129]()

## SQLite Database Schema

The specialized systems rely on a SQLite database (`WTL.db`) to persist relationships and metadata across sessions. The database provides several specialized tables for different types of data.

### Database Tables Structure

```mermaid
erDiagram
    wow_rootfiles_links {
        INTEGER parent
        INTEGER child
        TEXT type
    }
    
    wow_creatures {
        INTEGER creatureID
        TEXT name
        INTEGER LastUpdatedBuild
    }
    
    wow_broadcasttext {
        INTEGER broadcastTextID
        TEXT Text_lang
        TEXT Text1_lang
        INTEGER SoundKitID0
        INTEGER SoundKitID1
        INTEGER LastUpdatedBuild
    }
    
    wow_files_creature {
        INTEGER fileDataID
        TEXT creature
    }
    
    wow_displayids_creature {
        INTEGER displayID
        INTEGER creatureID
    }
    
    wow_rootfiles_chashes {
        INTEGER fileDataID
        TEXT build
        TEXT chash
    }
```

Sources: [Services/SQLiteDB.cs:21-61]()

### Relationship Queries

The `SQLiteDB` class provides methods for querying file relationships:

- `GetParentFiles()`: Returns files that reference a given FileDataID
- `GetFilesByParent()`: Returns files referenced by a given FileDataID  
- `GetFileVersions()`: Returns build history for a FileDataID
- `GetCreatureNames()`: Returns creature name mappings
- `GetBroadcastTextIDToSoundKitIDs()`: Maps dialogue text to audio

These methods enable the frontend to display comprehensive relationship information and support advanced queries across the asset dependency graph.

Sources: [Services/SQLiteDB.cs:610-686]()

---

# Page: File Linking System

# File Linking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Controllers/ModelController.cs](Controllers/ModelController.cs)
- [Services/FileLinker.cs](Services/FileLinker.cs)

</details>



The File Linking System automatically discovers and maintains relationships between World of Warcraft game assets. It parses 3D models, world objects, and map files to extract references to textures, animations, and other dependencies, storing these relationships in a SQLite database for efficient querying and analysis.

For information about the automatic file naming system that works alongside linking, see [Naming System API](#4.3). For details about the core file access infrastructure, see [CASC Service](#3.1).

## System Architecture

The File Linking System consists of three main components: file parsers that extract asset references, a relationship database that stores parent-child file connections, and integration points with the broader wow.tools.local infrastructure.

```mermaid
graph TB
    subgraph "File Type Processors"
        M2Linker["LinkM2()"]
        WMOLinker["LinkWMO()"] 
        WDTLinker["LinkWDT()"]
        DB2Linker["LinkDB2()"]
    end
    
    subgraph "WoWFormatLib Readers"
        M2Reader["M2Reader"]
        WMOReader["WMOReader"]
        WDTReader["WDTReader"]
        ADTReader["ADTReader"]
    end
    
    subgraph "Database Layer"
        SQLiteDB["SQLiteDB.dbConn"]
        LinksTable["wow_rootfiles_links"]
        PreparedCmds["insertCmd, clearCmd"]
    end
    
    subgraph "CASC Integration"
        FileProvider["FileProvider"]
        TypeMap["CASC.TypeMap"]
        Listfile["CASC.Listfile"]
    end
    
    subgraph "API Access"
        ModelController["ModelController"]
        LinkedFile["LinkedFile struct"]
    end
    
    M2Linker --> M2Reader
    WMOLinker --> WMOReader
    WDTLinker --> WDTReader
    WDTLinker --> ADTReader
    
    M2Linker --> PreparedCmds
    WMOLinker --> PreparedCmds
    WDTLinker --> PreparedCmds
    
    PreparedCmds --> LinksTable
    LinksTable --> SQLiteDB
    
    M2Reader --> FileProvider
    WMOReader --> FileProvider
    WDTReader --> FileProvider
    ADTReader --> FileProvider
    
    TypeMap --> M2Linker
    TypeMap --> WMOLinker
    TypeMap --> WDTLinker
    
    ModelController --> LinksTable
    ModelController --> LinkedFile
```

Sources: [Services/FileLinker.cs:1-545](), [Controllers/ModelController.cs:1-154]()

## Database Schema and Data Model

The system stores file relationships in the `wow_rootfiles_links` table with a simple three-column schema representing parent files, child files, and relationship types.

```mermaid
erDiagram
    wow_rootfiles_links {
        int parent "Parent FileDataID"
        int child "Child FileDataID" 
        string type "Relationship type"
    }
    
    wow_rootfiles_links ||--o{ M2_TEXTURES : "m2 texture"
    wow_rootfiles_links ||--o{ WMO_GROUPS : "wmo group"
    wow_rootfiles_links ||--o{ ADT_DOODADS : "adt doodad"
    wow_rootfiles_links ||--o{ MAP_TEXTURES : "adt diffuse texture"
```

The `LinkedFile` struct provides a typed interface for consuming relationship data:

| Field | Type | Description |
|-------|------|-------------|
| `fileDataID` | `uint` | Child file identifier |
| `linkType` | `string` | Relationship description |

**Common Link Types:**
- `m2 texture`, `m2 anim`, `m2 skin`, `m2 bone` - M2 model components
- `wmo group`, `wmo doodad`, `wmo texture` - WMO world object parts  
- `adt worldmodel`, `adt doodad`, `adt diffuse texture` - ADT terrain assets
- `root adt`, `tex0 adt`, `obj0 adt` - WDT map file references

Sources: [Services/FileLinker.cs:9-13](), [Services/FileLinker.cs:20-23]()

## File Type Processing

### M2 Model Linking

The `LinkM2` method parses 3D character and object models to extract references to textures, animations, skeleton files, and particle effects.

```mermaid
flowchart TD
    LinkM2["LinkM2(fileDataID)"] --> CheckExists["CASC.FileExists()"]
    CheckExists --> CheckProcessed["existingParents.Contains()"]
    CheckProcessed --> LoadM2["M2Reader.LoadM2()"]
    
    LoadM2 --> ExtractRefs["Extract References"]
    ExtractRefs --> Textures["textureFileDataIDs"]
    ExtractRefs --> Anims["animFileDataIDs"] 
    ExtractRefs --> Skins["skinFileDataIDs"]
    ExtractRefs --> Bones["boneFileDataIDs"]
    ExtractRefs --> Particles["particleModelFileIDs"]
    ExtractRefs --> SkelPhys["skelFileID, physFileID"]
    
    Textures --> InsertEntry["InsertEntry(cmd, id, 'm2 texture')"]
    Anims --> InsertEntry
    Skins --> InsertEntry
    Bones --> InsertEntry
    Particles --> InsertEntry
    SkelPhys --> InsertEntry
```

Sources: [Services/FileLinker.cs:81-171]()

### WMO World Object Linking

The `LinkWMO` method processes world model objects, extracting group files, doodad models, and material textures with special handling for complex shader types.

```mermaid
flowchart TD
    LinkWMO["LinkWMO(fileDataID)"] --> LoadWMO["WMOReader.LoadWMO()"]
    LoadWMO --> CheckGroupWMO{"NotSupportedException?"}
    CheckGroupWMO -->|Yes| SetGroupType["CASC.SetFileType('gwmo')"]
    CheckGroupWMO -->|No| ProcessGroups["Process groupFileDataIDs"]
    
    ProcessGroups --> ProcessDoodads["Process doodadIds"]
    ProcessDoodads --> ProcessMaterials["Process materials"]
    
    ProcessMaterials --> CheckShader{"shader == 23?"}
    CheckShader -->|Yes| ExtendedTextures["Extract color3, flags3, runtimeData0-3"]
    CheckShader -->|No| BasicTextures["Extract texture1, texture2, texture3"]
    
    ExtendedTextures --> InsertWMOEntry["InsertEntry(cmd, id, 'wmo texture')"]
    BasicTextures --> InsertWMOEntry
```

Sources: [Services/FileLinker.cs:173-309]()

### WDT Map Linking  

The `LinkWDT` method handles world definition tables and their associated ADT terrain files, processing both the map-level WMO objects and tile-specific doodads and textures.

```mermaid
flowchart TD
    LinkWDT["LinkWDT(wdtid)"] --> GetFilename["CASC.Listfile.TryGetValue()"]
    GetFilename --> FilterSpecial["Filter _mpv, _lgt, _occ files"]
    FilterSpecial --> LoadWDT["WDTReader.LoadWDT()"]
    
    LoadWDT --> ProcessWMO["Process modf.entries[0].mwidEntry"]
    ProcessWMO --> ProcessTiles["Process tileFiles"]
    
    ProcessTiles --> LinkADTRefs["Link rootADT, tex0ADT, obj0ADT"]
    LinkADTRefs --> LoadADT["ADTReader.LoadADT()"]
    LoadADT --> ProcessWorldModels["Process worldModels.entries"]
    ProcessWorldModels --> ProcessDoodads["Process models.entries"]
    ProcessDoodads --> ProcessTextures["Process diffuseTextureFileDataIDs"]
```

Sources: [Services/FileLinker.cs:311-439]()

## Integration and Initialization

The linking system initializes SQLite prepared statements and integrates with the CASC file provider during static construction.

```mermaid
graph TB
    StaticCtor["Linker static constructor"] --> InitDB["Initialize SQLite commands"]
    InitDB --> LoadExisting["Load existingParents HashSet"]
    LoadExisting --> CheckProvider["FileProvider.HasProvider()"]
    
    CheckProvider -->|No| InitCASC["Initialize CASCFileProvider"]
    CheckProvider -->|No| InitTACT["Initialize TACTSharpFileProvider"]
    CheckProvider -->|Yes| Ready["System Ready"]
    
    InitCASC --> SetProvider["FileProvider.SetProvider()"]
    InitTACT --> SetProvider
    SetProvider --> Ready
    
    subgraph "Prepared Statements"
        insertCmd["INSERT INTO wow_rootfiles_links"]
        clearCmd["DELETE FROM wow_rootfiles_links WHERE parent = @parent"]
    end
    
    InitDB --> insertCmd
    InitDB --> clearCmd
```

Sources: [Services/FileLinker.cs:18-59]()

## Batch Processing and Performance

The `Link` method orchestrates full-scale relationship discovery across all file types, using batched database transactions for performance optimization.

| File Type | Batch Size | Transaction Management |
|-----------|------------|----------------------|
| M2 Models | 1000 files | Commit every 1000 processed |
| WMO Objects | 1000 files | Commit every 1000 processed |  
| WDT Maps | Per-file | Individual transactions |

**Processing Flow:**
1. Query `CASC.TypeMap` for files by type
2. Process files with `LinkM2`, `LinkWMO`, `LinkWDT`
3. Track progress with `existingParents` to avoid reprocessing
4. Use `forceRecheck` parameter to rebuild existing relationships

Sources: [Services/FileLinker.cs:459-543]()

## API Integration

The ModelController demonstrates how linking data enhances file information display, showing material textures and group relationships for WMO files.

```mermaid
sequenceDiagram
    participant Client
    participant ModelController
    participant WMOReader
    participant Listfile
    
    Client->>ModelController: GET /model/info?fileDataID=123
    ModelController->>WMOReader: LoadWMO(fileDataID)
    WMOReader-->>ModelController: WMO struct with references
    
    loop For each material texture
        ModelController->>Listfile: TryGetValue(textureID)
        Listfile-->>ModelController: texture filename or "Unknown"
    end
    
    ModelController-->>Client: HTML table with linked asset info
```

Sources: [Controllers/ModelController.cs:39-127]()

---

# Page: Voiceover Data Management

# Voiceover Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Controllers/VOController.cs](Controllers/VOController.cs)
- [Services/SQLiteDB.cs](Services/SQLiteDB.cs)
- [wwwroot/db/broadcasttext.html](wwwroot/db/broadcasttext.html)

</details>



The Voiceover Data Management system handles the organization, mapping, and metadata management of creature voiceover audio files within World of Warcraft game data. This system provides functionality to associate audio files with creature names, link them to broadcast text entries, and manage these relationships through both automated processing and manual curation.

For information about general file linking and relationship discovery, see [File Linking System](#6.1). For database browsing functionality, see [Database Browser](#5.3).

## System Overview

The voiceover system operates as a specialized data management layer that bridges game audio files, database entries, and user-friendly metadata. It maintains persistent storage of creature-to-audio mappings and provides both programmatic and web-based interfaces for data management.

**Core Components:**
- SQLite database storage for persistent mappings
- REST API endpoints for data access and modification  
- Web-based interface for browsing and editing voiceover data
- Integration with game database files (DBC) for sound kit information
- Automatic naming and backfill capabilities

Sources: [Services/SQLiteDB.cs:1-762](), [Controllers/VOController.cs:1-268](), [wwwroot/db/broadcasttext.html:1-306]()

## Data Architecture

### Database Schema

The voiceover system maintains several interconnected SQLite tables that store mappings between different game data types:

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| `wow_broadcasttext` | Stores broadcast text entries with associated sound kits | `broadcastTextID`, `Text_lang`, `SoundKitID0`, `SoundKitID1` |
| `wow_creatures` | Creature name registry with build tracking | `creatureID`, `name`, `LastUpdatedBuild` |
| `wow_files_creature` | File-to-creature name mappings | `fileDataID`, `creature` |
| `wow_displayids_creature` | Display ID to creature ID relationships | `displayID`, `creatureID` |

```mermaid
graph TB
    subgraph "Game Data Sources"
        SoundKitDB["SoundKit DBC<br/>DialogType=1"]
        SoundKitEntryDB["SoundKitEntry DBC<br/>FileDataID mappings"]
        BroadcastTextDB["BroadcastText DBC<br/>Text and SoundKit links"]
    end
    
    subgraph "SQLite Tables"
        BroadcastTable["wow_broadcasttext<br/>Text + SoundKitIDs"]
        CreatureTable["wow_creatures<br/>CreatureID + Names"]
        FileCreatureTable["wow_files_creature<br/>FileDataID + CreatureName"]
        DisplayTable["wow_displayids_creature<br/>DisplayID + CreatureID"]
    end
    
    subgraph "In-Memory Caches"
        VOSoundKitIDs["voSoundKitIDs<br/>Dialog SoundKit list"]
        SoundKitToFDID["soundKitIDToFDID<br/>SoundKit → FileDataID"]
        FDIDToSoundKit["fdidToSoundKitID<br/>FileDataID → SoundKit"]
        CreatureCache["creatureCache<br/>CreatureID → Build"]
        VOFDIDCache["VOFDIDToCreatureNameCache<br/>FileDataID → CreatureName"]
    end
    
    SoundKitDB --> VOSoundKitIDs
    SoundKitEntryDB --> SoundKitToFDID
    SoundKitEntryDB --> FDIDToSoundKit
    BroadcastTextDB --> BroadcastTable
    
    BroadcastTable --> CreatureCache
    CreatureTable --> CreatureCache
    FileCreatureTable --> VOFDIDCache
    DisplayTable --> CreatureCache
```

Sources: [Services/SQLiteDB.cs:22-61](), [Controllers/VOController.cs:11-68]()

### Data Flow Pipeline

The system processes voiceover data through multiple stages, from raw game files to user-accessible metadata:

```mermaid
flowchart LR
    subgraph "Input Sources"
        DBCFiles["DBC Files<br/>SoundKit, SoundKitEntry, BroadcastText"]
        GameFiles["Game Audio Files<br/>sound/creature/* paths"]
        UserInput["Manual Input<br/>Creature name assignments"]
    end
    
    subgraph "Processing Layer"
        VOController["VOController<br/>Data aggregation"]
        SQLiteDB["SQLiteDB<br/>Persistence layer"]
        BackfillProcess["StartBackfill<br/>Automatic naming"]
    end
    
    subgraph "Storage"
        InMemoryCache["In-Memory Caches<br/>Performance optimization"]
        SQLiteTables["SQLite Tables<br/>Persistent storage"]
    end
    
    subgraph "Output Interfaces"
        VOAPI["/vo/* endpoints<br/>REST API"]
        WebInterface["broadcasttext.html<br/>Web UI"]
    end
    
    DBCFiles --> VOController
    GameFiles --> BackfillProcess
    UserInput --> SQLiteDB
    
    VOController --> InMemoryCache
    VOController --> SQLiteTables
    BackfillProcess --> SQLiteDB
    
    InMemoryCache --> VOAPI
    SQLiteTables --> VOAPI
    VOAPI --> WebInterface
```

Sources: [Controllers/VOController.cs:18-69](), [Controllers/VOController.cs:82-135](), [Services/SQLiteDB.cs:324-354]()

## Core Functionality

### Sound Kit Processing

The system identifies voiceover audio by filtering `SoundKit` entries where `DialogType=1`, indicating creature dialog audio. Each sound kit maps to one or more audio files through `SoundKitEntry` records.

**Initialization Process:**
1. Load `SoundKit` DBC and filter for dialog entries
2. Build `soundKitIDToFDID` mapping from `SoundKitEntry` DBC
3. Create reverse mapping `fdidToSoundKitID` for file lookups
4. Load broadcast text associations from SQLite cache

Sources: [Controllers/VOController.cs:22-62]()

### Creature Name Management

The system provides multiple approaches for associating creature names with voiceover files:

**Manual Assignment:**
- Direct file-to-creature name mapping via web interface
- REST endpoint: `GET /vo/update?fileDataID={id}&name={name}`
- Persistent storage in `wow_files_creature` table

**Automatic Backfill:**
- Extracts creature names from file paths (`sound/creature/{name}/...`)
- Matches extracted names against known creature database
- Bulk processing via `StartBackfill` endpoint

```mermaid
graph TB
    subgraph "Name Sources"
        ManualInput["Manual Input<br/>Web interface edits"]
        FilePaths["File Paths<br/>sound/creature/{name}/*"]
        CreatureDB["Creature Database<br/>Known creature names"]
    end
    
    subgraph "Processing"
        ExtractName["Name Extraction<br/>Path parsing"]
        ValidateName["Name Validation<br/>Database lookup"]
        ConflictCheck["Conflict Resolution<br/>Existing vs new"]
    end
    
    subgraph "Storage"
        SetCreatureNameForFDID["SetCreatureNameForFDID<br/>Database update"]
        VOFDIDToCreatureNameCache["Cache Update<br/>In-memory sync"]
    end
    
    ManualInput --> SetCreatureNameForFDID
    FilePaths --> ExtractName
    ExtractName --> ValidateName
    ValidateName --> ConflictCheck
    CreatureDB --> ValidateName
    ConflictCheck --> SetCreatureNameForFDID
    SetCreatureNameForFDID --> VOFDIDToCreatureNameCache
```

Sources: [Controllers/VOController.cs:82-135](), [Services/SQLiteDB.cs:324-354]()

### Broadcast Text Integration

Broadcast text entries contain the actual dialog text associated with voiceover audio. The system maintains bidirectional mappings between sound kits and broadcast text entries.

**Key Relationships:**
- `BroadcastText.SoundKitID0` and `SoundKitID1` link to sound kits
- Multiple broadcast text entries can reference the same sound kit
- Text search functionality enables content-based discovery

**Search Capabilities:**
- Text-based search across `Text_lang` and `Text1_lang` fields
- Sound kit to broadcast text ID mappings
- Broadcast text ID to sound kit reverse lookups

Sources: [Services/SQLiteDB.cs:356-418](), [Controllers/VOController.cs:177-192]()

## API Reference

### Core Endpoints

The voiceover system exposes several REST endpoints for data access and management:

| Endpoint | Method | Purpose | Parameters |
|----------|--------|---------|------------|
| `/vo/list` | GET | DataTables-compatible listing | `draw`, `start`, `length`, column filters |
| `/vo/update` | GET | Update creature name for file | `fileDataID`, `name` |
| `/vo/clearCache` | GET | Clear in-memory caches | None |
| `/vo/startBackfill` | GET | Trigger automatic naming | None |

**List Endpoint Filtering:**
- Column 0: Sound Kit ID numeric filter
- Column 1: File Data ID or filename text filter  
- Column 2: Broadcast Text ID or content text filter

Sources: [Controllers/VOController.cs:71-243]()

### Data Structures

The API returns structured data representing voiceover relationships:

```csharp
// VOFile structure
{
    "fileDataID": uint,
    "name": string,           // File path if known
    "creatureName": string,   // Mapped creature name
    "available": bool,        // File accessibility status
    "addedIn": uint          // First seen build number
}

// BCText structure  
{
    "id": uint,              // Broadcast text ID
    "text": string           // Dialog text content
}
```

Sources: [Controllers/VOController.cs:253-266]()

## Web Interface

### Browse and Edit Interface

The `broadcasttext.html` page provides a DataTables-based interface for browsing voiceover data with real-time editing capabilities.

**Key Features:**
- Server-side pagination and filtering
- Inline creature name editing
- Audio file preview integration
- Build version tracking
- Search across multiple data types

**Editing Workflow:**
1. Click on creature name cell to enter edit mode
2. Input field appears with save/cancel buttons
3. Save triggers both database update and naming system
4. File naming automatically updates if successful

```mermaid
graph LR
    subgraph "User Actions"
        ClickCell["Click Creature Cell<br/>editableCreature class"]
        EditInput["Edit Input Field<br/>nameInput class"]
        SaveAction["Save/Cancel Buttons<br/>saveButton/cancelButton"]
    end
    
    subgraph "API Calls"
        UpdateVO["/vo/update<br/>Database update"]
        NamingVO["/naming/singleVO<br/>File naming"]
    end
    
    subgraph "UI Updates"
        UpdateCell["Cell Content Update<br/>Show new name"]
        UpdateFilename["Filename Update<br/>filename-{fdid} element"]
    end
    
    ClickCell --> EditInput
    EditInput --> SaveAction
    SaveAction --> UpdateVO
    UpdateVO --> NamingVO
    NamingVO --> UpdateFilename
    UpdateVO --> UpdateCell
```

Sources: [wwwroot/db/broadcasttext.html:158-254]()

## Performance and Caching

### Memory Management

The system employs extensive caching to optimize performance for large datasets:

**Static Caches:**
- `voSoundKitIDs`: List of dialog sound kit IDs
- `soundKitIDToFDID`: Sound kit to file mappings  
- `fdidToSoundKitID`: Reverse file to sound kit mappings
- `soundKitToBroadcastTextID`: Sound kit to broadcast text relationships
- `creatureNames`: Creature ID to name mappings

**Database Caches:**
- `broadcastTextCache`: Broadcast text build tracking
- `creatureCache`: Creature build tracking  
- `VOFDIDToCreatureNameCache`: File to creature name mappings
- `displayIDToCreatureIDCache`: Display to creature ID relationships

Sources: [Controllers/VOController.cs:11-16](), [Services/SQLiteDB.cs:11-14]()

### Build Tracking

The system tracks when data was last updated using build numbers, enabling incremental updates and conflict resolution:

**Build-Aware Operations:**
- `InsertOrUpdateCreature`: Only updates if newer build
- `InsertOrUpdateBroadcastText`: Checks for content changes
- `GetFirstVersionNumberByFileDataID`: Returns first appearance build

Sources: [Services/SQLiteDB.cs:121-283]()

---

# Page: Map System

# Map System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Controllers/MapController.cs](Controllers/MapController.cs)
- [wwwroot/css/maps.css](wwwroot/css/maps.css)
- [wwwroot/js/maps.js](wwwroot/js/maps.js)

</details>



The Map System provides interactive world map visualization capabilities by serving map tiles from World of Warcraft's CASC archives and rendering them in a web browser. This system handles map data extraction, tile serving, coordinate transformations, and interactive map display functionality.

For information about file extraction and CASC data access, see [CASC Service](#3.1). For details about the web interface components, see [Frontend Components](#5).

## Architecture Overview

The Map System consists of a backend API controller that processes map data files and serves tiles, paired with a frontend JavaScript canvas renderer that provides interactive map visualization.

```mermaid
graph TB
    subgraph "Backend Components"
        MapController["MapController"]
        DBCManager["DBCManager"]
        CASC["CASC Service"]
    end
    
    subgraph "Game Data Files"
        MapDBC["Map.dbc"]
        WDTFiles["WDT Files"]
        BLPTiles["BLP Tile Files"]
    end
    
    subgraph "Frontend Components"
        MapJS["maps.js"]
        MapCanvas["HTML5 Canvas"]
        MapCSS["maps.css"]
    end
    
    subgraph "API Endpoints"
        TileEndpoint["/map/tile"]
        ListEndpoint["/map/list"]
        MaskEndpoint["/map/wdtMask"]
    end
    
    MapDBC --> DBCManager
    WDTFiles --> CASC
    BLPTiles --> CASC
    
    DBCManager --> MapController
    CASC --> MapController
    
    MapController --> TileEndpoint
    MapController --> ListEndpoint
    MapController --> MaskEndpoint
    
    TileEndpoint --> MapJS
    ListEndpoint --> MapJS
    MaskEndpoint --> MapJS
    
    MapJS --> MapCanvas
    MapCSS --> MapCanvas
```

Sources: [Controllers/MapController.cs:1-175](), [wwwroot/js/maps.js:1-569]()

## Map Data Processing

### Map Discovery and Metadata

The system discovers available maps through multiple data sources to provide comprehensive map coverage.

```mermaid
graph LR
    subgraph "Map Discovery Sources"
        MapDBC["Map.dbc<br/>Official Maps"]
        Listfile["CASC Listfile<br/>Minimap Files"]
    end
    
    subgraph "Processing Logic"
        InfoEndpoint["/map/list endpoint"]
        MapInfoStruct["MapInfo struct"]
    end
    
    subgraph "Map Metadata"
        ID["ID"]
        InternalName["internalName"]
        DisplayName["displayName"]
        WdtFileDataID["wdtFileDataID"]
    end
    
    MapDBC --> InfoEndpoint
    Listfile --> InfoEndpoint
    InfoEndpoint --> MapInfoStruct
    
    MapInfoStruct --> ID
    MapInfoStruct --> InternalName
    MapInfoStruct --> DisplayName
    MapInfoStruct --> WdtFileDataID
```

The `MapController.Info()` method combines data from the Map DBC file with minimap files discovered in the CASC listfile. Maps with valid DBC entries receive their metadata from the database, while additional maps are detected by scanning for minimap files in the `world/minimaps` directory structure.

Sources: [Controllers/MapController.cs:50-92]()

### WDT File Processing

World Definition Table (WDT) files define which map tiles exist for each map through a tile existence mask.

```mermaid
graph TB
    subgraph "WDT Structure"
        WDTFile["WDT File"]
        MAIDChunk["MAID Chunk"]
        TileMask["64x64 Tile Mask"]
    end
    
    subgraph "Tile Resolution"
        WDTMask["GetWDTMask()"]
        FallbackLogic["Listfile Fallback"]
        MinimapFDID["Minimap FileDataIDs"]
    end
    
    subgraph "Output"
        TileArray["int[] mask<br/>4096 elements"]
    end
    
    WDTFile --> MAIDChunk
    MAIDChunk --> TileMask
    TileMask --> WDTMask
    
    WDTMask --> FallbackLogic
    FallbackLogic --> MinimapFDID
    MinimapFDID --> TileArray
```

The `GetWDTMask()` method reads WDT files to extract the MAID chunk, which contains FileDataIDs for each of the 4096 possible map tiles (64x64 grid). When a WDT file is unavailable or a tile has no FileDataID, the system falls back to constructing filenames based on the pattern `world/minimaps/{directory}/map{y:02d}_{x:02d}.blp`.

Sources: [Controllers/MapController.cs:94-173]()

## Tile Serving

### BLP to Pixel Data Conversion

The tile endpoint converts BLP (Blizzard Picture) files into raw pixel data for frontend consumption.

```mermaid
graph LR
    subgraph "Input Processing"
        FileDataID["fileDataID parameter"]
        TargetSize["targetSize parameter"]
        DefaultTile["Default Tile<br/>FID: 189076"]
    end
    
    subgraph "BLP Processing"
        BLPSharp["BLPSharp.BLPFile"]
        PixelExtraction["GetPixels()"]
        ImageSharp["SixLabors.ImageSharp"]
    end
    
    subgraph "Output Formatting"
        Resize["Resize if needed"]
        PixelBytes["byte[] pixel data"]
        OctetStream["application/octet-stream"]
    end
    
    FileDataID --> BLPSharp
    DefaultTile --> BLPSharp
    BLPSharp --> PixelExtraction
    PixelExtraction --> ImageSharp
    
    TargetSize --> Resize
    ImageSharp --> Resize
    Resize --> PixelBytes
    PixelBytes --> OctetStream
```

The `Tile()` endpoint processes requests for individual map tiles by loading BLP files from CASC, extracting pixel data, and optionally resizing to match the requested target size. If a requested tile doesn't exist, it falls back to a default tile (FileDataID 189076).

Sources: [Controllers/MapController.cs:23-48]()

## Frontend Rendering System

### Canvas-Based Map Renderer

The frontend uses HTML5 Canvas with a tile-based rendering system for efficient map display.

```mermaid
graph TB
    subgraph "State Management"
        StateObject["state object"]
        OffsetXY["offsetX, offsetY"]
        ZoomFactor["zoomFactor"]
        TileCache["cache array"]
        TileMask["mask array"]
    end
    
    subgraph "Rendering Pipeline"
        RenderLoop["render()"]
        TileIteration["64x64 tile loop"]
        ViewportCulling["viewport culling"]
        TileLoading["queueTile()"]
    end
    
    subgraph "Tile Loading"
        LoadMapTile["loadMapTile()"]
        FetchAPI["fetch('/map/tile')"]
        ImageData["ImageData creation"]
        CacheStorage["cache storage"]
    end
    
    StateObject --> RenderLoop
    RenderLoop --> TileIteration
    TileIteration --> ViewportCulling
    ViewportCulling --> TileLoading
    
    TileLoading --> LoadMapTile
    LoadMapTile --> FetchAPI
    FetchAPI --> ImageData
    ImageData --> CacheStorage
    CacheStorage --> TileCache
```

The rendering system maintains a cache of loaded tiles and only renders tiles within the current viewport. Tiles are loaded asynchronously through a queue system to prevent overwhelming the server with requests.

Sources: [wwwroot/js/maps.js:441-514](), [wwwroot/js/maps.js:558-568]()

### Coordinate System Transformations

The system handles coordinate transformations between multiple coordinate spaces used in World of Warcraft and the web interface.

| Coordinate System | Description | Range |
|---|---|---|
| WoW Game Coordinates | In-game world position | -17066.67 to +17066.67 |
| Tile Coordinates | 64x64 grid position | 0-63 for both X and Y |
| Canvas Coordinates | Screen pixel position | 0 to canvas dimensions |
| ADT Coordinates | Map chunk position | 0-63 for both X and Y |

```mermaid
graph LR
    subgraph "Coordinate Conversion Functions"
        MapPositionFromClient["mapPositionFromClientPoint()"]
        SetMapPosition["setMapPosition()"]
        Constants["CONSTANTS object"]
    end
    
    subgraph "Coordinate Constants"
        MapCoordBase["MAP_COORD_BASE: 17066.67"]
        TileSize["TILE_SIZE: 533.33"]
        MapOffset["MAP_OFFSET: 17066"]
    end
    
    MapPositionFromClient --> Constants
    SetMapPosition --> Constants
    Constants --> MapCoordBase
    Constants --> TileSize
    Constants --> MapOffset
```

The coordinate system uses a base coordinate of 17066.67 units (51200/3) with each tile representing 533.33 units (17066.67/32). The `mapPositionFromClientPoint()` function converts mouse coordinates to WoW world coordinates, while `setMapPosition()` handles the reverse transformation for camera positioning.

Sources: [wwwroot/js/maps.js:2-8](), [wwwroot/js/maps.js:516-550]()

## Interactive Controls

### Mouse Interaction Handling

The map interface supports panning and zooming through mouse interactions with state management for smooth user experience.

```mermaid
graph TB
    subgraph "Mouse Events"
        MouseDown["mousedown"]
        MouseMove["mousemove"]
        MouseUp["mouseup"]
        MouseWheel["mousewheel"]
    end
    
    subgraph "Pan State Management"
        IsPanning["isPanning flag"]
        MouseBase["mouseBaseX/Y"]
        PanBase["panBaseX/Y"]
        OffsetUpdate["offset calculation"]
    end
    
    subgraph "Zoom Management"
        ZoomDelta["zoom delta"]
        ZoomBounds["zoom bounds check"]
        ZoomPosition["cursor position zoom"]
        SetZoomFactor["setZoomFactor()"]
    end
    
    MouseDown --> IsPanning
    MouseMove --> OffsetUpdate
    MouseUp --> IsPanning
    
    MouseWheel --> ZoomDelta
    ZoomDelta --> ZoomBounds
    ZoomBounds --> ZoomPosition
    ZoomPosition --> SetZoomFactor
    
    IsPanning --> MouseBase
    MouseBase --> PanBase
    PanBase --> OffsetUpdate
```

The interaction system tracks panning state through mouse events and calculates offset deltas relative to the initial mouse position. Zoom operations preserve the cursor position by calculating the world coordinate under the mouse and repositioning the map after zoom level changes.

Sources: [wwwroot/js/maps.js:292-366]()

## API Endpoints

The Map System exposes three REST endpoints for frontend communication:

| Endpoint | Method | Parameters | Response |
|---|---|---|---|
| `/map/list` | GET | None | `List<MapInfo>` - Available maps |
| `/map/tile` | GET | `fileDataID`, `targetSize` | Binary pixel data |
| `/map/wdtMask` | GET | `mapID`, `directory`, `wdtFileDataID` | `int[]` - Tile existence mask |

### Request Flow

```mermaid
sequenceDiagram
    participant Frontend as "maps.js"
    participant MapController as "MapController"
    participant CASC as "CASC Service"
    participant DBCManager as "DBCManager"
    
    Frontend->>MapController: GET /map/list
    MapController->>DBCManager: GetOrLoad("Map")
    MapController->>CASC: Listfile minimap scan
    MapController-->>Frontend: MapInfo[]
    
    Frontend->>MapController: GET /map/wdtMask
    MapController->>CASC: GetFileByID(wdtFileDataID)
    MapController-->>Frontend: int[] mask
    
    Frontend->>MapController: GET /map/tile
    MapController->>CASC: GetFileByID(fileDataID)
    MapController-->>Frontend: pixel data
```

Sources: [Controllers/MapController.cs:9-175]()

---

# Page: Scene Script Browser

# Scene Script Browser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wwwroot/dbc/scenescript.html](wwwroot/dbc/scenescript.html)

</details>



The Scene Script Browser is a specialized web interface for viewing and exploring Lua scene scripts from World of Warcraft game data. It provides a dual-pane interface for browsing scene script packages and viewing their associated Lua code content with syntax highlighting.

This system focuses specifically on scene scripts, which are Lua scripts used for in-game cinematics, cutscenes, and scripted events. For general database browsing functionality, see [Database Browser](#5.3). For file-level browsing of script files, see [File Browser Interface](#5.1).

## Architecture Overview

The Scene Script Browser operates as a specialized frontend interface that leverages the core database API system to access and display scene script data from multiple related DBC tables.

```mermaid
graph TB
    subgraph "Frontend Interface"
        SceneScriptHTML["scenescript.html"]
        TableContainer["#tableContainer<br/>DataTable Package List"]
        ScriptContainer["#scriptContainer<br/>Lua Code Display"]
    end
    
    subgraph "Core Functions"
        LoadSceneScript["loadSceneScript()<br/>Main loader"]
        HandlePackageMember["handlePackageMember()<br/>Recursive processor"]
        FetchDBRow["fetchDBRow()<br/>DBC API wrapper"]
        CopyScript["copyScript()<br/>Clipboard helper"]
    end
    
    subgraph "DBC API Layer"
        DBCDataEndpoint["/dbc/data/<br/>Package listing"]
        DBCFindEndpoint["/dbc/find/<br/>Script lookup"]
        DBCHeaderEndpoint["/dbc/header/<br/>Table metadata"]
    end
    
    subgraph "Database Tables"
        SceneScriptPackage["SceneScriptPackage<br/>Main package records"]
        SceneScriptPackageMember["SceneScriptPackageMember<br/>Package contents"]
        SceneScript["SceneScript<br/>Script metadata"]
        SceneScriptText["SceneScriptText<br/>Lua script content"]
    end
    
    SceneScriptHTML --> TableContainer
    SceneScriptHTML --> ScriptContainer
    
    TableContainer --> LoadSceneScript
    LoadSceneScript --> HandlePackageMember
    HandlePackageMember --> FetchDBRow
    FetchDBRow --> DBCFindEndpoint
    
    TableContainer --> DBCDataEndpoint
    TableContainer --> DBCHeaderEndpoint
    
    DBCDataEndpoint --> SceneScriptPackage
    DBCFindEndpoint --> SceneScriptPackageMember
    DBCFindEndpoint --> SceneScript
    DBCFindEndpoint --> SceneScriptText
    
    ScriptContainer --> CopyScript
```

Sources: [wwwroot/dbc/scenescript.html:1-355]()

## User Interface Components

The Scene Script Browser implements a two-pane layout with specialized functionality for scene script exploration.

### Package Table Interface

The left pane displays a paginated DataTable showing available scene script packages with standard DBC browsing capabilities including search, filtering, and sorting.

```mermaid
graph LR
    subgraph "Table Features"
        DataTable["#dbtable<br/>DataTable Instance"]
        BuildFilter["#buildFilter<br/>Build Selection"]
        TableHeaders["Dynamic Headers<br/>from DBC definition"]
    end
    
    subgraph "Table Configuration"
        ServerSide["serverSide: true<br/>Pagination backend"]
        Processing["processing: true<br/>Loading states"]
        Search["Global search<br/>and column filters"]
    end
    
    subgraph "Row Selection"
        ClickHandler["tbody tr td click<br/>Row selection"]
        SelectedClass["tr.selected<br/>Visual highlight"]
        LoadTrigger["loadSceneScript()<br/>Script loading"]
    end
    
    DataTable --> ServerSide
    DataTable --> Processing
    DataTable --> Search
    BuildFilter --> DataTable
    TableHeaders --> DataTable
    
    ClickHandler --> SelectedClass
    ClickHandler --> LoadTrigger
```

Sources: [wwwroot/dbc/scenescript.html:175-311]()

### Script Viewer Interface

The right pane displays the assembled Lua script content with syntax highlighting and debugging information.

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Syntax Highlighting | highlight.js with Lua language | Code readability |
| Copy Function | Clipboard API | Script extraction |
| Debug Comments | WoW.tools annotations | Package structure visibility |
| Monospace Font | CSS styling | Code formatting |
| Scroll Container | Overflow handling | Large script navigation |

Sources: [wwwroot/dbc/scenescript.html:52-61](), [wwwroot/dbc/scenescript.html:164-174](), [wwwroot/dbc/scenescript.html:314-316]()

## Script Loading Process

The system implements a sophisticated recursive loading process to handle complex scene script package structures.

```mermaid
flowchart TD
    RowClick["User clicks package row"]
    LoadSceneScript["loadSceneScript(packageid, build)"]
    FetchMembers["fetchDBRow(scenescriptpackagemember)"]
    SortMembers["Sort by OrderIndex"]
    
    subgraph "For Each Member"
        CheckType{"Has ChildSceneScriptPackageID?"}
        HandleChild["Recursive handlePackageMember()"]
        FetchScript["fetchDBRow(scenescript)"]
        FetchText["fetchDBRow(scenescripttext)"]
        AppendScript["Append to scriptContainer"]
    end
    
    FollowChain["Follow NextSceneScriptID chain"]
    HighlightSyntax["hljs.highlightBlock()"]
    
    RowClick --> LoadSceneScript
    LoadSceneScript --> FetchMembers
    FetchMembers --> SortMembers
    SortMembers --> CheckType
    
    CheckType -->|Yes| HandleChild
    CheckType -->|No| FetchScript
    HandleChild --> HandleChild
    FetchScript --> FetchText
    FetchText --> AppendScript
    AppendScript --> FollowChain
    FollowChain --> HighlightSyntax
```

Sources: [wwwroot/dbc/scenescript.html:103-118](), [wwwroot/dbc/scenescript.html:120-156]()

## Database Schema Integration

The Scene Script Browser integrates with four key DBC tables to construct complete scene scripts from their component parts.

### Table Relationships

```mermaid
erDiagram
    SceneScriptPackage {
        int ID
        string Name
    }
    
    SceneScriptPackageMember {
        int ID
        int SceneScriptPackageID
        int SceneScriptID
        int ChildSceneScriptPackageID
        int OrderIndex
    }
    
    SceneScript {
        int ID
        int NextSceneScriptID
    }
    
    SceneScriptText {
        int ID
        string Name
        string Script
    }
    
    SceneScriptPackage ||--o{ SceneScriptPackageMember : "contains"
    SceneScriptPackageMember }o--|| SceneScript : "references"
    SceneScript ||--|| SceneScriptText : "has content"
    SceneScriptPackageMember }o--o| SceneScriptPackage : "child package"
```

### Data Access Pattern

The system uses the `/dbc/find/` API endpoint to perform targeted lookups across these tables:

| Query Pattern | Purpose | Implementation |
|---------------|---------|----------------|
| `scenescriptpackagemember?col=SceneScriptPackageID&val={id}` | Get package contents | [Line 107]() |
| `scenescript?col=ID&val={id}` | Get script metadata | [Line 135]() |
| `scenescripttext?col=ID&val={id}` | Get Lua script content | [Line 136]() |

Sources: [wwwroot/dbc/scenescript.html:107-162]()

## Error Handling and Edge Cases

The system implements comprehensive error handling for common issues with encrypted or missing script data.

### Missing Script Detection

```mermaid
graph TD
    FetchScript["fetchDBRow() returns empty array"]
    CheckLength{"response.length == 0"}
    AddDebugComment["Add '!!! SceneScript ID X not found, possibly encrypted'"]
    Continue["Continue processing"]
    
    FetchScript --> CheckLength
    CheckLength -->|true| AddDebugComment
    CheckLength -->|false| Continue
    AddDebugComment --> Continue
```

### Script Chain Following

The system automatically follows `NextSceneScriptID` links to construct complete script sequences:

```javascript
while (sceneRow[0].NextSceneScriptID != '0') {
    var sceneID = sceneRow[0].NextSceneScriptID;
    // Fetch and append next script in chain
}
```

Sources: [wwwroot/dbc/scenescript.html:137-155]()

## Build Selection Integration

The Scene Script Browser integrates with the core build management system to allow viewing scripts across different game versions.

```mermaid
graph LR
    ManifestAPI["/casc/listManifests"]
    BuildFilter["#buildFilter dropdown"]
    URLParams["URL ?build= parameter"]
    LoadTable["loadTable() with build"]
    
    ManifestAPI --> BuildFilter
    URLParams --> BuildFilter
    BuildFilter --> LoadTable
```

The build parameter is passed to all DBC API calls to ensure version-consistent data retrieval.

Sources: [wwwroot/dbc/scenescript.html:80-100](), [wwwroot/dbc/scenescript.html:317-351]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dotnet.yml](.github/workflows/dotnet.yml)
- [.gitmodules](.gitmodules)
- [wow.tools.local.sln](wow.tools.local.sln)

</details>



This guide provides comprehensive information for developers who want to contribute to or extend wow.tools.local. It covers the development environment setup, project architecture, build processes, and contribution guidelines.

For information about using the application as an end user, see [Getting Started](#2). For detailed API documentation, see [API Reference](#4).

## Development Environment Setup

### Prerequisites

wow.tools.local requires the following development tools:

| Tool | Version | Purpose |
|------|---------|---------|
| .NET SDK | 9.0.x | Primary runtime and compilation |
| Git | Latest | Source control and submodule management |
| Visual Studio/VS Code | Latest | Recommended IDE |

### Repository Setup

The project uses git submodules extensively for modular architecture. Clone with recursive submodule initialization:

```bash
git clone --recursive https://github.com/Marlamin/wow.tools.local
```

If already cloned, initialize submodules:

```bash
git submodule update --init --recursive
```

### Building the Project

The solution uses standard .NET build processes:

```bash
dotnet restore
dotnet build
dotnet run
```

Sources: [wow.tools.local.sln:1-67](), [.github/workflows/dotnet.yml:46-49]()

## Project Structure and Dependencies

### Solution Architecture

The Visual Studio solution contains multiple interconnected projects organized as a main application with supporting libraries:

```mermaid
graph TB
    subgraph "Main Application"
        WTL["wow.tools.local<br/>(ASP.NET Core)"]
    end
    
    subgraph "Data Access Libraries"
        CascLib["CascLib<br/>(Archive Access)"]
        TACTSharp["TACTSharp<br/>(Alternative Access)"]
    end
    
    subgraph "Database Libraries"
        DBCD["DBCD<br/>(Database Reading)"]
        DBCDIO["DBCD.IO<br/>(I/O Operations)"]
    end
    
    subgraph "Processing Libraries"
        WoWFormatLib["WoWFormatLib<br/>(File Parsing)"]
        WoWNamingLib["WoWNamingLib<br/>(Auto Naming)"]
        DBDiffer["DBDiffer<br/>(Database Diffing)"]
    end
    
    WTL --> CascLib
    WTL --> TACTSharp
    WTL --> DBCD
    WTL --> DBCDIO
    WTL --> WoWFormatLib
    WTL --> WoWNamingLib
    WTL --> DBDiffer
    
    DBCD --> DBCDIO
```

### Git Submodules

The project uses six git submodules, each maintained as separate repositories:

| Submodule | Repository | Purpose |
|-----------|------------|---------|
| `CascLib` | Marlamin/CascLib | Primary CASC archive access |
| `DBCD` | wowdev/DBCD | Database file reading |
| `DBDiffer` | Marlamin/DBDiffer | Database comparison tools |
| `WoWFormatLib` | Marlamin/WoWFormatLib | Game file format parsing |
| `WoWNamingLib` | Marlamin/WoWNamingLib | Automatic file naming |
| `TACTSharp` | Marlamin/TACTSharp | Alternative CASC implementation |

### Dependency Management

Submodule updates require careful coordination:

```bash
# Update all submodules to latest
git submodule update --remote

# Update specific submodule
git submodule update --remote WoWFormatLib
```

Sources: [.gitmodules:1-19](), [wow.tools.local.sln:6-21]()

## Build System and CI/CD

### GitHub Actions Workflow

The project uses GitHub Actions for automated building and release management:

```mermaid
flowchart LR
    subgraph "Trigger"
        TagPush["Tag Push<br/>(Release)"]
    end
    
    subgraph "Release Creation"
        CreateRelease["create_release<br/>(softprops/action-gh-release)"]
    end
    
    subgraph "Multi-Platform Build"
        LinuxBuild["linux-x64<br/>(ubuntu-latest)"]
        WindowsBuild["win-x64<br/>(windows-latest)"]
        MacOSBuild["osx-x64<br/>(macos-latest)"]
    end
    
    subgraph "Build Steps"
        Checkout["Checkout<br/>(submodules: recursive)"]
        SetupDotNet["Setup .NET 9.0.x"]
        Restore["dotnet restore"]
        Publish["dotnet publish<br/>(self-contained)"]
        Test["dotnet test"]
        Archive["Zip Release"]
        Upload["Upload to Release"]
    end
    
    TagPush --> CreateRelease
    CreateRelease --> LinuxBuild
    CreateRelease --> WindowsBuild
    CreateRelease --> MacOSBuild
    
    LinuxBuild --> Checkout
    WindowsBuild --> Checkout
    MacOSBuild --> Checkout
    
    Checkout --> SetupDotNet
    SetupDotNet --> Restore
    Restore --> Publish
    Publish --> Test
    Test --> Archive
    Archive --> Upload
```

### Build Configuration

The workflow produces self-contained executables for three platforms:

| Platform | Runtime Target | Build Output |
|----------|----------------|--------------|
| Linux | `linux-x64` | `Release-linux-x64.zip` |
| Windows | `win-x64` | `Release-win-x64.zip` |
| macOS | `osx-x64` | `Release-osx-x64.zip` |

Key build parameters:
- **Framework**: `net9.0`
- **Configuration**: `Release`
- **Self-contained**: `true`
- **Submodules**: Recursively included

Sources: [.github/workflows/dotnet.yml:1-62]()

## Code Architecture Overview

### Service Layer Organization

The application follows a layered architecture with clear separation of concerns:

```mermaid
graph TB
    subgraph "Presentation Layer"
        Controllers["API Controllers<br/>(CASCController, ListfileController, etc.)"]
        StaticFiles["Static Web Content<br/>(HTML, JS, CSS)"]
    end
    
    subgraph "Service Layer"
        CASCService["CASCService<br/>(Primary data access)"]
        SettingsManager["SettingsManager<br/>(Configuration)"]
        Database["SQLite Database<br/>(Local storage)"]
    end
    
    subgraph "External Libraries"
        CascLibCore["CascLib.CascHandler"]
        TACTSharpCore["TACTSharp.Container"]
        DBCDCore["DBCD.Storage"]
        WoWFormatCore["WoWFormatLib.FileReaders"]
    end
    
    Controllers --> CASCService
    Controllers --> SettingsManager
    Controllers --> Database
    
    CASCService --> CascLibCore
    CASCService --> TACTSharpCore
    CASCService --> DBCDCore
    CASCService --> WoWFormatCore
```

### Key Components

The main application integrates several critical components:

| Component | Responsibility | Primary Classes |
|-----------|----------------|-----------------|
| CASC Access | File system interaction | `CASCService`, `CASCHandler` |
| Database Management | DBC/DB2 processing | `DBCManager`, `Storage` |
| File Processing | Content analysis | `WoWFormatLib.FileReaders` |
| Web API | HTTP endpoints | `CASCController`, `ListfileController` |
| Configuration | Settings management | `SettingsManager` |

Sources: Architecture diagrams, submodule references

## Testing and Quality Assurance

### Automated Testing

The CI/CD pipeline includes automated testing via `dotnet test`. Tests run after successful compilation but before artifact creation:

```bash
dotnet test --no-build --verbosity normal
```

### Development Testing

For local development testing:

```bash
# Run all tests
dotnet test

# Run with detailed output
dotnet test --verbosity detailed

# Run specific test project
dotnet test path/to/test/project
```

### Quality Gates

The build process enforces quality gates:
1. **Compilation**: Must compile without errors
2. **Testing**: All tests must pass
3. **Packaging**: Successfully create deployment artifacts

Sources: [.github/workflows/dotnet.yml:50-51]()

## Contributing Guidelines

### Development Workflow

1. **Fork and Clone**: Fork the repository and clone with submodules
2. **Branch Creation**: Create feature branches from `main`
3. **Development**: Make changes following project conventions
4. **Testing**: Ensure all tests pass locally
5. **Pull Request**: Submit PR with clear description

### Submodule Contributions

For changes requiring submodule updates:

1. **Upstream First**: Contribute to the upstream submodule repository
2. **Reference Update**: Update the submodule reference in main project
3. **Testing**: Verify compatibility with updated submodule
4. **Documentation**: Update relevant documentation

### Code Standards

- Follow .NET coding conventions
- Maintain API compatibility
- Include appropriate error handling
- Document public interfaces
- Test new functionality

### Release Process

Releases are automated through GitHub Actions:
1. **Tag Creation**: Create and push a version tag
2. **Automated Build**: CI/CD builds multi-platform releases
3. **Artifact Publishing**: Binaries automatically uploaded to GitHub Releases

Sources: [.github/workflows/dotnet.yml:3-6](), [.gitmodules:1-19]()

---

# Page: Build System and CI/CD

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dotnet.yml](.github/workflows/dotnet.yml)

</details>



This document covers the automated build system and continuous integration/continuous deployment (CI/CD) pipeline for wow.tools.local. The build system handles automated compilation, testing, and release distribution across multiple platforms using GitHub Actions.

For information about managing dependencies and submodules that are part of the build process, see [Dependencies and Submodules](#7.2).

## GitHub Actions Workflow Overview

The wow.tools.local project uses a single GitHub Actions workflow defined in `.github/workflows/dotnet.yml` that handles both building and releasing the application. The workflow is triggered exclusively on tag pushes, implementing a tag-based release strategy.

### Workflow Trigger and Structure

The CI/CD pipeline consists of two sequential jobs: `create_release` and `build`. The workflow only activates when tags are pushed to the repository, ensuring that releases are intentional and version-controlled.

```mermaid
flowchart TD
    TagPush["Tag Push Event"]
    CreateRelease["create_release Job"]
    BuildMatrix["build Job Matrix"]
    
    subgraph "Matrix Builds"
        LinuxBuild["linux-x64 Build<br/>ubuntu-latest"]
        WindowsBuild["win-x64 Build<br/>windows-latest"] 
        MacOSBuild["osx-x64 Build<br/>macos-latest"]
    end
    
    subgraph "Build Steps"
        Checkout["actions/checkout@v3<br/>recursive submodules"]
        SetupDotNet["actions/setup-dotnet@v3<br/>.NET 9.0.x"]
        Restore["dotnet restore"]
        Build["dotnet publish"]
        Test["dotnet test"]
        Archive["thedoctor0/zip-release"]
        Upload["softprops/action-gh-release"]
    end
    
    TagPush --> CreateRelease
    CreateRelease --> BuildMatrix
    BuildMatrix --> LinuxBuild
    BuildMatrix --> WindowsBuild
    BuildMatrix --> MacOSBuild
    
    LinuxBuild --> Checkout
    WindowsBuild --> Checkout
    MacOSBuild --> Checkout
    
    Checkout --> SetupDotNet
    SetupDotNet --> Restore
    Restore --> Build
    Build --> Test
    Test --> Archive
    Archive --> Upload
```

Sources: [.github/workflows/dotnet.yml:1-62]()

## Release Creation Process

The `create_release` job uses the `softprops/action-gh-release` action to create a GitHub release with the tag name as the release name. The release is created as a public, non-draft release without automatically generated release notes.

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `name` | `${{ github.ref_name }}` | Uses the tag name as release name |
| `draft` | `false` | Creates public release immediately |
| `prerelease` | `false` | Marks as stable release |
| `generate_release_notes` | `false` | Disables automatic release notes |

Sources: [.github/workflows/dotnet.yml:9-20]()

## Multi-Platform Build Process

The build system uses a matrix strategy to compile the application for three target platforms simultaneously. Each matrix job runs on the appropriate operating system and targets the corresponding runtime identifier.

### Build Matrix Configuration

```mermaid
graph TB
    subgraph "Build Matrix Strategy"
        LinuxMatrix["kind: linux<br/>os: ubuntu-latest<br/>target: linux-x64"]
        WindowsMatrix["kind: windows<br/>os: windows-latest<br/>target: win-x64"]
        MacOSMatrix["kind: macOS<br/>os: macos-latest<br/>target: osx-x64"]
    end
    
    subgraph "Build Commands"
        PublishCmd["dotnet publish -c Release<br/>-r target --self-contained<br/>-f net9.0"]
        TestCmd["dotnet test --no-build<br/>--verbosity normal"]
    end
    
    subgraph "Output Artifacts"
        LinuxZip["Release-linux-x64.zip"]
        WindowsZip["Release-win-x64.zip"]
        MacOSZip["Release-osx-x64.zip"]
    end
    
    LinuxMatrix --> PublishCmd
    WindowsMatrix --> PublishCmd
    MacOSMatrix --> PublishCmd
    
    PublishCmd --> TestCmd
    TestCmd --> LinuxZip
    TestCmd --> WindowsZip
    TestCmd --> MacOSZip
```

### Build Configuration Details

The build process uses specific .NET publish parameters:

- **Configuration**: Release mode (`-c Release`)
- **Runtime**: Platform-specific runtime identifier (`-r ${{ matrix.target }}`)
- **Self-contained**: Includes .NET runtime (`--self-contained`)
- **Target Framework**: .NET 9.0 (`-f net9.0`)

Sources: [.github/workflows/dotnet.yml:24-49]()

## Submodule Handling

The checkout step includes recursive submodule initialization, ensuring all git submodules are properly downloaded and initialized before the build process begins. This is critical for wow.tools.local as it depends on several external repositories as submodules.

```yaml
- uses: actions/checkout@v3
  with:
    submodules: recursive
```

Sources: [.github/workflows/dotnet.yml:39-41]()

## Testing and Quality Assurance

The workflow includes automated testing as part of the build process. Tests run after the build completes but before artifact creation, ensuring that broken builds are not released.

### Test Execution Parameters

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `--no-build` | - | Uses already compiled binaries |
| `--verbosity normal` | - | Standard test output verbosity |

The test step runs `dotnet test` with the `--no-build` flag to use the binaries created during the publish step, avoiding redundant compilation.

Sources: [.github/workflows/dotnet.yml:50-51]()

## Artifact Management and Distribution

After successful builds and tests, the workflow creates platform-specific ZIP archives and uploads them to the GitHub release.

### Archive Creation Process

```mermaid
flowchart LR
    PublishDir["bin/Release/net9.0/<br/>target/publish/"]
    ZipAction["thedoctor0/zip-release@main"]
    ZipFile["Release-target.zip"]
    ReleaseUpload["softprops/action-gh-release<br/>file upload"]
    
    PublishDir --> ZipAction
    ZipAction --> ZipFile
    ZipFile --> ReleaseUpload
```

The archive process uses the following configuration:

- **Source Directory**: `${{ github.workspace }}/bin/Release/net9.0/${{ matrix.target }}/publish`
- **Archive Type**: ZIP
- **Filename Pattern**: `Release-${{ matrix.target }}.zip`
- **Upload Target**: GitHub release created in the first job

Sources: [.github/workflows/dotnet.yml:52-61]()

## Dependencies and Build Environment

The build environment setup includes:

- **.NET SDK Version**: 9.0.x (latest patch)
- **Dependency Restoration**: Automatic via `dotnet restore`
- **Submodule Management**: Recursive checkout of all submodules
- **Platform Support**: Cross-platform builds on native runners

The workflow ensures consistent builds across all supported platforms by using the same .NET version and build commands while running on platform-appropriate GitHub Actions runners.

Sources: [.github/workflows/dotnet.yml:42-47]()

---

# Page: Dependencies and Submodules

# Dependencies and Submodules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [wow.tools.local.sln](wow.tools.local.sln)

</details>



This document covers the management of git submodules and external library dependencies in wow.tools.local. It provides guidance for developers on how to work with the project's modular architecture, update dependencies, and understand the relationships between components.

For information about the overall project structure and high-level architecture, see [Project Structure and Dependencies](#1.2). For details about the build system and CI/CD processes, see [Build System and CI/CD](#7.1).

## Git Submodules Overview

The wow.tools.local project uses git submodules to manage its core dependencies as separate repositories. This approach allows for independent development and versioning of each component while maintaining a cohesive build system.

### Submodule Repository Structure

The following diagram shows the git submodule structure and their repository sources:

```mermaid
graph TB
    subgraph "Main Repository"
        MainRepo["wow.tools.local<br/>Main Application"]
    end
    
    subgraph "Core Data Access"
        CascLib["CascLib<br/>github.com/Marlamin/CascLib"]
        TACTSharp["TACTSharp<br/>github.com/Marlamin/TACTSharp"]
    end
    
    subgraph "Database Management"
        DBCD["DBCD<br/>github.com/wowdev/DBCD"]
        DBDiffer["DBDiffer<br/>github.com/Marlamin/DBDiffer"]
    end
    
    subgraph "File Processing"
        WoWFormatLib["WoWFormatLib<br/>github.com/Marlamin/WoWFormatLib"]
        WoWNamingLib["WoWNamingLib<br/>github.com/Marlamin/WoWNamingLib"]
    end
    
    MainRepo --> CascLib
    MainRepo --> TACTSharp
    MainRepo --> DBCD
    MainRepo --> DBDiffer
    MainRepo --> WoWFormatLib
    MainRepo --> WoWNamingLib
```

**Sources:** [.gitmodules:1-18]()

### Submodule Functionality

| Submodule | Purpose | Maintainer | Key Features |
|-----------|---------|------------|--------------|
| `CascLib` | Primary CASC archive access | Marlamin | File extraction, archive reading, encryption handling |
| `TACTSharp` | Alternative TACT protocol implementation | Marlamin | Online CDN access, remote file serving |
| `DBCD` | Database file reading and parsing | wowdev community | DBC/DB2 file support, hotfix application |
| `DBDiffer` | Database comparison and diffing | Marlamin | Build comparison, change detection |
| `WoWFormatLib` | Game file format parsing | Marlamin | M2, WMO, ADT, and other format support |
| `WoWNamingLib` | Automatic file naming system | Marlamin | Content analysis, filename generation |

**Sources:** [.gitmodules:1-18](), [wow.tools.local.sln:6-21]()

## Solution Structure and Project Dependencies

The Visual Studio solution integrates all submodules as individual projects with specific dependency relationships:

### Project Dependency Graph

```mermaid
graph TD
    subgraph "Solution Projects"
        MainProject["wow.tools.local<br/>(Main Web Application)"]
        CascLibProj["CascLib<br/>(CascLib/CascLib/CascLib.csproj)"]
        TACTSharpProj["TACTSharp<br/>(TACTSharp/TACTSharp/TACTSharp.csproj)"]
        DBCDProj["DBCD<br/>(DBCD/DBCD/DBCD.csproj)"]
        DBCDIOProj["DBCD.IO<br/>(DBCD/DBCD.IO/DBCD.IO.csproj)"]
        DBDifferProj["DBDiffer<br/>(DBDiffer/DBDiffer/DBDiffer.csproj)"]
        WoWFormatLibProj["WoWFormatLib<br/>(WoWFormatLib/WoWFormatLib/WoWFormatLib.csproj)"]
        WoWNamingLibProj["WoWNamingLib<br/>(WoWNamingLib/WoWNamingLib/WoWNamingLib.csproj)"]
    end
    
    MainProject --> CascLibProj
    MainProject --> TACTSharpProj
    MainProject --> DBCDProj
    MainProject --> DBDifferProj
    MainProject --> WoWFormatLibProj
    MainProject --> WoWNamingLibProj
    
    DBCDProj --> DBCDIOProj
    WoWNamingLibProj --> WoWFormatLibProj
    DBDifferProj --> DBCDProj
```

**Sources:** [wow.tools.local.sln:6-21]()

### Build Configuration

All projects in the solution support both `Debug` and `Release` configurations. The build system processes submodules in dependency order to ensure proper compilation:

```mermaid
graph LR
    subgraph "Build Order"
        Step1["1. DBCD.IO"]
        Step2["2. CascLib, TACTSharp"]
        Step3["3. DBCD, WoWFormatLib"]
        Step4["4. DBDiffer, WoWNamingLib"]
        Step5["5. wow.tools.local"]
    end
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
```

**Sources:** [wow.tools.local.sln:22-66]()

## Managing Submodules

### Initial Setup

When cloning the repository, submodules must be initialized and updated:

```bash
git clone --recursive https://github.com/Marlamin/wow.tools.local
# Or if already cloned:
git submodule update --init --recursive
```

### Updating Submodules

Submodules can be updated individually or collectively:

```bash
# Update specific submodule to latest commit
git submodule update --remote CascLib

# Update all submodules
git submodule update --remote

# Commit submodule updates
git add .gitmodules CascLib DBCD DBDiffer WoWFormatLib WoWNamingLib TACTSharp
git commit -m "Update submodules"
```

### Working with Submodule Changes

When working on submodule improvements:

1. Navigate to the submodule directory
2. Create and checkout a feature branch
3. Make changes and commit to the submodule
4. Push changes to the submodule repository
5. Update the parent repository to reference the new commit

```bash
cd CascLib
git checkout -b feature/improvement
# Make changes
git commit -m "Implement improvement"
git push origin feature/improvement
cd ..
git add CascLib
git commit -m "Update CascLib with improvements"
```

**Sources:** [.gitmodules:1-18]()

## Dependency Update Considerations

### Version Compatibility

When updating submodules, consider compatibility requirements:

- **API Changes**: Breaking changes in submodules may require updates to the main application
- **Build Dependencies**: Ensure all submodules use compatible .NET versions and NuGet packages
- **Feature Dependencies**: New features may require coordinated updates across multiple submodules

### Testing After Updates

After updating submodules, verify functionality across key areas:

| Component | Test Areas |
|-----------|------------|
| `CascLib` | File extraction, archive mounting, encryption |
| `TACTSharp` | Online mode functionality, CDN access |
| `DBCD` | Database loading, hotfix application |
| `DBDiffer` | Build comparison accuracy |
| `WoWFormatLib` | Model parsing, file format support |
| `WoWNamingLib` | Automatic naming accuracy |

### Release Coordination

For stable releases, submodule updates should be coordinated:

1. Test individual submodule updates in isolation
2. Verify integration with dependent submodules
3. Update main application code if API changes occurred
4. Run full integration tests
5. Tag stable versions of updated submodules
6. Update parent repository references to tagged versions

**Sources:** [wow.tools.local.sln:6-66]()