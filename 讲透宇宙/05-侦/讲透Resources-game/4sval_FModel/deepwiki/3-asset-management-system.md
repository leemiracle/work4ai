<!-- source: DeepWiki mcp.deepwiki.com · repo 4sval/FModel · page 3 Asset Management System · fetched 2026-11-16 -->

# Asset Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Enums.cs](FModel/Enums.cs)
- [FModel/Resources/Lua.xshd](FModel/Resources/Lua.xshd)
- [FModel/ViewModels/CUE4ParseViewModel.cs](FModel/ViewModels/CUE4ParseViewModel.cs)
- [FModel/ViewModels/GameFileViewModel.cs](FModel/ViewModels/GameFileViewModel.cs)
- [FModel/Views/Resources/Colors.xaml](FModel/Views/Resources/Colors.xaml)
- [FModel/Views/Resources/Converters/FileToGeometryConverter.cs](FModel/Views/Resources/Converters/FileToGeometryConverter.cs)
- [FModel/Views/Resources/Converters/FolderToGeometryConverter.cs](FModel/Views/Resources/Converters/FolderToGeometryConverter.cs)
- [FModel/Views/Resources/Icons.xaml](FModel/Views/Resources/Icons.xaml)

</details>



## Purpose and Scope

The Asset Management System is the core subsystem responsible for discovering, loading, parsing, and managing Unreal Engine game assets in FModel. It orchestrates the integration with the CUE4Parse library, manages virtual file system (VFS) archives, handles encryption keys, and routes assets to appropriate processors based on their type.

