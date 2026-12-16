<!-- source: DeepWiki mcp.deepwiki.com · repo Fincept-Corporation/FinceptTerminal · page 4 User Interface · fetched 2026-11-12 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fincept-qt/cmake/patches/qgeoview_remove_agl.cmake](fincept-qt/cmake/patches/qgeoview_remove_agl.cmake)
- [fincept-qt/src/app/DockScreenRouter.h](fincept-qt/src/app/DockScreenRouter.h)
- [fincept-qt/src/app/MonitorPickerDialog.cpp](fincept-qt/src/app/MonitorPickerDialog.cpp)
- [fincept-qt/src/app/MonitorPickerDialog.h](fincept-qt/src/app/MonitorPickerDialog.h)
- [fincept-qt/src/core/keys/WindowCycler.cpp](fincept-qt/src/core/keys/WindowCycler.cpp)
- [fincept-qt/src/core/layout/WorkspaceShell.cpp](fincept-qt/src/core/layout/WorkspaceShell.cpp)
- [fincept-qt/src/screens/dashboard/DashboardStatusBar.cpp](fincept-qt/src/screens/dashboard/DashboardStatusBar.cpp)
- [fincept-qt/src/screens/dashboard/DashboardStatusBar.h](fincept-qt/src/screens/dashboard/DashboardStatusBar.h)
- [fincept-qt/src/screens/dashboard/DashboardToolBar.cpp](fincept-qt/src/screens/dashboard/DashboardToolBar.cpp)
- [fincept-qt/src/screens/dashboard/DashboardToolBar.h](fincept-qt/src/screens/dashboard/DashboardToolBar.h)
- [fincept-qt/src/screens/derivatives/DerivativesScreen.cpp](fincept-qt/src/screens/derivatives/DerivativesScreen.cpp)
- [fincept-qt/src/screens/excel/ExcelScreen.cpp](fincept-qt/src/screens/excel/ExcelScreen.cpp)
- [fincept-qt/src/services/markets/MarketDataService.cpp](fincept-qt/src/services/markets/MarketDataService.cpp)
- [fincept-qt/src/services/news/NewsService.cpp](fincept-qt/src/services/news/NewsService.cpp)
- [fincept-qt/src/trading/instruments/GrowwInstrumentParser.cpp](fincept-qt/src/trading/instruments/GrowwInstrumentParser.cpp)
- [fincept-qt/src/ui/navigation/FKeyBar.cpp](fincept-qt/src/ui/navigation/FKeyBar.cpp)
- [fincept-qt/src/ui/navigation/ToolBar.cpp](fincept-qt/src/ui/navigation/ToolBar.cpp)
- [fincept-qt/src/ui/theme/ThemeManager.cpp](fincept-qt/src/ui/theme/ThemeManager.cpp)
- [fincept-qt/src/ui/theme/ThemeManager.h](fincept-qt/src/ui/theme/ThemeManager.h)

</details>



Fincept Terminal provides a native C++20/Qt6 desktop experience designed for professional financial intelligence. The UI follows the **Obsidian design system**, characterized by a high-contrast dark aesthetic, amber accents, and a layout optimized for information density. The interface is orchestrated by `MainWindow`, which manages the application shell, docking system, and navigation components.

---

## Application Shell & Window Management

The application shell is built on **Qt6 Widgets** and the **Advanced Docking System (ADS)**. This architecture allows users to tear off tabs into independent windows, create complex split-screen layouts, and persist these configurations across sessions. The system supports multi-monitor setups via the `MonitorPickerDialog` for precise placement of detached windows.

### Core UI Hierarchy

```mermaid
graph TD
    MW["MainWindow [app/MainWindow.cpp]"]
    
    subgraph "Navigation Shell"
        TB["ToolBar [ui/navigation/ToolBar.cpp]"]
        DSB["DashboardStatusBar [screens/dashboard/DashboardStatusBar.cpp]"]
        PB["PushpinBar [ui/pushpins/PushpinBar.cpp]"]
        FKB["TabBar (F-Key Bar) [ui/navigation/FKeyBar.cpp]"]
    end
    
    subgraph "Docking System (ADS)"
        DM["ads::CDockManager"]
        DR["DockScreenRouter [app/DockScreenRouter.cpp]"]
        DW["DockWidget (Screens)"]
    end
    
    MW --> TB
    MW --> DSB
    MW --> PB
    MW --> FKB
    MW --> DM
    DM --> DR
    DR --> DW
```

**Sources**:
- [fincept-qt/src/app/MainWindow.cpp:131-158]()
- [fincept-qt/src/ui/navigation/ToolBar.cpp:42-155]()
- [fincept-qt/src/screens/dashboard/DashboardStatusBar.cpp:48-159]()
- [fincept-qt/src/ui/navigation/FKeyBar.cpp:10-40]()

