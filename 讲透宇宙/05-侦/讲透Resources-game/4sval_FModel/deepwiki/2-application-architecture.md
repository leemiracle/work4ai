<!-- source: DeepWiki mcp.deepwiki.com · repo 4sval/FModel · page 2 Application Architecture · fetched 2026-11-16 -->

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

