<!-- source: DeepWiki mcp.deepwiki.com · repo openutau/OpenUtau · page 3 User Interface · fetched 2026-12-09 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Ustx/UTrack.cs](OpenUtau.Core/Ustx/UTrack.cs)
- [OpenUtau.Core/Util/Preferences.cs](OpenUtau.Core/Util/Preferences.cs)
- [OpenUtau/Controls/TrackHeader.axaml](OpenUtau/Controls/TrackHeader.axaml)
- [OpenUtau/Controls/TrackHeader.axaml.cs](OpenUtau/Controls/TrackHeader.axaml.cs)
- [OpenUtau/Controls/TrackHeaderCanvas.cs](OpenUtau/Controls/TrackHeaderCanvas.cs)
- [OpenUtau/Strings/Strings.axaml](OpenUtau/Strings/Strings.axaml)
- [OpenUtau/ViewConstants.cs](OpenUtau/ViewConstants.cs)
- [OpenUtau/ViewModels/MainWindowViewModel.cs](OpenUtau/ViewModels/MainWindowViewModel.cs)
- [OpenUtau/ViewModels/NotesViewModel.cs](OpenUtau/ViewModels/NotesViewModel.cs)
- [OpenUtau/ViewModels/PianoRollViewModel.cs](OpenUtau/ViewModels/PianoRollViewModel.cs)
- [OpenUtau/ViewModels/TrackHeaderViewModel.cs](OpenUtau/ViewModels/TrackHeaderViewModel.cs)
- [OpenUtau/ViewModels/TracksViewModel.cs](OpenUtau/ViewModels/TracksViewModel.cs)
- [OpenUtau/Views/MainWindow.axaml](OpenUtau/Views/MainWindow.axaml)
- [OpenUtau/Views/MainWindow.axaml.cs](OpenUtau/Views/MainWindow.axaml.cs)
- [OpenUtau/Views/MixFxDialog.axaml.cs](OpenUtau/Views/MixFxDialog.axaml.cs)

</details>



OpenUtau utilizes the **Avalonia** framework following the **Model-View-ViewModel (MVVM)** pattern to provide a cross-platform, high-performance editing environment [OpenUtau/OpenUtau.csproj:56-66](). The UI is divided into two primary contexts: the project-level Tracks View and the note-level Piano Roll Editor.

## Architecture Overview

The UI architecture separates visual definitions (AXAML) from application logic (ViewModels). Data binding and reactive commands are facilitated by **ReactiveUI** [OpenUtau/OpenUtau.csproj:60]().

### UI Component Hierarchy
The following diagram illustrates the relationship between the main window, its view models, and the core management singletons.

**UI System Map**
```mermaid
graph TD
    subgraph "View Layer (Avalonia)"
        MW["MainWindow"]
        PR["PianoRoll"]
        SW["SplashWindow"]
    end

    subgraph "ViewModel Layer (ReactiveUI)"
        MWVM["MainWindowViewModel"]
        PRVM["PianoRollViewModel"]
        NVM["NotesViewModel"]
        TVM["TracksViewModel"]
        PBVM["PlaybackViewModel"]
    end

    subgraph "Core Layer"
        DM["DocManager"]
        PM["PlaybackManager"]
        SM["SingerManager"]
    end

    MW --> MWVM
    MWVM --> TVM
    MWVM --> PBVM
    PR --> PRVM
    PRVM --> NVM
    PRVM --> PBVM
    
    MWVM -.-> DM
    PBVM -.-> PM
    TVM -.-> DM
    SW -.-> SM
    SW -.-> DM
```
Sources: [OpenUtau/Views/MainWindow.axaml.cs:53-60](), [OpenUtau/ViewModels/MainWindowViewModel.cs:99-101](), [OpenUtau/Views/SplashWindow.axaml.cs:34-43](), [OpenUtau/ViewModels/PianoRollViewModel.cs:45-49]()

## Main Window & Tracks View

The `MainWindow` serves as the primary application shell. It manages the top-level menu system, project lifecycle (New, Open, Save), and the high-level arrangement of tracks [OpenUtau/Views/MainWindow.axaml:20-85]().

*   **MainWindowViewModel**: Coordinates the overall state, including whether the "Welcome" page or the "Tracks" page is active [OpenUtau/ViewModels/MainWindowViewModel.cs:54-57](). It also handles commands for adding/deleting tempo and time signature changes [OpenUtau/ViewModels/MainWindowViewModel.cs:82-85]().
*   **TracksViewModel**: Manages the collection of tracks, track headers (singers, phonemizers), and part-level operations like splitting or merging [OpenUtau/ViewModels/TracksViewModel.cs:88](). It also defines properties for track height, width, and scroll offsets [OpenUtau/ViewModels/TracksViewModel.cs:68-74]().
*   **TrackHeader**: A user control representing an individual track in the Tracks View, displaying singer, phonemizer, renderer, volume, pan, mute/solo controls, and track name [OpenUtau/Controls/TrackHeader.axaml:7-12]().
*   **Playback Integration**: A `DispatcherTimer` updates the playhead position every 15ms by polling the `PlaybackManager` [OpenUtau/Views/MainWindow.axaml.cs:68-72]().

