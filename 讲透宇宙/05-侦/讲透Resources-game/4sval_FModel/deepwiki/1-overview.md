<!-- source: DeepWiki mcp.deepwiki.com · repo 4sval/FModel · page 1 Overview · fetched 2026-11-16 -->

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

