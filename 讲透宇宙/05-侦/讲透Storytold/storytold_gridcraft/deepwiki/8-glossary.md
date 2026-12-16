<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/gridcraft · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/model/src/features.rs](crates/model/src/features.rs)
- [crates/ui-egui/src/grid.rs](crates/ui-egui/src/grid.rs)

</details>



This page defines GridCraft-specific terms, concepts, and architectural components. It aims to provide a comprehensive reference for developers, explaining the implementation details, data flow, and key code entities associated with each term.

## Layering Tiers (L0-L7)

GridCraft's codebase is structured into distinct layering tiers (L0-L7) to enforce modularity, manage dependencies, and ensure the UI is swappable. This architecture is enforced by `cargo xtask layers` [AGENTS.md:38-38]().

*   **L0 (Core Primitives):** `crates/core` and `crates/numfmt`. Contains fundamental data structures like cell addresses, values, errors, and number formatting logic.
*   **L1 (Formula Language & Functions):** `crates/formula` and `crates/functions`. Handles formula parsing, AST generation, reference adjustment, and the standard function library.
*   **L2 (Workbook Model & Calc Engine):** `crates/model`, `crates/calc`, and `crates/xlsx`. Manages the workbook structure, sheet geometry, cell storage, styles, tables, and the calculation engine.
*   **L3 (Charting):** `crates/chart`. Provides toolkit-agnostic chart layout and sparkline rendering.
*   **L5 (Engine):** `crates/engine`. The core business logic layer, containing the `Session`, command registry, undo/redo, and feature catalog.
*   **L6 (UI & MCP):** `crates/ui-egui` and `crates/mcp`. The user interface implementation (using egui) and the MCP server for agent interaction.
*   **L7 (Applications):** `apps/*`. The top-level binaries for desktop, web, and CLI applications.

This layering ensures that lower layers have no knowledge of higher layers, preventing circular dependencies and promoting a clean separation of concerns. For example, `crates/engine` (L5) cannot depend on `crates/ui-egui` (L6).

```mermaid
graph TD
    L7[L7: Applications] --> L6
    L6[L6: UI & MCP] --> L5
    L5[L5: Engine] --> L3
    L3[L3: Charting] --> L2
    L2[L2: Workbook Model & Calc Engine] --> L1
    L1[L1: Formula Language & Functions] --> L0
    L0[L0: Core Primitives]

    subgraph L7_crates
        apps_gridcraft[apps/gridcraft]
        apps_gridcraft_web[apps/gridcraft-web]
        apps_gridcraft_cli[apps/gridcraft-cli]
    end

    subgraph L6_crates
        crates_ui_egui[crates/ui-egui]
        crates_mcp[crates/mcp]
    end

    subgraph L5_crates
        crates_engine[crates/engine]
    end

    subgraph L3_crates
        crates_chart[crates/chart]
    end

    subgraph L2_crates
        crates_model[crates/model]
        crates_calc[crates/calc]
        crates_xlsx[crates/xlsx]
    end

    subgraph L1_crates
        crates_formula[crates/formula]
        crates_functions[crates/functions]
    end

    subgraph L0_crates
        crates_core[crates/core]
        crates_numfmt[crates/numfmt]
    end

    L7 --> apps_gridcraft
    L7 --> apps_gridcraft_web
    L7 --> apps_gridcraft_cli

    L6 --> crates_ui_egui
    L6 --> crates_mcp

    L5 --> crates_engine

    L3 --> crates_chart

    L2 --> crates_model
    L2 --> crates_calc
    L2 --> crates_xlsx

    L1 --> crates_formula
    L1 --> crates_functions

    L0 --> crates_core
    L0 --> crates_numfmt
```
Sources: [AGENTS.md:38-38]()

## CommandSpec

A `CommandSpec` is a metadata structure that defines a user-visible action in GridCraft. Every action, from clicking a ribbon button to a keyboard shortcut, is represented by a `CommandSpec` [AGENTS.md:36-37](). It includes:

