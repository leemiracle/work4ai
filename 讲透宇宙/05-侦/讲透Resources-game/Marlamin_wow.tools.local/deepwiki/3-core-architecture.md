<!-- source: DeepWiki mcp.deepwiki.com · repo Marlamin/wow.tools.local · page 3 Core Architecture · fetched 2026-11-16 -->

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