This document provides an overview of the asset management architecture and key workflows. For detailed information about specific subsystems, see:
- CUE4Parse library integration: [CUE4Parse Integration](#3.1)
- File provider types and VFS mounting: [File Provider Architecture](#3.2)
- Complete asset loading flow: [Loading & Extraction Pipeline](#3.3)
- Game detection and directory selection: [Game Directory Management](#3.4)
- Encryption key handling: [AES Key Management](#3.5)

---

## System Architecture

The asset management system is built around the `CUE4ParseViewModel` class, which acts as the central orchestrator for all asset-related operations. It integrates with the external CUE4Parse library for parsing Unreal Engine packages and manages the complete lifecycle from archive discovery to asset extraction.

### Core Components Diagram

```mermaid
graph TB
    CUE4ParseVM["CUE4ParseViewModel"]
    Provider["AbstractVfsFileProvider<br/>(Provider property)"]
    
    subgraph "Provider Types"
        StreamedProvider["StreamedFileProvider<br/>Live game manifests"]
        DefaultProvider["DefaultFileProvider<br/>Local game files"]
    end
    
    subgraph "Child ViewModels"
        GameDirectory["GameDirectoryViewModel"]
        AssetsFolder["AssetsFolderViewModel"]
        SearchVM["SearchViewModel"]
        TabControl["TabControlViewModel"]
    end
    
    subgraph "Audio Providers"
        WwiseProvider["WwiseProvider<br/>_wwiseProviderLazy"]
        FModProvider["FModProvider<br/>_fmodProviderLazy"]
        CriWareProvider["CriWareProvider<br/>_criWareProviderLazy"]
    end
    
    subgraph "External Dependencies"
        CUE4Parse["CUE4Parse Library<br/>Parsing Engine"]
        Creator["CreatorPackage<br/>Icon Generation"]
        Snooper["Snooper<br/>3D Viewer"]
    end
    
    subgraph "Configuration"
        IoStoreOnDemand["ConfigIni<br/>IoStoreOnDemand"]
        UserSettings["UserSettings"]
    end
    
    CUE4ParseVM --> Provider
    Provider -.-> StreamedProvider
    Provider -.-> DefaultProvider
    
    CUE4ParseVM --> GameDirectory
    CUE4ParseVM --> AssetsFolder
    CUE4ParseVM --> SearchVM
    CUE4ParseVM --> TabControl
    
    CUE4ParseVM --> WwiseProvider
    CUE4ParseVM --> FModProvider
    CUE4ParseVM --> CriWareProvider
    
    CUE4ParseVM --> CUE4Parse
    CUE4ParseVM --> Creator
    CUE4ParseVM --> Snooper
    
    CUE4ParseVM --> IoStoreOnDemand
    CUE4ParseVM --> UserSettings
    
    Provider --> CUE4Parse
```

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:150-162]()

### Key Properties and State

The `CUE4ParseViewModel` maintains the following critical state:

| Property | Type | Purpose |
|----------|------|---------|
| `Provider` | `AbstractVfsFileProvider` | Central file provider instance (streamed or local) |
| `GameDirectory` | `GameDirectoryViewModel` | Manages game directory tree navigation |
| `AssetsFolder` | `AssetsFolderViewModel` | Manages asset folder hierarchy |
| `TabControl` | `TabControlViewModel` | Multi-tab display system for extracted assets |
| `SearchVm` | `SearchViewModel` | Asset search functionality |
| `SnooperViewer` | `Snooper` | 3D visualization window instance |
| `IoStoreOnDemand` | `ConfigIni` | Configuration for on-demand streaming archives |
| `WwiseProvider` | `WwiseProvider` | Lazy-loaded Wwise audio bank handler |
| `FmodProvider` | `FModProvider` | Lazy-loaded FMod audio bank handler |
| `CriWareProvider` | `CriWareProvider` | Lazy-loaded CriWare audio bank handler |

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:150-162]()

---

## Initialization Process

The initialization process follows a multi-stage sequence that sets up the file provider, loads encryption keys, mounts archives, and configures optional services like mappings and localization.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant App as ApplicationViewModel
    participant CUE4ParseVM as CUE4ParseViewModel
    participant Provider as AbstractVfsFileProvider
    participant ThreadWorker as ThreadWorkerViewModel
    participant AesManager as AesManagerViewModel
    participant API as ApiEndpointViewModel
    
    App->>CUE4ParseVM: new CUE4ParseViewModel()
    CUE4ParseVM->>CUE4ParseVM: Determine provider type<br/>(StreamedFileProvider or DefaultFileProvider)
    CUE4ParseVM->>Provider: Instantiate provider with VersionContainer
    Note over CUE4ParseVM: Provider configured with<br/>UE version, platform, custom versions
    
    App->>CUE4ParseVM: Initialize()
    CUE4ParseVM->>ThreadWorker: Begin(initialize task)
    
    alt StreamedFileProvider (Live Game)
        CUE4ParseVM->>API: GetManifest(cancellationToken)
        API-->>CUE4ParseVM: Manifest data
        CUE4ParseVM->>CUE4ParseVM: Parse manifest & register VFS files
    else DefaultFileProvider (Local Game)
        Note over CUE4ParseVM: Load IoStoreOnDemand.ini if exists
    end
    
    CUE4ParseVM->>Provider: Initialize()
    Note over Provider: Scans for .pak, .utoc files<br/>Registers VFS archives
    
    CUE4ParseVM->>CUE4ParseVM: Initialize audio providers (lazy)
    
    App->>AesManager: InitAes()
    AesManager->>CUE4ParseVM: LoadVfs(aesKeys)
    CUE4ParseVM->>Provider: SubmitKeys(aesKeys)
    CUE4ParseVM->>Provider: PostMount()
    Note over Provider: Mounts encrypted archives
```

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:168-190]()

### Provider Type Determination

The system selects between two provider types based on the configured game directory:

```mermaid
graph TD
    Start["Constructor<br/>CUE4ParseViewModel()"]
    CheckDir{"Check<br/>gameDirectory"}
    
    FNLive["Constants._FN_LIVE_TRIGGER"]
    ValLive["Constants._VAL_LIVE_TRIGGER"]
    LocalGame["Local Directory Path"]
    
    CreateStreamed["new StreamedFileProvider<br/>(FortniteLive or ValorantLive)"]
    CreateDefault["new DefaultFileProvider<br/>(gameDirectory)"]
    
    SpecialGames{"Special Game<br/>Detection"}
    AshEchoes["AshEchoes:<br/>AshEchoesFileProvider"]
    StandardDefault["Standard:<br/>DefaultFileProvider"]
    
    Start --> CheckDir
    CheckDir -->|Fortnite Live| FNLive
    CheckDir -->|Valorant Live| ValLive
    CheckDir -->|Other| LocalGame
    
    FNLive --> CreateStreamed
    ValLive --> CreateStreamed
    
    LocalGame --> SpecialGames
    SpecialGames -->|AshEchoes| AshEchoes
    SpecialGames -->|Default| StandardDefault
    
    AshEchoes --> CreateDefault
    StandardDefault --> CreateDefault
```

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:179-195]()

---

## Asset Discovery and Representation

Assets are discovered via the `AbstractVfsFileProvider` and represented in the UI through `GameFileViewModel`. This ViewModel bridges the raw `GameFile` data to UI-friendly properties including icons and categories.

### Asset Visualization Logic

The system uses specialized converters to determine the visual representation of assets based on their type and category.

| Code Entity | Purpose |
|-------------|---------|
| `EAssetCategory` | Enum defining logical groupings (Mesh, Texture, Animation, etc.) [FModel/Enums.cs:114-167]() |
| `GameFileViewModel.ResolveAsync` | Asynchronously determines asset type and category [FModel/ViewModels/GameFileViewModel.cs:136-166]() |
| `FileToGeometryConverter` | Maps `EAssetCategory` to specific XAML icons and colors [FModel/Views/Resources/Converters/FileToGeometryConverter.cs:9-103]() |
| `FolderToGeometryConverter` | Maps folder names to icons (e.g., "audio" -> `AudioIconAlt`) [FModel/Views/Resources/Converters/FolderToGeometryConverter.cs:9-47]() |

**Sources:** [FModel/ViewModels/GameFileViewModel.cs:91-100](), [FModel/Views/Resources/Converters/FileToGeometryConverter.cs:20-103]()

### Asset Categorization

```mermaid
graph LR
    GameFile["GameFile (CUE4Parse)"]
    GFVM["GameFileViewModel"]
    Category["EAssetCategory"]
    UI["WPF ListView Item"]
    
    GameFile --> GFVM
    GFVM -->|ResolveByPackageAsync| Category
    Category -->|FileToGeometryConverter| UI
    
    subgraph "Visual Resources"
        Icons["Icons.xaml (Geometry)"]
        Colors["Colors.xaml (Brushes)"]
    end
    
    UI -.-> Icons
    UI -.-> Colors
```

**Sources:** [FModel/ViewModels/GameFileViewModel.cs:187-208](), [FModel/Views/Resources/Icons.xaml:1-20](), [FModel/Views/Resources/Colors.xaml:1-61]()

---

## Asset Extraction Pipeline

Asset extraction is routed through the `Extract` method, which determines handling based on file extension and asset type.

### Extraction Entry Points

```mermaid
graph TB
    subgraph "User Actions"
        DoubleClick["User double-clicks asset"]
        RightClick["Right-click menu commands"]
        BulkFolder["Bulk folder operations"]
    end
    
    subgraph "Routing Layer"
        ThreadWorker["ThreadWorkerViewModel.Begin()"]
        ExtractSelected["CUE4ParseViewModel.ExtractSelected()"]
    end
    
    subgraph "Core Extraction"
        Extract["CUE4ParseViewModel.Extract()<br/>Main routing method"]
    end
    
    DoubleClick --> ThreadWorker
    RightClick --> ThreadWorker
    BulkFolder --> ThreadWorker
    
    ThreadWorker --> ExtractSelected
    ExtractSelected --> Extract
```

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:538-546](), [FModel/ViewModels/GameFileViewModel.cs:132-134]()

---

## Audio System Integration

The asset management system initializes three lazy-loaded audio providers for different audio middleware systems:

### Audio Provider Initialization

```mermaid
graph LR
    Initialize["Provider.Initialize()"]
    
    WwiseLazy["_wwiseProviderLazy = new Lazy&lt;WwiseProvider&gt;()"]
    FModLazy["_fmodProviderLazy = new Lazy&lt;FModProvider&gt;()"]
    CriWareLazy["_criWareProviderLazy = new Lazy&lt;CriWareProvider&gt;()"]
    
    WwiseAccess["Property: WwiseProvider"]
    FModAccess["Property: FmodProvider"]
    CriWareAccess["Property: CriWareProvider"]
    
    Initialize --> WwiseLazy
    Initialize --> FModLazy
    Initialize --> CriWareLazy
    
    WwiseLazy -.->|First access| WwiseAccess
    FModLazy -.->|First access| FModAccess
    CriWareLazy -.->|First access| CriWareAccess
```

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:157-162]()

---

## 3D Viewer Integration

The `CUE4ParseViewModel` maintains a singleton `Snooper` instance for 3D visualization.

### Snooper Initialization

```mermaid
graph TD
    GetSnooper["SnooperViewer Property Get"]
    CheckExists{"_snooper != null?"}
    Return["Return existing instance"]
    Create["Dispatcher.Invoke: new Snooper()"]
    
    GetSnooper --> CheckExists
    CheckExists -->|Yes| Return
    CheckExists -->|No| Create
    Create --> Return
```

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:119-148]()

The `Snooper` is configured with `Adaptive` VSync and a core profile targeting OpenGL 4.6 [FModel/ViewModels/CUE4ParseViewModel.cs:138-141]().

---