---

## Navigation Patterns

Fincept Terminal employs a multi-layered navigation system combining traditional menus, a command bar, and F-key shortcuts.

### CommandBar & Global Navigation
The `ToolBar` contains the `CommandBar`, a centralized input for navigating between screens and executing dock commands. Navigation is handled by the `DockScreenRouter`, which lazily instantiates screens (such as `ExcelScreen` or `DerivativesScreen`) as they are requested to minimize startup overhead.

| Navigation Element | Code Entity | Description |
|:--- |:--- |:--- |
| **ToolBar** | `ui::navigation::ToolBar` | Hosts `QMenuBar`, branding, clock, and user status. [ui/navigation/ToolBar.cpp:42-155]() |
| **CommandBar** | `ui::navigation::CommandBar` | Omnibox for screen navigation and dock actions. [ui/navigation/ToolBar.cpp:57-63]() |
| **PushpinBar** | `ui::pushpins::PushpinBar` | Drag-and-drop bar for pinning instrument "chips". [ui/navigation/ToolBar.cpp:97-99]() |
| **F-Key Bar** | `ui::navigation::TabBar` | Functional shortcut bar (F1-F12) for primary screens. [ui/navigation/FKeyBar.cpp:10-40]() |

For details on navigation shortcuts and screen routing, see [Dashboard & Navigation](#4.1).

**Sources**:
- [fincept-qt/src/ui/navigation/ToolBar.cpp:55-62]()
- [fincept-qt/src/ui/navigation/FKeyBar.cpp:22-27]()
- [fincept-qt/src/screens/excel/ExcelScreen.cpp:111-173]()

---

## Widget System & Dashboard Canvas

The `DashboardScreen` provides a flexible canvas where users can arrange specialized widgets. These widgets are managed by a factory system and communicate via the `DataHub` pub/sub bus.

### Widget Lifecycle and Factory

```mermaid
graph LR
    WR["WidgetRegistry [dashboard/canvas/WidgetRegistry.cpp]"]
    BW["BaseWidget Interface"]
    
    subgraph "Widget Implementations"
        WSW["WebScraperWidget"]
        MDW["MarketDataWidget"]
        NW["NewsWidget"]
    end
    
    WR -- "creates" --> BW
    BW <|-- WSW
    BW <|-- MDW
    BW <|-- NW
```

### Dashboard Tooling
The `DashboardToolBar` provides controls for the canvas, including "Pulse" mode, "Compact" view, and layout saving. The `DashboardStatusBar` provides real-time system telemetry, including memory usage, API latency, and notification counts via `NotifBell`.

For details on available widgets and the canvas system, see [Widget System & Dashboard Canvas](#4.2).

**Sources**:
- [fincept-qt/src/screens/dashboard/DashboardToolBar.cpp:28-146]()
- [fincept-qt/src/screens/dashboard/DashboardStatusBar.cpp:111-140]()

---

## Settings & Configuration

The `SettingsScreen` serves as the central hub for terminal customization and security. It manages sensitive data using `SecureStorage` and local persistence via the `SettingsRepository`.

### Configuration Domains
*   **API Management:** Centralized entry for over 100 data connector keys.
*   **Theme Management:** The `ThemeManager` applies `THEME_OBSIDIAN` tokens across all widgets. It handles font-chain fallbacks (e.g., SF Mono, Cascadia Mono, Consolas) to ensure cross-platform monospace consistency.
*   **DataHub Inspector:** A developer tool to monitor `market:quote:*`, `news:general`, and other topic flows in real-time.

For details on configuration and the theme system, see [Settings & Configuration](#4.3).

**Sources**:
- [fincept-qt/src/ui/theme/ThemeManager.cpp:11-43]()
- [fincept-qt/src/ui/theme/ThemeManager.cpp:70-114]()
- [fincept-qt/src/services/markets/MarketDataService.cpp:34-37]()

---

## Persistence & State Management

UI state, including window geometry and dock layouts, is managed by the `SessionManager`. This ensures that when a user reopens the terminal, their multi-monitor setup and specific panel arrangements are restored.

### Session Persistence Flow

```mermaid
graph LR
    SM["SessionManager [core/session/SessionManager.cpp]"]
    QS["QSettings (Registry/INI)"]
    MW["MainWindow"]
    
    MW -- "save_geometry()" --> SM
    MW -- "save_dock_layout()" --> SM
    SM -- "setValue()" --> QS
    
    QS -- "value()" --> SM
    SM -- "load_geometry()" --> MW
```

**Sources**:
- [fincept-qt/src/app/MainWindow.cpp:131-158]()
- [fincept-qt/src/screens/excel/ExcelScreen.cpp:43-51]()

---

