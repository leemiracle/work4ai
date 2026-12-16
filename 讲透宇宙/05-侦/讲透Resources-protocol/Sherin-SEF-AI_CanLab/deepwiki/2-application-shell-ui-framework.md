<!-- source: DeepWiki mcp.deepwiki.com · repo Sherin-SEF-AI/CanLab · page 2 Application Shell & UI Framework · fetched 2026-11-16 -->

# Application Shell & UI Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/state.py](canlab/core/state.py)
- [canlab/mainwindow.py](canlab/mainwindow.py)
- [canlab/tabs/gateway_tab.py](canlab/tabs/gateway_tab.py)
- [canlab/tabs/obd_dashboard_tab.py](canlab/tabs/obd_dashboard_tab.py)
- [canlab/theme.py](canlab/theme.py)
- [canlab/ui/animations.py](canlab/ui/animations.py)
- [canlab/ui/tokens.py](canlab/ui/tokens.py)
- [tests/test_smoke_mainwindow.py](tests/test_smoke_mainwindow.py)

</details>



## Purpose and Scope

The Application Shell & UI Framework forms the graphical container and event backbone of CanLab. Built upon `PyQt6`, the architecture separates the main application window chrome, the process-wide state singleton (`AppState`), a unified theming and token design scale, and modular workspace panels. 

This is a parent overview page. Detailed technical breakdowns are delegated to the following child pages:
- **MainWindow & Application State** ([MainWindow & Application State](#2.1)) — MainWindow construction, timers, menus/toolbars, `QSettings` persistence, `AppState` signals, DBC undo/redo history, and teardown logic [canlab/mainwindow.py:60-127]().
- **UI Toolkit: Widgets, Panels, Motion** ([UI Toolkit: Widgets, Panels, Motion](#2.2)) — `canlab/ui` and `canlab/panels` modules: workspace bars, side panels, ID and inspector panels, command palette, animations, design tokens, and compute workers [canlab/ui/tokens.py:1-94](), [canlab/ui/animations.py:13-116]().
- **Settings, Adapters & Hardware Setup** ([Settings, Adapters & Hardware Setup](#2.3)) — `SettingsDialog`, keyring-stored API keys, hardware adapter probing, multi-bus configurations, and privileged SocketCAN interfaces [canlab/mainwindow.py:71-83]().

---

## Architecture & Component Relationship

The graphical interface revolves around `MainWindow`, which instantiates central tab widgets, toolbars, and menus, while binding all components to the reactive `AppState` QObject instance [canlab/mainwindow.py:60-90](), [canlab/core/state.py:6-36]().

```mermaid
graph TD
    sub:UI["UI Framework Space"]
    win["MainWindow"] --> state["AppState"]
    win --> tabs["QTabWidget"]
    win --> tool["WorkspaceBar"]
    win --> panels["PanelHost & Side Panels"]
    
    sub:Core["Core Engine Space"]
    state --> store["FrameStore"]
    state --> hub["BusHub"]
    
    style win fill:#262626,stroke:#3a3a3a,color:#e5e5e5
    style state fill:#262626,stroke:#3a3a3a,color:#e5e5e5
    style store fill:#262626,stroke:#3a3a3a,color:#e5e5e5
    style hub fill:#262626,stroke:#3a3a3a,color:#e5e5e5
```
*Sources: [canlab/mainwindow.py:60-90](), [canlab/core/state.py:6-47]()*

---

## Core Shell Components

### MainWindow & AppState Integration
`MainWindow` acts as the primary PyQt window host (`QMainWindow`), managing timer intervals for frame rates (`_frame_rate_timer`) and live frame batch draining (`_drain_timer`) [canlab/mainwindow.py:60-101](). It synchronizes user actions with `AppState` [canlab/core/state.py:6-36](), a central `QObject` managing database states, active CAN buses, filter configurations, and inter-panel signals such as `id_selected`, `frames_updated`, and `can_connected` [canlab/core/state.py:7-18]().

For deep dives into window lifecycle, menu construction, and state persistence, see [MainWindow & Application State](#2.1).

Sources: [canlab/mainwindow.py:60-127](), [canlab/core/state.py:6-36]()

### UI Toolkit, Panels & Theming
The UI layer is structured around modular widgets and panels (`canlab/ui` and `canlab/panels`) [canlab/ui/tokens.py:1-21](). Visual styling follows a Blender-inspired dark-mode palette generated programmatically from the design tokens module (`canlab.ui.tokens`), ensuring consistent sizing, vertical rhythm, and contrast ratios [canlab/theme.py:1-12](), [canlab/ui/tokens.py:25-94](). Animation classes (`PulsingDot`, `SpinnerWidget`, `CountUpLabel`) handle visual feedback during live capture and compute tasks without blocking the main GUI thread [canlab/ui/animations.py:13-176]().

```mermaid
graph TD
    tokens["canlab/ui/tokens.py"] --> theme["canlab/theme.py"]
    theme --> qss["QSS Global Stylesheet"]
    qss --> widgets["canlab/ui/widgets.py"]
    widgets --> panels["canlab/panels/"]
    panels --> tabs["canlab/tabs/"]
    
    style tokens fill:#262626,stroke:#3a3a3a,color:#e5e5e5
    style theme fill:#262626,stroke:#3a3a3a,color:#e5e5e5
    style qss fill:#262626,stroke:#3a3a3a,color:#e5e5e5
    style widgets fill:#262626,stroke:#3a3a3a,color:#e5e5e5
    style panels fill:#262626,stroke:#3a3a3a,color:#e5e5e5
    style tabs fill:#262626,stroke:#3a3a3a,color:#e5e5e5
```
*Sources: [canlab/theme.py:1-52](), [canlab/ui/tokens.py:25-94]()*

For details on workspace bars, layout management, and animation controls, see [UI Toolkit: Widgets, Panels, Motion](#2.2).

Sources: [canlab/theme.py:1-52](), [canlab/ui/tokens.py:1-94](), [canlab/ui/animations.py:13-176]()

### Settings, Hardware Setup & Adapters
Hardware configuration and session persistence are managed via `SettingsDialog` and Qt's `QSettings` backend [canlab/mainwindow.py:71-83](). The application supports API key storage via system keyrings, multi-bus configurations, hardware adapter probing (`python-can`, `gs_usb`, `panda`, `slcan`), and privileged SocketCAN network interfaces [canlab/mainwindow.py:71-75]().

For details on adapter initialization and settings dialogs, see [Settings, Adapters & Hardware Setup](#2.3).

Sources: [canlab/mainwindow.py:71-126]()

---

