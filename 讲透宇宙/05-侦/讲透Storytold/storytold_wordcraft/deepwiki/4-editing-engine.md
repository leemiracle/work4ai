<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/wordcraft · page 4 Editing Engine · fetched 2026-11-16 -->

# Editing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/table.rs](crates/doc/src/table.rs)
- [crates/engine/src/cmd/column.rs](crates/engine/src/cmd/column.rs)
- [crates/engine/src/cmd/edit.rs](crates/engine/src/cmd/edit.rs)
- [crates/engine/src/cmd/file.rs](crates/engine/src/cmd/file.rs)
- [crates/engine/src/cmd/table.rs](crates/engine/src/cmd/table.rs)
- [crates/engine/src/io.rs](crates/engine/src/io.rs)
- [crates/engine/src/io_ext.rs](crates/engine/src/io_ext.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/session.rs](crates/engine/src/session.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)

</details>



The `wordcraft-engine` crate serves as the central operational layer of WordCraft, managing editing sessions, command execution, undo/redo history, state coordination, and file persistence. It connects external frontends—such as the egui desktop app, web interface, CLI, and MCP servers—with the core document model (`wordcraft-doc`) and layout engine (`wordcraft-layout`) [crates/engine/src/lib.rs:1-6](). 

Everything in the editing environment is modeled as a command, ensuring that user actions, macro recordings, scriptable CLI invocations, and agent tools share an identical execution path [crates/engine/src/lib.rs:3-6](). For deep technical details, refer to the child pages below:
- [Session, Selection and Undo History](#4.1) — Session struct, ViewState, Selection, snapshots/checkpointing, macro recording, protection, layout caching.
- [Command Catalog and Dispatch](#4.2) — Command specs, ids, shortcuts, catalog.rs, cmd/mod dispatch, hostile-params safety and test harness.
- [File I/O and Sample Documents](#4.3) — engine io.rs/io_ext.rs load & save paths, format dispatch, file access roots, sample document generator, file/view commands.
- [Language Packs, Recovery and Printing](#4.4) — proof.packs catalog/download backends and consent model, autosave/crash recovery store, print pipeline across engine, UI and native spoolers.

Diagram: Session Command Dispatch Pipeline
```mermaid
graph TD
    UI["Frontend / egui / MCP"] -->|Calls run()| Sess["Session [crates/engine/src/session.rs:48-134]"]
    Sess --> Reg["Registry [crates/engine/src/lib.rs:141-173]"]
    Reg --> Spec["CommandSpec [crates/engine/src/lib.rs:97-111]"]
    Spec --> Doc["Document [crates/doc]"]
    Sess --> Cache["LayoutCache [crates/layout]"]
```
*Sources: [crates/engine/src/session.rs:48-134](), [crates/engine/src/lib.rs:97-173]()*

---

## Session, Selection and Undo History

The editing session is encapsulated by the `Session` struct, which maintains the active `Document`, cursor `Selection`, view configuration (`ViewState`), clipboard buffers, and layout caches [crates/engine/src/session.rs:48-116](). Selections track an anchor and a focus position to define a range or a collapsed caret [crates/engine/src/session.rs:33-33](). 

Undo and redo histories are managed via internal checkpoint structures (`Undo`) up to a maximum depth defined by `UNDO_LIST_MAX` [crates/engine/src/session.rs:33-33](). Continuous typing is coalesced automatically, while dragging actions utilize delta joining to optimize memory overhead [crates/engine/src/session.rs:98-117](). 

For full implementation details on view states, checkpoint mechanics, layout caching, and macro recording, see [Session, Selection and Undo History](#4.1).

*Sources: [crates/engine/src/session.rs:33-117]()*

---

## Command Catalog and Dispatch

The engine operates on a strict design tenet: **Everything is a command** [crates/engine/src/lib.rs:3-6](). Every user-facing action is defined as a `CommandSpec` possessing a stable string ID (e.g., `format.bold`, `insert.table`), a human-readable label, ribbon or menu categorization, portable keyboard shortcuts, and parameter schemas [crates/engine/src/lib.rs:97-111](). 

Command lookup and dispatch are coordinated by the `Registry` structure [crates/engine/src/lib.rs:141-173](). The `p` utility submodule provides robust, safe parameter extraction helpers (such as `p::str`, `p::f32`, and `p::req_str`) to guard against malformed payload inputs from control channels or AI agents [crates/engine/src/lib.rs:175-189]().

Diagram: Command Parsing and Execution Path
```mermaid
graph TD
    Input["JSON / Shortcut / UI Action"] --> Dispatch["Session::run()"]
    Dispatch --> RegLook["Registry::get() [crates/engine/src/lib.rs:154-156]"]
    RegLook --> SpecRun["CommandSpec::run [crates/engine/src/lib.rs:110]"]
    SpecRun --> ParamExt["p::req_str / p::f32 [crates/engine/src/lib.rs:181-188]"]
    ParamExt --> Mutate["Modify Document / State"]
```
*Sources: [crates/engine/src/lib.rs:110-188]*

For details on individual command modules, shortcut bindings, parameter safety wrappers, and testing harnesses, see [Command Catalog and Dispatch](#4.2).

*Sources: [crates/engine/src/lib.rs:3-189]()*

---

## File I/O and Sample Documents

File loading and serialization are managed within the engine's I/O modules (`io.rs` and `io_ext.rs`), handling format dispatching across WordprocessingML (DOCX), legacy formats (`wordcraft-docbin`), plain text, and layout inspection dumps [crates/engine/src/io.rs:9-34](), [crates/engine/src/io_ext.rs:7-44](). The engine also embeds a sample document generator (`sample.rs`) capable of instantiating rich, multi-section pre-styled documents with tables, callouts, and images to facilitate immediate testing and user onboarding [crates/engine/src/lib.rs:24-24]().

Diagram: Format Dispatch and I/O Routing
```mermaid
graph TD
    Load["open_bytes() [crates/engine/src/io.rs:146-148]"] --> Ext["ext_of() [crates/engine/src/io.rs:42-45]"]
    Ext --> Docx["wordcraft_docx [crates/engine/src/io_ext.rs:9]"]
    Ext --> DocBin["wordcraft_docbin [crates/engine/src/io_ext.rs:10]"]
    Ext --> Formats["wordcraft_formats [crates/engine/src/io_ext.rs:14]"]
    Docx --> Doc["Document [crates/doc]"]
    DocBin --> Doc
    Formats --> Doc
```
*Sources: [crates/engine/src/io.rs:42-148](), [crates/engine/src/io_ext.rs:7-21]()*

For comprehensive coverage of load/save pipelines, format auto-detection, sample generation routines, and file-related commands, see [File I/O and Sample Documents](#4.3).

*Sources: [crates/engine/src/io.rs:9-34](), [crates/engine/src/io_ext.rs:7-44]()*

---

## Language Packs, Recovery and Printing

The engine coordinates localized proofing catalogs, download backends, and consent models via `wordcraft-proof` integration (`packs.rs`) [crates/engine/src/lib.rs:19-19](). Crash resilience and autosave states are managed through the recovery store (`recovery.rs`) [crates/engine/src/lib.rs:22-22](), ensuring that uncommitted editing increments are periodically checkpointed to disk. Furthermore, the print pipeline (`print.rs`) bridges core layout output across the engine, UI rendering, and native spoolers [crates/engine/src/lib.rs:21-21]().

For details on proofing dictionaries, consent flows, crash recovery routines, and print pipelines, see [Language Packs, Recovery and Printing](#4.4).

*Sources: [crates/engine/src/lib.rs:19-22]()*

---

