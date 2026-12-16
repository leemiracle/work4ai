<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/materialcraft · page 4 Engine and Session · fetched 2026-11-16 -->

# Engine and Session

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands.rs](crates/engine/src/commands.rs)
- [crates/engine/src/file_cmds.rs](crates/engine/src/file_cmds.rs)
- [crates/engine/src/inspect.rs](crates/engine/src/inspect.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/session.rs](crates/engine/src/session.rs)
- [crates/engine/tests/session.rs](crates/engine/tests/session.rs)
- [crates/ui-egui/src/explorer.rs](crates/ui-egui/src/explorer.rs)

</details>



## Purpose and Scope

The L3 Engine layer (`crates/engine`) orchestrates material authoring sessions, handling user intent dispatch, document modification tracking, undo/redo history through snapshots, file serialization, and output exports. It bridges the core data model (`crates/core`) and evaluation engine (`crates/eval`) with user interfaces, headless RPC runners, and AI agent control protocols. 

For detailed information on specific subsystems, consult the child pages:
- [Session State and Undo](#4.1)
- [Command Registry](#4.2)
- [File, Export and Linked Packages](#4.3)

Sources: `crates/engine/src/lib.rs:1-142` [crates/engine/src/lib.rs:1-141]()

---

## Session State and Undo

The central state container is the `Session` struct (`crates/engine/src/session.rs`), which maintains the active `Package`, graph navigation indices, node selections, 2D/3D viewport parameters, undo snapshots, and evaluation caches. Mutating operations are wrapped in transaction boundaries via `Session::edit` or `Session::edit_merged`, creating `Snapshot` instances to support transactional undo and redo tracking.

```mermaid
graph TD
    subcode["Natural Language Space"]
        UserUndo["User Undo/Redo Request"]
        Transaction["Edit Transaction"]
    end
    subentity["Code Entity Space"]
        Session["Session struct (crates/engine/src/session.rs)"]
        History["DocumentHistory (crates/engine/src/document_history.rs)"]
        Snapshot["Snapshot struct (crates/engine/src/snapshot.rs)"]
        Pkg["Package struct (crates/core)"]
    end

    UserUndo -->|"triggers"| History
    Transaction -->|"captures"| Snapshot
    Snapshot -->|"restores state into"| Pkg
    History -->|"manages stack of"| Snapshot
    Session -->|"contains"| History
    Session -->|"contains"| Pkg

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Title: Session State Entity Relationships*

Changes to graph topologies increment `Session::dirty` and invalidate the evaluation epochs (`Session::cook_epoch`), triggering background or synchronous re-cooks. Multiple open documents are managed within a document collection inside the session context.

For details, see [Session State and Undo](#4.1).

Sources: `crates/engine/src/session.rs:118-168` [crates/engine/src/session.rs:118-168](), `crates/engine/src/lib.rs:1-142` [crates/engine/src/lib.rs:1-141]()

---

## Command Registry

Every user-visible action, CLI invocation, network RPC, and MCP tool call is defined as a `CommandSpec` in the command registry (`crates/engine/src/commands.rs`). Commands encapsulate metadata (menus, keyboard shortcuts, parameter descriptions), a permission check (`enabled`), and an execution closure (`run`).

```mermaid
graph TD
    subcode["Natural Language Space"]
        UI["Egui UI Action / Shortcut"]
        CLI["CLI / MCP Tool Request"]
    end
    subentity["Code Entity Space"]
        Registry["command_specs() (crates/engine/src/commands.rs)"]
        Spec["CommandSpec struct"]
        Execute["execute() function"]
        Inspect["inspect::session() (crates/engine/src/inspect.rs)"]
    end

    UI -->|"invokes by ID"| Execute
    CLI -->|"invokes by ID"| Execute
    Execute -->|"looks up"| Registry
    Registry -->|"contains"| Spec
    Spec -->|"validates & runs"| SessionState["Session State"]
    Execute -->|"queries state via"| Inspect

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Title: Command Dispatch Architecture*

Commands span across graph editing, node manipulation, wire routing, material parameter adjustments, viewport configurations, folder hierarchies, resource imports, annotations, and package management. State inspections can be retrieved at any point via `inspect::session`, providing agents and UI panels with a complete JSON representation of the session state.

For details, see [Command Registry](#4.2).

Sources: `crates/engine/src/commands.rs:12-23` [crates/engine/src/commands.rs:12-23](), `crates/engine/src/commands.rs:100-112` [crates/engine/src/commands.rs:100-112](), `crates/engine/src/inspect.rs:7-98` [crates/engine/src/inspect.rs:7-98]()

---

## File, Export and Linked Packages

File IO and packaging operations are implemented in `crates/engine/src/file_cmds.rs`. This module handles opening and saving Substance Archive (`.sbs`) files alongside adjacent resources, as well as standalone MaterialCraft project archives (`.mcraft`).

The export pipeline cooks graphs at requested resolutions and color spaces (sRGB, linear, or raw), outputting bitmap formats like PNG, JPEG, TGA, BMP, WebP, EXR, or HDR. Furthermore, the engine manages linked package sources and asset dependencies, resolving external node libraries and embedded resources during evaluation.

For details, see [File, Export and Linked Packages](#4.3).

Sources: `crates/engine/src/file_cmds.rs:13-58` [crates/engine/src/file_cmds.rs:13-58](), `crates/engine/tests/session.rs:26-70` [crates/engine/tests/session.rs:26-70]()

---

