<!-- source: DeepWiki mcp.deepwiki.com · repo RPCS3/rpcs3 · page 3 User Interface and Application Layer · fetched 2026-11-12 -->

# User Interface and Application Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- rpcs3/Emu/System.cpp
- rpcs3/Emu/System.h
- rpcs3/headless_application.cpp
- rpcs3/headless_application.h
- rpcs3/main_application.cpp
- rpcs3/rpcs3qt/game_list_base.cpp
- rpcs3/rpcs3qt/game_list_frame.cpp
- rpcs3/rpcs3qt/game_list_frame.h
- rpcs3/rpcs3qt/gui_application.cpp
- rpcs3/rpcs3qt/gui_application.h
- rpcs3/rpcs3qt/gui_settings.cpp
- rpcs3/rpcs3qt/gui_settings.h
- rpcs3/rpcs3qt/main_window.cpp
- rpcs3/rpcs3qt/main_window.h
- rpcs3/rpcs3qt/main_window.ui
- rpcs3/rpcs3qt/movie_item.cpp
- rpcs3/rpcs3qt/movie_item.h
- rpcs3/rpcs3qt/qt_utils.cpp
- rpcs3/rpcs3qt/qt_utils.h
- rpcs3/rpcs3qt/savestate_manager_dialog.cpp
- rpcs3/rpcs3qt/savestate_manager_dialog.h

</details>



This document describes RPCS3's Qt-based graphical user interface architecture, covering the application initialization, main window management, game list display, and user interaction patterns. For details on configuration dialogs and settings persistence, see [Configuration System](#3.2). For input device handling and shortcuts, see [Input Handling](#3.3).

The UI layer is implemented entirely in Qt5/Qt6 and provides both graphical (`gui_application`) and headless (`headless_application`) operation modes. It interfaces with the emulator core through the `EmuCallbacks` system, maintaining separation between UI and emulation logic.

## Application Architecture

RPCS3 provides two application modes that share a common base class but differ in their UI capabilities:

**Application Hierarchy and Ownership**

```mermaid
graph TD
    QApp["QApplication<br/>(Qt Base)"]
    QCoreApp["QCoreApplication<br/>(Qt Base)"]
    
    MainApp["main_application<br/>(Common Base)"]
    
    GuiApp["gui_application<br/>Qt GUI Mode"]
    HeadlessApp["headless_application<br/>Headless Mode"]
    
    QApp --> GuiApp
    QCoreApp --> HeadlessApp
    MainApp --> GuiApp
    MainApp --> HeadlessApp
    
    GuiApp --> |"creates"| MainWin["main_window"]
    GuiApp --> |"manages"| GameWin["gs_frame<br/>(Game Window)"]
    GuiApp --> |"owns"| GuiSettings["gui_settings"]
    GuiApp --> |"owns"| EmuSettings["emu_settings"]
    
    MainWin --> |"contains"| GameList["game_list_frame"]
    MainWin --> |"contains"| LogFrame["log_frame"]
    MainWin --> |"contains"| Debugger["debugger_frame"]
```

**Sources:** [rpcs3/rpcs3qt/gui_application.h:37-155](), [rpcs3/headless_application.cpp:19-201](), [rpcs3/main_application.cpp:1-520]()

### Application Entry Points

The application initialization follows a strict sequence:

| Step | Component | Responsibility |
|------|-----------|---------------|
| 1 | `main()` | Parse command line, create application instance |
| 2 | `gui_application::Init()` | Initialize settings, create main window [rpcs3/rpcs3qt/gui_application.cpp:94-220]() |
| 3 | `InitializeEmulator()` | Set user, mount VFS, initialize emulator [rpcs3/main_application.cpp:95-108]() |
| 4 | `InitializeCallbacks()` | Connect emulator to UI callbacks [rpcs3/main_application.cpp:133-290]() |
| 5 | `main_window::Init()` | Setup UI, create docks, refresh game list [rpcs3/rpcs3qt/main_window.cpp:197-283]() |

**Application Initialization Sequence**

```mermaid
sequenceDiagram
    participant Main as main()
    participant App as gui_application
    participant Emu as Emulator
    participant MainWin as main_window
    participant GameList as game_list_frame
    
    Main->>App: new gui_application(argc, argv)
    Main->>App: Init()
    
    App->>App: Load m_gui_settings
    App->>App: Load m_emu_settings
    App->>App: InitializeEmulator(user, show_gui)
    
    App->>Emu: SetUsr(user)
    App->>Emu: Init()
    Note over Emu: Mount VFS<br/>Create directories
    
    App->>MainWin: new main_window(settings)
    App->>App: InitializeCallbacks()
    Note over App: Setup EmuCallbacks
    
    App->>MainWin: Init()
    MainWin->>MainWin: CreateActions()
    MainWin->>MainWin: CreateDockWindows()
    MainWin->>GameList: Refresh(from_drive=true)
    
    MainWin->>Main: show()
```