For details, see [Main Window & Tracks View](#3.1).

Sources: [OpenUtau/Views/MainWindow.axaml.cs:31-103](), [OpenUtau/ViewModels/MainWindowViewModel.cs:47-132](), [OpenUtau/ViewModels/TracksViewModel.cs:64-89](), [OpenUtau/Controls/TrackHeader.axaml:7-12](), [OpenUtau/ViewModels/TrackHeaderViewModel.cs:23-48]()

## Piano Roll Editor

The `PianoRoll` is the central interface for note and pitch editing. It can operate as an embedded carousel item within the main window or as a detached secondary window [OpenUtau/ViewModels/PianoRollViewModel.cs:70]().

*   **NotesViewModel**: Handles the logic for note manipulation, including drawing, moving, resizing, and selection [OpenUtau/ViewModels/NotesViewModel.cs:103](). It manages properties like `TickWidth`, `TrackHeight`, `TickOffset`, and `TrackOffset` for rendering notes and other elements [OpenUtau/ViewModels/NotesViewModel.cs:41-46]().
*   **NoteEditStates**: Manages the state machine for mouse interactions (e.g., whether the user is currently drawing a note or modifying a pitch curve). The `EditTool` property in `PianoRollViewModel` determines the active editing mode [OpenUtau/ViewModels/PianoRollViewModel.cs:80-84]().
*   **Canvas Layers**: Separate surfaces handle notes, phonemes, and expressions (e.g., Velocity, Dynamics) [OpenUtau/ViewModels/PianoRollViewModel.cs:47-49](). The `NotesViewModel` includes flags like `ShowVibrato`, `ShowPitch`, `ShowPhoneme`, and `ShowExpressions` to control visibility [OpenUtau/ViewModels/NotesViewModel.cs:57-62]().

For details, see [Piano Roll Editor](#3.2).

Sources: [OpenUtau/ViewModels/PianoRollViewModel.cs:45-132](), [OpenUtau/Views/MainWindow.axaml:114-125](), [OpenUtau/ViewModels/NotesViewModel.cs:38-63]()

## Dialogs & Auxiliary Views

OpenUtau uses specialized dialogs for configuration and batch operations. These are typically spawned from the `MainWindow` or `PianoRoll` menus.

| Dialog | Purpose |
| :--- | :--- |
| `SingersDialog` | Management of installed voicebanks [OpenUtau/Views/MainWindow.axaml:73](). |
| `PreferencesDialog` | Application-wide settings (Audio, Paths, UI) [OpenUtau/Views/MainWindow.axaml:77](). |
| `TypeInDialog` | Generic text/value input (e.g., BPM, Tempo changes) [OpenUtau/Views/MainWindow.axaml.cs:121-131](). |
| `UpdaterDialog` | Checks for and handles application updates [OpenUtau/Views/MainWindow.axaml.cs:97-100](). |
| `MixFxDialog` | Configures per-track audio effects [OpenUtau/Controls/TrackHeader.axaml.cs:181-184](). |
| `TrackSettingsDialog` | Edits track-specific settings like voice color remapping [OpenUtau/Controls/TrackHeader.axaml.cs:175-178](). |

For details, see [Dialogs & Auxiliary Views](#3.3).

Sources: [OpenUtau/Views/MainWindow.axaml.cs:109-151](), [OpenUtau/Views/MainWindow.axaml:55-84](), [OpenUtau/Controls/TrackHeader.axaml.cs:175-184]()

## Theming & Localization

The UI supports dynamic light/dark mode switching and extensive localization.

*   **Localization**: Strings are managed via Avalonia `ResourceDictionary` files, such as `Strings.axaml` [OpenUtau/Strings/Strings.axaml:1-17](). The system allows for real-time language switching without restarting the application.
*   **ThemeManager**: Handles the loading of YAML-based custom themes and manages the application's brush resources [OpenUtau/Views/SplashWindow.axaml.cs:15-21](). The `Preferences.Default.ThemeName` property controls the active theme [OpenUtau/Core/Util/Preferences.cs:152]().

For details, see [Theming & Localization](#3.4).

Sources: [OpenUtau/Views/SplashWindow.axaml.cs:15-21](), [OpenUtau/OpenUtau.csproj:53-54](), [OpenUtau/Strings/Strings.axaml:1-17](), [OpenUtau/Core/Util/Preferences.cs:152]()

## Startup Sequence

The `SplashWindow` initializes core managers and the audio backend before launching the `MainWindow`.

**Startup Flow**
```mermaid
sequenceDiagram
    participant S as SplashWindow
    participant TM as ToolsManager
    participant SM as SingerManager
    participant DM as DocManager
    participant PM as PlaybackManager
    participant MW as MainWindow

    S->>TM: Initialize()
    S->>SM: Initialize()
    S->>DM: Initialize(mainThread, scheduler)
    S->>PM: Init Audio (MiniAudio/NAudio)
    Note over S: Create MainWindow
    S->>MW: InitProject()
    S->>S: Close()
```
Sources: [OpenUtau/Views/SplashWindow.axaml.cs:34-60](), [OpenUtau/Views/SplashWindow.axaml.cs:62-78]()

---

