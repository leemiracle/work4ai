<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/vectorcraft · page 3 Engine and Command System · fetched 2026-11-16 -->

# Engine and Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/ui-egui/src/dialogs/mod.rs](crates/ui-egui/src/dialogs/mod.rs)
- [crates/ui-egui/src/io.rs](crates/ui-egui/src/io.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/panels/mod.rs](crates/ui-egui/src/panels/mod.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/mcp.md](docs/mcp.md)

</details>



The `vectorcraft-engine` crate serves as the core orchestration layer for VectorCraft [crates/engine/src/lib.rs:1-7](). It provides the centralized execution engine that drives user interfaces, command-line tools, Model Context Protocol (MCP) servers, and control protocol connections [crates/engine/src/lib.rs:3-6](). Every user-facing mutation or query flows through a unified session state (`Session`) and a global command registry [crates/engine/src/lib.rs:3-6]().

---

## 3.1. Session, History and Execution Pipeline

The execution pipeline governs document state management, transaction isolation, undo/redo history tracking, and panic recovery [crates/engine/src/lib.rs:46-48](). At the center of this pipeline is `DocState`, which tracks the active copy-on-write document tree (`Arc<Document>`), active selection, revisions, and active editing layers [crates/engine/src/lib.rs:91-141]().

Command execution is guarded by robust error handling and panic protection (`run_guarded`), ensuring that if an internal command bug triggers a panic, the document state automatically rolls back to its pre-execution snapshot [crates/engine/src/lib.rs:46-48](). Interactive drags and slider modifications utilize `Interaction` previews, allowing real-time canvas updates without committing permanent history entries until the gesture concludes.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        A["UserActionOrAgentCommand"] --> B["CommandDispatch"]
    end
    subgraph Code_Entity_Space ["Code Entity Space"]
        B --> C["Session::execute"]
        C --> D["run_guarded"]
        D --> E["DocState"]
        E --> F["History::undo"]
    end
    style Natural_Language_Space fill:none,stroke:none
    style Code_Entity_Space fill:none,stroke:none
```
> **Figure 3.1**: Command execution mapping from user actions through `Session::execute` and `run_guarded` into `DocState` updates.

For deep technical details on session management, transaction wrappers, journal recording, and the inspection API, see [Session, History and Execution Pipeline](#3.1).

Sources: `crates/engine/src/lib.rs:1-141]()`

---

## 3.2. Command Registry and Specs

VectorCraft implements a declarative command system where every action—from file operations to appearance modifications—is represented by a stable string ID (e.g., `object.group`, `shape.rectangle`) paired with JSON-formatted parameters [crates/engine/src/lib.rs:3-6](), [crates/engine/src/cmd/mod.rs:90-104]().

Each action is defined via `CommandSpec`, which encapsulates human-readable labels, menu paths, default keyboard shortcuts, parameter documentation, enablement predicates (`Enabled`), and execution callbacks (`Run`) [crates/engine/src/cmd/mod.rs:90-104](). The global command inventory aggregates modules across the entire engine layer and exposes metadata for UI command palettes, context menus, and automation protocols [crates/engine/src/cmd/mod.rs:171-214]().

For details on parameter parsing helpers, enablement predicates, menu command binding, and `command.batch`, see [Command Registry and Specs](#3.2).

Sources: `crates/engine/src/cmd/mod.rs:90-214]()`

---

## 3.3. Editing Command Families

Commands are partitioned into distinct functional modules under `crates/engine/src/cmd/` [crates/engine/src/cmd/mod.rs:3-78](). These families separate domain-specific logic such as object manipulation, path operations, styling, raster effects, and preferences management [crates/engine/src/cmd/mod.rs:175-214]().

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        SL["SelectAndEditCommands"] --> CM["CommandModuleRegistry"]
    end
    subgraph Code_Entity_Space ["Code Entity Space"]
        CM --> OM["cmd::object::specs"]
        CM --> SM["cmd::select::specs"]
        CM --> AP["cmd::appearance::specs"]
        CM --> FL["cmd::flatten::specs"]
    end
    style Natural_Language_Space fill:none,stroke:none
    style Code_Entity_Space fill:none,stroke:none
```
> **Figure 3.2**: Modular command decomposition linking logical editing domains to concrete submodule specification functions.

For detailed breakdowns of object, selection, edit, clipboard, paint, gradient, appearance, style, flatten, slices, overprint, and preference command modules, see [Editing Command Families](#3.3).

Sources: `crates/engine/src/cmd/mod.rs:1-78]()`

---

## 3.4. Interactive Tools

The `vectorcraft-tools` crate provides the interactive pointer and gesture handling layer [crates/engine/src/lib.rs:21-30](). Tools implement state machines that interpret raw mouse, tablet, and keyboard events into structured `Action` transactions [crates/engine/src/lib.rs:3-6]().

Tools interact directly with the engine session to generate live previews during drag gestures, reducing pointer overhead and unifying tool behavior across the desktop application, web assembly build, and automation pipelines [crates/engine/src/lib.rs:3-6]().

For details on the `Tool` trait, pointer event state machines, transaction models, and specific tools (selection, direct selection, text, transform, distort, liquify, puppet, eyedropper, wand, and guides), see [Interactive Tools](#3.4).

Sources: `crates/engine/src/lib.rs:21-30]()`

---

