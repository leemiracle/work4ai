<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/filmcraft · page 2 Engine Core · fetched 2026-11-16 -->

# Engine Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands.rs](crates/engine/src/commands.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/sequence_inspect_tests.rs](crates/engine/src/sequence_inspect_tests.rs)
- [crates/engine/src/timeline_move_tests.rs](crates/engine/src/timeline_move_tests.rs)
- [docs/agents.md](docs/agents.md)
- [docs/control-protocol.md](docs/control-protocol.md)

</details>



The engine core provides the headless backend of FilmCraft, managing the project state, command dispatch, undo history, persistence, time structures, and user input mapping. Every user-visible action, UI button, timeline gesture, CLI subcommand, and AI agent call passes through a unified execution pipeline centered on the engine façade [crates/engine/src/lib.rs:1-12]().

For detailed information, refer to the child pages:
- [Command Registry & Session::execute](#2.1)
- [Project Document Model](#2.2)
- [Persistence, Autosave & Recovery](#2.3)
- [Time Model](#2.4)
- [Keyboard Shortcuts & Presets](#2.5)

---

## Session and Command Dispatch

The engine core centers around the `Session` struct, which maintains the active project state, timeline selections, tool modes, and undo history. User actions and automation scripts invoke functionality exclusively through a uniform command pattern (`Session::execute`), decoupling the underlying video editing operations from frontend frameworks like `ui-egui` or external automation drivers [crates/engine/src/lib.rs:1-12]().

Each action is defined by a stable string identifier (e.g., `sequence.addEdit`, `timeline.trim`, `markers.markIn`) backed by a metadata structure called `CommandSpec` [crates/engine/src/commands.rs:22-36](). The command registry exposes metadata including menu paths, default shortcuts, parameter documentation schemas, enablement predicates, and execution closures [crates/engine/src/commands.rs:22-36]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["User Click / AI Agent Call"] --> B["Command ID & JSON Params"]
    end
    subgraph "Code Entity Space"
      B --> C["Session::execute"]
      C --> D["crates::commands::find"]
      D --> E["CommandSpec::enabled"]
      E --> F["CommandSpec::run"]
      F --> G["Arc<Project> Mutation"]
    end
```
*Figure 1: Mapping user requests and agent commands to the engine execution pipeline.*

Sources: `crates/engine/src/lib.rs:1-12()`, `crates/engine/src/commands.rs:22-36()`

---

## Copy-on-Write Project Model & Undo History

To make edit operations both performant and fully undoable, the document model is encapsulated within an `Arc<Project>` [crates/engine/src/lib.rs:8-10](). Edits operate via copy-on-write (CoW) semantics. When a command modifies a project, untouched sub-trees or assets share references, avoiding deep allocations.

The undo history retains whole-project snapshots in a lightweight manner due to this structural sharing. Because state transitions are pure transformations from one `Arc<Project>` to another via `Session::execute`, branching history, undo, and redo actions execute with minimal latency.

```mermaid
graph TD
    subgraph "State Management"
        H["Session History"] --> S1["Arc<Project> v1"]
        H --> S2["Arc<Project> v2"]
        S2 --> P1["Project Data"]
        S2 --> P2["Shared Immutable Bins & Media"]
    end
```
*Figure 2: Structural sharing and undo snapshot management within `Session`.*

For details on the document structure containing bins, sequences, tracks, track items, effects, and keyframed parameters, see [Project Document Model](#2.2).

Sources: `crates/engine/src/lib.rs:8-10()`

---

## Subsystem Overviews and Child Links

The engine core integrates several specialized subsystems responsible for persistence, temporal calculations, format serialization, and keyboard interactions:

- **Persistence, Autosave & Recovery**: Manages serialization of the `.fcproj` project format envelope, schema migrations, atomic file writes via temporary files and `fsync`, autosave daemons, and crash recovery journaling. For details, see [Persistence, Autosave & Recovery](#2.3).
- **Time Model**: Defines foundational primitives such as the `Tick` base unit, frame rates, timecode parsing utilities, and mathematical bounds for geometry and color. For details, see [Time Model](#2.4).
- **Keyboard Shortcuts & Presets**: Resolves user key combinations, loads keyboard preset configurations, maps shortcuts to command IDs, and dispatches clip operations and tools. For details, see [Keyboard Shortcuts & Presets](#2.5).

Sources: `crates/engine/src/lib.rs:13-52()`

---

