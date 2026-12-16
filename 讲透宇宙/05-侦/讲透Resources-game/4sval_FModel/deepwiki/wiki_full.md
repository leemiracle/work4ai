# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature.yml](.github/ISSUE_TEMPLATE/feature.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/qa.yml](.github/workflows/qa.yml)
- [FModel/FModel.csproj](FModel/FModel.csproj)
- [FModel/MainWindow.xaml.cs](FModel/MainWindow.xaml.cs)
- [FModel/Properties/Resources.Designer.cs](FModel/Properties/Resources.Designer.cs)
- [FModel/Properties/Resources.resx](FModel/Properties/Resources.resx)
- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [README.md](README.md)

</details>



## Purpose

FModel is a modern, intuitive desktop application written in C# that serves as an **Unreal Engine Archives Explorer**. It enables users to browse, preview, extract, and convert assets from Unreal Engine 4 and Unreal Engine 5 game packages. By leveraging [CUE4Parse](https://github.com/FabianFG/CUE4Parse) as its core parsing library, FModel provides robust support for the latest archive formats, empowering users to understand game internals with ease [README.md:10-11]().

This page introduces FModel's high-level architecture, core capabilities, and technology stack. For installation instructions, see [Installation & Setup](#1.1). For first-time usage, see [Getting Started](#1.2). For detailed architecture documentation, see [Application Architecture](#2).

**Sources:** [README.md:10-11]()

---

## Core Capabilities

FModel provides a comprehensive suite of tools for game data analysis:

| Capability | Description | Related System |
|------------|-------------|----------------|
| **Archive Browsing** | Navigate directory structures within UE archives (.pak, .utoc files) | File Provider Architecture ([File Provider Architecture](#3.2)) |
| **Asset Extraction** | Parse and extract UE assets (.uasset, .umap files) | Asset Management System ([Asset Management System](#3)) |
| **Visual Previews** | Display textures, materials, and generated icons in tabs | Tab System ([Tab System & Content Display](#4.2)) |
| **3D Visualization** | Render meshes with materials in OpenGL via the Snooper viewer | Snooper 3D Viewer ([3D Visualization (Snooper)](#5)) |
| **Audio Playback** | Play audio from Wwise, FMod, and CriWare sound banks | Audio System ([Audio System](#8)) |
| **Icon Generation** | Create visual icons for game items (e.g., Fortnite, MultiVersus) | Creator System ([Icon Generation System](#7)) |
| **Encryption Handling** | Manage and apply AES encryption keys, including API fetching | AES Key Management ([AES Key Management](#3.5)) |

**Sources:** [README.md:10-11](), [MainWindow.xaml.cs:93-129]()

---

## Architecture Overview

FModel follows a layered architecture with clear separation of concerns, implementing the **Model-View-ViewModel (MVVM)** pattern for its UI layer.

### System Layers

```mermaid
graph TB
    subgraph "Presentation Layer (WPF)"
        MainWindow["MainWindow<br/>(FModel/MainWindow.xaml.cs)"]
        Snooper["Snooper Window<br/>(OpenTK/OpenGL)"]
        AudioPlayer["AudioPlayerView<br/>(Audio Player UI)"]
    end
    
    subgraph "Application Layer (ViewModels)"
        AppVM["ApplicationViewModel<br/>(FModel/ViewModels/ApplicationViewModel.cs)"]
        CUE4ParseVM["CUE4ParseViewModel<br/>(Asset Management)"]
        ThreadWorker["ThreadWorkerViewModel<br/>(Async Task Manager)"]
        TabControl["TabControlViewModel<br/>(Content Tabs)"]
    end
    
    subgraph "Data & Logic Layer"
        UserSettings["UserSettings<br/>(FModel/Settings/UserSettings.cs)"]
        AesManager["AesManagerViewModel<br/>(Encryption Keys)"]
        BackupManager["BackupManagerViewModel<br/>(File Snapshots)"]
    end
    
    subgraph "External Libraries"
        CUE4Parse["CUE4Parse<br/>(Core Parser)"]
        OpenTK["OpenTK<br/>(3D Graphics)"]
        SkiaSharp["SkiaSharp<br/>(2D Graphics)"]
    end
    
    MainWindow --> AppVM
    AppVM --> CUE4ParseVM
    AppVM --> ThreadWorker
    AppVM --> UserSettings
    CUE4ParseVM --> CUE4Parse
    AppVM --> AesManager
    AppVM --> BackupManager
```

**Sources:** [FModel/MainWindow.xaml.cs:25-27](), [FModel/ViewModels/ApplicationViewModel.cs:26-277]()

---

## Technology Stack

FModel is built using a modern .NET stack targeting Windows:

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Language** | C# (.NET 10.0) | Primary development language [FModel/FModel.csproj:5]() |
| **UI Framework** | WPF | Desktop UI rendering [FModel/FModel.csproj:6]() |
| **UI Toolkit** | AdonisUI | Modern UI theming and controls [NOTICE:3]() |
| **Asset Parser** | CUE4Parse | Core UE4/UE5 package parsing [README.md:11]() |
| **3D Rendering** | OpenTK (OpenGL) | 3D visualization in Snooper [NOTICE:16]() |
| **2D Graphics** | SkiaSharp | Icon generation and image manipulation [NOTICE:20]() |
| **Audio** | CSCore / vgmstream | Audio playback and decoding [NOTICE:6]() |
| **Rich Presence** | DiscordRichPresence | Discord status integration [FModel/MainWindow.xaml.cs:125-127]() |

**Sources:** [FModel/FModel.csproj:1-18](), [NOTICE:1-21](), [README.md:10-11]()

---

## Major Component Mapping

The following diagram maps FModel's major subsystems to their primary code entities, bridging the natural language concepts to specific classes:

```mermaid
graph TB
    subgraph "Core Orchestration"
        ApplicationService["ApplicationService<br/>(Global Access)"]
        AppVM["ApplicationViewModel<br/>(Main Coordinator)"]
    end
    
    subgraph "Asset Subsystem"
        CUE4ParseVM["CUE4ParseViewModel<br/>(Asset Hub)"]
        FileProvider["AbstractVfsFileProvider<br/>(VFS Mounting)"]
        LoadCommand["LoadCommand<br/>(Loading Logic)"]
    end
    
    subgraph "Task Management"
        ThreadWorkerVM["ThreadWorkerViewModel<br/>(Async Operations)"]
        FStatus["FStatus<br/>(Status Updates)"]
    end
    
    subgraph "Persistence"
        UserSettings["UserSettings.Default<br/>(Settings Singleton)"]
        DirSettings["DirectorySettings<br/>(Game Config)"]
    end
    
    ApplicationService --> AppVM
    AppVM --> CUE4ParseVM
    AppVM --> ThreadWorkerVM
    AppVM --> UserSettings
    CUE4ParseVM --> FileProvider
    CUE4ParseVM --> LoadCommand
    ThreadWorkerVM --> FStatus
    UserSettings --> DirSettings
```

**Sources:** [FModel/MainWindow.xaml.cs:25-27](), [FModel/ViewModels/ApplicationViewModel.cs:26-277](), [FModel/ViewModels/Commands/LoadCommand.cs:29-303]()

---

## Key Components Reference

### Application Core
*   `ApplicationViewModel`: The primary orchestrator for the application, managing the lifecycle of subsystems and initialization [FModel/ViewModels/ApplicationViewModel.cs:26-277]().
*   `ThreadWorkerViewModel`: Manages asynchronous background tasks to keep the UI responsive during intensive operations like asset extraction [FModel/MainWindow.xaml.cs:148-152]().
*   `ApplicationService`: Provides global static access to primary ViewModels like `ApplicationView` and `ThreadWorkerView` [FModel/MainWindow.xaml.cs:25-26]().

### Configuration & Initialization
*   `UserSettings`: Manages application-wide settings and per-game directory configurations [FModel/MainWindow.xaml.cs:35]().
*   `AesManagerViewModel`: Handles the acquisition and application of AES encryption keys required to decrypt game archives [FModel/MainWindow.xaml.cs:110]().
*   `Startup Flow`: On loading, FModel initializes native libraries (Oodle, Zlib, Detex, VgmStream) and sets up the CUE4Parse provider [FModel/MainWindow.xaml.cs:86-129]().

### Asset Operations
*   `LoadCommand`: Implements the logic for loading files from game directories, supporting various filtering modes like "All But New" or "All But Modified" [FModel/ViewModels/Commands/LoadCommand.cs:29-303]().
*   `BackupManagerViewModel`: Manages game file snapshots used to identify new or modified assets between game updates [FModel/ViewModels/BackupManagerViewModel.cs:21-118]().

**Sources:** [FModel/MainWindow.xaml.cs:25-136](), [FModel/ViewModels/ApplicationViewModel.cs:26-277](), [FModel/ViewModels/Commands/LoadCommand.cs:29-303]()

---

## Async Operation Architecture

FModel maintains a responsive UI by offloading blocking tasks (I/O, decompression, parsing) to background threads via the `ThreadWorkerViewModel`.

```mermaid
sequenceDiagram
    participant UI as UI Thread (WPF)
    participant TW as ThreadWorkerViewModel
    participant Task as Background Task
    participant Status as FStatus

    UI->>TW: Begin(cancellationToken)
    TW->>Status: SetStatus(EStatusKind.Loading)
    TW->>Task: Start Async Operation
    loop Progress Updates
        Task-->>Status: Update Progress/Text
    end
    Task-->>TW: Operation Complete
    TW->>Status: SetStatus(EStatusKind.Ready)
    TW-->>UI: Return Result
```

Users can cancel ongoing background operations by pressing `Escape`, which triggers `ThreadWorkerViewModel.Cancel()` [FModel/MainWindow.xaml.cs:148-152]().

**Sources:** [FModel/MainWindow.xaml.cs:148-152](), [FModel/ViewModels/ApplicationViewModel.cs:178-192]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/qa.yml](.github/workflows/qa.yml)
- [FModel/App.xaml.cs](FModel/App.xaml.cs)
- [FModel/FModel.csproj](FModel/FModel.csproj)
- [FModel/Properties/Resources.Designer.cs](FModel/Properties/Resources.Designer.cs)
- [FModel/Properties/Resources.resx](FModel/Properties/Resources.resx)
- [FModel/Settings/CustomDirectory.cs](FModel/Settings/CustomDirectory.cs)
- [FModel/Settings/DirectorySettings.cs](FModel/Settings/DirectorySettings.cs)
- [FModel/Settings/UserSettings.cs](FModel/Settings/UserSettings.cs)
- [FModel/ViewModels/GameSelectorViewModel.cs](FModel/ViewModels/GameSelectorViewModel.cs)
- [FModel/ViewModels/SettingsViewModel.cs](FModel/ViewModels/SettingsViewModel.cs)
- [README.md](README.md)

</details>



This page covers downloading FModel, the first-time startup process, automatic initialization, and initial configuration. For information about selecting and loading game archives after installation, see [Getting Started](#1.2). For detailed configuration and per-game settings, see [Configuration System](#2.2).

---

## Obtaining FModel

FModel is distributed as a standalone Windows application targeting `.NET 10.0` [FModel/FModel.csproj:5](). The recommended installation method is to download the latest release from the official repository.

**Download Location**: Latest releases are available at the repository's releases page, as indicated in [README.md:5]().

**Requirements**:
- **Operating System**: Windows 64-bit (Architecture `x64`) [FModel/FModel.csproj:13-14]().
- **Runtime**: .NET 10.0 Windows Desktop Runtime [FModel/FModel.csproj:5]().
- **Permissions**: Sufficient disk space and write permissions for output and log directories [App.xaml.cs:65-68]().

**Installation Method**: FModel is a portable application and does not require a traditional installation process. The CI pipeline produces a single-file executable [FModel/FModel.csproj:25]() that can be run from any folder with write access.

Sources: [FModel/FModel.csproj:1-33](), [README.md:1-33]()

---

## First Launch: Automatic Initialization

On first launch, FModel performs automatic initialization to establish its directory structure and configuration system. This process is handled within the `OnStartup` override of the `App` class [App.xaml.cs:34-133]().

### Initialization Data Flow

The following diagram maps the natural language startup steps to the code entities in `App.xaml.cs` and `UserSettings.cs`.

**Title: Application Startup and Directory Initialization**
```mermaid
flowchart TD
    Start["App.OnStartup"] --> LoadSettings["UserSettings.Default Initialization"]
    
    LoadSettings -->|"JsonConvert.DeserializeObject"| Deserialize["Load AppSettings.json<br/>(UserSettings.FilePath)"]
    LoadSettings -->|"Catch Exception"| CreateDefaults["new UserSettings()"]
    
    Deserialize --> CheckOutput{"Directory.Exists<br/>(OutputDirectory)?"}
    CreateDefaults --> CheckOutput
    
    CheckOutput -->|"No"| TryCreate["Directory.CreateDirectory<br/>(Path.Combine(BaseDir, 'Output'))"]
    CheckOutput -->|"Yes"| ValidateDirs["CacheManager.EnsureDirectories()"]
    
    TryCreate --> TestWrite{"File.Create Test"}
    TestWrite -->|"Success"| SetOutputDir["Set UserSettings.OutputDirectory"]
    TestWrite -->|"Fail"| ThrowError["Throw Exception<br/>(UnauthorizedAccessException)"]
    
    SetOutputDir --> ValidateDirs
    ValidateDirs --> CreateSubdirs["Create subdirectories:<br/>- Exports<br/>- Backups<br/>- Logs"]
    
    CreateSubdirs --> InitLogging["Initialize Serilog.Log.Logger"]
    InitLogging --> LogStartup["Log.Information(Version, OS, Runtime)"]
    LogStartup --> Complete["Ready for GameSelectorViewModel"]
```

**Directory Creation Logic**

The startup sequence validates and creates the following directory structure:

| Directory | Path Logic | Purpose | Code Reference |
|-----------|------------|---------|----------------|
| **Output** | User-configured or `./Output` | Root directory for all FModel data | [App.xaml.cs:52-64]() |
| **Exports** | `Output/Exports` | Default location for extracted assets | [App.xaml.cs:74-105]() |
| **Backups** | `Output/Backups` | Backup storage for change detection | [App.xaml.cs:108]() |
| **Logs** | `Output/Logs` | Application log files | [App.xaml.cs:110]() |
| **AppData** | `%AppData%/FModel` | Configuration and cache location | [App.xaml.cs:107]() |

**Permission Requirements**: FModel requires write access to its directory. If the application cannot create the Output directory in its current location, it throws an exception directing the user to relocate the executable [App.xaml.cs:65-68]().

Sources: [App.xaml.cs:34-126](), [FModel/Settings/UserSettings.cs:22-51]()

---

## Configuration Persistence

FModel uses a JSON-based configuration system managed by the `UserSettings` class [FModel/Settings/UserSettings.cs:24]().

**Title: Settings Persistence Architecture**
```mermaid
flowchart LR
    subgraph "Code Entity Space (FModel.Settings)"
        UserSettings["UserSettings.Default<br/>(Singleton)"]
        CurrentDir["UserSettings.CurrentDir<br/>(DirectorySettings)"]
        PerDirectory["UserSettings.PerDirectory<br/>(Dictionary&lt;string, DirectorySettings&gt;)"]
    end
    
    subgraph "FileSystem Space"
        AppSettingsJson["AppSettings.json<br/>(%AppData%/FModel/)"]
    end
    
    UserSettings -->|"Reference"| CurrentDir
    UserSettings -->|"Contains"| PerDirectory
    PerDirectory -->|"Maps Path to"| CurrentDir
    
    UserSettings <-->|"JsonConvert"| AppSettingsJson
    
    AppSettingsJson -.->|"App.OnStartup"| UserSettings
    UserSettings -.->|"App.AppExit"| AppSettingsJson
```

**Configuration File Location**

The settings file location is defined statically in `UserSettings`:

- **Release**: `%AppData%/FModel/AppSettings.json` [FModel/Settings/UserSettings.cs:30]()
- **Debug**: `%AppData%/FModel/AppSettings_Debug.json` [FModel/Settings/UserSettings.cs:28]()

**Save Behavior**

Settings are automatically saved when the application exits via the `AppExit` handler, which calls `UserSettings.Save()` [App.xaml.cs:139](). The save operation ensures that the current directory's settings are synchronized into the global dictionary before serialization [FModel/Settings/UserSettings.cs:39-44]().

Sources: [FModel/Settings/UserSettings.cs:22-51](), [App.xaml.cs:135-141]()

---

## Initial Configuration & Game Detection

After the initial setup, the user must configure a game directory. This is primarily handled by the `GameSelectorViewModel` [FModel/ViewModels/GameSelectorViewModel.cs:21]().

### Game Selection Process

FModel attempts to automate game discovery across various launchers (Epic, Steam, etc.) through the `EnumerateDetectedGames()` logic.

| Configuration Component | Code Entity | Responsibility |
|-------------------------|-------------|----------------|
| **Directory Settings** | `DirectorySettings` | Holds per-game metadata like UE Version and AES keys [FModel/Settings/DirectorySettings.cs:10]() |
| **Version Detection** | `TryDetectUeVersion` | Scans `.exe` files in the directory to determine UE4/UE5 version [FModel/ViewModels/GameSelectorViewModel.cs:83-147]() |
| **Custom Directories** | `CustomDirectory` | Provides quick-access paths for specific games like Fortnite or Valorant [FModel/Settings/CustomDirectory.cs:6-51]() |

### Detection Implementation

When a user selects a directory, FModel performs version detection by inspecting executable file metadata [FModel/ViewModels/GameSelectorViewModel.cs:149-165]():

```csharp
private bool TryGetUeVersionFromExe(string exePath, out EGame ueVersion)
{
    var info = FileVersionInfo.GetVersionInfo(exePath);
    ueVersion = info.FileMajorPart switch
    {
        4 => (EGame) Math.Min((uint)(GameUtils.GameUe4Base + (info.FileMinorPart << 16)), (uint) EGame.GAME_UE4_LATEST),
        5 => (EGame) Math.Min((uint)(GameUtils.GameUe5Base + (info.FileMinorPart << 16)), (uint) EGame.GAME_UE5_LATEST),
        _ => throw new InvalidOperationException(...)
    };
    return true;
}
```

Sources: [FModel/ViewModels/GameSelectorViewModel.cs:19-165](), [FModel/Settings/DirectorySettings.cs:1-141](), [FModel/Settings/CustomDirectory.cs:1-81]()

---

## Logging & Debugging

FModel implements a structured logging system using Serilog [App.xaml.cs:114-126]().

- **Templates**: Uses a standard template including timestamp, level, and enriched caller info [App.xaml.cs:113]().
- **File Output**: Logs are written to `UserSettings.Default.OutputDirectory/Logs/FModel-Log-YYYY-MM-DD.log` [App.xaml.cs:124]().
- **Console**: In debug builds, logs are also piped to the standard console via `AttachConsole` [App.xaml.cs:37]().

Sources: [App.xaml.cs:113-133]()

---

## Error Recovery

If the application fails to start or encounters a fatal error, an unhandled exception handler in `App.xaml.cs` provides recovery options [App.xaml.cs:143-171]().

- **Reset Settings**: Calls `UserSettings.Delete()` which removes the `AppSettings.json` file and prevents the current session from saving over it [FModel/Settings/UserSettings.cs:46-53]().
- **Restart**: Relaunches the application to attempt a fresh initialization [App.xaml.cs:167]().

Sources: [App.xaml.cs:143-171](), [FModel/Settings/UserSettings.cs:46-53]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/App.xaml.cs](FModel/App.xaml.cs)
- [FModel/Framework/CacheManager.cs](FModel/Framework/CacheManager.cs)
- [FModel/Framework/FStatus.cs](FModel/Framework/FStatus.cs)
- [FModel/Helper.cs](FModel/Helper.cs)
- [FModel/MainWindow.xaml.cs](FModel/MainWindow.xaml.cs)
- [FModel/Settings/CustomDirectory.cs](FModel/Settings/CustomDirectory.cs)
- [FModel/Settings/DirectorySettings.cs](FModel/Settings/DirectorySettings.cs)
- [FModel/ViewModels/ApiEndpoints/ValorantApiEndpoint.cs](FModel/ViewModels/ApiEndpoints/ValorantApiEndpoint.cs)
- [FModel/ViewModels/AssetsFolderViewModel.cs](FModel/ViewModels/AssetsFolderViewModel.cs)
- [FModel/ViewModels/Commands/LoadCommand.cs](FModel/ViewModels/Commands/LoadCommand.cs)
- [FModel/ViewModels/GameDirectoryViewModel.cs](FModel/ViewModels/GameDirectoryViewModel.cs)
- [FModel/ViewModels/GameSelectorViewModel.cs](FModel/ViewModels/GameSelectorViewModel.cs)
- [FModel/ViewModels/SettingsViewModel.cs](FModel/ViewModels/SettingsViewModel.cs)
- [FModel/Views/DirectorySelector.xaml](FModel/Views/DirectorySelector.xaml)
- [FModel/Views/DirectorySelector.xaml.cs](FModel/Views/DirectorySelector.xaml.cs)
- [FModel/Views/Resources/Controls/DropOverlay.xaml](FModel/Views/Resources/Controls/DropOverlay.xaml)
- [FModel/Views/Resources/Controls/DropOverlay.xaml.cs](FModel/Views/Resources/Controls/DropOverlay.xaml.cs)

</details>



This page walks through first-time usage of FModel: selecting a game directory, loading archives, and extracting your first asset. For information about downloading and installing FModel, see [Installation & Setup](). For details about the underlying application architecture, see [Application Architecture]().

## Overview

FModel's startup workflow consists of three main phases:

1.  **Game Selection** - Choosing which game to work with via the `DirectorySelector` window.
2.  **Archive Loading** - Mounting PAK/UTOC files through the `CUE4ParseViewModel` and `DefaultFileProvider`.
3.  **Asset Extraction** - Navigating the folder structure and extracting individual assets using the `LoadCommand` and `CUE4ParseViewModel`.

The entire process is designed to be asynchronous and user-friendly, with automatic game detection across multiple launcher platforms and graceful handling of encryption keys.

---

## Initial Startup Sequence

When FModel launches, it initializes core settings and determines if a game directory is already configured. If not, the `DirectorySelector` is presented.

**Startup Flow Diagram**

```mermaid
flowchart TD
    Start["App.OnStartup"] --> LoadSettings["UserSettings.Default<br/>JsonConvert.DeserializeObject"]
    LoadSettings --> CheckOutput["Check OutputDirectory<br/>Create Backups/Logs/Exports"]
    CheckOutput --> MainInit["MainWindow.OnLoaded"]
    
    MainInit --> InitLibs["InitOodle() & InitZlib()<br/>Load compression DLLs"]
    InitLibs --> C4PInit["CUE4Parse.Initialize()"]
    C4PInit --> AesInit["AesManager.InitAes()"]
    AesInit --> ProviderUpdate["UpdateProvider(true)"]
    
    ProviderUpdate --> LoadVfs["LoadVfs(aesKeys)<br/>Provider.PostMount()"]
    LoadVfs --> Finalize["InitMappings() & InitDetex()<br/>InitVgmStream()"]
    Finalize --> Ready["Status: Ready"]
```

Sources: [FModel/App.xaml.cs:34-111](), [FModel/MainWindow.xaml.cs:86-129]()

---

## Game Selection Process

The `GameSelectorViewModel` implements automatic game detection across various launcher platforms and provides manual directory addition for unsupported games.

### Automatic Game Detection

The system scans the local machine for installed games from Epic Games, Riot, Steam, and others.

**Detection Sources Table**

| Detection Method | Implementation | Purpose |
| :--- | :--- | :--- |
| Epic Games | `EnumerateDetectedGames()` | Scans `LauncherInstalled.dat` |
| Riot Games | `EnumerateDetectedGames()` | Scans `RiotClientInstalls.json` for VALORANT |
| Steam | `EnumerateDetectedGames()` | Scans Steam library manifests |
| Manual | `AddUndetectedDir()` | User-specified folder path |

Sources: [FModel/ViewModels/GameSelectorViewModel.cs:51-67](), [FModel/ViewModels/GameSelectorViewModel.cs:22-36]()

### Manual Game Addition

For games not automatically detected, users can manually add a game directory. The `GameSelectorViewModel` attempts to auto-detect the Unreal Engine version by scanning for `.exe` files in the directory.

**Detection Implementation Diagram**

```mermaid
flowchart LR
    subgraph "GameSelectorViewModel.TryDetectUeVersion"
        Input["gameDirectory"] --> IsPaks{"Ends with 'Paks'?"}
        IsPaks -->|No| SearchPaks["Search for 'Paks' folder"]
        IsPaks -->|Yes| ScanExe["Scan for *.exe"]
        SearchPaks --> ScanExe
        ScanExe --> GetVer["FileVersionInfo.GetVersionInfo()"]
        GetVer --> MapEnum["Map Major/Minor to EGame"]
    end
    
    MapEnum --> DirectorySettings["DirectorySettings.Default()"]
    DirectorySettings --> PerDir["UserSettings.PerDirectory"]
```

Sources: [FModel/ViewModels/GameSelectorViewModel.cs:83-147](), [FModel/ViewModels/GameSelectorViewModel.cs:149-163]()

### DirectorySettings Configuration

Each game directory maintains its own configuration through the `DirectorySettings` class, stored in `UserSettings.PerDirectory`.

**DirectorySettings Structure**

| Property | Type | Purpose |
| :--- | :--- | :--- |
| `GameName` | `string` | Display name in UI |
| `GameDirectory` | `string` | Full path to the game's Paks folder |
| `UeVersion` | `EGame` | Unreal Engine version (e.g., `GAME_UE5_4`) |
| `AesKeys` | `AesResponse` | Main and dynamic encryption keys |
| `Endpoints` | `EndpointSettings[]` | API URLs for AES keys and Mappings |

Sources: [FModel/Settings/DirectorySettings.cs:10-115]()

---

## Archive Loading Process

Once a game is selected, the application mounts the archives. The `LoadCommand` is responsible for filtering and displaying the contents based on the selected `ELoadingMode`.

**Archive Loading System Diagram**

```mermaid
flowchart TD
    LoadCmd["LoadCommand.Execute"] --> CheckFiles{"Provider.Files.Count > 0?"}
    CheckFiles -->|Yes| Filter["FilterDirectoryFilesToDisplay"]
    
    Filter --> Loop["Loop Provider.Files.Values"]
    Loop --> EntryCheck{"IsUePackagePayload?"}
    EntryCheck -->|No| AddEntry["entries.Add(asset)"]
    
    AddEntry --> BulkPop["AssetsFolderViewModel.BulkPopulate"]
    BulkPop --> TreeInit["Create TreeItem hierarchy"]
    TreeInit --> UI["Display in AssetsFolderName (TreeView)"]
```

Sources: [FModel/ViewModels/Commands/LoadCommand.cs:39-103](), [FModel/ViewModels/Commands/LoadCommand.cs:116-164]()

### AES Key Management

Archives are typically encrypted. FModel handles this via `AesManager.InitAes()`. On startup, it can automatically refresh keys based on `UserSettings.AesReload`.

**AES Refresh Logic**
- **Always**: Refreshes keys every launch.
- **OncePerDay**: Checks if `LastAesReload` matches `DateTime.Today`.

Sources: [FModel/MainWindow.xaml.cs:93-102](), [FModel/Settings/DirectorySettings.cs:96-101]()

---

## Navigating the Asset Structure

After archives are loaded, the `AssetsFolderViewModel` populates the `TreeView`. It uses `TreeItem` objects to represent the folder hierarchy.

**Navigation Entities**
- `TreeItem`: Represents a folder in the tree. Contains `Folders` and `AssetsList`. [FModel/ViewModels/AssetsFolderViewModel.cs:19-199]()
- `AssetsListViewModel`: Contains the `GameFileViewModel` collection for the current folder. [FModel/ViewModels/AssetsFolderViewModel.cs:88]()
- `GameFileViewModel`: A wrapper around `CUE4Parse.FileProvider.Objects.GameFile`.

**Filtering and Search**
The `TreeItem` class implements `ItemFilter`, which filters both folders and assets based on the `SearchText` and `SelectedCategory`.

Sources: [FModel/ViewModels/AssetsFolderViewModel.cs:169-190]()

---

## Extracting Your First Asset

Asset extraction is triggered by user interaction (typically double-clicking in the UI). The application uses the `CUE4ParseViewModel` to handle the parsing logic.

**Asset Extraction Flow**

```mermaid
sequenceDiagram
    participant User
    participant MainWindow
    participant ThreadWorker["ThreadWorkerViewModel"]
    participant C4P["CUE4ParseViewModel"]
    
    User->>MainWindow: Double-click asset
    MainWindow->>ThreadWorker: Begin(cancellationToken)
    ThreadWorker->>C4P: Extract(gameFile)
    
    C4P->>C4P: LoadPackage(gameFile)
    C4P->>C4P: CheckExport(package)
    
    alt Is Image
        C4P->>MainWindow: Display SKBitmap in Tab
    else Is 3D Model
        C4P->>Snooper: Initialize 3D Scene
    else Is JSON
        C4P->>MainWindow: Display formatted JSON text
    end
```

Sources: [FModel/MainWindow.xaml.cs:148-166](), [FModel/ViewModels/Commands/LoadCommand.cs:64-103]()

### Supported File Types

The extraction pipeline supports various Unreal Engine formats:
- **Packages**: `.uasset`, `.umap` (parsed into JSON or 3D).
- **Audio**: `.uax2`, `.wem`, `.bnk` (handled by `InitVgmStream`). [FModel/MainWindow.xaml.cs:121]()
- **Textures**: Decoded via `InitDetex`. [FModel/MainWindow.xaml.cs:120]()
- **Scripts**: Lua files decompiled via `InitUnluac`. [FModel/MainWindow.xaml.cs:128]()

Sources: [FModel/MainWindow.xaml.cs:116-129]()

---

## Quick Start Checklist

1.  **Select Directory**: Open `DirectorySelector` and choose a game. [FModel/Views/DirectorySelector.xaml]()
2.  **Verify Version**: Ensure the `UeVersion` matches the game's engine (e.g., 4.27, 5.3). [FModel/ViewModels/GameSelectorViewModel.cs:149-163]()
3.  **Load Archives**: Click "Load" in the main interface. This triggers `LoadCommand`. [FModel/ViewModels/Commands/LoadCommand.cs:39]()
4.  **Browse**: Use the `AssetsFolderName` TreeView to find a file. [FModel/ViewModels/AssetsFolderViewModel.cs:201-210]()
5.  **Extract**: Double-click any file to view its content in a new tab. [FModel/MainWindow.xaml.cs:65-79]()

Sources: [FModel/MainWindow.xaml.cs:29-63](), [FModel/ViewModels/Commands/LoadCommand.cs:29-114]()

---

# Page: Application Architecture

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Constants.cs](FModel/Constants.cs)
- [FModel/FModel.csproj](FModel/FModel.csproj)
- [FModel/MainWindow.xaml.cs](FModel/MainWindow.xaml.cs)
- [FModel/Properties/Resources.Designer.cs](FModel/Properties/Resources.Designer.cs)
- [FModel/Properties/Resources.resx](FModel/Properties/Resources.resx)
- [FModel/ViewModels/ApplicationViewModel.cs](FModel/ViewModels/ApplicationViewModel.cs)
- [FModel/ViewModels/ThreadWorkerViewModel.cs](FModel/ViewModels/ThreadWorkerViewModel.cs)
- [FModel/Views/Resources/Controls/Rtb/CustomRichTextBox.cs](FModel/Views/Resources/Controls/Rtb/CustomRichTextBox.cs)
- [FModel/Views/SettingsView.xaml.cs](FModel/Views/SettingsView.xaml.cs)
- [README.md](README.md)

</details>



This document covers the overall architecture of FModel, explaining the MVVM pattern implementation, layered architecture, and how major subsystems interact. For detailed information about specific subsystems, see page 2.1 (Core Components), page 2.2 (Configuration System), and page 2.3 (Data Flow & Threading).

## Overview

FModel is structured as a layered WPF application using the MVVM pattern. The architecture separates concerns into distinct layers: User Interface, Application Core, Data Management, Asset Processing, and External Integration. The `ApplicationViewModel` serves as the central orchestrator, coordinating between the UI layer and the `CUE4ParseViewModel`, which acts as the asset management hub.

## Technology Stack

FModel is built on the following core technologies:

| Technology | Purpose | File Reference |
|------------|---------|----------------|
| .NET 10.0-windows | Application framework | [FModel/FModel.csproj:5]() |
| WPF | UI framework | [FModel/FModel.csproj:6]() |
| AdonisUI | UI theming and controls | [FModel/FModel.csproj:160-161]() |
| OpenTK | 3D rendering (OpenGL) | [FModel/FModel.csproj:172]() |
| SkiaSharp | 2D graphics and icon generation | [FModel/FModel.csproj:177]() |
| CUE4Parse | Unreal Engine asset parsing (external library) | [FModel/FModel.csproj:183-184]() |
| CSCore | Audio playback | [FModel/FModel.csproj:157]() |
| DiscordRichPresence | Discord integration | [FModel/FModel.csproj:158]() |

Sources: [FModel/FModel.csproj:1-187]()

## Architectural Patterns

### MVVM Pattern Implementation

FModel implements the Model-View-ViewModel pattern with WPF data binding. All ViewModels inherit from a base `ViewModel` class that implements `INotifyPropertyChanged`.

**Core MVVM Components:**

| ViewModel | View | Responsibility |
|-----------|------|----------------|
| `ApplicationViewModel` | `MainWindow` | Application orchestration, service coordination [FModel/MainWindow.xaml.cs:26]() |
| `CUE4ParseViewModel` | Embedded in MainWindow | Asset parsing, VFS management, export operations [FModel/ViewModels/ApplicationViewModel.cs:88]() |
| `SettingsViewModel` | `SettingsView` | Configuration UI and persistence [FModel/ViewModels/ApplicationViewModel.cs:89]() |
| `ThreadWorkerViewModel` | N/A (Status bar) | Asynchronous task management and cancellation [FModel/MainWindow.xaml.cs:25]() |
| `AesManagerViewModel` | AES Manager panel | Encryption key management [FModel/ViewModels/ApplicationViewModel.cs:90]() |
| `AudioPlayerViewModel` | Audio controls | Sound playback and spectrum visualization [FModel/ViewModels/ApplicationViewModel.cs:91]() |

**ViewModel Binding**: The `MainWindow` sets its `DataContext` to the `ApplicationViewModel` instance provided by the `ApplicationService`.

Sources: [FModel/MainWindow.xaml.cs:22-54](), [FModel/ViewModels/ApplicationViewModel.cs:29-92]()

### Service Locator Pattern

The `ApplicationService` static class provides centralized access to singleton service instances, ensuring different parts of the application can interact without tight coupling.

```csharp
// Access pattern used throughout the codebase
private ThreadWorkerViewModel _threadWorkerView => ApplicationService.ThreadWorkerView;
private ApplicationViewModel _applicationView => ApplicationService.ApplicationView;
```

Sources: [FModel/MainWindow.xaml.cs:25-26](), [FModel/Views/SettingsView.xaml.cs:25-26]()

### Command Pattern

UI actions are encapsulated in command objects. `ApplicationViewModel` exposes several core commands:

- `MenuCommand`: Handles top-level application menu actions [FModel/ViewModels/ApplicationViewModel.cs:77]().
- `RightClickMenuCommand`: Manages context menu actions for assets [FModel/ViewModels/ApplicationViewModel.cs:75]().
- `CopyCommand`: Handles clipboard operations [FModel/ViewModels/ApplicationViewModel.cs:79]().

Sources: [FModel/ViewModels/ApplicationViewModel.cs:75-80]()

### Observer Pattern

The application uses events to react to changes in the Virtual File System (VFS). `ApplicationViewModel` subscribes to `CUE4Parse` provider events to update the UI status.

```csharp
CUE4Parse.Provider.VfsRegistered += (sender, count) => { ... };
CUE4Parse.Provider.VfsMounted += (sender, count) => { ... };
CUE4Parse.Provider.VfsUnmounted += (sender, _) => { ... };
```

Sources: [FModel/ViewModels/ApplicationViewModel.cs:114-130]()

## Layered Architecture

### System Layer Diagram

FModel follows a layered architecture with clear separation of concerns:

```mermaid
graph TB
    subgraph "User Interface Layer (WPF)"
        MainWindow["MainWindow<br/>(MainWindow.xaml.cs)"]
        SettingsView["SettingsView<br/>(SettingsView.xaml.cs)"]
        CustomRichTextBox["CustomRichTextBox<br/>(FLogger)"]
    end
    
    subgraph "Application Core (ViewModels)"
        AppVM["ApplicationViewModel<br/>(ApplicationViewModel.cs)"]
        ThreadVM["ThreadWorkerViewModel<br/>(ThreadWorkerViewModel.cs)"]
        AesVM["AesManagerViewModel"]
        AudioVM["AudioPlayerViewModel"]
    end
    
    subgraph "Data & Logic Layer"
        UserSettings["UserSettings<br/>(Settings/UserSettings.cs)"]
        CUE4ParseVM["CUE4ParseViewModel"]
        DiscordHandler["DiscordHandler"]
    end
    
    MainWindow --> AppVM
    MainWindow --> ThreadVM
    AppVM --> CUE4ParseVM
    AppVM --> UserSettings
    AppVM --> ThreadVM
    SettingsView --> AppVM
    AppVM --> AesVM
    AppVM --> AudioVM
    MainWindow --> DiscordHandler
```

Sources: [FModel/MainWindow.xaml.cs:22-30](), [FModel/ViewModels/ApplicationViewModel.cs:86-91](), [FModel/Views/SettingsView.xaml.cs:25-33]()

## Application Lifecycle

### Startup and Initialization Flow

When the application loads, it performs a sequenced initialization of core services and the file provider.

```mermaid
sequenceDiagram
    participant MW as MainWindow
    participant AVM as ApplicationViewModel
    participant TW as ThreadWorkerViewModel
    participant CP as CUE4ParseViewModel
    
    MW->>MW: OnLoaded()
    MW->>AVM: InitOodle() & InitZlib()
    MW->>CP: Initialize()
    MW->>AVM: AesManager.InitAes()
    MW->>AVM: UpdateProvider(true)
    MW->>CP: InitMappings()
    MW->>AVM: InitDetex() & InitVgmStream()
    MW->>AVM: InitImGuiSettings()
```

Sources: [FModel/MainWindow.xaml.cs:86-136]()

### Background Task Management

All significant processing (loading, extracting, parsing) is handled by the `ThreadWorkerViewModel`. This ensures the UI remains responsive while `AsyncQueue` jobs are processed.

**Task Processing Loop:**
1. A job is enqueued via `Begin(Action<CancellationToken> action)` [FModel/ViewModels/ThreadWorkerViewModel.cs:50]().
2. The status is set to `EStatusKind.Loading` [FModel/ViewModels/ThreadWorkerViewModel.cs:80]().
3. The job runs on a background thread with a `CancellationToken` [FModel/ViewModels/ThreadWorkerViewModel.cs:86]().
4. Upon completion, status moves to `EStatusKind.Completed` [FModel/ViewModels/ThreadWorkerViewModel.cs:128]().

Sources: [FModel/ViewModels/ThreadWorkerViewModel.cs:50-131]()

## Logging and Feedback

The `FLogger` utility provides a bridge between the application logic and the `CustomRichTextBox` in the UI. It supports different log levels (`ELog.Information`, `ELog.Warning`, `ELog.Error`, `ELog.Debug`) and color-coded output.

| Feature | Code Entity | File Reference |
|---------|-------------|----------------|
| UI Logger | `FLogger.Logger` | [FModel/Views/Resources/Controls/Rtb/CustomRichTextBox.cs:33]() |
| Exception Logging | `FLogger.Append(Exception e)` | [FModel/Views/Resources/Controls/Rtb/CustomRichTextBox.cs:66]() |
| Hyperlink Support | `FLogger.Link(...)` | [FModel/Views/Resources/Controls/Rtb/CustomRichTextBox.cs:121]() |

Sources: [FModel/Views/Resources/Controls/Rtb/CustomRichTextBox.cs:31-191]()

## Child Pages

For more in-depth technical details, refer to the following sub-pages:

- **[Core Components](#2.1)**: Detailed breakdown of `ApplicationViewModel` and `ThreadWorkerViewModel`.
- **[Configuration System](#2.2)**: How `UserSettings` and `DirectorySettings` persist and manage game-specific data.
- **[Data Flow & Threading](#2.3)**: In-depth look at the asynchronous job queue and UI synchronization.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Constants.cs](FModel/Constants.cs)
- [FModel/Framework/FullyObservableCollection.cs](FModel/Framework/FullyObservableCollection.cs)
- [FModel/Framework/ViewModelCommand.cs](FModel/Framework/ViewModelCommand.cs)
- [FModel/ViewModels/ApplicationViewModel.cs](FModel/ViewModels/ApplicationViewModel.cs)
- [FModel/ViewModels/Commands/GoToCommand.cs](FModel/ViewModels/Commands/GoToCommand.cs)
- [FModel/ViewModels/ThreadWorkerViewModel.cs](FModel/ViewModels/ThreadWorkerViewModel.cs)
- [FModel/Views/Resources/Controls/Rtb/CustomRichTextBox.cs](FModel/Views/Resources/Controls/Rtb/CustomRichTextBox.cs)
- [FModel/Views/SettingsView.xaml.cs](FModel/Views/SettingsView.xaml.cs)

</details>



This page details the primary ViewModels that form FModel's core architecture, their specific responsibilities, and how they interact within the MVVM pattern. These components orchestrate asset parsing, configuration management, and background task coordination.

## Primary ViewModel Architecture

FModel's core functionality is organized around key ViewModels. The `ApplicationViewModel` serves as the central coordinator, while specialized ViewModels manage specific domains.

### Core ViewModel Structure
```mermaid
graph TB
    subgraph "Main Application Space"
        ApplicationViewModel["ApplicationViewModel<br/>Central Orchestrator"]
        ThreadWorkerViewModel["ThreadWorkerViewModel<br/>Background Task Manager"]
    end

    subgraph "Subsystems"
        CUE4ParseViewModel["CUE4ParseViewModel<br/>Asset Management Engine"]
        SettingsViewModel["SettingsViewModel<br/>Configuration Manager"]
        LoadingModesViewModel["LoadingModesViewModel<br/>Asset Loading Logic"]
        CustomDirectoriesViewModel["CustomDirectoriesViewModel<br/>Favorite Directories"]
        AesManagerViewModel["AesManagerViewModel<br/>Encryption Key Management"]
        AudioPlayerViewModel["AudioPlayerViewModel<br/>Audio Playback"]
    end

    ApplicationViewModel --> CUE4ParseViewModel
    ApplicationViewModel --> SettingsViewModel
    ApplicationViewModel --> LoadingModesViewModel
    ApplicationViewModel --> CustomDirectoriesViewModel
    ApplicationViewModel --> AesManagerViewModel
    ApplicationViewModel --> AudioPlayerViewModel
    
    CUE4ParseViewModel --> ThreadWorkerViewModel
    ApplicationViewModel -.-> ThreadWorkerViewModel
```

**ViewModel Responsibilities**
Each ViewModel encapsulates specific business logic and maintains clear boundaries between functional areas.

| ViewModel | Core Responsibilities | Key Properties |
|-----------|----------------------|----------------|
| `ApplicationViewModel` | Lifecycle coordination, global status, build info | `Status`, `Build`, `CUE4Parse`, `SettingsView` |
| `ThreadWorkerViewModel` | Asynchronous job queuing, cancellation, error logging | `CurrentCancellationTokenSource`, `CanBeCanceled`, `_jobs` |
| `SettingsViewModel` | Configuration management, snapshotting for changes | `SelectedUeGame`, `SelectedUePlatform`, `MappingEndpoint` |
| `CUE4ParseViewModel` | Asset parsing, file management, VFS mounting | `Provider`, `GameDirectory`, `TabControl`, `SnooperViewer` |

Sources: [FModel/ViewModels/ApplicationViewModel.cs:29-91](), [FModel/ViewModels/ThreadWorkerViewModel.cs:12-43](), [FModel/ViewModels/CUE4ParseViewModel.cs:71-190]()

## ApplicationViewModel - Central Orchestrator

The `ApplicationViewModel` acts as the application's central coordinator, managing the overall state and orchestrating interactions between subsystems. It is initialized upon application startup and maintains the global `FStatus`.

### State Management and Initialization
The `ApplicationViewModel` constructor initializes the primary subsystems and sets up event handlers for the CUE4Parse provider to track archive registration and mounting.

```mermaid
graph LR
    ApplicationViewModel["ApplicationViewModel"] --> Status["FStatus<br/>Status"]
    ApplicationViewModel --> Build["EBuildKind<br/>Build"]
    
    Status --> UpdateStatusLabel["UpdateStatusLabel()<br/>Progress Updates"]
    Status --> SetStatus["SetStatus()<br/>Ready/Loading/Configuring"]

    CUE4Parse["CUE4Parse.Provider"] -- "VfsRegistered" --> UpdateStatusLabel
    CUE4Parse -- "VfsMounted" --> UpdateStatusLabel
    CUE4Parse -- "VfsUnmounted" --> GameDirectoryDisable["GameDirectory.Disable()"]
```

**Key Operations:**
- **Game Directory Validation**: `AvoidEmptyGameDirectory(bool bAlreadyLaunched)` ensures a valid game path is selected via the `GameSelectorViewModel` and `DirectorySelector` view [FModel/ViewModels/ApplicationViewModel.cs:139-159]().
- **Build Identification**: Determines if the app is running in `Debug` or `Release` mode to update UI titles [FModel/ViewModels/ApplicationViewModel.cs:96-102]().
- **Command Management**: Exposes global commands like `RightClickMenuCommand`, `MenuCommand`, and `CopyCommand` [FModel/ViewModels/ApplicationViewModel.cs:75-80]().

Sources: [FModel/ViewModels/ApplicationViewModel.cs:93-137](), [FModel/ViewModels/ApplicationViewModel.cs:139-159]()

## ThreadWorkerViewModel - Background Task Management

The `ThreadWorkerViewModel` is responsible for executing long-running tasks (like asset extraction or VFS loading) on background threads while keeping the UI responsive. It utilizes an `AsyncQueue` of actions and supports task cancellation.

### Threading and Job Execution
The worker manages a `CancellationTokenSource` that is shared with the background jobs. If a job is cancelled, it catches the `OperationCanceledException` and updates the application status to `EStatusKind.Stopped`.

```mermaid
graph TD
    subgraph "ThreadWorkerViewModel"
        Begin["Begin(Action&lt;CancellationToken&gt; action)"] --> Enqueue["_jobs.Enqueue(action)"]
        Enqueue --> ProcessQueues["ProcessQueues()"]
        ProcessQueues --> TaskRun["Task.Run(job)"]
        TaskRun -- "Success" --> Completed["Status: Completed"]
        TaskRun -- "Cancel" --> Stopped["Status: Stopped"]
        TaskRun -- "Error" --> Failed["Status: Failed"]
    end

    subgraph "Global UI Feedback"
        Completed --> FStatus["ApplicationViewModel.Status"]
        Stopped --> FStatus
        Failed --> FStatus
        Failed --> FLogger["FLogger.Append(Exception)"]
    end
```

**Key Features:**
- **Task Queuing**: Jobs are processed sequentially through an `AsyncQueue` [FModel/ViewModels/ThreadWorkerViewModel.cs:43-47]().
- **Cancellation**: The `Cancel()` method triggers the `CurrentCancellationTokenSource`, allowing active tasks to abort gracefully [FModel/ViewModels/ThreadWorkerViewModel.cs:65-74]().
- **Error Handling**: Specific exceptions like `MappingException` or `VersionException` are caught to provide user-friendly error messages and links to documentation [FModel/ViewModels/ThreadWorkerViewModel.cs:104-123]().

Sources: [FModel/ViewModels/ThreadWorkerViewModel.cs:50-63](), [FModel/ViewModels/ThreadWorkerViewModel.cs:76-131]()

## FLogger - Application Logging System

The `FLogger` (implementing `ITextFormatter`) provides a specialized logging interface for the `CustomRichTextBox`. It supports colored text, hyperlinks, and formatted exception output.

| Log Level | Color (Constant) | Purpose |
|-----------|------------------|---------|
| `ELog.Information` | `Constants.BLUE` | General application flow |
| `ELog.Warning` | `Constants.YELLOW` | Non-critical issues |
| `ELog.Error` | `Constants.RED` | Exceptions and failures |
| `ELog.Debug` | `Constants.GREEN` | Detailed developer info |

**Exception Formatting**: `FLogger.Append(Exception e)` parses the exception stack trace to highlight the declaring type, method name, and parameters, often using `Constants.GRAY` and `Constants.WHITE` for readability [FModel/Views/Resources/Controls/Rtb/CustomRichTextBox.cs:66-103]().

Sources: [FModel/Views/Resources/Controls/Rtb/CustomRichTextBox.cs:22-64](), [FModel/Constants.cs:24-29]()

## Settings Integration

The `SettingsView` interacts with the `ApplicationViewModel` to persist user preferences and trigger necessary reloads.

- **Reload Logic**: When settings are saved, the `SettingsView` checks if specific changes (like Mappings or Localized Resources) require a reload of the `CUE4ParseViewModel` components [FModel/Views/SettingsView.xaml.cs:44-66]().
- **Directory Browsing**: Provides helper methods to update `UserSettings.Default` paths for output, raw data, audio, and models [FModel/Views/SettingsView.xaml.cs:74-116]().

Sources: [FModel/Views/SettingsView.xaml.cs:25-72](), [FModel/ViewModels/ApplicationViewModel.cs:132]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/App.xaml.cs](FModel/App.xaml.cs)
- [FModel/Settings/CustomDirectory.cs](FModel/Settings/CustomDirectory.cs)
- [FModel/Settings/DirectorySettings.cs](FModel/Settings/DirectorySettings.cs)
- [FModel/Settings/EndpointSettings.cs](FModel/Settings/EndpointSettings.cs)
- [FModel/Settings/UserSettings.cs](FModel/Settings/UserSettings.cs)
- [FModel/Settings/VersioningSettings.cs](FModel/Settings/VersioningSettings.cs)
- [FModel/ViewModels/GameSelectorViewModel.cs](FModel/ViewModels/GameSelectorViewModel.cs)
- [FModel/ViewModels/SettingsViewModel.cs](FModel/ViewModels/SettingsViewModel.cs)

</details>



This document describes FModel's configuration architecture, which manages application settings, per-game configurations, and user preferences. The configuration system provides both global settings that apply to all games and game-specific settings that override global defaults.

For information about how these settings are applied during asset loading, see [Asset Management System](). For details on the settings UI components, see [User Interface System]().

---

## Overview

FModel's configuration system is built around a singleton `UserSettings` class that persists to JSON and supports per-directory (per-game) configuration overrides. The system handles:

- Global application preferences (output directories, UI settings, export formats)
- Game-specific settings (UE version, texture platform, encryption keys)
- Automatic game detection from multiple launcher platforms
- External API endpoint configuration for dynamic data
- Custom directory shortcuts for quick navigation

**Core Architecture**

```mermaid
graph TB
    subgraph "Configuration Singleton"
        UserSettings["UserSettings.Default<br/>(Singleton)"]
    end
    
    subgraph "Global Settings"
        OutputDir["OutputDirectory<br/>RawDataDirectory<br/>PropertiesDirectory"]
        UIPrefs["LoadingMode<br/>AssetLanguage<br/>DiscordRpc<br/>ShowChangelog"]
        ExportSettings["MeshExportFormat<br/>TextureExportFormat<br/>MaterialExportFormat"]
    end
    
    subgraph "Per-Game Configuration"
        PerDirectory["PerDirectory<br/>Dictionary&lt;string, DirectorySettings&gt;"]
        CurrentDir["CurrentDir<br/>(Active Game Settings)"]
    end
    
    subgraph "Game-Specific Settings"
        DirectorySettings["DirectorySettings"]
        UeVersion["UeVersion: EGame"]
        TexturePlatform["TexturePlatform: ETexturePlatform"]
        Versioning["Versioning<br/>(CustomVersions, Options, MapStructTypes)"]
        Endpoints["Endpoints[2]<br/>(AES, Mapping)"]
        CustomDirs["Directories<br/>(Quick Paths)"]
    end
    
    subgraph "Persistence"
        AppSettingsJson["AppSettings.json<br/>(LocalAppData/FModel/)"]
    end
    
    UserSettings --> OutputDir
    UserSettings --> UIPrefs
    UserSettings --> ExportSettings
    UserSettings --> PerDirectory
    UserSettings --> CurrentDir
    
    PerDirectory --> DirectorySettings
    CurrentDir --> DirectorySettings
    
    DirectorySettings --> UeVersion
    DirectorySettings --> TexturePlatform
    DirectorySettings --> Versioning
    DirectorySettings --> Endpoints
    DirectorySettings --> CustomDirs
    
    UserSettings <-->|"Serialize/Deserialize"| AppSettingsJson
```

Sources: [FModel/Settings/UserSettings.cs:22-519](), [FModel/Settings/DirectorySettings.cs:10-141]()

---

## UserSettings Singleton

The `UserSettings` class implements a singleton pattern and serves as the central configuration repository for the entire application. It inherits from `ViewModel` to support data binding in the UI.

### Singleton Implementation

```mermaid
graph LR
    AppStartup["App.OnStartup()"] --> Deserialize["JsonConvert.DeserializeObject&lt;UserSettings&gt;"]
    Deserialize --> FilePath["UserSettings.FilePath<br/>(AppData/FModel/AppSettings.json)"]
    FilePath --> Default["UserSettings.Default<br/>(Singleton Instance)"]
    
    Default --> Save["UserSettings.Save()"]
    Save --> Serialize["JsonConvert.SerializeObject"]
    Serialize --> FilePath
    
    AppExit["App.AppExit()"] --> Save
```

**Key Properties and Methods:**

| Member | Type | Purpose |
|--------|------|---------|
| `Default` | `static UserSettings` | Singleton instance accessible throughout application [FModel/Settings/UserSettings.cs:26]() |
| `FilePath` | `static readonly string` | Path to JSON file (`AppSettings.json` or `AppSettings_Debug.json`) [FModel/Settings/UserSettings.cs:28-31]() |
| `Save()` | `static void` | Serializes current state and active game settings to JSON file [FModel/Settings/UserSettings.cs:39-44]() |
| `Delete()` | `static void` | Removes settings file and disables saving (used for reset) [FModel/Settings/UserSettings.cs:46-53]() |
| `IsEndpointValid()` | `static bool` | Validates endpoint configuration for AES/Mappings [FModel/Settings/UserSettings.cs:55-59]() |

Sources: [FModel/Settings/UserSettings.cs:24-59](), [FModel/App.xaml.cs:41-49](), [FModel/App.xaml.cs:135-141]()

### Global Settings Categories

**Directory Paths:**
- `OutputDirectory` - Base output location for all exports [FModel/Settings/UserSettings.cs:90]()
- `RawDataDirectory` - Export destination for raw package data [FModel/Settings/UserSettings.cs:97]()
- `PropertiesDirectory` - Export destination for JSON properties [FModel/Settings/UserSettings.cs:104]()
- `TextureDirectory` - Export destination for textures [FModel/Settings/UserSettings.cs:111]()
- `AudioDirectory` - Export destination for audio files [FModel/Settings/UserSettings.cs:118]()
- `ModelDirectory` - Export destination for 3D models [FModel/Settings/UserSettings.cs:132]()

**UI/UX Settings:**
- `LoadingMode` - Archive loading strategy (All, Multiple, AllButNew, etc.) [FModel/Settings/UserSettings.cs:181]()
- `AssetLanguage` - Localization language for asset display [FModel/Settings/UserSettings.cs:255]()
- `DiscordRpc` - Discord Rich Presence behavior (Always, Never) [FModel/Settings/UserSettings.cs:262]()
- `IsLoggerExpanded` - Logger panel expansion state [FModel/Settings/UserSettings.cs:153]()
- `ShowChangelog` - Whether to show changelog on updates [FModel/Settings/UserSettings.cs:83]()

**Export Format Settings:**
- `MeshExportFormat` - Mesh export format (UEFormat, ActorX) [FModel/Settings/UserSettings.cs:325]()
- `TextureExportFormat` - Texture export format (Png, Tga, Dds) [FModel/Settings/UserSettings.cs:360]()
- `MaterialExportFormat` - Material export depth (FirstLayer, AllLayers) [FModel/Settings/UserSettings.cs:353]()
- `SocketExportFormat` - Socket export format (Bone, None) [FModel/Settings/UserSettings.cs:332]()
- `CompressionFormat` - UEFormat compression (ZSTD, None) [FModel/Settings/UserSettings.cs:339]()
- `LodExportFormat` - LOD export strategy (FirstLod, AllLods) [FModel/Settings/UserSettings.cs:346]()

Sources: [FModel/Settings/UserSettings.cs:82-519]()

### ExportOptions Property

The `ExportOptions` property dynamically constructs a `CUE4Parse_Conversion.ExporterOptions` object from current settings:

```mermaid
graph LR
    UserSettings["UserSettings.Default"]
    ExportOptions["ExportOptions<br/>(Property)"]
    
    MeshFormat["MeshExportFormat"]
    TextureFormat["TextureExportFormat"]
    Platform["CurrentDir.TexturePlatform"]
    ExportMats["SaveEmbeddedMaterials"]
    
    ExporterOptions["ExporterOptions<br/>(CUE4Parse Type)"]
    
    UserSettings --> ExportOptions
    ExportOptions --> MeshFormat
    ExportOptions --> TextureFormat
    ExportOptions --> Platform
    ExportOptions --> ExportMats
    
    ExportOptions --> ExporterOptions
```

This property aggregates settings from both global and per-directory sources into a single configuration object used by the CUE4Parse conversion library for asset extraction.

Sources: [FModel/Settings/UserSettings.cs:61-80]()

---

## DirectorySettings (Per-Game Configuration)

`DirectorySettings` encapsulates all configuration specific to a single game installation. The `PerDirectory` dictionary in `UserSettings` maps game directory paths to their respective settings.

**DirectorySettings Structure:**

```mermaid
classDiagram
    class DirectorySettings {
        +string GameName
        +string GameDirectory
        +bool IsManual
        +EGame UeVersion
        +ETexturePlatform TexturePlatform
        +VersioningSettings Versioning
        +EndpointSettings[] Endpoints
        +IList~CustomDirectory~ Directories
        +AesResponse AesKeys
        +ulong CriwareDecryptionKey
        +Clone() object
        +Default() DirectorySettings
    }
    
    class VersioningSettings {
        +IList~FCustomVersion~ CustomVersions
        +IDictionary~string,bool~ Options
        +IDictionary~string,KeyValuePair~ MapStructTypes
    }
    
    class EndpointSettings {
        +string Url
        +string Path
        +bool Overwrite
        +string FilePath
        +bool IsValid
    }
    
    class CustomDirectory {
        +string Header
        +string DirectoryPath
        +Default() IList~CustomDirectory~
    }
    
    DirectorySettings --> VersioningSettings
    DirectorySettings --> EndpointSettings
    DirectorySettings --> CustomDirectory
```

**Key Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `GameName` | `string` | Display name of the game [FModel/Settings/DirectorySettings.cs:34]() |
| `GameDirectory` | `string` | Path to game's Paks directory (used as dictionary key) [FModel/Settings/DirectorySettings.cs:41]() |
| `IsManual` | `bool` | Whether user manually added this game [FModel/Settings/DirectorySettings.cs:48]() |
| `UeVersion` | `EGame` | Unreal Engine version override [FModel/Settings/DirectorySettings.cs:55]() |
| `TexturePlatform` | `ETexturePlatform` | Platform for texture compatibility [FModel/Settings/DirectorySettings.cs:62]() |
| `Versioning` | `VersioningSettings` | Custom versions and parsing options [FModel/Settings/DirectorySettings.cs:69]() |
| `Endpoints` | `EndpointSettings[]` | AES and Mapping endpoint configurations [FModel/Settings/DirectorySettings.cs:76]() |
| `Directories` | `IList<CustomDirectory>` | Quick navigation paths (shortcuts) [FModel/Settings/DirectorySettings.cs:83]() |

Sources: [FModel/Settings/DirectorySettings.cs:10-141]()

### PerDirectory Dictionary

The `PerDirectory` dictionary maintains all game-specific configurations:

```mermaid
graph TB
    PerDirectory["UserSettings.Default.PerDirectory<br/>Dictionary&lt;string, DirectorySettings&gt;"]
    
    Game1["Key: C:/Games/Fortnite/FortniteGame/Content/Paks<br/>Value: DirectorySettings"]
    Game2["Key: C:/Games/VALORANT/ShooterGame/Content/Paks<br/>Value: DirectorySettings"]
    
    CurrentDir["UserSettings.Default.CurrentDir<br/>(Active DirectorySettings)"]
    
    PerDirectory --> Game1
    PerDirectory --> Game2
    
    Game1 -.->|"When Game1 is selected"| CurrentDir
```

**Usage Pattern:**
1. `PerDirectory[gameDirectory]` stores settings for each game.
2. `CurrentDir` points to the active game's settings.
3. On `UserSettings.Save()`, the active `CurrentDir` is synchronized back to the dictionary using `Default.PerDirectory[Default.CurrentDir.GameDirectory] = Default.CurrentDir`.

Sources: [FModel/Settings/UserSettings.cs:42](), [FModel/Settings/UserSettings.cs:269-277]()

---

## Custom Directories (Quick Navigation)

`CustomDirectory` provides quick-access paths for common asset locations within a game. FModel provides defaults for popular games.

**Default Custom Directories by Game:**

| Game | Custom Directories |
|------|-------------------|
| **Fortnite** | Cosmetics, Emotes [AUDIO], Music Packs [AUDIO], Weapons, Strings [FModel/Settings/CustomDirectory.cs:16-20]() |
| **VALORANT** | Audio, Characters, Gun Buddies, Cards and Sprays, Shop Backgrounds, Weapon Renders [FModel/Settings/CustomDirectory.cs:26-31]() |
| **Dead by Daylight** | Characters V1/V2, Meshes, Textures, Icons, Blueprints, Audio Events, Audio, Data Tables, Localization [FModel/Settings/CustomDirectory.cs:36-46]() |

Sources: [FModel/Settings/CustomDirectory.cs:8-51]()

---

## Endpoint Configuration

`EndpointSettings` manages API endpoints for dynamic configuration (AES keys, USMAP mappings).

**Validation Logic:**
The `TryValidate` method attempts to fetch data from the URL using a `DynamicApiEndpoint` and a JSONPath to verify the endpoint is functional.

```mermaid
graph TB
    subgraph "EndpointSettings Validation"
        TryValidate["TryValidate()"] --> CheckUrl{"URL/Path empty?"}
        CheckUrl -->|Yes| SetInvalid["IsValid = false"]
        CheckUrl -->|No| Fetch["Fetch from URL"]
        Fetch --> TypeAes{"Type == Aes?"}
        TypeAes -->|Yes| GetAes["GetAesKeys()"]
        TypeAes -->|No| GetMap["GetMappings()"]
        GetAes --> ValidAes{"Response valid?"}
        GetMap --> ValidMap{"Response valid?"}
        ValidAes -->|Yes| SetValid["IsValid = true"]
        ValidMap -->|Yes| SetValid
    end
```

Sources: [FModel/Settings/EndpointSettings.cs:79-108]()

---

## Settings Lifecycle

### Initialization and Startup Validation

On startup in `App.xaml.cs`, FModel validates and creates required directories:

1. **Output Directory**: If `UserSettings.Default.OutputDirectory` is missing, it defaults to an `./Output` folder in the executable's directory [FModel/App.xaml.cs:52-69]().
2. **Subdirectories**: It ensures the existence of `Backups`, `Exports`, and `Logs` folders [FModel/App.xaml.cs:107-110]().
3. **Logger Setup**: Initializes Serilog using the configured output paths [FModel/App.xaml.cs:113-126]().

Sources: [FModel/App.xaml.cs:34-126]()

### Save and Exit

When the application exits, it calls `UserSettings.Save()`, which persists all changes to `AppSettings.json`.

```mermaid
graph TB
    SaveTrigger["Trigger: AppExit()"]
    
    Check{{"_bSave == true?"}}
    SyncCurrent["Sync CurrentDir to PerDirectory"]
    Serialize["JsonConvert.SerializeObject(Default)"]
    WriteFile["File.WriteAllText(FilePath, json)"]
    
    SaveTrigger --> Check
    Check -->|Yes| SyncCurrent
    Check -->|No| End[Return]
    SyncCurrent --> Serialize
    Serialize --> WriteFile
    WriteFile --> End
```

Sources: [FModel/Settings/UserSettings.cs:38-44](), [FModel/App.xaml.cs:135-141]()

---

## Game Detection and Selection

The `GameSelectorViewModel` handles finding Unreal Engine games on the local system and managing user-added directories.

**Detection Logic:**
- **Automatic Detection**: FModel scans for installations from Epic Games, Riot Games, Steam, etc. (logic in `EnumerateDetectedGames`) [FModel/ViewModels/GameSelectorViewModel.cs:51]().
- **UE Version Detection**: The `TryDetectUeVersion` method attempts to identify the engine version by checking for `Paks` subdirectories and inspecting `.exe` file version info [FModel/ViewModels/GameSelectorViewModel.cs:83-147]().
- **Manual Addition**: `AddUndetectedDir` allows users to point to a custom folder, which is then added to `PerDirectory` [FModel/ViewModels/GameSelectorViewModel.cs:69-81]().

Sources: [FModel/ViewModels/GameSelectorViewModel.cs:49-167]()

---

## Settings View Model

The `SettingsViewModel` acts as the intermediary between the UI (`SettingsView`) and the `UserSettings` singleton. It provides `ReadOnlyObservableCollection` properties for all configurable enums (e.g., `MeshExportFormats`, `UeGames`) to populate UI dropdowns.

**UI State Management:**
- It tracks whether specific settings are enabled based on other selections (e.g., `SocketSettingsEnabled` is only true if `SelectedMeshExportFormat` is `ActorX`) [FModel/ViewModels/SettingsViewModel.cs:192-193]().
- It provides properties for complex types like `AesEndpoint` and `MappingEndpoint` to be edited in the UI [FModel/ViewModels/SettingsViewModel.cs:68-80]().

Sources: [FModel/ViewModels/SettingsViewModel.cs:22-211]()

---

# Page: Data Flow & Threading

# Data Flow & Threading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Constants.cs](FModel/Constants.cs)
- [FModel/Extensions/EnumExtensions.cs](FModel/Extensions/EnumExtensions.cs)
- [FModel/Framework/ViewModelCommand.cs](FModel/Framework/ViewModelCommand.cs)
- [FModel/ViewModels/ApplicationViewModel.cs](FModel/ViewModels/ApplicationViewModel.cs)
- [FModel/ViewModels/Commands/GoToCommand.cs](FModel/ViewModels/Commands/GoToCommand.cs)
- [FModel/ViewModels/LoadingModesViewModel.cs](FModel/ViewModels/LoadingModesViewModel.cs)
- [FModel/ViewModels/ThreadWorkerViewModel.cs](FModel/ViewModels/ThreadWorkerViewModel.cs)
- [FModel/Views/Resources/Controls/Rtb/CustomRichTextBox.cs](FModel/Views/Resources/Controls/Rtb/CustomRichTextBox.cs)
- [FModel/Views/SettingsView.xaml.cs](FModel/Views/SettingsView.xaml.cs)

</details>



## Purpose and Scope

This document details FModel's asynchronous operation management system, focusing on how background tasks maintain UI responsiveness while processing game assets. The system centers around `ThreadWorkerViewModel`, which manages job queuing, execution, cancellation, and status updates.

For information about the core ViewModels that use this threading system, see [Core Components](2.1). For details on how specific asset loading operations work, see [Loading & Extraction Pipeline](3.3).

---

## ThreadWorkerViewModel Architecture

The `ThreadWorkerViewModel` is the central coordinator for all asynchronous operations in FModel. It ensures that only one operation runs at a time, provides cancellation support, and manages application status updates throughout the operation lifecycle.

**Key Responsibilities:**
- Queue management for background operations using an `AsyncQueue`.
- Cancellation token lifecycle management via `CancellationTokenSource`.
- Application status coordination through `ApplicationViewModel.Status`.
- Exception handling, logging to `Serilog`, and user-facing error reporting via `FLogger`.
- UI blocking prevention by offloading work to `Task.Run`.

### System Entity Mapping: Threading Core
This diagram bridges the conceptual threading system to the specific code entities responsible for background execution.

```mermaid
graph TB
    subgraph "Code Entity Space: ViewModels"
        AppVM["ApplicationViewModel"]
        TWVM["ThreadWorkerViewModel"]
        Status["FStatus"]
    end
    
    subgraph "Code Entity Space: Logic & State"
        Jobs["AsyncQueue&lt;Action&lt;CancellationToken&gt;&gt; _jobs"]
        CTS["CancellationTokenSource CurrentCancellationTokenSource"]
        Begin["Begin(Action&lt;CancellationToken&gt; action)"]
        Process["ProcessQueues()"]
    end

    AppVM -- "owns" --> TWVM
    TWVM -- "manages" --> Jobs
    TWVM -- "controls" --> CTS
    
    Begin -- "enqueues to" --> Jobs
    Begin -- "triggers" --> Process
    Process -- "updates" --> Status
    Process -- "runs on" --> TaskRun["Task.Run()"]
```
**Sources:** [FModel/ViewModels/ThreadWorkerViewModel.cs:12-48](), [FModel/ViewModels/ApplicationViewModel.cs:29-95]()

---

## Async Queue System

FModel uses an `AsyncQueue<Action<CancellationToken>>` to manage background operations. Jobs are enqueued via `Begin()` and processed sequentially to prevent concurrent operations that could corrupt state.

### Job Enqueueing and Processing Flow

The following sequence describes how a request for background work is handled by the `ThreadWorkerViewModel`.

```mermaid
sequenceDiagram
    participant Caller as "Command/ViewModel"
    participant TWV as "ThreadWorkerViewModel"
    participant Queue as "AsyncQueue"
    participant AppVM as "ApplicationViewModel"
    
    Caller->>TWV: Begin(action)
    
    alt Snooper Open
        TWV->>AppVM: CUE4Parse.SnooperViewer.Close()
    else Status Not Ready
        TWV->>TWV: SignalOperationInProgress()
        Note right of TWV: Exits early
    end
    
    TWV->>TWV: Initialize CurrentCancellationTokenSource
    TWV->>Queue: Enqueue(action)
    TWV->>TWV: ProcessQueues()
    
    activate TWV
    TWV->>AppVM: Status.SetStatus(EStatusKind.Loading)
    
    loop for each job in _jobs
        TWV->>TWV: Task.Run(() => job(token))
        Note over TWV: Executes background work
    end
    
    TWV->>AppVM: Status.SetStatus(EStatusKind.Completed)
    TWV->>TWV: CurrentCancellationTokenSource = null
    deactivate TWV
```
**Sources:** [FModel/ViewModels/ThreadWorkerViewModel.cs:50-63](), [FModel/ViewModels/ThreadWorkerViewModel.cs:76-131]()

### Queue Processing Logic

The `ProcessQueues()` method handles the lifecycle of background tasks:

| Step | Action | Code Reference |
|------|--------|----------------|
| **1. Set Status** | Changes global status to `Loading`. | [ThreadWorkerViewModel.cs:80]() |
| **2. Iterate Queue** | Uses `await foreach` to process the `AsyncQueue`. | [ThreadWorkerViewModel.cs:81]() |
| **3. Execute Job** | Wraps the action in `Task.Run` to offload from UI thread. | [ThreadWorkerViewModel.cs:86]() |
| **4. Handle Cancel** | Catches `OperationCanceledException` and sets status to `Stopped`. | [ThreadWorkerViewModel.cs:88-97]() |
| **5. Handle Error** | Catches `Exception`, logs via `Log.Error`, and sets status to `Failed`. | [ThreadWorkerViewModel.cs:98-125]() |
| **6. Completion** | Sets status to `Completed` and clears the token source. | [ThreadWorkerViewModel.cs:128-129]() |

**Sources:** [FModel/ViewModels/ThreadWorkerViewModel.cs:76-131]()

---

## Cancellation Mechanism

FModel implements cooperative cancellation. The `ThreadWorkerViewModel` provides a `CancellationToken` to every job, which the job must monitor to stop execution gracefully.

### Cancellation Properties
- `CurrentCancellationTokenSource`: The source for the active job [FModel/ViewModels/ThreadWorkerViewModel.cs:28-38]().
- `CanBeCanceled`: A boolean property indicating if an operation is interruptible [FModel/ViewModels/ThreadWorkerViewModel.cs:40]().
- `Cancel()`: Method called by the UI to trigger the cancellation [FModel/ViewModels/ThreadWorkerViewModel.cs:65-74]().

### Cancellation Logic Mapping
This diagram maps the UI interaction to the code entities that stop background tasks.

```mermaid
graph LR
    subgraph "UI Space"
        CancelBtn["Cancel Button / UI Trigger"]
    end

    subgraph "Code Entity Space"
        TWVM_Cancel["ThreadWorkerViewModel.Cancel()"]
        CTS_Cancel["CurrentCancellationTokenSource.Cancel()"]
        CatchBlock["catch (OperationCanceledException)"]
        StatusStopped["EStatusKind.Stopped"]
    end

    CancelBtn -- "calls" --> TWVM_Cancel
    TWVM_Cancel -- "triggers" --> CTS_Cancel
    CTS_Cancel -- "throws in job" --> CatchBlock
    CatchBlock -- "updates UI" --> StatusStopped
```
**Sources:** [FModel/ViewModels/ThreadWorkerViewModel.cs:65-74](), [FModel/ViewModels/ThreadWorkerViewModel.cs:88-97]()

---

## Exception Handling & Logging

FModel uses a specialized logging system (`FLogger`) to present errors to the user in a readable format within a `CustomRichTextBox`.

### Error Formatting in FLogger
When an exception occurs in a background thread, it is caught in `ProcessQueues` and passed to `FLogger.Append(e)` [FModel/ViewModels/ThreadWorkerViewModel.cs:121]().

- **MappingException**: Specifically handled to point users toward USMAP mapping issues [FModel/ViewModels/ThreadWorkerViewModel.cs:106-112]().
- **VersionException**: Handled to suggest UE version configuration issues [FModel/ViewModels/ThreadWorkerViewModel.cs:113-119]().
- **Standard Exceptions**: Formatted with color coding (Namespace in Gray, Message in Red, TargetSite in Yellow) to aid debugging [FModel/Views/Resources/Controls/Rtb/CustomRichTextBox.cs:66-103]().

### Logging Colors (Constants)
| Type | Color Constant | Hex Value | Reference |
|------|----------------|-----------|-----------|
| Information | `Constants.BLUE` | #528BCC | [Constants.cs:29]() |
| Warning | `Constants.YELLOW` | #E5C07B | [Constants.cs:28]() |
| Error | `Constants.RED` | #E06C75 | [Constants.cs:26]() |
| Debug | `Constants.GREEN` | #98C379 | [Constants.cs:27]() |

**Sources:** [FModel/Views/Resources/Controls/Rtb/CustomRichTextBox.cs:42-64](), [FModel/Constants.cs:24-30]()

---

## UI Responsiveness & Dispatcher

To keep the UI responsive, all heavy processing (parsing, extraction) is performed on background threads via `Task.Run`. However, updates to UI elements must be marshaled back to the UI thread.

### Dispatcher Integration
FModel uses `Application.Current.Dispatcher.Invoke` to perform thread-safe UI updates from background workers.

- **Logging**: `FLogger` uses the dispatcher with `DispatcherPriority.Background` to append text to the log window without freezing the interface [FModel/Views/Resources/Controls/Rtb/CustomRichTextBox.cs:44-63]().
- **Status Updates**: The `FStatus` class (accessed via `ApplicationViewModel.Status`) manages label updates that reflect the progress of the `ThreadWorkerViewModel` [FModel/ViewModels/ApplicationViewModel.cs:114-130]().

**Sources:** [FModel/Views/Resources/Controls/Rtb/CustomRichTextBox.cs:42-64](), [FModel/ViewModels/ThreadWorkerViewModel.cs:80-128]()

---

# Page: Asset Management System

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

# Page: CUE4Parse Integration

# CUE4Parse Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/ViewModels/CUE4ParseViewModel.cs](FModel/ViewModels/CUE4ParseViewModel.cs)

</details>



## Purpose and Scope

This page documents how FModel integrates with the **CUE4Parse** library, an external dependency that provides core Unreal Engine package parsing capabilities. It covers version configuration, provider instantiation, initialization sequences, and the configuration layer that bridges FModel's settings to CUE4Parse functionality.

For details on file provider architecture and VFS mounting, see [File Provider Architecture](3.2). For the complete asset loading pipeline, see [Loading & Extraction Pipeline](3.3). For AES key management, see [AES Key Management](3.5).

---

## Overview

**CUE4Parse** is a third-party library that handles low-level parsing of Unreal Engine archives (.pak, .utoc, .ucas), packages (.uasset, .umap), and various asset types. FModel wraps this library through `CUE4ParseViewModel`, which:

- Configures version-specific parsing behavior.
- Instantiates and initializes appropriate file providers.
- Manages mappings for unversioned property serialization.
- Coordinates AES key submission.
- Handles game-specific customizations (e.g., Fortnite Live, Valorant Live).

The integration layer translates FModel's user-facing configuration (stored in `UserSettings`) into CUE4Parse's internal data structures.

---

## Integration Architecture

### CUE4ParseViewModel as Integration Hub

The `CUE4ParseViewModel` serves as the primary bridge between FModel's UI/Service layer and the CUE4Parse library components.

**Diagram: Integration Bridge Architecture**
```mermaid
graph TB
    subgraph "FModel Layer"
        UserSettings["UserSettings.CurrentDir"]
        AppVM["ApplicationViewModel"]
        ThreadWorker["ThreadWorkerViewModel"]
        AesManager["AesManagerViewModel"]
    end
    
    subgraph "Integration Layer (CUE4ParseViewModel)"
        CUE4ParseVM["CUE4ParseViewModel"]
        VersionContainer["VersionContainer"]
        GameDirectory["GameDirectoryViewModel"]
        AssetsFolder["AssetsFolderViewModel"]
    end
    
    subgraph "CUE4Parse Library"
        Provider["AbstractVfsFileProvider<br/>(Streamed or Default)"]
        MappingsContainer["ITypeMappingsProvider"]
        WwiseProvider["WwiseProvider"]
        FModProvider["FModProvider"]
        CriWareProvider["CriWareProvider"]
    end
    
    UserSettings --> CUE4ParseVM
    AppVM --> CUE4ParseVM
    ThreadWorker --> CUE4ParseVM
    AesManager --> CUE4ParseVM
    
    CUE4ParseVM --> VersionContainer
    CUE4ParseVM --> Provider
    VersionContainer --> Provider
    Provider --> MappingsContainer
    
    CUE4ParseVM --> WwiseProvider
    CUE4ParseVM --> FModProvider
    CUE4ParseVM --> CriWareProvider
```

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:94-162](), [FModel/ViewModels/CUE4ParseViewModel.cs:170-176]()

---

## Version Configuration System

### VersionContainer Construction

FModel translates per-directory settings into a `VersionContainer`, which controls how CUE4Parse interprets package structures, serialization formats, and platform-specific details.

**Diagram: Configuration Translation Flow**
```mermaid
graph LR
    subgraph "FModel UserSettings"
        UeVersion["UeVersion (EGame)"]
        TexturePlatform["TexturePlatform"]
        CustomVersions["CustomVersions"]
        Options["Versioning.Options"]
    end
    
    subgraph "CUE4Parse VersionContainer"
        C_Game["game"]
        C_Platform["platform"]
        C_Custom["customVersions"]
        C_Overrides["optionOverrides"]
    end
    
    UeVersion --> C_Game
    TexturePlatform --> C_Platform
    CustomVersions --> C_Custom
    Options --> C_Overrides
```

The constructor builds this container using settings from the current game directory:
[FModel/ViewModels/CUE4ParseViewModel.cs:170-176]()

```csharp
var versionContainer = new VersionContainer(
    game: currentDir.UeVersion, platform: currentDir.TexturePlatform,
    customVersions: new FCustomVersionContainer(currentDir.Versioning.CustomVersions),
    optionOverrides: currentDir.Versioning.Options,
    mapStructTypesOverrides: currentDir.Versioning.MapStructTypes);
```

### Version Configuration Details

| Configuration | Type | Purpose |
|---------------|------|---------|
| `game` | `EGame` | Selects UE version-specific parsing logic (UE4.0 - UE5.5+) |
| `platform` | `ETexturePlatform` | Determines texture format handling (PC, Mobile, Console) |
| `customVersions` | `FCustomVersionContainer` | Game-specific serialization version overrides |
| `optionOverrides` | `Dictionary<string, bool>` | Feature flags like `StripAdditiveRefPose` |

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:172-176]()

---

## Provider Instantiation

### Provider Selection Logic

CUE4Parse supports multiple file provider implementations. FModel selects the appropriate one based on the `GameDirectory` path or specific triggers for "Live" game versions.

**Diagram: Provider Selection Logic**
```mermaid
flowchart TD
    Start["Check GameDirectory Path"]
    
    CheckFNLive{"Path == FN_LIVE?"}
    CheckValLive{"Path == VAL_LIVE?"}
    CheckAsh{"Game == AshEchoes?"}
    
    StreamedFN["StreamedFileProvider<br/>(Fortnite)"]
    StreamedVAL["StreamedFileProvider<br/>(Valorant)"]
    AEDefault["AEDefaultFileProvider"]
    DefaultNormal["DefaultFileProvider"]
    
    Start --> CheckFNLive
    CheckFNLive -->|Yes| StreamedFN
    CheckFNLive -->|No| CheckValLive
    CheckValLive -->|Yes| StreamedVAL
    CheckValLive -->|No| CheckAsh
    CheckAsh -->|Yes| AEDefault
    CheckAsh -->|No| DefaultNormal
```

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:179-204]()

### Game-Specific Customizations

FModel implements specialized logic for various titles to handle non-standard directory structures or VFS implementations:

- **Fortnite Live**: Uses `StreamedFileProvider` to download and parse Epic manifests via `ManifestParseOptions` [FModel/ViewModels/CUE4ParseViewModel.cs:181-186]().
- **Ash Echoes**: Uses `AEDefaultFileProvider` [FModel/ViewModels/CUE4ParseViewModel.cs:202]().
- **Black Stigma**: Uses a case-sensitive `StringComparer.Ordinal` for file lookups [FModel/ViewModels/CUE4ParseViewModel.cs:199]().
- **State of Decay 2**: Includes additional pak paths from `%LOCALAPPDATA%` [FModel/ViewModels/CUE4ParseViewModel.cs:193-195]().

---

## Initialization Sequence

### Provider Initialization Flow

The initialization of the CUE4Parse provider is an asynchronous operation managed by `ThreadWorkerViewModel`.

**Diagram: Provider Initialization Sequence**
```mermaid
sequenceDiagram
    participant AppVM as "ApplicationViewModel"
    participant CUE4VM as "CUE4ParseViewModel"
    participant Worker as "ThreadWorkerViewModel"
    participant Provider as "AbstractVfsFileProvider"
    
    AppVM->>CUE4VM: Initialize()
    CUE4VM->>Worker: Begin(token)
    
    alt is Streamed (Fortnite)
        Worker->>Worker: Fetch Manifest
        Worker->>Provider: RegisterVfs(manifest)
    else is Default
        Worker->>Provider: Initialize(path)
    end
    
    Provider->>Provider: Scan Archives
    Provider-->>CUE4VM: Initialized
    
    CUE4VM->>CUE4VM: LoadMappings()
    CUE4VM->>CUE4VM: LoadLocalizedResources()
```

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:214-315]()

### Streamed Provider: Fortnite Live

For live Fortnite installations, FModel downloads the manifest and streams data directly from Epic's CDN. It uses a specific regex `_fnLiveRegex` to filter relevant pak files:
[FModel/ViewModels/CUE4ParseViewModel.cs:98-99](), [FModel/ViewModels/CUE4ParseViewModel.cs:231-236]().

---

## Mappings Integration

### USMAP Type Mappings

Unreal Engine assets often use unversioned property serialization. `USMAP` files provide the necessary metadata to deserialize these properties. FModel manages this via `ITypeMappingsProvider`.

**Diagram: Mapping Resolution Logic**
```mermaid
flowchart TD
    Start["Check Mapping Endpoint"]
    CheckOverwrite{"Overwrite Local?"}
    FetchRemote["Fetch from API"]
    CheckLocal["Check .data folder"]
    
    Start --> CheckOverwrite
    CheckOverwrite -->|Yes| CheckLocal
    CheckOverwrite -->|No| FetchRemote
    FetchRemote -->|Success| LoadRemote["FileUsmapTypeMappingsProvider"]
    FetchRemote -->|Fail| CheckLocal
    CheckLocal -->|Found| LoadLocal["FileUsmapTypeMappingsProvider"]
```

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:377-438]()

- **API Integration**: FModel can fetch mappings from remote endpoints configured in `ApiEndpointViewModel` [FModel/ViewModels/CUE4ParseViewModel.cs:392-416]().
- **Local Fallback**: If remote fetching fails, it looks for the latest `*_oo.usmap` file in the `.data` directory [FModel/ViewModels/CUE4ParseViewModel.cs:430-438]().

---

## Audio System Integration

FModel integrates CUE4Parse's specialized audio providers for middleware formats. These are lazy-initialized to save resources:

- **WwiseProvider**: Manages `.bnk` and `.wem` files [FModel/ViewModels/CUE4ParseViewModel.cs:157-158]().
- **FModProvider**: Manages `.bank` files [FModel/ViewModels/CUE4ParseViewModel.cs:159-160]().
- **CriWareProvider**: Manages `.acb` and `.awb` files [FModel/ViewModels/CUE4ParseViewModel.cs:161-162]().

Initialization of these providers occurs during the main CUE4Parse initialization phase [FModel/ViewModels/CUE4ParseViewModel.cs:309-311]().

---

## Localization and Virtual Paths

### Localization
FModel handles Unreal localization by calling `TryChangeCulture` on the provider. It also supports Fortnite-specific hotfix localization by fetching strings from the `CentralApi` and overriding the `Internationalization` object in CUE4Parse [FModel/ViewModels/CUE4ParseViewModel.cs:496-508]().

### Virtual Paths
For games using plugin manifests, FModel calls `LoadVirtualPaths` to resolve redirects and mount points for plugin-based content [FModel/ViewModels/CUE4ParseViewModel.cs:533-550]().

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:496-511](), [FModel/ViewModels/CUE4ParseViewModel.cs:533-550]()

---

# Page: File Provider Architecture

# File Provider Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Framework/CacheManager.cs](FModel/Framework/CacheManager.cs)
- [FModel/Framework/FStatus.cs](FModel/Framework/FStatus.cs)
- [FModel/ViewModels/ApiEndpoints/ValorantApiEndpoint.cs](FModel/ViewModels/ApiEndpoints/ValorantApiEndpoint.cs)
- [FModel/ViewModels/AssetsFolderViewModel.cs](FModel/ViewModels/AssetsFolderViewModel.cs)
- [FModel/ViewModels/CUE4ParseViewModel.cs](FModel/ViewModels/CUE4ParseViewModel.cs)
- [FModel/ViewModels/Commands/LoadCommand.cs](FModel/ViewModels/Commands/LoadCommand.cs)
- [FModel/ViewModels/GameDirectoryViewModel.cs](FModel/ViewModels/GameDirectoryViewModel.cs)

</details>



## Purpose and Scope

This document details the file provider architecture that enables FModel to access and read game files from multiple sources. The provider system abstracts the differences between local game installations and live/streamed game data, providing a unified interface for loading Unreal Engine packages and assets.

For information about how parsed assets are processed after loading, see [3.3 Loading & Extraction Pipeline](). For details on AES encryption key management, see [3.5 AES Key Management]().

---

## Overview

The file provider architecture is built on CUE4Parse's `AbstractVfsFileProvider` base class, which provides a Virtual File System (VFS) abstraction over Unreal Engine's pak/utoc archives. FModel implements two primary provider types:

| Provider Type | Purpose | Data Source |
|--------------|---------|-------------|
| `StreamedFileProvider` | Live game data | Downloads manifests from Epic/Riot APIs and streams chunks on-demand |
| `DefaultFileProvider` | Local installations | Scans local directories for pak/utoc files |

**Architecture Diagram**

```mermaid
graph TB
    CUE4ParseVM["CUE4ParseViewModel"]
    Provider["AbstractVfsFileProvider<br/>(CUE4Parse base class)"]
    
    StreamedProvider["StreamedFileProvider<br/>Live game data"]
    DefaultProvider["DefaultFileProvider<br/>Local game data"]
    AEProvider["AEDefaultFileProvider<br/>Ash Echoes"]
    
    GameDir["UserSettings.Default.CurrentDir.GameDirectory"]
    VersionContainer["VersionContainer<br/>(UE version, platform, custom versions)"]
    
    EpicAPI["EpicManifestParser<br/>FBuildPatchAppManifest"]
    ValorantAPI["ValorantApi.GetManifest()"]
    LocalDirs["Local Directory Scan<br/>SearchOption.AllDirectories"]
    
    CUE4ParseVM -->|"Property"| Provider
    Provider -->|"Instantiated as"| StreamedProvider
    Provider -->|"Instantiated as"| DefaultProvider
    Provider -->|"Instantiated as"| AEProvider
    
    GameDir -->|"Constants._FN_LIVE_TRIGGER"| StreamedProvider
    GameDir -->|"Constants._VAL_LIVE_TRIGGER"| StreamedProvider
    GameDir -->|"Local path"| DefaultProvider
    
    VersionContainer -->|"Passed to constructor"| Provider
    
    StreamedProvider -->|"Downloads"| EpicAPI
    StreamedProvider -->|"Downloads"| ValorantAPI
    DefaultProvider -->|"Scans"| LocalDirs
```

Sources: [FModel/ViewModels/CUE4ParseViewModel.cs:150-200]()

---

## Provider Instantiation

The provider type is selected during `CUE4ParseViewModel` construction based on the configured game directory. The selection logic handles special trigger values for live games and falls back to local directory providers.

**Provider Selection Logic**

```mermaid
flowchart TD
    Start["CUE4ParseViewModel<br/>Constructor"]
    CheckDir{"UserSettings.Default<br/>.CurrentDir.GameDirectory"}
    
    FNLive["gameDirectory ==<br/>Constants._FN_LIVE_TRIGGER"]
    ValLive["gameDirectory ==<br/>Constants._VAL_LIVE_TRIGGER"]
    Default["Default case"]
    
    CreateStreamedFN["new StreamedFileProvider<br/>'FortniteLive'"]
    CreateStreamedVal["new StreamedFileProvider<br/>'ValorantLive'"]
    
    ExtractProject["project = gameDirectory<br/>.SubstringBeforeLast('\\Content')<br/>.SubstringAfterLast('\\')"]
    
    CheckSpecial{"project name?"}
    StateOfDecay["'StateOfDecay2'"]
    EFootball["'eFootball'"]
    AshEchoes["Game == GAME_AshEchoes"]
    BlackStigma["Game == GAME_BlackStigma"]
    GenericDefault["Generic"]
    
    CreateStateOfDecay["DefaultFileProvider<br/>+ LocalApplicationData paths"]
    CreateEFootball["DefaultFileProvider<br/>+ CommonApplicationData path"]
    CreateAE["AEDefaultFileProvider"]
    CreateBS["DefaultFileProvider<br/>(Ordinal comparer)"]
    CreateGeneric["DefaultFileProvider<br/>(case-insensitive)"]
    
    Start --> CheckDir
    CheckDir --> FNLive
    CheckDir --> ValLive
    CheckDir --> Default
    
    FNLive --> CreateStreamedFN
    ValLive --> CreateStreamedVal
    
    Default --> ExtractProject
    ExtractProject --> CheckSpecial
    
    CheckSpecial --> StateOfDecay
    CheckSpecial --> EFootball
    CheckSpecial --> AshEchoes
    CheckSpecial --> BlackStigma
    CheckSpecial --> GenericDefault
    
    StateOfDecay --> CreateStateOfDecay
    EFootball --> CreateEFootball
    AshEchoes --> CreateAE
    BlackStigma --> CreateBS
    GenericDefault --> CreateGeneric
```

Sources: [FModel/ViewModels/CUE4ParseViewModel.cs:179-200]()

**Version Container Configuration**

Each provider receives a `VersionContainer` that specifies:
- **UE Game Version**: `currentDir.UeVersion` (e.g., UE 4.27, UE 5.1)
- **Platform**: `currentDir.TexturePlatform` (e.g., Windows, Android)
- **Custom Versions**: `FCustomVersionContainer` with game-specific serialization versions
- **Option Overrides**: Boolean flags for parsing behavior
- **Map Struct Types**: Overrides for struct serialization

Sources: [FModel/ViewModels/CUE4ParseViewModel.cs:172-176]()

---

## Provider Initialization

The initialization process differs significantly between streamed and local providers. Both paths ultimately call `Provider.Initialize()` to build the file registry, but streamed providers must first download and parse manifests.

**Initialization Flow Comparison**

```mermaid
sequenceDiagram
    participant TW as ThreadWorkerViewModel
    participant CVM as CUE4ParseViewModel
    participant SP as StreamedFileProvider
    participant DP as DefaultFileProvider
    participant API as ApiEndpointView
    participant Manifest as FBuildPatchAppManifest
    
    TW->>CVM: Initialize()
    
    alt StreamedFileProvider (Fortnite Live)
        CVM->>API: EpicApi.GetManifest()
        API-->>CVM: ManifestInfo
        CVM->>Manifest: DownloadAndParseAsync()
        Manifest-->>CVM: FBuildPatchAppManifest
        
        loop For each file matching regex
            CVM->>SP: RegisterVfs(fileName, stream)
            SP->>SP: Create FRandomAccessStreamArchive
        end
        
        CVM->>SP: Initialize()
        SP-->>CVM: Complete
        
    else StreamedFileProvider (Valorant Live)
        CVM->>API: ValorantApi.GetManifest()
        API-->>CVM: Manifest
        
        loop For each pak in manifest
            CVM->>SP: RegisterVfs(pakName, stream)
        end
        
        CVM->>SP: Initialize()
        SP-->>CVM: Complete
        
    else DefaultFileProvider
        CVM->>CVM: Check IoStoreOnDemand.ini
        CVM->>DP: Initialize()
        DP->>DP: Scan directories for pak/utoc files
        DP-->>CVM: Complete
    end
    
    CVM->>CVM: Initialize audio providers (Wwise, FMod, CriWare)
    CVM->>CVM: Log statistics
```

Sources: [FModel/ViewModels/CUE4ParseViewModel.cs:211-300]()

### Streamed Provider: Fortnite Live

For Fortnite Live, the initialization process:
1. Downloads the latest manifest from Epic's endpoint via `_apiEndpointView.EpicApi.GetManifest()`
2. Parses the manifest using `EpicManifestParser` with custom decompression
3. Extracts `IoStoreOnDemand.ini` if present for on-demand chunk configuration
4. Filters files matching the regex `^FortniteGame[/\\]Content[/\\]Paks[/\\]`
5. Registers each file via `RegisterVfs()` with a `FRandomAccessStreamArchive` that streams chunks on-demand

**Key Configuration:**
- **Chunk Cache Directory**: `UserSettings.Default.OutputDirectory/.data`
- **Chunk Base URL**: `http://download.epicgames.com/Builds/Fortnite/CloudDir/`
- **Decompressor**: `ManifestZlibngDotNetDecompressor` using ZlibHelper singleton

Sources: [FModel/ViewModels/CUE4ParseViewModel.cs:218-269](), [FModel/Framework/CacheManager.cs:11-15]()

### Streamed Provider: Valorant Live

Valorant streaming is handled via `ValorantApiEndpoint` and `VPakStream`:
1. Downloads manifest via `_apiEndpointView.ValorantApi.GetManifest()`
2. Iterates through `manifest.Paks`
3. Registers each pak with `RegisterVfs(pak.GetFullName(), [pak.GetStream(manifest)])`

Sources: [FModel/ViewModels/CUE4ParseViewModel.cs:271-287](), [FModel/ViewModels/ApiEndpoints/ValorantApiEndpoint.cs:23-46]()

### Local Provider: DefaultFileProvider

Local providers:
1. Check for `IoStoreOnDemand.ini` in the game's Cloud directory (for Fortnite hybrid streaming)
2. Call `Provider.Initialize()` which scans directories recursively
3. Automatically discovers and registers all `.pak`, `.utoc`, and `.ucas` files

The scan depth is controlled by `SearchOption.AllDirectories` passed to the constructor.

Sources: [FModel/ViewModels/CUE4ParseViewModel.cs:291-300]()

---

## VFS Registration and Mounting

After initialization, archives must be "mounted" to make their contents accessible. This process requires AES encryption keys for encrypted archives.

**VFS Mounting Process**

```mermaid
flowchart TD
    InitComplete["Provider.Initialize()<br/>Complete"]
    SubmitKeys["LoadVfs()<br/>Provider.SubmitKeys(aesKeys)"]
    PostMount["Provider.PostMount()"]
    
    UnloadedVfs["Provider.UnloadedVfs<br/>(requires AES keys)"]
    MountedVfs["Provider.MountedVfs<br/>(accessible files)"]
    RequiredKeys["Provider.RequiredKeys<br/>(missing keys)"]
    Keys["Provider.Keys<br/>(available keys)"]
    Files["Provider.Files<br/>(virtual file registry)"]
    
    InitComplete --> SubmitKeys
    SubmitKeys --> PostMount
    
    PostMount -->|"Mount archives with keys"| UnloadedVfs
    UnloadedVfs -->|"Becomes"| MountedVfs
    
    PostMount -->|"Updates"| RequiredKeys
    PostMount -->|"Updates"| Keys
    PostMount -->|"Builds"| Files
    
    Files -->|"Dictionary<string, GameFile>"| VirtualPath["Virtual path -> GameFile mapping"]
```

Sources: [FModel/ViewModels/CUE4ParseViewModel.cs:315-323]()

**Mounting Statistics**

The `LoadVfs()` method logs comprehensive statistics:
- Project name extracted from the game directory
- Mounted archives: `MountedVfs.Count / (UnloadedVfs.Count + MountedVfs.Count)`
- AES keys: `Keys.Count / (RequiredKeys.Count + Keys.Count)`
- Total accessible files: `Files.Count`

Sources: [FModel/ViewModels/CUE4ParseViewModel.cs:320-322]()

---

## File Access Patterns

Once mounted, the provider exposes files through multiple access patterns:

**File Access Methods**

```mermaid
graph TB
    Provider["AbstractVfsFileProvider"]
    
    Indexer["Provider[path]<br/>Index by path"]
    Files["Provider.Files<br/>Dictionary access"]
    LoadPackage["Provider.LoadPackage(entry)<br/>Parse .uasset"]
    SaveAsset["Provider.SaveAsset(entry)<br/>Raw bytes"]
    TrySavePackage["Provider.TrySavePackage(entry)<br/>All related files"]
    
    GameFile["GameFile<br/>(metadata)"]
    Package["IPackage<br/>(parsed exports)"]
    RawData["byte[]<br/>(raw data)"]
    Assets["Dictionary<string, byte[]><br/>(multi-file)"]
    
    Provider --> Indexer
    Provider --> Files
    Provider --> LoadPackage
    Provider --> SaveAsset
    Provider --> TrySavePackage
    
    Indexer -->|"Returns"| GameFile
    Files -->|"Contains"| GameFile
    LoadPackage -->|"Returns"| Package
    SaveAsset -->|"Returns"| RawData
    TrySavePackage -->|"Returns"| Assets
```

Sources: [FModel/ViewModels/CUE4ParseViewModel.cs:140-160](), [FModel/ViewModels/Commands/LoadCommand.cs:140-160]()

**Virtual Path System**

The provider maintains a virtual file system where paths use forward slashes and are relative to the game root:
- `FortniteGame/Content/Characters/Player/Female/Medium/Base/Meshes/F_Med_Head1.uasset`
- Case-insensitive by default (configurable via `IComparer<string>`)

**Load vs Save Operations**

| Method | Purpose | Returns | Use Case |
|--------|---------|---------|----------|
| `LoadPackage()` | Parse UE package | `IPackage` with exports | Viewing properties, extracting assets |
| `SaveAsset()` | Get raw bytes | `byte[]` | Exporting unchanged files |
| `TrySavePackage()` | Get all related files | `Dictionary<path, bytes>` | Exporting with .uexp, .ubulk, etc. |

---

## IoStore On-Demand Streaming

For local Fortnite installations, FModel supports hybrid streaming of on-demand archives via Epic's IoStore system.

**On-Demand Architecture**

```mermaid
flowchart TD
    VerifyOD["VerifyOnDemandArchives()"]
    CheckProvider{"DefaultFileProvider<br/>& FortniteGame?"}
    CheckCache["Check PersistentDownloadDir<br/>ias.cache.0 exists"]
    
    ParseIni["Parse IoStoreOnDemand.ini<br/>Extract Endpoint/TocPath"]
    VerifyAuth["_apiEndpointView.EpicApi<br/>.VerifyAuth()"]
    
    RegisterVfs["Provider.RegisterVfs(<br/>IoChunkToc, options)"]
    Mount["Provider.MountAsync()"]
    
    Options["IoStoreOnDemandOptions:<br/>- ChunkBaseUri: epicgames.com/ias<br/>- ChunkCacheDirectory: .data<br/>- Authorization: Bearer token<br/>- Timeout: 30 seconds"]
    
    VerifyOD --> CheckProvider
    CheckProvider -->|"Yes"| CheckCache
    CheckProvider -->|"No"| Skip["Skip"]
    
    CheckCache -->|"Exists"| ParseIni
    CheckCache -->|"Missing"| Skip
    
    ParseIni --> VerifyAuth
    VerifyAuth --> RegisterVfs
    RegisterVfs --> Options
    RegisterVfs --> Mount
```

Sources: [FModel/ViewModels/CUE4ParseViewModel.cs:452-485]()

This system allows streaming of optional content (like cosmetics) that isn't included in the base game installation, reducing disk space requirements while maintaining on-demand access.

---

## Game-Specific Providers

Some games require specialized provider implementations to handle non-standard archive layouts or additional content directories.

**Special Case Providers**

| Game | Provider Class | Special Handling |
|------|---------------|------------------|
| State of Decay 2 | `DefaultFileProvider` | Additional directories: `%LocalAppData%\StateOfDecay2\Saved\Paks` and `DisabledPaks` |
| eFootball | `DefaultFileProvider` | Additional directory: `%ProgramData%\KONAMI\eFootball\ST\Download` |
| Ash Echoes | `AEDefaultFileProvider` | Custom provider from `CUE4Parse.GameTypes.AshEchoes` |
| Black Stigma | `DefaultFileProvider` | Case-sensitive path comparer (`StringComparer.Ordinal`) |

**Multi-Directory Provider Example: State of Decay 2**

```mermaid
graph LR
    SOD2["State of Decay 2<br/>DefaultFileProvider"]
    
    MainDir["Main Game Directory<br/>(pak files)"]
    SavedPaks["%LocalAppData%<br/>StateOfDecay2/Saved/Paks"]
    DisabledPaks["%LocalAppData%<br/>StateOfDecay2/Saved/DisabledPaks"]
    
    SOD2 --> MainDir
    SOD2 --> SavedPaks
    SOD2 --> DisabledPaks
```

Sources: [FModel/ViewModels/CUE4ParseViewModel.cs:182-186]()

---

## Provider Configuration Properties

The provider exposes several configuration properties that affect parsing behavior:

**Read Flags**

```mermaid
graph TB
    Provider["AbstractVfsFileProvider"]
    
    ReadScript["Provider.ReadScriptData<br/>(from UserSettings)"]
    ReadShaders["Provider.ReadShaderMaps<br/>(from UserSettings)"]
    ReadNanite["Provider.ReadNaniteData<br/>(always true)"]
    
    Provider -->|"Configured at initialization"| ReadScript
    Provider -->|"Configured at initialization"| ReadShaders
    Provider -->|"Configured at initialization"| ReadNanite
    
    ScriptData["Parse UBlueprintGeneratedClass<br/>bytecode and functions"]
    ShaderData["Parse FShaderMapRef<br/>and shader resources"]
    NaniteData["Parse Nanite geometry<br/>for UE5 meshes"]
    
    ReadScript -->|"Enables"| ScriptData
    ReadShaders -->|"Enables"| ShaderData
    ReadNanite -->|"Enables"| NaniteData
```

Sources: [FModel/ViewModels/CUE4ParseViewModel.cs:200-202]()

---

## Provider Lifecycle Management

The `CUE4ParseViewModel` provides methods to manage the provider's lifecycle:

**Lifecycle Operations**

| Method | Purpose | Effect |
|--------|---------|--------|
| `Initialize()` | Initial setup | Downloads manifests or scans directories |
| `LoadVfs(aesKeys)` | Mount archives | Makes files accessible |
| `ClearProvider()` | Clean state | Unloads non-streamed VFS, clears folders |
| `RefreshAes()` | Update keys | Fetches new AES keys from API |

**ClearProvider Implementation**

```mermaid
flowchart LR
    Clear["ClearProvider()"]
    ClearFolders["AssetsFolder.Folders.Clear()"]
    ClearSearch["SearchVm.SearchResults.Clear()"]
    CloseWindow["Close Search View window"]
    Unload["Provider.UnloadNonStreamedVfs()"]
    GC["GC.Collect()"]
    
    Clear --> ClearFolders
    Clear --> ClearSearch
    Clear --> CloseWindow
    Clear --> Unload
    Clear --> GC
```

Sources: [FModel/ViewModels/CUE4ParseViewModel.cs:325-334]()

---

# Page: Loading & Extraction Pipeline

# Loading & Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Enums.cs](FModel/Enums.cs)
- [FModel/Framework/CacheManager.cs](FModel/Framework/CacheManager.cs)
- [FModel/Framework/FStatus.cs](FModel/Framework/FStatus.cs)
- [FModel/Resources/Lua.xshd](FModel/Resources/Lua.xshd)
- [FModel/ViewModels/ApiEndpoints/ValorantApiEndpoint.cs](FModel/ViewModels/ApiEndpoints/ValorantApiEndpoint.cs)
- [FModel/ViewModels/AssetsFolderViewModel.cs](FModel/ViewModels/AssetsFolderViewModel.cs)
- [FModel/ViewModels/CUE4ParseViewModel.cs](FModel/ViewModels/CUE4ParseViewModel.cs)
- [FModel/ViewModels/Commands/LoadCommand.cs](FModel/ViewModels/Commands/LoadCommand.cs)
- [FModel/ViewModels/GameDirectoryViewModel.cs](FModel/ViewModels/GameDirectoryViewModel.cs)
- [FModel/ViewModels/GameFileViewModel.cs](FModel/ViewModels/GameFileViewModel.cs)
- [FModel/Views/Resources/Colors.xaml](FModel/Views/Resources/Colors.xaml)
- [FModel/Views/Resources/Converters/FileToGeometryConverter.cs](FModel/Views/Resources/Converters/FileToGeometryConverter.cs)
- [FModel/Views/Resources/Converters/FolderToGeometryConverter.cs](FModel/Views/Resources/Converters/FolderToGeometryConverter.cs)
- [FModel/Views/Resources/Icons.xaml](FModel/Views/Resources/Icons.xaml)

</details>



## Purpose and Scope

This document describes the complete asset loading and extraction pipeline in FModel, from user interaction through parsing to final display or export. It covers how assets are loaded from the file provider, routed through the extraction system, and dispatched to appropriate handlers based on their type.

For information about the CUE4Parse library integration that performs the underlying parsing, see [CUE4Parse Integration](#3.1). For details about the file provider architecture that supplies the assets, see [File Provider Architecture](#3.2). For UI display of extracted assets, see [Tab System & Content Display](#4.2).

## Pipeline Architecture

The extraction pipeline follows a clear flow from user action through asynchronous processing to final output:

```mermaid
flowchart TD
    UserAction["User Action<br/>(Double-click, Context Menu)"]
    MainWindow["MainWindow Event Handlers<br/>OnAssetsListMouseDoubleClick<br/>OnFolderExtractClick"]
    ThreadWorker["ThreadWorkerViewModel.Begin()"]
    CUE4ParseVM["CUE4ParseViewModel"]
    
    ExtractSelected["ExtractSelected()<br/>(Multiple Assets)"]
    Extract["Extract()<br/>(Single Asset)"]
    BulkFolder["BulkFolder()<br/>(Recursive Folder)"]
    
    Provider["Provider.GetLoadPackageResult()<br/>Provider.SaveAsset()"]
    CheckExport["CheckExport()<br/>(Route by UObject Type)"]
    
    TextureHandler["Texture Handler<br/>TabControl.AddImage()"]
    ModelHandler["3D Model Handler<br/>SnooperViewer.TryLoadExport()"]
    AudioHandler["Audio Handler<br/>SaveAndPlaySound()"]
    IconHandler["Icon Handler<br/>CreatorPackage.TryConstruct()"]
    JsonHandler["JSON Handler<br/>TabControl.SetDocumentText()"]
    
    UserAction --> MainWindow
    MainWindow --> ThreadWorker
    ThreadWorker --> CUE4ParseVM
    
    CUE4ParseVM --> ExtractSelected
    CUE4ParseVM --> Extract
    CUE4ParseVM --> BulkFolder
    
    ExtractSelected --> Extract
    BulkFolder --> Extract
    
    Extract --> Provider
    Provider --> CheckExport
    
    CheckExport --> TextureHandler
    CheckExport --> ModelHandler
    CheckExport --> AudioHandler
    CheckExport --> IconHandler
    CheckExport --> JsonHandler
```

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:538-595](), [FModel/MainWindow.xaml.cs:153-166]()

## Entry Points

User interactions trigger the extraction pipeline through several entry points in `MainWindow`:

| Entry Point | Method | Trigger | Operation |
|-------------|--------|---------|-----------|
| Asset Double-Click | `OnAssetsListMouseDoubleClick` | ListView double-click | Extract selected assets for preview |
| Folder Extract | `OnFolderExtractClick` | Context menu | Extract entire folder with UI updates |
| Folder Export | `OnFolderExportClick` | Context menu | Export raw data to disk |
| Folder Save | `OnFolderSaveClick` | Context menu | Save JSON properties |
| Folder Texture | `OnFolderTextureClick` | Context menu | Extract only textures |
| Folder Model | `OnFolderModelClick` | Context menu | Extract only 3D models |
| Folder Animation | `OnFolderAnimationClick` | Context menu | Extract only animations |
| Folder Audio | `OnFolderAudioClick` | Context menu | Extract only audio files |

All entry points route through `ThreadWorkerViewModel.Begin()` to ensure async execution and UI responsiveness.

**Sources:** [FModel/MainWindow.xaml.cs:160-252]()

## Extraction Flow

```mermaid
sequenceDiagram
    participant User
    participant MainWindow
    participant ThreadWorker as ThreadWorkerViewModel
    participant CUE4Parse as CUE4ParseViewModel
    participant Provider as AbstractVfsFileProvider
    participant TabControl as TabControlViewModel
    
    User->>MainWindow: Double-click asset
    MainWindow->>MainWindow: Cast selected items to GameFile[]
    MainWindow->>ThreadWorker: Begin(cancellationToken => ...)
    ThreadWorker->>ThreadWorker: Start background Task
    ThreadWorker->>CUE4Parse: ExtractSelected(cancellationToken, assetItems)
    
    loop For each GameFile
        CUE4Parse->>CUE4Parse: Extract(cancellationToken, entry, addNewTab)
        
        alt New Tab Needed
            CUE4Parse->>TabControl: AddTab(entry)
        else Update Existing Tab
            CUE4Parse->>TabControl: SelectedTab.SoftReset(entry)
        end
        
        CUE4Parse->>Provider: GetLoadPackageResult(entry)
        Provider-->>CUE4Parse: Package with exports
        
        CUE4Parse->>CUE4Parse: CheckExport(cancellationToken, package, exportIndex, bulk)
        CUE4Parse->>TabControl: Update with result
    end
    
    ThreadWorker-->>MainWindow: Task complete
```

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:538-595](), [FModel/MainWindow.xaml.cs:160-166]()

## Extract Method

The `Extract` method is the core orchestrator that handles file type routing and extraction modes:

```mermaid
flowchart TD
    Extract["Extract(cancellationToken, entry, addNewTab, bulk)"]
    
    TabSetup["Setup Tab<br/>AddTab() or SoftReset()<br/>Set Highlighter"]
    
    ExtSwitch{"entry.Extension"}
    
    UAsset["uasset/umap<br/>GetLoadPackageResult()"]
    CheckExports["Loop through exports<br/>CheckExport()"]
    
    BinaryConfig["BinaryConfig.ini<br/>FConfigCacheIni"]
    TextFile["Text Files<br/>(json, txt, ini, etc)"]
    LocRes["locres/locmeta<br/>FTextLocalizationResource"]
    AssetRegistry["AssetRegistry.bin<br/>FAssetRegistryState"]
    
    AudioBank["bnk/pck/bank/acb/awb<br/>Audio Banks"]
    RawAudio["wav/ogg/wem/flac<br/>Raw Audio"]
    
    Image["png/jpg/bmp/svg<br/>Images"]
    
    OodleDic["udic<br/>FOodleDictionaryArchive"]
    
    Extract --> TabSetup
    TabSetup --> ExtSwitch
    
    ExtSwitch -->|"uasset/umap"| UAsset
    UAsset --> CheckExports
    
    ExtSwitch -->|"ini (BinaryConfig)"| BinaryConfig
    ExtSwitch -->|"txt/json/xml/etc"| TextFile
    ExtSwitch -->|"locres/locmeta"| LocRes
    ExtSwitch -->|"bin (AssetRegistry)"| AssetRegistry
    
    ExtSwitch -->|"bnk/pck/bank"| AudioBank
    ExtSwitch -->|"wav/ogg/wem"| RawAudio
    
    ExtSwitch -->|"png/jpg/bmp"| Image
    ExtSwitch -->|"udic"| OodleDic
```

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:596-862]()

### Extension Type Mapping

The `Extract` method handles over 50 file extensions with specialized parsing logic:

| Extension Category | Extensions | Handler |
|-------------------|------------|---------|
| UE Packages | `uasset`, `umap` | `GetLoadPackageResult()` → `CheckExport()` |
| Configuration | `ini` (BinaryConfig) | `FConfigCacheIni` |
| Text Files | `json`, `txt`, `xml`, `ini`, `cfg`, `lua`, `md`, etc. | `SaveAsset()` → `SetDocumentText()` |
| Localization | `locres`, `locmeta` | `FTextLocalizationResource` / `FTextLocalizationMetaDataResource` |
| Audio Banks | `bnk`, `pck`, `bank`, `acb`, `awb` | `WwiseReader` / `FModReader` / `CriWareReader` |
| Raw Audio | `wav`, `ogg`, `wem`, `flac`, `xvag`, `at9` | `SaveAndPlaySound()` |
| Images | `png`, `jpg`, `bmp`, `svg`, `tga`, `dds` | `AddImage()` or special processing |
| Binaries | `bin` (AssetRegistry, GlobalShaderCache) | Specialized parsers |
| Oodle | `udic` | `FOodleDictionaryArchive` |

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:608-862]()

## Export Type Routing

For UE packages (`.uasset`/`.umap`), the `CheckExport` method routes individual exports to appropriate handlers:

```mermaid
flowchart TD
    CheckExport["CheckExport(cancellationToken, package, index, bulk)"]
    
    LoadExport["export = package.ExportMap[index].ExportObject.Value"]
    TypeCheck{"export.ExportType"}
    
    Texture["UTexture2D/UTextureCube/etc<br/>Decode → AddImage()"]
    Material["UMaterialInstance<br/>Open in Snooper"]
    StaticMesh["UStaticMesh<br/>Open in Snooper"]
    SkeletalMesh["USkeletalMesh<br/>Open in Snooper"]
    Animation["UAnimSequence<br/>Open in Snooper or Export"]
    Sound["USoundWave<br/>Decode → SaveAndPlaySound()"]
    ItemDef["Item Definitions<br/>CreatorPackage.TryConstruct()"]
    BulkSave["Bulk Save Mode<br/>Export to Disk"]
    
    CheckExport --> LoadExport
    LoadExport --> TypeCheck
    
    TypeCheck -->|"UTexture*"| Texture
    TypeCheck -->|"UMaterialInstance*"| Material
    TypeCheck -->|"UStaticMesh"| StaticMesh
    TypeCheck -->|"USkeletalMesh"| SkeletalMesh
    TypeCheck -->|"UAnimSequence/Montage"| Animation
    TypeCheck -->|"USoundWave"| Sound
    TypeCheck -->|"Various Item Defs"| ItemDef
    
    Material -->|"UserSettings.PreviewMaterials"| BulkSave
    StaticMesh -->|"UserSettings.PreviewStaticMeshes"| BulkSave
    SkeletalMesh -->|"UserSettings.PreviewSkeletalMeshes"| BulkSave
```

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:864-1216]()

### CheckExport Implementation Details

The `CheckExport` method performs type-based routing with the following logic:

1. **Load the export object** from the package at the given index
2. **Check bulk operation flags** (`EBulkType`) to determine save mode
3. **Route by export type** using pattern matching on the UObject class
4. **Apply user preferences** for auto-preview settings
5. **Return true** if export was handled (breaks loop), **false** to continue

Key export type checks:

- `UTexture2D`, `UTexture`, `UTextureCube`, `UVirtualTexture2D`, `UTextureLightProfile`, `UTextureRenderTarget2D`
  → Decode texture → `AddImage()` or save to disk
- `UMaterialInstance`, `UMaterialInstanceConstant`, `UMaterial`
  → Check `PreviewMaterials` setting → Open in Snooper or export
- `UStaticMesh`
  → Check `PreviewStaticMeshes` setting → Open in Snooper or export
- `USkeletalMesh`
  → Check `PreviewSkeletalMeshes` setting → Open in Snooper or export
- `UAnimSequence`, `UAnimMontage`, `UAnimComposite`
  → Check `PreviewAnimations` setting → Open in Snooper or export
- `USoundWave`
  → Decode audio → `SaveAndPlaySound()` or save to disk
- [140+ Item Definition types]
  → `CreatorPackage.TryConstructCreator()` → Generate icon

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:864-1216]()

## Bulk Operations

Bulk operations process entire folder trees with specialized extraction modes:

```mermaid
flowchart TD
    BulkFolder["BulkFolder(cancellationToken, folder, action)"]
    
    LoopAssets["foreach entry in folder.AssetsList.Assets"]
    ApplyAction["action(entry)"]
    Recursive["foreach f in folder.Folders<br/>BulkFolder(cancellationToken, f, action)"]
    
    ExtractFolder["ExtractFolder()<br/>action = Extract with updateUi"]
    SaveFolder["SaveFolder()<br/>action = Extract with EBulkType.Properties | Auto"]
    TextureFolder["TextureFolder()<br/>action = Extract with EBulkType.Textures | Auto"]
    ModelFolder["ModelFolder()<br/>action = Extract with EBulkType.Meshes | Auto"]
    AnimationFolder["AnimationFolder()<br/>action = Extract with EBulkType.Animations | Auto"]
    AudioFolder["AudioFolder()<br/>action = Extract with EBulkType.Audio | Auto"]
    ExportFolder["ExportFolder()<br/>Parallel.ForEach → ExportData()"]
    
    BulkFolder --> LoopAssets
    LoopAssets --> ApplyAction
    ApplyAction --> Recursive
    
    ExtractFolder -.-> BulkFolder
    SaveFolder -.-> BulkFolder
    TextureFolder -.-> BulkFolder
    ModelFolder -.-> BulkFolder
    AnimationFolder -.-> BulkFolder
    AudioFolder -.-> BulkFolder
    ExportFolder -.->|"Different impl"| LoopAssets
```

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:548-594]()

### Bulk Operation Modes

Each bulk operation is implemented as a wrapper around `BulkFolder` with a specific action lambda:

| Method | EBulkType Flags | Behavior |
|--------|----------------|----------|
| `ExtractFolder` | `None` | Extract with UI updates (slow, for preview) |
| `SaveFolder` | `Properties | Auto` | Save JSON properties, no UI updates |
| `TextureFolder` | `Textures | Auto` | Save only textures to disk |
| `ModelFolder` | `Meshes | Auto` | Save only 3D models to disk |
| `AnimationFolder` | `Animations | Auto` | Save only animations to disk |
| `AudioFolder` | `Audio | Auto` | Save only audio files to disk |
| `ExportFolder` | N/A | Uses `Parallel.ForEach` with `ExportData` |

The `EBulkType.Auto` flag signals to skip UI updates for performance, which is critical when processing hundreds or thousands of assets.

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:567-594](), [FModel/Enums.cs:101-112]()

## Update UI vs Auto Mode

The extraction pipeline supports two modes controlled by the `EBulkType` flags:

### Interactive Mode (updateUi = true)

When `bulk` does not have the `EBulkType.Auto` flag set:

1. **Tab updates occur** for each asset via `TabControl.SetDocumentText()` or `TabControl.AddImage()`
2. **UI refreshes** after each asset is processed
3. **Slower execution** but provides visual feedback
4. **Used for:** Single asset extraction, folder preview operations

### Batch Mode (updateUi = false)

When `bulk` has the `EBulkType.Auto` flag set:

1. **No tab updates** - `updateUi` parameter passed as `false`
2. **Direct file I/O** - assets saved directly to disk without UI interaction
3. **Much faster** - no UI marshalling overhead
4. **Used for:** Bulk save operations, texture extraction, model extraction

The mode determination occurs in the `Extract` method:

```csharp
var updateUi = !bulk.HasFlag(EBulkType.Auto);
var saveProperties = bulk.HasFlag(EBulkType.Properties);
var saveTextures = bulk.HasFlag(EBulkType.Textures);
var saveAudio = bulk.HasFlag(EBulkType.Audio);
```

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:604-607](), [FModel/Enums.cs:101-112]()

## Special Handlers

### Audio Processing Pipeline

Audio files follow a multi-step pipeline through various providers:

```mermaid
flowchart TD
    AudioEntry["Audio File Entry"]
    
    BankCheck{"Is Audio Bank?"}
    
    Wwise["bnk/pck<br/>WwiseReader<br/>WwiseProvider.ExtractBankSounds()"]
    FMod["bank<br/>FModReader<br/>FmodProvider.ExtractBankSounds()"]
    CriWare["acb/awb<br/>AcbReader/AwbReader<br/>CriWareProvider.ExtractCriWareSounds()"]
    
    RawAudio["Raw Audio Files<br/>wav/ogg/wem/flac/xvag/at9"]
    
    SaveAndPlay["SaveAndPlaySound(path, extension, data, saveAudio)"]
    
    VgmStream["VgmStream Decoding<br/>(if needed)"]
    AudioPlayer["AudioPlayerViewModel<br/>Play in UI"]
    DiskSave["Save to Disk<br/>UserSettings.AudioDirectory"]
    
    AudioEntry --> BankCheck
    
    BankCheck -->|"Yes"| Wwise
    BankCheck -->|"Yes"| FMod
    BankCheck -->|"Yes"| CriWare
    BankCheck -->|"No"| RawAudio
    
    Wwise --> SaveAndPlay
    FMod --> SaveAndPlay
    CriWare --> SaveAndPlay
    RawAudio --> SaveAndPlay
    
    SaveAndPlay --> VgmStream
    VgmStream --> AudioPlayer
    VgmStream --> DiskSave
```

Audio banks (Wwise, FMod, CriWare) are parsed to extract individual sound files, which are then processed through the same `SaveAndPlaySound` pipeline as raw audio files.

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:745-825](), [FModel/ViewModels/CUE4ParseViewModel.cs:1218-1271]()

### Icon Generation Pipeline

Item definitions trigger specialized icon generation through the Creator system:

```mermaid
flowchart TD
    ItemDef["Item Definition Export<br/>(140+ types)"]
    
    CheckCreator["CreatorPackage.TryConstructCreator(export)"]
    
    Found{"Creator Found?"}
    
    ParseInfo["creator.ParseForInfo()<br/>Extract metadata from UObject"]
    Draw["creator.Draw()<br/>Render to SKBitmap[]"]
    
    AddImages["Loop through bitmaps<br/>TabControl.AddImage()"]
    SaveImages["Save to disk<br/>UserSettings.IconDirectory"]
    
    ItemDef --> CheckCreator
    CheckCreator --> Found
    
    Found -->|"Yes"| ParseInfo
    Found -->|"No"| Skip["Skip (no creator)"]
    
    ParseInfo --> Draw
    Draw --> AddImages
    
    AddImages -->|"saveTextures"| SaveImages
```

The Creator system supports game-specific icon generation for Fortnite (140+ types) and MultiVersus items. Each creator type inherits from `UCreator` and implements `ParseForInfo()` and `Draw()` methods.

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:1133-1171]()

### 3D Model Loading

3D models are loaded into the Snooper viewer with dependency resolution:

```mermaid
flowchart TD
    MeshExport["UStaticMesh or USkeletalMesh"]
    
    CheckPreview{"UserSettings<br/>Preview Setting?"}
    CheckBulk{"Is Bulk<br/>Operation?"}
    
    TryLoad["SnooperViewer.TryLoadExport(export)"]
    
    ResolveTextures["Load textures from materials"]
    ResolveSkeleton["Load skeleton (skeletal mesh)"]
    ResolveAnimations["Load animations (skeletal mesh)"]
    ResolveSockets["Load sockets"]
    
    AddToScene["Renderer.AddModel()"]
    ShowWindow["Snooper.IsVisible = true"]
    
    ExportToDisk["Export to .gltf/.psk"]
    
    MeshExport --> CheckPreview
    CheckPreview -->|"No"| CheckBulk
    CheckPreview -->|"Yes"| TryLoad
    
    CheckBulk -->|"Yes"| ExportToDisk
    CheckBulk -->|"No"| TryLoad
    
    TryLoad --> ResolveTextures
    TryLoad --> ResolveSkeleton
    TryLoad --> ResolveAnimations
    TryLoad --> ResolveSockets
    
    ResolveTextures --> AddToScene
    ResolveSkeleton --> AddToScene
    ResolveAnimations --> AddToScene
    ResolveSockets --> AddToScene
    
    AddToScene --> ShowWindow
```

The Snooper viewer automatically resolves dependencies (materials, textures, skeletons, animations) when loading 3D models. If preview is disabled or bulk mode is active, models are exported to disk instead.

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:976-1069]()

## Error Handling and Cancellation

The extraction pipeline implements robust error handling and cancellation support:

### Cancellation Token Flow

All extraction operations accept a `CancellationToken` that propagates through the call stack:

1. **User requests cancellation** (Escape key) → `ApplicationViewModel.Status.SetStatus(EStatusKind.Stopping)`
2. **ThreadWorkerViewModel.Cancel()** → Sets cancellation token
3. **Operations check token** via `cancellationToken.ThrowIfCancellationRequested()`
4. **Cleanup occurs** and operation terminates gracefully

Key cancellation points:
- Between each asset in `ExtractSelected` loop
- Between each export in `CheckExport` loop
- Between each folder in `BulkFolder` recursion
- During provider operations (package loading, parsing)

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:541-545](), [FModel/MainWindow.xaml.cs:103-107](), [FModel/Enums.cs:32]()

### Exception Handling

The `BulkFolder` method wraps individual asset processing in try-catch blocks to prevent one failed asset from stopping the entire operation:

```csharp
foreach (var entry in folder.AssetsList.Assets)
{
    try
    {
        action(entry);
    }
    catch
    {
        // ignore - continue processing other assets
    }
}
```

This ensures bulk operations continue even when individual assets fail to parse or extract.

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:548-565]()

## Performance Optimizations

### Parallel Processing

The `ExportFolder` method uses `Parallel.ForEach` for maximum throughput when exporting raw asset data:

```csharp
Parallel.ForEach(folder.AssetsList.Assets, entry =>
{
    cancellationToken.ThrowIfCancellationRequested();
    ExportData(entry, false);
});
```

This parallelization is safe because:
- No UI updates occur
- Each asset writes to a unique file path
- The operation is read-only on the provider

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:567-576]()

### Tab Management

The `HasNoTabs` property controls whether to create new tabs or reuse the selected tab:

- **Single extraction**: Creates new tabs for each asset (`addNewTab = false`, uses `TabControl.HasNoTabs`)
- **Bulk extraction**: Reuses tabs to avoid creating thousands of tab objects

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:596-601]()

### Lazy Providers

Audio providers (`WwiseProvider`, `FmodProvider`, `CriWareProvider`) are lazily initialized only when first accessed:

```csharp
private Lazy<WwiseProvider> _wwiseProviderLazy;
public WwiseProvider WwiseProvider => _wwiseProviderLazy.Value;
```

This defers the expensive initialization of audio libraries until actually needed, improving startup time.

**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:157-162](), [FModel/ViewModels/CUE4ParseViewModel.cs:295-297]()

---

# Page: Game Directory Management

# Game Directory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/App.xaml.cs](FModel/App.xaml.cs)
- [FModel/Framework/CacheManager.cs](FModel/Framework/CacheManager.cs)
- [FModel/Framework/FStatus.cs](FModel/Framework/FStatus.cs)
- [FModel/Helper.cs](FModel/Helper.cs)
- [FModel/Settings/CustomDirectory.cs](FModel/Settings/CustomDirectory.cs)
- [FModel/Settings/DirectorySettings.cs](FModel/Settings/DirectorySettings.cs)
- [FModel/ViewModels/ApiEndpoints/ValorantApiEndpoint.cs](FModel/ViewModels/ApiEndpoints/ValorantApiEndpoint.cs)
- [FModel/ViewModels/AssetsFolderViewModel.cs](FModel/ViewModels/AssetsFolderViewModel.cs)
- [FModel/ViewModels/Commands/LoadCommand.cs](FModel/ViewModels/Commands/LoadCommand.cs)
- [FModel/ViewModels/GameDirectoryViewModel.cs](FModel/ViewModels/GameDirectoryViewModel.cs)
- [FModel/ViewModels/GameSelectorViewModel.cs](FModel/ViewModels/GameSelectorViewModel.cs)
- [FModel/ViewModels/SettingsViewModel.cs](FModel/ViewModels/SettingsViewModel.cs)
- [FModel/Views/DirectorySelector.xaml](FModel/Views/DirectorySelector.xaml)
- [FModel/Views/DirectorySelector.xaml.cs](FModel/Views/DirectorySelector.xaml.cs)
- [FModel/Views/Resources/Controls/DropOverlay.xaml](FModel/Views/Resources/Controls/DropOverlay.xaml)
- [FModel/Views/Resources/Controls/DropOverlay.xaml.cs](FModel/Views/Resources/Controls/DropOverlay.xaml.cs)

</details>



## Purpose and Scope

The Game Directory Management system is responsible for automatically detecting game installations across multiple game launchers and managing user-configured directories. This system serves as the foundation for asset discovery by locating game archive files (`.pak`, `.utoc`, `.ucas`) that contain the assets to be parsed. The system handles both automatic detection from popular game launchers (Epic Games, Steam, Riot Games, etc.) and manual directory configuration for unsupported games, including UE version detection from executables [FModel/ViewModels/GameSelectorViewModel.cs:83-147]().

For information about how detected directories are used for asset loading, see [CUE4Parse Integration](3.1). For details about the UI components that interact with this system, see [Main Window & Layout](4.1).

## Architecture Overview

The Game Directory Management system is centered around the `GameSelectorViewModel` class, which orchestrates game detection, directory management, and user interactions through the `DirectorySelector` UI [FModel/ViewModels/GameSelectorViewModel.cs:21-47]().

**System Architecture**

```mermaid
graph TB
    GameSelector["GameSelectorViewModel"] --> DetectionSys["Game Detection System"]
    GameSelector --> DirMgmt["Directory Management"]
    GameSelector --> UILayer["Directory Selector UI"]
    
    DetectionSys --> EpicDetect["GetUnrealEngineGame()"]
    DetectionSys --> SteamDetect["GetSteamGame()"] 
    DetectionSys --> RiotDetect["GetRiotGame()"]
    DetectionSys --> RockstarDetect["GetRockstarGamesGame()"]
    DetectionSys --> LevelInfDetect["GetLevelInfiniteGame()"]
    
    DirMgmt --> DirSettings["DirectorySettings"]
    DirMgmt --> CustomDirs["CustomDirectory"]
    DirMgmt --> UserSettings["UserSettings.PerDirectory"]
    
    UILayer --> DirectorySelectorXAML["DirectorySelector.xaml"]
    UILayer --> GameSelectorVM["GameSelectorViewModel"]
    
    EpicDetect --> LauncherInstalled["LauncherInstalled.dat"]
    SteamDetect --> SteamRegistry["Steam Registry"]
    SteamDetect --> LibraryFolders["libraryfolders.vdf"]
    RiotDetect --> RiotClientInstalls["RiotClientInstalls.json"]
    RockstarDetect --> WindowsRegistry["Windows Registry"]
    LevelInfDetect --> WindowsRegistry
```

**Sources:** [FModel/ViewModels/GameSelectorViewModel.cs:19-65](), [FModel/Views/DirectorySelector.xaml:1-12](), [FModel/Settings/CustomDirectory.cs:6-51](), [FModel/ViewModels/GameSelectorViewModel.cs:115-188]()

## Game Detection Mechanisms

The system implements multiple detection strategies to locate game installations across different launchers and distribution platforms.

**Game Detection Flow**

```mermaid
flowchart TD
    Start["EnumerateDetectedGames()"] --> EpicCheck["GetUnrealEngineGame()"]
    Start --> SteamCheck["GetSteamGame()"]
    Start --> RiotCheck["GetRiotGame()"]
    Start --> RockstarCheck["GetRockstarGamesGame()"]
    Start --> LevelInfCheck["GetLevelInfiniteGame()"]
    
    EpicCheck --> LauncherDat["Read LauncherInstalled.dat"]
    LauncherDat --> EpicValidate["Validate Installation Path"]
    EpicValidate --> EpicResult["DirectorySettings Object"]
    
    SteamCheck --> SteamDetectionClass["SteamDetection.GetSteamGameById()"]
    SteamDetectionClass --> SteamLibs["GetSteamLibs()"]
    SteamLibs --> ACFFiles["Parse .acf Manifest Files"]
    ACFFiles --> SteamResult["DirectorySettings Object"]
    
    RiotCheck --> RiotJSON["Read RiotClientInstalls.json"]
    RiotJSON --> RiotValidate["Validate Game Directory"]
    RiotValidate --> RiotResult["DirectorySettings Object"]
    
    RockstarCheck --> RegistryRead["Read Windows Registry"]
    RegistryRead --> RockstarValidate["Validate Install Location"]
    RockstarValidate --> RockstarResult["DirectorySettings Object"]
    
    LevelInfCheck --> UserRegistry["Read User Registry"]
    UserRegistry --> LevelInfValidate["Validate Game Path"]
    LevelInfValidate --> LevelInfResult["DirectorySettings Object"]
    
    EpicResult --> Collect["Collect All Results"]
    SteamResult --> Collect
    RiotResult --> Collect
    RockstarResult --> Collect
    LevelInfResult --> Collect
    
    Collect --> DetectedGames["ObservableCollection&lt;DirectorySettings&gt;"]
```

**Sources:** [FModel/ViewModels/GameSelectorViewModel.cs:51-67](), [FModel/ViewModels/GameSelectorViewModel.cs:115-188](), [FModel/ViewModels/GameSelectorViewModel.cs:278-362]()

### UE Version Detection
When a directory is manually added or dragged into the application, FModel attempts to automatically determine the Unreal Engine version by inspecting executable files [FModel/ViewModels/GameSelectorViewModel.cs:83-104]().

*   **EXE Version Check**: The `TryGetUeVersionFromExe` function reads `FileVersionInfo.GetVersionInfo(exePath)` and maps the `FileMajorPart` and `FileMinorPart` to the internal `EGame` enum [FModel/ViewModels/GameSelectorViewModel.cs:149-161]().
*   **Search Locations**: It looks for executables in the selected directory, `Binaries\Win64`, and checks for `CrashReportClient.exe` in the `Engine` folder [FModel/ViewModels/GameSelectorViewModel.cs:108-142]().
*   **Paks Discovery**: If the selected directory does not end in "Paks", it recursively searches for a "Paks" folder to use as the target directory [FModel/ViewModels/GameSelectorViewModel.cs:86-95]().

**Sources:** [FModel/ViewModels/GameSelectorViewModel.cs:83-161]()

## Directory Management Operations

The `GameSelectorViewModel` provides operations for managing both detected and manually added game directories.

### Core Directory Operations

**Directory Addition and Removal**

```mermaid
graph LR
    AddUndetected["AddUndetectedDir()"] --> TryDetect["TryDetectUeVersion()"]
    TryDetect --> CreateSettings["DirectorySettings.Default()"]
    CreateSettings --> UpdateUserSettings["UserSettings.PerDirectory[path] = setting"]
    UpdateUserSettings --> AddToCollection["_detectedDirectories.Add()"]
    AddToCollection --> UpdateSelection["SelectedDirectory = new item"]
    
    DeleteSelected["DeleteSelectedGame()"] --> RemoveFromSettings["UserSettings.PerDirectory.Remove()"]
    RemoveFromSettings --> RemoveFromCollection["_detectedDirectories.Remove()"]
    RemoveFromCollection --> SelectLast["SelectedDirectory = FirstOrDefault()"]
```

The system maintains directories in two collections:
- **DetectedDirectories**: Automatically discovered game installations [FModel/ViewModels/GameSelectorViewModel.cs:46-51]().
- **Manual Directories**: User-added custom directories identified by `IsManual = true` [FModel/ViewModels/GameSelectorViewModel.cs:52-55]().

**Sources:** [FModel/ViewModels/GameSelectorViewModel.cs:69-81](), [FModel/ViewModels/GameSelectorViewModel.cs:46-65](), [FModel/Settings/DirectorySettings.cs:47-53]()

### Directory Settings Structure

The `DirectorySettings` class encapsulates all configuration for a game directory [FModel/Settings/DirectorySettings.cs:10-31]():

- **Game Identification**: `GameName`, `GameDirectory`, `UeVersion` [FModel/Settings/DirectorySettings.cs:33-59]().
- **Encryption**: AES keys (`AesResponse`) for encrypted archives [FModel/Settings/DirectorySettings.cs:89-94]().
- **Audio/Scripting**: `CriwareDecryptionKey` and `UnluacOpCodeMap` [FModel/Settings/DirectorySettings.cs:103-115]().
- **Navigation**: Custom directory shortcuts via `IList<CustomDirectory>` [FModel/Settings/CustomDirectory.cs:8-51]().

**Sources:** [FModel/Settings/DirectorySettings.cs:10-115](), [FModel/Settings/CustomDirectory.cs:8-51]()

## Multi-Launcher Support Implementation

### Epic Games Launcher Detection

The Epic Games detection reads the `LauncherInstalled.dat` file to locate installed games:

```mermaid
graph TB
    GetUnrealEngine["GetUnrealEngineGame()"] --> SearchDrives["GetDriveLauncherInstalls()"]
    SearchDrives --> FindLauncher["Find LauncherInstalled.dat<br/>in ProgramData\\Epic\\UnrealEngineLauncher\\"]
    FindLauncher --> ParseJSON["JsonConvert.DeserializeObject&lt;LauncherInstalled&gt;()"]
    ParseJSON --> IterateInstalls["Iterate InstallationList[]"]
    IterateInstalls --> CheckAppName["Match Installation.AppName"]
    CheckAppName --> BuildPath["gameDir = InstallLocation + pakDirectory"]
    BuildPath --> ValidateDir["Directory.Exists(gameDir)"]
    ValidateDir --> CreateDirectorySettings["DirectorySettings.Default()"]
```

The `LauncherInstalled` class structure (lines 228-238):
- `InstallationList[]`: Array of `Installation` objects.
  - `InstallLocation`: Base path to game installation.
  - `AppName`: Internal game identifier (e.g., "Fortnite", "Catnip").

**Sources:** [FModel/ViewModels/GameSelectorViewModel.cs:115-132](), [FModel/ViewModels/GameSelectorViewModel.cs:213-225](), [FModel/ViewModels/GameSelectorViewModel.cs:228-238]()

### Steam Detection

Steam detection uses a comprehensive approach involving registry lookup and manifest parsing through the `SteamDetection` nested class [FModel/ViewModels/GameSelectorViewModel.cs:278-362]():

1.  **Registry Lookup**: Finds the Steam installation path via `HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Valve\Steam` [FModel/ViewModels/GameSelectorViewModel.cs:310-315]().
2.  **Library Enumeration**: Parses `libraryfolders.vdf` to find all Steam library locations on the system [FModel/ViewModels/GameSelectorViewModel.cs:321-337]().
3.  **Manifest Parsing**: Iterates through `.acf` files in `steamapps` folders to match the specific `appid` [FModel/ViewModels/GameSelectorViewModel.cs:342-361]().

**Sources:** [FModel/ViewModels/GameSelectorViewModel.cs:154-164](), [FModel/ViewModels/GameSelectorViewModel.cs:278-362]()

### Riot Games Detection

Riot Games detection reads the `RiotClientInstalls.json` configuration [FModel/ViewModels/GameSelectorViewModel.cs:135-152]():

- It looks for the JSON in `ProgramData\Riot Games\Metadata\riot.installs.software\riot.installs.software.json` (via `GetDriveLauncherInstalls`) [FModel/ViewModels/GameSelectorViewModel.cs:137-138]().
- It parses the `AssociatedClient` dictionary to find installation paths containing the target game name [FModel/ViewModels/GameSelectorViewModel.cs:141-147]().

**Sources:** [FModel/ViewModels/GameSelectorViewModel.cs:135-152](), [FModel/ViewModels/GameSelectorViewModel.cs:240-253]()

## Configuration and Persistence

Game directory configurations are persisted through the `UserSettings.PerDirectory` dictionary, which maps directory paths to `DirectorySettings` objects [FModel/ViewModels/GameSelectorViewModel.cs:78-79]().

### Custom Directory Shortcuts
FModel provides predefined shortcuts for specific games to help users navigate complex package structures [FModel/Settings/CustomDirectory.cs:8-51]().

| Game | Example Shortcuts |
| :--- | :--- |
| **Fortnite** | Cosmetics, Emotes [AUDIO], Music Packs [AUDIO], Weapons, Strings |
| **VALORANT** | Audio, Characters, Gun Buddies, Cards and Sprays |
| **Dead by Daylight** | Characters V1/V2, Meshes, Textures, Icons, Audio |

**Sources:** [FModel/Settings/CustomDirectory.cs:8-51](), [FModel/Settings/DirectorySettings.cs:82-87]()

---

# Page: AES Key Management

# AES Key Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/ViewModels/AesManagerViewModel.cs](FModel/ViewModels/AesManagerViewModel.cs)
- [FModel/ViewModels/ApiEndpoints/DynamicApiEndpoint.cs](FModel/ViewModels/ApiEndpoints/DynamicApiEndpoint.cs)
- [FModel/ViewModels/ApiEndpoints/FModelApiEndpoint.cs](FModel/ViewModels/ApiEndpoints/FModelApiEndpoint.cs)
- [FModel/ViewModels/ApiEndpoints/Models/AesResponse.cs](FModel/ViewModels/ApiEndpoints/Models/AesResponse.cs)
- [FModel/ViewModels/ApiEndpoints/Models/MappingsResponse.cs](FModel/ViewModels/ApiEndpoints/Models/MappingsResponse.cs)
- [FModel/ViewModels/Commands/AddEditDirectoryCommand.cs](FModel/ViewModels/Commands/AddEditDirectoryCommand.cs)
- [FModel/ViewModels/CustomDirectoriesViewModel.cs](FModel/ViewModels/CustomDirectoriesViewModel.cs)
- [FModel/ViewModels/UpdateViewModel.cs](FModel/ViewModels/UpdateViewModel.cs)
- [FModel/Views/AesManager.xaml](FModel/Views/AesManager.xaml)
- [FModel/Views/CustomDir.xaml.cs](FModel/Views/CustomDir.xaml.cs)
- [FModel/Views/Resources/Controls/EndpointEditor.xaml](FModel/Views/Resources/Controls/EndpointEditor.xaml)
- [FModel/Views/Resources/Controls/EndpointEditor.xaml.cs](FModel/Views/Resources/Controls/EndpointEditor.xaml.cs)

</details>



## Purpose and Scope

This document describes FModel's AES (Advanced Encryption Standard) key management system. This subsystem handles the discovery, storage, retrieval, and application of encryption keys required to decrypt Unreal Engine game archives (`.pak`, `.utoc`, `.ucas`). The system supports manual entry via a management UI, dynamic fetching from remote JSON APIs using JSONPath expressions, and persistent per-game configuration.

---

## System Overview

AES keys are essential for decrypting encrypted archives in Unreal Engine. FModel implements a multi-layered key management system that:

1.  **Persistent Storage**: Stores keys in `UserSettings.CurrentDir.AesKeys` [FModel/ViewModels/AesManagerViewModel.cs:37]().
2.  **Dynamic Fetching**: Uses `DynamicApiEndpoint` to fetch keys from user-defined URLs [FModel/ViewModels/ApiEndpoints/DynamicApiEndpoint.cs:17-40]().
3.  **UI Management**: Provides an `AesManager` view for manual key entry and status tracking [FModel/Views/AesManager.xaml:1-83]().
4.  **Integration**: Submits keys to the `AbstractVfsFileProvider` for archive mounting.

**Sources:** [FModel/ViewModels/AesManagerViewModel.cs:1-118](), [FModel/ViewModels/ApiEndpoints/DynamicApiEndpoint.cs:1-76](), [FModel/Views/AesManager.xaml:1-83]()

---

## AES Key Management Architecture

The following diagram associates the logical key management functions with specific classes and methods in the codebase.

### Entity Space Mapping

```mermaid
graph TB
    subgraph "Data Structures"
        AesResponse["AesResponse (Models)"]
        DynamicKey["DynamicKey (Models)"]
        FileItem["FileItem (Models)"]
    end
    
    subgraph "Logic & API"
        AesManagerVM["AesManagerViewModel"]
        DynamicApi["DynamicApiEndpoint"]
        EndpointSettings["EndpointSettings (Settings)"]
    end
    
    subgraph "User Interface"
        AesManagerView["AesManager.xaml"]
        EndpointEditor["EndpointEditor.xaml"]
    end

    AesManagerVM -- "initializes list" --> FileItem
    AesManagerVM -- "stores" --> AesResponse
    AesResponse -- "contains" --> DynamicKey
    
    DynamicApi -- "returns" --> AesResponse
    EndpointEditor -- "edits" --> EndpointSettings
    EndpointSettings -- "configures" --> DynamicApi
    
    AesManagerView -- "binds to" --> AesManagerVM
```

**Sources:** [FModel/ViewModels/AesManagerViewModel.cs:14-25](), [FModel/ViewModels/ApiEndpoints/Models/AesResponse.cs:9-33](), [FModel/ViewModels/ApiEndpoints/DynamicApiEndpoint.cs:17-40](), [FModel/Views/Resources/Controls/EndpointEditor.xaml.cs:13-19]()

---

## Dynamic Key Fetching

FModel supports fetching AES keys from any JSON API. This is managed by the `DynamicApiEndpoint` class, which uses `Newtonsoft.Json` and `SelectTokens` (JSONPath) to extract keys from remote responses.

### Dynamic Extraction Logic
The `GetAesKeysAsync` method expects a JSONPath that can resolve up to two elements:
1.  **Main Key**: The primary encryption key for the game.
2.  **Dynamic Keys**: An array of objects containing `guid` and `key` fields.

```mermaid
sequenceDiagram
    participant VM as AesManagerViewModel
    participant DAPI as DynamicApiEndpoint
    participant Client as RestClient
    participant JSON as JToken (Newtonsoft)

    VM->>DAPI: GetAesKeysAsync(url, path)
    DAPI->>Client: ExecuteAsync(request)
    Client-->>DAPI: JSON Content
    DAPI->>JSON: Parse(content)
    DAPI->>JSON: SelectTokens(path)
    Note over DAPI: Index 0 = MainKey<br/>Index 1 = DynamicKeys Array
    DAPI-->>VM: AesResponse object
```

**Sources:** [FModel/ViewModels/ApiEndpoints/DynamicApiEndpoint.cs:17-40](), [FModel/Views/Resources/Controls/EndpointEditor.xaml.cs:33-42]()

---

## Key Storage and UI Management

The `AesManagerViewModel` acts as the bridge between the UI and the persistent settings. It tracks changes to keys and ensures they are formatted correctly (e.g., adding "0x" prefixes).

### Key Synchronization Flow

| Function | Role |
| :--- | :--- |
| `InitAes()` | Loads keys from `UserSettings` and populates the `AesKeys` collection for the UI [FModel/ViewModels/AesManagerViewModel.cs:33-43](). |
| `EnumerateAesKeys()` | Iterates through `DirectoryFiles` to identify which archives require keys [FModel/ViewModels/AesManagerViewModel.cs:96-116](). |
| `AesKeysOnItemPropertyChanged()` | Event handler that updates the `AesResponse` object whenever a user edits a key in the UI [FModel/ViewModels/AesManagerViewModel.cs:45-88](). |
| `Helper.FixKey()` | Sanitizes input strings to ensure they are valid 64-character hex strings [FModel/ViewModels/AesManagerViewModel.cs:50](). |

### Manual Management UI
The `AesManager.xaml` view provides a `GroupBox` containing an `ItemsControl` that binds to `AesKeysView`. This allows users to see a list of all detected `.pak` files and their associated GUIDs, providing a text box for manual key entry [FModel/Views/AesManager.xaml:41-59]().

**Sources:** [FModel/ViewModels/AesManagerViewModel.cs:33-116](), [FModel/Views/AesManager.xaml:30-61]()

---

## Endpoint Configuration & Validation

Users can configure custom API endpoints via the `EndpointEditor`. This tool allows for testing JSONPath expressions against live API responses.

### Validation Workflow

1.  **Instructional Context**: The editor provides specific instructions for AES vs. Mapping endpoints [FModel/Views/Resources/Controls/EndpointEditor.xaml.cs:33-42]().
2.  **Live Testing**: The `OnSend` method fetches the raw JSON body [FModel/Views/Resources/Controls/EndpointEditor.xaml.cs:59-70]().
3.  **Expression Testing**: The `OnTest` method applies the JSONPath expression to the body and displays the resulting `AesResponse` in the `TargetResponse` editor [FModel/Views/Resources/Controls/EndpointEditor.xaml.cs:71-81]().
4.  **Persistence**: The `EndpointSettings.IsValid` flag is set only if the test succeeds [FModel/Views/Resources/Controls/EndpointEditor.xaml.cs:75-76]().

```mermaid
graph LR
    subgraph "EndpointEditor (View)"
        UI_URL["URL TextBox"]
        UI_Path["Expression TextBox"]
        Btn_Send["Send Button"]
        Btn_Test["Test Button"]
    end

    subgraph "Validation Logic"
        GetBody["DynamicApi.GetRequestBody"]
        TryVal["endpoint.TryValidate"]
        FixKey["Helper.FixKey"]
    end

    UI_URL --> GetBody
    UI_Path --> TryVal
    Btn_Send --> GetBody
    Btn_Test --> TryVal
    TryVal --> FixKey
```

**Sources:** [FModel/Views/Resources/Controls/EndpointEditor.xaml.cs:59-81](), [FModel/Views/Resources/Controls/EndpointEditor.xaml:42-77]()

---

## Data Structures

### AesResponse
The primary container for keys returned by an API or stored in settings.
- `MainKey`: A string representing the primary 256-bit AES key [FModel/ViewModels/ApiEndpoints/Models/AesResponse.cs:12]().
- `DynamicKeys`: A list of `DynamicKey` objects for specific archive GUIDs [FModel/ViewModels/ApiEndpoints/Models/AesResponse.cs:13]().
- `IsValid`: Returns true if the main key is 66 characters (0x + 64 hex) or dynamic keys exist [FModel/ViewModels/ApiEndpoints/Models/AesResponse.cs:22]().

### DynamicKey
- `Guid`: The 32-character string representation of the archive GUID [FModel/ViewModels/ApiEndpoints/Models/AesResponse.cs:29]().
- `Key`: The specific AES key for that GUID [FModel/ViewModels/ApiEndpoints/Models/AesResponse.cs:30]().

**Sources:** [FModel/ViewModels/ApiEndpoints/Models/AesResponse.cs:9-33]()

---

# Page: User Interface System

# User Interface System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/MainWindow.xaml](FModel/MainWindow.xaml)
- [FModel/MainWindow.xaml.cs](FModel/MainWindow.xaml.cs)
- [FModel/ViewModels/ApplicationViewModel.cs](FModel/ViewModels/ApplicationViewModel.cs)
- [FModel/Views/Resources/Resources.xaml](FModel/Views/Resources/Resources.xaml)
- [FModel/Views/SettingsView.xaml.cs](FModel/Views/SettingsView.xaml.cs)

</details>



This page documents the WPF-based user interface system in FModel, covering the MVVM architecture, AdonisUI integration, tab management, and UI resource organization. The UI system provides the primary interface for asset exploration, content display, and user interaction with the CUE4Parse engine.

For information about the main window layout and menu system, see [Main Window & Layout](#4.1). For details about the tabbed content display system, see [Tab System & Content Display](#4.2). For command handling, see [Commands & User Actions](#4.3). For search and navigation functionality, see [Search & Navigation](#4.4). For styling and resources, see [UI Resources & Styling](#4.5).

## Core UI Architecture

The user interface system follows the MVVM pattern, utilizing `ApplicationViewModel` as the central data context for the `MainWindow`. The UI is built on top of the **AdonisUI** framework, providing a modern dark/light theme and specialized window controls like `AdonisWindow`.

```mermaid
graph TB
    subgraph "UI Layer (Views)"
        MW["MainWindow.xaml<br/>(AdonisWindow)"]
        SV["SettingsView.xaml<br/>(Configuration UI)"]
        Resources["Resources.xaml<br/>(Styles & Templates)"]
    end
    
    subgraph "Logic Layer (ViewModels)"
        AVM["ApplicationViewModel<br/>(Root Context)"]
        C4PVM["CUE4ParseViewModel<br/>(Asset Logic)"]
        TCVM["TabControlViewModel<br/>(Tab Management)"]
        TWVM["ThreadWorkerViewModel<br/>(Async Tasks)"]
    end
    
    subgraph "External Frameworks"
        Adonis["AdonisUI<br/>(Theming/Controls)"]
        Avalon["AvalonEdit<br/>(Text Rendering)"]
    end
    
    MW --> AVM
    AVM --> C4PVM
    AVM --> TCVM
    AVM --> TWVM
    MW --> Adonis
    MW --> Resources
    TCVM --> Avalon
```

**Sources:** [FModel/MainWindow.xaml:1-16](), [FModel/MainWindow.xaml.cs:53-54](), [FModel/ViewModels/ApplicationViewModel.cs:88-91](), [FModel/Views/Resources/Resources.xaml:12-15]()

## Main Window Structure

The `MainWindow` is the primary container, partitioned into a navigation area (left) and a content area (right). It handles global keyboard shortcuts and manages the synchronization between the folder tree and the file list.

*   **Top Menu:** Provides access to directory settings, AES keys, and application-wide tools.
*   **Left Navigation:** Contains the `AssetsExplorer` (Tree view) and `AssetsListName` (List view) for folder/file navigation.
*   **Right Content:** Host for the tabbed interface where assets are displayed.
*   **Bottom Status Bar:** Displays operation progress and archive counts via the `FStatus` model.

**Sources:** [FModel/MainWindow.xaml:59-120](), [FModel/MainWindow.xaml.cs:56-59](), [FModel/ViewModels/ApplicationViewModel.cs:114-126]()

## Command & Interaction System

FModel uses a robust command pattern to decouple UI actions from business logic. The `ApplicationViewModel` exposes several specialized commands that handle everything from context menus to tab operations.

| Command Class | Responsibility |
| :--- | :--- |
| `MenuCommand` | Handles top-level menu items like "Directory Selector" or "Settings". |
| `RightClickMenuCommand` | Manages context actions for assets (Extract, Copy Path, etc.). |
| `CopyCommand` | Handles clipboard operations for text and metadata. |
| `TabCommand` | Manages tab lifecycle actions (Close, Close Others). |

**Sources:** [FModel/ViewModels/ApplicationViewModel.cs:75-80](), [FModel/ViewModels/Commands/MenuCommand.cs:24-89](), [FModel/MainWindow.xaml:61-97]()

## UI Resources and Styling

Styling is centralized in `Resources.xaml`, which defines the visual language of FModel. This includes vector geometry for icons, custom control templates, and data converters.

### Visual Components
*   **Icons:** Vector-based `Geometry` resources for consistent scaling (e.g., `SearchIcon`, `DirectoryIcon`).
*   **Separators:** Custom styled separators with text tags (e.g., `CustomSeparator`).
*   **Converters:** Bridging code logic to XAML properties (e.g., `StatusToTaskbarStateConverter`).

**Sources:** [FModel/Views/Resources/Resources.xaml:19-72](), [FModel/Views/Resources/Resources.xaml:52-84](), [FModel/MainWindow.xaml:17-26]()

## Text and Asset Rendering

For text-based assets (JSON, Lua, Properties), FModel integrates **AvalonEdit**. This provides syntax highlighting and folding strategies. For visual assets, FModel utilizes custom views for textures and a specialized 3D viewer (Snooper).

```mermaid
graph LR
    subgraph "Asset Display Logic"
        Asset["Asset Entry"] --> TypeCheck{"Asset Type?"}
        TypeCheck -->|Text/JSON| AE["AvalonEditor<br/>(Syntax Highlighting)"]
        TypeCheck -->|Texture| IV["ImagePopout<br/>(Bitmap Rendering)"]
        TypeCheck -->|3D Model| SN["Snooper<br/>(OpenTK/OpenGL)"]
    end
```

**Sources:** [FModel/MainWindow.xaml.cs:159-162](), [FModel/Views/Resources/Controls/AvalonEditor.xaml.cs:20-40](), [FModel/ViewModels/Commands/MenuCommand.cs:30-32]()

## Threading and UI Responsiveness

To keep the UI responsive during heavy archive operations, FModel uses the `ThreadWorkerViewModel`. This system manages background tasks, provides cancellation tokens via the `Escape` key, and updates the `MainWindow` taskbar progress state.

**Sources:** [FModel/MainWindow.xaml.cs:148-152](), [FModel/ViewModels/ThreadWorkerViewModel.cs:53-70](), [FModel/MainWindow.xaml:17-26]()

---

# Page: Main Window & Layout

# Main Window & Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/MainWindow.xaml](FModel/MainWindow.xaml)
- [FModel/MainWindow.xaml.cs](FModel/MainWindow.xaml.cs)
- [FModel/Views/Resources/Controls/Breadcrumb.xaml](FModel/Views/Resources/Controls/Breadcrumb.xaml)
- [FModel/Views/Resources/Controls/Breadcrumb.xaml.cs](FModel/Views/Resources/Controls/Breadcrumb.xaml.cs)
- [FModel/Views/Resources/Resources.xaml](FModel/Views/Resources/Resources.xaml)

</details>



The `MainWindow` class ([FModel/MainWindow.xaml.cs:22]()) serves as FModel's primary application container, implemented as an `AdonisUI.Controls.AdonisWindow` ([FModel/MainWindow.xaml:1]()). The window follows the MVVM pattern with `ApplicationViewModel` as its `DataContext` ([FModel/MainWindow.xaml.cs:53]()) and coordinates all major UI subsystems including asset browsing, content display, and background operations.

The window maintains a static reference `YesWeCats` ([FModel/MainWindow.xaml.cs:24]()) for global access and integrates with three core service providers:
- `ApplicationService.ThreadWorkerView` - Asynchronous operation coordination ([FModel/MainWindow.xaml.cs:25]())
- `ApplicationService.ApplicationView` - Primary ViewModel access ([FModel/MainWindow.xaml.cs:26]())
- `DiscordService.DiscordHandler` - Discord Rich Presence integration ([FModel/MainWindow.xaml.cs:27]())

For the 3D viewer window, see [5.1](). For tab-based content display, see [4.2]().

## Grid Layout Structure

The window uses a four-row Grid layout ([FModel/MainWindow.xaml:46-51]()):

| Row | Height | Content | Purpose |
|-----|--------|---------|---------|
| 0 | Auto | `Menu` | Top menu bar |
| 1 | 8 | Separator | Visual spacing |
| 2 | * (Fill) | `RootGrid` | Main content area |
| 3 | Auto | Status bar | Operation status display |

The main content area (`RootGrid` at Grid.Row=2) uses a three-column layout ([FModel/MainWindow.xaml:193-198]()):

| Column | Width | Content | Description |
|--------|-------|---------|-------------|
| 0 | Auto (MinWidth=400) | `GroupBox` with `LeftTabControl` | Navigation and archive selection |
| 1 | Auto | `GridSplitter` | Resizable divider |
| 2 | * (Fill) | Asset content tabs | Display area managed by `TabControlViewModel` |

### Layout Architecture Diagram

```mermaid
graph TB
    MainWindow["MainWindow (AdonisWindow)"]
    OuterGrid["Outer Grid (4 rows)"]
    
    Menu["Menu (Grid.Row=0)"]
    Spacer["Spacer (Grid.Row=1)"]
    RootGrid["RootGrid (Grid.Row=2, 3 columns)"]
    StatusBar["Status Bar (Grid.Row=3)"]
    
    LeftGroupBox["GroupBox (Column=0, MinWidth=400)"]
    GridSplitter["GridSplitter (Column=1)"]
    RightContent["Content Area (Column=2)"]
    
    LeftTabControl["LeftTabControl (TabControl)"]
    ArchivesTab["Archives Tab (TabItem)"]
    FoldersTab["Folders Tab (TabItem)"]
    
    MainWindow --> OuterGrid
    OuterGrid --> Menu
    OuterGrid --> Spacer
    OuterGrid --> RootGrid
    OuterGrid --> StatusBar
    
    RootGrid --> LeftGroupBox
    RootGrid --> GridSplitter
    RootGrid --> RightContent
    
    LeftGroupBox --> LeftTabControl
    LeftTabControl --> ArchivesTab
    LeftTabControl --> FoldersTab
```

Sources: [FModel/MainWindow.xaml:46-51](), [FModel/MainWindow.xaml:193-198]()

## Left Panel Navigation System

The left panel contains a `TabControl` named `LeftTabControl` ([FModel/MainWindow.xaml:202]()) with tabs for different navigation modes:

### Archives Tab

Displays the list of game archive files (`.pak`, `.utoc`, `.ucas`) loaded by the `FileProvider`. Key components:

- **Loading Mode ComboBox** ([FModel/MainWindow.xaml:218-225]()): Binds to `UserSettings.Default.LoadingMode`.
- **Load Button** ([FModel/MainWindow.xaml:226-228]()): Executes `LoadingModes.LoadCommand` with selected items from `DirectoryFilesListBox`.
- **DirectoryFilesListBox** ([FModel/MainWindow.xaml:239]()): Displays `GameDirectory.DirectoryFilesView` using a specialized style ([FModel/Views/Resources/Resources.xaml:101-130]()).
- **Archive Information Panel** ([FModel/MainWindow.xaml:241-263]()): Shows mount point, file count, encryption status, and GUID for selected archive.

### Folders Tab

Provides hierarchical folder navigation of extracted game assets. Key components:

- **Folder Info Header** ([FModel/MainWindow.xaml:284-296]()): Displays selected folder's name, subfolder count, and asset count.
- **Toolbar Buttons** ([FModel/MainWindow.xaml:297-322]()): "Bring to View" and "Collapse All" operations.
- **AssetsFolderTreeView** ([FModel/MainWindow.xaml:325]()): `TreeView` bound to `AssetsFolder.Folders`, displaying `TreeItem` hierarchy.
- **Context Menu** ([FModel/MainWindow.xaml:326-408]()): Folder-level operations (export, save properties, save textures, etc.).
- **Assets List**: Shows files in selected folder via `AssetsListName` ([FModel/MainWindow.xaml:464]()) bound to `TreeItem.AssetsList.AssetsView`.
- **Breadcrumb Navigation**: A custom control ([FModel/Views/Resources/Controls/Breadcrumb.xaml.cs:11]()) that parses the folder path into clickable segments for navigation ([FModel/Views/Resources/Controls/Breadcrumb.xaml.cs:25-71]()).

```mermaid
graph TB
    LeftTabControl["LeftTabControl (x:Name)"]
    
    ArchivesTab["Archives Tab (TabItem)"]
    FoldersTab["Folders Tab (TabItem)"]
    
    subgraph "Archives Tab Components"
        LoadingModeCombo["ComboBox (LoadingMode Binding)"]
        LoadBtn["Button (LoadCommand)"]
        DirectoryFilesListBox["DirectoryFilesListBox (x:Name)"]
        ArchiveInfo["Archive Info Panel (MountPoint, FileCount, etc)"]
    end
    
    subgraph "Folders Tab Components"
        FolderHeader["Folder Info Header"]
        Toolbar["Toolbar (Locate/Collapse)"]
        AssetsFolderTreeView["AssetsFolderName (TreeView)"]
        AssetsListBox["AssetsListName (ListBox)"]
        Breadcrumb["Breadcrumb Control"]
    end
    
    LeftTabControl --> ArchivesTab
    LeftTabControl --> FoldersTab
    
    ArchivesTab --> LoadingModeCombo
    ArchivesTab --> LoadBtn
    ArchivesTab --> DirectoryFilesListBox
    ArchivesTab --> ArchiveInfo
    
    FoldersTab --> FolderHeader
    FoldersTab --> Toolbar
    FoldersTab --> AssetsFolderTreeView
    FoldersTab --> AssetsListBox
    FoldersTab --> Breadcrumb
```

Sources: [FModel/MainWindow.xaml:202-408](), [FModel/Views/Resources/Controls/Breadcrumb.xaml.cs:11-71]()

## Menu Bar System

The top menu bar ([FModel/MainWindow.xaml:59-191]()) consists of sections that execute commands via `MenuCommand` bound to `ApplicationViewModel`:

### Menu Command Routing

All menu items bind to `{Binding MenuCommand}` with `CommandParameter` strings that determine the action:

| Menu | Command Parameter | Handler Action |
|------|-------------------|----------------|
| **Directory** | | |
| Selector | `"Directory_Selector"` | Opens `DirectorySelector` view ([FModel/MainWindow.xaml:61]()) |
| AES | `"Directory_AES"` | Opens `AesManager` window ([FModel/MainWindow.xaml:70]()) |
| Backup | `"Directory_Backup"` | Opens `BackupManager` window ([FModel/MainWindow.xaml:79]()) |
| Archives Info | `"Directory_ArchivesInfo"` | Displays archive JSON in new tab ([FModel/MainWindow.xaml:88]()) |
| **Packages** | | |
| Search | N/A (Click event) | Opens `SearchView` window ([FModel/MainWindow.xaml:99]()) |
| References | N/A (Click event) | Opens `RefView` window ([FModel/MainWindow.xaml:108]()) |
| **Views** | | |
| 3D Viewer | `"Views_3dViewer"` | Calls `SnooperViewer.Run()` ([FModel/MainWindow.xaml:132]()) |
| Audio Player | `"Views_AudioPlayer"` | Opens `AudioPlayer` window ([FModel/MainWindow.xaml:141]()) |
| Image Merger | `"Views_ImageMerger"` | Opens `ImageMerger` window ([FModel/MainWindow.xaml:150]()) |

Sources: [FModel/MainWindow.xaml:59-191]()

## Event Handlers and User Interactions

The `MainWindow.xaml.cs` code-behind implements event handlers for window lifecycle, user input, and content operations:

### Window Lifecycle Events

| Event | Handler | Purpose |
|-------|---------|---------|
| Loaded | `OnLoaded` | Application initialization, AES refresh, provider setup ([FModel/MainWindow.xaml.cs:86-136]()) |
| Closing | `OnClosing` | Discord handler cleanup ([FModel/MainWindow.xaml.cs:81-84]()) |
| PreviewKeyDown | `OnWindowKeyDown` | Global keyboard shortcut handling ([FModel/MainWindow.xaml.cs:143-189]()) |

### Initialization Sequence (`OnLoaded`)

The `OnLoaded` handler executes a complex async initialization sequence:
1. **AES Refresh**: Checks `UserSettings.Default.AesReload` and refreshes keys via `CUE4Parse.RefreshAes()` ([FModel/MainWindow.xaml.cs:93-102]()).
2. **Library Init**: Initializes native libraries Oodle and Zlib ([FModel/MainWindow.xaml.cs:104-107]()).
3. **Provider Setup**: Initializes `CUE4Parse` provider and `AesManager` ([FModel/MainWindow.xaml.cs:109-111]()).
4. **Subsystem Init**: Parallel initialization of Mappings, Detex, VgmStream, ImGui, and Discord RPC ([FModel/MainWindow.xaml.cs:116-129]()).

Sources: [FModel/MainWindow.xaml.cs:86-136]()

### Selection Synchronization

FModel maintains synchronization between the package list and the explorer view using `SyncSelection` ([FModel/MainWindow.xaml.cs:66-79]()). This ensures that selecting an item in the folder list reflects in the package list and vice-versa ([FModel/MainWindow.xaml.cs:58-59]()).

### Global Keyboard Shortcuts

The `OnWindowKeyDown` handler ([FModel/MainWindow.xaml.cs:143-189]()) processes keyboard input:

| Key Combination | Action |
|----------------|--------|
| **Escape** | Cancels current operation if `ThreadWorkerView.CanBeCanceled` is true ([FModel/MainWindow.xaml.cs:148-152]()) |
| **Ctrl+Shift+F** | Opens Search View ([FModel/MainWindow.xaml.cs:153-154]()) |
| **Ctrl+Shift+R** | Opens References View ([FModel/MainWindow.xaml.cs:155-156]()) |
| **F3** | Opens AvalonEdit finder ([FModel/MainWindow.xaml.cs:157-158]()) |
| **Left/Right Arrow**| Navigates previous/next image in selected tab ([FModel/MainWindow.xaml.cs:159-162]()) |
| **Alt + 0-9** | Switches between categories in `CategoriesSelector` ([FModel/MainWindow.xaml.cs:163-177]()) |

Sources: [FModel/MainWindow.xaml.cs:58-79](), [FModel/MainWindow.xaml.cs:143-189]()

---

# Page: Tab System & Content Display

# Tab System & Content Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Extensions/ClipboardExtensions.cs](FModel/Extensions/ClipboardExtensions.cs)
- [FModel/ViewModels/Commands/ImageCommand.cs](FModel/ViewModels/Commands/ImageCommand.cs)
- [FModel/ViewModels/Commands/RightClickMenuCommand.cs](FModel/ViewModels/Commands/RightClickMenuCommand.cs)
- [FModel/ViewModels/Commands/TabCommand.cs](FModel/ViewModels/Commands/TabCommand.cs)
- [FModel/ViewModels/TabControlViewModel.cs](FModel/ViewModels/TabControlViewModel.cs)

</details>



## Overview

The Tab System manages the multi-tab interface in FModel's main window, allowing users to view and interact with multiple extracted assets simultaneously. Each tab displays asset content in various formats (images, text, properties) with appropriate controls and operations. This system is orchestrated by `TabControlViewModel`, which manages up to 25 concurrent tabs, each represented by a `TabItem` containing display content and metadata.

**Sources:** [FModel/ViewModels/TabControlViewModel.cs:1-532]()

---

## Core Architecture

### Class Structure

```mermaid
classDiagram
    class TabControlViewModel {
        -ObservableCollection~TabItem~ _tabItems
        +ReadOnlyObservableCollection~TabItem~ TabsItems
        +TabItem SelectedTab
        +AddTabCommand AddTabCommand
        +bool HasNoTabs
        +bool CanAddTabs
        +AddTab(GameFile)
        +RemoveTab(TabItem)
        +RemoveOtherTabs(TabItem)
        +RemoveAllTabs()
        +GoLeftTab()
        +GoRightTab()
        +EventHandler OnTabRemove
    }
    
    class TabItem {
        +GameFile Entry
        +string ParentExportType
        +string TitleExtra
        +string Header
        +TextDocument Document
        +IHighlightingDefinition Highlighter
        +TabImage SelectedImage
        -ObservableCollection~TabImage~ _images
        +bool HasImage
        +bool HasMultipleImages
        +string Page
        +double FontSize
        +double ScrollPosition
        +TabCommand TabCommand
        +ImageCommand ImageCommand
        +AddImage(UTexture)
        +AddImage(string, bool, SKBitmap[])
        +AddImage(string, bool, CTexture[])
        +SetDocumentText(string, bool, bool)
        +SaveImage()
        +SaveProperty(bool)
        +GoPreviousImage()
        +GoNextImage()
    }
    
    class TabImage {
        +string ExportName
        +byte[] ImageBuffer
        +BitmapImage Image
        +bool RenderNearestNeighbor
        +bool NoAlpha
        -SKBitmap _bmp
        +TabImage(string, bool, SKBitmap)
        +TabImage(string, bool, CTexture)
        -SetImage(SKBitmap)
        -SetImage(CTexture)
        -ResetImage()
    }
    
    class TabCommand {
        +Execute(TabItem, object)
    }
    
    class ImageCommand {
        +Execute(TabItem, object)
    }
    
    TabControlViewModel "1" --> "0..25" TabItem : manages
    TabItem "1" --> "0..*" TabImage : contains
    TabItem --> TabCommand : uses
    TabItem --> ImageCommand : uses
```

**Sources:** [FModel/ViewModels/TabControlViewModel.cs:23-531](), [FModel/ViewModels/Commands/TabCommand.cs:9-16](), [FModel/ViewModels/Commands/ImageCommand.cs:11-15]()

---

## TabControlViewModel

The `TabControlViewModel` class manages the collection of open tabs and enforces the 25-tab limit.

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `_tabItems` | `ObservableCollection<TabItem>` | Internal mutable collection of tabs [FModel/ViewModels/TabControlViewModel.cs:436]() |
| `TabsItems` | `ReadOnlyObservableCollection<TabItem>` | Public read-only view of tabs [FModel/ViewModels/TabControlViewModel.cs:437]() |
| `SelectedTab` | `TabItem` | Currently active tab [FModel/ViewModels/TabControlViewModel.cs:440]() |
| `HasNoTabs` | `bool` | True when `_tabItems.Count == 0` [FModel/ViewModels/TabControlViewModel.cs:448]() |
| `CanAddTabs` | `bool` | True when `_tabItems.Count < 25` [FModel/ViewModels/TabControlViewModel.cs:449]() |

### Tab Management Logic

```mermaid
graph TB
    AddTab["AddTab(entry, parentType)"] --> CheckHeader{"SelectedTab.Header\n== 'New Tab'?"}
    CheckHeader -->|Yes| ReuseTab["SoftReset(entry)\nUpdate ParentExportType"]
    CheckHeader -->|No| CheckLimit{"CanAddTabs?\n(count < 25)"}
    CheckLimit -->|Yes| CreateNew["Create new TabItem\nAdd to _tabItems\nSet as SelectedTab"]
    CheckLimit -->|No| Ignore["Ignore request"]
    
    RemoveTab["RemoveTab(TabItem)"] --> CheckCount{"_tabItems.Count"}
    CheckCount -->|"> 1"| SelectPrev["SelectedTab = Previous(tab)\nRemove tab\nFire OnTabRemove"]
    CheckCount -->|"<= 1"| JustRemove["Remove tab\nFire OnTabRemove"]
```

**Sources:** [FModel/ViewModels/TabControlViewModel.cs:459-496]()

---

## TabItem Structure

Each `TabItem` represents a single tab and contains all display state for that tab.

### Core Properties

| Property | Type | Purpose |
|----------|------|---------|
| `Entry` | `GameFile` | The asset file this tab represents [FModel/ViewModels/TabControlViewModel.cs:137-146]() |
| `ParentExportType` | `string` | UObject type that owns this asset [FModel/ViewModels/TabControlViewModel.cs:135]() |
| `Header` | `string` | Computed: `"{Entry.Name}{(TitleExtra)}"` [FModel/ViewModels/TabControlViewModel.cs:253]() |

### Content Display Properties

#### Text Content
Uses AvalonEdit's `TextDocument` for JSON/text display [FModel/ViewModels/TabControlViewModel.cs:201-206](). Syntax highlighting is applied via the `Highlighter` property [FModel/ViewModels/TabControlViewModel.cs:229-238]().

#### Image Content
Manages an `ObservableCollection<TabImage>` [FModel/ViewModels/TabControlViewModel.cs:259](). The `SelectedImage` property triggers UI updates for the "Page" string (e.g., "1 / 5") and visibility flags [FModel/ViewModels/TabControlViewModel.cs:240-257]().

**Sources:** [FModel/ViewModels/TabControlViewModel.cs:131-267]()

---

## TabImage Structure

`TabImage` encapsulates a single displayable image within a tab, handling conversion from `SKBitmap` (SkiaSharp) or `CTexture` (CUE4Parse-Conversion) to WPF `BitmapImage`.

### Image Encoding Flow

```mermaid
graph LR
    Input["SKBitmap or CTexture"] --> Constructor["TabImage(name, rnn, img)"]
    Constructor --> SetImage["SetImage()"]
    
    SetImage --> StoreOriginal["Store original:\n_bmp = bitmap"]
    StoreOriginal --> DetermineFormat{"Determine format"}
    
    DetermineFormat --> PNG["NoAlpha = false:\nEncode as PNG"]
    DetermineFormat --> JPG["NoAlpha = true:\nEncode as JPEG"]
    
    PNG --> CreateBuffer["ImageBuffer = data.ToArray()"]
    JPG --> CreateBuffer
    
    CreateBuffer --> CreateBitmap["Create BitmapImage\nfrom MemoryStream"]
    CreateBitmap --> SetExportName["ExportName += extension"]
```

The `SetImage(CTexture bitmap)` method also handles HDR textures, encoding them based on `UserSettings.Default.TextureExportFormat` and `SaveHdrTexturesAsHdr` [FModel/ViewModels/TabControlViewModel.cs:105-117]().

**Sources:** [FModel/ViewModels/TabControlViewModel.cs:25-131]()

---

## Content Display by Asset Type

### Image Display
The `AddImage()` methods handle various image types. For `UTexture`, it decodes based on specific UE4 types:
- `UTexture2DArray`: Decodes into `CTexture[]` layers [FModel/ViewModels/TabControlViewModel.cs:302-306]().
- `UTextureCube`: Decodes and converts to a Panorama [FModel/ViewModels/TabControlViewModel.cs:307-311]().
- Standard textures: Decoded via `Decode()` [FModel/ViewModels/TabControlViewModel.cs:313]().

**Sources:** [FModel/ViewModels/TabControlViewModel.cs:292-357]()

### Text Display
Text content is managed via `SetDocumentText`. It resets the AvalonEdit `UndoStack` to prevent accidental memory retention of previous content [FModel/ViewModels/TabControlViewModel.cs:362-372]().

**Sources:** [FModel/ViewModels/TabControlViewModel.cs:362-409]()

---

## Tab Operations

### Save Operations
Tabs can persist their content to the local filesystem using settings defined in `UserSettings`.

- **Images:** Saved to `UserSettings.Default.TextureDirectory`. If `KeepDirectoryStructure` is enabled, the asset's internal path is mirrored [FModel/ViewModels/TabControlViewModel.cs:411-431]().
- **Properties:** Saved to `UserSettings.Default.PropertiesDirectory` as `.json` files [FModel/ViewModels/TabControlViewModel.cs:374-409]().

### Command Integration

#### RightClickMenuCommand
This command initiates the display flow. When a user selects "Extract in New Tab", it calls `CUE4Parse.Extract`, which eventually calls `TabControl.AddTab` [FModel/ViewModels/Commands/RightClickMenuCommand.cs:61, 88]().

#### TabCommand
Handles tab-specific context menu actions like "Close Tab", "Save Data", and "Copy Asset Path" [FModel/ViewModels/Commands/TabCommand.cs:25-83]().

#### ImageCommand
Manages image-specific actions:
- **Open:** Launches an `ImagePopout` window [FModel/ViewModels/Commands/ImageCommand.cs:23-39]().
- **Copy:** Uses `ClipboardExtensions.SetImage` to put raw bytes on the system clipboard in multiple formats (Bitmap, PNG, DIB, HTML) to ensure compatibility with applications like Photoshop or GIMP [FModel/Extensions/ClipboardExtensions.cs:14-35](), [FModel/ViewModels/Commands/ImageCommand.cs:40-42]().
- **Save:** Triggers `tabViewModel.SaveImage()` [FModel/ViewModels/Commands/ImageCommand.cs:43-45]().

**Sources:** [FModel/ViewModels/Commands/TabCommand.cs:1-86](), [FModel/ViewModels/Commands/ImageCommand.cs:1-49](), [FModel/Extensions/ClipboardExtensions.cs:12-35]()

---

## Tab Lifecycle Summary

```mermaid
sequenceDiagram
    participant User
    participant RCMC as RightClickMenuCommand
    participant CUE4P as CUE4ParseViewModel
    participant TCVM as TabControlViewModel
    participant TI as TabItem

    User->>RCMC: "Extract in New Tab"
    RCMC->>CUE4P: Extract(entry)
    CUE4P->>TCVM: AddTab(entry)
    TCVM->>TI: SoftReset() or new TabItem()
    CUE4P->>TI: AddImage() or SetDocumentText()
    TI->>TI: SaveImage() (if auto-save enabled)
    TI->>User: Content displayed in UI
```

**Sources:** [FModel/ViewModels/Commands/RightClickMenuCommand.cs:88](), [FModel/ViewModels/TabControlViewModel.cs:459-476](), [FModel/ViewModels/TabControlViewModel.cs:275-290]()

---

# Page: Commands & User Actions

# Commands & User Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Extensions/ClipboardExtensions.cs](FModel/Extensions/ClipboardExtensions.cs)
- [FModel/Extensions/StringExtensions.cs](FModel/Extensions/StringExtensions.cs)
- [FModel/Framework/CacheManager.cs](FModel/Framework/CacheManager.cs)
- [FModel/Framework/FStatus.cs](FModel/Framework/FStatus.cs)
- [FModel/Framework/NavigationList.cs](FModel/Framework/NavigationList.cs)
- [FModel/Framework/ViewModelCommand.cs](FModel/Framework/ViewModelCommand.cs)
- [FModel/ViewModels/ApiEndpoints/ValorantApiEndpoint.cs](FModel/ViewModels/ApiEndpoints/ValorantApiEndpoint.cs)
- [FModel/ViewModels/AssetsFolderViewModel.cs](FModel/ViewModels/AssetsFolderViewModel.cs)
- [FModel/ViewModels/Commands/GoToCommand.cs](FModel/ViewModels/Commands/GoToCommand.cs)
- [FModel/ViewModels/Commands/ImageCommand.cs](FModel/ViewModels/Commands/ImageCommand.cs)
- [FModel/ViewModels/Commands/LoadCommand.cs](FModel/ViewModels/Commands/LoadCommand.cs)
- [FModel/ViewModels/Commands/MenuCommand.cs](FModel/ViewModels/Commands/MenuCommand.cs)
- [FModel/ViewModels/Commands/RightClickMenuCommand.cs](FModel/ViewModels/Commands/RightClickMenuCommand.cs)
- [FModel/ViewModels/Commands/TabCommand.cs](FModel/ViewModels/Commands/TabCommand.cs)
- [FModel/ViewModels/GameDirectoryViewModel.cs](FModel/ViewModels/GameDirectoryViewModel.cs)
- [FModel/ViewModels/TabControlViewModel.cs](FModel/ViewModels/TabControlViewModel.cs)
- [FModel/Views/Resources/Controls/Aed/GamePathVisualLineText.cs](FModel/Views/Resources/Controls/Aed/GamePathVisualLineText.cs)
- [FModel/Views/Resources/Controls/AvalonEditor.xaml](FModel/Views/Resources/Controls/AvalonEditor.xaml)
- [FModel/Views/Resources/Controls/AvalonEditor.xaml.cs](FModel/Views/Resources/Controls/AvalonEditor.xaml.cs)

</details>



This page documents the command pattern implementation in FModel and how user actions are translated into executable operations. This covers the menu system, context menus, keyboard shortcuts, and the various command types that orchestrate user interactions.

For information about the tab system and content display, see **4.2 Tab System & Content Display**.

---

## Overview

FModel implements a command pattern architecture where user actions from the UI are routed through specialized command classes. Each command type handles a specific category of user operations:

- `MenuCommand`: Top menu bar actions (File, Edit, Views, etc.) [[FModel/ViewModels/Commands/MenuCommand.cs:15-129]]()
- `RightClickMenuCommand`: Context menu operations on assets and folders [[FModel/ViewModels/Commands/RightClickMenuCommand.cs:16-161]]()
- `TabCommand`: Tab management and per-asset operations [[FModel/ViewModels/Commands/TabCommand.cs:9-85]]()
- `ImageCommand`: Image-specific actions (view, copy, save) [[FModel/ViewModels/Commands/ImageCommand.cs:11-48]]()
- `LoadCommand`: Archive loading with filtering strategies [[FModel/ViewModels/Commands/LoadCommand.cs:29-114]]()

All commands inherit from `ViewModelCommand<T>` and typically execute asynchronously via `ThreadWorkerViewModel` to maintain UI responsiveness [[FModel/ViewModels/Commands/RightClickMenuCommand.cs:79-80]]().

---

## Command Pattern Architecture

The command system uses a consistent pattern where UI elements bind to command instances and pass string or object parameters to specify the action.

### System to Code Mapping: Commands
Title: "Command Pattern Data Flow"
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserAction["User clicks 'Export'"]
        UIFeedback["Status Bar updates"]
    end
    
    subgraph "Code Entity Space"
        Cmd["RightClickMenuCommand<br/>(ViewModelCommand)"]
        Worker["ThreadWorkerViewModel<br/>(Services/ApplicationService)"]
        VM["CUE4ParseViewModel<br/>(Extract/ExportFolder)"]
    end
    
    UserAction -->|"parameter: 'Save_Textures'"| Cmd
    Cmd -->|"Begin()"| Worker
    Worker -->|"Extract()"| VM
    VM --> UIFeedback
```
**Sources:** [[FModel/ViewModels/Commands/RightClickMenuCommand.cs:68-80]](), [[FModel/ViewModels/Commands/RightClickMenuCommand.cs:138-139]]()

### Base Command Pattern
All command classes follow this structure:

| Component | Description | Source |
|-----------|-------------|--------|
| **Base Class** | `ViewModelCommand<TViewModel>` - Generic command base | [[FModel/Framework/ViewModelCommand.cs]]() |
| **Context** | ViewModel instance that owns the command | [[FModel/ViewModels/Commands/MenuCommand.cs:15]]() |
| **Execute Method** | `Execute(TViewModel context, object parameter)` | [[FModel/ViewModels/Commands/MenuCommand.cs:21]]() |
| **Async Execution** | Uses `ApplicationService.ThreadWorkerView.Begin()` | [[FModel/ViewModels/Commands/LoadCommand.cs:64]]() |

---

## Menu Commands

The `MenuCommand` handles the top-level application navigation and global utilities. It uses a `switch` statement on the `parameter` string to determine the action [[FModel/ViewModels/Commands/MenuCommand.cs:23-89]]().

### Directory & Help Commands
| Command | Action | Implementation |
|---------|--------|----------------|
| `Directory_Selector` | Opens the directory selector dialog | [[FModel/ViewModels/Commands/MenuCommand.cs:25-26]]() |
| `Directory_AES` | Opens `AesManager` window | [[FModel/ViewModels/Commands/MenuCommand.cs:28-29]]() |
| `Directory_Backup` | Opens `BackupManager` | [[FModel/ViewModels/Commands/MenuCommand.cs:31-32]]() |
| `Views_3dViewer` | Runs `SnooperViewer` | [[FModel/ViewModels/Commands/MenuCommand.cs:40-41]]() |
| `ToolBox_Collapse_All` | Collapses all `TreeItem` nodes in the assets folder | [[FModel/ViewModels/Commands/MenuCommand.cs:79-84]]() |

The `SetFoldersIsExpanded` method [[FModel/ViewModels/Commands/MenuCommand.cs:92-128]]() handles recursive tree manipulation asynchronously, using `Thread.Yield()` and `cancellationToken.ThrowIfCancellationRequested()` to ensure the UI doesn't freeze during large tree operations.

**Sources:** [[FModel/ViewModels/Commands/MenuCommand.cs:21-129]]()

---

## Context Menu Commands

`RightClickMenuCommand` handles operations on selections in the Assets Tree or Search Results. It accepts a multi-parameter object containing the action trigger and the selected items [[FModel/ViewModels/Commands/RightClickMenuCommand.cs:39-42]]().

### Asset vs. Folder Logic
The command distinguishes between `TreeItem` (folders) and `GameFile` (assets) [[FModel/ViewModels/Commands/RightClickMenuCommand.cs:45-53]]().

- **Folders**: Triggers `ExportFolder` or `ExtractFolder` [[FModel/ViewModels/Commands/RightClickMenuCommand.cs:120-124]]().
- **Assets**: Triggers `Extract`, `ShowMetadata`, `Decompile`, or `FindReferences` [[FModel/ViewModels/Commands/RightClickMenuCommand.cs:86-93]]().

### Bulk Export Types
Export actions are mapped to `EBulkType` flags:
- `Save_Textures` -> `EBulkType.Textures` [[FModel/ViewModels/Commands/RightClickMenuCommand.cs:68]]()
- `Save_Models` -> `EBulkType.Meshes` [[FModel/ViewModels/Commands/RightClickMenuCommand.cs:69]]()
- `Save_Audio` -> `EBulkType.Audio` [[FModel/ViewModels/Commands/RightClickMenuCommand.cs:71]]()

**Sources:** [[FModel/ViewModels/Commands/RightClickMenuCommand.cs:59-161]]()

---

## Tab & Image Actions

### TabCommand
Handles per-tab lifecycle and asset actions [[FModel/ViewModels/Commands/TabCommand.cs:9-85]]().
- **Tab Management**: `Close_Tab`, `Close_All_Tabs`, `Close_Other_Tabs` [[FModel/ViewModels/Commands/TabCommand.cs:25-33]]().
- **Asset Discovery**: `Find_References` [[FModel/ViewModels/Commands/TabCommand.cs:34-36]]().
- **Asset Inspection**: `Open_Properties` (opens `PropertiesPopout`) [[FModel/ViewModels/Commands/TabCommand.cs:70-79]]().

### ImageCommand
Operates on the `SelectedImage` within a `TabItem` [[FModel/ViewModels/Commands/ImageCommand.cs:11-48]]().
- **Open**: Displays `ImagePopout` window [[FModel/ViewModels/Commands/ImageCommand.cs:23-38]]().
- **Copy**: Uses `ClipboardExtensions.SetImage` to place the `ImageBuffer` on the clipboard [[FModel/ViewModels/Commands/ImageCommand.cs:40-41]]().
- **Save**: Triggers `tabViewModel.SaveImage()` [[FModel/ViewModels/Commands/ImageCommand.cs:43-44]]().

**Sources:** [[FModel/ViewModels/Commands/TabCommand.cs:9-85]](), [[FModel/ViewModels/Commands/ImageCommand.cs:11-48]]()

---

## Loading & Filtering Actions

The `LoadCommand` is responsible for populating the asset tree based on the user's selected `LoadingMode` [[FModel/ViewModels/Commands/LoadCommand.cs:29-114]]().

### System to Code Mapping: Loading Modes
Title: "Loading Strategy Selection"
```mermaid
graph LR
    subgraph "UserSettings.Default.LoadingMode"
        ModeAll["ELoadingMode.All"]
        ModeNew["ELoadingMode.AllButNew"]
        ModePatch["ELoadingMode.AllButPatched"]
    end
    
    subgraph "LoadCommand Methods"
        FilterDir["FilterDirectoryFilesToDisplay"]
        FilterNew["FilterNewOrModifiedFilesToDisplay"]
        FilterPatch["FilterPacthedFilesToDisplay"]
    end
    
    ModeAll --> FilterDir
    ModeNew --> FilterNew
    ModePatch --> FilterPatch
```
**Sources:** [[FModel/ViewModels/Commands/LoadCommand.cs:68-100]]()

### Differential Loading
When loading "New" or "Modified" files, the command prompts for a `.fbkp` (backup) file [[FModel/ViewModels/Commands/LoadCommand.cs:168-176]](). It parses this file to compare the current provider's file states against the historical state, filtering the `AssetsFolder` to show only the delta [[FModel/ViewModels/Commands/LoadCommand.cs:192-271]]().

**Sources:** [[FModel/ViewModels/Commands/LoadCommand.cs:166-303]]()

---

## Text Editor Interactions (AvalonEditor)

The `AvalonEditor` handles specific user actions related to viewing asset JSON or code [[FModel/Views/Resources/Controls/AvalonEditor.xaml.cs:20-156]]().

- **Search**: `FindNext()` implements regex-based searching within the document [[FModel/Views/Resources/Controls/AvalonEditor.xaml.cs:157-184]]().
- **Navigation**: `OnPreviewKeyDown` handles `Alt + Left/Right` to navigate through saved caret offsets [[FModel/Views/Resources/Controls/AvalonEditor.xaml.cs:69-83]]().
- **Hover**: `OnMouseHover` detects hex color strings and displays a visual color tooltip [[FModel/Views/Resources/Controls/AvalonEditor.xaml.cs:87-103]]().
- **Hyperlinks**: `GamePathVisualLineText` makes asset paths clickable. Clicking a path triggers `ExtractAndScroll`, which loads the referenced asset and scrolls to the specific object definition [[FModel/Views/Resources/Controls/Aed/GamePathVisualLineText.cs:69-91]]().

**Sources:** [[FModel/Views/Resources/Controls/AvalonEditor.xaml.cs:20-184]](), [[FModel/Views/Resources/Controls/Aed/GamePathVisualLineText.cs:15-94]]()

---

# Page: Search & Navigation

# Search & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Framework/FakeCUE4Parse.cs](FModel/Framework/FakeCUE4Parse.cs)
- [FModel/ViewModels/AssetsListViewModel.cs](FModel/ViewModels/AssetsListViewModel.cs)
- [FModel/ViewModels/Commands/CopyCommand.cs](FModel/ViewModels/Commands/CopyCommand.cs)
- [FModel/ViewModels/SearchViewModel.cs](FModel/ViewModels/SearchViewModel.cs)
- [FModel/Views/Resources/Controls/ContextMenus/FileContextMenu.xaml](FModel/Views/Resources/Controls/ContextMenus/FileContextMenu.xaml)
- [FModel/Views/Resources/Controls/ContextMenus/FolderContextMenu.xaml](FModel/Views/Resources/Controls/ContextMenus/FolderContextMenu.xaml)
- [FModel/Views/SearchView.xaml](FModel/Views/SearchView.xaml)
- [FModel/Views/SearchView.xaml.cs](FModel/Views/SearchView.xaml.cs)

</details>



## Purpose and Scope

This document covers FModel's search and navigation systems, which enable users to locate and browse game assets within loaded archives. This includes hierarchical folder tree navigation, in-list filtering, a global search system with regex support, and reference tracking.

For information about loading archives and mounting VFS, see [File Provider Architecture](#3.2). For tab navigation and management, see [Tab System & Content Display](#4.2).

---

## System Overview

FModel provides three primary mechanisms for finding and navigating assets:

1.  **Folder Tree Navigation**: Hierarchical browsing through the virtual file system.
2.  **In-List Filtering**: Real-time filtering of assets within the current folder.
3.  **Global Search & Reference View**: Cross-archive asset search and reference tracking via the `SearchView`.

### Navigation Architecture

```mermaid
graph TB
    subgraph "Navigation Entry Points"
        MainWindow["MainWindow"]
        Menu["Menu: Packages > Search"]
        TreeView["AssetsFolderName TreeView"]
        ListBox["AssetsListName ListBox"]
        SearchBox["AssetsSearchName TextBox"]
    end
    
    subgraph "Navigation ViewModels"
        SearchVm["SearchViewModel (Global Search)"]
        RefVm["SearchViewModel (References)"]
        AssetsListVm["AssetsListViewModel"]
        GameFileVm["GameFileViewModel"]
    end
    
    subgraph "Data Structures"
        SearchResults["RangeObservableCollection<GameFile>"]
        SearchResultsView["ListCollectionView (Filtered)"]
        Assets["RangeObservableCollection<GameFileViewModel>"]
    end
    
    subgraph "Navigation Logic"
        ItemFilter["ItemFilter (Regex/MatchCase)"]
        JumpTo["JumpTo (Directory Navigation)"]
        NavigateTo["NavigateToAssetAndSelect"]
    end
    
    MainWindow --> TreeView
    MainWindow --> ListBox
    MainWindow --> SearchBox
    
    Menu --> SearchVm
    SearchBox --> AssetsListVm
    
    SearchVm --> SearchResults
    SearchResults --> SearchResultsView
    SearchResultsView --> ItemFilter
    
    AssetsListVm --> Assets
    Assets --> GameFileVm
    
    JumpTo --> TreeView
    NavigateTo --> JumpTo
    NavigateTo --> ListBox

    style SearchVm fill:#efefef
    style RefVm fill:#efefef
    style SearchResultsView fill:#ffffff
```
**Sources**: [FModel/Views/SearchView.xaml.cs:22-25](), [FModel/ViewModels/SearchViewModel.cs:64-75](), [FModel/ViewModels/AssetsListViewModel.cs:10-23]()

---

## Folder Tree Navigation

### TreeView and Asset Lists
The primary navigation interface in the `MainWindow` consists of a `TreeView` for folders and a `ListBox` for assets. The asset list is managed by `AssetsListViewModel`, which wraps `GameFile` objects into `GameFileViewModel` for UI display [FModel/ViewModels/AssetsListViewModel.cs:10-26]().

### Navigation Commands
The `GoToCommand` is responsible for programmatic navigation to specific directories [FModel/Views/SearchView.xaml.cs:146-148](). When a user selects an asset from the search results, the system performs a sequence of operations to sync the UI:
1.  **JumpTo**: Navigates the `TreeView` to the asset's directory [FModel/Views/SearchView.xaml.cs:146]().
2.  **Tab Switch**: Sets `SelectedLeftTabIndex` to 2 (the Assets tab) [FModel/Views/SearchView.xaml.cs:158]().
3.  **Selection**: Locates the specific `GameFileViewModel` in the list and calls `ScrollIntoView` [FModel/Views/SearchView.xaml.cs:162-167]().

---

## Global Search System

The `SearchView` window provides a dedicated interface for global asset discovery and reference lookup.

### Search Configuration & State
The `SearchViewModel` manages the state for a search session, including text filters and sorting modes.

| Property | Type | Description |
| :--- | :--- | :--- |
| `FilterText` | `string` | The raw pattern input by the user [FModel/ViewModels/SearchViewModel.cs:22-27](). |
| `HasRegexEnabled` | `bool` | Whether to treat `FilterText` as a Regular Expression [FModel/ViewModels/SearchViewModel.cs:29-34](). |
| `HasMatchCaseEnabled` | `bool` | Whether search is case-sensitive [FModel/ViewModels/SearchViewModel.cs:36-41](). |
| `CurrentSortSizeMode` | `ESortSizeMode` | Current sorting (None, Ascending, Descending) [FModel/ViewModels/SearchViewModel.cs:43-48](). |

### Filtering Logic
Filtering is performed via `ItemFilter`, which is applied to a `ListCollectionView` [FModel/ViewModels/SearchViewModel.cs:70-73]().

*   **Standard Search**: Splits `FilterText` by spaces. Every term must be contained within the `GameFile.Path` [FModel/ViewModels/SearchViewModel.cs:138-139]().
*   **Regex Search**: Compiles a `Regex` object using the `FilterText` and matches it against the full asset path [FModel/ViewModels/SearchViewModel.cs:141-144]().

### Sorting by File Size
The system supports sorting global search results by asset size. This is handled asynchronously to prevent UI blocking:
1.  Creates a dictionary of archive names to maintain secondary sort order [FModel/ViewModels/SearchViewModel.cs:102-107]().
2.  Orders by `Size` (Ascending/Descending) and then by `ArchiveKey` [FModel/ViewModels/SearchViewModel.cs:115-126]().
3.  Re-populates the `SearchResults` collection [FModel/ViewModels/SearchViewModel.cs:129-130]().

**Sources**: [FModel/ViewModels/SearchViewModel.cs:91-131](), [FModel/Views/SearchView.xaml.cs:122-125]()

---

## Reference Navigation

FModel allows users to find assets that reference a specific package. This uses a second instance of `SearchViewModel` (`RefVm`) within the `SearchView` window [FModel/Views/SearchView.xaml.cs:25]().

### Reference Data Flow
```mermaid
sequenceDiagram
    participant User
    participant FileContextMenu
    participant CUE4Parse
    participant RefVm
    participant SearchView
    
    User->>FileContextMenu: Click "Find References"
    FileContextMenu->>CUE4Parse: FindReferences(GameFile)
    CUE4Parse->>RefVm: ChangeCollection(referencedFiles, sourceFile)
    RefVm->>SearchView: FocusTab(ESearchViewTab.RefView)
    SearchView->>User: Display reference list
```
**Sources**: [FModel/Views/Resources/Controls/ContextMenus/FileContextMenu.xaml:49-75](), [FModel/Views/SearchView.xaml.cs:58-67,74]()

---

## Contextual Navigation Actions

Right-click menus provide shortcuts for navigating and interacting with assets and folders.

### File Context Menu
Located in `FileContextMenu.xaml`, it provides actions for individual or multiple selected assets:
*   **Extract in New Tab**: Opens the asset in the main viewer [FModel/Views/Resources/Controls/ContextMenus/FileContextMenu.xaml:8-22]().
*   **Show Metadata**: Displays package header information [FModel/Views/Resources/Controls/ContextMenus/FileContextMenu.xaml:23-48]().
*   **Copy Commands**: Uses `CopyCommand` to copy file paths, names, or directory paths to the clipboard [FModel/ViewModels/Commands/CopyCommand.cs:34-51]().

### Folder Context Menu
Located in `FolderContextMenu.xaml`, it allows for bulk navigation/extraction operations:
*   **Bulk Export**: Saves all packages, properties, textures, or models within the selected folder [FModel/Views/Resources/Controls/ContextMenus/FolderContextMenu.xaml:8-127]().
*   **Recursive Processing**: The `Tag` of the context menu (the folder path) is passed as a command parameter to trigger the bulk action [FModel/Views/Resources/Controls/ContextMenus/FolderContextMenu.xaml:13-15]().

---

## Keyboard and Mouse Shortcuts

| Input | Action | Source |
| :--- | :--- | :--- |
| **Enter** | Refreshes the search filter in `SearchView` | [FModel/Views/SearchView.xaml.cs:181-186]() |
| **Double-Click** | Navigates to the asset in the main `MainWindow` tree | [FModel/Views/SearchView.xaml.cs:127-133]() |
| **Right-Click** | Opens context menus for extraction or path copying | [FModel/Views/Resources/Controls/ContextMenus/FileContextMenu.xaml:6]() |

**Sources**: [FModel/Views/SearchView.xaml.cs:127-133,181-186](), [FModel/ViewModels/Commands/CopyCommand.cs:17-54]()

---

# Page: UI Resources & Styling

# UI Resources & Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Enums.cs](FModel/Enums.cs)
- [FModel/Extensions/AvalonExtensions.cs](FModel/Extensions/AvalonExtensions.cs)
- [FModel/Extensions/Themes/HighlightingThemeExtensions.cs](FModel/Extensions/Themes/HighlightingThemeExtensions.cs)
- [FModel/Extensions/Themes/JsonHighlightThemes.cs](FModel/Extensions/Themes/JsonHighlightThemes.cs)
- [FModel/MainWindow.xaml](FModel/MainWindow.xaml)
- [FModel/Resources/Lua.xshd](FModel/Resources/Lua.xshd)
- [FModel/ViewModels/GameFileViewModel.cs](FModel/ViewModels/GameFileViewModel.cs)
- [FModel/Views/Resources/Colors.xaml](FModel/Views/Resources/Colors.xaml)
- [FModel/Views/Resources/Controls/TiledExplorer/FileButton2.xaml](FModel/Views/Resources/Controls/TiledExplorer/FileButton2.xaml)
- [FModel/Views/Resources/Controls/TiledExplorer/Resources.xaml](FModel/Views/Resources/Controls/TiledExplorer/Resources.xaml)
- [FModel/Views/Resources/Controls/TiledExplorer/Resources.xaml.cs](FModel/Views/Resources/Controls/TiledExplorer/Resources.xaml.cs)
- [FModel/Views/Resources/Converters/AnyItemMeetsConditionConverter.cs](FModel/Views/Resources/Converters/AnyItemMeetsConditionConverter.cs)
- [FModel/Views/Resources/Converters/EnumFlagToBoolConverter.cs](FModel/Views/Resources/Converters/EnumFlagToBoolConverter.cs)
- [FModel/Views/Resources/Converters/FileToGeometryConverter.cs](FModel/Views/Resources/Converters/FileToGeometryConverter.cs)
- [FModel/Views/Resources/Converters/FolderToGeometryConverter.cs](FModel/Views/Resources/Converters/FolderToGeometryConverter.cs)
- [FModel/Views/Resources/Icons.xaml](FModel/Views/Resources/Icons.xaml)
- [FModel/Views/Resources/Resources.xaml](FModel/Views/Resources/Resources.xaml)

</details>



The UI Resources & Styling system in FModel manages the visual presentation, theming, and resource sharing across the WPF-based application. It utilizes a centralized resource dictionary architecture, custom XAML converters for data-driven styling, and integration with the `AdonisUI` library for a modern look and feel.

## System Overview

FModel's styling architecture is built upon shared resource dictionaries located in `FModel/Views/Resources/`. This system handles:
*   **Shared Styles**: Centralized definitions for controls like `TabItem`, `CheckBox`, and `Separator` [FModel/Views/Resources/Resources.xaml:16-99]().
*   **Vector Icons**: A collection of `Geometry` resources for consistent iconography [FModel/Views/Resources/Icons.xaml:3-20]().
*   **Color Palettes**: Named `SolidColorBrush` resources mapped to specific Unreal Engine asset types [FModel/Views/Resources/Colors.xaml:3-60]().
*   **Value Converters**: Logic-based styling that transforms view model data (like asset categories) into visual elements (like icons and colors) [FModel/Views/Resources/Converters/FileToGeometryConverter.cs:13-111]().

### Resource Flow and Implementation

```mermaid
graph TD
    subgraph "Resource Layer"
        Icons["Icons.xaml (Geometry)"]
        Colors["Colors.xaml (Brushes)"]
        Res["Resources.xaml (Styles)"]
    end

    subgraph "Logic Layer (Converters)"
        F2G["FileToGeometryConverter"]
        Fld2G["FolderToGeometryConverter"]
        AIMC["AnyItemMeetsConditionConverter"]
    end

    subgraph "View Layer (WPF)"
        MW["MainWindow.xaml"]
        TE["TiledExplorer/FileButton2.xaml"]
    end

    Icons --> F2G
    Colors --> F2G
    F2G --> TE
    Fld2G --> MW
    Res --> MW
    AIMC --> MW
```
Sources: [FModel/Views/Resources/Resources.xaml:1-15](), [FModel/Views/Resources/Converters/FileToGeometryConverter.cs:9-12](), [FModel/Views/Resources/Icons.xaml:1-2]()

## Styling and Theming

FModel uses `AdonisUI` as its primary UI framework, which provides base styles for windows and controls. The application extends these with custom triggers and animations.

### Custom Control Styling
*   **HighlightedCheckBox**: Includes a `Storyboard` with `ColorAnimation` and `ThicknessAnimation` to draw user attention to specific settings [FModel/Views/Resources/Resources.xaml:27-50]().
*   **CustomSeparator**: A templated `Separator` that includes a `TextBlock` (via the `Tag` property) to allow labeled dividers in menus and panels [FModel/Views/Resources/Resources.xaml:52-84]().
*   **TabItemFillSpace**: A style that uses `TabSizeConverter` to dynamically calculate the width of tabs based on the `ActualWidth` of the parent `TabControl` [FModel/Views/Resources/Resources.xaml:16-25]().

### Iconography and Colors
Icons are stored as XAML `Geometry` data in `Icons.xaml` [FModel/Views/Resources/Icons.xaml:3-20](). These are referenced throughout the UI, such as in the main `Menu` [FModel/MainWindow.xaml:60-96]().

Colors are categorized by asset types defined in `EAssetCategory` [FModel/Enums.cs:114-167](). For example:
*   `BlueprintBrush`: DodgerBlue [FModel/Views/Resources/Colors.xaml:5]().
*   `TextureBrush`: MediumPurple [FModel/Views/Resources/Colors.xaml:23]().
*   `AudioBrush`: MediumSeaGreen [FModel/Views/Resources/Colors.xaml:26]().

Sources: [FModel/Views/Resources/Resources.xaml:16-84](), [FModel/Views/Resources/Colors.xaml:3-60](), [FModel/MainWindow.xaml:60-96]()

## Data-Driven Visuals (Converters)

The visual state of the UI is often determined by the properties of the `GameFileViewModel`.

### File and Folder Resolvers
The `FileToGeometryConverter` is a `IMultiValueConverter` that takes an `EAssetCategory` and a `ResolvedAssetType` string to return the appropriate icon `Geometry` or color `Brush` [FModel/Views/Resources/Converters/FileToGeometryConverter.cs:13-16]().

| Converter | Input | Output |
| :--- | :--- | :--- |
| `FileToGeometryConverter` | `EAssetCategory`, `string` | `Geometry` or `Brush` for assets [FModel/Views/Resources/Converters/FileToGeometryConverter.cs:105-108]() |
| `FolderToGeometryConverter` | `string` (Folder Name) | `Geometry` or `Brush` for directory tree [FModel/Views/Resources/Converters/FolderToGeometryConverter.cs:49-52]() |
| `AnyItemMeetsConditionConverter` | `IEnumerable<GameFileViewModel>` | `bool` (Visibility/Enablement) [FModel/Views/Resources/Converters/AnyItemMeetsConditionConverter.cs:22-34]() |

### Code Entity Association
The following diagram maps how code entities in `GameFileViewModel` translate to visual resources via converters.

```mermaid
classDiagram
    class GameFileViewModel {
        +EAssetCategory AssetCategory
        +string ResolvedAssetType
        +EBulkType AssetActions
    }

    class FileToGeometryConverter {
        +Convert(values[]) : object
    }

    class Colors_xaml {
        <<ResourceDictionary>>
        +BlueprintBrush
        +TextureBrush
        +AudioBrush
    }

    class Icons_xaml {
        <<ResourceDictionary>>
        +BlueprintIcon
        +TextureIconAlt
        +AudioIconAlt
    }

    GameFileViewModel --> FileToGeometryConverter : Provides Data
    FileToGeometryConverter ..> Colors_xaml : Looks up Brush
    FileToGeometryConverter ..> Icons_xaml : Looks up Geometry
```
Sources: [FModel/ViewModels/GameFileViewModel.cs:67-110](), [FModel/Views/Resources/Converters/FileToGeometryConverter.cs:13-111](), [FModel/Views/Resources/Colors.xaml:1-60](), [FModel/Views/Resources/Icons.xaml:1-20]()

## Syntax Highlighting (AvalonEdit)

For viewing text-based assets (JSON, Lua, C++, etc.), FModel uses `AvalonEdit`. The highlighting logic is managed by `AvalonExtensions`.

*   **Highlighter Selection**: The `HighlighterSelector` function maps file extensions to `IHighlightingDefinition` instances [FModel/Extensions/AvalonExtensions.cs:37-67]().
*   **Resource Loading**: Highlighting definitions are loaded from embedded `.xshd` files (e.g., `Lua.xshd`) using `HighlightingLoader` [FModel/Extensions/AvalonExtensions.cs:28-34]().
*   **JSON Theming**: JSON highlighting supports dynamic themes (e.g., `EJsonHighlightTheme`) applied via `ApplyJsonTheme` [FModel/Extensions/Themes/HighlightingThemeExtensions.cs:11-22]().

Sources: [FModel/Extensions/AvalonExtensions.cs:17-68](), [FModel/Resources/Lua.xshd:1-15](), [FModel/Extensions/Themes/HighlightingThemeExtensions.cs:9-34]()

---

# Page: 3D Visualization (Snooper)

# 3D Visualization (Snooper)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Views/Snooper/Camera.cs](FModel/Views/Snooper/Camera.cs)
- [FModel/Views/Snooper/Options.cs](FModel/Views/Snooper/Options.cs)
- [FModel/Views/Snooper/Renderer.cs](FModel/Views/Snooper/Renderer.cs)
- [FModel/Views/Snooper/Shading/Material.cs](FModel/Views/Snooper/Shading/Material.cs)
- [FModel/Views/Snooper/Shading/Texture.cs](FModel/Views/Snooper/Shading/Texture.cs)
- [FModel/Views/Snooper/Shading/TextureHelper.cs](FModel/Views/Snooper/Shading/TextureHelper.cs)
- [FModel/Views/Snooper/SnimGui.cs](FModel/Views/Snooper/SnimGui.cs)
- [FModel/Views/Snooper/Snooper.cs](FModel/Views/Snooper/Snooper.cs)

</details>



## Purpose

This page provides an overview of the **Snooper** 3D viewer subsystem, explaining its purpose, architecture, and integration with the main FModel application. Snooper is FModel's built-in 3D visualization tool that allows users to preview Unreal Engine assets such as static meshes, skeletal meshes, materials, animations, and complete game worlds in an interactive OpenGL-based viewport with an ImGui user interface.

For detailed information about specific Snooper subsystems, see:
- Architecture and window management: [Snooper Architecture & Window](#5.1)
- Rendering pipeline and shaders: [Rendering Engine](#5.2)
- Scene state and management: [Scene State Management](#5.3)
- 3D models and geometry: [Model System](#5.4)
- Skeletal animations: [Animation System](#5.5)
- Camera controls: [Camera & Input](#5.6)
- User interface panels: [ImGui Interface](#5.7)

---

## What is Snooper?

Snooper is a standalone 3D viewer window that runs alongside FModel's main application window. It provides:

- **Real-time 3D rendering** using OpenGL with PBR (Physically Based Rendering) shaders.
- **Interactive ImGui interface** with multiple inspection panels (Outliner, Details, Timeline, Material Inspector, etc.).
- **Asset preview capabilities** for meshes, materials, skeletal animations, and entire game levels.
- **Multi-instance support** where a single mesh can be displayed multiple times with different transforms.
- **Socket attachment system** for hierarchical model relationships.
- **Animation playback** with timeline controls and prop attachments.

The name "Snooper" reflects its purpose: to "snoop" into game assets and provide an accurate preview of how they appear in-engine.

**Sources:** [FModel/Views/Snooper/Snooper.cs:19-234]()

---

## High-Level Architecture

The Snooper subsystem follows a clear separation of concerns between window management, rendering, and UI:

### Snooper System Components

```mermaid
graph TB
    subgraph "Main Application"
        CUE4ParseVM["CUE4ParseViewModel<br/>(Asset Manager)"]
        ThreadWorker["ThreadWorkerViewModel<br/>(Async Operations)"]
    end
    
    subgraph "Snooper Window (GameWindow)"
        Snooper["Snooper<br/>OpenTK GameWindow"]
        Framebuffer["FramebufferObject<br/>Off-screen Rendering"]
    end
    
    subgraph "Rendering Layer"
        Renderer["Renderer<br/>Scene Manager"]
        Camera["Camera<br/>FlyCam/Arcball"]
        Picking["PickingTexture<br/>Object Selection"]
        Shaders["Shaders<br/>default/outline/light/bone"]
    end
    
    subgraph "State Management"
        Options["Options<br/>Scene State"]
        Models["Models Dictionary"]
        Lights["Lights List"]
        Animations["Animations List"]
        Icons["Icons Dictionary"]
    end
    
    subgraph "UI Layer"
        SnimGui["SnimGui<br/>ImGui Controller"]
        ImGuiController["ImGuiController<br/>OpenTK Integration"]
        Windows["UI Windows<br/>Outliner/Details/Timeline/etc"]
    end
    
    CUE4ParseVM -->|TryLoadExport| Snooper
    ThreadWorker -->|Async Load| Renderer
    
    Snooper --> Framebuffer
    Snooper --> Renderer
    Snooper --> SnimGui
    
    Renderer --> Camera
    Renderer --> Picking
    Renderer --> Shaders
    Renderer --> Options
    
    Options --> Models
    Options --> Lights
    Options --> Animations
    Options --> Icons
    
    SnimGui --> ImGuiController
    SnimGui --> Windows
    SnimGui -->|Read/Write| Options
```

**Sources:** [FModel/Views/Snooper/Snooper.cs:19-60](), [FModel/Views/Snooper/Renderer.cs:45-80](), [FModel/Views/Snooper/SnimGui.cs:60-91](), [FModel/Views/Snooper/Options.cs:16-65]()

---

## Core Components

### Snooper (GameWindow)

The `Snooper` class is the top-level container, inheriting from OpenTK's `GameWindow`. It orchestrates the render loop, window lifecycle, and coordinates between the renderer and UI.

| Property | Type | Purpose |
|----------|------|---------|
| `Framebuffer` | `FramebufferObject` | Off-screen render target for viewport [FModel/Views/Snooper/Snooper.cs:21]() |
| `Renderer` | `Renderer` | Core 3D rendering engine [FModel/Views/Snooper/Snooper.cs:22]() |
| `_gui` | `SnimGui` | ImGui interface layer [FModel/Views/Snooper/Snooper.cs:24]() |

Key methods:
- `TryLoadExport()`: Entry point for loading assets from main application [FModel/Views/Snooper/Snooper.cs:37]().
- `WindowShouldClose()`: Controls window visibility and game loop [FModel/Views/Snooper/Snooper.cs:43]().
- `Run()`: Starts the render loop (called from main thread) [FModel/Views/Snooper/Snooper.cs:61]().

**Sources:** [FModel/Views/Snooper/Snooper.cs:19-70]()

### Renderer

The `Renderer` class manages the 3D scene, including models, lights, animations, and camera. It implements the rendering pipeline with multiple passes.

| Property | Type | Purpose |
|----------|------|---------|
| `CameraOp` | `Camera` | Camera position and viewing matrices [FModel/Views/Snooper/Renderer.cs:63]() |
| `Picking` | `PickingTexture` | Object selection via mouse click [FModel/Views/Snooper/Renderer.cs:64]() |
| `Options` | `Options` | Central scene state manager [FModel/Views/Snooper/Renderer.cs:65]() |
| `ShowSkybox` | `bool` | Toggle skybox rendering [FModel/Views/Snooper/Renderer.cs:56]() |
| `ShowGrid` | `bool` | Toggle grid plane rendering [FModel/Views/Snooper/Renderer.cs:57]() |
| `ShowLights` | `bool` | Toggle light gizmo rendering [FModel/Views/Snooper/Renderer.cs:58]() |
| `Color` | `VertexColor` | Vertex color visualization mode [FModel/Views/Snooper/Renderer.cs:61]() |

**Sources:** [FModel/Views/Snooper/Renderer.cs:45-115]()

### SnimGui

The `SnimGui` class provides the ImGui-based user interface layer. It manages multiple window panels and handles user interactions.

| Component | Purpose |
|-----------|---------|
| `Controller` | `ImGuiController` - OpenTK/ImGui integration [FModel/Views/Snooper/SnimGui.cs:62]() |
| `_swapper` | `Swap` - Modal dialog for material/animation swapping [FModel/Views/Snooper/SnimGui.cs:63]() |
| `_saver` | `Save` - Modal dialog for save operations [FModel/Views/Snooper/SnimGui.cs:64]() |

**Sources:** [FModel/Views/Snooper/SnimGui.cs:60-116]()

### Options

The `Options` class serves as the central state manager for the scene. It maintains the collections of objects and the selection state.

| Field/Property | Type | Purpose |
|----------------|------|---------|
| `Models` | `Dictionary<FGuid, UModel>` | All loaded models in the scene [FModel/Views/Snooper/Options.cs:23]() |
| `Textures` | `Dictionary<FGuid, Texture>` | Cache of loaded textures [FModel/Views/Snooper/Options.cs:24]() |
| `Lights` | `List<Light>` | Active point and spot lights [FModel/Views/Snooper/Options.cs:25]() |
| `Animations` | `List<Animation>` | Loaded skeletal animations [FModel/Views/Snooper/Options.cs:28]() |
| `Tracker` | `TimeTracker` | Logic for animation timing and playback [FModel/Views/Snooper/Options.cs:27]() |
| `SelectedModel`| `FGuid` | GUID of the currently active model [FModel/Views/Snooper/Options.cs:18]() |

**Sources:** [FModel/Views/Snooper/Options.cs:16-41]()

---

## Integration with Main Application

Snooper integrates with FModel's main application through `CUE4ParseViewModel`, which serves as the bridge between asset extraction and 3D visualization.

### Data Flow and Interaction

```mermaid
sequenceDiagram
    participant User
    participant MainWindow
    participant CUE4ParseVM
    participant Snooper
    participant Renderer
    participant Options
    
    User->>MainWindow: Double-click mesh asset
    MainWindow->>CUE4ParseVM: Extract(entry)
    
    alt Should Preview in 3D
        CUE4ParseVM->>Snooper: TryLoadExport(dummy, export)
        Snooper->>Renderer: Load(cancellation, dummy, export)
        Renderer->>Options: Add Models/Lights
        Snooper->>Snooper: Run()
        Snooper-->>User: Display 3D window
    end
    
    User->>Snooper: Press Z (animate)
    Snooper->>Snooper: WindowShouldClose(true, false)
    Note over Snooper, CUE4ParseVM: Waiting for animation extraction
    User->>MainWindow: Double-click animation
    CUE4ParseVM->>Renderer: Animate(animSequence)
    Renderer->>Options: AddAnimation(animation)
    Snooper->>Snooper: Run()
    Snooper-->>User: Resume 3D window with animation
```

**Sources:** [FModel/Views/Snooper/Renderer.cs:82-115](), [FModel/Views/Snooper/Renderer.cs:124-162](), [FModel/Views/Snooper/Snooper.cs:37-70]()

---

## Rendering Pipeline

The `Renderer.Render()` method executes multiple rendering passes each frame, coordinating the `Shader` programs and `FramebufferObject`.

| Pass | Description |
|------|-------------|
| **Background** | `GL.Clear` of the window and `Framebuffer` [FModel/Views/Snooper/Snooper.cs:125-127] |
| **Skybox/Grid** | Renders environmental helpers if enabled [FModel/Views/Snooper/Renderer.cs:252-257] |
| **Models** | Main geometry pass using `_shader` (PBR) [FModel/Views/Snooper/Renderer.cs:259-268] |
| **Lighting** | Light gizmos and calculations using `_light` [FModel/Views/Snooper/Renderer.cs:270-279] |
| **Debug/Selection**| Renders `_outline`, `_bone`, or `_collision` shaders [FModel/Views/Snooper/Renderer.cs:281-294] |
| **Picking** | Renders object IDs to `PickingTexture` for selection [FModel/Views/Snooper/Renderer.cs:296-299] |
| **UI** | `SnimGui.Render()` overlays the ImGui interface [FModel/Views/Snooper/Snooper.cs:134] |

**Sources:** [FModel/Views/Snooper/Snooper.cs:119-136](), [FModel/Views/Snooper/Renderer.cs:249-301]()

---

## Update Loop

The `Renderer.Update()` method is called every frame to update animations, handle input, and process keyboard commands.

1. **Animation Tracking**: Updates the `TimeTracker` and skeletal bone matrices [FModel/Views/Snooper/Renderer.cs:307-319]().
2. **Camera Update**: Processes `CameraOp.Modify` based on keyboard state [FModel/Views/Snooper/Renderer.cs:330]().
3. **Hotkeys**:
    - `Z`: Trigger animation wait state [FModel/Views/Snooper/Renderer.cs:332-337]().
    - `Space`: Toggle playback pause [FModel/Views/Snooper/Renderer.cs:338]().
    - `Delete`: Remove selected model [FModel/Views/Snooper/Renderer.cs:339]().
    - `Escape`: Close window and clear state [FModel/Views/Snooper/Renderer.cs:342]().

**Sources:** [FModel/Views/Snooper/Renderer.cs:303-345](), [FModel/Views/Snooper/Camera.cs:103-170]()

---

## Asset Type Support

Snooper supports loading various Unreal Engine asset types through the `Renderer.Load()` method:

| UObject Type | Action |
|--------------|-----------|
| `UStaticMesh` | Loads static geometry via `LoadStaticMesh` [FModel/Views/Snooper/Renderer.cs:89]() |
| `USkeletalMesh` | Loads animated mesh via `LoadSkeletalMesh` [FModel/Views/Snooper/Renderer.cs:92]() |
| `USkeleton` | Loads bone hierarchy via `LoadSkeleton` [FModel/Views/Snooper/Renderer.cs:95]() |
| `UMaterialInstance`| Loads material preview on a cube via `LoadMaterialInstance` [FModel/Views/Snooper/Renderer.cs:98]() |
| `UWorld` | Loads level geometry via `LoadWorld` [FModel/Views/Snooper/Renderer.cs:101]() |
| `UPaperSprite` | Loads 2D sprite via `LoadPaperSprite` [FModel/Views/Snooper/Renderer.cs:108]() |

**Sources:** [FModel/Views/Snooper/Renderer.cs:82-115]()

---

## Performance Considerations

Snooper implements several performance optimizations:

1. **Off-screen rendering**: Uses `FramebufferObject` to render to texture, allowing ImGui to overlay on top without re-rendering [FModel/Views/Snooper/Snooper.cs:126-132]().
2. **Texture Caching**: The `Options.Textures` dictionary prevents redundant loading of the same asset [FModel/Views/Snooper/Options.cs:192]().
3. **Selective Updates**: Only updates skeleton vertices when the Skeleton Tree is actually open [FModel/Views/Snooper/Renderer.cs:326]().
4. **Multisampling**: Uses `GL.Enable(EnableCap.Multisample)` and `TexImage2DMultisample` for anti-aliasing [FModel/Views/Snooper/Snooper.cs:104](), [FModel/Views/Snooper/Shading/Texture.cs:63]().

**Sources:** [FModel/Views/Snooper/Snooper.cs:100-136](), [FModel/Views/Snooper/Renderer.cs:303-345](), [FModel/Views/Snooper/Options.cs:189-210]()

---

# Page: Snooper Architecture & Window

# Snooper Architecture & Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Framework/ImGuiController.cs](FModel/Framework/ImGuiController.cs)
- [FModel/Views/Snooper/Camera.cs](FModel/Views/Snooper/Camera.cs)
- [FModel/Views/Snooper/Renderer.cs](FModel/Views/Snooper/Renderer.cs)
- [FModel/Views/Snooper/SnimGui.cs](FModel/Views/Snooper/SnimGui.cs)
- [FModel/Views/Snooper/Snooper.cs](FModel/Views/Snooper/Snooper.cs)

</details>



## Purpose and Scope

This document describes the architecture of the Snooper 3D viewer window, focusing on the window initialization, OpenTK integration, and the main render/update loop. The `Snooper` class serves as the primary container for the 3D visualization system, orchestrating the interaction between OpenGL rendering, ImGui UI, and the core rendering engine.

For information about the rendering pipeline and shader system, see [Rendering Engine](#5.2). For scene state management and model organization, see [Scene State Management](#5.3). For camera controls and input handling, see [Camera & Input](#5.6). For the ImGui interface panels, see [ImGui Interface](#5.7).

---

## Core Components Overview

The Snooper window architecture is built around three primary components:

| Component | Class | Purpose |
|-----------|-------|---------|
| **Window** | `Snooper` | OpenTK `GameWindow` subclass managing window lifecycle |
| **Rendering** | `Renderer` | Core 3D rendering engine managing models, lights, and scene |
| **UI** | `SnimGui` | ImGui-based UI layer providing inspector panels |
| **Framebuffer** | `FramebufferObject` | Off-screen render target for viewport display |

```mermaid
graph TB
    subgraph "Snooper Window (GameWindow)"
        SnooperClass["Snooper<br/>Main Window Class"]
        
        subgraph "Core Systems"
            Renderer["Renderer<br/>3D Engine"]
            SnimGui["SnimGui<br/>UI Layer"]
            Framebuffer["FramebufferObject<br/>Viewport Target"]
        end
        
        subgraph "Renderer Components"
            Options["Options<br/>Scene State"]
            CameraOp["Camera<br/>View Controller"]
            Picking["PickingTexture<br/>Object Selection"]
        end
        
        subgraph "SnimGui Components"
            ImGuiController["ImGuiController<br/>Input/Rendering"]
            FontSystem["Font System<br/>Normal/Bold/SemiBold"]
        end
    end
    
    SnooperClass -->|owns| Renderer
    SnooperClass -->|owns| SnimGui
    SnooperClass -->|owns| Framebuffer
    
    Renderer -->|owns| Options
    Renderer -->|owns| CameraOp
    Renderer -->|owns| Picking
    
    SnimGui -->|owns| ImGuiController
    ImGuiController -->|manages| FontSystem
    
    SnooperClass -->|inherits| GameWindow["OpenTK.GameWindow"]
```

**Sources:** [FModel/Views/Snooper/Snooper.cs:19-34](), [FModel/Views/Snooper/Renderer.cs:45-75](), [FModel/Views/Snooper/SnimGui.cs:60-91]()

---

## Snooper Class Structure

The `Snooper` class extends OpenTK's `GameWindow` and manages the complete lifecycle of the 3D viewer window.

### Class Definition and Members

```mermaid
classDiagram
    class Snooper {
        +FramebufferObject Framebuffer
        +Renderer Renderer
        -SnimGui _gui
        -bool _init
        +TryLoadExport(token, dummy, export) bool
        +WindowShouldClose(value, clear)
        +WindowShouldFreeze(value)
        +Run()
        #OnLoad()
        #OnRenderFrame(args)
        #OnUpdateFrame(e)
        #OnTextInput(e)
        #OnResize(e)
        #OnClosing(e)
        -ClearWhatHasBeenDrawn()
        -LoadWindowIcon()
        -CenterWindow()
    }
    
    class GameWindow {
        <<OpenTK>>
        +ClientSize
        +WindowPtr
        +KeyboardState
        +MouseState
        +IsVisible
        +CursorState
        +Run()
        +SwapBuffers()
    }
    
    class FramebufferObject {
        +Setup()
        +Bind()
        +BindMsaa()
        +GetPointer() IntPtr
        +WindowResized(width, height)
    }
    
    class Renderer {
        +Options
        +CameraOp
        +Picking
        +Load(token, dummy, export)
        +Setup()
        +Render()
        +Update(wnd, deltaSeconds)
        +Swap(material)
        +Animate(anim)
    }
    
    class SnimGui {
        +Controller
        +Render(snooper)
    }
    
    Snooper --|> GameWindow
    Snooper *-- FramebufferObject
    Snooper *-- Renderer
    Snooper *-- SnimGui
```

**Sources:** [FModel/Views/Snooper/Snooper.cs:19-234]()

---

## Window Initialization Sequence

The Snooper window initialization follows a two-phase approach: construction and OpenGL setup.

### Initialization Flow Diagram

```mermaid
sequenceDiagram
    participant App as Application
    participant Snooper as Snooper Window
    participant FB as FramebufferObject
    participant Renderer as Renderer
    participant GUI as SnimGui
    participant GL as OpenGL
    
    App->>Snooper: new Snooper(gwSettings, nwSettings)
    activate Snooper
    
    Snooper->>FB: new FramebufferObject(ClientSize)
    Snooper->>Renderer: new Renderer(width, height)
    activate Renderer
    Renderer->>Renderer: new Camera()
    Renderer->>Renderer: new PickingTexture(width, height)
    Renderer->>Renderer: new Options()
    Renderer->>Renderer: ShowSkybox = UserSettings
    deactivate Renderer
    
    Snooper->>GUI: new SnimGui(width, height)
    activate GUI
    GUI->>GUI: new ImGuiController(width, height)
    GUI->>GUI: Theme()
    deactivate GUI
    
    Snooper->>Snooper: _init = false
    deactivate Snooper
    
    App->>Snooper: TryLoadExport(token, dummy, export)
    Snooper->>Renderer: Load(token, dummy, export)
    Renderer->>Renderer: Load asset based on type
    Note over Renderer: UStaticMesh, USkeletalMesh,<br/>UWorld, etc.
    
    App->>Snooper: Run()
    Snooper->>Snooper: OnLoad()
    activate Snooper
    
    alt First time initialization
        Snooper->>Snooper: CenterWindow()
        Snooper->>Snooper: LoadWindowIcon()
        
        Snooper->>GL: Enable(Blend)
        Snooper->>GL: Enable(CullFace)
        Snooper->>GL: Enable(DepthTest)
        Snooper->>GL: Enable(Multisample)
        Snooper->>GL: BlendFunc(...)
        
        Snooper->>FB: Setup()
        Snooper->>Renderer: Setup()
        Renderer->>Renderer: Setup shaders, skybox, grid
        
        Snooper->>Snooper: _init = true
    else Already initialized
        Snooper->>Renderer: Options.SetupModelsAndLights()
    end
    
    deactivate Snooper
```

**Sources:** [FModel/Views/Snooper/Snooper.cs:28-112](), [FModel/Views/Snooper/Renderer.cs:67-114](), [FModel/Views/Snooper/SnimGui.cs:81-91]()

### OnLoad Implementation Details

The `OnLoad()` method initializes OpenGL state and rendering resources:

| OpenGL State | Configuration |
|--------------|---------------|
| **Clear Color** | Black (`Color4.Black`) |
| **Blending** | Enabled with `SrcAlpha`, `OneMinusSrcAlpha` |
| **Face Culling** | Enabled (back-face culling) |
| **Depth Testing** | Enabled for proper 3D rendering |
| **Multisampling** | Enabled for anti-aliasing |
| **Point Size** | Vertex program point size enabled |
| **Stencil Op** | Keep, Replace, Replace |

**Sources:** [FModel/Views/Snooper/Snooper.cs:88-112]()

---

## Render Loop Architecture

The Snooper window operates on a standard game loop pattern with separate render and update phases.

### Render and Update Cycle

```mermaid
graph TB
    Start["Game Loop Start"]
    
    subgraph "OnUpdateFrame(FrameEventArgs)"
        CheckVisible1["IsVisible?"]
        UpdateGUI["_gui.Controller.Update(this, delta)"]
        UpdateRenderer["Renderer.Update(this, delta)"]
        UpdateModels["Update Models, Animations"]
        UpdateCamera["CameraOp.Modify(keyboard, delta)"]
        HandleInput["Handle Input (Z, Space, Del, H, Esc)"]
    end
    
    subgraph "OnRenderFrame(FrameEventArgs)"
        CheckVisible2["IsVisible?"]
        ClearWindow["GL.Clear(ColorBufferBit | DepthBufferBit | StencilBufferBit)"]
        BindFB["Framebuffer.Bind()"]
        ClearViewport["GL.Clear(viewport background)"]
        RenderScene["Renderer.Render()"]
        RenderSkybox["Render Skybox (if enabled)"]
        RenderGrid["Render Grid (if enabled)"]
        RenderModels["Render Models with PBR"]
        RenderLights["Render Lights"]
        RenderOutline["Render Selected Model Outline"]
        RenderPicking["Picking.Render() (separate FBO)"]
        ResolveMSAA["Framebuffer.BindMsaa()"]
        UnbindFB["Framebuffer.Bind(0)"]
        RenderUI["_gui.Render(this)"]
        Swap["SwapBuffers()"]
    end
    
    Start --> CheckVisible1
    CheckVisible1 -->|No| CheckVisible2
    CheckVisible1 -->|Yes| UpdateGUI
    UpdateGUI --> UpdateRenderer
    UpdateRenderer --> UpdateModels
    UpdateModels --> UpdateCamera
    UpdateCamera --> HandleInput
    HandleInput --> CheckVisible2
    
    CheckVisible2 -->|No| Start
    CheckVisible2 -->|Yes| ClearWindow
    ClearWindow --> BindFB
    BindFB --> ClearViewport
    ClearViewport --> RenderScene
    RenderScene --> RenderSkybox
    RenderSkybox --> RenderGrid
    RenderGrid --> RenderModels
    RenderModels --> RenderLights
    RenderLights --> RenderOutline
    RenderOutline --> RenderPicking
    RenderPicking --> ResolveMSAA
    ResolveMSAA --> UnbindFB
    UnbindFB --> RenderUI
    RenderUI --> Swap
    Swap --> Start
```

**Sources:** [FModel/Views/Snooper/Snooper.cs:119-148](), [FModel/Views/Snooper/Renderer.cs:249-301]()

### Update Phase Implementation

The `OnUpdateFrame` method processes time-based updates and input:

```mermaid
flowchart TD
    OnUpdate["OnUpdateFrame(FrameEventArgs e)"]
    
    OnUpdate --> ImGuiUpdate["ImGuiController.Update(this, delta)"]
    OnUpdate --> RendererUpdate["Renderer.Update(this, delta)"]
    
    RendererUpdate --> AnimUpdate["Update Animations<br/>Options.Tracker.Update(deltaSeconds)"]
    AnimUpdate --> SkeletonUpdate["Update Skeleton Matrices<br/>Skeleton.UpdateAnimationMatrices()"]
    SkeletonUpdate --> ModelUpdate["Update All Models<br/>model.Update(Options)"]
    ModelUpdate --> CameraUpdate["CameraOp.Modify(keyboard, delta)"]
    
    CameraUpdate --> KeyZ{"Key Z?<br/>(Animate)"}
    CameraUpdate --> KeySpace{"Key Space?<br/>(Pause)"}
    CameraUpdate --> KeyDelete{"Key Delete?<br/>(Remove Model)"}
    CameraUpdate --> KeyH{"Key H?<br/>(Hide Window)"}
    CameraUpdate --> KeyEsc{"Key Esc?<br/>(Close Window)"}
    
    KeyZ -->|Yes| RemoveAnims["Options.RemoveAnimations()"]
    RemoveAnims --> AnimateMesh["Options.AnimateMesh(true)"]
    AnimateMesh --> CloseWindow1["WindowShouldClose(true, false)"]
    
    KeySpace -->|Yes| TogglePause["Tracker.IsPaused = !IsPaused"]
    KeyDelete -->|Yes| RemoveModel["Options.RemoveModel(SelectedModel)"]
    KeyH -->|Yes| CloseWindow2["WindowShouldClose(true, false)"]
    KeyEsc -->|Yes| CloseWindow3["WindowShouldClose(true, true)"]
```

**Sources:** [FModel/Views/Snooper/Renderer.cs:303-345](), [FModel/Views/Snooper/Snooper.cs:138-148]()

### Render Phase Implementation

The `OnRenderFrame` method executes the complete rendering pipeline:

**Rendering Stages:**

1. **Window Clear** - Clear the window's color, depth, and stencil buffers [FModel/Views/Snooper/Snooper.cs:125]()
2. **Bind Viewport FBO** - Redirect rendering to the off-screen framebuffer [FModel/Views/Snooper/Snooper.cs:126]()
3. **Viewport Clear** - Clear the viewport's buffers [FModel/Views/Snooper/Snooper.cs:127]()
4. **Scene Rendering** - Execute `Renderer.Render()` [FModel/Views/Snooper/Snooper.cs:129]():
   - Skybox rendering (conditional) [FModel/Views/Snooper/Renderer.cs:256]()
   - Grid rendering (conditional) [FModel/Views/Snooper/Renderer.cs:257]()
   - Model rendering with PBR shaders [FModel/Views/Snooper/Renderer.cs:266]()
   - Light gizmo rendering [FModel/Views/Snooper/Renderer.cs:282]()
   - Selected model outline rendering [FModel/Views/Snooper/Renderer.cs:288]()
   - Debug visualization (bones/collisions) [FModel/Views/Snooper/Renderer.cs:293-294]()
   - Picking texture rendering (separate FBO) [FModel/Views/Snooper/Renderer.cs:296]()
5. **MSAA Resolve** - Resolve multisampled framebuffer [FModel/Views/Snooper/Snooper.cs:131]()
6. **Unbind FBO** - Return to window framebuffer [FModel/Views/Snooper/Snooper.cs:132]()
7. **UI Rendering** - Render ImGui interface with `_gui.Render(this)` [FModel/Views/Snooper/Snooper.cs:134]()
8. **Buffer Swap** - Display the rendered frame [FModel/Views/Snooper/Snooper.cs:135]()

**Sources:** [FModel/Views/Snooper/Snooper.cs:119-136](), [FModel/Views/Snooper/Renderer.cs:249-301]()

---

## Window Lifecycle Management

The Snooper window implements several lifecycle control mechanisms for integration with the main FModel application.

### Window Control Methods

```mermaid
stateDiagram-v2
    [*] --> Hidden: Construction
    
    Hidden --> Visible: Run()
    Visible --> Hidden: WindowShouldClose(true, false)
    Visible --> Closed: WindowShouldClose(true, true)
    Visible --> Frozen: WindowShouldFreeze(true)
    Frozen --> Visible: WindowShouldFreeze(false)
    
    Hidden --> [*]: OnClosing()
    Closed --> [*]: OnClosing()
    
    note right of Hidden
        Window exists but not visible
        IsVisible = false
        GLFW.SetWindowShouldClose(true)
    end note
    
    note right of Visible
        Window running and rendering
        IsVisible = true
        GLFW.SetWindowShouldClose(false)
    end note
    
    note right of Frozen
        Window paused but visible
        Used during save operations
        IsVisible = true
    end note
    
    note right of Closed
        Camera speed reset to 1.0
        Renderer.Save() called
        Prepares for destruction
    end note
```

**Sources:** [FModel/Views/Snooper/Snooper.cs:43-70]()

### Window State Control API

| Method | Parameters | Purpose |
|--------|-----------|---------|
| `WindowShouldClose` | `value: bool`<br/>`clear: bool` | Controls window visibility and cleanup [FModel/Views/Snooper/Snooper.cs:43]() |
| `WindowShouldFreeze` | `value: bool` | Pauses/resumes game loop without hiding [FModel/Views/Snooper/Snooper.cs:55]() |
| `Run` | - | Starts the game loop and shows window [FModel/Views/Snooper/Snooper.cs:61]() |
| `TryLoadExport` | `token: CancellationToken`<br/>`dummy: UObject`<br/>`export: Lazy<UObject>` | Loads asset into renderer [FModel/Views/Snooper/Snooper.cs:37]() |

**WindowShouldClose Behavior:**

- When `clear = true`: Resets camera speed, calls `Renderer.Save()`, prepares for cleanup [FModel/Views/Snooper/Snooper.cs:47-48]()
- When `clear = false`: Simply hides the window for re-use [FModel/Views/Snooper/Snooper.cs:52]()
- Sets `GLFW.SetWindowShouldClose(WindowPtr, value)` to control game loop [FModel/Views/Snooper/Snooper.cs:51]()

**Sources:** [FModel/Views/Snooper/Snooper.cs:37-69]()

---

## OpenTK and OpenGL Integration

The Snooper window leverages OpenTK for OpenGL context management and window creation.

### ImGui Integration via OpenTK

The `ImGuiController` class bridges OpenTK events and ImGui rendering:

- **Font Loading**: Loads Segoe UI variants from Windows fonts folder [FModel/Framework/ImGuiController.cs:71-80]().
- **Shader Pipeline**: Compiles a specific shader for ImGui vertex data [FModel/Framework/ImGuiController.cs:137-168]().
- **Texture Management**: Recreates the font atlas as an OpenGL texture [FModel/Framework/ImGuiController.cs:190-204]().
- **Input Forwarding**: Maps OpenTK `Keys` to ImGui keys [FModel/Framework/ImGuiController.cs:326-363]().

**Sources:** [FModel/Framework/ImGuiController.cs:50-204](), [FModel/Framework/ImGuiController.cs:326-363]()

### Window Event Handling

The Snooper class overrides several GameWindow events:

| Event | Handler | Purpose |
|-------|---------|---------|
| `OnLoad` | `OnLoad()` | Initialize OpenGL state and resources [FModel/Views/Snooper/Snooper.cs:88]() |
| `OnRenderFrame` | `OnRenderFrame(FrameEventArgs)` | Execute render pipeline [FModel/Views/Snooper/Snooper.cs:119]() |
| `OnUpdateFrame` | `OnUpdateFrame(FrameEventArgs)` | Update logic and input [FModel/Views/Snooper/Snooper.cs:138]() |
| `OnTextInput` | `OnTextInput(TextInputEventArgs)` | Forward text to ImGui [FModel/Views/Snooper/Snooper.cs:150]() |
| `OnResize` | `OnResize(ResizeEventArgs)` | Update viewport and framebuffer sizes [FModel/Views/Snooper/Snooper.cs:159]() |
| `OnClosing` | `OnClosing(CancelEventArgs)` | Clean up on window close [FModel/Views/Snooper/Snooper.cs:171]() |

**OnResize Implementation:**

When the window is resized, three systems must be notified:

1. **OpenGL Viewport** - `GL.Viewport(0, 0, width, height)` [FModel/Views/Snooper/Snooper.cs:163]()
2. **Framebuffer** - `Framebuffer.WindowResized(width, height)` [FModel/Views/Snooper/Snooper.cs:165]()
3. **ImGui Controller** - `_gui.Controller.WindowResized(width, height)` [FModel/Views/Snooper/Snooper.cs:168]()

**Sources:** [FModel/Views/Snooper/Snooper.cs:150-175]()

---

## Asset Loading Integration

The Snooper window provides an entry point for loading Unreal Engine assets into the 3D viewer.

### TryLoadExport Method

```mermaid
sequenceDiagram
    participant App as ApplicationViewModel
    participant CUE4Parse as CUE4ParseViewModel
    participant Snooper as Snooper Window
    participant Renderer as Renderer
    participant Options as Options
    
    App->>CUE4Parse: Extract(entry)
    CUE4Parse->>CUE4Parse: Determine asset type
    CUE4Parse->>Snooper: TryLoadExport(token, dummy, export)
    
    Snooper->>Renderer: Load(token, dummy, export)
    activate Renderer
    
    Renderer->>Renderer: switch(dummy)
    
    alt UStaticMesh
        Renderer->>Renderer: LoadStaticMesh(st)
    else USkeletalMesh
        Renderer->>Renderer: LoadSkeletalMesh(sk)
    else USkeleton
        Renderer->>Renderer: LoadSkeleton(skel)
    else UMaterialInstance
        Renderer->>Renderer: LoadMaterialInstance(mi)
    else UWorld
        Renderer->>Renderer: LoadWorld(token, wd, Transform.Identity)
    else UBlueprintGeneratedClass
        Renderer->>Renderer: LoadJunoWorld(token, bp, Transform.Identity)
    else UPaperSprite
        Renderer->>Renderer: LoadPaperSprite(ps)
    end
    
    Renderer->>Renderer: SetupCamera()
    Renderer->>Options: Models.Count > 0?
    deactivate Renderer
    
    Options-->>Snooper: Model count
    Snooper-->>CUE4Parse: return success (count > 0)
    
    alt Success
        CUE4Parse->>Snooper: Run()
        Snooper->>Snooper: Start game loop
    else Failure
        CUE4Parse->>CUE4Parse: Log error
    end
```

**Sources:** [FModel/Views/Snooper/Snooper.cs:37-41](), [FModel/Views/Snooper/Renderer.cs:82-114]()

### Loading Different Asset Types

The `Renderer.Load()` method dispatches to specialized loaders based on asset type:

| Asset Type | Loader Method | Result |
|------------|---------------|--------|
| `UStaticMesh` | `LoadStaticMesh()` [FModel/Views/Snooper/Renderer.cs:89]() | Creates `StaticModel` |
| `USkeletalMesh` | `LoadSkeletalMesh()` [FModel/Views/Snooper/Renderer.cs:92]() | Creates `SkeletalModel` |
| `USkeleton` | `LoadSkeleton()` [FModel/Views/Snooper/Renderer.cs:95]() | Creates skeleton-only `SkeletalModel` |
| `UMaterialInstance` | `LoadMaterialInstance()` [FModel/Views/Snooper/Renderer.cs:98]() | Loads material on editor cube |
| `UWorld` | `LoadWorld()` [FModel/Views/Snooper/Renderer.cs:101]() | Loads entire level with actors |
| `UBlueprintGeneratedClass` | `LoadJunoWorld()` [FModel/Views/Snooper/Renderer.cs:104]() | Loads Fortnite Juno worlds |
| `UPaperSprite` | `LoadPaperSprite()` [FModel/Views/Snooper/Renderer.cs:108]() | Creates sprite as `StaticModel` |

**Sources:** [FModel/Views/Snooper/Renderer.cs:82-114]()

---

## Refresh Rate Detection

The Snooper window implements display refresh rate detection for optimal frame timing.

### GetMaxRefreshFrequency

The static method `GetMaxRefreshFrequency()` queries Windows API `user32.dll` via P/Invoke to determine the maximum refresh rate supported by the user's display [FModel/Views/Snooper/Snooper.cs:221-233]():

```mermaid
flowchart LR
    Start["GetMaxRefreshFrequency()"]
    Init["Initialize rf = 60<br/>Create DEVMODE struct<br/>i = 0"]
    
    Loop{"EnumDisplaySettings<br/>(null, i, ref vDevMode)"}
    Compare["rf = Math.Max(rf, vDevMode.dmDisplayFrequency)"]
    Increment["i++"]
    Return["return rf"]
    
    Start --> Init
    Init --> Loop
    Loop -->|true| Compare
    Compare --> Increment
    Increment --> Loop
    Loop -->|false| Return
```

This method is used to create `GameWindowSettings` with appropriate update frequency for smooth rendering without tearing.

**Sources:** [FModel/Views/Snooper/Snooper.cs:177-233]()

---

# Page: Rendering Engine

# Rendering Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Resources/default.frag](FModel/Resources/default.frag)
- [FModel/Resources/default.vert](FModel/Resources/default.vert)
- [FModel/Resources/outline.vert](FModel/Resources/outline.vert)
- [FModel/Resources/picking.vert](FModel/Resources/picking.vert)
- [FModel/Views/Snooper/Buffers/BufferObject.cs](FModel/Views/Snooper/Buffers/BufferObject.cs)
- [FModel/Views/Snooper/Buffers/PickingTexture.cs](FModel/Views/Snooper/Buffers/PickingTexture.cs)
- [FModel/Views/Snooper/Buffers/VertexArrayObject.cs](FModel/Views/Snooper/Buffers/VertexArrayObject.cs)
- [FModel/Views/Snooper/Camera.cs](FModel/Views/Snooper/Camera.cs)
- [FModel/Views/Snooper/Renderer.cs](FModel/Views/Snooper/Renderer.cs)
- [FModel/Views/Snooper/SnimGui.cs](FModel/Views/Snooper/SnimGui.cs)
- [FModel/Views/Snooper/Snooper.cs](FModel/Views/Snooper/Snooper.cs)

</details>



## Purpose and Scope

The Rendering Engine is the core subsystem responsible for orchestrating all 3D visualization in FModel's Snooper viewer. It manages the OpenGL rendering pipeline, shader programs, rendering passes, and coordinates with the scene state to produce the final rendered output. The `Renderer` class serves as the central orchestrator that ties together models, materials, lights, camera, and various visual effects.

---

## Architecture Overview

The Rendering Engine sits at the center of the 3D viewer, coordinating between the scene state, shaders, and rendering pipeline. It is hosted within the `Snooper` class, which manages the `GameWindow` lifecycle and the main render loop.

### System Entity Map
This diagram bridges the conceptual rendering stages to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "Window & Loop [FModel/Views/Snooper/Snooper.cs]"
        Snooper["Snooper : GameWindow"]
        OnRender["OnRenderFrame()"]
        OnUpdate["OnUpdateFrame()"]
    end

    subgraph "Core Orchestration [FModel/Views/Snooper/Renderer.cs]"
        Renderer["Renderer Class"]
        Load["Load() - Asset Entry"]
        Render["Render() - Pipeline"]
        Update["Update() - State"]
    end
    
    subgraph "Shader Management [FModel/Views/Snooper/Shading/]"
        Shader["Shader Class"]
        DefFrag["default.frag (PBR)"]
        DefVert["default.vert (VS)"]
        PickVert["picking.vert"]
    end
    
    subgraph "Buffers & Textures [FModel/Views/Snooper/Buffers/]"
        FBO["FramebufferObject"]
        VAO["VertexArrayObject"]
        VBO["BufferObject"]
        PickingTex["PickingTexture"]
    end

    Snooper --> Renderer
    Snooper --> FBO
    Renderer --> Shader
    Renderer --> PickingTex
    Shader --> DefFrag
    Shader --> DefVert
    VAO --> VBO
```
**Sources:** [FModel/Views/Snooper/Snooper.cs:19-35](), [FModel/Views/Snooper/Renderer.cs:45-80](), [FModel/Views/Snooper/Buffers/BufferObject.cs:6-10]()

---

## Core Components

### Renderer Class
The `Renderer` class [FModel/Views/Snooper/Renderer.cs:45]() is the primary orchestrator. It maintains references to all rendering resources and coordinates the rendering pipeline.

| Component | Type | Purpose |
|-----------|------|---------|
| `CameraOp` | `Camera` | Manages view and projection matrices [FModel/Views/Snooper/Renderer.cs:63]() |
| `Picking` | `PickingTexture` | Handles object selection via mouse [FModel/Views/Snooper/Renderer.cs:64]() |
| `Options` | `Options` | Central scene state manager [FModel/Views/Snooper/Renderer.cs:65]() |
| `_shader` | `Shader` | Main PBR lighting shader [FModel/Views/Snooper/Renderer.cs:49]() |
| `_outline` | `Shader` | Selection outline shader [FModel/Views/Snooper/Renderer.cs:50]() |
| `_bone` | `Shader` | Skeleton visualization shader [FModel/Views/Snooper/Renderer.cs:52]() |

### Vertex Color Modes
The renderer supports multiple vertex color visualization modes defined in the `VertexColor` enum [FModel/Views/Snooper/Renderer.cs:36-43](). These are passed to the shader via the `bVertexColors` uniform array [FModel/Resources/default.frag:95]().

---

## Rendering Pipeline

The `Snooper.OnRenderFrame` method [FModel/Views/Snooper/Snooper.cs:119-136]() orchestrates the high-level frame flow, while `Renderer.Render` [FModel/Views/Snooper/Renderer.cs:249-301]() handles the internal 3D passes.

### Frame Execution Flow
```mermaid
sequenceDiagram
    participant S as Snooper
    participant F as FramebufferObject
    participant R as Renderer
    participant P as PickingTexture
    participant G as SnimGui

    S->>S: ClearWindow()
    S->>F: Bind()
    S->>S: ClearViewport()
    S->>R: Render()
    activate R
    R->>R: RenderSkybox/Grid
    R->>R: RenderModels (Default Shader)
    R->>R: RenderLights
    R->>R: RenderDebug (Bones/Collisions)
    R->>R: RenderOutline
    deactivate R
    S->>F: BindMsaa()
    S->>F: Bind(0) [Window Default]
    S->>R: Picking.Render()
    R->>P: Render(view, proj, models)
    S->>G: Render(Snooper)
    S->>S: SwapBuffers()
```
**Sources:** [FModel/Views/Snooper/Snooper.cs:119-136](), [FModel/Views/Snooper/Renderer.cs:249-301](), [FModel/Views/Snooper/Buffers/PickingTexture.cs:57-75]()

### Pass Details

#### Main Model Pass
[FModel/Views/Snooper/Renderer.cs:257-266]()
Iterates through all visible models in `Options.Models`. It sets uniforms for the `VertexColor` mode and calls `model.Render(_shader)`.

#### Picking Pass
[FModel/Views/Snooper/Buffers/PickingTexture.cs:57-75]()
A specialized pass using the `picking` shader. It renders each model to an off-screen `Rgba32ui` texture where the color represents the model's `FGuid`.
- `uA`, `uB`, `uC`, `uD` uniforms are set to the four parts of the `FGuid` [FModel/Views/Snooper/Buffers/PickingTexture.cs:65-68]().
- Selection is performed via `ReadPixel` which reads the `ColorAttachment0` at the mouse coordinates [FModel/Views/Snooper/Buffers/PickingTexture.cs:83-99]().

---

## Shader System

FModel uses GLSL 4.60 shaders [FModel/Resources/default.frag:1]().

### Shader Implementation Mapping
| Feature | Code Entity | Implementation Detail |
|---------|-------------|-----------------------|
| **PBR Lighting** | `default.frag` | Implements Schlick Fresnel, GGX Distribution, and Smith Geometry [FModel/Resources/default.frag:127-146](). |
| **Animation** | `default.vert` | Skeletal skinning using `BoneMatrices` and `RestBoneMatrices` SSBOs [FModel/Resources/default.vert:15-22](). |
| **Instancing** | `default.vert` | Uses `vInstanceMatrix` (location 9) for hardware instancing [FModel/Resources/default.vert:11](). |
| **Morph Targets** | `default.vert` | Interpolates `vPos` and `vMorphTargetPos` based on `uMorphTime` [FModel/Resources/default.vert:52](). |
| **Selection** | `outline.vert` | Expands geometry along normals based on distance to camera to create a consistent outline [FModel/Resources/outline.vert:30-35](). |

### Default Shader Uniforms
The `default.frag` shader expects a `Parameters` struct [FModel/Resources/default.frag:35-49]() containing:
- `Diffuse`, `Normals`, `SpecularMasks`, `Emissive` texture arrays (up to `MAX_UV_COUNT`).
- `AoParams` for Ambient Occlusion with optional color boosting.
- `RoughnessMin`/`Max` for remapping specular mask values.

**Sources:** [FModel/Resources/default.frag:35-49](), [FModel/Resources/default.vert:59-83]()

---

## Buffer and Vertex Management

The engine uses a generic `BufferObject<T>` and `VertexArrayObject` to manage GPU memory.

### Data Flow to GPU
```mermaid
graph LR
    subgraph "CPU Memory"
        Mesh["Mesh Data<br/>(Positions, UVs, etc)"]
        Bones["Bone Matrices<br/>(Matrix4x4[])"]
    end

    subgraph "GPU Buffers [FModel/Views/Snooper/Buffers/]"
        VBO["BufferObject (ArrayBuffer)"]
        EBO["BufferObject (ElementArrayBuffer)"]
        SSBO["BufferObject (ShaderStorageBuffer)"]
    end

    subgraph "Vertex Specification"
        VAO["VertexArrayObject"]
    end

    Mesh --> VBO
    Mesh --> EBO
    Bones --> SSBO
    VBO --> VAO
    EBO --> VAO
    VAO --> Shader["Shader Program"]
    SSBO --> Shader
```
**Sources:** [FModel/Views/Snooper/Buffers/BufferObject.cs:23-33](), [FModel/Views/Snooper/Buffers/VertexArrayObject.cs:13-22](), [FModel/Resources/default.vert:15-22]()

### Key Classes
- **BufferObject<T>**: Wraps `GL.GenBuffer`. Supports `StaticDraw` for geometry and `DynamicDraw` for frequently updated data like bone matrices [FModel/Views/Snooper/Buffers/BufferObject.cs:23-33]().
- **VertexArrayObject**: Manages vertex attribute pointers. It includes a specialized `BindInstancing` method to set up attribute divisors for instance matrices [FModel/Views/Snooper/Buffers/VertexArrayObject.cs:49-69]().
- **FramebufferObject**: Manages the main viewport rendering target, supporting MSAA (Multi-Sample Anti-Aliasing) [FModel/Views/Snooper/Snooper.cs:131]().

---

## Asset Loading Pipeline

The `Renderer.Load` method [FModel/Views/Snooper/Renderer.cs:82-114]() serves as the entry point for 3D visualization. It branches based on the `UObject` type (e.g., `UStaticMesh`, `USkeletalMesh`, `UWorld`).

### Loading Logic
1. **Mesh Loading**: Converts `CUE4Parse` exports into Snooper-compatible `UModel` types (e.g., `StaticModel`, `SkeletalModel`) [FModel/Views/Snooper/Renderer.cs:89-94]().
2. **World Loading**: `LoadWorld` parses `UWorld` exports, iterating through actors to populate the scene with meshes and lights [FModel/Views/Snooper/Renderer.cs:101-103]().
3. **Camera Setup**: After loading, `SetupCamera()` calculates the bounding box of the scene to position the camera appropriately [FModel/Views/Snooper/Renderer.cs:113]().

**Sources:** [FModel/Views/Snooper/Renderer.cs:82-114](), [FModel/Views/Snooper/Camera.cs:38-52]()

---

# Page: Scene State Management

# Scene State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Views/Snooper/Models/Socket.cs](FModel/Views/Snooper/Models/Socket.cs)
- [FModel/Views/Snooper/Options.cs](FModel/Views/Snooper/Options.cs)
- [FModel/Views/Snooper/Shading/Material.cs](FModel/Views/Snooper/Shading/Material.cs)
- [FModel/Views/Snooper/Shading/Texture.cs](FModel/Views/Snooper/Shading/Texture.cs)
- [FModel/Views/Snooper/Shading/TextureHelper.cs](FModel/Views/Snooper/Shading/TextureHelper.cs)
- [FModel/Views/Snooper/Transform.cs](FModel/Views/Snooper/Transform.cs)

</details>



This page documents the `Options` class in FModel's 3D viewer (Snooper), which serves as the central scene state manager. The `Options` class maintains all scene state including models, lights, animations, textures, selections, and their relationships. It acts as the authoritative source of truth for what objects exist in the scene and how they should be rendered.

Related pages: For model structure details, see [5.4](). For animation system details, see [5.5](). For rendering pipeline integration, see [5.2]().

## Options Class Overview

The `Options` class [FModel/Views/Snooper/Options.cs:16-70]() is instantiated by the `Renderer` and manages all scene state. It provides:

- **Model Management**: Dictionary-based storage and lifecycle management for all loaded models [FModel/Views/Snooper/Options.cs:23]().
- **Selection Tracking**: Current model, section, morph target, and animation selection [FModel/Views/Snooper/Options.cs:18-21]().
- **Resource Caching**: Textures indexed by GUID to avoid redundant decoding [FModel/Views/Snooper/Options.cs:24]().
- **Light Management**: List of all scene lights (point lights, spot lights) [FModel/Views/Snooper/Options.cs:25]().
- **Animation Control**: Animation sequences and playback timing via `TimeTracker` [FModel/Views/Snooper/Options.cs:27-28]().
- **UI Icons**: Pre-loaded texture icons for the ImGui interface [FModel/Views/Snooper/Options.cs:30]().

**Options Class Structure**

```mermaid
graph TB
    Options["Options"]
    
    subgraph "State Variables"
        SelectedModel["SelectedModel: FGuid"]
        SelectedSection["SelectedSection: int"]
        SelectedMorph["SelectedMorph: int"]
        SelectedAnimation["SelectedAnimation: int"]
    end
    
    subgraph "Resource Collections"
        Models["Models: Dictionary&lt;FGuid, UModel&gt;"]
        Textures["Textures: Dictionary&lt;FGuid, Texture&gt;"]
        Lights["Lights: List&lt;Light&gt;"]
        Animations["Animations: List&lt;Animation&gt;"]
        Icons["Icons: Dictionary&lt;string, Texture&gt;"]
    end
    
    subgraph "Animation System"
        Tracker["Tracker: TimeTracker"]
    end
    
    Options --> SelectedModel
    Options --> SelectedSection
    Options --> SelectedMorph
    Options --> SelectedAnimation
    
    Options --> Models
    Options --> Textures
    Options --> Lights
    Options --> Animations
    Options --> Icons
    Options --> Tracker
```

Sources: [FModel/Views/Snooper/Options.cs:16-70]()

## Core Data Structures

### Collection Types

The `Options` class maintains five primary collections [FModel/Views/Snooper/Options.cs:23-30]():

| Collection | Type | Key/Index | Purpose |
|------------|------|-----------|---------|
| `Models` | `Dictionary<FGuid, UModel>` | `FGuid` (LightingGuid or custom) | All loaded models in the scene |
| `Textures` | `Dictionary<FGuid, Texture>` | `FGuid` (texture's LightingGuid) | Decoded texture cache to avoid redundant processing |
| `Lights` | `List<Light>` | List index | Point lights and spot lights in the scene |
| `Animations` | `List<Animation>` | List index | Currently loaded animation sequences |
| `Icons` | `Dictionary<string, Texture>` | String name | Pre-loaded UI icons (material, cube, light, etc.) |

### Icons Dictionary

The `Icons` dictionary [FModel/Views/Snooper/Options.cs:43-65]() contains pre-loaded textures used throughout the ImGui interface:

| Icon Key | Purpose |
|----------|---------|
| `"material"` | Material inspector icon |
| `"square"`, `"square_off"` | Grid toggle button |
| `"cube"`, `"cube_off"` | Skybox toggle button |
| `"light"`, `"light_off"` | Lights toggle button |
| `"noimage"` | Placeholder when texture is missing |
| `"checker"` | Checkerboard pattern for UV visualization |
| `"pointlight"`, `"spotlight"` | Light gizmo icons |
| `"link_on"`, `"link_off"`, `"link_has"` | Attachment state icons |
| `"tl_play"`, `"tl_pause"`, `"tl_rewind"`, etc. | Timeline control icons |

## Selection State Management

The `Options` class tracks four independent selection states [FModel/Views/Snooper/Options.cs:18-21]():

| State Variable | Type | Description |
|----------------|------|-------------|
| `SelectedModel` | `FGuid` | GUID of the currently selected model (or `Guid.Empty` if none) |
| `SelectedSection` | `int` | Index of the selected material section on the current model |
| `SelectedMorph` | `int` | Index of the selected morph target |
| `SelectedAnimation` | `int` | Index of the selected animation in the Animations list |

### Selection Methods

**SelectModel(FGuid guid)**

The `SelectModel` method [FModel/Views/Snooper/Options.cs:87-104]() handles model selection:

1. Unselects the previous model by setting `model.IsSelected = false` [FModel/Views/Snooper/Options.cs:91]().
2. If the new GUID is valid and exists, sets `model.IsSelected = true` and updates `SelectedModel` [FModel/Views/Snooper/Options.cs:98-99]().
3. Resets `SelectedSection` and `SelectedMorph` to 0 [FModel/Views/Snooper/Options.cs:102-103]().

```mermaid
graph TD
    SelectModel["SelectModel(guid)"]
    
    UnsetPrevious["if TryGetModel(out model)<br/>model.IsSelected = false"]
    CheckValid["if TryGetModel(guid, out model)"]
    SetSelected["model.IsSelected = true<br/>SelectedModel = guid"]
    SetEmpty["SelectedModel = Guid.Empty"]
    ResetIndices["SelectedSection = 0<br/>SelectedMorph = 0"]
    
    SelectModel --> UnsetPrevious
    UnsetPrevious --> CheckValid
    CheckValid -->|Valid| SetSelected
    CheckValid -->|Invalid| SetEmpty
    SetSelected --> ResetIndices
    SetEmpty --> ResetIndices
```

Sources: [FModel/Views/Snooper/Options.cs:87-104]()

**SelectSection(int index)**

Sets `SelectedSection` to the given index [FModel/Views/Snooper/Options.cs:178-181](). Used when clicking on a material section in the Details panel.

**SelectMorph(int index, SkeletalModel model)**

Updates morph target selection [FModel/Views/Snooper/Options.cs:183-187]():
1. Sets `SelectedMorph = index` [FModel/Views/Snooper/Options.cs:185]().
2. Calls `model.UpdateMorph(SelectedMorph)` to apply the morph target deformation [FModel/Views/Snooper/Options.cs:186]().

**SelectAnimation(int animation)**

Sets `SelectedAnimation` to the given index [FModel/Views/Snooper/Options.cs:106-109]().

## Model Management

### Model Lifecycle

**Setup Process**

The `SetupModelsAndLights` method [FModel/Views/Snooper/Options.cs:72-85]() is called to initialize OpenGL resources:

1. Iterates through all models in `Models.Values` [FModel/Views/Snooper/Options.cs:74]().
2. For each model where `model.IsSetup == false`, calls `model.Setup(this)` [FModel/Views/Snooper/Options.cs:77]().
3. Repeats the same process for all lights in the `Lights` list [FModel/Views/Snooper/Options.cs:80-84]().

This lazy initialization allows models to be added to the scene before the OpenGL context is ready.

**Removing Models**

The `RemoveModel` method [FModel/Views/Snooper/Options.cs:111-119]() handles model removal:

```mermaid
graph TD
    RemoveModel["RemoveModel(guid)"]
    TryGet["if !TryGetModel(guid, out model)<br/>return"]
    DetachChildren["DetachAndRemoveModels(model, true)"]
    Dispose["model.Dispose()"]
    RemoveFromDict["Models.Remove(guid)"]
    
    RemoveModel --> TryGet
    TryGet -->|Found| DetachChildren
    DetachChildren --> Dispose
    Dispose --> RemoveFromDict
```

Sources: [FModel/Views/Snooper/Options.cs:111-119]()

### Attachment System Management

The `DetachAndRemoveModels` method [FModel/Views/Snooper/Options.cs:121-145]() handles the complex dependency graph between models:

1. **Iterate through sockets**: For each socket on the model, check `socket.AttachedModels` [FModel/Views/Snooper/Options.cs:125]().
2. **Detach or remove children**: 
   - If the attached model is a prop (`model.IsProp`), recursively remove it [FModel/Views/Snooper/Options.cs:134]().
   - Otherwise, if `detach == true`, detach the child but keep it in the scene [FModel/Views/Snooper/Options.cs:136]().
3. **Remove virtual sockets**: Sockets created dynamically (e.g., from animations) are disposed and removed [FModel/Views/Snooper/Options.cs:139-144]().

This ensures that when a parent model is removed, all dependent models are properly cleaned up without leaving dangling references.

Sources: [FModel/Views/Snooper/Options.cs:121-145]()

## Texture Management

### Texture Caching System

The `TryGetTexture` method [FModel/Views/Snooper/Options.cs:189-210]() implements a GUID-based texture cache to avoid redundant decoding:

**Texture Loading Flow**

```mermaid
graph TD
    TryGetTexture["TryGetTexture(UTexture o, bool fix, out Texture texture)"]
    
    CheckCache["guid = o.LightingGuid<br/>if Textures.TryGetValue(guid, out texture)<br/>return texture != null"]
    
    FormatCheck["if o.Format == EPixelFormat.PF_BC6H<br/>return false"]
    
    DecodeSwitch["switch (o)"]
    Texture2D["UTexture2D<br/>texture2D.Decode()"]
    Texture2DArray["UTexture2DArray<br/>texture2DArray.DecodeTextureArray()?.FirstOrDefault()"]
    GenericDecode["default<br/>o.Decode()"]
    
    CreateTexture["texture = new Texture(bitmap.ToSkBitmap(), o)"]
    ApplyFix["if (fix)<br/>TextureHelper.FixChannels(_game, texture)"]
    CacheTexture["Textures[guid] = texture"]
    ReturnSuccess["return texture != null"]
    
    TryGetTexture --> CheckCache
    CheckCache -->|Not Cached| FormatCheck
    FormatCheck -->|Supported| DecodeSwitch
    DecodeSwitch --> Texture2D
    DecodeSwitch --> Texture2DArray
    DecodeSwitch --> GenericDecode
    
    Texture2D --> CreateTexture
    Texture2DArray --> CreateTexture
    GenericDecode --> CreateTexture
    
    CreateTexture --> ApplyFix
    ApplyFix --> CacheTexture
    CacheTexture --> ReturnSuccess
```

Sources: [FModel/Views/Snooper/Options.cs:189-210]()

### Game-Specific Channel Fixes

The `TextureHelper.FixChannels` method [FModel/Views/Snooper/Shading/TextureHelper.cs:12-72]() applies game-specific texture channel swizzling for specular mask textures. Different games store roughness and metallic in different channels:

| Game | R Channel | G Channel | B Channel | Swizzle Applied |
|------|-----------|-----------|-----------|-----------------|
| Standard | Specular | Metallic | Roughness | None |
| MULTIVERSUS, TSLGAME, etc. | AO/Other | Roughness | Metallic | R, B, G, A [FModel/Views/Snooper/Shading/TextureHelper.cs:28-34]() |
| SHOOTERGAME, DIVINEKNOCKOUT | Metallic | Roughness | AO/Other | B, R, G, A [FModel/Views/Snooper/Shading/TextureHelper.cs:45-51]() |
| CCFF7R, ABINFINITE | Roughness | Metallic | AO/Other | B, G, R, A [FModel/Views/Snooper/Shading/TextureHelper.cs:61-67]() |

This ensures correct PBR rendering regardless of the source game's material conventions.

Sources: [FModel/Views/Snooper/Options.cs:189-210](), [FModel/Views/Snooper/Shading/TextureHelper.cs:12-72]()

## Animation Management

### TimeTracker and Animation List

The `Options` class maintains animation state through two components:

- **Tracker** [FModel/Views/Snooper/Options.cs:27](): A `TimeTracker` instance that manages playback time, pause state, and time multiplier.
- **Animations** [FModel/Views/Snooper/Options.cs:28](): A `List<Animation>` containing all loaded animation sequences.

### Adding Animations

The `AddAnimation` method [FModel/Views/Snooper/Options.cs:147-150]() simply adds an animation to the list:

```csharp
public void AddAnimation(Animation animation)
{
    Animations.Add(animation);
}
```

### Removing Animations

The `RemoveAnimations` method [FModel/Views/Snooper/Options.cs:152-176]() performs comprehensive cleanup:

**Animation Removal Flow**

```mermaid
graph TD
    RemoveAnimations["RemoveAnimations()"]
    
    ResetTracker["Tracker.Reset()<br/>SelectedAnimation = 0"]
    
    IterateAnims["foreach animation in Animations"]
    IterateModels["foreach guid in animation.AttachedModels"]
    GetModel["if TryGetModel(guid, out model) && model is SkeletalModel"]
    ResetSkeleton["model.Skeleton.ResetAnimatedData(true)"]
    DetachProps["DetachAndRemoveModels(model, false)"]
    DisposeAnim["animation.Dispose()"]
    
    RemoveProps["foreach model in Models<br/>if model.IsProp<br/>RemoveModel(guid)"]
    
    ClearList["Animations.Clear()"]
    
    RemoveAnimations --> ResetTracker
    ResetTracker --> IterateAnims
    IterateAnims --> IterateModels
    IterateModels --> GetModel
    GetModel --> ResetSkeleton
    ResetSkeleton --> DetachProps
    DetachProps --> DisposeAnim
    DisposeAnim --> RemoveProps
    RemoveProps --> ClearList
```

Sources: [FModel/Views/Snooper/Options.cs:152-176]()

The method:
1. Resets the `TimeTracker` and selection index [FModel/Views/Snooper/Options.cs:154-155]().
2. For each animation, resets skeletal animation data and detaches prop models [FModel/Views/Snooper/Options.cs:164-165]().
3. Disposes all animation resources [FModel/Views/Snooper/Options.cs:168]().
4. Removes all prop models from the scene [FModel/Views/Snooper/Options.cs:171-173]().
5. Clears the `Animations` list [FModel/Views/Snooper/Options.cs:175]().

## Helper Methods

### Model and Section Accessors

The `Options` class provides several accessor methods for safe retrieval of scene objects:

| Method | Returns | Description |
|--------|---------|-------------|
| `TryGetModel(out UModel model)` | `bool` | Gets the currently selected model [FModel/Views/Snooper/Options.cs:212]() |
| `TryGetModel(FGuid guid, out UModel model)` | `bool` | Gets a model by GUID [FModel/Views/Snooper/Options.cs:213]() |
| `TryGetSection(out Section section)` | `bool` | Gets the selected section of the selected model [FModel/Views/Snooper/Options.cs:215]() |
| `TryGetSection(FGuid guid, out Section section)` | `bool` | Gets the selected section of a specific model [FModel/Views/Snooper/Options.cs:216-225]() |

Sources: [FModel/Views/Snooper/Options.cs:212-231]()

### Game-Specific Logic

**SkipEmissive()** [FModel/Views/Snooper/Options.cs:246-253]()

Returns `true` for games that overuse emissive materials, preventing washed-out rendering:

```csharp
public bool SkipEmissive()
{
    return _game switch
    {
        "LIESOFP" => true,
        _ => false,
    };
}
```

Sources: [FModel/Views/Snooper/Options.cs:246-253]()

## Scene State Transitions

### Model Selection and Section Display

```mermaid
stateDiagram-v2
    [*] --> NoSelection: "SelectModel(Guid.Empty)"
    NoSelection --> ModelSelected: "SelectModel(validGuid)"
    ModelSelected --> SectionSelected: "SelectSection(index)"
    SectionSelected --> MorphSelected: "SelectMorph(index, model)"
    
    ModelSelected --> ModelSelected: "SelectModel(differentGuid)"
    SectionSelected --> SectionSelected: "SelectSection(differentIndex)"
    MorphSelected --> MorphSelected: "SelectMorph(differentIndex)"
    
    ModelSelected --> NoSelection: "RemoveModel(selectedGuid)"
    SectionSelected --> NoSelection: "RemoveModel(selectedGuid)"
    MorphSelected --> NoSelection: "RemoveModel(selectedGuid)"
    
    state ModelSelected {
        [*] --> model.IsSelected=true
        model.IsSelected=true --> SelectedModel=guid
    }
    
    state SectionSelected {
        [*] --> SelectedSection=index
    }
    
    state MorphSelected {
        [*] --> SelectedMorph=index
        SelectedMorph=index --> model.UpdateMorph
    }
```

Sources: [FModel/Views/Snooper/Options.cs:87-104](), [FModel/Views/Snooper/Options.cs:178-187]()

---

# Page: Model System

# Model System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Resources/bone.frag](FModel/Resources/bone.frag)
- [FModel/Resources/bone.vert](FModel/Resources/bone.vert)
- [FModel/Resources/collision.vert](FModel/Resources/collision.vert)
- [FModel/Resources/grid.vert](FModel/Resources/grid.vert)
- [FModel/Resources/spline.vert](FModel/Resources/spline.vert)
- [FModel/Views/Snooper/Models/Collision.cs](FModel/Views/Snooper/Models/Collision.cs)
- [FModel/Views/Snooper/Models/Grid.cs](FModel/Views/Snooper/Models/Grid.cs)
- [FModel/Views/Snooper/Models/Morph.cs](FModel/Views/Snooper/Models/Morph.cs)
- [FModel/Views/Snooper/Models/Section.cs](FModel/Views/Snooper/Models/Section.cs)
- [FModel/Views/Snooper/Models/SkeletalModel.cs](FModel/Views/Snooper/Models/SkeletalModel.cs)
- [FModel/Views/Snooper/Models/Skybox.cs](FModel/Views/Snooper/Models/Skybox.cs)
- [FModel/Views/Snooper/Models/Socket.cs](FModel/Views/Snooper/Models/Socket.cs)
- [FModel/Views/Snooper/Models/SplineModel.cs](FModel/Views/Snooper/Models/SplineModel.cs)
- [FModel/Views/Snooper/Models/StaticModel.cs](FModel/Views/Snooper/Models/StaticModel.cs)
- [FModel/Views/Snooper/Models/UModel.cs](FModel/Views/Snooper/Models/UModel.cs)
- [FModel/Views/Snooper/Transform.cs](FModel/Views/Snooper/Transform.cs)

</details>



## Purpose and Scope

The Model System is the core component responsible for representing and managing 3D mesh data within the Snooper 3D viewer. It provides an abstraction layer over Unreal Engine's mesh formats (static meshes, skeletal meshes, splines), handling geometry rendering, material application, transforms, and hierarchical attachments through sockets.

For information about rendering models to the screen, see [Rendering Engine](#5.2). For material and texture handling, see [Material System](#6.2) and [Texture System](#6.3). For skeletal animation, see [Animation System](#5.5).

**Sources:** [FModel/Views/Snooper/Models/UModel.cs:27-28](), [FModel/Views/Snooper/Models/UModel.cs:174-205]()

---

## Model Class Hierarchy

The model system uses an inheritance hierarchy with `UModel` as the abstract base class. This base class manages the common OpenGL state including Vertex Array Objects (VAO), Vertex Buffer Objects (VBO), and Element Buffer Objects (EBO).

```mermaid
classDiagram
    class IRenderableModel {
        <<interface>>
        +Setup(Options)
        +RenderCollision(Shader)
        +Dispose()
    }

    class UModel {
        <<abstract>>
        +string Name
        +string Type
        +string Path
        +Section[] Sections
        +Material[] Materials
        +List~Transform~ Transforms
        +VertexArrayObject Vao
        +BufferObject Vbo
        +FBox Box
        +List~Socket~ Sockets
        +List~Collision~ Collisions
    }
    
    class StaticModel {
        +StaticModel(UStaticMesh, CStaticMesh)
        +StaticModel(UPaperSprite, UTexture2D)
        +RenderCollision(Shader)
    }
    
    class SkeletalModel {
        +Skeleton Skeleton
        +List~Morph~ Morphs
        +float MorphTime
        +Render(Shader)
        +RenderBones(Shader)
        +UpdateMorph(int)
    }
    
    class SplineModel {
        +SplineModel(UStaticMesh, CStaticMesh, transform)
    }
    
    IRenderableModel <|.. UModel
    UModel <|-- StaticModel
    UModel <|-- SkeletalModel
    UModel <|-- SplineModel
```

**Model Type Descriptions:**

| Model Type | Source Asset | Use Case | Data Flow |
|------------|-------------|----------|-----------|
| `StaticModel` | `UStaticMesh` | Environment geometry and props | Loads collision geometry from `UBodySetup` and `AggGeom` [FModel/Views/Snooper/Models/StaticModel.cs:114-136]() |
| `SkeletalModel` | `USkeletalMesh` | Characters and animated meshes | Loads `Skeleton` from `ReferenceSkeleton` and processes `MorphTargets` [FModel/Views/Snooper/Models/SkeletalModel.cs:32-109]() |
| `SplineModel` | `UStaticMesh` | Deformable paths (cables, roads) | Extends `UModel` to support spline-based vertex deformation [FModel/Views/Snooper/Models/SplineModel.cs:1-15]() |

**Sources:** [FModel/Views/Snooper/Models/UModel.cs:27-80](), [FModel/Views/Snooper/Models/StaticModel.cs:14-15](), [FModel/Views/Snooper/Models/SkeletalModel.cs:17-18]()

---

## Core Model Properties and Geometry

All models derived from `UModel` share a unified vertex attribute structure. The `UModel` constructor initializes standard attributes including Position, Normals, Tangents, and UVs.

### Vertex Attribute Layout
The system uses a flexible attribute mapping defined in `UModel`:
- **Position**: 3 Floats (Location 1) [FModel/Views/Snooper/Models/UModel.cs:35]()
- **Normal/Tangent**: 3 Floats each (Locations 2-3) [FModel/Views/Snooper/Models/UModel.cs:36-37]()
- **UVs**: 2 Floats (Location 4) [FModel/Views/Snooper/Models/UModel.cs:38]()
- **Bones**: 4 Floats for IDs and 4 for Weights (Locations 7-8) [FModel/Views/Snooper/Models/UModel.cs:41-42]()

### Section System
A `Section` represents a contiguous portion of a mesh's geometry mapped to a specific material.

| Property | Description |
|----------|-------------|
| `MaterialIndex` | Index into the model's `Materials` array [FModel/Views/Snooper/Models/Section.cs:9]() |
| `FacesCount` | Number of indices to draw [FModel/Views/Snooper/Models/Section.cs:10]() |
| `FirstFaceIndexPtr` | Byte offset in the EBO for `glDrawElements` [FModel/Views/Snooper/Models/Section.cs:12-22]() |

**Sources:** [FModel/Views/Snooper/Models/UModel.cs:31-43](), [FModel/Views/Snooper/Models/Section.cs:7-31]()

---

## Transform and Instancing System

The `Transform` class manages spatial data (Position, Rotation, Scale) and converts them into a `Matrix4x4` for the GPU.

```mermaid
graph TB
    subgraph "Transform Logic [FModel/Views/Snooper/Transform.cs]"
        Inputs["Position (FVector)<br/>Rotation (FQuat)<br/>Scale (FVector)"]
        Relation["Relation Matrix<br/>(Parent/Socket Space)"]
        LocalMatrix["LocalMatrix<br/>(S * R * T)"]
        FinalMatrix["Final Matrix<br/>(LocalMatrix * Relation)"]
    end

    Inputs --> LocalMatrix
    LocalMatrix --> FinalMatrix
    Relation --> FinalMatrix
```

- **Coordinate Correction**: Unreal's coordinate system is adjusted to OpenGL's by swapping Y and Z components during matrix creation [FModel/Views/Snooper/Transform.cs:20-22]().
- **Instancing**: `UModel` maintains a `List<Transform> Transforms`. During `Setup()`, these are uploaded to a `MatrixVbo` for instanced rendering [FModel/Views/Snooper/Models/UModel.cs:48-58]().

**Sources:** [FModel/Views/Snooper/Transform.cs:14-23](), [FModel/Views/Snooper/Models/UModel.cs:186-200]()

---

## Skeletal and Morph Systems

`SkeletalModel` extends the base geometry with bone hierarchies and vertex deformation targets.

### Skeleton and Sockets
- **Skeleton**: Constructed from `ReferenceSkeleton`. It manages bone matrices used for skinning [FModel/Views/Snooper/Models/SkeletalModel.cs:32]().
- **Sockets**: Attachment points retrieved from both the `USkeletalMesh` and its associated `USkeleton` asset [FModel/Views/Snooper/Models/SkeletalModel.cs:34-48]().

### Morph Targets
Morph targets provide per-vertex displacement.
1. **Data Extraction**: `SkeletalModel` populates morph data by comparing base vertices with `UMorphTarget` LOD models [FModel/Views/Snooper/Models/SkeletalModel.cs:81-108]().
2. **GPU Upload**: Morph positions and tangents are bound to attributes 13 and 14 [FModel/Views/Snooper/Models/SkeletalModel.cs:149-150]().
3. **Interpolation**: The `uMorphTime` uniform in the shader controls the influence of the active morph [FModel/Views/Snooper/Models/SkeletalModel.cs:176]().

**Sources:** [FModel/Views/Snooper/Models/SkeletalModel.cs:21-48](), [FModel/Views/Snooper/Models/Morph.cs:13-83]()

---

## Collision System

The collision system visualizes the physical bounds of an object, supporting multiple primitive types extracted from Unreal's `AggGeom`.

| Primitive | Code Entity | Implementation Detail |
|-----------|-------------|-----------------------|
| **Convex** | `FKConvexElem` | Uses raw index and vertex data from the asset [FModel/Views/Snooper/Models/Collision.cs:42-52]() |
| **Sphere** | `FKSphereElem` | Procedurally generates a UV sphere with configurable slices/stacks [FModel/Views/Snooper/Models/Collision.cs:54-93]() |
| **Box** | `FKBoxElem` | Generates 8 vertices and 36 indices for a cube [FModel/Views/Snooper/Models/Collision.cs:95-125]() |
| **Capsule** | `FKSphylElem` | Combines two hemispheres with a cylindrical body [FModel/Views/Snooper/Models/Collision.cs:127-175]() |

**Rendering**: Collisions are rendered in `PolygonMode.Line` (wireframe) and often ignore depth tests to remain visible through the model geometry [FModel/Views/Snooper/Models/SkeletalModel.cs:158-161]().

**Sources:** [FModel/Views/Snooper/Models/Collision.cs:13-175](), [FModel/Views/Snooper/Models/SkeletalModel.cs:154-172]()

---

## Scene Infrastructure Models

Besides game assets, the system includes utility models for scene visualization:

- **Grid**: A procedural infinite grid rendered using a specialized `grid.vert` shader that unprojects points from screen space to world space [FModel/Views/Snooper/Models/Grid.cs:9-42](), [FModel/Resources/grid.vert:20-35]().
- **Skybox**: A cube model that renders a cubemap texture. It disables backface culling and uses `DepthFunction.Lequal` to ensure it renders behind all other objects [FModel/Views/Snooper/Models/Skybox.cs:9-105]().

**Sources:** [FModel/Views/Snooper/Models/Grid.cs:9-71](), [FModel/Views/Snooper/Models/Skybox.cs:9-115]()

---

# Page: Animation System

# Animation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Views/Snooper/Animations/Animation.cs](FModel/Views/Snooper/Animations/Animation.cs)
- [FModel/Views/Snooper/Animations/Bone.cs](FModel/Views/Snooper/Animations/Bone.cs)
- [FModel/Views/Snooper/Animations/Sequence.cs](FModel/Views/Snooper/Animations/Sequence.cs)
- [FModel/Views/Snooper/Animations/Skeleton.cs](FModel/Views/Snooper/Animations/Skeleton.cs)
- [FModel/Views/Snooper/Animations/TimeTracker.cs](FModel/Views/Snooper/Animations/TimeTracker.cs)

</details>



## Purpose and Scope

The Animation System handles skeletal animations for 3D models in the Snooper viewer. It is responsible for loading animation data from Unreal Engine assets, managing animation playback, updating bone transformations, and handling dynamic prop attachments during animation sequences. It bridges converted Unreal Engine animation data (`CAnimSet`) with the OpenGL-based rendering pipeline.

**Sources:** [FModel/Views/Snooper/Animations/Animation.cs:15-32](), [FModel/Views/Snooper/Animations/Skeleton.cs:16-37]()

---

## Core Components

The animation system is built around several key classes that work together to provide animation capabilities:

| Component | Class/File | Responsibility |
|-----------|------------|----------------|
| **Skeleton Management** | `Skeleton` | Manages bone hierarchy, rest poses, and SSBO buffers for GPU skinning. |
| **Bone Data** | `Bone` | Represents a single bone in the hierarchy, its parent/child relations, and animation state. |
| **Animation Container** | `Animation` | Wraps a `CAnimSet`, managing sequences and tracking attached models. |
| **Sequence Data** | `Sequence` | Handles individual clips within an animation, including timing and looping. |
| **Timeline Control** | `TimeTracker` | Tracks elapsed time, playback state (play/pause), and time scaling. |

**Sources:** [FModel/Views/Snooper/Animations/Skeleton.cs:16-37](), [FModel/Views/Snooper/Animations/Bone.cs:5-27](), [FModel/Views/Snooper/Animations/Animation.cs:15-41](), [FModel/Views/Snooper/Animations/TimeTracker.cs:17-28]()

---

## Skeleton and Bone Hierarchy

### Structure and Memory
The `Skeleton` class manages the bone hierarchy by mapping `FReferenceSkeleton` data from the game assets into a local `BonesByLoweredName` dictionary [FModel/Views/Snooper/Animations/Skeleton.cs:26](). It utilizes OpenGL **Shader Storage Buffer Objects (SSBO)** to pass transformation matrices to the GPU:
- `_rest`: Stores the bind pose matrices [FModel/Views/Snooper/Animations/Skeleton.cs:19]().
- `_ssbo`: Stores the current frame's animated matrices [FModel/Views/Snooper/Animations/Skeleton.cs:20]().

### Bone Relationship Diagram
```mermaid
graph TD
    Skeleton["Skeleton Class"]
    BByN["BonesByLoweredName (Dictionary)"]
    BoneObj["Bone Object"]
    SSBO["_ssbo (BufferObject Matrix4x4)"]

    Skeleton --> BByN
    BByN -->|"Key: bone_name"| BoneObj
    BoneObj -->|"Index"| SSBO
    
    subgraph BoneProperties ["Bone Entity"]
        Index["Index (int)"]
        Parent["ParentIndex (int)"]
        Rest["Rest (Transform)"]
        Mapped["SkeletonIndex (int)"]
    end
    BoneObj --- BoneProperties
```
**Sources:** [FModel/Views/Snooper/Animations/Skeleton.cs:18-26](), [FModel/Views/Snooper/Animations/Bone.cs:7-16]()

---

## Animation Playback Control

### Time Tracking
The `TimeTracker` class is the central clock for the animation system. It manages `ElapsedTime` which is clamped between `0.0f` and `MaxElapsedTime` [FModel/Views/Snooper/Animations/TimeTracker.cs:37-40](). 

### Frame Calculation Flow
Every frame, the `TimeTracker.Update` method increments `ElapsedTime` based on `deltaSeconds` and `TimeMultiplier` [FModel/Views/Snooper/Animations/TimeTracker.cs:30-36](). This value is then passed to `Animation.TimeCalculation`, which determines the specific frame index for every sequence:

```mermaid
sequenceDiagram
    participant TT as TimeTracker
    participant Anim as Animation
    participant Seq as Sequence
    participant Skel as Skeleton

    TT->>Anim: TimeCalculation(ElapsedTime)
    loop For each Sequence
        Anim->>Seq: Calculate Framing[i]
        Note over Seq: (ElapsedTime - StartTime) * Rate / SecPerFrame
    end
    Anim->>Skel: UpdateAnimationMatrices(animation, rotOnly)
    loop For each Bone
        Skel->>Skel: Interpolate local transform
        Skel->>Skel: Accumulate Parent Matrix
        Skel->>Skel: Update _ssbo[bone.Index]
    end
```
**Sources:** [FModel/Views/Snooper/Animations/TimeTracker.cs:30-36](), [FModel/Views/Snooper/Animations/Animation.cs:64-78](), [FModel/Views/Snooper/Animations/Skeleton.cs:188-210]()

---

## Timeline User Interface

The timeline is rendered via `ImGuiTimeline`, which draws a multi-track view of loaded animations.

### UI Components
- **Playback Controls**: Uses icons like `tl_play`, `tl_pause`, and `tl_forward` to manipulate the `TimeTracker` state [FModel/Views/Snooper/Animations/TimeTracker.cs:99-118]().
- **Sequence Drawing**: The `Sequence.DrawSequence` method renders rectangles on the timeline, highlighting additive animations and sequence boundaries [FModel/Views/Snooper/Animations/Sequence.cs:32-49]().
- **Scrubbing**: Clicking the timeline invokes `SafeSetElapsedTime`, allowing users to manually seek through the animation [FModel/Views/Snooper/Animations/TimeTracker.cs:122-133]().

### Context Menu (Prop Attachment)
The `Animation.Popup` method provides the interface for attaching models to animations. Users can toggle which `SkeletalModel` instances are driven by a specific `CAnimSet` [FModel/Views/Snooper/Animations/Animation.cs:115-143](). When a model is attached:
1. The GUID is added to `AttachedModels` [FModel/Views/Snooper/Animations/Animation.cs:127]().
2. `Skeleton.Animate(UnrealAnim)` is called to map bone indices between the mesh and the animation [FModel/Views/Snooper/Animations/Skeleton.cs:138-173]().

**Sources:** [FModel/Views/Snooper/Animations/TimeTracker.cs:63-172](), [FModel/Views/Snooper/Animations/Animation.cs:85-113](), [FModel/Views/Snooper/Animations/Sequence.cs:32-49]()

---

## Data Flow: Animation to GPU

The following diagram illustrates how animation data flows from the parsed Unreal assets to the final GPU buffers used for rendering.

```mermaid
flowchart LR
    CAnim["CAnimSet (CUE4Parse)"]
    AnimObj["Animation (FModel)"]
    SkelObj["Skeleton (FModel)"]
    SSBO["GL SSBO (_ssbo)"]
    Shader["Vertex Shader"]

    CAnim -->|"Sequences"| AnimObj
    AnimObj -->|"TimeCalculation()"| SkelObj
    SkelObj -->|"UpdateAnimationMatrices()"| SkelObj
    SkelObj -->|"Update SSBO"| SSBO
    SSBO -->|"Binding 1"| Shader
    
    subgraph Calculation ["Matrix Accumulation"]
        Local["Local Bone Transform"]
        Parent["Parent World Matrix"]
        Local -->|Multiply| Parent
    end
    SkelObj -.-> Calculation
```

**Sources:** [FModel/Views/Snooper/Animations/Skeleton.cs:108-136](), [FModel/Views/Snooper/Animations/Skeleton.cs:188-210](), [FModel/Views/Snooper/Animations/Animation.cs:43-57]()

---

# Page: Camera & Input

# Camera & Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Views/Snooper/Buffers/PickingTexture.cs](FModel/Views/Snooper/Buffers/PickingTexture.cs)
- [FModel/Views/Snooper/Camera.cs](FModel/Views/Snooper/Camera.cs)
- [FModel/Views/Snooper/Renderer.cs](FModel/Views/Snooper/Renderer.cs)
- [FModel/Views/Snooper/SnimGui.cs](FModel/Views/Snooper/SnimGui.cs)
- [FModel/Views/Snooper/Snooper.cs](FModel/Views/Snooper/Snooper.cs)

</details>



This page documents the camera system and input handling in the Snooper 3D viewer. It covers the two camera modes (FlyCam and Arcball), camera transformation calculations, keyboard and mouse input processing, viewport interaction, and object picking. For information about the overall 3D viewer architecture, see [Snooper Architecture & Window](5.1). For rendering-specific camera usage, see [Rendering Engine](5.2).

---

## Overview

The camera and input system provides user control over the 3D viewport through keyboard and mouse interactions. The `Camera` class manages position, orientation, and projection, while input handling occurs across multiple layers: the main `Snooper` game window, the `Renderer` update loop, and the `SnimGui` viewport interface.

**Sources:** [FModel/Views/Snooper/Camera.cs:1-207](), [FModel/Views/Snooper/Snooper.cs:138-157]()

---

## Camera System

### Camera Class Structure

The `Camera` class ([FModel/Views/Snooper/Camera.cs:10-207]()) maintains the viewing state and provides transformation matrices for rendering.

```mermaid
classDiagram
    class Camera {
        +Vector3 Position
        +Vector3 Direction
        +WorldMode Mode
        +float Zoom
        +float Speed
        +float Far
        +float Near
        +float AspectRatio
        +Vector3 Up
        +Setup(FBox)
        +Teleport(Vector3, FBox, bool)
        +Modify(Vector2)
        +Modify(KeyboardState, float)
        +GetViewMatrix() Matrix4x4
        +GetProjectionMatrix() Matrix4x4
        +ImGuiCamera()
    }
    
    class WorldMode {
        <<enumeration>>
        FlyCam
        Arcball
    }
    
    class Renderer {
        +Camera CameraOp
        +Update(Snooper, float)
    }
    
    class SnimGui {
        -bool _viewportFocus
        +Draw3DViewport(Snooper)
    }
    
    Camera --> WorldMode
    Renderer --> Camera
    SnimGui --> Camera
```

**Sources:** [FModel/Views/Snooper/Camera.cs:10-207](), [FModel/Views/Snooper/Renderer.cs:63-78]()

---

### Camera Modes

The camera supports two distinct modes defined by the `WorldMode` enumeration:

| Mode | Behavior | Use Case |
|------|----------|----------|
| `FlyCam` | First-person style camera that moves through space | Exploring environments, navigating worlds |
| `Arcball` | Orbits around a fixed point | Inspecting models, rotating around objects |

**FlyCam Mode:** In this mode, `Position` represents the camera location and `Direction` is the look-at target. Movement (W/S keys) translates both vectors, maintaining the viewing direction [FModel/Views/Snooper/Camera.cs:115-120]().

**Arcball Mode:** The camera orbits around `Direction` (the pivot point). Movement (W/S keys) only adjusts `Position`, moving closer or farther from the pivot [FModel/Views/Snooper/Camera.cs:131-134]().

**Sources:** [FModel/Views/Snooper/Camera.cs:12-16](), [FModel/Views/Snooper/Camera.cs:66-101](), [FModel/Views/Snooper/Camera.cs:111-139]()

---

### Camera Properties and Initialization

```mermaid
graph TD
    UserSettings["UserSettings.Default"] --> CameraMode["Camera.Mode"]
    Constructor["Camera()"] --> InitPosition["Position = (0, 1, 1)"]
    Constructor --> InitDirection["Direction = (0, 0, 0)"]
    Constructor --> LoadMode["Mode = UserSettings.CameraMode"]
    
    Setup["Setup(FBox)"] --> Teleport["Teleport()"]
    Teleport --> CalcCenter["Calculate box center + extents"]
    CalcCenter --> UpdatePosition["Position = center + offset"]
    CalcCenter --> UpdateDirection["Direction = center"]
    CalcCenter --> UpdateFarSpeed["Far = max * 50, Speed = distance"]
```

**Sources:** [FModel/Views/Snooper/Camera.cs:31-52]()

Key camera properties:

- **Position** (`Vector3`): Camera location in world space [FModel/Views/Snooper/Camera.cs:18]().
- **Direction** (`Vector3`): Look-at target point [FModel/Views/Snooper/Camera.cs:19]().
- **Zoom** (`float`): Field of view angle in degrees (1-89°, default 60°) [FModel/Views/Snooper/Camera.cs:25]().
- **Speed** (`float`): Movement speed multiplier in meters/second [FModel/Views/Snooper/Camera.cs:26]().
- **Far** (`float`): Far clipping plane distance (default 100m) [FModel/Views/Snooper/Camera.cs:27]().
- **Near** (`float`): Near clipping plane distance (0.01m) [FModel/Views/Snooper/Camera.cs:28]().
- **AspectRatio** (`float`): Viewport width/height ratio [FModel/Views/Snooper/Camera.cs:29]().
- **Up** (`Vector3`): Up vector, always `Vector3.UnitY` [FModel/Views/Snooper/Camera.cs:23]().

**Sources:** [FModel/Views/Snooper/Camera.cs:18-29]()

---

### Transformation Matrices

The camera provides two critical matrices for rendering:

**View Matrix:**
`Matrix4x4.CreateLookAt(Position, Direction, Up)` [FModel/Views/Snooper/Camera.cs:178]().
Transforms world coordinates to camera space.

**Projection Matrix:**
`Matrix4x4.CreatePerspectiveFieldOfView(Helper.DegreesToRadians(Zoom), AspectRatio, Near, Far)` [FModel/Views/Snooper/Camera.cs:179-180]().
Projects camera space to normalized device coordinates with perspective.

**Sources:** [FModel/Views/Snooper/Camera.cs:178-180]()

---

## Input Processing Pipeline

Input handling flows through multiple systems, from low-level event capture to high-level camera control.

```mermaid
graph TB
    OpenTK["OpenTK Window Events"] --> Snooper["Snooper.OnUpdateFrame()"]
    OpenTK --> TextInput["Snooper.OnTextInput()"]
    
    Snooper --> ImGuiUpdate["ImGuiController.Update()"]
    Snooper --> RendererUpdate["Renderer.Update()"]
    
    ImGuiUpdate --> UpdateInput["UpdateImGuiInput()"]
    UpdateInput --> MouseState["Read MouseState"]
    UpdateInput --> KeyboardState["Read KeyboardState"]
    
    RendererUpdate --> CameraModify["CameraOp.Modify(keyboard)"]
    
    TextInput --> ImGuiChar["ImGuiController.PressChar()"]
    
    SnimGuiRender["SnimGui.Render()"] --> Viewport["Draw3DViewport()"]
    Viewport --> ViewportFocus["Handle _viewportFocus"]
    ViewportFocus --> CameraMouseModify["CameraOp.Modify(mouseDelta)"]
    Viewport --> Picking["PickingTexture.ReadPixel()"]
```

**Sources:** [FModel/Views/Snooper/Snooper.cs:138-157](), [FModel/Views/Snooper/Renderer.cs:303-345](), [FModel/Views/Snooper/SnimGui.cs:763-816]()

---

### Keyboard Input Handling

Keyboard input is processed in `Renderer.Update()` which calls `Camera.Modify(KeyboardState, float)` [FModel/Views/Snooper/Renderer.cs:307]().

**Movement Controls:**

| Key | Action | FlyCam Behavior | Arcball Behavior |
|-----|--------|-----------------|------------------|
| `W` | Move Forward | Position += direction * speed | Position += direction * speed |
| `S` | Move Backward | Position -= direction * speed | Position -= direction * speed |
| `A` | Strafe Left | Position -= right * speed | Position -= right * speed |
| `D` | Strafe Right | Position += right * speed | Position += right * speed |
| `E` | Move Up | Position += up * speed | Position += up * speed |
| `Q` | Move Down | Position -= up * speed | Position -= up * speed |
| `Left Shift` | Speed Multiplier | 2x movement speed | 2x movement speed |

**Zoom Controls:**

| Key | Action | Effect |
|-----|--------|--------|
| `C` | Zoom In | Decreases FOV (min 1°) |
| `X` | Zoom Out | Increases FOV (max 89°) |

**Sources:** [FModel/Views/Snooper/Camera.cs:103-176]()

**Action Keys (processed in Renderer.Update):**

| Key | Action | Description |
|-----|--------|-------------|
| `Z` | Animate Model | Removes current animations and prompts for new animation |
| `Space` | Pause/Play | Toggles animation playback (`Options.Tracker.IsPaused`) |
| `Delete` | Delete Model | Removes selected model from scene |
| `H` | Hide Window | Closes Snooper window (can reopen) |
| `Escape` | Exit Window | Closes Snooper window and clears scene |

**Sources:** [FModel/Views/Snooper/Renderer.cs:327-344]()

---

### Mouse Input Handling

Mouse input for camera control is captured in `SnimGui.Draw3DViewport()` when the viewport has focus [FModel/Views/Snooper/SnimGui.cs:786-816]().

```mermaid
sequenceDiagram
    participant User
    participant ImGui as ImGui.IsItemHovered()
    participant SnimGui
    participant Snooper
    participant Camera
    
    User->>ImGui: Mouse over viewport
    ImGui->>SnimGui: IsItemHovered() = true
    
    alt Left Mouse Button Down
        User->>ImGui: Press LMB
        ImGui->>SnimGui: IsMouseDown(Left) = true
        SnimGui->>SnimGui: Set _viewportFocus = true
        SnimGui->>Snooper: CursorState = Grabbed
        
        loop While dragging
            User->>ImGui: Move mouse
            ImGui->>SnimGui: GetIO().MouseDelta
            SnimGui->>Camera: Modify(mouseDelta)
            Camera->>Camera: Apply rotation
        end
        
        User->>ImGui: Release LMB
        ImGui->>SnimGui: IsMouseReleased(Left)
        SnimGui->>SnimGui: Set _viewportFocus = false
        SnimGui->>Snooper: CursorState = Normal
    end
    
    alt Right Mouse Button Click
        User->>ImGui: Click RMB
        ImGui->>SnimGui: IsMouseClicked(Right)
        SnimGui->>Snooper: Renderer.Picking.ReadPixel()
        Snooper->>SnimGui: Selected model GUID
        SnimGui->>SnimGui: Options.SelectModel(guid)
    end
```

**Sources:** [FModel/Views/Snooper/SnimGui.cs:786-816]()

---

### Mouse Rotation Sensitivity

The `Camera.Modify(Vector2 mouseDelta)` method applies rotation based on camera mode [FModel/Views/Snooper/Camera.cs:54-62]():

- **FlyCam:** Sensitivity = 0.002
- **Arcball:** Sensitivity = 0.003

Rotation is applied using matrix transformations around the up axis (yaw) and right axis (pitch), with pitch clamped to prevent gimbal lock [FModel/Views/Snooper/Camera.cs:64-97]().

**Sources:** [FModel/Views/Snooper/Camera.cs:54-101]()

---

### Viewport Focus Management

The viewport focus system prevents unintended camera movement when interacting with ImGui windows.

```mermaid
stateDiagram-v2
    [*] --> NoFocus: Initial State
    NoFocus --> Focus: LMB Down over viewport
    Focus --> Dragging: Mouse moves
    Dragging --> Dragging: Continue dragging
    Dragging --> NoFocus: LMB Released
    
    note right of Focus
        CursorState = Grabbed
        _viewportFocus = true
    end note
    
    note right of NoFocus
        CursorState = Normal
        _viewportFocus = false
    end note
```

The `_viewportFocus` boolean flag in `SnimGui` tracks whether the viewport has captured mouse input [FModel/Views/Snooper/SnimGui.cs:72](). When true, mouse drag deltas are sent to `Camera.Modify()`. When false, ImGui windows can be interacted with normally [FModel/Views/Snooper/SnimGui.cs:788-815]().

**Sources:** [FModel/Views/Snooper/SnimGui.cs:72](), [FModel/Views/Snooper/SnimGui.cs:788-815]()

---

## Object Picking

Object picking allows users to select models by right-clicking in the viewport. This uses a dedicated picking framebuffer that renders model GUIDs as colors.

```mermaid
graph TB
    RightClick["User Right-Clicks Viewport"] --> ReadPixel["PickingTexture.ReadPixel()"]
    ReadPixel --> GetMousePos["ImGui.GetMousePos()"]
    ReadPixel --> GetCursorPos["ImGui.GetCursorScreenPos()"]
    ReadPixel --> ViewportSize["Viewport size"]
    
    GetMousePos --> Convert["Convert to framebuffer coords"]
    GetCursorPos --> Convert
    ViewportSize --> Convert
    
    Convert --> PickingFBO["Read from Picking FBO"]
    PickingFBO --> DecodeGuid["Decode color as FGuid"]
    DecodeGuid --> SelectModel["Options.SelectModel(guid)"]
```

**Sources:** [FModel/Views/Snooper/SnimGui.cs:796-802](), [FModel/Views/Snooper/Buffers/PickingTexture.cs:83-99]()

The picking system renders all models with unique colors (using the `FGuid` components A, B, C, D) in a separate framebuffer (`PickingTexture`), then reads the pixel under the mouse cursor to determine which model GUID it corresponds to [FModel/Views/Snooper/Buffers/PickingTexture.cs:57-75]().

**Sources:** [FModel/Views/Snooper/Buffers/PickingTexture.cs:11-122](), [FModel/Views/Snooper/Renderer.cs:300]()

---

## Camera ImGui Interface

The camera exposes its properties through an ImGui interface in the "World" window, allowing runtime adjustment.

```mermaid
graph LR
    World["World Window"] --> Camera["Camera Section"]
    Camera --> Mode["Mode Combo<br/>(FlyCam/Arcball)"]
    Camera --> Speed["Speed DragFloat<br/>(0.00-∞ m/s)"]
    Camera --> FarPlane["Far Plane DragFloat<br/>(0.1-2x current)"]
```

**Sources:** [FModel/Views/Snooper/Camera.cs:186-206](), [FModel/Views/Snooper/SnimGui.cs:235-236]()

---

## Camera Setup and Teleportation

The camera provides two methods for positioning:

**Setup(FBox box):**
- Called during initial scene load [FModel/Views/Snooper/Renderer.cs:113]().
- Positions camera to view the bounding box.
- Calls `Teleport()` with `updateAll=true` [FModel/Views/Snooper/Camera.cs:38]().

**Teleport(Vector3 instancePos, FBox box, bool updateAll):**
- Calculates center and extents of bounding box [FModel/Views/Snooper/Camera.cs:41]().
- Positions camera at distance proportional to model size [FModel/Views/Snooper/Camera.cs:45]().
- Optionally updates `Far` plane and `Speed` based on scene scale [FModel/Views/Snooper/Camera.cs:47-51]().
- Used when double-clicking models in Outliner [FModel/Views/Snooper/SnimGui.cs:450-453]().

**Sources:** [FModel/Views/Snooper/Camera.cs:38-52](), [FModel/Views/Snooper/Renderer.cs:422-426](), [FModel/Views/Snooper/SnimGui.cs:450-453]()

---

## Integration with Renderer

The `Renderer` class owns the `Camera` instance as `CameraOp` [FModel/Views/Snooper/Renderer.cs:63]() and uses it during each frame:

```mermaid
graph TB
    RendererRender["Renderer.Render()"] --> GetView["CameraOp.GetViewMatrix()"]
    RendererRender --> GetProj["CameraOp.GetProjectionMatrix()"]
    
    GetView --> Shader["Shader.Render(view, pos, proj)"]
    GetProj --> Shader
    
    RendererUpdate["Renderer.Update()"] --> CameraModify["CameraOp.Modify(keyboard, time)"]
    RendererUpdate --> AspectUpdate["CameraOp.AspectRatio = size.X / size.Y"]
```

**Sources:** [FModel/Views/Snooper/Renderer.cs:249-301](), [FModel/Views/Snooper/SnimGui.cs:776]()

The camera's aspect ratio is updated in `SnimGui.Draw3DViewport()` based on the viewport's current dimensions to maintain correct perspective rendering [FModel/Views/Snooper/SnimGui.cs:776]().

---

## Input State Sources

Input state originates from OpenTK's window event system and is made available through state objects:

| State Object | Source | Purpose |
|--------------|--------|---------|
| `KeyboardState` | `Snooper.KeyboardState` | Provides `IsKeyDown()`, `IsKeyPressed()` |
| `MouseState` | `Snooper.MouseState` | Provides button states, position, scroll delta |
| `ImGuiIOPtr` | `ImGui.GetIO()` | ImGui's input state, populated by `ImGuiController` |

**Sources:** [FModel/Views/Snooper/Renderer.cs:327](), [FModel/Views/Snooper/Snooper.cs:138-148]()

---

# Page: ImGui Interface

# ImGui Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Framework/ImGuiController.cs](FModel/Framework/ImGuiController.cs)
- [FModel/Views/Snooper/Camera.cs](FModel/Views/Snooper/Camera.cs)
- [FModel/Views/Snooper/Renderer.cs](FModel/Views/Snooper/Renderer.cs)
- [FModel/Views/Snooper/SnimGui.cs](FModel/Views/Snooper/SnimGui.cs)
- [FModel/Views/Snooper/Snooper.cs](FModel/Views/Snooper/Snooper.cs)

</details>



The ImGui Interface system provides the user interface layer for the Snooper 3D viewer using the Dear ImGui library. It encompasses all interactive windows, panels, and controls that allow users to inspect and manipulate 3D models, materials, textures, animations, and scene properties within the Snooper environment.

**Scope**: This page covers the `SnimGui` class and its window implementations, the `ImGuiController` for low-level rendering and input, and how the UI integrates with the Renderer and scene state.

---

## Architecture Overview

The ImGui interface is layered on top of the rendering system, providing a transparent UI overlay that allows users to interact with the 3D scene without obstructing the viewport.

### Natural Language to Code Entity Space: System Interaction
Title: Snooper UI System Mapping
```mermaid
graph TB
    subgraph "Snooper Window Layer"
        Snooper["Snooper (GameWindow)"]
        Framebuffer["FramebufferObject (Off-screen Rendering)"]
    end
    
    subgraph "ImGui System [FModel.Views.Snooper.SnimGui]"
        SnimGui["SnimGui (Windows Manager)"]
        ImGuiController["ImGuiController (Low-level Rendering)"]
        Swap["Swap (Confirmation Modals)"]
        Save["Save (Success Modals)"]
    end
    
    subgraph "Window Methods [SnimGui.cs]"
        Outliner["DrawOuliner()"]
        Details["DrawDetails()"]
        World["DrawWorld()"]
        Viewport["Draw3DViewport()"]
        MaterialInspector["DrawMaterialInspector()"]
        TextureInspector["DrawTextureInspector()"]
        SkeletonTree["DrawSkeletonTree()"]
        Sockets["DrawSockets()"]
        Timeline["tracker.ImGuiTimeline()"]
        Navbar["DrawNavbar()"]
    end
    
    subgraph "Data Sources"
        Renderer["Renderer.cs"]
        Options["Options.cs"]
    end
    
    Snooper --> SnimGui [FModel/Views/Snooper/Snooper.cs:33]()
    Snooper --> Renderer [FModel/Views/Snooper/Snooper.cs:31]()
    
    SnimGui --> ImGuiController [FModel/Views/Snooper/SnimGui.cs:62]()
    SnimGui --> Swap [FModel/Views/Snooper/SnimGui.cs:63]()
    SnimGui --> Save [FModel/Views/Snooper/SnimGui.cs:64]()
    
    SnimGui --> Outliner [FModel/Views/Snooper/SnimGui.cs:104]()
    SnimGui --> Details [FModel/Views/Snooper/SnimGui.cs:105]()
    SnimGui --> World [FModel/Views/Snooper/SnimGui.cs:101]()
    SnimGui --> Viewport [FModel/Views/Snooper/SnimGui.cs:106]()
    
    Outliner --> Options [FModel/Views/Snooper/SnimGui.cs:368]()
    Details --> Options [FModel/Views/Snooper/SnimGui.cs:504]()
    World --> Renderer [FModel/Views/Snooper/SnimGui.cs:172]()
```
**Sources:** [FModel/Views/Snooper/SnimGui.cs:60-115](), [FModel/Views/Snooper/Snooper.cs:19-35]()

---

## Core Components

### SnimGui Class

The `SnimGui` class is the central manager for all ImGui windows in the Snooper viewer. It orchestrates the rendering of multiple windows and handles their interactions with the scene state.

| Component | Type | Purpose |
|-----------|------|---------|
| `Controller` | `ImGuiController` | Manages ImGui rendering and input [FModel/Views/Snooper/SnimGui.cs:62]() |
| `_swapper` | `Swap` | Handles confirmation modals for destructive actions [FModel/Views/Snooper/SnimGui.cs:63]() |
| `_saver` | `Save` | Displays success messages after save operations [FModel/Views/Snooper/SnimGui.cs:64]() |
| `_renderer` | `string` | GPU renderer information from `GL.GetString` [FModel/Views/Snooper/SnimGui.cs:85]() |
| `_version` | `string` | OpenGL version string [FModel/Views/Snooper/SnimGui.cs:86]() |
| `_guizmoOperation` | `OPERATION` | Current ImGuizmo manipulation mode (Translate/Rotate/Scale) [FModel/Views/Snooper/SnimGui.cs:88]() |

**Sources:** [FModel/Views/Snooper/SnimGui.cs:60-91]()

### Modal and Helper Classes

#### Swap Class
Manages confirmation modals that warn users before potentially disruptive actions, such as closing the current view to load a new animation.
- `IsAware`: Boolean flag for "Don't show me again" [FModel/Views/Snooper/SnimGui.cs:24]().
- `Content`: An `Action` delegate executed upon confirmation [FModel/Views/Snooper/SnimGui.cs:25]().

#### Save Class
Used to notify the user of successful exports.
- `Path`: Stores the file path to allow "Show In Explorer" functionality [FModel/Views/Snooper/SnimGui.cs:45]().

**Sources:** [FModel/Views/Snooper/SnimGui.cs:19-58]()

### ImGuiController

The `ImGuiController` class handles low-level ImGui operations including OpenGL rendering, font management, and input translation. It initializes the ImGui context and ImGuizmo context [FModel/Framework/ImGuiController.cs:59-61]().

| Responsibility | Implementation |
|----------------|----------------|
| **Font Loading** | Loads Segoe UI variants (`segoeui.ttf`, `segoeuib.ttf`, `seguisb.ttf`) [FModel/Framework/ImGuiController.cs:71-80]() |
| **DPI Scaling** | Calculates `DpiScale` for high-resolution displays [FModel/Framework/ImGuiController.cs:46]() |
| **Buffers** | Manages `_vertexArray`, `_vertexBuffer`, and `_indexBuffer` for UI geometry [FModel/Framework/ImGuiController.cs:121-134]() |
| **Shaders** | Compiles a specific GLSL program for ImGui rendering [FModel/Framework/ImGuiController.cs:137-168]() |

**Sources:** [FModel/Framework/ImGuiController.cs:20-185]()

---

## Window Implementations

### Main Render Loop
The `SnimGui.Render` method is called every frame by `Snooper.OnRenderFrame` [FModel/Views/Snooper/Snooper.cs:134](). It establishes a dockspace over the entire viewport to allow window snapping and docking [FModel/Views/Snooper/SnimGui.cs:95]().

### Outliner and Details
- **Outliner**: Displays a table of all `UModel` instances in `s.Renderer.Options.Models` [FModel/Views/Snooper/SnimGui.cs:368](). It uses color coding to indicate visibility (Red for hidden) or attachment status (Green/Yellow) [FModel/Views/Snooper/SnimGui.cs:393-401]().
- **Details**: Provides a tabbed interface for the selected model, including mesh sections, transforms, and morph targets [FModel/Views/Snooper/SnimGui.cs:504-664]().

### 3D Viewport Window
This window renders the `Framebuffer` texture generated by the `Renderer` [FModel/Views/Snooper/SnimGui.cs:772](). It also handles object picking via right-click, which queries the `Renderer.Picking` texture to identify specific models in 3D space [FModel/Views/Snooper/SnimGui.cs:815-832]().

### World and Camera
The World window exposes global `Renderer` settings, such as `VertexColor` modes (Default, Sections, Colors, Normals, Texture Coordinates) [FModel/Views/Snooper/SnimGui.cs:225-230](). It also includes camera controls for switching between `FlyCam` and `Arcball` modes [FModel/Views/Snooper/Camera.cs:12-16]().

### Natural Language to Code Entity Space: Camera State
Title: Camera Configuration UI
```mermaid
graph LR
    subgraph "Camera Class [FModel.Views.Snooper.Camera]"
        Mode["Mode (WorldMode Enum)"]
        Speed["Speed (float)"]
        Far["Far (float)"]
        Zoom["Zoom (float)"]
    end
    
    subgraph "UI Controls [SnimGui.Layout]"
        Combo["ImGui.Combo('world_mode')"]
        DragSpeed["ImGui.DragFloat('Speed')"]
        DragFar["ImGui.DragFloat('Far Plane')"]
    end
    
    Combo --> Mode [FModel/Views/Snooper/Camera.cs:194]()
    DragSpeed --> Speed [FModel/Views/Snooper/Camera.cs:198]()
    DragFar --> Far [FModel/Views/Snooper/Camera.cs:200]()
```
**Sources:** [FModel/Views/Snooper/Camera.cs:186-205](), [FModel/Views/Snooper/SnimGui.cs:236]()

---

## ImGuizmo Integration

`SnimGui` integrates `ImGuizmo` to allow direct manipulation of models in the 3D viewport. When a model is selected and the viewport is active, a transformation gizmo is rendered [FModel/Views/Snooper/SnimGui.cs:851-869]().

- **Operations**: Supports `TRANSLATE`, `ROTATE`, and `SCALE` [FModel/Views/Snooper/SnimGui.cs:88]().
- **Coordination**: It uses the camera's view and projection matrices to align the 2D UI gizmo with 3D space [FModel/Views/Snooper/SnimGui.cs:856-857]().
- **Application**: Changes made via the gizmo are applied to the selected model's local transform [FModel/Views/Snooper/SnimGui.cs:862-867]().

**Sources:** [FModel/Views/Snooper/SnimGui.cs:851-869](), [FModel/Views/Snooper/Camera.cs:178-180]()

---

## Input Handling Flow

Input is captured by the `Snooper` (OpenTK) window and passed to the `ImGuiController`.

1. **Text Input**: `OnTextInput` calls `PressChar` to add characters to the ImGui IO buffer [FModel/Views/Snooper/Snooper.cs:156]().
2. **Keyboard/Mouse**: `OnUpdateFrame` calls `Controller.Update`, which maps OpenTK `KeyboardState` and `MouseState` to ImGui events [FModel/Framework/ImGuiController.cs:264-295]().
3. **Resizing**: `OnResize` ensures the ImGui display size and projection matrices are updated [FModel/Views/Snooper/Snooper.cs:168]().

**Sources:** [FModel/Views/Snooper/Snooper.cs:138-169](), [FModel/Framework/ImGuiController.cs:264-300]()

---

# Page: Rendering System

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Resources/default.frag](FModel/Resources/default.frag)
- [FModel/Resources/default.vert](FModel/Resources/default.vert)
- [FModel/Resources/outline.vert](FModel/Resources/outline.vert)
- [FModel/Resources/picking.vert](FModel/Resources/picking.vert)
- [FModel/Views/Snooper/Buffers/BufferObject.cs](FModel/Views/Snooper/Buffers/BufferObject.cs)
- [FModel/Views/Snooper/Buffers/VertexArrayObject.cs](FModel/Views/Snooper/Buffers/VertexArrayObject.cs)
- [FModel/Views/Snooper/Options.cs](FModel/Views/Snooper/Options.cs)
- [FModel/Views/Snooper/Shading/Material.cs](FModel/Views/Snooper/Shading/Material.cs)
- [FModel/Views/Snooper/Shading/Shader.cs](FModel/Views/Snooper/Shading/Shader.cs)
- [FModel/Views/Snooper/Shading/Texture.cs](FModel/Views/Snooper/Shading/Texture.cs)
- [FModel/Views/Snooper/Shading/TextureHelper.cs](FModel/Views/Snooper/Shading/TextureHelper.cs)

</details>



This document provides an overview of FModel's OpenGL 4.6-based rendering system that powers the 3D Snooper viewer. The rendering system implements a physically-based rendering (PBR) pipeline with support for skeletal animation, multiple render passes, and game-specific texture channel remapping.

The rendering system is organized into four main subsystems:
- **[Shader System & Pipeline](#6.1)** - GLSL shader programs, rendering passes, and OpenGL pipeline management
- **[Material System](#6.2)** - Material parameter extraction, PBR properties, and material setup
- **[Texture System](#6.3)** - Texture loading, caching, channel swizzling, and game-specific fixes
- **[Lighting System](#6.4)** - Scene lights (point, spot), PBR lighting calculations, and light gizmos

For information about the higher-level 3D viewer interface and scene state management, see [3D Visualization (Snooper)](#5). For the camera system, see [Camera & Input](#5.6).

## Core Rendering Architecture

The rendering system centers around two primary classes: `Renderer` and `Options`. The `Renderer` class orchestrates the rendering pipeline, while the `Options` class [FModel/Views/Snooper/Options.cs:16-70]() manages scene state including models, textures, lights, and animations.

### Renderer and Options Architecture
```mermaid
graph TB
    subgraph "Snooper GameWindow"
        Snooper["Snooper<br/>OpenTK GameWindow"]
        OnRenderFrame["OnRenderFrame()"]
        OnUpdateFrame["OnUpdateFrame()"]
    end
    
    subgraph "Renderer Class"
        Renderer["Renderer.cs<br/>Main Rendering Engine"]
        RendererSetup["Setup()<br/>Initialize shaders, skybox, grid"]
        RendererRender["Render()<br/>Execute rendering passes"]
        RendererUpdate["Update()<br/>Animation, camera, input"]
        RendererLoad["Load()<br/>Load UObject exports"]
    end
    
    subgraph "Options Class"
        Options["Options.cs<br/>Scene State Manager"]
        ModelsDict["Models: Dictionary<FGuid, UModel>"]
        TexturesDict["Textures: Dictionary<FGuid, Texture>"]
        LightsList["Lights: List<Light>"]
        AnimationsList["Animations: List<Animation>"]
        IconsDict["Icons: Dictionary<string, Texture>"]
    end
    
    subgraph "Rendering Components"
        Skybox["Skybox<br/>Environment rendering"]
        Grid["Grid<br/>Reference plane"]
        ShaderDefault["_shader<br/>default.frag PBR"]
        ShaderOutline["_outline<br/>Selection highlight"]
        ShaderLight["_light<br/>Light gizmos"]
        ShaderBone["_bone<br/>Skeleton debug"]
        PickingTexture["PickingTexture<br/>Mouse picking FBO"]
    end
    
    Snooper --> OnRenderFrame
    Snooper --> OnUpdateFrame
    OnRenderFrame --> RendererRender
    OnUpdateFrame --> RendererUpdate
    
    Renderer --> Options
    Renderer --> Skybox
    Renderer --> Grid
    Renderer --> ShaderDefault
    Renderer --> ShaderOutline
    Renderer --> ShaderLight
    Renderer --> ShaderBone
    Renderer --> PickingTexture
    
    RendererSetup --> Options
    RendererRender --> Options
    RendererUpdate --> Options
    RendererLoad --> Options
    
    Options --> ModelsDict
    Options --> TexturesDict
    Options --> LightsList
    Options --> AnimationsList
    Options --> IconsDict
```

The `Renderer` class manages specialized shaders for different rendering passes, and delegates scene state management to the `Options` class. The rendering loop executes multiple passes: skybox, grid, main model pass, light pass, debug/outline pass, and picking pass.

**Sources:** [FModel/Views/Snooper/Options.cs:16-70](), [FModel/Views/Snooper/Shading/Shader.cs:10-25]()

## Rendering Pipeline Flow

The rendering system executes multiple passes per frame to achieve the final image. The `Renderer.Render()` method orchestrates the rendering sequence.

### Multi-Pass Rendering Pipeline
```mermaid
graph TD
    subgraph "Rendering Passes"
        RenderStart["Renderer.Render()"]
        ViewProjCalc["Calculate view and projection matrices"]
        
        SkyboxPass["Skybox Pass<br/>if ShowSkybox"]
        GridPass["Grid Pass<br/>if ShowGrid"]
        
        MainModelPass["Main Model Pass<br/>PBR Shader"]
        ModelLoop["Loop: Options.Models.Values"]
        ModelRender["model.Render(_shader, checker)"]
        
        LightPass["Light Pass<br/>Light Shader"]
        LightLoop["Loop: Options.Lights"]
        LightRender["light.Render(_light)"]
        
        OutlinePass["Outline/Debug Pass<br/>if model selected"]
        BonePass["Bone Pass<br/>if IsSkeletonTreeOpen"]
        
        PickingPass["Picking Pass<br/>Dedicated FBO"]
    end
    
    subgraph "Shader Programs"
        ShaderDefault["_shader<br/>default.vert/frag"]
        ShaderOutline["_outline<br/>outline.vert"]
        ShaderLight["_light<br/>light.vert/frag"]
        ShaderBone["_bone<br/>bone.vert/frag"]
        ShaderPicking["PickingTexture.Shader<br/>picking.vert/frag"]
    end
    
    RenderStart --> ViewProjCalc
    ViewProjCalc --> SkyboxPass
    SkyboxPass --> GridPass
    GridPass --> MainModelPass
    
    MainModelPass --> ModelLoop
    ModelLoop --> ModelRender
    ModelRender --> ShaderDefault
    
    ModelRender --> LightPass
    LightPass --> LightLoop
    LightLoop --> LightRender
    LightRender --> ShaderLight
    
    LightPass --> OutlinePass
    OutlinePass --> BonePass
    BonePass --> ShaderBone
    OutlinePass --> ShaderOutline
    
    OutlinePass --> PickingPass
    PickingPass --> ShaderPicking
```

Each rendering pass configures the appropriate shader and renders relevant scene objects. The main model pass uses the PBR shader with full lighting calculations, while the outline pass uses a specialized vertex shader [FModel/Resources/outline.vert:37-83]() for highlighting selected models.

**Sources:** [FModel/Resources/default.frag:219-270](), [FModel/Resources/outline.vert:1-83](), [FModel/Resources/picking.vert:1-63]()

## Scene State Management

The `Options` class serves as the central state manager for all scene data. It maintains dictionaries and lists for models, textures, lights, and animations, and provides methods for safe access and manipulation of scene objects.

### Options Class Responsibilities

| Method/Property | Purpose | Key Operations |
|-----------------|---------|----------------|
| `Models: Dictionary<FGuid, UModel>` | Model storage | Keyed by `FGuid` [FModel/Views/Snooper/Options.cs:23]() |
| `Textures: Dictionary<FGuid, Texture>` | Texture cache | Keyed by texture `LightingGuid` [FModel/Views/Snooper/Options.cs:24]() |
| `Lights: List<Light>` | Scene lights | Point lights and spot lights [FModel/Views/Snooper/Options.cs:25]() |
| `Animations: List<Animation>` | Active animations | Animation sequences and timers [FModel/Views/Snooper/Options.cs:28]() |
| `SetupModelsAndLights()` | Setup pass | Calls `Setup()` on all models and lights [FModel/Views/Snooper/Options.cs:72-85]() |
| `TryGetTexture(UTexture, bool, out Texture)` | Texture loading | Decode, cache, and apply `TextureHelper.FixChannels` [FModel/Views/Snooper/Options.cs:189-210]() |
| `SelectModel(FGuid)` | Selection change | Update selected model and reset section/morph [FModel/Views/Snooper/Options.cs:87-104]() |
| `RemoveModel(FGuid)` | Model deletion | Detach and remove attached models/props [FModel/Views/Snooper/Options.cs:111-119]() |

**Sources:** [FModel/Views/Snooper/Options.cs:16-210](), [FModel/Views/Snooper/Shading/TextureHelper.cs:12-72]()

## Model Rendering

Models are rendered using a combination of `BufferObject` and `VertexArrayObject` classes to manage GPU memory. The `VertexArrayObject` [FModel/Views/Snooper/Buffers/VertexArrayObject.cs:7-22]() binds vertex and element buffers and defines the vertex attribute layout for the shaders.

### Rendering Components

| Component | Role | File Reference |
|-----------|------|----------------|
| `BufferObject<T>` | Wraps OpenGL VBO/EBO/SSBO handles | [FModel/Views/Snooper/Buffers/BufferObject.cs:6-83]() |
| `VertexArrayObject` | Manages VAO state and attribute pointers | [FModel/Views/Snooper/Buffers/VertexArrayObject.cs:7-75]() |
| `Material` | Manages PBR parameters and texture binding | [FModel/Views/Snooper/Shading/Material.cs:17-59]() |
| `Shader` | Manages GLSL program lifecycle and uniforms | [FModel/Views/Snooper/Shading/Shader.cs:10-153]() |

The `Material.Setup()` method [FModel/Views/Snooper/Shading/Material.cs:73-159]() is responsible for extracting PBR parameters from `CMaterialParams2` and initializing the texture arrays for Diffuse, Normals, Specular, and Emissive channels.

**Sources:** [FModel/Views/Snooper/Buffers/BufferObject.cs:6-83](), [FModel/Views/Snooper/Shading/Material.cs:73-159](), [FModel/Views/Snooper/Buffers/VertexArrayObject.cs:24-37]()

## Animation and Dynamic Updates

The rendering system provides specialized support for skeletal animation through shader storage buffers (SSBOs) and vertex attribute processing. Bone transformations are computed on the GPU using matrices passed via `BufferObject` instances.

### Bone Matrix Processing

The vertex shader [FModel/Resources/default.vert:50-83]() computes final bone transformations by multiplying the current pose matrix with the inverse of the rest pose matrix.

```mermaid
graph TD
    subgraph "Bone Data Flow"
        BoneInfluences["vBoneInfluence + vBoneInfluenceExtra<br/>8 bones per vertex"]
        UnpackFunction["unpackBoneIDsAndWeights()<br/>Extract bone index and weight"]
        BoneSSBOs["Bone Matrix SSBOs<br/>binding = 1,2"]
        MatrixCalculation["boneMatrix * inverse(restMatrix)"]
        VertexBlending["Weighted vertex blending"]
    end
    
    subgraph "Shader Storage Buffers"
        FinalBones["uFinalBonesMatrix[]<br/>Current animation pose"]
        RestBones["uRestBonesMatrix[]<br/>Bind pose reference"]
    end
    
    subgraph "Vertex Transformation"
        BindPose["bindPos = mix(vPos, vMorphTargetPos, uMorphTime)"]
        BoneTransform["Apply bone transformations"]
        WorldTransform["Apply vInstanceMatrix"]
        ClipSpace["Apply uProjection * uView"]
    end
    
    BoneInfluences --> UnpackFunction
    UnpackFunction --> BoneSSBOs
    BoneSSBOs --> MatrixCalculation
    MatrixCalculation --> VertexBlending
    
    FinalBones --> MatrixCalculation
    RestBones --> MatrixCalculation
    
    BindPose --> BoneTransform
    BoneTransform --> WorldTransform
    WorldTransform --> ClipSpace
    VertexBlending --> BoneTransform
```

The system supports up to 8 bone influences per vertex by packing bone indices and weights into two `vec4` attributes [FModel/Resources/default.vert:9-10](), with efficient unpacking performed in the vertex shader [FModel/Resources/default.vert:45-48]().

**Sources:** [FModel/Resources/default.vert:50-83](), [FModel/Resources/outline.vert:25-28](), [FModel/Views/Snooper/Buffers/BufferObject.cs:67-72]()

---

# Page: Shader System & Pipeline

# Shader System & Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Resources/bone.frag](FModel/Resources/bone.frag)
- [FModel/Resources/bone.vert](FModel/Resources/bone.vert)
- [FModel/Resources/collision.vert](FModel/Resources/collision.vert)
- [FModel/Resources/default.frag](FModel/Resources/default.frag)
- [FModel/Resources/default.vert](FModel/Resources/default.vert)
- [FModel/Resources/framebuffer.frag](FModel/Resources/framebuffer.frag)
- [FModel/Resources/framebuffer.vert](FModel/Resources/framebuffer.vert)
- [FModel/Resources/grid.frag](FModel/Resources/grid.frag)
- [FModel/Resources/grid.vert](FModel/Resources/grid.vert)
- [FModel/Resources/light.frag](FModel/Resources/light.frag)
- [FModel/Resources/outline.frag](FModel/Resources/outline.frag)
- [FModel/Resources/outline.vert](FModel/Resources/outline.vert)
- [FModel/Resources/picking.frag](FModel/Resources/picking.frag)
- [FModel/Resources/picking.vert](FModel/Resources/picking.vert)
- [FModel/Resources/skybox.frag](FModel/Resources/skybox.frag)
- [FModel/Resources/skybox.vert](FModel/Resources/skybox.vert)
- [FModel/Resources/spline.vert](FModel/Resources/spline.vert)
- [FModel/Views/Snooper/Buffers/BufferObject.cs](FModel/Views/Snooper/Buffers/BufferObject.cs)
- [FModel/Views/Snooper/Buffers/VertexArrayObject.cs](FModel/Views/Snooper/Buffers/VertexArrayObject.cs)
- [FModel/Views/Snooper/Models/SplineModel.cs](FModel/Views/Snooper/Models/SplineModel.cs)
- [FModel/Views/Snooper/Shading/Shader.cs](FModel/Views/Snooper/Shading/Shader.cs)

</details>



The Shader System implements the OpenGL rendering pipeline using specialized shader programs written in GLSL. The primary shader is a Physically Based Rendering (PBR) implementation (`default.frag`) that handles complex material properties, skeletal animations, and scene lighting. The system also includes utility shaders for selection outlines, light gizmos, skeletal debug visualization, and object picking.

---

## Shader Architecture & Code Entities

The rendering system maintains several distinct shader programs. Each program is managed by the `Shader` class, which handles loading, compilation, linking, and uniform management.

**Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        PBR["PBR Material Rendering"]
        Anim["Skeletal Animation"]
        Pick["Object Picking"]
        Outline["Selection Highlight"]
        Spline["Spline Mesh Deform"]
    end

    subgraph "Code Entity Space"
        S_Class["Shader.cs (Class)"]
        D_Frag["default.frag (Shader)"]
        D_Vert["default.vert (Shader)"]
        P_Frag["picking.frag (Shader)"]
        O_Vert["outline.vert (Shader)"]
        S_Vert["spline.vert (Shader)"]
        BO_Class["BufferObject.cs (Class)"]
        VAO_Class["VertexArrayObject.cs (Class)"]
    end

    PBR --> D_Frag
    Anim --> D_Vert
    Pick --> P_Frag
    Outline --> O_Vert
    Spline --> S_Vert
    
    S_Class --> D_Frag
    S_Class --> D_Vert
    
    BO_Class -->|"SSBO Binding"| D_Vert
    VAO_Class -->|"Attrib Pointers"| D_Vert
```
Sources: [FModel/Views/Snooper/Shading/Shader.cs:10-14](), [FModel/Resources/default.vert:1-22](), [FModel/Views/Snooper/Buffers/BufferObject.cs:6-10]()

---

## Shader Loading & Spline Integration

The `Shader` class constructor loads GLSL source code from embedded resources. A key feature of the pipeline is the dynamic injection of spline deformation logic into vertex shaders.

**Shader Initialization Flow**

```mermaid
sequenceDiagram
    participant S as Shader.cs
    participant GL as OpenGL
    participant R as Resources

    S->>R: Load default.vert
    alt is default.vert OR outline.vert OR picking.vert
        S->>R: Load spline.vert
        S->>S: Prepend spline.vert content to shader source
    end
    S->>GL: GL.CreateShader(ShaderType.VertexShader)
    S->>GL: GL.ShaderSource()
    S->>GL: GL.CompileShader()
    
    S->>R: Load default.frag
    S->>GL: GL.CreateShader(ShaderType.FragmentShader)
    S->>GL: GL.ShaderSource()
    S->>GL: GL.CompileShader()
    
    S->>GL: GL.CreateProgram()
    S->>GL: GL.AttachShader()
    S->>GL: GL.LinkProgram()
```
Sources: [FModel/Views/Snooper/Shading/Shader.cs:47-74](), [FModel/Views/Snooper/Shading/Shader.cs:58-63]()

### Spline Deformation
When `uIsSpline` is enabled, the vertex shader calculates the mesh transformation along a spline path using `GpuSplineMeshParams` stored in a Shader Storage Buffer Object (SSBO).
- **Function**: `ComputeRatioAlongSpline` calculates the alpha along the spline [FModel/Resources/spline.vert:96-132]().
- **Function**: `CalcSliceTransformAtSplineOffset` builds the final transformation matrix including roll, scale, and offset [FModel/Resources/spline.vert:134-216]().

---

## Vertex Pipeline & Animation

The vertex pipeline handles standard static meshes, skeletal animations (via skinning), and morph targets.

**Vertex Attribute Layout**

| Location | Attribute | Type | Description |
| :--- | :--- | :--- | :--- |
| 1 | `vPos` | `vec3` | Base vertex position |
| 2 | `vNormal` | `vec3` | Vertex normal |
| 7 | `vBoneInfluence` | `vec4` | Packed Bone IDs and Weights (1-4) |
| 8 | `vBoneInfluenceExtra` | `vec4` | Packed Bone IDs and Weights (5-8) |
| 9 | `vInstanceMatrix` | `mat4` | Per-instance world transform |
| 13 | `vMorphTargetPos` | `vec3` | Morph target position offset |

**Animation Implementation**
Skeletal animation is performed on the GPU using SSBOs for bone matrices.
- **SSBO Binding 1**: `BoneMatrices` contains the `uFinalBonesMatrix` array [FModel/Resources/default.vert:15-18]().
- **SSBO Binding 2**: `RestBoneMatrices` contains the `uRestBonesMatrix` array [FModel/Resources/default.vert:19-22]().
- **Logic**: The shader iterates through 8 bone influences, unpacking IDs and weights via `unpackBoneIDsAndWeights` [FModel/Resources/default.vert:64-79]().

Sources: [FModel/Resources/default.vert:3-13](), [FModel/Resources/default.vert:59-83](), [FModel/Views/Snooper/Buffers/VertexArrayObject.cs:49-69]()

---

## PBR Fragment Pipeline (`default.frag`)

The fragment shader implements a Physically Based Rendering model using the Cook-Torrance BRDF.

### Material Data Structures
Materials are passed via the `Parameters` uniform struct, which supports up to 8 UV channels for diffuse, normal, specular, and emissive maps.

```glsl
struct Parameters {
    Texture Diffuse[MAX_UV_COUNT];
    Texture Normals[MAX_UV_COUNT];
    Texture SpecularMasks[MAX_UV_COUNT];
    Texture Emissive[MAX_UV_COUNT];
    AoParams Ao;
    // ... other properties
};
```
Sources: [FModel/Resources/default.frag:35-49]()

### Lighting Calculations
The shader supports point and spot lights with attenuation.
- **Point Lights**: Uses inverse square law attenuation based on `Linear` and `Quadratic` terms [FModel/Resources/default.frag:190-195]().
- **Spot Lights**: Calculates a cone effect using `InnerConeAngle` and `OuterConeAngle` with a `smoothstep` falloff [FModel/Resources/default.frag:197-217]().
- **PBR BRDF**: Uses `ggxDistribution` for microfacet distribution, `schlickFresnel` for reflectance, and `geomSmith` for geometry shadowing [FModel/Resources/default.frag:127-146]().

---

## Specialized Rendering Passes

### Outline Rendering
The selection outline is achieved by a second rendering pass using `outline.vert`.
- **Technique**: The vertex shader scales the mesh along its normals in world space: `bindPos.xyz += calculateScale(bindPos, bindNormal).xyz` [FModel/Resources/outline.vert:41]().
- **Scale Factor**: The expansion is view-distance dependent to maintain a consistent pixel width: `length(uViewPos - worldPos.xyz) * 0.0035` [FModel/Resources/outline.vert:33]().

### Object Picking
The picking system allows selecting models in the 3D viewport by rendering unique IDs to an off-screen buffer.
- **Vertex**: `picking.vert` handles the same animation/spline logic as the default shader to ensure the hit-box matches the visual mesh [FModel/Resources/picking.vert:28-63]().
- **Fragment**: `picking.frag` outputs a unique `uObjectID` (passed as a uniform) to the framebuffer.

### Grid & Debug Shaders
- **Grid**: Uses `grid.vert` and `grid.frag` to render an infinite floor grid with fading based on linear depth [FModel/Resources/grid.frag:46-62]().
- **Bones**: `bone.vert` renders skeletal joints as points with a fixed size of 7.5 pixels [FModel/Resources/bone.vert:15-16]().

Sources: [FModel/Resources/outline.vert:30-35](), [FModel/Resources/picking.vert:1-63](), [FModel/Resources/grid.frag:19-32](), [FModel/Resources/bone.vert:13-19]()

---

# Page: Material System

# Material System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Views/Snooper/Buffers/PickingTexture.cs](FModel/Views/Snooper/Buffers/PickingTexture.cs)
- [FModel/Views/Snooper/Options.cs](FModel/Views/Snooper/Options.cs)
- [FModel/Views/Snooper/Shading/Material.cs](FModel/Views/Snooper/Shading/Material.cs)
- [FModel/Views/Snooper/Shading/Texture.cs](FModel/Views/Snooper/Shading/Texture.cs)
- [FModel/Views/Snooper/Shading/TextureHelper.cs](FModel/Views/Snooper/Shading/TextureHelper.cs)

</details>



## Purpose and Scope

The Material System handles the representation and rendering of Unreal Engine materials within the Snooper 3D viewer. It extracts material parameters from CUE4Parse `UMaterialInterface` objects, manages texture arrays for multi-UV channel support, implements Physically Based Rendering (PBR) properties, and interfaces with the OpenGL fragment shader to render materials accurately.

For information about texture loading and caching, see [Texture System](6.3). For shader implementation details, see [Shader System & Pipeline](6.1).

**Sources:** [FModel/Views/Snooper/Shading/Material.cs:1-414]()

---

## Architecture Overview

The Material System bridges Unreal Engine material data to OpenGL rendering through parameter extraction and texture management.

```mermaid
graph TB
    subgraph "Unreal Engine Assets"
        UMaterialInterface["UMaterialInterface<br/>(CUE4Parse)"]
    end
    
    subgraph "Material System Core"
        Material["Material"]
        CMaterialParams2["CMaterialParams2<br/>(Parameter Extractor)"]
        
        Material --> CMaterialParams2
    end
    
    subgraph "Texture Arrays (Per UV Channel)"
        Diffuse["Diffuse[8]<br/>Albedo Textures"]
        Normals["Normals[8]<br/>Normal Maps"]
        SpecularMasks["SpecularMasks[8]<br/>PBR Masks"]
        Emissive["Emissive[8]<br/>Emission Maps"]
        
        Material --> Diffuse
        Material --> Normals
        Material --> SpecularMasks
        Material --> Emissive
    end
    
    subgraph "PBR Parameters"
        AoParams["AoParams<br/>Ambient Occlusion"]
        Colors["DiffuseColor[8]<br/>EmissiveColor[8]"]
        Scalars["RoughnessMin/Max<br/>EmissiveMult"]
        
        Material --> AoParams
        Material --> Colors
        Material --> Scalars
    end
    
    subgraph "Rendering Pipeline"
        Shader["default.frag<br/>(Fragment Shader)"]
        TextureHelper["TextureHelper<br/>(Channel Swizzling)"]
        
        Material -->|"Render(shader)"| Shader
        TextureHelper -->|"FixChannels()"| Diffuse
        TextureHelper --> SpecularMasks
    end
    
    subgraph "UI Layer"
        MaterialInspector["Material Inspector<br/>(ImGui)"]
        TextureInspector["Texture Inspector"]
        
        Material --> MaterialInspector
        MaterialInspector --> TextureInspector
    end
    
    UMaterialInterface -->|"SwapMaterial()"| Material
    Options["Options<br/>(Texture Cache)"] -->|"TryGetTexture()"| Diffuse
    
    style Material fill:#ff9999
    style CMaterialParams2 fill:#99ff99
    style Shader fill:#99ccff
```

**Sources:** [FModel/Views/Snooper/Shading/Material.cs:1-414](), [FModel/Views/Snooper/Shading/TextureHelper.cs:5-73]()

---

## Material Class Structure

The `Material` class is the central component that manages all material-related data for rendering.

### Core Properties

| Property | Type | Purpose |
|----------|------|---------|
| `Parameters` | `CMaterialParams2` | Extracted parameters from UE4 material [FModel/Views/Snooper/Shading/Material.cs:21]() |
| `Name` | `string` | Material asset name [FModel/Views/Snooper/Shading/Material.cs:22]() |
| `Path` | `string` | Full asset path [FModel/Views/Snooper/Shading/Material.cs:23]() |
| `IsUsed` | `bool` | Whether material is actively used [FModel/Views/Snooper/Shading/Material.cs:26]() |

### Texture Arrays

```mermaid
graph LR
    Material["Material"]
    
    subgraph "Texture Arrays (length = uvCount)"
        Diffuse["Diffuse[]"]
        Normals["Normals[]"]
        SpecularMasks["SpecularMasks[]"]
        Emissive["Emissive[]"]
    end
    
    subgraph "Color Arrays"
        DiffuseColor["DiffuseColor[]<br/>Vector4"]
        EmissiveColor["EmissiveColor[]<br/>Vector4"]
    end
    
    Material --> Diffuse
    Material --> Normals
    Material --> SpecularMasks
    Material --> Emissive
    Material --> DiffuseColor
    Material --> EmissiveColor
    
    Diffuse -.->|"paired with"| DiffuseColor
    Emissive -.->|"paired with"| EmissiveColor
```

Each texture type has an array sized to the model's UV channel count. If parameters are null or UV count is less than 1, fallback gray/flat textures are assigned [FModel/Views/Snooper/Shading/Material.cs:77-85]().

**Sources:** [FModel/Views/Snooper/Shading/Material.cs:17-59]()

### PBR Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `RoughnessMin` | `float` | Minimum surface roughness (0-1) [FModel/Views/Snooper/Shading/Material.cs:40]() |
| `RoughnessMax` | `float` | Maximum surface roughness (0-1) [FModel/Views/Snooper/Shading/Material.cs:41]() |
| `EmissiveMult` | `float` | Emissive intensity multiplier [FModel/Views/Snooper/Shading/Material.cs:42]() |
| `EmissiveRegion` | `Vector4` | UV bounds for emissive texture [FModel/Views/Snooper/Shading/Material.cs:35]() |
| `Ao` | `AoParams` | Ambient occlusion with optional color boost [FModel/Views/Snooper/Shading/Material.cs:37]() |
| `HasAo` | `bool` | Whether ambient occlusion is present [FModel/Views/Snooper/Shading/Material.cs:38]() |

**Sources:** [FModel/Views/Snooper/Shading/Material.cs:36-43]()

---

## Material Creation and Parameter Extraction

### Construction Flow

```mermaid
sequenceDiagram
    participant UE as UMaterialInterface
    participant Mat as Material
    participant Params as CMaterialParams2
    participant Opt as Options
    
    UE->>Mat: new Material(unrealMaterial)
    Mat->>Mat: SwapMaterial(unrealMaterial)
    Mat->>Params: GetParams(Parameters, format)
    Note over Params: Extract all material parameters
    
    Note over Mat: Later, during model setup...
    Mat->>Mat: Setup(options, uvCount)
    
    loop For each UV channel
        Mat->>Opt: TryGetTexture(original, fix, out texture)
    end
```

**Sources:** [FModel/Views/Snooper/Shading/Material.cs:61-71](), [FModel/Views/Snooper/Shading/Material.cs:73-159]()

### Parameter Extraction with CMaterialParams2

The `CMaterialParams2` class (from CUE4Parse library) extracts material parameters by name. The Material class queries it for specific parameter names using `TryGetTexture2d`, `TryGetScalar`, and `TryGetLinearColor` [FModel/Views/Snooper/Shading/Material.cs:101-134]().

The Material class uses predefined parameter name arrays to query textures for each UV channel:
- **Diffuse**: `CMaterialParams2.Diffuse` [FModel/Views/Snooper/Shading/Material.cs:89]()
- **Normals**: `CMaterialParams2.Normals` [FModel/Views/Snooper/Shading/Material.cs:90]()
- **SpecularMasks**: `CMaterialParams2.SpecularMasks` [FModel/Views/Snooper/Shading/Material.cs:91]()
- **Emissive**: `CMaterialParams2.Emissive` [FModel/Views/Snooper/Shading/Material.cs:92]()

**Sources:** [FModel/Views/Snooper/Shading/Material.cs:66-71](), [FModel/Views/Snooper/Shading/Material.cs:88-98]()

---

## Texture Population Strategy

The `FillTextures` method implements a fallback strategy for populating texture arrays across UV channels.

### FillTextures Algorithm

```mermaid
flowchart TD
    Start["FillTextures(options, uvCount, top, triggers, fallback, first)"]
    
    HasTop{"top == true<br/>(Has defined texture)?"}
    Start --> HasTop
    
    HasTop -->|Yes| LoopChannels["Loop i = 0 to uvCount"]
    LoopChannels --> TryGet["TryGetTexture2d(triggers[i])"]
    TryGet --> Found{"Found texture?"}
    
    Found -->|Yes| Cache["options.TryGetTexture()"]
    Cache --> Assign["textures[i] = transformed"]
    
    Found -->|No| PrevCheck{"i > 0 &&<br/>textures[i-1] exists?"}
    PrevCheck -->|Yes| Reuse["textures[i] = textures[i-1]"]
    
    Assign --> NextChannel["Next channel"]
    Reuse --> NextChannel
    NextChannel --> LoopChannels
    
    HasTop -->|No| FallbackCheck["TryGetTexture2d(fallback)"]
    FallbackCheck --> FallbackFound{"Found?"}
    
    FallbackFound -->|Yes| FillAll["Fill all channels with<br/>fallback texture"]
```

**Sources:** [FModel/Views/Snooper/Shading/Material.cs:167-195]()

---

## PBR Parameter Extraction

During `Setup`, the Material class extracts PBR-related parameters:

### Roughness Parameters
The system checks for `RoughnessMin` and `RoughnessMax`. If a general `Roughness` scalar is found, it calculates a range by applying a ±50% variance to that value [FModel/Views/Snooper/Shading/Material.cs:113-122]().

### Ambient Occlusion and Color Boost
AO is extracted from parameters like `M`, `AEM`, or `AO` [FModel/Views/Snooper/Shading/Material.cs:101](). If `Skin Boost Color And Exponent` is present, it is mapped to `Ao.ColorBoost`, where the Alpha channel acts as the exponent [FModel/Views/Snooper/Shading/Material.cs:106-110]().

**Sources:** [FModel/Views/Snooper/Shading/Material.cs:101-122]()

---

## Channel Swizzling and Game-Specific Remapping

Different Unreal Engine games store PBR material properties in different texture channels. `TextureHelper.FixChannels` handles these variations by modifying the `SwizzleMask` of a `Texture` [FModel/Views/Snooper/Shading/TextureHelper.cs:12-72]().

### Game-Specific Remapping Table

| Game Identifier | R Channel | G Channel | B Channel | Swizzle Mask |
|:---|:---|:---|:---|:---|
| **MULTIVERSUS, ATOMICHEART** | AO/Other | Roughness | Metallic | `[Red, Blue, Green, Alpha]` [FModel/Views/Snooper/Shading/TextureHelper.cs:28-34]() |
| **SHOOTERGAME, SHF** | Metallic | Roughness | AO/Other | `[Blue, Red, Green, Alpha]` [FModel/Views/Snooper/Shading/TextureHelper.cs:45-51]() |
| **CCFF7R, ABINFINITE** | Roughness | Metallic | AO/Other | `[Blue, Green, Red, Alpha]` [FModel/Views/Snooper/Shading/TextureHelper.cs:61-67]() |

**Sources:** [FModel/Views/Snooper/Shading/TextureHelper.cs:5-73](), [FModel/Views/Snooper/Shading/Texture.cs:35-41]()

---

## Shader Integration

The `Material.Render` method binds material data to the active OpenGL shader program.

### Data Flow to Shader

```mermaid
graph LR
    subgraph "Material Instance"
        D[Diffuse Textures]
        N[Normal Maps]
        S[Specular Masks]
        E[Emissive Textures]
        AO[AO Texture]
    end

    subgraph "Shader Uniforms (uParameters)"
        UD[Diffuse Samplers]
        UN[Normal Samplers]
        US[Specular Samplers]
        UE[Emissive Samplers]
        UAO[AO Sampler]
    end

    D -->|Bind Texture Unit| UD
    N -->|Bind Texture Unit| UN
    S -->|Bind Texture Unit| US
    E -->|Bind Texture Unit| UE
    AO -->|Bind Unit 31| UAO
```

The system uses `GL.BindTexture` for each texture array element, incrementing the `TextureUnit` for each slot [FModel/Views/Snooper/Shading/Material.cs:222-243](). The Ambient Occlusion texture is specifically bound to `TextureUnit.Texture31` [FModel/Views/Snooper/Shading/Material.cs:248]().

**Sources:** [FModel/Views/Snooper/Shading/Material.cs:217-257]()

---

## Material Inspector UI

The Material Inspector (part of `SnimGui`) provides an interface for real-time parameter adjustment.

### Interactive Controls
- **Parameter Sliders**: Uses `ImGui.DragFloat` for `RoughnessMin`, `RoughnessMax`, and `EmissiveMult` [FModel/Views/Snooper/Shading/Material.cs:262-271]().
- **Color Pickers**: Uses `ImGui.ColorEdit4` for `DiffuseColor` and `EmissiveColor` arrays [FModel/Views/Snooper/Shading/Material.cs:330-344]().
- **Texture Preview**: Displays the currently selected texture in the material stack using `ImGui.Image` [FModel/Views/Snooper/Shading/Material.cs:359]().

**Sources:** [FModel/Views/Snooper/Shading/Material.cs:259-367]()

---

# Page: Texture System

# Texture System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Resources/checker.png](FModel/Resources/checker.png)
- [FModel/Views/Snooper/Models/IRenderableModel.cs](FModel/Views/Snooper/Models/IRenderableModel.cs)
- [FModel/Views/Snooper/Options.cs](FModel/Views/Snooper/Options.cs)
- [FModel/Views/Snooper/Shading/Material.cs](FModel/Views/Snooper/Shading/Material.cs)
- [FModel/Views/Snooper/Shading/Texture.cs](FModel/Views/Snooper/Shading/Texture.cs)
- [FModel/Views/Snooper/Shading/TextureHelper.cs](FModel/Views/Snooper/Shading/TextureHelper.cs)

</details>



The Texture System manages all texture loading, caching, OpenGL integration, and channel remapping for the 3D viewer. It provides the `Texture` class for OpenGL texture objects, a caching mechanism in `Options`, and game-specific channel swizzling via `TextureHelper`. For material shader integration, see [Material System](#6.2). For texture usage in PBR rendering, see [Shader System & Pipeline](#6.1).

---

## Texture Class Architecture

The `Texture` class [FModel/Views/Snooper/Shading/Texture.cs:16-17]() wraps OpenGL texture objects and provides multiple constructors for different texture sources. It stores texture metadata from Unreal Engine exports and manages OpenGL state.

### Texture Types

The system supports four texture types defined by the `TextureType` enum [FModel/Views/Snooper/Shading/Texture.cs:310-316]():

| Type | Purpose | OpenGL Target | Usage |
|------|---------|---------------|-------|
| `Normal` | Standard 2D textures | `TextureTarget.Texture2D` | Material textures, UI icons |
| `Cubemap` | Environmental mapping | `TextureTarget.TextureCubeMap` | Skybox rendering |
| `Framebuffer` | Render-to-texture | `TextureTarget.Texture2D` | Off-screen rendering |
| `MsaaFramebuffer` | MSAA render target | `TextureTarget.Texture2DMultisample` | Anti-aliased rendering |

**Texture Type Relationships**

```mermaid
graph TB
    Texture["Texture Class (FModel/Views/Snooper/Shading/Texture.cs)"]
    
    Normal["TextureType.Normal<br/>TextureTarget.Texture2D"]
    Cubemap["TextureType.Cubemap<br/>TextureTarget.TextureCubeMap"]
    Framebuffer["TextureType.Framebuffer<br/>TextureTarget.Texture2D"]
    MsaaFb["TextureType.MsaaFramebuffer<br/>TextureTarget.Texture2DMultisample"]
    
    Texture --> Normal
    Texture --> Cubemap
    Texture --> Framebuffer
    Texture --> MsaaFb
    
    UTexture["Unreal UTexture Export<br/>SKBitmap → Texture()"]
    Color["FLinearColor<br/>1x1 Solid Color"]
    Resource["Resource PNG<br/>Internal Icons"]
    Cubemap6["6x PNG Textures<br/>Skybox Faces"]
    
    UTexture --> Normal
    Color --> Normal
    Resource --> Normal
    Cubemap6 --> Cubemap
    
    Render["Off-screen Rendering<br/>FramebufferObject"]
    Render --> Framebuffer
    Render --> MsaaFb
```

**Sources:** [FModel/Views/Snooper/Shading/Texture.cs:16-56](), [FModel/Views/Snooper/Shading/Texture.cs:310-316]()

### Constructor Variants

The `Texture` class provides multiple constructors for different texture sources:

#### From Unreal Engine Texture
[FModel/Views/Snooper/Shading/Texture.cs:83-115]()
`Texture(SKBitmap bitmap, UTexture texture2D)`
Creates a texture from a decoded Unreal texture asset. Extracts metadata including:
- `Type` - Export type [FModel/Views/Snooper/Shading/Texture.cs:85]()
- `Guid` - `LightingGuid` for caching [FModel/Views/Snooper/Shading/Texture.cs:86]()
- `Name` / `Path` - Asset identifiers [FModel/Views/Snooper/Shading/Texture.cs:87-88]()
- `Format` - `EPixelFormat` [FModel/Views/Snooper/Shading/Texture.cs:89]()

The constructor selects appropriate `PixelInternalFormat` based on color type and SRGB status [FModel/Views/Snooper/Shading/Texture.cs:94-98]().

#### From Linear Color
[FModel/Views/Snooper/Shading/Texture.cs:117-132]()
`Texture(FLinearColor color)`
Creates a 1×1 texture with a solid color. Used for material fallbacks when textures are missing [FModel/Views/Snooper/Shading/Material.cs:79-81]().

#### From Resource Path
[FModel/Views/Snooper/Shading/Texture.cs:152-163]()
`Texture(string texture)`
Loads embedded PNG resources from `FModel/Resources/`. Used for UI icons like material indicators and gizmos. The `ProcessPixels` method [FModel/Views/Snooper/Shading/Texture.cs:165-179]() loads images via `Image.Load<Rgba32>()` and uploads to OpenGL.

**Sources:** [FModel/Views/Snooper/Shading/Texture.cs:83-179](), [FModel/Views/Snooper/Shading/Material.cs:79-81]()

---

## Texture Caching System

The `Options` class [FModel/Views/Snooper/Options.cs]() maintains two texture dictionaries for caching:
- `Textures`: Maps `FGuid` (LightingGuid) to `Texture` objects [FModel/Views/Snooper/Options.cs:24]().
- `Icons`: Maps string names to UI icons [FModel/Views/Snooper/Options.cs:30]().

### Texture Cache Flow

```mermaid
flowchart TD
    Material["Material.Setup()<br/>FillTextures()"]
    TryGet["Options.TryGetTexture(UTexture o, bool fix, ...)<br/>(FModel/Views/Snooper/Options.cs:189)"]
    CacheCheck{"Guid in<br/>Options.Textures?"}
    
    Cached["Return Cached<br/>Texture"]
    
    FormatCheck{"Format ==<br/>PF_BC6H?"}
    BC6HSkip["Return false<br/>(unsupported)"]
    
    Decode{"UTexture Type"}
    Tex2D["UTexture2D.Decode()<br/>Max Size + Platform"]
    Tex2DArr["UTexture2DArray<br/>.DecodeTextureArray()"]
    Generic["UTexture.Decode()<br/>Platform"]
    
    CreateTex["new Texture(bitmap.ToSkBitmap(), o)"]
    
    FixCheck{"fix == true?"}
    FixChannels["TextureHelper.FixChannels(_game, texture)<br/>(FModel/Views/Snooper/Shading/TextureHelper.cs:12)"]
    
    Cache["Textures[guid] = texture"]
    Return["Return texture"]
    
    Material --> TryGet
    TryGet --> CacheCheck
    
    CacheCheck -->|Yes| Cached
    CacheCheck -->|No| FormatCheck
    
    FormatCheck -->|Yes| BC6HSkip
    FormatCheck -->|No| Decode
    
    Decode -->|UTexture2D| Tex2D
    Decode -->|UTexture2DArray| Tex2DArr
    Decode -->|Other| Generic
    
    Tex2D --> CreateTex
    Tex2DArr --> CreateTex
    Generic --> CreateTex
    
    CreateTex --> FixCheck
    FixCheck -->|Yes| FixChannels
    FixCheck -->|No| Cache
    FixChannels --> Cache
    Cache --> Return
```

**Sources:** [FModel/Views/Snooper/Options.cs:24-30](), [FModel/Views/Snooper/Options.cs:189-210]()

---

## Channel Swizzling System

Channel swizzling remaps texture color channels to match PBR material conventions. Unreal Engine games use inconsistent channel packing for specular, metallic, and roughness textures.

### Game-Specific Remapping

`TextureHelper.FixChannels()` [FModel/Views/Snooper/Shading/TextureHelper.cs:12-72]() applies game-specific channel mappings. For example, many games like `MULTIVERSUS` or `ATOMICHEART` remap Blue to Metallic and Green to Roughness [FModel/Views/Snooper/Shading/TextureHelper.cs:24-35]().

**Channel Swizzle Mappings**

| Game Category | Red (Specular) | Green (Metallic) | Blue (Roughness) | Source |
|:---|:---|:---|:---|:---|
| **GAMEFACE / MULTIVERSUS** | Red | Blue | Green | [FModel/Views/Snooper/Shading/TextureHelper.cs:19-36]() |
| **SHOOTERGAME / DKO** | Blue | Red | Green | [FModel/Views/Snooper/Shading/TextureHelper.cs:40-52]() |
| **CCFF7R / ABINFINITE** | Blue | Green | Red | [FModel/Views/Snooper/Shading/TextureHelper.cs:57-68]() |

### Swizzle Implementation

The `Texture` class stores a `SwizzleMask` [FModel/Views/Snooper/Shading/Texture.cs:35-41](). The `Swizzle()` method applies this mask via OpenGL:
`GL.TexParameter(_target, TextureParameterName.TextureSwizzleRgba, SwizzleMask);` [FModel/Views/Snooper/Shading/Texture.cs:200]().

**Sources:** [FModel/Views/Snooper/Shading/TextureHelper.cs:1-73](), [FModel/Views/Snooper/Shading/Texture.cs:35-41](), [FModel/Views/Snooper/Shading/Texture.cs:197-201]()

---

## Material-Texture Integration

The `Material` class [FModel/Views/Snooper/Shading/Material.cs]() manages arrays of textures for different PBR inputs.

### Texture Arrays
- `Diffuse`: Base color textures [FModel/Views/Snooper/Shading/Material.cs:28]().
- `Normals`: Surface normal maps [FModel/Views/Snooper/Shading/Material.cs:29]().
- `SpecularMasks`: Packed PBR masks (Metallic, Roughness, AO) [FModel/Views/Snooper/Shading/Material.cs:30]().
- `Emissive`: Light-emitting textures [FModel/Views/Snooper/Shading/Material.cs:31]().

### Swizzle Logic in Materials
Materials can trigger swizzling based on specific parameters like `SwizzleRoughnessToGreen` or the presence of an `SRM` texture [FModel/Views/Snooper/Shading/Material.cs:142-156]().

**Material Texture Setup Flow**

```mermaid
graph TD
    Setup["Material.Setup(options, uvCount)<br/>(FModel/Views/Snooper/Shading/Material.cs:73)"]
    FillTex["FillTextures()<br/>(FModel/Views/Snooper/Shading/Material.cs:167)"]
    TryGet["Options.TryGetTexture()"]
    FixChan["TextureHelper.FixChannels()"]
    
    Setup --> FillTex
    FillTex -->|SpecularMasks| TryGet
    TryGet -->|if fix=true| FixChan
```

**Sources:** [FModel/Views/Snooper/Shading/Material.cs:28-31](), [FModel/Views/Snooper/Shading/Material.cs:73-159](), [FModel/Views/Snooper/Shading/Material.cs:167-195]()

---

## Texture Inspector and UI

The `Texture` class includes an ImGui-based inspector `ImGuiTextureInspector()` [FModel/Views/Snooper/Shading/Texture.cs:232-307]() for debugging.

### Features
- **Channel Toggling**: Individual RGBA channels can be toggled using `TextureParameterName.TextureSwizzleR` [FModel/Views/Snooper/Shading/Texture.cs:244-253]().
- **Interactive Canvas**: Supports panning and zooming of the texture preview [FModel/Views/Snooper/Shading/Texture.cs:268-283]().
- **Metadata Display**: Shows export type, GUID, path, format, and dimensions [FModel/Views/Snooper/Shading/Texture.cs:234-242]().

**Sources:** [FModel/Views/Snooper/Shading/Texture.cs:232-307]()

---

## Key Utilities

### TextureHelper
A static utility class [FModel/Views/Snooper/Shading/TextureHelper.cs:5]() containing the `FixChannels` logic. It maps game project names to specific channel swizzle configurations to ensure PBR textures (Metallic/Roughness) are interpreted correctly by the shaders.

### Options.Icons
A centralized dictionary [FModel/Views/Snooper/Options.cs:43-65]() that pre-loads essential UI textures:
- `checker`: Default background for transparent textures [FModel/Resources/checker.png]().
- `material`: Icon for material selection.
- `pointlight`/`spotlight`: Icons for light gizmos.
- `tl_play`/`tl_pause`: Timeline control icons.

**Sources:** [FModel/Views/Snooper/Shading/TextureHelper.cs:5-73](), [FModel/Views/Snooper/Options.cs:43-65]()

---

# Page: Lighting System

# Lighting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Resources/framebuffer.frag](FModel/Resources/framebuffer.frag)
- [FModel/Resources/framebuffer.vert](FModel/Resources/framebuffer.vert)
- [FModel/Resources/light.frag](FModel/Resources/light.frag)
- [FModel/Resources/light.vert](FModel/Resources/light.vert)
- [FModel/Resources/outline.frag](FModel/Resources/outline.frag)
- [FModel/Views/Snooper/Lights/Light.cs](FModel/Views/Snooper/Lights/Light.cs)
- [FModel/Views/Snooper/Lights/PointLight.cs](FModel/Views/Snooper/Lights/PointLight.cs)
- [FModel/Views/Snooper/Lights/SpotLight.cs](FModel/Views/Snooper/Lights/SpotLight.cs)

</details>



The Lighting System manages dynamic scene lighting in the Snooper 3D viewer, providing both visual gizmos for light sources and physically-based rendering (PBR) contributions to material shading. The system supports point lights and spot lights, which can be loaded from Unreal Engine level actors or attached to models.

## Overview

The lighting system operates in two distinct phases:

1.  **Light Gizmo Rendering**: Visual representation of light sources in the scene using the `light.vert` and `light.frag` shaders. These gizmos are rendered as billboarded icons at the light's position [FModel/Views/Snooper/Lights/Light.cs:100-113]().
2.  **PBR Lighting Contribution**: Light calculations in the `default.frag` shader that affect material appearance based on light intensity, color, and attenuation [FModel/Views/Snooper/Lights/Light.cs:115-120]().

Lights are managed as part of the scene state and can be toggled on/off globally. The system supports up to 100 lights simultaneously, with attenuation and intensity falloff calculations for realistic light behavior.

**Sources:**
- [FModel/Views/Snooper/Lights/Light.cs:13-38]()
- [FModel/Resources/light.frag:1-16]()
- [FModel/Resources/light.vert:1-22]()

## Light Types and Data Structures

### Light Class Hierarchy

The system uses an abstract base `Light` class to handle common properties like transform, color, and intensity, with specialized subclasses for different light behaviors.

```mermaid
classDiagram
    class Light {
        <<abstract>>
        +FGuid Model
        +Texture Icon
        +Transform Transform
        +Vector4 Color
        +float Intensity
        +Setup()
        +Render(Shader shader)
        +Render(int i, Shader shader)*
        +ImGuiLight()*
    }
    
    class PointLight {
        +float Linear
        +float Quadratic
        +Render(int i, Shader shader)
        +ImGuiLight()
    }
    
    class SpotLight {
        +float Attenuation
        +float InnerConeAngle
        +float OuterConeAngle
        +Render(int i, Shader shader)
        +ImGuiLight()
    }
    
    Light <|-- PointLight
    Light <|-- SpotLight
```

**Sources:**
- [FModel/Views/Snooper/Lights/Light.cs:13-37]()
- [FModel/Views/Snooper/Lights/PointLight.cs:9-13]()
- [FModel/Views/Snooper/Lights/SpotLight.cs:8-12]()

### Light Properties and Initialization

Lights are initialized by parsing Unreal Engine `UObject` properties. They scale coordinates using `Constants.SCALE_DOWN_RATIO` to match the Snooper coordinate system [FModel/Views/Snooper/Lights/Light.cs:43-45]().

| Property | Implementation | Description |
| :--- | :--- | :--- |
| **Transform** | `Transform` | Position, Rotation, and Scale parsed from `RelativeLocation`, `RelativeRotation`, and `RelativeScale3D` [FModel/Views/Snooper/Lights/Light.cs:41-46](). |
| **Color** | `Vector4` | Parsed from `LightColor` (default White) [FModel/Views/Snooper/Lights/Light.cs:51](). |
| **Intensity** | `float` | Parsed from `Intensity` (default 1.0) [FModel/Views/Snooper/Lights/Light.cs:52](). |
| **Attenuation** | `float` | (SpotLight) Parsed from `SourceRadius` or `AttenuationRadius` [FModel/Views/Snooper/Lights/SpotLight.cs:16-17](). |
| **Cone Angles** | `float` | (SpotLight) `InnerConeAngle` and `OuterConeAngle` for spot light focus [FModel/Views/Snooper/Lights/SpotLight.cs:20-21](). |
| **Falloff** | `float` | (PointLight) Calculated `Linear` and `Quadratic` terms based on `AttenuationRadius` [FModel/Views/Snooper/Lights/PointLight.cs:20-21](). |

**Sources:**
- [FModel/Views/Snooper/Lights/Light.cs:39-70]()
- [FModel/Views/Snooper/Lights/PointLight.cs:14-32]()
- [FModel/Views/Snooper/Lights/SpotLight.cs:14-36]()

## Gizmo Rendering System

Light gizmos are rendered using a custom OpenGL pipeline involving Vertex Array Objects (VAO) and instancing.

### Gizmo Geometry and Shaders

The gizmo geometry consists of a simple quad (two triangles) [FModel/Views/Snooper/Lights/Light.cs:22-30](). 

- **Vertex Shader (`light.vert`)**: Handles billboarding and scaling. It uses a fixed scale (0.075) and extracts the translation from the instance matrix, while applying the inverse view rotation to ensure the icon always faces the camera [FModel/Resources/light.vert:13-20]().
- **Fragment Shader (`light.frag`)**: Samples the light icon texture and applies the light color. Fragments with alpha < 0.1 are discarded to support transparency [FModel/Resources/light.frag:12-15]().

### Instancing Implementation

The `Light` class uses `BufferObject` and `VertexArrayObject` to manage GPU memory. It supports instancing via `SetupInstances()` to efficiently render light gizmos using their world-space matrices [FModel/Views/Snooper/Lights/Light.cs:72-77]().

```mermaid
sequenceDiagram
    participant L as Light Class
    participant V as VAO/VBO
    participant G as OpenGL
    
    L->>V: new BufferObject(Vertices)
    L->>V: new BufferObject(Indices)
    L->>V: new VertexArrayObject()
    L->>G: VertexAttributePointer(0, 3, Float) // Position
    L->>L: SetupInstances()
    L->>V: new BufferObject(Transform.Matrix)
    L->>G: BindInstancing() // Location 9 (mat4)
```

**Sources:**
- [FModel/Views/Snooper/Lights/Light.cs:86-98]()
- [FModel/Resources/light.vert:4]()

## PBR Lighting Calculations

For the PBR pass, light data is passed to the main scene shader (typically `default.frag`) as a uniform array. The `Render(int i, Shader shader)` method handles setting these uniforms [FModel/Views/Snooper/Lights/Light.cs:115-120]().

### Point Light Logic
`PointLight` contributes attenuation based on a quadratic falloff model:
`attenuation = 1.0 / (1.0 + Linear * distance + Quadratic * distance^2)`

The coefficients are calculated during initialization:
- `Linear = 4.5 / radius` [FModel/Views/Snooper/Lights/PointLight.cs:20]()
- `Quadratic = 75.0 / radius^2` [FModel/Views/Snooper/Lights/PointLight.cs:21]()

### Spot Light Logic
`SpotLight` contributes both distance-based attenuation and angular attenuation based on the inner and outer cone angles [FModel/Views/Snooper/Lights/SpotLight.cs:38-46](). The shader uses these to calculate a `smoothstep` falloff between the inner and outer cones.

**Sources:**
- [FModel/Views/Snooper/Lights/PointLight.cs:34-41]()
- [FModel/Views/Snooper/Lights/SpotLight.cs:38-46]()

## User Interface (ImGui)

Each light provides an ImGui interface for real-time manipulation of its properties in the Snooper "World" or "Details" panels.

- **Base Controls**: Color picker (no alpha) and Intensity drag float [FModel/Views/Snooper/Lights/Light.cs:122-128]().
- **Point Light Controls**: Linear and Quadratic attenuation drag floats [FModel/Views/Snooper/Lights/PointLight.cs:43-50]().
- **Spot Light Controls**: Attenuation, Inner Cone Angle, and Outer Cone Angle (clamped 0-90°) [FModel/Views/Snooper/Lights/SpotLight.cs:48-57]().

**Sources:**
- [FModel/Views/Snooper/Lights/Light.cs:122-128]()
- [FModel/Views/Snooper/Lights/PointLight.cs:43-50]()
- [FModel/Views/Snooper/Lights/SpotLight.cs:48-57]()

---

# Page: Icon Generation System

# Icon Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Creator/Bases/FN/BaseCommunity.cs](FModel/Creator/Bases/FN/BaseCommunity.cs)
- [FModel/Creator/Bases/FN/BaseIcon.cs](FModel/Creator/Bases/FN/BaseIcon.cs)
- [FModel/Creator/Bases/FN/BaseIconStats.cs](FModel/Creator/Bases/FN/BaseIconStats.cs)
- [FModel/Creator/Bases/FN/BaseJuno.cs](FModel/Creator/Bases/FN/BaseJuno.cs)
- [FModel/Creator/Bases/MV/BaseFighter.cs](FModel/Creator/Bases/MV/BaseFighter.cs)
- [FModel/Creator/Bases/UCreator.cs](FModel/Creator/Bases/UCreator.cs)
- [FModel/Creator/CreatorPackage.cs](FModel/Creator/CreatorPackage.cs)
- [FModel/Creator/Typefaces.cs](FModel/Creator/Typefaces.cs)
- [FModel/Creator/Utils.cs](FModel/Creator/Utils.cs)
- [FModel/Views/Resources/Converters/StringToGameConverter.cs](FModel/Views/Resources/Converters/StringToGameConverter.cs)

</details>



## Overview

The Icon Generation System is responsible for generating visual icon representations of game items using SkiaSharp, a cross-platform 2D graphics library. The system processes Unreal Engine item definition assets (such as cosmetics, weapons, quests) and produces rendered bitmap icons that display the item's preview image, rarity colors, display name, description, and metadata.

The system uses a factory pattern to instantiate game-specific and item-type-specific creator classes that know how to extract relevant information from `UObject` assets and render them into consistent visual formats. The system primarily targets Fortnite assets (140+ item types) but also supports MultiVersus and other games.

For detailed information about the creator factory and base class architecture, see [7.1 Creator Architecture](). For Fortnite-specific implementations, see [7.2 Fortnite Icon Creators](). For MultiVersus implementations, see [7.3 MultiVersus Icon Creators](). For utility functions and font management, see [7.4 Creator Utilities & Fonts]().

## System Entry Point

The Icon Generation System is invoked from the asset extraction pipeline when an item definition asset is loaded. The entry point is in the `CreatorPackage` factory, which determines if an asset should generate an icon.

### Integration with Asset Loading Pipeline

```mermaid
flowchart TD
    User["User Action<br/>Extract Asset"] --> LoadPackage["Load UObject Package"]
    LoadPackage --> CheckType["Check Export Type"]
    
    CheckType -->|"Item Definition"| CreateCreatorPackage["new CreatorPackage()"]
    CheckType -->|"Other Asset"| OtherHandler["Handle Other Asset Types"]
    
    CreateCreatorPackage --> TryConstruct["TryConstructCreator()"]
    TryConstruct -->|"Success"| Creator["UCreator Instance"]
    TryConstruct -->|"No Creator"| Skip["Skip Icon Generation"]
    
    Creator --> ParseForInfo["creator.ParseForInfo()"]
    ParseForInfo --> Draw["creator.Draw()"]
    Draw --> Bitmaps["SKBitmap[]"]
```

**System Entry Point:** The icon generation system is triggered when the application loads an item definition asset and calls `CreatorPackage.TryConstructCreator` to check if an icon creator exists for the asset type.

Sources: [FModel/Creator/CreatorPackage.cs:11-24](), [FModel/Creator/CreatorPackage.cs:34-159]()

## Core Components

The Icon Generation System consists of several key components that work together to transform `UObject` assets into rendered icons:

| Component | Purpose | Location |
|-----------|---------|----------|
| `CreatorPackage` | Factory class that maps asset export types to creator classes | [FModel/Creator/CreatorPackage.cs:11-266]() |
| `UCreator` | Abstract base class defining the two-phase parse/draw pattern | [FModel/Creator/Bases/UCreator.cs:11-228]() |
| `BaseIcon` | Primary Fortnite cosmetic icon creator (most common items) | [FModel/Creator/Bases/FN/BaseIcon.cs:21-320]() |
| `BaseIconStats` | Fortnite weapon/trap creator with statistics display | [FModel/Creator/Bases/FN/BaseIconStats.cs:18-334]() |
| `BaseCommunity` | Community design creator with custom styling | [FModel/Creator/Bases/FN/BaseCommunity.cs:18-282]() |
| `Utils` | Helper functions for image loading, text rendering, localization | [FModel/Creator/Utils.cs:26-416]() |
| `Typefaces` | Font loading and management for multi-language support | [FModel/Creator/Typefaces.cs:11-199]() |

Sources: [FModel/Creator/CreatorPackage.cs:11-266](), [FModel/Creator/Bases/UCreator.cs:11-228](), [FModel/Creator/Bases/FN/BaseIcon.cs:21-320](), [FModel/Creator/Utils.cs:26-416](), [FModel/Creator/Typefaces.cs:11-199]()

## CreatorPackage Factory

The `CreatorPackage` class implements a factory pattern that routes asset export types to specialized creator implementations. It maintains a large switch statement mapping 140+ Fortnite export types and several MultiVersus types to their appropriate creator classes.

### Export Type to Creator Mapping

**CreatorPackage Constructor Parameters:**
- `packageName`: Full package path of the asset
- `exportType`: `UObject` export type string (e.g., "AthenaCharacterItemDefinition")
- `uObject`: Lazy-loaded `UObject` instance
- `style`: `EIconStyle` enum controlling visual styling

**Key Creator Mappings:**

| Export Types | Creator Class | Purpose |
|--------------|---------------|---------|
| `AthenaCharacterItemDefinition`, `AthenaBackpackItemDefinition`, `AthenaPickaxeItemDefinition`, etc. (100+ types) | `BaseIcon` or `BaseCommunity` | Standard cosmetic items |
| `FortWeaponRangedItemDefinition`, `FortTrapItemDefinition`, `FortAccoladeItemDefinition` | `BaseIconStats` | Weapons/traps with statistics |
| `JunoAthenaCharacterItemOverrideDefinition`, `JunoAthenaDanceItemOverrideDefinition` | `BaseJuno` | Juno game mode overrides |
| `CharacterData` (MultiVersus) | `BaseFighter` | Character icons |
| `PerkGroup` (MultiVersus) | `BasePerkGroup` | Perk collection icons |

The factory checks the `_style` parameter to determine if community designs should be used, instantiating `BaseCommunity` instead of `BaseIcon` when `_style == EIconStyle.Cataba`.

Sources: [FModel/Creator/CreatorPackage.cs:18-24](), [FModel/Creator/CreatorPackage.cs:36-257]()

### Factory Method Flow

```mermaid
flowchart TD
    CreatorPackage["new CreatorPackage(name, type, uObject, style)"]
    CreatorPackage --> TryConstructCreator["TryConstructCreator(out creator)"]
    
    TryConstructCreator --> SwitchExportType["switch (_exportType)"]
    
    SwitchExportType -->|"140+ Fortnite types"| CheckStyle["Check _style"]
    CheckStyle -->|"EIconStyle.Cataba"| BaseCommunity["new BaseCommunity()"]
    CheckStyle -->|"Other"| BaseIcon["new BaseIcon()"]
    
    SwitchExportType -->|"Weapon/Trap types"| BaseIconStats["new BaseIconStats()"]
    SwitchExportType -->|"Juno override types"| BaseJuno["new BaseJuno()"]
    SwitchExportType -->|"MultiVersus types"| MVCreators["BaseFighter, BasePerkGroup, etc."]
    
    BaseCommunity --> ReturnTrue["return true"]
    BaseIcon --> ReturnTrue
    BaseIconStats --> ReturnTrue
    BaseJuno --> ReturnTrue
    MVCreators --> ReturnTrue
    
    SwitchExportType -->|"Unknown type"| ReturnFalse["creator = null<br/>return false"]
```

**Factory Pattern:** `TryConstructCreator` uses a switch statement on the `_exportType` field to instantiate the appropriate `UCreator` subclass. Returns `false` if no creator exists for the export type.

Sources: [FModel/Creator/CreatorPackage.cs:26-31](), [FModel/Creator/CreatorPackage.cs:34-258]()

## Two-Phase Pattern: ParseForInfo and Draw

All creator classes inherit from `UCreator` and implement a two-phase pattern that separates data extraction from rendering:

### Phase 1: ParseForInfo()

The `ParseForInfo()` method extracts all necessary information from the `UObject` asset and stores it in class fields. This includes:
- Display name and description (localized text)
- Preview image/texture references via `Utils.GetBitmap`
- Rarity colors and series backgrounds
- Gameplay tags (source, set, season)
- Item-specific properties (weapon stats, quest objectives, etc.)

### Phase 2: Draw()

The `Draw()` method uses SkiaSharp to render the extracted information into one or more `SKBitmap` instances. Returns an array of bitmaps (most creators return a single bitmap, but some like `BasePerkGroup` return multiple).

### Two-Phase Execution Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Package as "CreatorPackage"
    participant Creator as "UCreator Subclass"
    participant SkiaSharp as "SkiaSharp"
    
    App->>Package: new CreatorPackage(name, type, uObject, style)
    App->>Package: TryConstructCreator(out creator)
    Package->>Creator: new BaseIcon(uObject, style)
    Package-->>App: return true
    
    App->>Creator: ParseForInfo()
    Note over Creator: Extract all data:<br/>- DisplayName, Description<br/>- Preview image<br/>- Rarity/Series<br/>- Gameplay tags
    Creator->>Creator: Store in fields
    
    App->>Creator: Draw()
    Note over Creator: Render using stored data
    Creator->>SkiaSharp: new SKBitmap(width, height)
    Creator->>SkiaSharp: DrawBackground(canvas)
    Creator->>SkiaSharp: DrawPreview(canvas)
    Creator->>SkiaSharp: DrawDisplayName(canvas)
    Creator->>SkiaSharp: DrawDescription(canvas)
    Creator-->>App: return SKBitmap[]
```

**Two-Phase Separation:** Separating parsing from drawing allows creators to be reused with different visual styles, enables data inspection without rendering, and improves performance by deferring expensive rendering operations.

Sources: [FModel/Creator/Bases/UCreator.cs:25-26](), [FModel/Creator/Bases/FN/BaseIcon.cs:87-97](), [FModel/Creator/Bases/FN/BaseIcon.cs:125-133]()

## Font and Text Management

The `Typefaces` class manages font loading and selection based on game and language:

### Font Selection Logic

```mermaid
flowchart TD
    Language["User Language Setting"] --> GameCheck["Game Project Check"]
    
    GameCheck --> Fortnite["FORTNITEGAME"]
    GameCheck --> MultiVersus["MultiVersus (GUID)"]
    GameCheck --> Default["Default Fallback"]
    
    Fortnite --> LanguageSwitch["Language Switch"]
    LanguageSwitch --> Korean["Korean: AsiaERINM"]
    LanguageSwitch --> Japanese["Japanese: NotoSansJP-Bold"]
    LanguageSwitch --> Chinese["Chinese: NotoSansSC-Black"]
    LanguageSwitch --> Arabic["Arabic: NotoSansArabic-Black"]
    LanguageSwitch --> English["English: BurbankBigCondensed"]
    
    MultiVersus --> MVFonts["Norms/XiangHeHei Fonts"]
    Default --> BurbankFallback["Burbank Big Condensed Bold"]
```

Sources: [FModel/Creator/Typefaces.cs:63-191](), [FModel/Creator/Typefaces.cs:70-84](), [FModel/Views/Resources/Converters/StringToGameConverter.cs:21-21]()

### Text Rendering Features

The system provides advanced text rendering capabilities:

- **Multi-line Text**: Automatic line wrapping and CJK text splitting.
- **Font Scaling**: Dynamic font size adjustment via `Utils.GetMaxFontSize` based on available space.
- **Shaped Text**: HarfBuzz integration via `CustomSKShaper` for complex script rendering.
- **Localization**: Language-specific font selection and text processing using `UserSettings.Default.AssetLanguage`.

Sources: [FModel/Creator/Utils.cs:167-183](), [FModel/Creator/Utils.cs:304-365](), [FModel/Creator/Bases/FN/BaseCommunity.cs:171-180]()

## Image Processing Utilities

The `Utils` class provides comprehensive image processing functionality:

### Bitmap Processing Pipeline

```mermaid
flowchart LR
    UE4Asset["UE4 Asset<br/>Texture2D, Material, etc."] --> GetBitmap["GetBitmap() Methods"]
    
    GetBitmap --> TextureDecoding["Texture Decoding<br/>Platform-specific formats"]
    GetBitmap --> MaterialProcessing["Material Processing<br/>Extract texture parameters"]
    
    TextureDecoding --> SKBitmap["SKBitmap Creation"]
    MaterialProcessing --> SKBitmap
    
    SKBitmap --> Resize["Resize Operations<br/>Maintain aspect ratio"]
    Resize --> Effects["Visual Effects<br/>Filters, blending"]
    Effects --> Output["Final SKBitmap"]
```

Sources: [FModel/Creator/Utils.cs:63-134](), [FModel/Creator/Utils.cs:136-154]()

### Key Utility Functions

| Function | Purpose | Input Types |
|----------|---------|-------------|
| `GetBitmap()` | Extract bitmaps from UE4 assets | `UTexture2D`, `UMaterialInstanceConstant`, `FSoftObjectPath` |
| `ResizeWithRatio()` | Scale images maintaining aspect ratio | `SKBitmap`, dimensions |
| `TryGetDisplayAsset()` | Finds the high-quality catalog image for an item | `UObject` |
| `RemoveHtmlTags()` | Cleans text for rendering | `string` |

Sources: [FModel/Creator/Utils.cs:63-89](), [FModel/Creator/Utils.cs:136-154](), [FModel/Creator/Utils.cs:44-61](), [FModel/Creator/Utils.cs:32-42]()

# Asset Creation System

The Asset Creation System represents FModel's comprehensive solution for generating visual representations of game assets through SkiaSharp-based 2D rendering, providing a factory-driven approach to create game-specific icons and preview images.

---

# Page: Creator Architecture

# Creator Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Creator/Bases/FN/BaseCommunity.cs](FModel/Creator/Bases/FN/BaseCommunity.cs)
- [FModel/Creator/Bases/FN/BaseIcon.cs](FModel/Creator/Bases/FN/BaseIcon.cs)
- [FModel/Creator/Bases/FN/BaseIconStats.cs](FModel/Creator/Bases/FN/BaseIconStats.cs)
- [FModel/Creator/Bases/FN/BaseJuno.cs](FModel/Creator/Bases/FN/BaseJuno.cs)
- [FModel/Creator/Bases/MV/BaseFighter.cs](FModel/Creator/Bases/MV/BaseFighter.cs)
- [FModel/Creator/Bases/UCreator.cs](FModel/Creator/Bases/UCreator.cs)
- [FModel/Creator/CreatorPackage.cs](FModel/Creator/CreatorPackage.cs)
- [FModel/Creator/Typefaces.cs](FModel/Creator/Typefaces.cs)
- [FModel/Creator/Utils.cs](FModel/Creator/Utils.cs)
- [FModel/Framework/CustomSKShaper.cs](FModel/Framework/CustomSKShaper.cs)
- [FModel/Views/Resources/Converters/StringToGameConverter.cs](FModel/Views/Resources/Converters/StringToGameConverter.cs)

</details>



The Creator system generates visual icons for game assets using a factory pattern combined with a two-phase Parse/Draw lifecycle. The `CreatorPackage` factory detects asset types and constructs specialized `UCreator` subclasses that first extract metadata (`ParseForInfo`) and then render bitmaps (`Draw`) using SkiaSharp.

For Fortnite-specific creator implementations, see page 7.2. For MultiVersus creators, see page 7.3. For utility classes and font management, see page 7.4.

## Architecture Overview

The Creator architecture implements a factory pattern with a consistent two-phase lifecycle for all icon generation:

**Title: Creator System Architecture**

```mermaid
graph TB
    subgraph "Input [CreatorPackage Constructor]"
        PKG["packageName (string)"]
        ET["exportType (string)"]
        UO["uObject (Lazy&lt;UObject&gt;)"]
        ST["style (EIconStyle)"]
    end
    
    subgraph "Factory [CreatorPackage]"
        CP["CreatorPackage"]
        TCC["TryConstructCreator()"]
    end
    
    subgraph "Two-Phase Lifecycle"
        P["Phase 1:<br/>ParseForInfo()"]
        D["Phase 2:<br/>Draw()"]
    end
    
    subgraph "Creator Hierarchy"
        UC["UCreator<br/>(abstract)"]
        BI["BaseIcon"]
        BIS["BaseIconStats"]
        BC["BaseCommunity"]
        BJ["BaseJuno"]
        BF["BaseFighter"]
    end
    
    subgraph "Output"
        SKB["SKBitmap[]"]
    end
    
    PKG --> CP
    ET --> CP
    UO --> CP
    ST --> CP
    
    CP --> TCC
    TCC --> UC
    
    UC --> P
    P --> D
    D --> SKB
    
    UC -.-> BI
    UC -.-> BF
    BI -.-> BIS
    BI -.-> BC
    BI -.-> BJ
```

**Sources:** [FModel/Creator/CreatorPackage.cs:11-31](), [FModel/Creator/Bases/UCreator.cs:11-27]()

## Two-Phase Parse/Draw Pattern

All creators follow a mandatory two-phase pattern that separates metadata extraction from rendering. This allows the application to inspect asset properties without the overhead of rendering until the image is actually needed.

**Title: Two-Phase Creator Lifecycle**

```mermaid
sequenceDiagram
    participant CUE4ParseVM as CUE4ParseViewModel
    participant CreatorPackage
    participant UCreator
    participant Utils
    participant SkiaSharp
    
    Note over CUE4ParseVM,UCreator: Phase 1: Construction & Parsing
    CUE4ParseVM->>CreatorPackage: new CreatorPackage(pkgName, exportType, uObject, style)
    CUE4ParseVM->>CreatorPackage: TryConstructCreator(out creator)
    CreatorPackage->>UCreator: new BaseIcon(uObject, style)
    CUE4ParseVM->>UCreator: ParseForInfo()
    UCreator->>UCreator: Extract DisplayName, Description
    UCreator->>Utils: GetBitmap(previewImage)
    Utils-->>UCreator: Preview SKBitmap
    UCreator->>UCreator: Set Background, Border colors
    
    Note over CUE4ParseVM,SkiaSharp: Phase 2: Rendering
    CUE4ParseVM->>UCreator: Draw()
    UCreator->>SkiaSharp: new SKBitmap(Width, Height)
    UCreator->>SkiaSharp: new SKCanvas(bitmap)
    UCreator->>UCreator: DrawBackground(canvas)
    UCreator->>UCreator: DrawPreview(canvas)
    UCreator->>UCreator: DrawDisplayName(canvas)
    UCreator-->>CUE4ParseVM: SKBitmap[]
```

**Sources:** [FModel/Creator/Bases/UCreator.cs:25-26](), [FModel/Creator/Bases/FN/BaseIcon.cs:87-133]()

### Phase 1: ParseForInfo
The `ParseForInfo` method extracts all metadata from the `UObject`. It typically looks for display names, descriptions, and rarity information to set the `Background` and `Border` color arrays.

| Extracted Data | Code Entity | Source |
|---------------|-------------|--------|
| `DisplayName` | `UCreator.DisplayName` | `Object.TryGetValue(..., "DisplayName")` |
| `Description` | `UCreator.Description` | `Object.TryGetValue(..., "Description")` |
| `Preview` | `UCreator.Preview` | `Utils.GetBitmap(FSoftObjectPath)` |
| `Background` | `UCreator.Background` | Rarity/Series Hex colors |

**Sources:** [FModel/Creator/Bases/UCreator.cs:19-23](), [FModel/Creator/Bases/FN/BaseIcon.cs:30-85]()

### Phase 2: Draw
The `Draw` method uses the extracted metadata to render one or more `SKBitmap` objects. It manages the `SKCanvas` and calls internal protected drawing methods like `DrawBackground`, `DrawPreview`, and `DrawDisplayName`.

**Sources:** [FModel/Creator/Bases/FN/BaseIcon.cs:126-134](), [FModel/Creator/Bases/UCreator.cs:69-131]()

## CreatorPackage Factory

The `CreatorPackage` class implements the factory pattern to construct type-specific creators based on the Unreal Engine `exportType`.

### Factory Logic
The `TryConstructCreator` method contains a large switch statement mapping approximately 150+ export types to creator implementations. It handles specific game logic, such as switching between `BaseIcon` and `BaseCommunity` for Fortnite items based on the `EIconStyle`.

**Title: Export Type to Creator Mapping**

```mermaid
flowchart TD
    TCC["TryConstructCreator(out creator)"]
    Switch["switch (_exportType)"]
    
    TCC --> Switch
    
    Switch --> FnCosm["Fortnite Cosmetics<br/>(AthenaCharacterItemDefinition, etc.)"]
    Switch --> FnWeap["Fortnite Weapons<br/>(FortWeaponRangedItemDefinition)"]
    Switch --> MvChar["MultiVersus CharacterData"]
    Switch --> JunoOver["Juno Overrides"]
    
    FnCosm --> CheckStyle{"_style == Cataba?"}
    CheckStyle -->|Yes| BCom["new BaseCommunity"]
    CheckStyle -->|No| BIcon["new BaseIcon"]
    
    FnWeap --> BStats["new BaseIconStats"]
    MvChar --> BFighter["new BaseFighter"]
    JunoOver --> BJuno["new BaseJuno"]
```

**Sources:** [FModel/Creator/CreatorPackage.cs:34-257]()

## UCreator Base Class

The `UCreator` abstract class defines the contract and common functionality for all icon creators. It provides protected properties for asset data and reusable `SKPaint` objects.

### Core Properties
- `Object`: The underlying `UObject` being processed. [FModel/Creator/Bases/UCreator.cs:13]()
- `Style`: The visual style (e.g., Flat, NoBackground). [FModel/Creator/Bases/UCreator.cs:14]()
- `Width` / `Height`: Dimensions of the generated icon (default 512x512). [FModel/Creator/Bases/UCreator.cs:22-23]()
- `DisplayNamePaint`: Reusable paint for titles. [FModel/Creator/Bases/UCreator.cs:43-48]()

### Drawing Helpers
`UCreator` implements default rendering logic that can be overridden:
- `DrawBackground`: Handles linear or radial gradients based on the `Style`. [FModel/Creator/Bases/UCreator.cs:69-131]()
- `DrawPreview`: Draws the `Preview` bitmap or a `DefaultPreview` placeholder. [FModel/Creator/Bases/UCreator.cs:133-134]()
- `DrawDisplayName`: Handles text shaping and auto-scaling to fit the icon width. [FModel/Creator/Bases/UCreator.cs:158-185]()

**Sources:** [FModel/Creator/Bases/UCreator.cs:11-228]()

## Utility and Support Systems

### Utils Class
The `Utils` class provides critical helpers for the Creator system:
- `GetBitmap`: A multi-overload method to convert `FPackageIndex`, `UTexture2D`, or `UMaterialInstanceConstant` into an `SKBitmap`. [FModel/Creator/Utils.cs:63-134]()
- `TryGetDisplayAsset`: Specifically handles Fortnite's offer image obfuscation logic. [FModel/Creator/Utils.cs:44-61]()
- `GetMaxFontSize`: Iteratively calculates the largest font size that fits a specific width. [FModel/Creator/Utils.cs:167-190]()

**Sources:** [FModel/Creator/Utils.cs:26-200]()

### Typefaces and Text Shaping
The system uses `CustomSKShaper` (a wrapper around HarfBuzz) to handle complex text layout, especially for non-Latin scripts. The `Typefaces` class manages the loading of `.ufont` files from game archives to ensure icons use authentic game fonts.

**Sources:** [FModel/Framework/CustomSKShaper.cs:9-90](), [FModel/Creator/Typefaces.cs:11-199]()

---

# Page: Fortnite Icon Creators

# Fortnite Icon Creators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Creator/Bases/BB/BaseBreakersIcon.cs](FModel/Creator/Bases/BB/BaseBreakersIcon.cs)
- [FModel/Creator/Bases/FN/BaseBundle.cs](FModel/Creator/Bases/FN/BaseBundle.cs)
- [FModel/Creator/Bases/FN/BaseCommunity.cs](FModel/Creator/Bases/FN/BaseCommunity.cs)
- [FModel/Creator/Bases/FN/BaseIcon.cs](FModel/Creator/Bases/FN/BaseIcon.cs)
- [FModel/Creator/Bases/FN/BaseIconStats.cs](FModel/Creator/Bases/FN/BaseIconStats.cs)
- [FModel/Creator/Bases/FN/BaseItemAccessToken.cs](FModel/Creator/Bases/FN/BaseItemAccessToken.cs)
- [FModel/Creator/Bases/FN/BaseMaterialInstance.cs](FModel/Creator/Bases/FN/BaseMaterialInstance.cs)
- [FModel/Creator/Bases/FN/BaseMtxOffer.cs](FModel/Creator/Bases/FN/BaseMtxOffer.cs)
- [FModel/Creator/Bases/FN/BaseOfferDisplayData.cs](FModel/Creator/Bases/FN/BaseOfferDisplayData.cs)
- [FModel/Creator/Bases/FN/BasePlaylist.cs](FModel/Creator/Bases/FN/BasePlaylist.cs)
- [FModel/Creator/Bases/FN/BaseQuest.cs](FModel/Creator/Bases/FN/BaseQuest.cs)
- [FModel/Creator/Bases/FN/BaseSeason.cs](FModel/Creator/Bases/FN/BaseSeason.cs)
- [FModel/Creator/Bases/FN/BaseTandem.cs](FModel/Creator/Bases/FN/BaseTandem.cs)
- [FModel/Creator/Bases/FN/BaseUserControl.cs](FModel/Creator/Bases/FN/BaseUserControl.cs)
- [FModel/Creator/Bases/FN/Reward.cs](FModel/Creator/Bases/FN/Reward.cs)
- [FModel/Creator/Bases/SB/BaseGameModeInfo.cs](FModel/Creator/Bases/SB/BaseGameModeInfo.cs)
- [FModel/Creator/Bases/UCreator.cs](FModel/Creator/Bases/UCreator.cs)
- [FModel/Creator/Utils.cs](FModel/Creator/Utils.cs)
- [FModel/Resources/npcleftside.png](FModel/Resources/npcleftside.png)

</details>



This document details the Fortnite-specific icon creator implementations in the `FModel.Creator.Bases.FN` namespace. These creators handle over 140 Fortnite export types, implementing specialized parsing logic, visual layouts, and rendering techniques tailored to Fortnite's cosmetic system, weapon statistics, quest chains, and promotional content.

For information about the creator factory pattern and how these creators are instantiated, see [Creator Architecture](7.1). For details about the underlying SkiaSharp rendering system, see [Rendering System](6).

## Overview

The Fortnite creator system implements a hierarchical class structure extending `UCreator` to handle Fortnite's diverse asset types. The `CreatorPackage` factory maps export types to specialized creators, with `BaseIcon` serving as the primary implementation for most cosmetic items and other creators extending or replacing it for specific asset categories.

The system processes Fortnite assets through a two-phase pipeline: `ParseForInfo()` extracts metadata from the UObject structure, and `Draw()` renders the icon using SkiaSharp. Creators handle rarity colors, series backgrounds, gameplay tags, localization, and multi-language font support.

Sources: [FModel/Creator/Bases/FN/BaseIcon.cs:21-28](), [FModel/Creator/Bases/UCreator.cs:11-40]()

## Creator Class Hierarchy

**Fortnite Creator Inheritance Structure**

```mermaid
classDiagram
    class UCreator {
        <<abstract>>
        #Object: UObject
        #Style: EIconStyle
        +Preview: SKBitmap
        +Background: SKColor[]
        +Border: SKColor[]
        +DisplayName: string
        +Description: string
        +ParseForInfo()*
        +Draw()* SKBitmap[]
        #DrawBackground()
        #DrawPreview()
        #DrawTextBackground()
        #DrawDisplayName()
        #DrawDescription()
    }
    
    class BaseIcon {
        +SeriesBackground: SKBitmap
        #ShortDescription: string
        #CosmeticSource: string
        #UserFacingFlags: Dictionary
        +ParseForReward(isUsingDisplayAsset)
        #GetSeries(FPackageIndex)
        #GetRarity(EFortRarity)
        #GetCosmeticSet(setName)
        #GetCosmeticSeason(seasonNumber)
        #CheckGameplayTags(FGameplayTagContainer)
        #GetUserFacingFlags(userFacingFlags)
    }
    
    class BaseIconStats {
        -_statistics: IList~IconStat~
        -_headerHeight: int = 128
        -_screenLayer: bool
        -TryGetCurveTableStat()
        -DrawHeader()
        -DrawStatistics()
    }
    
    class BaseCommunity {
        -_design: CommunityDesign
        -_rarityName: string
        -_source: string
        -_season: string
        -_lowerDrawn: bool
        #CheckGameplayTags() override
        -DrawUserFacingFlags(customOnly)
    }
    
    class BaseQuest {
        -_count: int
        -_rewards: List~Reward~
        -_screenLayer: bool
        +AddCompletionReward()
        +DrawQuest()
    }

    class BaseBundle {
        -_quests: IList~BaseQuest~
    }
    
    UCreator <|-- BaseIcon
    BaseIcon <|-- BaseIconStats
    BaseIcon <|-- BaseCommunity
    BaseIcon <|-- BaseQuest
    BaseIcon <|-- BaseMaterialInstance
    UCreator <|-- BaseBundle
    UCreator <|-- BaseUserControl
    UCreator <|-- BaseSeason
    UCreator <|-- BaseOfferDisplayData
```

Sources: [FModel/Creator/Bases/UCreator.cs:11-27](), [FModel/Creator/Bases/FN/BaseIcon.cs:21-27](), [FModel/Creator/Bases/FN/BaseIconStats.cs:18-32](), [FModel/Creator/Bases/FN/BaseCommunity.cs:18-24](), [FModel/Creator/Bases/FN/BaseQuest.cs:18-36](), [FModel/Creator/Bases/FN/BaseBundle.cs:13-22](), [FModel/Creator/Bases/FN/BaseUserControl.cs:14-36](), [FModel/Creator/Bases/FN/BaseSeason.cs:20-33]()

## Asset Type Processing Pipeline

**Fortnite Icon Generation Flow**

```mermaid
flowchart TD
    CUE4ParseVM["CUE4ParseViewModel<br/>Extract(entry)"] --> CreatorPackage["CreatorPackage<br/>TryConstructCreator()"]
    
    CreatorPackage --> TypeSwitch{"Export Type?"}
    
    TypeSwitch -->|"AthenaCharacter..."| BaseIcon["BaseIcon<br/>new BaseIcon(uObject, style)"]
    TypeSwitch -->|"Weapon/Trap"| BaseIconStats["BaseIconStats<br/>new BaseIconStats(uObject, style)"]
    TypeSwitch -->|"Quest/Feat"| BaseQuest["BaseQuest<br/>new BaseQuest(uObject, style)"]
    TypeSwitch -->|"Bundle/Compendium"| BaseBundle["BaseBundle<br/>new BaseBundle(uObject, style)"]
    TypeSwitch -->|"CreativeOption"| BaseUserControl["BaseUserControl<br/>new BaseUserControl(uObject, style)"]
    
    BaseIcon --> StyleCheck{"Style == Cataba?"}
    StyleCheck -->|"Yes"| BaseCommunity["BaseCommunity<br/>new BaseCommunity(uObject, style, designName)"]
    StyleCheck -->|"No"| ParseBase["ParseForReward()<br/>Extract metadata"]
    
    BaseCommunity --> ParseCommunity["ParseForInfo()<br/>Load CommunityDesign"]
    BaseIconStats --> ParseStats["ParseForInfo()<br/>WeaponStatHandle extraction"]
    BaseQuest --> ParseQuest["ParseForInfo()<br/>Objectives + Rewards"]
    BaseBundle --> ParseBundle["ParseForInfo()<br/>QuestInfos collection"]
    BaseUserControl --> ParseUser["ParseForInfo()<br/>OptionValues extraction"]
    
    ParseBase --> Draw["Draw()<br/>DrawBackground()"]
    ParseCommunity --> DrawCommunity["Draw()<br/>Custom design layout"]
    ParseStats --> DrawStats["Draw()<br/>DrawHeader() + DrawStatistics()"]
    ParseQuest --> DrawQuest["DrawQuest()<br/>Quest layout"]
    ParseBundle --> DrawBundle["Draw()<br/>Multi-quest vertical layout"]
    
    Draw --> Output["SKBitmap[]"]
    DrawCommunity --> Output
    DrawStats --> Output
    DrawQuest --> Output
    DrawBundle --> Output
```

Sources: [FModel/Creator/Bases/FN/BaseIcon.cs:88-134](), [FModel/Creator/Bases/FN/BaseIconStats.cs:34-187](), [FModel/Creator/Bases/FN/BaseCommunity.cs:33-94](), [FModel/Creator/Bases/FN/BaseQuest.cs:57-150](), [FModel/Creator/Bases/FN/BaseBundle.cs:24-84](), [FModel/Creator/Bases/FN/BaseUserControl.cs:38-123]()

## BaseIcon - Standard Cosmetic Items

`BaseIcon` handles standard Fortnite cosmetics. It implements the core logic for rarity, series, and preview image resolution.

### Metadata Parsing

The `ParseForReward()` method extracts item metadata from the UObject structure:

**Rarity and Series Extraction**

```mermaid
flowchart LR
    Object["UObject"] --> TrySeries{"TryGetValue(Series)?"}
    
    TrySeries -->|"Yes"| LoadSeries["GetSeries(FPackageIndex)<br/>Extract colors + background"]
    TrySeries -->|"No"| TryDataList{"TryGetValue(DataList)?"}
    
    TryDataList -->|"Yes"| DataListSeries["GetSeries(FInstancedStruct[])<br/>Search for Series in array"]
    TryDataList -->|"No"| TryContainer{"TryGetValue(ComponentContainer)?"}
    
    TryContainer -->|"Yes"| ComponentSeries["GetSeries(FStructFallback)<br/>Find Series in Components"]
    TryContainer -->|"No"| DefaultRarity["GetRarity(EFortRarity)<br/>Default Uncommon"]
    
    LoadSeries --> Colors["Background: SKColor[]<br/>Border: SKColor[]<br/>SeriesBackground: SKBitmap"]
    DataListSeries --> Colors
    ComponentSeries --> Colors
    DefaultRarity --> Colors
```

Sources: [FModel/Creator/Bases/FN/BaseIcon.cs:30-86](), [FModel/Creator/Bases/FN/BaseIcon.cs:136-168]()

**Preview Image Resolution**

The system attempts to load preview images from multiple possible sources in priority order:
1. `DataList[].LargeIcon` or `DataList[].Icon` via `Utils.GetBitmap(dataList)` [FModel/Creator/Bases/FN/BaseIcon.cs:37-42]()
2. `DisplayAsset` if configured in settings [FModel/Creator/Bases/FN/BaseIcon.cs:47-48]()
3. `HeroDefinition` or `WeaponDefinition` [FModel/Creator/Bases/FN/BaseIcon.cs:49-50]()
4. `LargePreviewImage`, `EntryListIcon`, `SmallPreviewImage`, etc. [FModel/Creator/Bases/FN/BaseIcon.cs:51-56]()
5. `EventCalloutImage` (Material Instance) [FModel/Creator/Bases/FN/BaseIcon.cs:57-58]()
6. `IconBrush.ResourceObject` [FModel/Creator/Bases/FN/BaseIcon.cs:59-60]()

## BaseIconStats - Weapon and Trap Statistics

`BaseIconStats` extends `BaseIcon` to create horizontal stat cards for weapons and traps, extracting gameplay statistics from `UDataTable` objects [FModel/Creator/Bases/FN/BaseIconStats.cs:82-85]().

### Weapon Statistics Extraction

| Stat | Source Property | Calculation/Notes |
|------|-----------------|-------------------|
| Damage | `DmgPB` | Multiplied by `BulletsPerCartridge` if > 0 [FModel/Creator/Bases/FN/BaseIconStats.cs:103-107]() |
| Headshot | `DamageZone_Critical` | Clamped by `MaxDamagePerCartridge` (MDPC) [FModel/Creator/Bases/FN/BaseIconStats.cs:109-117]() |
| Magazine | `ClipSize` | Displays "Infinite" if > 999 or 0 [FModel/Creator/Bases/FN/BaseIconStats.cs:128-136]() |
| Fire Rate | `FiringRate` | Adjusted by `BurstFiringRate` and `CartridgePerFire` if applicable [FModel/Creator/Bases/FN/BaseIconStats.cs:138-144]() |
| Heat | `OverheatingMaxValue` | Calculated as `heatMax / heatPerShot` [FModel/Creator/Bases/FN/BaseIconStats.cs:150-155]() |

Sources: [FModel/Creator/Bases/FN/BaseIconStats.cs:82-170]()

## BaseCommunity - Community Design System

`BaseCommunity` implements custom layouts defined by `CommunityDesign` objects fetched from the FModel API [FModel/Creator/Bases/FN/BaseCommunity.cs:30]().

- **Rarity Overrides**: Uses `_design.Rarities` to load custom `Background`, `Upper`, and `Lower` bitmaps [FModel/Creator/Bases/FN/BaseCommunity.cs:131-157]().
- **Custom Fonts**: Applies `FontDesign` parameters (FontSize, Color, Shadow, Typeface) to `DisplayName` and `Description` [FModel/Creator/Bases/FN/BaseCommunity.cs:162-181]().
- **Tag Filtering**: Can be configured to draw only custom gameplay tag indicators [FModel/Creator/Bases/FN/BaseCommunity.cs:91]().

Sources: [FModel/Creator/Bases/FN/BaseCommunity.cs:71-94](), [FModel/Creator/Bases/FN/BaseCommunity.cs:131-181]()

## Quest and Bundle Creators

### BaseQuest
Handles individual challenge definitions.
- **Reward Extraction**: Parses `QuestDefinitionComponents` to find `FortQuestDefinitionComponent_Rewards` and extracts cosmetics, currency, or resources [FModel/Creator/Bases/FN/BaseQuest.cs:109-149]().
- **Objective Tracking**: Extracts `ObjectiveCompletionCount` and descriptions from the `Objectives` array [FModel/Creator/Bases/FN/BaseQuest.cs:90-107]().

### BaseBundle
Handles collections of quests, such as Battle Pass pages.
- **Recursive Parsing**: Iterates through `QuestInfos`, loading and parsing each quest definition in the chain [FModel/Creator/Bases/FN/BaseBundle.cs:33-49]().
- **Completion Rewards**: Parses `BundleCompletionRewards` to show items earned by finishing a specific number of challenges [FModel/Creator/Bases/FN/BaseBundle.cs:51-66]().

Sources: [FModel/Creator/Bases/FN/BaseQuest.cs:57-150](), [FModel/Creator/Bases/FN/BaseBundle.cs:24-69]()

## Creative and UI Creators

### BaseUserControl
Renders Creative mode and Playlist options as a vertical list of selectable values [FModel/Creator/Bases/FN/BaseUserControl.cs:114-123]().
- **Option Extraction**: Parses `OptionValues` (structs) or numeric ranges (`Min`/`Max`/`IncrementValue`) [FModel/Creator/Bases/FN/BaseUserControl.cs:51-108]().
- **Dynamic Sizing**: Adjusts the `Height` of the bitmap based on the number of options and description text wrapping [FModel/Creator/Bases/FN/BaseUserControl.cs:47-49](), [FModel/Creator/Bases/FN/BaseUserControl.cs:110-111]().

### BaseSeason
Renders Battle Pass schedules and season-wide rewards [FModel/Creator/Bases/FN/BaseSeason.cs:20-33]().
- **Page Parsing**: Extracts `PageList` from `AdditionalSeasonData`, capturing level/reward unlock requirements for each page [FModel/Creator/Bases/FN/BaseSeason.cs:55-94]().
- **Win Rewards**: Captures the "First Win" reward for the season [FModel/Creator/Bases/FN/BaseSeason.cs:42-53]().

Sources: [FModel/Creator/Bases/FN/BaseUserControl.cs:38-112](), [FModel/Creator/Bases/FN/BaseSeason.cs:35-97]()

## Utility and Helper Systems

### Reward Logic
The `Reward` class wraps a `BaseIcon` to represent an item earned via a quest or bundle.
- **Quantity Formatting**: Formats large numbers (e.g., 1000 -> "1k") and handles "x" prefixes [FModel/Creator/Bases/FN/Reward.cs:24-40]().
- **Banner Support**: Special handling for `HomebaseBannerIcon` assets [FModel/Creator/Bases/FN/Reward.cs:46-55]().

### Utils
Provides shared logic for SkiaSharp bitmap manipulation and Unreal asset loading.
- **TryGetDisplayAsset**: Logic for finding shop-specific `MaterialInstanceConstant` images [FModel/Creator/Utils.cs:44-61]().
- **GetBitmap**: Multi-overload method to resolve `SKBitmap` from `FPackageIndex`, `FSoftObjectPath`, or `UTexture2D` [FModel/Creator/Utils.cs:63-134]().
- **Text Utilities**: Handles HTML tag removal and calculating max font size for a given area [FModel/Creator/Utils.cs:32-42](), [FModel/Creator/Utils.cs:167-183]().

Sources: [FModel/Creator/Bases/FN/Reward.cs:10-164](), [FModel/Creator/Utils.cs:26-183]()

---

# Page: MultiVersus Icon Creators

# MultiVersus Icon Creators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Creator/Bases/BB/BaseBreakersIcon.cs](FModel/Creator/Bases/BB/BaseBreakersIcon.cs)
- [FModel/Creator/Bases/FN/BaseMaterialInstance.cs](FModel/Creator/Bases/FN/BaseMaterialInstance.cs)
- [FModel/Creator/Bases/FN/BaseMtxOffer.cs](FModel/Creator/Bases/FN/BaseMtxOffer.cs)
- [FModel/Creator/Bases/FN/BaseOfferDisplayData.cs](FModel/Creator/Bases/FN/BaseOfferDisplayData.cs)
- [FModel/Creator/Bases/MV/BasePandaIcon.cs](FModel/Creator/Bases/MV/BasePandaIcon.cs)
- [FModel/Creator/Bases/MV/BaseQuest.cs](FModel/Creator/Bases/MV/BaseQuest.cs)
- [FModel/Creator/Bases/SB/BaseGameModeInfo.cs](FModel/Creator/Bases/SB/BaseGameModeInfo.cs)
- [FModel/Creator/Bases/SB/BaseSpellIcon.cs](FModel/Creator/Bases/SB/BaseSpellIcon.cs)

</details>



This document covers the icon generation system specifically designed for MultiVersus (internally referred to as "PandaGame"). These creators generate visual representations of game items such as fighters, perks, emotes, skins, and other cosmetic items using the SkiaSharp graphics library.

For information about the general creator architecture and factory pattern, see [Creator Architecture](#7.1). For Fortnite-specific creators, see [Fortnite Icon Creators](#7.2). For creator utilities and font management, see [Creator Utilities & Fonts](#7.4).

---

## Overview

The MultiVersus creator system implements specialized icon generators for the game MultiVersus, which is detected using the internal identifier `711c5e95dc094ca58e5f16bd48e751d6`. The system consists of specialized classes for fighters, perks, and generic rewards, as well as supporting legacy or game-specific bases for titles like *Breakers* and *Spellbreak*.

**Creator Classes:**

| Creator Class | Purpose | Export Types Handled |
|--------------|---------|---------------------|
| `BaseFighter` | Character/fighter portraits with detailed information | `CharacterData` |
| `BasePerkGroup` | Collection of perk icons | `PerkGroup` |
| `BasePandaIcon` | Generic icon for various cosmetic items | 12+ different export types |
| `BaseQuest` | Quest/challenge display with reward preview | `QuestData` |
| `BaseBreakersIcon` | Legacy support for *Breakers* | Various |
| `BaseSpellIcon` | Support for *Spellbreak* | `GCosmeticCard` and others |

Sources: [FModel/Creator/Bases/MV/BasePandaIcon.cs:13-17](), [FModel/Creator/Bases/MV/BaseQuest.cs:9-11](), [FModel/Creator/Bases/BB/BaseBreakersIcon.cs:9-10](), [FModel/Creator/Bases/SB/BaseSpellIcon.cs:12-13]()

---

## Creator Type Mapping

The MultiVersus ecosystem utilizes `BasePandaIcon` as its primary engine for generic item rendering.

```mermaid
graph TB
    subgraph "MultiVersus Specialized"
        Fighter["BaseFighter"]
        PerkGroup["BasePerkGroup"]
        Quest["BaseQuest"]
    end

    subgraph "BasePandaIcon Routing"
        Panda["BasePandaIcon"]
        T1["StatTrackingBundleData"]
        T2["AnnouncerPackData"]
        T3["ProfileIconData"]
        T4["RingOutVfxData"]
        T5["BannerData"]
        T6["EmoteData"]
        T7["SkinData"]
        T8["PerkData"]
    end

    Quest --|> Panda
    T1 --> Panda
    T2 --> Panda
    T3 --> Panda
    T4 --> Panda
    T5 --> Panda
    T6 --> Panda
    T7 --> Panda
    T8 --> Panda
```

Sources: [FModel/Creator/Bases/MV/BasePandaIcon.cs:41-56](), [FModel/Creator/Bases/MV/BaseQuest.cs:9]()

---

## BasePandaIcon - Generic Item Creator

The `BasePandaIcon` class is the foundation for MultiVersus cosmetic rendering. It handles the logic for mapping internal export types to user-facing item categories and rarities.

### Data Mapping and Rarity

The class uses a large switch statement in `ParseForInfo` to determine the `EItemType` based on the `Object.ExportType` [FModel/Creator/Bases/MV/BasePandaIcon.cs:41-56](). It also extracts the rarity to determine the background color scheme [FModel/Creator/Bases/MV/BasePandaIcon.cs:59]().

| Export Type | Internal Item Type |
|-------------|-------------------|
| `StatTrackingBundleData` | `Badge` |
| `AnnouncerPackData` | `Announcer` |
| `ProfileIconData` | `ProfileIcon` |
| `RingOutVfxData` | `Ringout` |
| `BannerData` | `Banner` |
| `EmoteData` | `Sticker` |
| `TauntData` | `Emote` |
| `SkinData` | `Variant` |
| `PerkData` | `Perk` or `SignaturePerk` |

### Rendering Features
- **Backgrounds:** Uses a two-color gradient based on rarity (Common, Rare, Epic, Legendary) [FModel/Creator/Bases/MV/BasePandaIcon.cs:112-142]().
- **Pictograms:** Displays icons for "Unlocked" status or internal "Slugs" (e.g., gold, gleamium, toasts) [FModel/Creator/Bases/MV/BasePandaIcon.cs:74-85]().
- **Economy Glossary:** Loads `DT_EconomyGlossary.DT_EconomyGlossary` to resolve localized names for item types [FModel/Creator/Bases/MV/BasePandaIcon.cs:90-95]().

Sources: [FModel/Creator/Bases/MV/BasePandaIcon.cs:35-96]()

---

## BaseQuest - Quest Display

The `BaseQuest` class extends `BasePandaIcon` to handle `QuestData`. Its primary responsibility is extracting reward information from the `QuestCompletionRewards` array [FModel/Creator/Bases/MV/BaseQuest.cs:17-18]().

### Reward Preview Logic
1. It attempts to find an `AssetReward` within the quest data [FModel/Creator/Bases/MV/BaseQuest.cs:26]().
2. If found, it instantiates a nested `BasePandaIcon` for that asset to use its preview image [FModel/Creator/Bases/MV/BaseQuest.cs:29-31]().
3. If the reward is a standard type (like Account XP or Battlepass XP), it uses predefined icons from the `EQuestRewardType` enumeration [FModel/Creator/Bases/MV/BaseQuest.cs:33-36]().

Sources: [FModel/Creator/Bases/MV/BaseQuest.cs:15-42]()

---

## Additional Game Bases

FModel includes creators for other titles that share similar architectural patterns with the icon system.

### BaseBreakersIcon (*Breakers*)
Used for *World Explorers / Breakers*. It is a simple implementation of `BaseIcon` that:
- Sets a specific gradient background: `t_TextGradient` [FModel/Creator/Bases/BB/BaseBreakersIcon.cs:13]().
- Extracts `IconTextureAssetData` or `UnlockPortraitGuideImage` for the preview [FModel/Creator/Bases/BB/BaseBreakersIcon.cs:20-21]().
- Renders standard display name and description fields [FModel/Creator/Bases/BB/BaseBreakersIcon.cs:23-26]().

### BaseSpellIcon (*Spellbreak*)
A more complex implementation for *Spellbreak* (g3):
- **Dynamic Sizing:** If the export type is a `GCosmeticCard`, it uses a 1536x450 canvas; otherwise, it defaults to 512x512 [FModel/Creator/Bases/SB/BaseSpellIcon.cs:27-28]().
- **Rarity Integration:** Loads colors from `DT_RarityColors.DT_RarityColors` by stripping the `EXRarity::` prefix from the rarity name [FModel/Creator/Bases/SB/BaseSpellIcon.cs:84-96]().
- **Layered Backgrounds:** Combines a primary `HUDAccentFillBox` with an overlay `ItemBGStatic_UIT` using transparency [FModel/Creator/Bases/SB/BaseSpellIcon.cs:46-47](), [FModel/Creator/Bases/SB/BaseSpellIcon.cs:67-70]().

### BaseGameModeInfo (*Spellbreak*)
Specialized for displaying game mode portraits.
- Fixed dimensions: 738x1024 [FModel/Creator/Bases/SB/BaseGameModeInfo.cs:15-16]().
- Features a small 25px resized icon drawn at the top-left (5, 5) [FModel/Creator/Bases/SB/BaseGameModeInfo.cs:27-28](), [FModel/Creator/Bases/SB/BaseGameModeInfo.cs:44-48]().

Sources: [FModel/Creator/Bases/BB/BaseBreakersIcon.cs:9-42](), [FModel/Creator/Bases/SB/BaseSpellIcon.cs:12-97](), [FModel/Creator/Bases/SB/BaseGameModeInfo.cs:9-49]()

---

## Technical Implementation: Material Instances

The `BaseMaterialInstance` class (inherited by many MultiVersus/Fortnite creators) provides logic for extracting textures and colors from Unreal Engine Material Instances.

```mermaid
graph TD
    Start["ParseForInfo()"] --> IsMI{"Is UMaterialInstanceConstant?"}
    IsMI -->|Yes| LoopTex["Loop TextureParameterValues"]
    LoopTex --> FoundTex{"Match Name?"}
    FoundTex -->|"SeriesTexture"| GetSeries["GetSeries()"]
    FoundTex -->|"TextureA/OfferImage"| SetPreview["Set Preview Bitmap"]
    
    SetPreview --> CheckColor{"Has Vector Parameters?"}
    CheckColor -->|No| Parent{"Try Load Parent Material"}
    Parent -->|Success| LoopTex
    CheckColor -->|Yes| SetColors["Set Background/Border Colors"]
```

**Key Functions:**
- **Parent Traversal:** If parameters are missing, it recursively checks the "Parent" property [FModel/Creator/Bases/FN/BaseMaterialInstance.cs:40-48]().
- **Texture Parameters:** Specifically looks for `SeriesTexture`, `TextureA`, `TextureB`, `OfferImage`, and `CarTexture` [FModel/Creator/Bases/FN/BaseMaterialInstance.cs:26-37]().
- **Color Parameters:** Extracts `Background_Color_A` and `Background_Color_B` to define the icon's theme [FModel/Creator/Bases/FN/BaseMaterialInstance.cs:61-70]().

Sources: [FModel/Creator/Bases/FN/BaseMaterialInstance.cs:10-72]()

---

# Page: Creator Utilities & Fonts

# Creator Utilities & Fonts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Creator/Bases/FN/BaseCommunity.cs](FModel/Creator/Bases/FN/BaseCommunity.cs)
- [FModel/Creator/Bases/FN/BaseIcon.cs](FModel/Creator/Bases/FN/BaseIcon.cs)
- [FModel/Creator/Bases/FN/BaseIconStats.cs](FModel/Creator/Bases/FN/BaseIconStats.cs)
- [FModel/Creator/Bases/FN/BaseJuno.cs](FModel/Creator/Bases/FN/BaseJuno.cs)
- [FModel/Creator/Bases/MV/BaseFighter.cs](FModel/Creator/Bases/MV/BaseFighter.cs)
- [FModel/Creator/Bases/UCreator.cs](FModel/Creator/Bases/UCreator.cs)
- [FModel/Creator/CreatorPackage.cs](FModel/Creator/CreatorPackage.cs)
- [FModel/Creator/Typefaces.cs](FModel/Creator/Typefaces.cs)
- [FModel/Creator/Utils.cs](FModel/Creator/Utils.cs)
- [FModel/Framework/CustomSKShaper.cs](FModel/Framework/CustomSKShaper.cs)
- [FModel/Views/Resources/Converters/StringToGameConverter.cs](FModel/Views/Resources/Converters/StringToGameConverter.cs)

</details>



## Overview

This document covers the utility functions and font management system that support the icon generation pipeline. The `Utils` helper class provides essential services for bitmap manipulation, text measurement, multi-line text rendering, and localization. The `Typefaces` class implements multi-language font management with game-specific and language-specific font selection. Together, these systems enable the creator framework to generate icons with properly formatted, localized text that renders correctly across all supported languages.

For information about the overall creator architecture and the two-phase Parse/Draw pattern, see [Creator Architecture](#7.1). For details on specific creator implementations that use these utilities, see [Fortnite Icon Creators](#7.2) and [MultiVersus Icon Creators](#7.3).

---

## System Architecture

The utilities and font systems act as shared infrastructure for all creator implementations:

```mermaid
graph TB
    subgraph "Creator Implementations"
        BaseIcon["BaseIcon"]
        BaseIconStats["BaseIconStats"]
        BaseCommunity["BaseCommunity"]
        BaseFighter["BaseFighter"]
        OtherCreators["Other Creators..."]
    end
    
    subgraph "Utility Layer"
        Utils["Utils<br/>(Static Helper Class)"]
        Typefaces["Typefaces<br/>(Font Manager)"]
    end
    
    subgraph "Core Functions"
        BitmapOps["Bitmap Operations<br/>GetBitmap, Resize, etc."]
        TextOps["Text Operations<br/>DrawMultilineText<br/>GetMaxFontSize"]
        Localization["Localization<br/>GetLocalizedResource"]
        HTMLRemoval["HTML Tag Removal"]
        CJKSupport["CJK Text Splitting"]
    end
    
    subgraph "Font System"
        FontSelection["Font Selection<br/>Language-based"]
        FontLoading["Dynamic Loading<br/>OnTheFly method"]
        GameFonts["Game-specific Fonts<br/>Fortnite/MultiVersus"]
    end
    
    subgraph "External Dependencies"
        CUE4Parse["CUE4Parse Provider"]
        SkiaSharp["SkiaSharp Graphics"]
        HarfBuzz["HarfBuzz Shaping"]
        UserSettings["UserSettings"]
    end
    
    BaseIcon --> Utils
    BaseIconStats --> Utils
    BaseCommunity --> Utils
    BaseFighter --> Utils
    OtherCreators --> Utils
    
    BaseIcon -.->|"Uses fonts from"| Typefaces
    BaseIconStats -.->|"Uses fonts from"| Typefaces
    BaseCommunity -.->|"Uses fonts from"| Typefaces
    
    Utils --> BitmapOps
    Utils --> TextOps
    Utils --> Localization
    Utils --> HTMLRemoval
    Utils --> CJKSupport
    Utils -.->|"Static property"| Typefaces
    
    Typefaces --> FontSelection
    Typefaces --> FontLoading
    Typefaces --> GameFonts
    
    BitmapOps --> CUE4Parse
    BitmapOps --> SkiaSharp
    TextOps --> SkiaSharp
    TextOps --> HarfBuzz
    CJKSupport --> UserSettings
    Localization --> CUE4Parse
    FontSelection --> UserSettings
    FontLoading --> CUE4Parse
```

**Sources**: [FModel/Creator/Utils.cs:1-416](), [FModel/Creator/Typefaces.cs:1-199](), [FModel/Creator/Bases/FN/BaseIcon.cs:1-320]()

---

## Utils Helper Class

The `Utils` static class provides a comprehensive set of helper methods used throughout the creator system. It is defined in [FModel/Creator/Utils.cs:26-416]().

### Key Properties

| Property | Type | Purpose |
|----------|------|---------|
| `Typefaces` | `Typefaces` | Static reference to the font management system |
| `_applicationView` | `ApplicationViewModel` | Access to CUE4Parse provider and application services |
| `_htmlRegex` | `Regex` | Compiled regex for removing HTML tags |

**Sources**: [FModel/Creator/Utils.cs:28-30]()

### Bitmap Manipulation

The `Utils` class provides multiple overloaded methods for loading and converting bitmaps from various Unreal Engine asset types:

```mermaid
graph LR
    subgraph "Input Types"
        FPackageIndex["FPackageIndex"]
        FSoftObjectPath["FSoftObjectPath"]
        UTexture2D["UTexture2D"]
        UMaterialInstanceConstant["UMaterialInstanceConstant"]
        FInstancedStruct["FInstancedStruct[]"]
        String["String path"]
        ByteArray["byte[]"]
        Base64["Base64 string"]
    end
    
    subgraph "GetBitmap Overloads"
        GetBitmapPI["GetBitmap(FPackageIndex)"]
        GetBitmapSOP["GetBitmap(FSoftObjectPath)"]
        GetBitmapTex["GetBitmap(UTexture2D)"]
        GetBitmapMat["GetBitmap(UMaterialInstanceConstant)"]
        GetBitmapIS["GetBitmap(FInstancedStruct[])"]
        GetBitmapStr["GetBitmap(string)"]
        GetBitmapBytes["GetBitmap(byte[])"]
        GetBitmapB64["GetB64Bitmap(string)"]
    end
    
    subgraph "Processing"
        LoadTexture["Load & Decode Texture"]
        ExtractParam["Extract Material Parameter"]
        Resize["Resize Operations"]
    end
    
    Output["SKBitmap"]
    
    FPackageIndex --> GetBitmapPI
    FSoftObjectPath --> GetBitmapSOP
    UTexture2D --> GetBitmapTex
    UMaterialInstanceConstant --> GetBitmapMat
    FInstancedStruct --> GetBitmapIS
    String --> GetBitmapStr
    ByteArray --> GetBitmapBytes
    Base64 --> GetBitmapB64
    
    GetBitmapPI --> LoadTexture
    GetBitmapSOP --> LoadTexture
    GetBitmapTex --> LoadTexture
    GetBitmapMat --> ExtractParam
    GetBitmapIS --> GetBitmapSOP
    GetBitmapStr --> GetBitmapSOP
    GetBitmapBytes --> Output
    
    LoadTexture --> Output
    ExtractParam --> LoadTexture
    
    Output --> Resize
```

**Key Methods**:

- `GetBitmap(FPackageIndex)` [FModel/Creator/Utils.cs:63-89]() - Recursively loads package index exports and extracts textures. It checks for `UTexture2D`, `UMaterialInstanceConstant`, and `FInstancedStruct` containers.
- `GetBitmap(UTexture2D)` [FModel/Creator/Utils.cs:133]() - Decodes texture using platform-specific settings (`UserSettings.Default.CurrentDir.TexturePlatform`) and converts to `SKBitmap`.
- `GetBitmap(UMaterialInstanceConstant)` [FModel/Creator/Utils.cs:106-128]() - Iterates through `TextureParameterValues` looking for specific names like "MainTex", "OfferImage", or "NPC-Portrait".
- `Resize`, `ResizeWithRatio` [FModel/Creator/Utils.cs:136-154]() - Bitmap resizing with ratio preservation using `SKFilterQuality.Medium`.

**Sources**: [FModel/Creator/Utils.cs:63-154]()

### Text Measurement and Sizing

The `GetMaxFontSize` method implements a binary search algorithm to find the maximum font size that fits text within a given width:

```mermaid
graph TD
    Start["GetMaxFontSize<br/>(sectorSize, typeface, text)"]
    Init["Initialize<br/>min = 0<br/>max = maxFont (100)"]
    Calculate["value = min + (max - min) / 2"]
    Measure["Measure text width<br/>with current font size"]
    TooWide{"Width ><br/>sectorSize?"}
    UpdateMax["max = value"]
    UpdateMin["min = value"]
    Check{"abs(last - value) <=<br/>degreeOfCertainty?"}
    Return["Return last value"]
    
    Start --> Init
    Init --> Calculate
    Calculate --> Measure
    Measure --> TooWide
    TooWide -->|Yes| UpdateMax
    TooWide -->|No| UpdateMin
    UpdateMax --> Check
    UpdateMin --> Check
    Check -->|Yes| Return
    Check -->|No| Calculate
```

This algorithm ensures text fits within available space while maximizing readability. It's particularly important for multi-language support where text lengths vary significantly.

**Sources**: [FModel/Creator/Utils.cs:167-194]()

### Localization Support

The `Utils` class provides methods to retrieve localized strings from the game's internationalization system:

| Method | Signature | Purpose |
|--------|-----------|---------|
| `GetLocalizedResource` | `(string @namespace, string key, string defaultValue)` | Retrieves localized text with fallback |
| `GetLocalizedResource<T>` | `(T @enum)` where T : Enum | Gets localized enum description |

These methods access the CUE4Parse provider's internationalization system and return title-cased, properly formatted strings. The enum overload uses the enum's `Description` attribute as the lookup key.

**Sources**: [FModel/Creator/Utils.cs:196-204]()

### HTML Tag Removal

The `RemoveHtmlTags` method strips HTML markup from description text using regex matching:

```csharp
// Example input:  "Part of the <SetName>Example Set</> collection."
// Example output: "Part of the Example Set collection."
```

This is necessary because Unreal Engine's localization system often includes HTML-like tags for rich text formatting that need to be removed for plain text rendering.

**Sources**: [FModel/Creator/Utils.cs:32-42]()

---

## Multi-Line Text Rendering

The `Utils` class provides sophisticated multi-line text rendering with support for center, left, and right alignment, and special handling for CJK languages.

### Text Splitting Pipeline

```mermaid
flowchart TD
    Input["Input: Text string<br/>Paint, maxWidth"]
    CheckEmpty{"Empty or<br/>whitespace?"}
    ReturnNull["Return null"]
    
    SplitNewlines["Split by \\n"]
    
    CheckCJK{"Language is<br/>CJK?"}
    SplitSpaces["Split by spaces"]
    SplitCJK["SplitCKJText<br/>Complex splitting"]
    
    ProcessWords["For each word"]
    MeasureWord["Measure word width"]
    CheckFit{"Width + word ><br/>maxWidth?"}
    NewLine["Add current line to result<br/>Start new line with word"]
    AppendWord["Append word to current line"]
    
    FinalLine["Add final line"]
    Return["Return List<string>"]
    
    Input --> CheckEmpty
    CheckEmpty -->|Yes| ReturnNull
    CheckEmpty -->|No| SplitNewlines
    
    SplitNewlines --> CheckCJK
    CheckCJK -->|No| SplitSpaces
    CheckCJK -->|Yes| SplitCJK
    
    SplitSpaces --> ProcessWords
    SplitCJK --> ProcessWords
    
    ProcessWords --> MeasureWord
    MeasureWord --> CheckFit
    CheckFit -->|Yes| NewLine
    CheckFit -->|No| AppendWord
    NewLine --> ProcessWords
    AppendWord --> ProcessWords
    ProcessWords --> FinalLine
    FinalLine --> Return
```

**Key Methods**:

- `SplitLines(string, SKPaint, float)` [FModel/Creator/Utils.cs:369-415]() - Main text splitting logic.
- `DrawCenteredMultilineText` [FModel/Creator/Utils.cs:220-254]() - Renders centered multi-line text with max line limit.
- `DrawMultilineText` [FModel/Creator/Utils.cs:256-292]() - Renders multi-line text with alignment and dynamic font sizing.

**Sources**: [FModel/Creator/Utils.cs:220-415]()

### CJK Text Splitting Algorithm

For Chinese, Japanese, and Korean languages, word splitting is more complex because these languages don't use spaces to separate words. The `SplitCKJText` method implements a sophisticated algorithm:

```mermaid
graph TB
    Input["Input: Japanese/Korean/Chinese text"]
    
    subgraph "Regex Splitting Stages"
        Stage1["Stage 1: Split by keywords<br/>(kanji, hiragana, katakana, alphanumeric)"]
        Stage2["Stage 2: Split by joshi<br/>(Japanese particles)"]
        Stage3["Stage 3: Split by opening brackets"]
        Stage4["Stage 4: Split by closing brackets"]
    end
    
    subgraph "Token Processing"
        CheckBracketOpen{"Opening<br/>bracket?"}
        StorePrev["Store in prevWord<br/>Wait for next token"]
        CheckBracketClose{"Closing<br/>bracket?"}
        AppendToLast["Append to last result"]
        CheckJoshi{"Joshi particle<br/>or period?"}
        Combine["Combine with previous"]
        AddToken["Add as new token"]
    end
    
    Output["Output: Array of word tokens"]
    
    Input --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    Stage4 --> CheckBracketOpen
    
    CheckBracketOpen -->|Yes| StorePrev
    CheckBracketOpen -->|No| CheckBracketClose
    CheckBracketClose -->|Yes| AppendToLast
    CheckBracketClose -->|No| CheckJoshi
    CheckJoshi -->|Yes| Combine
    CheckJoshi -->|No| AddToken
    
    StorePrev --> Output
    AppendToLast --> Output
    Combine --> Output
    AddToken --> Output
```

The algorithm uses multiple regex patterns to identify keywords (Kanji, hiragana, katakana), joshi (Japanese grammatical particles), and punctuation for proper line breaking.

**Sources**: [FModel/Creator/Utils.cs:294-365]()

---

## Typefaces System

The `Typefaces` class manages font selection and loading for different games and languages. It maintains a set of `SKTypeface` properties for different UI elements and dynamically loads fonts from game files.

### Font Properties

| Property | Type | Usage |
|----------|------|-------|
| `Default` | `SKTypeface` | Fallback font (Burbank Big Condensed Bold) |
| `DisplayName` | `SKTypeface` | Main item names |
| `Description` | `SKTypeface` | Item descriptions |
| `Bottom` | `SKTypeface` | Source/Season text (null for CJK) |
| `Bundle` | `SKTypeface` | Quest/Bundle icons |
| `TandemDisplayName` | `SKTypeface` | Tandem character icons |

**Sources**: [FModel/Creator/Typefaces.cs:53-61](), [FModel/Creator/Typefaces.cs:68]()

### Language-Based Font Selection

The `Typefaces` constructor implements game-specific and language-specific font selection:

```mermaid
graph TD
    Constructor["Typefaces Constructor"]
    CheckGame{"Game?"}
    
    subgraph "Fortnite Fonts"
        FNDisplay{"DisplayName<br/>Language?"}
        FNDisplayKorean["AsiaERINM"]
        FNDisplayRussian["BurbankBigCondensed-Black"]
        FNDisplayJapanese["NotoSansJP-Bold"]
        FNDisplayArabic["NotoSansArabic-Black"]
        FNDisplayChinese["NotoSansSC/TC-Black"]
        FNDisplayDefault["(Use Default)"]
    end
    
    subgraph "MultiVersus Fonts"
        MVDisplay{"DisplayName<br/>Language?"}
        MVDisplayChinese["XiangHeHeiSCPro-Heavy"]
        MVDisplayDefault["Norms-Pro-ExtraBold-Italic"]
    end
    
    Constructor --> CheckGame
    CheckGame -->|"FORTNITEGAME"| FNDisplay
    CheckGame -->|"PANDAGAME"| MVDisplay
    
    FNDisplay -->|Korean| FNDisplayKorean
    FNDisplay -->|Russian| FNDisplayRussian
    FNDisplay -->|Japanese| FNDisplayJapanese
    FNDisplay -->|Arabic| FNDisplayArabic
    FNDisplay -->|Chinese| FNDisplayChinese
    FNDisplay -->|Other| FNDisplayDefault
```

**Fortnite Font Paths**:
- Base path: `FortniteGame/Plugins/FortUILibrary/Content/Fonts/` [FModel/Creator/Typefaces.cs:17]()
- Font files use `.ufont` extension [FModel/Creator/Typefaces.cs:14]()

**MultiVersus (PandaGame) Font Paths**:
- Base path: `/Game/Panda_Main/UI/Fonts/` [FModel/Creator/Typefaces.cs:44]()
- Custom fonts like `TT_Norms_Std_Condensed_ExtraBold_Italic` [FModel/Creator/Typefaces.cs:45]()

**Sources**: [FModel/Creator/Typefaces.cs:63-191]()

### Dynamic Font Loading

The `OnTheFly` method loads fonts dynamically from game archives at runtime:

```mermaid
sequenceDiagram
    participant Creator as "Creator (Draw phase)"
    participant Typefaces as "Typefaces"
    participant OnTheFly as "OnTheFly Method"
    participant Provider as "CUE4Parse Provider"
    participant Stream as "MemoryStream"
    participant SKTypeface as "SKTypeface"
    
    Creator->>Typefaces: Access font property
    Note over Typefaces: Font already loaded<br/>during initialization
    
    Note over OnTheFly: Called during Typefaces construction
    OnTheFly->>Provider: TrySaveAsset(path)
    Provider-->>OnTheFly: byte[] data
    
    alt UE5.6+
        OnTheFly->>Stream: new MemoryStream(data)<br/>Position = 4
    else Earlier versions
        OnTheFly->>Stream: new MemoryStream(data)<br/>Position = 0
    end
    
    OnTheFly->>SKTypeface: FromStream(stream)
    SKTypeface-->>OnTheFly: SKTypeface instance
    OnTheFly-->>Typefaces: SKTypeface
    Typefaces-->>Creator: Font ready for use
```

The method handles version-specific differences in font file formats - UE5.6+ requires skipping the first 4 bytes of the stream [FModel/Creator/Typefaces.cs:195]().

**Sources**: [FModel/Creator/Typefaces.cs:193-198]()

---

## Integration with Creators

### Usage in BaseIcon

The `BaseIcon` class demonstrates typical usage of the utility and font systems. It uses `Utils.GetBitmap` to resolve item previews from various properties like `LargePreviewImage`, `HeroDefinition`, or `IconBrush` [FModel/Creator/Bases/FN/BaseIcon.cs:45-61]().

**Paint Initialization**:
- `DisplayNamePaint.Typeface` is initialized to `Utils.Typefaces.DisplayName` [FModel/Creator/Bases/UCreator.cs:46]().
- `DescriptionPaint.Typeface` is initialized to `Utils.Typefaces.Description` [FModel/Creator/Bases/UCreator.cs:52]().

**Sources**: [FModel/Creator/Bases/FN/BaseIcon.cs:43-96](), [FModel/Creator/Bases/UCreator.cs:43-67]()

### Usage in BaseCommunity

The `BaseCommunity` class shows advanced usage with custom font designs loaded from the FModel API. It retrieves a `CommunityDesign` and applies font settings such as `FontSize`, `FontScale`, and `SkewValue` [FModel/Creator/Bases/FN/BaseCommunity.cs:164-170]().

If a custom typeface path is provided in the design, it uses `Utils.Typefaces.OnTheFly(path)` to load it [FModel/Creator/Bases/FN/BaseCommunity.cs:173]().

**Sources**: [FModel/Creator/Bases/FN/BaseCommunity.cs:159-193]()

### HarfBuzz Text Shaping

The `CustomSKShaper` class, extending `SKShaper`, is used to handle complex text layout. It uses `HarfBuzzSharp` to shape text buffers before rendering [FModel/Framework/CustomSKShaper.cs:9-24](). This is critical for proper rendering of languages like Arabic or CJK scripts where character positioning depends on context.

**Sources**: [FModel/Framework/CustomSKShaper.cs:1-90]()

---

## Performance Considerations

### Font Loading

- Fonts are loaded **once** during `Typefaces` construction.
- The `Typefaces` instance is stored as a static property in `Utils` [FModel/Creator/Utils.cs:30]().
- `OnTheFly` method caches fonts in `SKTypeface` instances.

### Text Measurement

- The binary search in `GetMaxFontSize` typically converges in 6-7 iterations [FModel/Creator/Utils.cs:167-194]().
- CJK text splitting regex is compiled for efficiency.

### Memory Management

- Font streams are wrapped in `MemoryStream` for `SKTypeface.FromStream` [FModel/Creator/Typefaces.cs:198]().
- Bitmap resize operations create new bitmaps using `SKBitmapAllocFlags.ZeroPixels` [FModel/Creator/Utils.cs:150]().

**Sources**: [FModel/Creator/Utils.cs:28-30](), [FModel/Creator/Typefaces.cs:193-198](), [FModel/Creator/Utils.cs:167-194]()

---

# Page: Audio System

# Audio System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/ViewModels/AudioPlayerViewModel.cs](FModel/ViewModels/AudioPlayerViewModel.cs)
- [FModel/Views/AudioPlayer.xaml](FModel/Views/AudioPlayer.xaml)
- [FModel/Views/AudioPlayer.xaml.cs](FModel/Views/AudioPlayer.xaml.cs)
- [FModel/Views/Resources/Controls/Aed/HexColorVisualLineText.cs](FModel/Views/Resources/Controls/Aed/HexColorVisualLineText.cs)
- [FModel/Views/Resources/Controls/Aup/SourcePropertyChangedEventArgs.cs](FModel/Views/Resources/Controls/Aup/SourcePropertyChangedEventArgs.cs)
- [FModel/Views/Resources/Controls/Aup/SpectrumAnalyzer.cs](FModel/Views/Resources/Controls/Aup/SpectrumAnalyzer.cs)
- [FModel/Views/Resources/Controls/Aup/Timeclock.cs](FModel/Views/Resources/Controls/Aup/Timeclock.cs)

</details>



## Purpose and Scope

The Audio System provides audio extraction, conversion, and playback capabilities for FModel. It handles multiple audio middleware formats (Wwise, FMod, CriWare), converts proprietary formats to standard WAV files, and provides an integrated audio player with spectrum visualization. This document covers audio file detection, extraction, conversion, and playback. For 3D audio events in the scene viewer, see [Animation System](#5.5). For general asset extraction, see [Loading & Extraction Pipeline](#3.3).

---

## Architecture Overview

The audio system consists of three primary subsystems: **Audio Providers** for parsing audio middleware formats, **Audio Extraction** for extracting and converting audio data, and **Audio Player** for playback and visualization.

### System Component Diagram

```mermaid
graph TB
    subgraph "Entry Points"
        Extract["CUE4ParseViewModel.Extract()"]
        CheckExport["CUE4ParseViewModel.CheckExport()"]
        AudioFolder["MainWindow.OnFolderAudioClick()"]
    end
    
    subgraph "Audio Providers"
        WwiseProvider["WwiseProvider<br/>Wwise Audio Banks"]
        FModProvider["FModProvider<br/>FMod Audio Banks"]
        CriWareProvider["CriWareProvider<br/>CriWare Audio Banks"]
    end
    
    subgraph "Format Parsers"
        WwiseReader["WwiseReader<br/>.bnk/.pck"]
        FModReader["FModReader<br/>.bank"]
        AwbReader["AwbReader<br/>.awb"]
        AcbReader["AcbReader<br/>.acb"]
    end
    
    subgraph "Export Types"
        UAkAudioEvent["UAkAudioEvent<br/>Wwise Events"]
        UFMODEvent["UFMODEvent<br/>FMod Events"]
        UFMODBank["UFMODBank<br/>FMod Banks"]
        USoundWave["USoundWave<br/>UE Sound Wave"]
        AtomTypes["USoundAtomCueSheet<br/>UAtomCueSheet<br/>USoundAtomCue<br/>UAtomWaveBank"]
    end
    
    subgraph "Conversion & Output"
        SaveAndPlaySound["SaveAndPlaySound()<br/>Convert & Save"]
        SoundConverter["SoundConverter<br/>Format Conversion"]
        AudioPlayerVM["AudioPlayerViewModel<br/>Playback & UI"]
    end
    
    subgraph "External Tools"
        VgmStream["vgmstream-cli.exe<br/>Multi-format Decoder"]
        CriwareDecoders["AdxDecoder<br/>HcaWaveStream"]
        RadaDec["radadec.exe<br/>binkadec.exe"]
    end
    
    Extract --> WwiseReader
    Extract --> FModReader
    Extract --> AwbReader
    Extract --> AcbReader
    Extract --> SaveAndPlaySound
    
    CheckExport --> UAkAudioEvent
    CheckExport --> UFMODEvent
    CheckExport --> UFMODBank
    CheckExport --> USoundWave
    CheckExport --> AtomTypes
    
    AudioFolder --> Extract
    
    UAkAudioEvent --> WwiseProvider
    UFMODEvent --> FModProvider
    UFMODBank --> FModProvider
    AtomTypes --> CriWareProvider
    
    WwiseProvider --> SaveAndPlaySound
    FModProvider --> SaveAndPlaySound
    CriWareProvider --> SaveAndPlaySound
    
    WwiseReader --> WwiseProvider
    FModReader --> FModProvider
    AwbReader --> CriWareProvider
    AcbReader --> CriWareProvider
    
    USoundWave --> SoundConverter
    SoundConverter --> SaveAndPlaySound
    
    SaveAndPlaySound --> AudioPlayerVM
    
    AudioPlayerVM --> VgmStream
    AudioPlayerVM --> CriwareDecoders
    AudioPlayerVM --> RadaDec
```

**Sources:** [FModel/ViewModels/AudioPlayerViewModel.cs:161-238](), [FModel/Views/AudioPlayer.xaml.cs:25-29]()

---

## Audio Format Support

FModel supports a wide range of audio formats through three categories: **audio middleware formats**, **raw audio formats**, and **Unreal Engine export types**. Detailed information on decoders and the conversion pipeline can be found in [Audio Format Support](#8.2).

### Supported Audio Formats Table

| Category | Format | Extension | Handler | Notes |
|----------|--------|-----------|---------|-------|
| **Wwise** | Sound Bank | `.bnk` | WwiseReader | Audio banks with media files |
| **FMod** | Sound Bank | `.bank` | FModReader | FMod audio banks |
| **CriWare** | AWB Archive | `.awb` | AwbReader | Audio Wave Bank |
| **CriWare** | ADX | `.adx` | AdxDecoder | ADPCM encoded |
| **CriWare** | HCA | `.hca` | HcaWaveStream | High Compression Audio |
| **Raw** | WEM | `.wem` | vgmstream | Wwise encoded media |
| **Standard** | WAV | `.wav` | Native | PCM/ADPCM wave files |
| **Standard** | OGG | `.ogg` | NVorbis | Ogg Vorbis |
| **UE** | Sound Wave | - | USoundWave | Unreal Engine sound export |

**Sources:** [FModel/ViewModels/AudioPlayerViewModel.cs:226-226](), [FModel/Views/AudioPlayer.xaml.cs:62-62](), [FModel/ViewModels/AudioPlayerViewModel.cs:17-19]()

---

## Audio Player System

The `AudioPlayerViewModel` is the central hub for audio playback, managing the current playlist, output devices, and real-time spectrum analysis. For details on the UI and controls, see [Audio Player](#8.1).

### AudioPlayer Architecture

```mermaid
graph TB
    subgraph "AudioPlayerViewModel"
        Playlist["ObservableCollection<AudioFile><br/>_audioFiles"]
        SelectedFile["SelectedAudioFile<br/>Current selection"]
        PlayedFile["PlayedFile<br/>Currently playing"]
        
        AudioCommand["AudioCommand<br/>UI Commands"]
        
        SelectedDevice["SelectedAudioDevice<br/>MMDevice output"]
        
        Spectrum["SpectrumProvider<br/>FFT Analysis"]
        FftData["float[] FftData<br/>4096 samples"]
    end
    
    subgraph "CSCore Integration"
        WaveSource["IWaveSource<br/>_waveSource"]
        SoundOut["ISoundOut<br/>_soundOut (WasapiOut)"]
    end
    
    subgraph "Codec Factory"
        CustomCodec["CustomCodecFactory<br/>GetCodec(data, extension)"]
    end
    
    Playlist --> SelectedFile
    SelectedFile --> CustomCodec
    CustomCodec --> WaveSource
    WaveSource --> SoundOut
    WaveSource --> PlayedFile
    
    SelectedDevice --> SoundOut
```

**Sources:** [FModel/ViewModels/AudioPlayerViewModel.cs:161-217](), [FModel/ViewModels/AudioPlayerViewModel.cs:33-159]()

### AudioFile Model

The `AudioFile` class represents a single audio file in the playlist, tracking its metadata and playback status.

| Property | Type | Purpose |
|----------|------|---------|
| `Id` | int | Unique identifier in playlist |
| `FileName` | string | Display name |
| `Duration` | TimeSpan | Audio duration |
| `Position` | TimeSpan | Current playback position |
| `Encoding` | AudioEncoding | WAV format tag |
| `PlaybackState` | PlaybackState | Stopped/Playing/Paused |
| `Data` | byte[] | Raw audio bytes |

**Sources:** [FModel/ViewModels/AudioPlayerViewModel.cs:33-159]()

---

## Spectrum Visualization

The audio player provides real-time spectrum analysis. This is implemented via the `SpectrumProvider` which processes audio samples into FFT data for the UI.

### Spectrum Pipeline

```mermaid
graph LR
    WaveSource["IWaveSource<br/>Audio samples"]
    Notification["NotificationStream<br/>Callback on block read"]
    SpectrumAdd["SpectrumProvider.Add<br/>Accumulate samples"]
    TimerTick["TimerTick (10ms)<br/>UI update"]
    GetFft["Spectrum.GetFftData<br/>4096 float array"]
    UI["SpectrumAnalyzer<br/>UI Visualization"]
    
    WaveSource --> Notification
    Notification --> SpectrumAdd
    TimerTick --> GetFft
    GetFft --> UI
```

**Sources:** [FModel/ViewModels/AudioPlayerViewModel.cs:173-174](), [FModel/Views/Resources/Controls/Aup/SpectrumAnalyzer.cs:129-146](), [FModel/ViewModels/AudioPlayerViewModel.cs:210-210]()

---

## Integration Points

The audio system integrates with several other FModel subsystems:

| Subsystem | Integration | Description |
|-----------|-------------|-------------|
| **User Settings** | `UserSettings.Default` | Persists volume, device ID, and keybindings [FModel/Views/AudioPlayer.xaml.cs:42-57]() |
| **Discord RPC** | `DiscordService` | Updates presence with currently playing track [FModel/Views/AudioPlayer.xaml.cs:34-34]() |
| **UI System** | `AdonisWindow` | The player is a dedicated window with search and playlist filtering [FModel/Views/AudioPlayer.xaml:1-13]() |
| **CriWare** | `CUE4Parse.UE4.CriWare` | Decoders for proprietary ADX/HCA formats [FModel/ViewModels/AudioPlayerViewModel.cs:17-19]() |

**Sources:** [FModel/ViewModels/AudioPlayerViewModel.cs:163-163](), [FModel/Views/AudioPlayer.xaml.cs:34-42]()

---

# Page: Audio Player

# Audio Player

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/ViewModels/AudioPlayerViewModel.cs](FModel/ViewModels/AudioPlayerViewModel.cs)
- [FModel/Views/AudioPlayer.xaml](FModel/Views/AudioPlayer.xaml)
- [FModel/Views/AudioPlayer.xaml.cs](FModel/Views/AudioPlayer.xaml.cs)
- [FModel/Views/Resources/Controls/Aed/HexColorVisualLineText.cs](FModel/Views/Resources/Controls/Aed/HexColorVisualLineText.cs)
- [FModel/Views/Resources/Controls/Aup/SourcePropertyChangedEventArgs.cs](FModel/Views/Resources/Controls/Aup/SourcePropertyChangedEventArgs.cs)
- [FModel/Views/Resources/Controls/Aup/SpectrumAnalyzer.cs](FModel/Views/Resources/Controls/Aup/SpectrumAnalyzer.cs)
- [FModel/Views/Resources/Controls/Aup/Timeclock.cs](FModel/Views/Resources/Controls/Aup/Timeclock.cs)

</details>



## Purpose and Scope

This document describes the Audio Player subsystem within FModel, which provides audio playback capabilities for extracted game audio files. The `AudioPlayerViewModel` class manages audio playback, playlist management, format conversion, and spectrum visualization. This system handles the full pipeline from loading audio data through format conversion to playback and visualization.

For information about audio format support and external decoder integration, see [Audio Format Support](#8.2). For information about how audio files are extracted from game archives, see [Loading & Extraction Pipeline](#3.3).

---

## Architecture Overview

The Audio Player system is built around the `AudioPlayerViewModel` class, which orchestrates all audio-related operations. The system uses the CSCore library for audio playback and implements a playlist-based architecture with support for multiple audio formats through external converters.

```mermaid
graph TB
    subgraph "View Layer"
        AudioPlayerUI["AudioPlayer.xaml<br/>(AdonisWindow)"]
        SpectrumVisualizer["SpectrumAnalyzer.cs<br/>(Aup Control)"]
        TimeClock["Timeclock.cs<br/>(Aup Control)"]
    end
    
    subgraph "ViewModel Layer"
        AudioPlayerVM["AudioPlayerViewModel.cs<br/>Main Orchestrator"]
        AudioCommand["AudioCommand.cs<br/>Command Handler"]
        AudioFile["AudioFile<br/>Audio Metadata"]
    end
    
    subgraph "CSCore Audio Library"
        WaveSource["IWaveSource<br/>Audio Stream"]
        SoundOut["ISoundOut<br/>WasapiOut"]
        SpectrumProvider["SpectrumProvider<br/>FFT Analysis"]
        CustomCodecFactory["CustomCodecFactory<br/>Format Detection"]
    end
    
    subgraph "Format Conversion"
        CriwareDecoders["CUE4Parse.UE4.CriWare.Decoders<br/>HCA/ADX"]
        VGMStream["vgmstream-cli.exe<br/>WEM/ADPCM/OPUS"]
        BinkaDecoder["binkadec.exe<br/>Binka Format"]
        RadaDecoder["radadec.exe<br/>Rada Format"]
    end
    
    subgraph "System Integration"
        MMDevice["MMDevice<br/>Audio Devices"]
        FileSystem["System.IO<br/>Save/Load"]
        DiscordHandler["DiscordHandler<br/>Rich Presence"]
    end
    
    AudioPlayerUI --> AudioPlayerVM
    AudioPlayerUI --> AudioCommand
    SpectrumVisualizer --> AudioPlayerVM
    TimeClock --> AudioPlayerVM
    
    AudioPlayerVM --> AudioFile
    AudioPlayerVM --> WaveSource
    AudioPlayerVM --> SoundOut
    AudioPlayerVM --> SpectrumProvider
    AudioPlayerVM --> CustomCodecFactory
    AudioPlayerVM --> DiscordHandler
    AudioPlayerVM --> MMDevice
    
    AudioCommand --> AudioPlayerVM
    
    WaveSource --> CustomCodecFactory
    SoundOut --> WaveSource
    SpectrumProvider --> WaveSource
    
    AudioPlayerVM --> CriwareDecoders
    AudioPlayerVM --> VGMStream
    AudioPlayerVM --> BinkaDecoder
    AudioPlayerVM --> RadaDecoder
    
    AudioPlayerVM --> FileSystem
```

**Sources:** [FModel/ViewModels/AudioPlayerViewModel.cs:1-31](), [FModel/Views/AudioPlayer.xaml:1-13](), [FModel/Views/Resources/Controls/Aup/SpectrumAnalyzer.cs:14-31](), [FModel/Views/Resources/Controls/Aup/Timeclock.cs:10-27]()

---

## AudioFile Model

The `AudioFile` class represents a single audio file with associated metadata. It tracks playback state, duration, encoding information, and the raw audio data.

### AudioFile Properties

| Property | Type | Description |
|----------|------|-------------|
| `Id` | `int` | Unique identifier within the playlist |
| `FilePath` | `string` | Full path to the audio file |
| `FileName` | `string` | Display name of the file |
| `Length` | `long` | Size in bytes of the audio data |
| `Duration` | `TimeSpan` | Total playback duration |
| `Position` | `TimeSpan` | Current playback position |
| `Encoding` | `AudioEncoding` | Audio format encoding type |
| `PlaybackState` | `PlaybackState` | Current state (Playing/Paused/Stopped) |
| `BytesPerSecond` | `int` | Bitrate information |
| `Extension` | `string` | File extension |
| `Data` | `byte[]` | Raw audio file data |

### AudioFile Constructors

The `AudioFile` class provides multiple constructors for different initialization scenarios:

1. **From byte array and path** [FModel/ViewModels/AudioPlayerViewModel.cs:95-108]() - Used when adding extracted audio from game archives.
2. **From file name only** [FModel/ViewModels/AudioPlayerViewModel.cs:110-123]() - Used for placeholder entries.
3. **From FileInfo** [FModel/ViewModels/AudioPlayerViewModel.cs:125-138]() - Used when loading from disk.
4. **Copy with wave source** [FModel/ViewModels/AudioPlayerViewModel.cs:140-153]() - Used to populate metadata after audio is loaded.

**Sources:** [FModel/ViewModels/AudioPlayerViewModel.cs:33-159]()

---

## Core Playback System

The playback system is built on CSCore's `ISoundOut` and `IWaveSource` interfaces, with `AudioPlayerViewModel` managing the playback lifecycle and state.

### Playback State Management

```mermaid
stateDiagram-v2
    [*] --> Stopped
    Stopped --> Loading: Load()
    Loading --> Stopped: LoadSoundOut()
    Stopped --> Playing: Play()
    Playing --> Paused: Pause()
    Paused --> Playing: Resume()
    Playing --> Stopped: Stop()
    Paused --> Stopped: Stop()
    Playing --> Stopped: End of Track
    Stopped --> [*]: Dispose()
    
    note right of Loading
        ConvertIfNeeded()
        Create IWaveSource
        Initialize SpectrumProvider
    end note
    
    note right of Playing
        UpdateButDontSavePresence()
        TimerTick() monitors position
        Auto-advance on completion
    end note
```

### Key Playback Methods

| Method | Purpose | Key Implementation Details |
|--------|---------|---------------------------|
| `Load()` | Initialize audio source | Calls `ConvertIfNeeded()`, creates `IWaveSource` via `CustomCodecFactory`, initializes spectrum provider [FModel/ViewModels/AudioPlayerViewModel.cs:219-239]() |
| `Play()` | Start playback | Updates Discord presence, calls `_soundOut.Play()` [FModel/ViewModels/AudioPlayerViewModel.cs:408-413]() |
| `Pause()` | Pause playback | Calls `_soundOut.Pause()` [FModel/ViewModels/AudioPlayerViewModel.cs:415-419]() |
| `Stop()` | Stop playback | Calls `_soundOut.Stop()` [FModel/ViewModels/AudioPlayerViewModel.cs:427-431]() |
| `SkipTo()` | Seek to position | Sets `_waveSource.Position` based on percentage [FModel/ViewModels/AudioPlayerViewModel.cs:440-444]() |
| `Volume()` | Update volume | Sets `_soundOut.Volume` from `UserSettings` [FModel/ViewModels/AudioPlayerViewModel.cs:446-450]() |

### Playback Monitoring

The system uses a timer-based approach to monitor playback state and update the UI:

- **Timer Tick Interval**: 10ms [FModel/ViewModels/AudioPlayerViewModel.cs:210]()
- **Position Tracking**: Compares `_waveSource.GetPosition()` with `PlayedFile.Position` [FModel/ViewModels/AudioPlayerViewModel.cs:494-498]()
- **State Changes**: Detects changes in `PlaybackState` [FModel/ViewModels/AudioPlayerViewModel.cs:500-504]()
- **Auto-Advance**: Automatically plays next track when current track ends [FModel/ViewModels/AudioPlayerViewModel.cs:544-545]()

**Sources:** [FModel/ViewModels/AudioPlayerViewModel.cs:161-171](), [FModel/ViewModels/AudioPlayerViewModel.cs:219-239](), [FModel/ViewModels/AudioPlayerViewModel.cs:408-431](), [FModel/ViewModels/AudioPlayerViewModel.cs:440-450](), [FModel/ViewModels/AudioPlayerViewModel.cs:490-512](), [FModel/ViewModels/AudioPlayerViewModel.cs:537-550]()

---

## Playlist Management

The Audio Player maintains an `ObservableCollection<AudioFile>` for playlist management with full support for adding, removing, and navigating between tracks.

### Playlist Operations

```mermaid
graph LR
    subgraph "Playlist Operations"
        Add1["AddToPlaylist(byte[], string)"]
        Add2["AddToPlaylist(string)"]
        Remove["Remove()"]
        Replace["Replace()"]
        SaveAll["SavePlaylist()"]
        SaveOne["Save()"]
    end
    
    subgraph "Navigation"
        Next["Next()"]
        Previous["Previous()"]
        PlayPauseStart["PlayPauseOnStart()"]
        PlayPauseForce["PlayPauseOnForce()"]
    end
    
    subgraph "Internal State"
        AudioFiles["_audioFiles<br/>ObservableCollection"]
        SelectedFile["SelectedAudioFile"]
        PlayedFile["PlayedFile"]
        AudioFilesView["AudioFilesView<br/>ICollectionView"]
    end
    
    Add1 --> AudioFiles
    Add2 --> AudioFiles
    Remove --> AudioFiles
    Replace --> AudioFiles
    
    AudioFiles --> AudioFilesView
    AudioFiles --> SelectedFile
    SelectedFile --> PlayedFile
    
    Next --> SelectedFile
    Previous --> SelectedFile
    PlayPauseStart --> PlayedFile
    PlayPauseForce --> SelectedFile
    
    SaveAll --> SaveOne
    SaveOne --> FileSystem["File System"]
```

### Add to Playlist

The system provides two methods for adding audio to the playlist:

1. **From Extracted Data** [FModel/ViewModels/AudioPlayerViewModel.cs:241-252]()
   - Takes byte array and file path.
   - Auto-plays if it's the first track.
   - Used by asset extraction pipeline.

2. **From File Path** [FModel/ViewModels/AudioPlayerViewModel.cs:254-265]()
   - Reads file from disk.
   - Auto-plays if it's the first track.
   - Used for loading external audio files via `OpenFileDialog` in `AudioPlayer.xaml.cs` [FModel/Views/AudioPlayer.xaml.cs:56-71]().

### Playlist Navigation

| Method | Description | Implementation |
|--------|-------------|----------------|
| `Next()` | Advance to next track | Stops current, selects next via `_audioFiles.Next()`, loads and plays [FModel/ViewModels/AudioPlayerViewModel.cs:388-396]() |
| `Previous()` | Go to previous track | Stops current, selects previous via `_audioFiles.Previous()`, loads and plays [FModel/ViewModels/AudioPlayerViewModel.cs:398-406]() |
| `PlayPauseOnStart()` | Toggle play/pause | Context-aware: loads if stopped, resumes if paused, pauses if playing [FModel/ViewModels/AudioPlayerViewModel.cs:362-377]() |
| `PlayPauseOnForce()` | Force play selected track | Checks if different track is selected, stops, loads, and plays [FModel/ViewModels/AudioPlayerViewModel.cs:379-386]() |

**Sources:** [FModel/ViewModels/AudioPlayerViewModel.cs:204-207](), [FModel/ViewModels/AudioPlayerViewModel.cs:241-309](), [FModel/ViewModels/AudioPlayerViewModel.cs:362-406](), [FModel/Views/AudioPlayer.xaml.cs:56-78]()

---

## Audio Format Conversion Pipeline

The Audio Player includes a sophisticated format conversion system that handles formats not natively supported by CSCore. The conversion happens transparently during the load process.

### Format Conversion Flow

```mermaid
flowchart TD
    Start["Load() called"]
    Start --> ConvertCheck{"ConvertIfNeeded()"}
    
    ConvertCheck --> CheckExt{"Check Extension"}
    
    CheckExt -->|wav,mp3,ogg,flac| NoConvert["No Conversion Needed<br/>Return true"]
    CheckExt -->|adpcm,xvag,opus,wem,at9,raw| VGMStream["TryConvert()<br/>vgmstream-cli.exe"]
    CheckExt -->|adx,hca| Criware["TryConvertCriware()<br/>HCA/ADX Decoders"]
    CheckExt -->|rada,binka| Decoder["TryDecode()<br/>radadec/binkadec"]
    
    VGMStream --> WriteTemp["Write to temp file"]
    WriteTemp --> ExecVGM["Execute vgmstream-cli<br/>-o output.wav input"]
    ExecVGM --> VGMSuccess{"Exit Code 0?"}
    VGMSuccess -->|Yes| ReplaceVGM["Replace() with new AudioFile"]
    VGMSuccess -->|No| Fail["Return false"]
    
    Criware --> CriwareSwitch{"Extension?"}
    CriwareSwitch -->|hca| HCA["HcaWaveStream.ConvertHcaToWav()"]
    CriwareSwitch -->|adx| ADX["AdxDecoder.ConvertAdxToWav()"]
    HCA --> NeedKey{"Encrypted?"}
    ADX --> NeedKey
    NeedKey -->|Yes| UseKey["Use CriwareDecryptionKey<br/>from UserSettings"]
    NeedKey -->|No| NoKey["Process without key"]
    UseKey --> WriteCri["Write WAV to disk"]
    NoKey --> WriteCri
    WriteCri --> ReplaceCri["Replace() with new AudioFile"]
    
    Decoder --> WriteDecTemp["Write to temp file"]
    WriteDecTemp --> ExecDec["Execute decoder<br/>-i input -o output.wav"]
    ExecDec --> DecSuccess{"Exit Code 0?"}
    DecSuccess -->|Yes| ReplaceDec["Replace() with new AudioFile"]
    DecSuccess -->|No| Fail
    
    ReplaceVGM --> Success["Return true"]
    ReplaceCri --> Success
    ReplaceDec --> Success
    NoConvert --> Success
    
    Success --> CreateWave["CustomCodecFactory.GetCodec()"]
    CreateWave --> InitSpectrum["Initialize SpectrumProvider"]
    Fail --> ErrorLog["Log error to FLogger"]
```

### Supported Conversion Formats

| Format Category | Extensions | Conversion Method | External Tool |
|----------------|------------|-------------------|---------------|
| VGMStream | adpcm, xvag, opus, wem, at9, raw | `TryConvert()` | vgmstream-cli.exe or test.exe |
| Criware | hca, adx | `TryConvertCriware()` | Built-in CUE4Parse decoders |
| Proprietary | rada, binka | `TryDecode()` | radadec.exe, binkadec.exe |
| Native | wav, mp3, ogg, flac | None | CSCore CustomCodecFactory |

### VGMStream Conversion

The `TryConvert()` method handles formats supported by vgmstream [FModel/ViewModels/AudioPlayerViewModel.cs:647-673]():

1. Locates vgmstream-cli.exe in `.data` folder.
2. Writes audio data to temporary file.
3. Executes: `vgmstream-cli.exe -o "output.wav" "input"`.
4. Waits up to 5 seconds for completion.
5. Deletes temporary input file.
6. Returns success if exit code is 0 and WAV exists.

### Criware Conversion

The `TryConvertCriware()` method uses built-in CUE4Parse decoders [FModel/ViewModels/AudioPlayerViewModel.cs:605-645]():

- **HCA Format**: Uses `HcaWaveStream.ConvertHcaToWav()` with optional decryption key.
- **ADX Format**: Uses `AdxDecoder.ConvertAdxToWav()` with optional decryption key.
- **Decryption Key**: Retrieved from `UserSettings.Default.CurrentDir.CriwareDecryptionKey`.
- **Error Handling**: Catches `CriwareDecryptionException` for encrypted files without keys.

**Sources:** [FModel/ViewModels/AudioPlayerViewModel.cs:562-603](), [FModel/ViewModels/AudioPlayerViewModel.cs:605-645](), [FModel/ViewModels/AudioPlayerViewModel.cs:647-673](), [FModel/ViewModels/AudioPlayerViewModel.cs:675-699]()

---

## Spectrum Visualization System

The Audio Player provides real-time spectrum analysis using Fast Fourier Transform (FFT) for visual feedback during playback.

### Spectrum Analysis Architecture

```mermaid
graph TB
    subgraph "Audio Pipeline"
        WaveSource["IWaveSource<br/>Audio Stream"]
        SampleSource["ToSampleSource()"]
        NotificationStream["SingleBlockNotificationStream"]
        BackToWave["ToWaveSource(16)"]
    end
    
    subgraph "Spectrum Analysis"
        SpectrumProvider["SpectrumProvider<br/>FFT Processing"]
        FftData["float[] FftData<br/>4096 samples"]
        SpectrumEvent["SourcePropertyChangedEvent<br/>ESourceProperty.FftData"]
    end
    
    subgraph "UI Layer"
        SpectrumVisualizer["SpectrumAnalyzer.cs<br/>Visual Control"]
    end
    
    WaveSource --> SampleSource
    SampleSource --> NotificationStream
    NotificationStream -->|SingleBlockRead event| SpectrumProvider
    NotificationStream --> BackToWave
    BackToWave --> SoundOut["ISoundOut"]
    
    SpectrumProvider --> FftData
    
    TimerTick["TimerTick()<br/>10ms interval"] --> CheckPlaying{"PlaybackState<br/>== Playing?"}
    CheckPlaying -->|Yes| GetFft["Spectrum.GetFftData()"]
    GetFft --> FftData
    FftData --> SpectrumEvent
    SpectrumEvent --> SpectrumVisualizer
```

### Spectrum Provider Setup

The spectrum provider is initialized during the `Load()` method [FModel/ViewModels/AudioPlayerViewModel.cs:230-234]():

```csharp
Spectrum = new SpectrumProvider(
    _waveSource.WaveFormat.Channels,
    _waveSource.WaveFormat.SampleRate,
    FftSize.Fft4096
);
```

### Spectrum Visualizer Control

The `SpectrumAnalyzer` is a custom `UserControl` that renders the FFT data as a series of bars [FModel/Views/Resources/Controls/Aup/SpectrumAnalyzer.cs:14-25]().

- **Scaling Strategy**: Supports Decibel, Linear, and Sqrt [FModel/Views/Resources/Controls/Aup/SpectrumAnalyzer.cs:16-21]().
- **Update Mechanism**: Subscribes to `SourcePropertyChangedEvent` and calls `UpdateSpectrum` when `ESourceProperty.FftData` is received [FModel/Views/Resources/Controls/Aup/SpectrumAnalyzer.cs:129-135]().

**Sources:** [FModel/ViewModels/AudioPlayerViewModel.cs:173-174](), [FModel/ViewModels/AudioPlayerViewModel.cs:230-234](), [FModel/ViewModels/AudioPlayerViewModel.cs:506-511](), [FModel/Views/Resources/Controls/Aup/SpectrumAnalyzer.cs:14-146]()

---

## Audio Device Management

The Audio Player supports selecting different audio output devices through the Windows Audio Session API (WASAPI).

### Device Enumeration

The `EnumerateDevices()` method discovers available audio devices [FModel/ViewModels/AudioPlayerViewModel.cs:522-533]():

1. Creates `MMDeviceEnumerator`.
2. Enumerates active render endpoints (`DataFlow.Render`, `DeviceState.Active`).
3. Matches saved device ID from `UserSettings.Default.AudioDeviceId`.
4. Returns collection of `MMDevice` objects.

### Device Selection and Switching

| Component | Description | Implementation |
|-----------|-------------|----------------|
| `SelectedAudioDevice` | Currently selected output device | Property bound to UI [FModel/ViewModels/AudioPlayerViewModel.cs:190-195]() |
| `AudioDevicesView` | Sorted collection view of devices | Sorted by `FriendlyName` [FModel/ViewModels/AudioPlayerViewModel.cs:214-216]() |
| `Device()` | Switch audio device | Pauses playback, reloads `SoundOut`, resumes [FModel/ViewModels/AudioPlayerViewModel.cs:452-459]() |

**Sources:** [FModel/ViewModels/AudioPlayerViewModel.cs:190-195](), [FModel/ViewModels/AudioPlayerViewModel.cs:214-217](), [FModel/ViewModels/AudioPlayerViewModel.cs:452-459](), [FModel/ViewModels/AudioPlayerViewModel.cs:514-533]()

---

## Integration and Event System

The Audio Player implements the `ISource` interface to communicate state changes to UI components like `SpectrumAnalyzer` and `Timeclock`.

### Event Types and Properties

| Event Type | Description | Raised When |
|------------|-------------|-------------|
| `Loading` | Audio source is being loaded | `Load()` method [FModel/ViewModels/AudioPlayerViewModel.cs:236]() |

| Property Change | Type | Description | Update Frequency |
|----------------|------|-------------|------------------|
| `Position` | `TimeSpan` | Current playback position | Every 10ms if changed [FModel/ViewModels/AudioPlayerViewModel.cs:494-498]() |
| `PlaybackState` | `PlaybackState` | Playing/Paused/Stopped | On state change [FModel/ViewModels/AudioPlayerViewModel.cs:500-504]() |
| `FftData` | `float[]` | Spectrum FFT data | Every 10ms while playing [FModel/ViewModels/AudioPlayerViewModel.cs:506-511]() |
| `HideToggle` | `bool` | Toggle UI visibility | On `HideToggle()` call [FModel/ViewModels/AudioPlayerViewModel.cs:433-438]() |

### UI Control Integration

- **Timeclock**: Displays elapsed or remaining time. It updates its display when it receives a `Position` property change event [FModel/Views/Resources/Controls/Aup/Timeclock.cs:124-129]().
- **SpectrumAnalyzer**: Updates its frequency bars when it receives an `FftData` property change event [FModel/Views/Resources/Controls/Aup/SpectrumAnalyzer.cs:133-135]().

**Sources:** [FModel/Views/Resources/Controls/Aup/SourcePropertyChangedEventArgs.cs:5-26](), [FModel/Views/Resources/Controls/Aup/SpectrumAnalyzer.cs:113-146](), [FModel/Views/Resources/Controls/Aup/Timeclock.cs:109-129](), [FModel/ViewModels/AudioPlayerViewModel.cs:490-512]()

---

## Resource Management and Disposal

The Audio Player implements `IDisposable` for proper resource cleanup, which is critical due to the use of unmanaged audio resources.

### Disposal Process

The `Dispose()` method [FModel/ViewModels/AudioPlayerViewModel.cs:461-488]() performs comprehensive cleanup:

1. **Wave Source Cleanup**: Disposes `_waveSource` and sets to null.
2. **Sound Output Cleanup**: Disposes `_soundOut` and sets to null.
3. **Spectrum Provider Cleanup**: Sets `Spectrum` to null.
4. **Memory Management**: Clears all `AudioFile.Data` byte arrays and clears the `_audioFiles` collection.

**Sources:** [FModel/ViewModels/AudioPlayerViewModel.cs:461-488]()

---

# Page: Audio Format Support

# Audio Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/MainWindow.xaml.cs](FModel/MainWindow.xaml.cs)
- [FModel/ViewModels/AudioPlayerViewModel.cs](FModel/ViewModels/AudioPlayerViewModel.cs)
- [FModel/ViewModels/CUE4ParseViewModel.cs](FModel/ViewModels/CUE4ParseViewModel.cs)

</details>



This document describes FModel's audio format support system, including the various audio middleware formats (Wwise, FMOD, CriWare), direct playback formats, and the conversion pipeline for proprietary and encrypted audio formats. For information about audio playback and the audio player UI, see [Audio Player](#8.1).

---

## Overview

FModel supports audio extraction and playback for multiple audio middleware systems commonly used in Unreal Engine games. The system handles three primary categories of audio files:

1.  **Audio Bank Files**: Container formats from middleware systems (Wwise, FMOD, CriWare) that store multiple audio streams.
2.  **Unreal Engine Audio Exports**: `USoundWave` and middleware-specific export types (e.g., `UAkAudioEvent`, `UFMODEvent`) extracted from `.uasset` packages.
3.  **Raw Audio Files**: Direct audio formats (WAV, OGG, FLAC) and proprietary formats requiring conversion.

The audio system integrates with external tools and internal decoders for format conversion:
*   **vgmstream**: Multi-format audio decoder for console and proprietary formats.
*   **CriWare decoders**: Built-in HCA/ADX decryption and conversion using `CUE4Parse.UE4.CriWare.Decoders`.
*   **External decoders**: Format-specific tools (e.g., `radadec.exe`, `binkadec.exe`).

Sources: [FModel/ViewModels/CUE4ParseViewModel.cs:42-54](), [FModel/ViewModels/AudioPlayerViewModel.cs:17-19](), [FModel/ViewModels/AudioPlayerViewModel.cs:225-227]()

---

## Audio Middleware Systems

FModel supports three major audio middleware systems. Each system has its own file formats, container structures, and extraction methods implemented via specific providers.

### Wwise Audio System

**Supported Formats:**
*   `.bnk`: Wwise SoundBank files.
*   `.pck`: Wwise package files.
*   `UAkAudioEvent`: Unreal Engine export type for Wwise events.

**Processing Flow:**

```mermaid
graph TD
    BnkFile["Input: .bnk or .pck file"]
    Archive["FArchive<br/>(CreateReader)"]
    WwiseReader["WwiseReader<br/>(CUE4Parse.UE4.Wwise)"]
    WwiseProvider["WwiseProvider"]
    
    UAsset["Input: .uasset with UAkAudioEvent"]
    LoadPackage["LoadPackage"]
    AkAudioEvent["UAkAudioEvent<br/>export object"]
    
    ExtractBankSounds["WwiseProvider.ExtractBankSounds"]
    ExtractEventSounds["WwiseProvider.ExtractAudioEventSounds"]
    
    MediaData["ExtractedMedia objects<br/>(OutputPath, Extension, Data)"]
    SaveAndPlaySound["SaveAndPlaySound"]
    
    BnkFile --> Archive
    Archive --> WwiseReader
    WwiseReader --> ExtractBankSounds
    WwiseReader --> |"JSON display"| TabControl
    
    UAsset --> LoadPackage
    LoadPackage --> AkAudioEvent
    AkAudioEvent --> ExtractEventSounds
    
    ExtractBankSounds --> MediaData
    ExtractEventSounds --> MediaData
    MediaData --> SaveAndPlaySound
```

**Implementation Details:**
The Wwise system is initialized lazily through `_wwiseProviderLazy` in `CUE4ParseViewModel`. When a `.bnk` or `.pck` file is extracted, the system uses the `WwiseProvider` to handle media extraction. For `UAkAudioEvent` exports, the system resolves event references to extract associated audio streams.

Sources: [FModel/ViewModels/CUE4ParseViewModel.cs:157-158](), [FModel/ViewModels/CUE4ParseViewModel.cs:50]()

---

### FMOD Audio System

**Supported Formats:**
*   `.bank`: FMOD SoundBank files.
*   `UFMODEvent`: Unreal Engine export type for FMOD events.
*   `UFMODBank`: Unreal Engine export type for FMOD banks.

**Processing Flow:**

```mermaid
graph TD
    BankFile["Input: .bank file"]
    Archive["FArchive"]
    FModProvider["FModProvider"]
    TryLoadBank["FModProvider.TryLoadBank"]
    FmodReader["FmodSoundBank reader"]
    
    UEvent["Input: UFMODEvent export"]
    UBank["Input: UFMODBank export"]
    
    ExtractEventSounds["FModProvider.ExtractEventSounds"]
    ExtractBankSounds["FModProvider.ExtractBankSounds"]
    
    ExtractedSounds["ExtractedSound objects<br/>(Name, Extension, Data)"]
    
    SaveAndPlay["SaveAndPlaySound"]
    
    BankFile --> Archive
    Archive --> TryLoadBank
    TryLoadBank --> FmodReader
    FmodReader --> ExtractBankSounds
    
    UEvent --> ExtractEventSounds
    UBank --> ExtractBankSounds
    
    ExtractEventSounds --> ExtractedSounds
    ExtractBankSounds --> ExtractedSounds
    ExtractedSounds --> SaveAndPlay
```

**Implementation Details:**
The `FModProvider` is initialized in `CUE4ParseViewModel`. It handles both the extraction of standalone `.bank` files and the processing of `UFMODEvent`/`UFMODBank` exports from Unreal packages.

Sources: [FModel/ViewModels/CUE4ParseViewModel.cs:159-160](), [FModel/ViewModels/CUE4ParseViewModel.cs:43](), [FModel/ViewModels/CUE4ParseViewModel.cs:54]()

---

### CriWare Audio System

**Supported Formats:**
*   `.awb`: CriWare AWB (Atom Wave Bank).
*   `.acb`: CriWare ACB (Atom Cue Sheet Binary).
*   `.hca`: CriWare HCA audio codec.
*   `.adx`: CriWare ADX audio codec.

**Processing Flow:**

```mermaid
graph TB
    subgraph "Container Files"
        AwbFile[".awb file"]
        AcbFile[".acb file"]
    end
    
    subgraph "CriWare Provider"
        CriProvider["CriWareProvider"]
        ExtractSounds["ExtractCriWareSounds"]
    end
    
    subgraph "Decryption & Conversion"
        HcaCheck{"Format?"}
        HcaDecrypt["HcaWaveStream.ConvertHcaToWav"]
        AdxDecrypt["AdxDecoder.ConvertAdxToWav"]
    end
    
    AwbFile --> ExtractSounds
    AcbFile --> ExtractSounds
    
    ExtractSounds --> ExtractedSound["ExtractedSound"]
    ExtractedSound --> HcaCheck
    
    HcaCheck -->|".hca"| HcaDecrypt
    HcaCheck -->|".adx"| AdxDecrypt
    
    HcaDecrypt --> WavData["WAV data"]
    AdxDecrypt --> WavData
    WavData --> SavePlay["SaveAndPlaySound"]
```

**Decryption Support:**
CriWare HCA and ADX formats are often encrypted. FModel supports decryption using keys configured in the game directory settings. The `AudioPlayerViewModel` handles the conversion of these formats to WAV for playback using `HcaWaveStream` and `AdxDecoder`.

Sources: [FModel/ViewModels/CUE4ParseViewModel.cs:161-162](), [FModel/ViewModels/AudioPlayerViewModel.cs:17-19](), [FModel/ViewModels/AudioPlayerViewModel.cs:605-645]()

---

## Direct Playback Formats

FModel can directly extract and play several standard audio formats without conversion.

### Standard Audio Formats

| Extension | Format | Codec | Notes |
| :--- | :--- | :--- | :--- |
| `.wav` | Waveform Audio | PCM | Native playback via CSCore |
| `.ogg` | Ogg Vorbis | Vorbis | Playback via NVorbis |
| `.flac` | Lossless Audio | FLAC | Native playback via CSCore |

### Game-Specific Formats Requiring Conversion

| Extension | Description | Conversion Method |
| :--- | :--- | :--- |
| `.xvag` | PS Vita/PS4 VAG | vgmstream |
| `.at9` | PS ATRAC9 | vgmstream |
| `.wem` | Wwise Encoded Media | vgmstream |
| `.opus` | Opus codec | vgmstream |
| `.rada` | RAD ADPCM | `radadec.exe` |
| `.binka` | RAD Bink Audio | `binkadec.exe` |

Sources: [FModel/ViewModels/AudioPlayerViewModel.cs:567-603](), [FModel/ViewModels/AudioPlayerViewModel.cs:647-699]()

---

## Conversion Pipeline

FModel uses a multi-stage conversion pipeline to handle formats that require transformation before playback.

### vgmstream Integration

**Purpose**: Convert proprietary and console-specific audio formats to WAV.

```mermaid
graph LR
    Input["Audio file data"]
    CheckVgm{"vgmstream-cli.exe<br/>exists?"}
    WriteTmp["Write to temp file"]
    
    Process["Process.Start<br/>vgmstream-cli.exe"]
    Args["Arguments:<br/>-o output.wav input"]
    
    WavFile["Read .wav file"]
    Replace["Replace in playlist"]
    
    Input --> CheckVgm
    CheckVgm -->|"Found"| WriteTmp
    WriteTmp --> Process
    Process --> Args
    Args --> WavFile
    WavFile --> Replace
```

**Implementation**: The `TryConvert()` method writes input data to a temporary file, invokes `vgmstream-cli.exe` (or the legacy `test.exe`), and reads the resulting WAV.

Sources: [FModel/ViewModels/AudioPlayerViewModel.cs:647-673](), [FModel/MainWindow.xaml.cs:121]()

---

### External Decoder Integration

**Purpose**: Support proprietary formats requiring vendor-specific decoders (`radadec.exe`, `binkadec.exe`).

```mermaid
graph TD
    AudioFile["AudioFile (rada/binka)"]
    CheckDecoder{"Decoder exists?"}
    
    WriteInput["Write input file"]
    Process["Process.Start"]
    Args["-i input -o output.wav"]
    
    NewAudio["new AudioFile(output.wav)"]
    Replace["Replace in playlist"]
    
    AudioFile --> CheckDecoder
    CheckDecoder -->|"Found"| WriteInput
    WriteInput --> Process
    Process --> Args
    Args --> NewAudio
    NewAudio --> Replace
```

**Implementation**: The `TryDecode()` method handles the invocation of these external executables located in the `.data` directory.

Sources: [FModel/ViewModels/AudioPlayerViewModel.cs:675-699]()

---

## Audio Data Entities

The following diagram bridges the natural language concepts of audio files to the specific classes used in the code.

```mermaid
classDiagram
    class AudioFile {
        +int Id
        +string FilePath
        +string FileName
        +byte[] Data
        +string Extension
        +TimeSpan Duration
        +PlaybackState PlaybackState
    }
    class AudioPlayerViewModel {
        +ObservableCollection~AudioFile~ _audioFiles
        +AudioFile PlayedFile
        +Load()
        +Play()
        +ConvertIfNeeded()
    }
    class CustomCodecFactory {
        +GetCodec(byte[] data, string extension) IWaveSource
    }
    
    AudioPlayerViewModel "1" *-- "many" AudioFile : manages
    AudioPlayerViewModel ..> CustomCodecFactory : uses to create stream
    AudioFile ..> AudioEncoding : identifies
```

Sources: [FModel/ViewModels/AudioPlayerViewModel.cs:33-159](), [FModel/ViewModels/AudioPlayerViewModel.cs:225-227]()

---

## Dependencies and External Tools

### Required Libraries
*   **CSCore**: Core audio playback and WASAPI output.
*   **CUE4Parse**: Handles the underlying parsing of Unreal packages and middleware formats.
*   **CUE4Parse-Conversion**: Provides the `SoundExporter` for converting `USoundWave` exports.

### Optional External Tools
These tools must be placed in the `{OutputDirectory}/.data/` folder:
*   `vgmstream-cli.exe`: For various console formats.
*   `radadec.exe`: For `.rada` files.
*   `binkadec.exe`: For `.binka` files.

Sources: [FModel/MainWindow.xaml.cs:121](), [FModel/ViewModels/AudioPlayerViewModel.cs:651-656](), [FModel/ViewModels/AudioPlayerViewModel.cs:678-682]()

---

# Page: External Integration

# External Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Creator/Bases/FN/BaseAssembledMesh.cs](FModel/Creator/Bases/FN/BaseAssembledMesh.cs)
- [FModel/Framework/FRestRequest.cs](FModel/Framework/FRestRequest.cs)
- [FModel/Services/DiscordService.cs](FModel/Services/DiscordService.cs)
- [FModel/ViewModels/ApiEndpointViewModel.cs](FModel/ViewModels/ApiEndpointViewModel.cs)
- [FModel/ViewModels/ApiEndpoints/DillyApiEndpoints.cs](FModel/ViewModels/ApiEndpoints/DillyApiEndpoints.cs)
- [FModel/ViewModels/ApiEndpoints/FModelApiEndpoint.cs](FModel/ViewModels/ApiEndpoints/FModelApiEndpoint.cs)
- [FModel/ViewModels/BackupManagerViewModel.cs](FModel/ViewModels/BackupManagerViewModel.cs)
- [FModel/ViewModels/UpdateViewModel.cs](FModel/ViewModels/UpdateViewModel.cs)
- [FModel/Views/BackupManager.xaml.cs](FModel/Views/BackupManager.xaml.cs)

</details>



## Purpose and Scope

This document describes how FModel integrates with external services, APIs, and native libraries to extend its functionality. FModel relies on external systems for dynamic configuration (AES keys, mappings, news), native compression/decompression (Oodle, Zlib, Detex), audio processing (VgmStream), and user presence features (Discord Rich Presence).

For information about the CUE4Parse library integration (the core parsing engine), see [CUE4Parse Integration](#3.1). For information about file provider architecture that consumes manifests, see [File Provider Architecture](#3.2).

---

## Integration Architecture

The following diagram shows the major external integration points in FModel, bridging high-level services to their corresponding code entities:

```mermaid
graph TB
    subgraph "FModel Application Space"
        ApplicationVM["ApplicationViewModel"]
        ApiEndpointVM["ApiEndpointViewModel"]
        DiscordHandler["DiscordHandler"]
        BackupManagerVM["BackupManagerViewModel"]
        UpdateVM["UpdateViewModel"]
    end
    
    subgraph "External API Providers"
        FModelApi["FModelApiEndpoint"]
        GitHubApi["GitHubApiEndpoint"]
        DillyApi["DillyApiEndpoint"]
        EpicApi["EpicApiEndpoint"]
        DynamicApi["DynamicApiEndpoint"]
    end
    
    subgraph "External Libraries & SDKs"
        Oodle["Oodle DLL"]
        Detex["Detex DLL"]
        VgmStream["VgmStream CLI"]
        DiscordSDK["DiscordRPC SDK"]
    end
    
    ApiEndpointVM -->|"manages"| FModelApi
    ApiEndpointVM -->|"manages"| GitHubApi
    ApiEndpointVM -->|"manages"| DillyApi
    
    BackupManagerVM -->|"uses"| DillyApi
    UpdateVM -->|"uses"| GitHubApi
    UpdateVM -->|"uses"| FModelApi
    
    ApplicationVM -->|"InitOodle()"| Oodle
    ApplicationVM -->|"InitDetex()"| Detex
    ApplicationVM -->|"InitVgmStream()"| VgmStream
    
    DiscordHandler -->|"wraps"| DiscordSDK
```

**Sources:** [FModel/ViewModels/ApiEndpointViewModel.cs:18-35](), [FModel/ViewModels/ApplicationViewModel.cs:196-276](), [FModel/Services/DiscordService.cs:15-47](), [FModel/ViewModels/BackupManagerViewModel.cs:21-30]()

---

## API Communication

For detailed documentation on endpoints and models, see [API Communication](#9.1).

### API Endpoint System
FModel uses a centralized `ApiEndpointViewModel` to manage all external API communications via `RestSharp`. It instantiates specialized providers for different services [FModel/ViewModels/ApiEndpointViewModel.cs:10-35]().

*   **FModelApiEndpoint**: Handles news, donators, game-specific designs, and application updates [FModel/ViewModels/ApiEndpoints/FModelApiEndpoint.cs:24-91]().
*   **DillyApiEndpoint**: Manages game backups and Fortnite-specific manifests/hotfixes [FModel/ViewModels/ApiEndpoints/DillyApiEndpoints.cs:11-60]().
*   **GitHubApiEndpoint**: Used by `UpdateViewModel` to fetch commit history and release assets for the "QA" update channel [FModel/ViewModels/UpdateViewModel.cs:40-57]().

### Backup & Update Integration
FModel integrates with external storage to provide version history and self-updates:
*   **Backup Manager**: Uses `DillyApiEndpoint` to fetch available `.fbkp` (FModel Backup) files [FModel/ViewModels/BackupManagerViewModel.cs:51-52](). It handles both creation (local) and downloading (remote) of these archives [FModel/ViewModels/BackupManagerViewModel.cs:62-99]().
*   **Auto-Updater**: Integrates `AutoUpdater.NET` within `FModelApiEndpoint` to check for new versions against the FModel API [FModel/ViewModels/ApiEndpoints/FModelApiEndpoint.cs:93-107]().

**Sources:** [FModel/ViewModels/ApiEndpointViewModel.cs:1-48](), [FModel/ViewModels/BackupManagerViewModel.cs:21-128](), [FModel/ViewModels/UpdateViewModel.cs:18-57]()

---

## External Libraries

For technical details on DLL loading and dependencies, see [External Libraries](#9.2).

FModel relies on several native libraries for performance-critical operations. These are managed primarily by `ApplicationViewModel`.

| Library | Functionality | Code Reference |
| :--- | :--- | :--- |
| **Oodle** | Proprietary UE decompression | `InitOodle()` in `ApplicationViewModel` |
| **Detex** | Texture decompression (BC1-BC7) | `InitDetex()` in `ApplicationViewModel` |
| **VgmStream** | Audio decoding for non-standard formats | `InitVgmStream()` in `ApplicationViewModel` |
| **LZ4** | Backup file compression | `LZ4Stream` in `BackupManagerViewModel` |

**Sources:** [FModel/ViewModels/ApplicationViewModel.cs:196-276](), [FModel/ViewModels/BackupManagerViewModel.cs:72-73]()

---

## Discord Integration

For implementation details on Rich Presence, see [Discord Integration](#9.3).

FModel features a `DiscordHandler` that integrates the `DiscordRPC` library to show the current game and asset count in the user's Discord profile [FModel/Services/DiscordService.cs:15-21]().

```mermaid
graph LR
    subgraph "DiscordService"
        Handler["DiscordHandler"]
    end
    
    subgraph "State Management"
        Presence["RichPresence Object"]
        Static["Static Assets (Logo/Verified)"]
    end
    
    Handler -->|"Initialize(gameName)"| Presence
    Handler -->|"UpdatePresence(viewModel)"| Presence
    Presence -->|"Details"| GameInfo["Game Name + Package Count"]
    Presence -->|"State"| LoadInfo["Loading Mode + Asset Count"]
    Presence -->|"Buttons"| Links["Join Discord / Support"]
```

**Sources:** [FModel/Services/DiscordService.cs:10-96]()

---

# Page: API Communication

# API Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Creator/Bases/FN/BaseAssembledMesh.cs](FModel/Creator/Bases/FN/BaseAssembledMesh.cs)
- [FModel/Framework/FRestRequest.cs](FModel/Framework/FRestRequest.cs)
- [FModel/Settings/EndpointSettings.cs](FModel/Settings/EndpointSettings.cs)
- [FModel/ViewModels/ApiEndpointViewModel.cs](FModel/ViewModels/ApiEndpointViewModel.cs)
- [FModel/ViewModels/ApiEndpoints/DillyApiEndpoints.cs](FModel/ViewModels/ApiEndpoints/DillyApiEndpoints.cs)
- [FModel/ViewModels/ApiEndpoints/DynamicApiEndpoint.cs](FModel/ViewModels/ApiEndpoints/DynamicApiEndpoint.cs)
- [FModel/ViewModels/ApiEndpoints/EpicApiEndpoint.cs](FModel/ViewModels/ApiEndpoints/EpicApiEndpoint.cs)
- [FModel/ViewModels/ApiEndpoints/FModelApiEndpoint.cs](FModel/ViewModels/ApiEndpoints/FModelApiEndpoint.cs)
- [FModel/ViewModels/ApiEndpoints/FortniteApiEndpoint.cs](FModel/ViewModels/ApiEndpoints/FortniteApiEndpoint.cs)
- [FModel/ViewModels/ApiEndpoints/Models/FModelResponse.cs](FModel/ViewModels/ApiEndpoints/Models/FModelResponse.cs)
- [FModel/ViewModels/ApiEndpoints/Models/MappingsResponse.cs](FModel/ViewModels/ApiEndpoints/Models/MappingsResponse.cs)
- [FModel/ViewModels/BackupManagerViewModel.cs](FModel/ViewModels/BackupManagerViewModel.cs)
- [FModel/ViewModels/UpdateViewModel.cs](FModel/ViewModels/UpdateViewModel.cs)
- [FModel/Views/AesManager.xaml](FModel/Views/AesManager.xaml)
- [FModel/Views/BackupManager.xaml.cs](FModel/Views/BackupManager.xaml.cs)
- [FModel/Views/Resources/Controls/CommitControl.xaml](FModel/Views/Resources/Controls/CommitControl.xaml)
- [FModel/Views/Resources/Controls/EndpointEditor.xaml](FModel/Views/Resources/Controls/EndpointEditor.xaml)
- [FModel/Views/Resources/Controls/EndpointEditor.xaml.cs](FModel/Views/Resources/Controls/EndpointEditor.xaml.cs)

</details>



## Purpose and Scope

This system manages external API integrations, dynamic configuration fetching (AES keys and mappings), and application updates for FModel. It handles communication with the FModel API, GitHub API, Epic Games API, and third-party game-specific endpoints.

## Architecture Overview

The API system is centralized in the `ApiEndpointViewModel`, which acts as a factory for specialized endpoint providers. All providers inherit from `AbstractApiProvider` and utilize a shared `RestClient` configured with a custom `JsonNetSerializer`.

```mermaid
graph TB
    subgraph "API ViewModels"
        AEVM["ApiEndpointViewModel<br/>Central Service"]
        AVM["ApplicationViewModel"]
    end
    
    subgraph "Endpoint Providers"
        FMApi["FModelApiEndpoint<br/>api.fmodel.app"]
        DynApi["DynamicApiEndpoint<br/>Third-party URLs"]
        EpicApi["EpicApiEndpoint<br/>Epic Manifests"]
        GHApi["GitHubApiEndpoint<br/>Release History"]
        DillyApi["DillyApiEndpoint<br/>Backups/Manifests"]
    end
    
    subgraph "Configuration"
        ESettings["EndpointSettings<br/>URL/Path Config"]
        USettings["UserSettings<br/>Auth/Update States"]
    end

    AEVM --> FMApi
    AEVM --> DynApi
    AEVM --> EpicApi
    AEVM --> GHApi
    AEVM --> DillyApi
    
    DynApi -.-> ESettings
    EpicApi -.-> USettings
    FMApi -.-> USettings
```

Sources: [FModel/ViewModels/ApiEndpointViewModel.cs:10-35](), [FModel/ViewModels/ApiEndpoints/FModelApiEndpoint.cs:24-33](), [FModel/Settings/EndpointSettings.cs:9-25]()

## Dynamic Configuration Fetching

FModel supports fetching AES keys and mapping files from remote JSON endpoints. This allows the application to stay updated with game changes without requiring a full software update.

### Endpoint Settings
The `EndpointSettings` class stores the remote `Url` and a JSONPath `Path` expression used to extract specific data from the response [FModel/Settings/EndpointSettings.cs:27-39]().

### Dynamic API Provider
The `DynamicApiEndpoint` executes these requests and parses the results:
- **AES Keys**: Extracts the `mainKey` and a list of `dynamicKeys` (containing `guid` and `key`) [FModel/ViewModels/ApiEndpoints/DynamicApiEndpoint.cs:17-40]().
- **Mappings**: Extracts the download URL and optional filename for unversioned property mappings [FModel/ViewModels/ApiEndpoints/DynamicApiEndpoint.cs:47-58]().

### Validation UI
The `EndpointEditor` provides a GUI for testing these JSONPath expressions against live responses:

```mermaid
sequenceDiagram
    participant UI as "EndpointEditor"
    participant DynApi as "DynamicApiEndpoint"
    participant Remote as "Remote JSON API"
    
    UI->>DynApi: GetRequestBody(url)
    DynApi->>Remote: GET Request
    Remote-->>DynApi: JSON Content
    DynApi-->>UI: JToken Response
    UI->>UI: Apply JSONPath Expression
    UI->>UI: Update IsValid State
```

Sources: [FModel/Views/Resources/Controls/EndpointEditor.xaml.cs:59-80](), [FModel/ViewModels/ApiEndpoints/DynamicApiEndpoint.cs:65-74]()

## FModel API Integration

The `FModelApiEndpoint` manages core application metadata and the update lifecycle.

### Update Flow
FModel uses `AutoUpdater.NET` integrated with a custom backend at `api.fmodel.app`.

1. **Check**: `CheckForUpdates()` verifies if the update check is silenced by `UserSettings.Default.NextUpdateCheck` [FModel/ViewModels/ApiEndpoints/FModelApiEndpoint.cs:93-107]().
2. **Parse**: `ParseUpdateInfoEvent` maps the API's `Info` model to `UpdateInfoEventArgs`, including the `CommitHash` [FModel/ViewModels/ApiEndpoints/FModelApiEndpoint.cs:109-125]().
3. **Compare**: `CheckForUpdateEvent` compares `Constants.APP_COMMIT_ID` with the remote hash. If they differ, it triggers the `UpdateView` [FModel/ViewModels/ApiEndpoints/FModelApiEndpoint.cs:127-148]().

### Community Designs
The API provides `CommunityDesign` objects used by the Icon Generation system. These include fonts, rarity colors, and gameplay tags encoded as Base64 bitmaps [FModel/ViewModels/ApiEndpoints/Models/FModelResponse.cs:143-208]().

Sources: [FModel/ViewModels/ApiEndpoints/FModelApiEndpoint.cs:75-91](), [FModel/ViewModels/ApiEndpoints/Models/FModelResponse.cs:59-67]()

## Epic Games API Integration

`EpicApiEndpoint` handles authentication and manifest retrieval for games hosted on the Epic Games Store.

- **Authentication**: Uses OAuth2 client credentials. It checks for token expiration via the `/account/api/oauth/verify` endpoint before making requests [FModel/ViewModels/ApiEndpoints/EpicApiEndpoint.cs:40-69]().
- **Manifests**: Fetches encrypted manifest data using the stored bearer token from `UserSettings.Default.LastAuthResponse` [FModel/ViewModels/ApiEndpoints/EpicApiEndpoint.cs:24-33]().

Sources: [FModel/ViewModels/ApiEndpoints/EpicApiEndpoint.cs:16-22]()

## Backup Management

The `BackupManagerViewModel` facilitates creating and downloading archive state backups (`.fbkp` files).

- **Remote Backups**: Fetches a list of available backups via `DillyApi.GetBackups()` [FModel/ViewModels/BackupManagerViewModel.cs:48-60]().
- **Local Creation**: Archives the current provider's file list into a compressed LZ4 stream, prepended with a `FBKP_MAGIC` (0x504B4246) header [FModel/ViewModels/BackupManagerViewModel.cs:62-88]().

Sources: [FModel/ViewModels/BackupManagerViewModel.cs:21-46](), [FModel/ViewModels/ApiEndpoints/Models/FModelResponse.cs:19-24]()

## Data Flow: Update System Correlation

The `UpdateViewModel` bridges GitHub commit history with FModel's internal update state.

```mermaid
graph LR
    subgraph "Natural Language"
        U1["Latest Release"]
        U2["Commit History"]
        U3["Co-Authors"]
    end

    subgraph "Code Entity Space"
        U1 --- GHRelease["GitHubApi.GetReleaseAsync('qa')"]
        U2 --- GHCommits["GitHubApi.GetCommitHistoryAsync()"]
        U3 --- GHUser["GitHubApi.GetUserAsync(username)"]
        
        GHRelease --> Asset["GitHubAsset.IsLatest"]
        GHCommits --> Commit["GitHubCommit.Sha"]
        Asset -- "Match by SHA" --> Commit
    end
```

Sources: [FModel/ViewModels/UpdateViewModel.cs:40-57](), [FModel/ViewModels/UpdateViewModel.cs:124-158]()

---

# Page: External Libraries

# External Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [FModel/FModel.csproj](FModel/FModel.csproj)
- [FModel/MainWindow.xaml.cs](FModel/MainWindow.xaml.cs)
- [FModel/Properties/Resources.Designer.cs](FModel/Properties/Resources.Designer.cs)
- [FModel/Properties/Resources.resx](FModel/Properties/Resources.resx)
- [README.md](README.md)

</details>



## Purpose and Scope
This document covers the integration of external native and managed libraries that FModel depends on to provide core functionality. These libraries handle compression/decompression (Oodle, Zlib, LZ4), texture decoding (Detex), audio processing (vgmstream), and graphics rendering (SkiaSharp).

For information about the CUE4Parse library integration, see [CUE4Parse Integration](). For audio format handling and playback, see [Audio System](). For OpenGL rendering and ImGui UI, see [3D Visualization (Snooper)]().

---

## Overview
FModel integrates multiple external libraries to handle specialized tasks that are essential for parsing and displaying Unreal Engine assets. These libraries fall into several categories:

| Category | Libraries | Purpose |
|----------|-----------|---------|
| Compression | Oodle, Zlib, LZ4 | Decompress game archives and data |
| Texture Decoding | Detex | Decode BC1-BC7 texture formats |
| Audio Processing | vgmstream, Criware | Decode and play various audio formats |
| Graphics | SkiaSharp | 2D image composition and icon generation |
| Scripting | Unluac | Decompile Lua scripts |

Most native libraries (Oodle, Zlib, Detex, vgmstream) are automatically downloaded and initialized at application startup during the `OnLoaded` event in `MainWindow` [FModel/MainWindow.xaml.cs:86-136]().

Sources: [FModel/MainWindow.xaml.cs:86-136](), [FModel/FModel.csproj:155-180]()

---

## Library Initialization Architecture

The initialization flow bridges the UI lifecycle to the native library loading via the `ApplicationViewModel` and `ApplicationService`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        AppStart["Application Startup"]
        DataFolder[".data Directory"]
    end

    subgraph "Code Entity Space"
        MainWindow_OnLoaded["MainWindow.OnLoaded()"]
        AppVM_InitOodle["ApplicationViewModel.InitOodle()"]
        AppVM_InitZlib["ApplicationViewModel.InitZlib()"]
        AppVM_InitDetex["ApplicationViewModel.InitDetex()"]
        AppVM_InitVgm["ApplicationViewModel.InitVgmStream()"]
        AppVM_InitUnluac["ApplicationViewModel.InitUnluac()"]
        
        OodleHelper["OodleHelper (CUE4Parse)"]
        ZlibHelper["ZlibHelper (CUE4Parse)"]
        DetexHelper["DetexHelper (CUE4Parse)"]
        
        UserSettings["UserSettings.Default.OutputDirectory"]
    end

    MainWindow_OnLoaded --> AppVM_InitOodle
    MainWindow_OnLoaded --> AppVM_InitZlib
    MainWindow_OnLoaded --> AppVM_InitDetex
    MainWindow_OnLoaded --> AppVM_InitVgm
    MainWindow_OnLoaded --> AppVM_InitUnluac

    AppVM_InitOodle --> OodleHelper
    AppVM_InitZlib --> ZlibHelper
    AppVM_InitDetex --> DetexHelper
    
    OodleHelper --> UserSettings
    ZlibHelper --> UserSettings
    DetexHelper --> UserSettings
    AppVM_InitVgm --> UserSettings
```
**Diagram: Bridge between Application Startup and Library Initialization**

All native libraries are downloaded to and initialized from the `.data` subdirectory within the user's `OutputDirectory`. This ensures the libraries are available for subsequent operations without requiring manual user setup [FModel/MainWindow.xaml.cs:104-129]().

Sources: [FModel/MainWindow.xaml.cs:104-129](), [FModel/FModel.csproj:155-180]()

---

## Compression Libraries

### Oodle Compression
Oodle is a proprietary compression library developed by RAD Game Tools, widely used in Unreal Engine games for high-performance compression. FModel uses it to decompress game archives via `CUE4Parse`.

#### Initialization
The `InitOodle()` method handles downloading and initializing Oodle during the startup sequence [FModel/MainWindow.xaml.cs:105-105]().

```mermaid
flowchart LR
    Check{"File exists?<br/>oo2core_9_win64.dll"}
    Move["Move to .data folder"]
    Download["OodleHelper.DownloadOodleDllAsync()"]
    Init["OodleHelper.Initialize()"]
    
    Check -->|"In current dir"| Move
    Check -->|"Not in .data"| Download
    Check -->|"Already in .data"| Init
    Move --> Init
    Download --> Init
```
**Diagram: Oodle Initialization Logic**

The `OodleHelper` class (provided by the `CUE4Parse` dependency) manages the native library loading via P/Invoke and exposes decompression functions to the file provider.

Sources: [FModel/MainWindow.xaml.cs:105-105](), [FModel/FModel.csproj:1-180]()

### Zlib Compression
Zlib provides standard DEFLATE compression, used by some Unreal Engine archives and assets. It is initialized immediately after Oodle [FModel/MainWindow.xaml.cs:106-106]().

The `ZlibHelper` class handles:
- Downloading the native DLL to the `.data` directory.
- Initializing P/Invoke bindings.
- Providing decompression functions to the `CUE4Parse` library.

Sources: [FModel/MainWindow.xaml.cs:106-106]()

### LZ4 Compression
LZ4 is a fast compression algorithm used by FModel for backup file compression. Unlike Oodle and Zlib, LZ4 uses a managed .NET library `K4os.Compression.LZ4` [FModel/FModel.csproj:164-164]().

#### Backup Compression
The backup system uses LZ4 streaming compression to efficiently store game file metadata.

#### Backup Decompression
When loading backups to compare against current game files, FModel detects the LZ4 magic number (`0x184D2204`) and decompresses accordingly.

Sources: [FModel/FModel.csproj:164-164]()

---

## Texture Decompression (Detex)
Detex is a library for decompressing BCn (Block Compression) texture formats commonly used in games for GPU-friendly texture storage.

### Initialization
Detex is initialized during the startup task chain [FModel/MainWindow.xaml.cs:120-120]().

```mermaid
flowchart TD
    subgraph "Natural Language"
        TextureLoad["Loading Texture Asset"]
    end

    subgraph "Code Entity Space"
        MainWindow_OnLoaded["MainWindow.OnLoaded()"]
        AppVM_InitDetex["ApplicationViewModel.InitDetex()"]
        DetexHelper_Init["DetexHelper.Initialize()"]
        CUE4Parse_Textures["CUE4Parse_Conversion.Textures"]
    end

    MainWindow_OnLoaded --> AppVM_InitDetex
    AppVM_InitDetex --> DetexHelper_Init
    TextureLoad -.-> CUE4Parse_Textures
    CUE4Parse_Textures --> DetexHelper_Init
```
**Diagram: Texture Decoding Pipeline Bridge**

### Supported Formats
Detex handles BC1 through BC7 texture compression formats. The `CUE4Parse` library uses Detex through its conversion namespace to transform raw Unreal texture data into displayable bitmaps.

Sources: [FModel/MainWindow.xaml.cs:120-120](), [FModel/FModel.csproj:1-180]()

---

## Audio Processing Libraries

### VgmStream
VgmStream is a comprehensive audio decoder supporting hundreds of game audio formats. FModel uses it to decode various proprietary audio formats found in Unreal Engine games.

#### Download and Setup
VgmStream is initialized during startup [FModel/MainWindow.xaml.cs:121-121](). The process typically involves:
1. Checking for `vgmstream-win.zip` in the `.data` folder.
2. Downloading the latest release from GitHub if missing.
3. Extracting the CLI and supporting DLLs to the `.data` directory.

### Integration with Audio System
VgmStream is used by the audio system to decode formats like Wwise (`.wem`), FMod (`.fsb`), and CriWare (`.acb`, `.awb`). FModel interacts with these through the `AudioPlayerViewModel` and external decoder calls.

Sources: [FModel/MainWindow.xaml.cs:121-121](), [FModel/FModel.csproj:157-157]()

---

## Graphics and UI Libraries

### SkiaSharp
SkiaSharp is a cross-platform 2D graphics API based on Google's Skia library. FModel uses it extensively for the Icon Generation System (Creator) and image processing [FModel/FModel.csproj:166-168]().

### AvalonEdit
FModel uses `AvalonEdit` for the code and text preview tabs, providing syntax highlighting for JSON, C++, Lua, and Verse [FModel/FModel.csproj:156-156]().
- Key gesture `Ctrl+F` triggers `OnOpenAvalonFinder` to search within the text editor [FModel/MainWindow.xaml.cs:32-32]().
- Custom syntax highlighting definitions (`.xshd`) are stored as embedded resources [FModel/FModel.csproj:127-134]().

### AdonisUI
The application's look and feel is powered by `AdonisUI`, a lightweight UI toolkit for WPF that provides a modern dark theme and standard controls [FModel/FModel.csproj:160-161]().

Sources: [FModel/FModel.csproj:127-134](), [FModel/FModel.csproj:156-168](), [FModel/MainWindow.xaml.cs:32-32]()

---

## External Services Integration

### Discord Rich Presence
FModel integrates with Discord to show the user's current activity (e.g., which game they are exploring).
- The `DiscordHandler` is initialized in `MainWindow.OnLoaded` if the `DiscordRpc` setting is enabled [FModel/MainWindow.xaml.cs:125-127]().
- It is disposed of when the application closes [FModel/MainWindow.xaml.cs:83-83]().

### AutoUpdater.NET
FModel uses `Autoupdater.NET.Official` to check for application updates on startup [FModel/FModel.csproj:155-155](). The check is performed via the `FModelApi` endpoint [FModel/MainWindow.xaml.cs:90-90]().

Sources: [FModel/FModel.csproj:155-158](), [FModel/MainWindow.xaml.cs:83-90](), [FModel/MainWindow.xaml.cs:125-127]()

---

# Page: Discord Integration

# Discord Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/App.xaml.cs](FModel/App.xaml.cs)
- [FModel/Services/DiscordService.cs](FModel/Services/DiscordService.cs)
- [FModel/Settings/CustomDirectory.cs](FModel/Settings/CustomDirectory.cs)
- [FModel/Settings/DirectorySettings.cs](FModel/Settings/DirectorySettings.cs)
- [FModel/ViewModels/GameSelectorViewModel.cs](FModel/ViewModels/GameSelectorViewModel.cs)
- [FModel/ViewModels/SettingsViewModel.cs](FModel/ViewModels/SettingsViewModel.cs)

</details>



## Purpose and Scope

This document details the technical implementation of FModel's Discord Rich Presence (RPC) integration. It covers the `DiscordService` architecture, the `DiscordHandler` lifecycle, and how application state is synchronized with the Discord client to provide real-time activity updates.

---

## Overview

FModel utilizes the `DiscordRPC` library to communicate with the Discord client via IPC. The integration provides visual feedback to the user's Discord profile regarding the game currently being explored, the number of packages mounted, and the current asset loading mode.

**Sources:** [FModel/Services/DiscordService.cs:1-6]()

---

## Architecture

### Service and Handler Pattern

The integration is structured around two primary entities:
1.  **`DiscordService`**: A static service locator that holds the singleton instance of the handler.
2.  **`DiscordHandler`**: The core logic class responsible for managing the `DiscordRpcClient` lifecycle and formatting presence data.

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual "Discord Status" to the specific code entities that manage them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Status["Discord 'Playing' Status"]
        GameInfo["Game & Package Info"]
        AppMeta["Application Version"]
        Buttons["Action Buttons"]
    end

    subgraph "Code Entity Space (FModel/Services/DiscordService.cs)"
        DiscordHandler["class DiscordHandler"]
        Client["_client: DiscordRpcClient"]
        Presence["_currentPresence: RichPresence"]
        StaticAssets["_staticAssets: Assets"]
        UpdateMethod["UpdatePresence(CUE4ParseViewModel)"]
    end

    Status --> Client
    GameInfo --> UpdateMethod
    AppMeta --> StaticAssets
    Buttons --> DiscordHandler
```

**Sources:** [FModel/Services/DiscordService.cs:10-32]()

---

## DiscordHandler Implementation

### Initialization and Metadata
The `DiscordHandler` uses a hardcoded Application ID (`684489366189768767`) to identify FModel to Discord. Upon initialization, it sets up static assets including the FModel logo and version information derived from `Constants.APP_VERSION`.

[FModel/Services/DiscordService.cs:15-32]()

### Data Flow and Presence Updates
Updates are triggered primarily when a game is loaded or the provider state changes. The data flows from the `CUE4ParseViewModel` into the `DiscordHandler`.

```mermaid
sequenceDiagram
    participant VM as CUE4ParseViewModel
    participant DH as DiscordHandler
    participant RPC as DiscordRpcClient
    participant D as Discord Client

    VM->>DH: UpdatePresence(viewModel)
    Note over DH: Extract GameDisplayName<br/>Count MountedVfs<br/>Get LoadingMode
    DH->>DH: Format Details & State Strings
    DH->>RPC: SetPresence(RichPresence)
    RPC->>D: IPC Update
```

**Sources:** [FModel/Services/DiscordService.cs:49-61]()

### Key Methods

| Method | Purpose | Source |
| :--- | :--- | :--- |
| `Initialize(string gameName)` | Connects to Discord and sets the initial "Idling" state. | [FModel/Services/DiscordService.cs:34-47]() |
| `UpdatePresence(CUE4ParseViewModel)` | Overload that extracts game name and VFS counts from the provider. | [FModel/Services/DiscordService.cs:49-52]() |
| `UpdatePresence(string, string)` | Sets the `Details` and `State` fields and invokes the client update. | [FModel/Services/DiscordService.cs:54-61]() |
| `Shutdown()` / `Dispose()` | Safely terminates the RPC connection. | [FModel/Services/DiscordService.cs:84-95]() |

---

## Configuration and User Control

Users can control the Discord integration via the application settings. The `SettingsViewModel` exposes the `SelectedDiscordRpc` property, which maps to the `EDiscordRpc` enumeration.

[FModel/ViewModels/SettingsViewModel.cs:96-101]()

### Integration with Game Selection
When a game is selected or manually added, the `GameSelectorViewModel` manages the directory settings which eventually inform the `DiscordHandler` during the provider initialization phase.

**Sources:** [FModel/ViewModels/GameSelectorViewModel.cs:23-36](), [FModel/Settings/DirectorySettings.cs:12-31]()

---

## Lifecycle Management

The Discord integration is managed alongside the application lifecycle:
1.  **Startup**: The `DiscordHandler` is available via `DiscordService` but requires an `Initialize` call.
2.  **Runtime**: `UpdatePresence` is called when assets are loaded or the UI state changes significantly.
3.  **Exit**: The `AppExit` handler in `App.xaml.cs` triggers settings saving, which is the point where background services are typically wound down.

[FModel/App.xaml.cs:135-141]()

### Error Resilience
The `DiscordHandler` checks `_client.IsInitialized` before every update attempt. This prevents crashes if the Discord client is closed or if the integration is disabled in `UserSettings`.

[FModel/Services/DiscordService.cs:56, 65, 79]()

**Sources:**
- `FModel/Services/DiscordService.cs`
- `FModel/ViewModels/SettingsViewModel.cs`
- `FModel/App.xaml.cs`
- `FModel/Settings/DirectorySettings.cs`
- `FModel/ViewModels/GameSelectorViewModel.cs`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Creator/Bases/FN/BaseCommunity.cs](FModel/Creator/Bases/FN/BaseCommunity.cs)
- [FModel/Creator/Bases/FN/BaseIcon.cs](FModel/Creator/Bases/FN/BaseIcon.cs)
- [FModel/Creator/Bases/FN/BaseIconStats.cs](FModel/Creator/Bases/FN/BaseIconStats.cs)
- [FModel/Creator/Bases/UCreator.cs](FModel/Creator/Bases/UCreator.cs)
- [FModel/Creator/Utils.cs](FModel/Creator/Utils.cs)
- [FModel/Enums.cs](FModel/Enums.cs)
- [FModel/FModel.csproj](FModel/FModel.csproj)
- [FModel/Properties/Resources.Designer.cs](FModel/Properties/Resources.Designer.cs)
- [FModel/Properties/Resources.resx](FModel/Properties/Resources.resx)
- [FModel/Resources/Lua.xshd](FModel/Resources/Lua.xshd)
- [FModel/Settings/UserSettings.cs](FModel/Settings/UserSettings.cs)
- [FModel/ViewModels/CUE4ParseViewModel.cs](FModel/ViewModels/CUE4ParseViewModel.cs)
- [FModel/ViewModels/GameFileViewModel.cs](FModel/ViewModels/GameFileViewModel.cs)
- [FModel/Views/Resources/Colors.xaml](FModel/Views/Resources/Colors.xaml)
- [FModel/Views/Resources/Converters/FileToGeometryConverter.cs](FModel/Views/Resources/Converters/FileToGeometryConverter.cs)
- [FModel/Views/Resources/Converters/FolderToGeometryConverter.cs](FModel/Views/Resources/Converters/FolderToGeometryConverter.cs)
- [FModel/Views/Resources/Icons.xaml](FModel/Views/Resources/Icons.xaml)
- [FModel/Views/Snooper/Camera.cs](FModel/Views/Snooper/Camera.cs)
- [FModel/Views/Snooper/Renderer.cs](FModel/Views/Snooper/Renderer.cs)
- [FModel/Views/Snooper/SnimGui.cs](FModel/Views/Snooper/SnimGui.cs)
- [FModel/Views/Snooper/Snooper.cs](FModel/Views/Snooper/Snooper.cs)
- [README.md](README.md)

</details>



This glossary defines technical terms, domain concepts, and abbreviations specific to the FModel codebase.

## Core Concepts & Terms

### AES (Advanced Encryption Standard)
Unreal Engine often encrypts `.pak` and `.utoc` files using AES-256. FModel manages these keys through the `Aes` endpoint system to decrypt game data on the fly.
*   **Implementation:** AES keys are handled via `CUE4Parse.Encryption.Aes` and managed in the UI through `ApiEndpointViewModel`.
*   **Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:16-19](), [FModel/Enums.cs:96-98]()

### Asset Category
A classification system used to group Unreal assets (e.g., Meshes, Textures, Blueprints) for filtering in the Asset Explorer.
*   **Implementation:** Defined in the `EAssetCategory` enum.
*   **Sources:** [FModel/Enums.cs:114-167](), [FModel/ViewModels/GameFileViewModel.cs:91-100]()

### CUE4Parse
The primary library used by FModel for parsing Unreal Engine file formats (PAK, IO Store, UASSET, UMAP).
*   **Implementation:** Integrated via `CUE4ParseViewModel`, which initializes the `AbstractVfsFileProvider`.
*   **Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:14-19](), [FModel/ViewModels/CUE4ParseViewModel.cs:150-151]()

### Creator
A system for generating 2D icons or promotional-style images for game items using SkiaSharp. It parses game data and draws it onto a canvas.
*   **Implementation:** Base class `UCreator` provides the foundation, with specialized classes like `BaseIcon` for Fortnite.
*   **Sources:** [FModel/Creator/Bases/UCreator.cs:1-10](), [FModel/Creator/Bases/FN/BaseIcon.cs:21-28]()

### Snooper
The internal name for the 3D visualization window in FModel. It uses OpenTK (OpenGL) to render meshes, materials, and animations.
*   **Implementation:** Managed by the `Snooper` class which hosts a `Renderer` and `SnimGui`.
*   **Sources:** [FModel/Views/Snooper/Snooper.cs:19-35](), [FModel/ViewModels/CUE4ParseViewModel.cs:117-148]()

---

## Domain Entity Mapping

The following diagram bridges the gap between natural language concepts and the specific classes that implement them in the codebase.

### System Mapping: Data Loading to Rendering
This diagram shows how a user's request to view an asset flows from the File Provider through to the 3D Renderer.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Game Files"]
        B["Asset Explorer"]
        C["3D Viewer"]
    end

    subgraph "Code Entity Space"
        A1["AbstractVfsFileProvider"]
        A2["GameFile"]
        B1["GameFileViewModel"]
        C1["Snooper"]
        C2["Renderer"]
        C3["UModel"]
    end

    A -- "Provides" --> A1
    A1 -- "Contains" --> A2
    A2 -- "Wrapped by" --> B1
    B1 -- "Triggers Load" --> C1
    C1 -- "Delegates to" --> C2
    C2 -- "Populates" --> C3
```
**Sources:** [FModel/ViewModels/CUE4ParseViewModel.cs:150-155](), [FModel/ViewModels/GameFileViewModel.cs:67-75](), [FModel/Views/Snooper/Snooper.cs:30-33](), [FModel/Views/Snooper/Renderer.cs:45-65]()

---

## Technical Abbreviations

| Abbreviation | Meaning | Code Pointer |
| :--- | :--- | :--- |
| **VFS** | Virtual File System | [FModel/ViewModels/CUE4ParseViewModel.cs:19-19]() |
| **PBR** | Physically Based Rendering | [FModel/Views/Snooper/Shading/Shader.cs:1-10]() |
| **MSAA** | Multi-Sample Anti-Aliasing | [FModel/Views/Snooper/Snooper.cs:131-131]() |
| **RPC** | Rich Presence (Discord) | [FModel/Enums.cs:48-54]() |
| **GUID** | Globally Unique Identifier | [FModel/ViewModels/CUE4ParseViewModel.cs:90-90]() |

---

## UI and Rendering Interaction

The UI in the 3D Viewer is handled by `SnimGui`, which wraps `ImGui.NET`. It interacts directly with the `Renderer` and `Options` state.

### Snooper UI Data Flow
This diagram illustrates how the `SnimGui` interface interacts with the underlying rendering state.

```mermaid
graph LR
    subgraph "UI Layer (SnimGui.cs)"
        SUI["SnimGui.Render()"]
        OUT["DrawOutliner()"]
        DET["DrawDetails()"]
    end

    subgraph "State Layer (Options.cs)"
        OPT["Options"]
        MODS["Models Dictionary"]
        SEL["SelectedModel"]
    end

    subgraph "Render Layer (Renderer.cs)"
        REND["Renderer.Render()"]
    end

    SUI --> OUT
    SUI --> DET
    OUT -- "Updates" --> SEL
    DET -- "Modifies" --> MODS
    MODS -- "Read by" --> REND
    SEL -- "Highlights in" --> REND
```
**Sources:** [FModel/Views/Snooper/SnimGui.cs:93-115](), [FModel/Views/Snooper/Renderer.cs:63-65](), [FModel/Views/Snooper/Models/UModel.cs:1-20]()

---

## Common Code Symbols

### `GameFile`
A reference to a file within the game archives. It is the raw data object provided by `CUE4Parse`.
*   **Sources:** [FModel/ViewModels/GameFileViewModel.cs:75-75]()

### `EResolveCompute`
An enumeration used to track the progress of resolving asset metadata (like categories, preview images, or action types) in a background thread.
*   **Sources:** [FModel/ViewModels/GameFileViewModel.cs:74-74](), [FModel/ViewModels/GameFileViewModel.cs:136-149]()

### `UModel`
The base class for all 3D objects in the Snooper viewer. Subclasses include `StaticModel` and `SkeletalModel`.
*   **Sources:** [FModel/Views/Snooper/Renderer.cs:32-32](), [FModel/Views/Snooper/Models/UModel.cs:1-10]()

### `UserSettings`
A singleton class that manages application persistence, including game directories, export formats, and UI preferences.
*   **Sources:** [FModel/Settings/UserSettings.cs:24-36]()