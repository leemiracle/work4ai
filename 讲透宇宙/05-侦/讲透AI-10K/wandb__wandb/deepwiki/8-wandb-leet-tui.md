<!-- source: DeepWiki mcp.deepwiki.com · repo wandb/wandb · page 8 wandb leet TUI · fetched 2026-11-19 -->

# wandb leet TUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/internal/leet/config.go](core/internal/leet/config.go)
- [core/internal/leet/config_test.go](core/internal/leet/config_test.go)
- [core/internal/leet/keybindings.go](core/internal/leet/keybindings.go)
- [core/internal/leet/model.go](core/internal/leet/model.go)
- [core/internal/leet/run.go](core/internal/leet/run.go)
- [core/internal/leet/run_update_test.go](core/internal/leet/run_update_test.go)
- [core/internal/leet/runfocus.go](core/internal/leet/runfocus.go)
- [core/internal/leet/runhandlers.go](core/internal/leet/runhandlers.go)
- [core/internal/leet/runhandlers_test.go](core/internal/leet/runhandlers_test.go)
- [core/internal/leet/runoverviewsidebar.go](core/internal/leet/runoverviewsidebar.go)
- [core/internal/leet/runoverviewsidebar_test.go](core/internal/leet/runoverviewsidebar_test.go)
- [core/internal/leet/runoverviewsidebarnav.go](core/internal/leet/runoverviewsidebarnav.go)
- [core/internal/leet/runoverviewsidebarnav_test.go](core/internal/leet/runoverviewsidebarnav_test.go)
- [core/internal/leet/testhelpers.go](core/internal/leet/testhelpers.go)
- [core/internal/leet/workspace.go](core/internal/leet/workspace.go)
- [core/internal/leet/workspace_keyhandling_test.go](core/internal/leet/workspace_keyhandling_test.go)
- [core/internal/leet/workspace_test.go](core/internal/leet/workspace_test.go)
- [core/internal/leet/workspacedirwatcher.go](core/internal/leet/workspacedirwatcher.go)
- [core/internal/leet/workspacehandlers.go](core/internal/leet/workspacehandlers.go)

</details>



The **wandb leet TUI** (Terminal User Interface) is a powerful terminal-based interface designed for interactively inspecting Weights & Biases (W&B) runs and their transaction logs. It acts as a developer-friendly tool to browse, analyze, and debug machine learning experiment data without leaving the terminal. This page provides a high-level overview of the key components and their roles in the leet TUI system, and points to detailed child pages that cover architecture and implementation specifics.

---

## Purpose and Scope

The leet TUI is built atop the Bubble Tea framework, providing terminal-based views that allow users to:

- Inspect multiple runs simultaneously in a workspace.
- Dive into single-run detailed views with charts, metrics, media, logs, and configuration sidebars.
- Analyze transaction logs via an inspector.
- Interact via robust keyboard and mouse controls, including filtering, navigation, and pane resizing.
- Manage persistent layouts, configuration, and live updates with heartbeat and file watchers.

It is designed for developers and power users who want a concise yet feature-rich means to explore their ML experiment data in environments without graphical interfaces.

For deep technical details, including UI models, keybindings, and data source integration, see the linked child pages:

- [Workspace and Run Views](#8.1)
- [Charts and Widgets](#8.2)
- [LEET CLI and Data Sources](#8.3)

---

## High-level Components

The leet TUI system centers around three primary models representing the main interaction modes:

- **Workspace View**: Multi-run overview showing a list of runs, selectable for detailed inspection. It provides sidebars with overviews and consoles, system metrics, and media panes.
- **Run View**: Single run detailed view rendering main metric grids, sidebars (left overview, right system metrics), media, and console logs.
- **Inspector View**: Raw transaction log viewer for advanced data inspection.

These are orchestrated by the top-level `Model`, switching modes based on user actions.

Each model implements the Bubble Tea `tea.Model` interface, handling terminal events and rendering.

### Central Data Structures and UI State

- **Workspace struct**: Represents the multi-run workspace, maintaining UI focus state (`focusMgr`), run selection, run overviews, metrics grids, system metrics, console logs, media panes, layout overrides, and file watchers. It supports concurrent preloading of run metadata for faster display and maintains persistent config state across sessions.

- **Run struct**: Holds detailed single-run state including data source, focus management, sidebars, metrics grid, media, console logs, read watchers, and heartbeat timers to detect live run updates or crashes.

- **RunOverviewSidebar struct**: Handles the presentation, filtering, pagination, navigation, and rendering of the run metadata in sidebar form, such as environment, config, and summary sections.

- **FocusManager and Focus**: Manage UI focus between panes and widgets to route key and mouse events effectively.

---

## Interaction and Navigation

The UI layers prioritize input handling for filter modes and grid configuration capture. Keybinding maps dispatch commands contextually per view mode and focused pane.

Mouse events are routed by screen region to corresponding handlers for resizing panes, focusing charts, or interacting with media.

Here is an overview of key interaction flows:

```mermaid
flowchart LR
    subgraph "Workspace View"
        WS_RunsList["Runs List (Paged)"]
        WS_Overview["Run Overview Sidebar"]
        WS_Metrics["MetricsGrid"]
        WS_SystemMetrics["System Metrics Grid"]
        WS_ConsoleLogs["Console Logs Pane"]
        WS_Media["Media Pane"]
    end

    subgraph "Run View"
        R_OverviewSidebar["Run Overview Sidebar (Left)"]
        R_MetricsGrid["Metrics Grid"]
        R_SystemMetrics["System Metrics (Right Sidebar)"]
        R_ConsoleLogs["Console Logs Pane"]
        R_MediaPane["Media Pane"]
    end

    Model["Top-level Model"]
    Inspector["Transaction Log Inspector"]

    Model -->|mode: workspace| WorkspaceView["Workspace Model"]
    Model -->|mode: run| RunView["Run Model"]
    Model -->|mode: inspect| Inspector

    WorkspaceView --> WS_RunsList
    WorkspaceView --> WS_Overview
    WorkspaceView --> WS_Metrics
    WorkspaceView --> WS_SystemMetrics
    WorkspaceView --> WS_ConsoleLogs
    WorkspaceView --> WS_Media

    RunView --> R_OverviewSidebar
    RunView --> R_MetricsGrid
    RunView --> R_SystemMetrics
    RunView --> R_ConsoleLogs
    RunView --> R_MediaPane
```

This layered architecture enables the TUI to provide both high-level multi-run management and single-run deep inspection seamlessly.

Sources:  
- `core/internal/leet/model.go:16-124`  
- `core/internal/leet/workspace.go:23-112`  
- `core/internal/leet/run.go:40-124`  
- `core/internal/leet/runoverviewsidebar.go:21-244`  
- `core/internal/leet/workspacehandlers.go:34-181`  
- `core/internal/leet/runhandlers.go:13-223`  

---

## Run and Workspace Relationship

The `Model` owns the workspace model persistently so background file watchers and heartbeat goroutines continue updating run states even while the user is focused on a single run (run view) or inspecting raw logs (inspector view).

When a run is selected, the model switches into run mode, instantiating a `Run` object that handles data loading and detailed rendering. The workspace continues its background updates keeping data fresh.

```mermaid
graph TD
    Model --> Workspace
    Model --> Run
    Model --> Inspector

    Workspace -- keeps live data & watch updates --> Runs List & Metrics
    Runs List -- user selects run --> Model: switches mode to run
    Run -- opened with RunParams --> Loads run data sources (leveldb/parquet)
```

This design keeps the workspace live and responsive for multiple active runs, while allowing in-depth single-run views without stopping background processing.

Sources:  
- `core/internal/leet/model.go:31-124`  
- `core/internal/leet/workspace.go:26-112`  
- `core/internal/leet/run.go:40-124`  

---

## Configuration and Layout Persistence

The UI supports persistent configuration stored in JSON, including:

- Visible panes (sidebars, media, logs)
- Grid layout sizes for metrics, system metrics, media panes
- Keyboard bindings and color schemes
- Pane resize proportions persisted between sessions

`ConfigManager` handles reading and applying these settings, while layout-related structs `paneDragger` and animated values (`AnimatedValue`) manage interactive resizing with smooth expansion and collapse animations.

Configuration values and their persistence influence UI construction at startup and during user interaction.

Sources:  
- `core/internal/leet/config.go:1-150`  
- `core/internal/leet/workspace.go:26-112` (fields: `config *ConfigManager`, `drag paneDragger`)  
- `core/internal/leet/run.go:44-124` (similar layout/persistence fields)  

---

## Data Sources and Run Loading

The TUI handles local and remote run data:

- **Local runs** are read from transaction log files (`.wandb` format) via LevelDB or Parquet history readers.
- **Remote runs** use Parquet history sources streamed from the W&B backend.
- Workspace dynamically scans the `wandb` directory for run subdirectories, polling periodically and updating the run list.
- Runs are asynchronously preloaded with overview metadata, respecting concurrency limits to avoid UI stalls.

Heartbeat managers drive periodic data refresh commands if files are idle, detecting run crashes or finishes and updating UI state accordingly.

Sources:  
- `core/internal/leet/workspacedirwatcher.go:1-239`  
- `core/internal/leet/run.go:19-226` (RunParams, Init methods)  
- `core/internal/leet/runhandlers.go:13-223`  

---

## Help and Extensibility

Keyboard bindings are organized per view and component with descriptive help texts and categorized logically (e.g., general, panes, navigation, charts, configuration).

Example key bindings include toggling panes, resetting layout, filtering metrics, and navigating charts—all routed through centralized maps for clarity and easy extension.

```mermaid
graph LR
    RunKeyBindings --> "Toggle Help (h / ?)"
    RunKeyBindings --> "Quit (q / ctrl+c)"
    RunKeyBindings --> "Toggle Metrics Grid (1)"
    RunKeyBindings --> "Toggle Left Sidebar ([)"
    RunKeyBindings --> "Toggle Right Sidebar (] / 2)"
    RunKeyBindings --> "Toggle Media Pane (3)"
    RunKeyBindings --> "Toggle Console Logs (4)"
    RunKeyBindings --> "Reset Layout (0)"
    RunKeyBindings --> Navigation["Navigation (w/s/a/d / arrows)"]
```

Sources:  
- `core/internal/leet/keybindings.go:7-221`

---

## Child Pages for Detailed Coverage

This overview glosses over many implementation specifics that are critical for contributors and advanced users. The following pages provide deep dives into each major subsystem:

### 8.1 Workspace and Run Views

Covers the UI model classes for workspace and single-run views, focus management strategies, sidebar panel composition, persistent configuration, and directory watching for run discovery.

For details, see [Workspace and Run Views](#8.1).

### 8.2 Charts and Widgets

Explains how line charts, metric grids, system metrics grids, and widgets are implemented and styled. Covers drag-resize handling and inspector views for detailed metric drilling.

For details, see [Charts and Widgets](#8.2).

### 8.3 LEET CLI and Data Sources

Documents the CLI entrypoint, integration with LevelDB and Parquet history sources, live store streaming, and inspector scan/dump commands for raw log analysis.

For details, see [LEET CLI and Data Sources](#8.3).

---

# Summary

The wandb leet TUI provides a feature-rich terminal client to explore W&B runs and logs with responsiveness, configurability, and extensibility as core goals. It leverages Bubble Tea UI patterns and Go concurrency to deliver multi-run and single-run interactive experiences, supplemented by filtering, searching, and layout persistence.

Its modular design, consisting of workspace, run, and inspector models, supported by comprehensive key input handling and data source abstraction, makes it a versatile tool for W&B power users.

For implementation specifics and usage examples, please refer to the child pages linked above.

---

# Code-to-System Mapping Diagrams

## Diagram 1: Mapping wandb leet TUI system components to core code entities

```mermaid
graph TD
    Model["Model (core/internal/leet/model.go)"]
    Workspace["Workspace (core/internal/leet/workspace.go)"]
    Run["Run (core/internal/leet/run.go)"]
    RunOverviewSidebar["RunOverviewSidebar (core/internal/leet/runoverviewsidebar.go)"]
    ConfigManager["ConfigManager (core/internal/leet/config.go)"]
    KeyBindings["KeyBindings (core/internal/leet/keybindings.go)"]
    DirWatcher["Directory Watcher (core/internal/leet/workspacedirwatcher.go)"]
    RunHandlers["RunHandlers (core/internal/leet/runhandlers.go)"]
    WorkspaceHandlers["WorkspaceHandlers (core/internal/leet/workspacehandlers.go)"]

    Model -->|owns / switches| Workspace
    Model -->|owns / switches| Run

    Workspace -->|UI state & logic| WorkspaceHandlers
    Run -->|UI state & logic| RunHandlers

    Workspace -->|uses| DirWatcher
    Workspace -->|uses| ConfigManager
    Run -->|uses| ConfigManager

    Workspace -->|manages focus with| KeyBindings
    Run -->|manages focus with| KeyBindings

    Run -->|contains| RunOverviewSidebar
```

## Diagram 2: Data Flow and UI Focus Management in Single Run View

```mermaid
flowchart LR
    subgraph Run View
        RunMetrics["MetricsGrid (core/internal/leet/run.go)"]
        RunOverview["RunOverviewSidebar (core/internal/leet/runoverviewsidebar.go)"]
        RightSidebar["RightSidebar (system metrics)"]
        MediaPane["MediaPane"]
        ConsoleLogsPane["ConsoleLogsPane"]
        FocusMgr["FocusManager"]
        KeyMap["KeyBindings (key map from core/internal/leet/keybindings.go)"]
    end

    RunDataSource["HistorySource (LevelDB / Parquet)"]

    RunDataSource -->|Feeds| RunMetrics
    RunDataSource -->|Feeds| MediaPane
    RunDataSource -->|Feeds| ConsoleLogsPane
    RunDataSource -->|Feeds| RunOverview

    FocusMgr -->|routes keys| KeyMap
    KeyMap -->|updates| RunMetrics
    KeyMap -->|updates| MediaPane
    KeyMap -->|updates| RunOverview
    KeyMap -->|updates| ConsoleLogsPane
```

---

Sources for diagrams:  
- `core/internal/leet/model.go:1-124`  
- `core/internal/leet/workspace.go:1-207`  
- `core/internal/leet/run.go:1-226`  
- `core/internal/leet/runoverviewsidebar.go:1-244`  
- `core/internal/leet/keybindings.go:1-221`  
- `core/internal/leet/workspacehandlers.go:1-181`  
- `core/internal/leet/runhandlers.go:1-223`  

---

---

