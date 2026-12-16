<!-- source: DeepWiki mcp.deepwiki.com · repo 4sval/FModel · page 4 User Interface System · fetched 2026-11-16 -->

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