*   `id`: A unique identifier (e.g., `"home.bold"`, `"cell.set"`) [crates/engine/src/cmd/mod.rs:33-33]().
*   `label`: The display name for the command [crates/engine/src/cmd/mod.rs:34-34]().
*   `menu`: An array of strings indicating its placement in menus (e.g., `["Home", "Font"]`) [crates/engine/src/cmd/mod.rs:36-36]().
*   `shortcut`: Optional keyboard shortcut [crates/engine/src/cmd/mod.rs:37-37]().
*   `params`: A JSON string describing the expected parameters [crates/engine/src/cmd/mod.rs:38-38]().
*   `enabled`: A function that determines if the command is currently available [crates/engine/src/cmd/mod.rs:39-39]().
*   `run`: The function that executes the command's logic [crates/engine/src/cmd/mod.rs:40-40]().
*   `journal`: A boolean indicating if the command should be recorded in the journal [crates/engine/src/cmd/mod.rs:41-41]().
*   `undoable`: A boolean indicating if the command can be undone [crates/engine/src/cmd/mod.rs:42-42]().

All `CommandSpec` instances are registered in `crates/engine/src/cmd/mod.rs` via the `command_specs()` function [crates/engine/src/cmd/mod.rs:104-125](). The `Session::execute` method is the entry point for running any command [crates/engine/src/lib.rs:5-5]().

```mermaid
graph TD
    A[User Interaction] --> B{Session::execute(command_id, params)}
    B --> C{find_command(command_id)}
    C --> D[CommandSpec]
    D -- "enabled()" --> E{Check if Enabled}
    E -- "Ok" --> F[Run command logic: "run()"]
    E -- "Err" --> G[Return Disabled Error]
    F --> H[Update Workbook State]
    F --> I[Record in Journal (if journal=true)]
    F --> J[Push to Undo Stack (if undoable=true)]
    H --> K[UI Updates]
    J --> L[Redo Stack Cleared]

    subgraph CommandSpec_Fields
        D_id["id: 'home.bold'"]
        D_label["label: 'Bold'"]
        D_menu["menu: ['Home', 'Font']"]
        D_shortcut["shortcut: 'Ctrl+B'"]
        D_params["params: '{ "range": "A1" }'"]
        D_enabled["enabled: fn(&Session) -> Result<(), String>"]
        D_run["run: fn(&mut Session, &Json) -> Result<Json>"]
        D_journal["journal: true"]
        D_undoable["undoable: true"]
    end

    D_id --- D
    D_label --- D
    D_menu --- D
    D_shortcut --- D
    D_params --- D
    D_enabled --- D
    D_run --- D
    D_journal --- D
    D_undoable --- D
```
Sources: [crates/engine/src/cmd/mod.rs:32-43](), [crates/engine/src/cmd/mod.rs:104-125](), [crates/engine/src/lib.rs:5-5]()

## Session

The `Session` struct [crates/engine/src/lib.rs:190-203]() is the central state manager for the GridCraft engine. It holds all open workbooks (`docs`), the currently active workbook (`active`), the clipboard content, user preferences (`prefs`), the current editing mode (`mode`), a journal of executed commands, and UI requests.

Key responsibilities of `Session`:

*   **Document Management:** Manages a collection of `DocState` instances, each representing an open workbook [crates/engine/src/lib.rs:209-211]().
*   **Command Execution:** Provides the `execute` method, which is the single entry point for all commands [crates/engine/src/lib.rs:5-5]().
*   **Undo/Redo:** Manages the undo and redo stacks within each `DocState` [crates/engine/src/lib.rs:89-90]().
*   **Clipboard:** Stores data for copy/cut/paste operations [crates/engine/src/lib.rs:184-184]().
*   **Preferences:** Holds user-configurable settings [crates/engine/src/lib.rs:185-185]().
*   **UI Communication:** Collects `UiRequest`s to be processed by the frontend [crates/engine/src/lib.rs:188-188]().

