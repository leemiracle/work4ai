<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/gridcraft · page 5 User Interface (ui-egui) · fetched 2026-11-16 -->

# User Interface (ui-egui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/Cargo.toml](crates/ui-egui/Cargo.toml)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)

</details>



The `gridcraft-ui-egui` crate provides the graphical user interface for GridCraft, implemented using the `egui` immediate mode GUI library [crates/ui-egui/Cargo.toml:2-2](). It presents an Excel-style window, including a ribbon, formula bar, grid, sheet tabs, and status bar [crates/ui-egui/src/lib.rs:1-2](). This UI layer is designed to be thin, primarily reading engine state and executing commands through the `SheetApp::run` method [crates/ui-egui/src/lib.rs:4-5](). All UI functionalities are also accessible via a control channel, enabling programmatic interaction [crates/ui-egui/src/lib.rs:5-5]().

This page provides a high-level overview of the `ui-egui` crate's architecture, its core components, and how they interact with the underlying `gridcraft-engine`. Detailed explanations of specific UI subsystems are covered in dedicated child pages.

## Application Shell & State

The `SheetApp` struct is the central component of the egui frontend, managing the application's overall state and lifecycle [crates/ui-egui/src/lib.rs:91-112](). It holds the `Session` from `gridcraft-engine`, UI preferences (`UiState`), per-sheet view states (`SheetView`), and various UI elements like the editor, dialogs, and message boxes [crates/ui-egui/src/lib.rs:92-108](). `SheetApp` also provides methods for running engine commands and handling UI-specific commands [crates/ui-egui/src/lib.rs:149-188](). The `Services` struct defines host-provided functionalities such as file pickers and URL opening, which integrate the UI with the underlying platform [crates/ui-egui/src/lib.rs:67-77]().

For details, see [Application Shell & State](#5.1).

### SheetApp Lifecycle

The `SheetApp` is initialized with a `Session` and `Services` [crates/ui-egui/src/lib.rs:114-115](). It sets up the egui context, including fonts and visual themes, via `setup_context` [crates/ui-egui/src/lib.rs:143-146](). Commands, whether engine-related or UI-specific, are executed through `SheetApp::run` [crates/ui-egui/src/lib.rs:149-157](). Errors from command execution are handled by `run_or_alert`, which can display toasts or message boxes [crates/ui-egui/src/lib.rs:160-167]().

Title: "SheetApp" Lifecycle
```mermaid
graph TD
    A[SheetApp::new] --> B{Initialize Session & Services};
    B --> C{Setup egui Context};
    C --> D{Event Loop};
    D -- User Input / Control Request --> E{SheetApp::run(id, params)};
    E -- UI-only Command --> F{run_ui_command};
    E -- Engine Command --> G{session.run(id, params)};
    F -- Updates UiState / Dialogs --> D;
    G -- Handles UiRequest --> H{after_engine};
    H -- Updates UI based on engine state --> D;
    E -- Error --> I{run_or_alert};
    I -- Displays Toast / Message Box --> D;
```
Sources: [crates/ui-egui/src/lib.rs:91-112](), [crates/ui-egui/src/lib.rs:114-115](), [crates/ui-egui/src/lib.rs:143-146](), [crates/ui-egui/src/lib.rs:149-157](), [crates/ui-egui/src/lib.rs:160-167]()

## Grid Rendering & Interaction

The `grid` module is responsible for rendering the spreadsheet grid and handling user interactions within it [crates/ui-egui/src/lib.rs:15-15](). This includes managing the geometry of cells, virtualized painting of quadrants, handling frozen panes, and processing drag states. Keyboard input for navigation and editing is also managed here. The `GridState` struct holds various UI-specific settings related to grid appearance, such as last used border, fill, and font colors [crates/ui-egui/src/lib.rs:127-132]().

For details, see [Grid Rendering & Interaction](#5.2).

## Formula Editing & Formula Bar

The `formula_bar` and `editor` modules manage the formula editing experience [crates/ui-egui/src/lib.rs:13-14](), [crates/ui-egui/src/lib.rs:14-14](). This includes the formula bar itself, the in-cell editor, and features like "point mode" for selecting cell ranges, autocomplete suggestions, and reference coloring. The `EditState` struct within `SheetApp` tracks the current state of the formula editor [crates/ui-egui/src/lib.rs:95-95]().

For details, see [Formula Editing & Formula Bar](#5.3).

## Ribbon, Tabs, Panes and Icons

The `ribbon` module implements the command surface, similar to Excel's ribbon interface [crates/ui-egui/src/lib.rs:19-19](). This includes various tabs and controls for executing commands. The `tabs` and `panes` modules manage sheet tabs and task panes (e.g., for comments, watch windows, selection details, or chart formatting) [crates/ui-egui/src/lib.rs:17-17](), [crates/ui-egui/src/lib.rs:20-20](). The `icons` module provides the icon set used throughout the UI [crates/ui-egui/src/lib.rs:16-16](). The `UiState` struct stores preferences related to the ribbon, such as the active tab and its collapsed state [crates/ui-egui/src/lib.rs:38-39]().

For details, see [Ribbon, Tabs, Panes and Icons](#5.4).

## UI Testing & Snapshots

The `gridcraft-ui-egui` crate utilizes `egui_kittest` for interaction tests and visual snapshot testing [crates/ui-egui/Cargo.toml:21-21](). This allows for verifying UI behavior and appearance across changes. Snapshots are also used to generate documentation screenshots, ensuring visual consistency and correctness. The `control::Shots` field within `SheetApp` is related to managing these snapshots [crates/ui-egui/src/lib.rs:108-108]().

For details, see [UI Testing & Snapshots](#5.5).

Title: `gridcraft-ui-egui` Module Overview
```mermaid
graph TD
    subgraph "gridcraft-ui-egui"
        A[SheetApp] --> B(UiState);
        A --> C(SheetView);
        A --> D(Services);
        A --> E(editor::EditState);
        A --> F(dialogs::Dialog);
        A --> G(grid::GridState);
        A --> H(control::Shots);

        subgraph "UI Subsystems"
            I[ribbon.rs] --> A;
            J[formula_bar.rs] --> A;
            K[grid.rs] --> A;
            L[tabs.rs] --> A;
            M[panes.rs] --> A;
            N[icons.rs];
            O[credits.rs];
            P[chartview.rs];
            Q[pivot_pane.rs];
            R[theme.rs];
            S[widgets.rs];
        end

        I --> N;
        J --> E;
        K --> G;
        L --> C;
        M --> P;
        M --> Q;
        A -- "Uses" --> I;
        A -- "Uses" --> J;
        A -- "Uses" --> K;
        A -- "Uses" --> L;
        A -- "Uses" --> M;
        A -- "Uses" --> N;
        A -- "Uses" --> O;
        A -- "Uses" --> P;
        A -- "Uses" --> Q;
        A -- "Uses" --> R;
        A -- "Uses" --> S;
    end

    subgraph "Dependencies"
        gridcraft_engine --> A;
        egui --> A;
        serde --> A;
        serde_json --> A;
        log --> A;
        image --> A;
        egui_kittest --> H;
    end
```
Sources: [crates/ui-egui/src/lib.rs:9-22](), [crates/ui-egui/src/lib.rs:36-44](), [crates/ui-egui/src/lib.rs:60-64](), [crates/ui-egui/src/lib.rs:67-77](), [crates/ui-egui/src/lib.rs:91-112](), [crates/ui-egui/Cargo.toml:12-21]()

---

