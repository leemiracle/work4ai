<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/gridcraft · page 3 Engine & Command System · fetched 2026-11-16 -->

# Engine & Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/model/src/features.rs](crates/model/src/features.rs)
- [docs/parity.md](docs/parity.md)

</details>



The engine and command system (`crates/engine`) serves as the central orchestration layer for GridCraft. It provides the core application state management (`Session`), a unified command registry (`CommandSpec`), undo/redo history tracking, feature parity tracking, and helper modules for data editing, selection, clipboard operations, and domain features `[crates/engine/src/lib.rs:1-19]()`. Every user-visible action—whether originating from the egui frontend, a CLI invocation, an automation script, or an MCP agent—is expressed as a command with a stable identifier and JSON parameters routed through `Session::execute` `[crates/engine/src/lib.rs:3-5]()`.

```mermaid
graph TD
    UserAction["User Action / RPC"] --> SessionExecute["Session::execute"]
    SessionExecute --> CommandLookup["find_command"]
    CommandLookup --> CommandSpec["CommandSpec Run Fn"]
    CommandSpec --> WorkbookModel["Workbook / Calc Engine"]
    
    classDef default stroke:#000,fill:none;
```
*Sources: [crates/engine/src/lib.rs:1-5](), [crates/engine/src/cmd/mod.rs:28-43]()*

---

## 3.1 Session, Commands and Catalog

The `Session` struct manages open documents (`DocState`), clipboard state (`Clipboard`), active views, preferences (`Prefs`), and journaling `[crates/engine/src/lib.rs:181-203]()`. Commands are defined via `CommandSpec` in `crates/engine/src/cmd/` and contain metadata such as menu placement, keyboard shortcuts, enablement functions, and execution handlers `[crates/engine/src/cmd/mod.rs:32-43]()`. 

The system tracks feature parity against Microsoft Excel by declaring commands in `catalog.rs`, which drives automated documentation generation like `docs/parity.md` via `cargo xtask parity` `[docs/parity.md:1-7]()`. Clipboard, range selection, fill handles, and sorting helpers reside as foundational engine utilities supporting higher-level editing `[crates/engine/src/lib.rs:9-18]()`.

For full technical details, see [Session, Commands and Catalog](#3.1).

*Sources: [crates/engine/src/lib.rs:181-203](), [crates/engine/src/cmd/mod.rs:32-43](), [docs/parity.md:1-7]()*

---

## 3.2 Editing, Formatting and Insert Commands

Editing, formatting, and insertion tasks are partitioned into dedicated command modules under `crates/engine/src/cmd/` `[crates/engine/src/cmd/mod.rs:4-19]()`. These modules handle standard cell mutations, font and cell formatting, structural modifications (inserting or deleting rows, columns, and sheets), and view adjustments `[crates/engine/src/cmd/mod.rs:4-19]()`.

Additionally, the engine incorporates vector drawing and digital ink tools (`crates/engine/src/cmd/draw.rs`), specialized shape and chart insertion logic, and interactive object manipulation primitives [crates/engine/src/cmd/mod.rs:5](). These enable both traditional spreadsheet layouts and freeform sketching or rich content embedding.

For full technical details, see [Editing, Formatting and Insert Commands](#3.2).

```mermaid
graph TD
    CmdModule["crates/engine/src/cmd/mod.rs"] --> EditCmd["edit.rs"]
    CmdModule --> FormatCmd["format.rs"]
    CmdModule --> InsertCmd["insert.rs"]
    CmdModule --> DrawCmd["draw.rs"]
    
    EditCmd --> CellMut["Cell Mutation & Fill"]
    FormatCmd --> StyleApply["Styles & Formatting"]
    InsertCmd --> ObjectAdd["Charts, Shapes & Tables"]
    DrawCmd --> InkEngine["Pen, Eraser & Lasso"]
    
    classDef default stroke:#000,fill:none;
```
*Sources: [crates/engine/src/cmd/mod.rs:4-19]()*

---

## 3.3 Data Analysis: Pivot, What-If, Review

Advanced analytical capabilities are implemented across dedicated subsystems in `crates/engine/src/` `[crates/engine/src/lib.rs:9-19]()`. The pivot engine (`pivot.rs`) computes multi-dimensional aggregations and layout tables, while what-if analysis handlers execute goal-seeking and scenario management.

Review and inspection workflows encompass spelling correction, comments management, workbook protection, spreadsheet auditing, printing configurations, and export helpers `[crates/engine/src/cmd/mod.rs:12-19]()`. These subsystems coordinate closely with the calculation engine and workbook model to ensure integrity during complex analysis tasks.

For full technical details, see [Data Analysis: Pivot, What-If, Review](#3.3).

*Sources: [crates/engine/src/lib.rs:9-19](), [crates/engine/src/cmd/mod.rs:12-19]()*

---