```mermaid
graph TD
    A[User Action (UI/CLI/MCP)] --> B{Session::execute(command_id, params)}
    B --> C[Find CommandSpec]
    C --> D{CommandSpec::run()}
    D --> E[Modify DocState (Workbook, Selection)]
    E --> F[Update Session State (Clipboard, Mode, Journal)]
    E --> G[Generate UiRequest (e.g., Dialog, Message)]
    F --> H[Push HistoryEntry to DocState::undo]
    G --> I[Session::ui_requests]
    H --> J[DocState::redo Cleared]

    subgraph Session_Struct
        S_docs["docs: Vec<DocState>"]
        S_active["active: usize"]
        S_clipboard["clipboard: Option<Clipboard>"]
        S_prefs["prefs: Prefs"]
        S_mode["mode: Mode"]
        S_journal["journal: Vec<(String, Json)>"]
        S_ui_requests["ui_requests: Vec<UiRequest>"]
    end

    S_docs --- B
    S_active --- B
    S_clipboard --- F
    S_prefs --- F
    S_mode --- F
    S_journal --- F
    S_ui_requests --- G
```
Sources: [crates/engine/src/lib.rs:190-203](), [crates/engine/src/lib.rs:209-211](), [crates/engine/src/lib.rs:5-5](), [crates/engine/src/lib.rs:89-90](), [crates/engine/src/lib.rs:184-184](), [crates/engine/src/lib.rs:185-185](), [crates/engine/src/lib.rs:188-188]()

## Point Mode

Point mode is an interactive editing state in the UI where a user is building a formula by selecting cells or ranges directly on the grid. When in point mode, clicking or dragging on the grid inserts cell references into the formula bar instead of changing the active cell.

The `Mode` enum in `crates/engine/src/lib.rs` defines `Point` as one of the possible in-cell edit modes [crates/engine/src/lib.rs:82-83](). The UI (`crates/ui-egui`) handles the visual feedback and logic for point mode, such as coloring selected references [crates/ui-egui/src/editor.rs:15-15]().

Sources: [crates/engine/src/lib.rs:82-83](), [crates/ui-egui/src/editor.rs:15-15]()

## Spill Range

A spill range refers to the area on a worksheet where a dynamic array formula expands its results. When a formula returns multiple values (e.g., using `SEQUENCE`, `FILTER`, or custom LAMBDA functions), these values "spill" into adjacent cells. GridCraft's calculation engine (`crates/calc`) supports dynamic arrays and spilling. The UI (`crates/ui-egui`) is responsible for rendering these spilled ranges correctly.

Sources: [README.md:88-89]()

## LineIndex

`LineIndex` is a data structure used in `crates/model` and `crates/ui-egui` to efficiently manage variable row heights and column widths. It stores prefix sums of line dimensions (heights or widths), allowing for fast lookup of the pixel position of a given row/column index, or the row/column index at a given pixel position. This is crucial for the virtualized grid rendering in the UI.

The `Geo` struct in `crates/ui-egui/src/grid.rs` uses `LineIndex` for both rows (`ri`) and columns (`ci`) to calculate positions and dimensions on the screen, especially when dealing with frozen panes and scrolling [crates/ui-egui/src/grid.rs:112-113](). The `LineIndex::new` constructor builds the prefix sums [crates/ui-egui/src/grid.rs:121-122](), and methods like `start()` and `at()` are used for conversions [crates/ui-egui/src/grid.rs:133-137](), [crates/ui-egui/src/grid.rs:157-171]().

Sources: [crates/ui-egui/src/grid.rs:112-113](), [crates/ui-egui/src/grid.rs:121-122](), [crates/ui-egui/src/grid.rs:133-137](), [crates/ui-egui/src/grid.rs:157-171]()

## Control Channel

The control channel is a JSON-based communication interface that allows external agents to interact with a running GridCraft instance. It operates over a TCP socket (e.g., `127.0.0.1:7979`) and accepts JSON-line messages. Agents can send commands (e.g., `{"id":1,"method":"engine.execute","params":{"command":"cell.set","params":{"cell":"B2","input":"=SUM(A1:A9)"}}}`) and receive responses.

This mechanism enables programmatic control of GridCraft, making every UI action scriptable [AGENTS.md:44-45](). The `crates/ui-egui/src/control.rs` module handles the control channel protocol.

Sources: [AGENTS.md:44-45]()

## MCP Tools

MCP (Multi-Craft Protocol) tools refer to a set of utilities and a server within the `crates/mcp` crate that provide agent-native interfaces to GridCraft. This includes:

*   **MCP Server:** A server that exposes GridCraft's functionality to external agents, often using the control channel protocol.
*   **Headless Operation:** The ability to run GridCraft logic without a graphical user interface, useful for automation and scripting.
*   **CLI Integration:** The `gridcraft-cli` application can act as an MCP client or expose MCP-like functionality directly [AGENTS.md:47-47]().

The MCP system is designed to make GridCraft fully agent-drivable, meaning any action a user can perform through the UI can also be automated by an external program [README.md:93-94]().

Sources: [AGENTS.md:47-47](), [README.md:93-94]()

## Clean-Room

"Clean-room" refers to the development methodology used for GridCraft, meaning it is a reimplementation of Microsoft Excel without any direct copying or reverse-engineering of Microsoft's proprietary code or assets. Developers are allowed to *observe* Excel's behavior (black-box testing) but must never inspect its internal code or use its copyrighted assets.

This principle is a strict non-negotiable rule for GridCraft development [AGENTS.md:33-35](). It ensures that the codebase is entirely original and free from intellectual property infringement.

Sources: [README.md:13-13](), [AGENTS.md:33-35]()

## Parity

Parity, in the context of GridCraft, refers to the goal of matching the features, behavior, and compatibility of Microsoft Excel. This includes:

*   **Feature Parity:** Implementing the same functions, commands, conditional formatting rules, charting capabilities, etc., as Excel [README.md:81-90]().
*   **File Format Parity:** Ensuring that XLSX files can be round-tripped (read and written) without loss of data or formatting [README.md:84-86]().
*   **Behavioral Parity:** Replicating Excel's exact calculation rules, error handling, and UI interactions.

The `cargo xtask parity` command is used to regenerate `docs/parity.md` from `crates/engine/src/catalog.rs`, which tracks the implementation status of various Excel features [AGENTS.md:53-53]().

Sources: [README.md:81-90](), [README.md:84-86](), [AGENTS.md:53-53]()

## CoW Workbook (Copy-on-Write Workbook)

A CoW (Copy-on-Write) workbook is an optimization strategy used in GridCraft's `crates/model` to make undo/redo operations very efficient. Instead of creating a full copy of the entire workbook for each undo snapshot, only the parts that are modified are copied. Unchanged parts are shared between different versions of the workbook using `Arc` (atomic reference counting).

This approach makes "undo snapshots nearly free" [README.md:91-91](), as it avoids expensive deep copies of large data structures. The `DocState` struct in `crates/engine/src/lib.rs` holds `Arc<Workbook>` instances for the current workbook (`wb`) and saved state (`saved`), facilitating this CoW behavior [crates/engine/src/lib.rs:87-88](), [crates/engine/src/lib.rs:108-108]().

Sources: [README.md:91-91](), [crates/engine/src/lib.rs:87-88](), [crates/engine/src/lib.rs:108-108]()

## AppImage/zsync

**AppImage** is a universal Linux package format that allows applications to run on various distributions without needing to be installed in the traditional sense. An AppImage bundles the application and all its dependencies into a single executable file.

**zsync** is a file transfer program that allows for efficient partial downloads of files. When used with AppImages, `zsync` enables users to download only the changed parts of an updated AppImage, rather than the entire file, saving bandwidth and time.

GridCraft uses AppImage for Linux distribution, and `zsync` is likely employed for efficient updates of these packages. This is part of the multi-platform packaging strategy [7.3. Platform Packaging]().

Sources: [7.3. Platform Packaging]()

## WiX UpgradeCode

The **WiX Toolset** is a set of tools that build Windows installation packages from XML source code.

The **UpgradeCode** is a GUID (Globally Unique Identifier) that uniquely identifies a family of related products or versions of the same product. In WiX, it's used to ensure that when a new version of an application is installed, it correctly upgrades or replaces previous versions, rather than installing side-by-side or causing conflicts. It's a critical component for managing software updates on Windows.

GridCraft uses WiX for its Windows MSI installer [7.3. Platform Packaging](), and the `UpgradeCode` would be a key part of its installer configuration to handle upgrades correctly.

Sources: [7.3. Platform Packaging]()