**Sources:** [rpcs3/rpcs3qt/gui_application.cpp:94-220](), [rpcs3/main_application.cpp:63-73](), [rpcs3/rpcs3qt/main_window.cpp:193-283]()

### Callback System

The UI communicates with the emulator core through the `EmuCallbacks` structure, which contains function pointers for bidirectional communication:

```mermaid
graph LR
    subgraph "Emulator Core"
        System["Emulator/System"]
    end
    
    subgraph "EmuCallbacks Structure"
        OnRun["on_run()"]
        OnStop["on_stop()"]
        OnPause["on_pause()"]
        CallMain["call_from_main_thread()"]
        GetGsFrame["get_gs_frame()"]
        InitHandlers["init_kb_handler()<br/>init_mouse_handler()<br/>init_pad_handler()"]
        GetDialogs["get_msg_dialog()<br/>get_osk_dialog()<br/>get_save_dialog()"]
    end
    
    subgraph "GUI Application"
        GuiApp["gui_application"]
        MainWin["main_window"]
        Dialogs["Dialog Implementations"]
    end
    
    System -->|calls| OnRun
    System -->|calls| OnStop
    System -->|calls| CallMain
    System -->|calls| GetGsFrame
    
    OnRun -->|emits| GuiApp
    OnStop -->|emits| GuiApp
    CallMain -->|queues| GuiApp
    GetGsFrame -->|returns| GuiApp
    
    GuiApp -->|signals| MainWin
    GuiApp -->|creates| Dialogs
```

**Sources:** [rpcs3/Emu/System.h:68-117](), [rpcs3/rpcs3qt/gui_application.cpp:432-480](), [rpcs3/main_application.cpp:98-290]()

Key callbacks include:

- **State Notifications**: `on_run()`, `on_pause()`, `on_resume()`, `on_stop()`, `on_ready()` notify the UI of emulation state changes [rpcs3/Emu/System.h:71-76]()
- **Thread Marshalling**: `call_from_main_thread()` safely executes UI operations from emulator threads [rpcs3/Emu/System.h:71]()
- **Component Factories**: `get_gs_frame()`, `get_msg_dialog()`, `get_osk_dialog()` create UI components on demand [rpcs3/Emu/System.h:90-97]()
- **Input Initialization**: `init_kb_handler()`, `init_mouse_handler()`, `init_pad_handler()` setup input devices [rpcs3/Emu/System.h:84-86]()
- **Localization**: `get_localized_string()`, `get_localized_u32string()` provide translated text [rpcs3/Emu/System.h:102-103]()

The callback initialization differs between GUI and headless modes:

```cpp
// GUI mode provides full implementations in main_application.cpp
callbacks.get_gs_frame = []() -> std::unique_ptr<GSFrameBase> {
    return get_gs_frame(); // Returns gl_gs_frame or native frame
};

// Headless mode provides stub implementations in headless_application.cpp
callbacks.get_gs_frame = []() -> std::unique_ptr<GSFrameBase> {
    return std::unique_ptr<GSFrameBase>(); // Null frame
};
```

**Sources:** [rpcs3/rpcs3qt/gui_application.cpp:482-664](), [rpcs3/headless_application.cpp:48-186]()

## Main Window Architecture

The `main_window` class serves as the primary application container, managing menus, toolbars, docking widgets, and user interactions.

### Window Component Structure

```mermaid
graph TD
    MainWin["main_window<br/>QMainWindow"]
    
    MenuBar["QMenuBar"]
    ToolBar["QToolBar"]
    Central["Central Widget"]
    
    subgraph "Docking Widgets"
        GameListDock["game_list_frame<br/>(Custom Dock)"]
        LogDock["log_frame<br/>(Custom Dock)"]
        DebugDock["debugger_frame<br/>(Custom Dock)"]
    end
    
    subgraph "Game List Content"
        GameListStack["QStackedWidget"]
        GameListTable["game_list_table<br/>(List Mode)"]
        GameListGrid["game_list_grid<br/>(Grid Mode)"]
    end
    
    subgraph "Central Widget Elements"
        SearchBar["mw_searchbar<br/>QLineEdit"]
        SizeSlider["sizeSlider<br/>QSlider"]
    end
    
    MainWin --> MenuBar
    MainWin --> ToolBar
    MainWin --> Central
    MainWin --> GameListDock
    MainWin --> LogDock
    MainWin --> DebugDock
    
    GameListDock --> GameListStack
    GameListStack --> GameListTable
    GameListStack --> GameListGrid
    
    Central --> SearchBar
    Central --> SizeSlider
```

**Sources:** [rpcs3/rpcs3qt/main_window.h:42-203](), [rpcs3/rpcs3qt/main_window.ui:1-866](), [rpcs3/rpcs3qt/main_window.cpp:170-184]()

### State Management

The main window tracks emulation state and updates UI elements accordingly:

**State Update Flow**

```mermaid
sequenceDiagram
    participant Emu as Emulator
    participant App as gui_application
    participant MainWin as main_window
    participant UI as UI Elements
    
    Emu->>Emu: State change (e.g., Run())
    Emu->>App: callbacks.on_run(start_playtime)
    App->>App: emit OnEmulatorRun(start_playtime)
    App->>MainWin: OnEmuRun(start_playtime)
    
    MainWin->>MainWin: Update m_system_state
    MainWin->>MainWin: EnableMenus(false)
    MainWin->>UI: Update toolbar icons
    MainWin->>UI: sysPauseAct->setIcon(m_icon_pause)
    MainWin->>UI: Update window title
    
    Note over MainWin: Similar flows for<br/>OnEmuPause, OnEmuStop, OnEmuResume
```

**Sources:** [rpcs3/rpcs3qt/main_window.cpp:1788-1945](), [rpcs3/rpcs3qt/gui_application.cpp:448-458]()

## Game List Management

The `game_list_frame` is responsible for discovering, parsing, and displaying games in both list and grid layouts.

### Game Discovery and Parsing

The game list refresh process occurs asynchronously using `QFutureWatcher` to prevent UI freezing during large library scans [rpcs3/rpcs3qt/game_list_frame.cpp:142-170]().

**Game List Refresh Flow**

```mermaid
sequenceDiagram
    participant User as User
    participant GList as game_list_frame
    participant Watcher as m_parsing_watcher
    participant Worker as Worker Thread
    participant FS as Filesystem
    participant Emulator as Emu
    
    User->>GList: Refresh(from_drive=true)
    GList->>GList: Clear m_game_data, m_path_list
    
    GList->>Emulator: AddGamesFromDir(games_dir)
    Note over Emulator: Updates games.yml
    
    GList->>Watcher: setFuture(QtConcurrent::map())
    Watcher->>Worker: Start parsing threads
    
    loop For each directory
        Worker->>FS: Scan /dev_hdd0/game/
        Worker->>FS: Scan games.yml entries
        Worker->>GList: Add to m_path_entries
    end
    
    Worker->>Watcher: finished()
    Watcher->>GList: OnParsingFinished()
    
    GList->>GList: Remove duplicates
    GList->>GList: Start refresh_watcher
    
    loop For each path
        GList->>FS: Load PARAM.SFO
        GList->>FS: Load ICON0.PNG
        GList->>GList: Create gui_game_info
        GList->>GList: Add to m_game_data
    end
    
    GList->>GList: OnRefreshFinished()
    GList->>GList: Populate list/grid
    GList->>GList: RepaintIcons()
```

**Sources:** [rpcs3/rpcs3qt/game_list_frame.cpp:328-504](), [rpcs3/rpcs3qt/game_list_frame.cpp:506-710]()

### List vs Grid Display Modes

The game list supports two display modes managed by a `QStackedWidget`:

| Mode | Widget | Features |
|------|--------|----------|
| **List** | `game_list_table` | Sortable columns, detailed metadata, compact [rpcs3/rpcs3qt/game_list_table.h]() |
| **Grid** | `game_list_grid` | Large icons, visual browsing, hover animations [rpcs3/rpcs3qt/game_list_grid.h]() |

**Sources:** [rpcs3/rpcs3qt/game_list_frame.cpp:828-851](), [rpcs3/rpcs3qt/game_list_frame.h:75-125]()

## Boot and Package Installation

The main window handles game booting and package installation workflows.

### Game Boot Flow

The boot process supports multiple entry points including `BootElf()`, `BootGame()`, `BootISO()`, and `BootSavestate()` [rpcs3/rpcs3qt/main_window.cpp:564-735]().

**Boot Process**

```mermaid
sequenceDiagram
    participant User as User
    participant MainWin as main_window
    participant Emu as Emulator
    participant System as System/Load
    participant Callbacks as Callbacks
    
    User->>MainWin: Boot(path, title_id)
    
    MainWin->>MainWin: GetBootConfirmation()
    MainWin->>Emu: GracefulShutdown(false)
    
    MainWin->>Emu: BootGame(path, title_id, direct, config_mode)
    
    Emu->>System: Load(title_id)
    Emu->>System: Run(start_playtime=true)
    
    System->>Callbacks: on_run(true)
    Callbacks->>MainWin: OnEmuRun(true)
```

**Sources:** [rpcs3/rpcs3qt/main_window.cpp:516-562](), [rpcs3/Emu/System.cpp:915-1450]()

## Child Pages

- [Main Window and Game Management](#3.1) — Detailed documentation of the game list, package installation, and GUI themes.
- [Configuration System](#3.2) — Technical overview of the settings hierarchy and UI-to-YAML binding.
- [Input Handling](#3.3) — Pad thread architecture and controller backend implementations.
- [In-Game Overlays and RSX UI](#3.4) — Documentation of the native RSX-rendered UI widgets and notifications.
- [Developer and Debugging Tools](#3.5) — Overview of the debugger, memory viewer, and RSX capture tools.

**Sources:** [rpcs3/rpcs3qt/gui_application.h:34-155](), [rpcs3/rpcs3qt/main_window.h:42-203](), [rpcs3/rpcs3qt/game_list_frame.h:28-208]()

---

