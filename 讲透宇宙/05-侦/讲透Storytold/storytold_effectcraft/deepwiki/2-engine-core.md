<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/effectcraft · page 2 Engine Core · fetched 2026-11-16 -->

# Engine Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands/mod.rs](crates/engine/src/commands/mod.rs)
- [crates/engine/src/commands/stubs.rs](crates/engine/src/commands/stubs.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/host/Cargo.toml](crates/host/Cargo.toml)
- [crates/host/src/lib.rs](crates/host/src/lib.rs)
- [crates/host/tests/gif_animates.rs](crates/host/tests/gif_animates.rs)

</details>



The `effectcraft-engine` crate serves as the central orchestration façade for the EffectCraft application suite. It unifies all user-visible actions, automated agent requests, CLI invocations, and GUI interactions into a single, uniform command dispatch model [crates/engine/src/lib.rs:1-10](). 

As detailed in [docs/agents.md:1-12](), the engine abstracts away the frontend implementation details. Whether an action originates from the `ui-egui` desktop shell, a headless MCP client (`effectcraft-cli mcp`), or a remote control protocol stream, it funnels through the engine's transaction and command pipeline.

```mermaid
graph TD
    UI["ui-egui Application"] -->|"Session::execute"| Session["Session Façade crates/engine/src/lib.rs"]
    CLI["effectcraft-cli"] -->|"Session::execute"| Session
    MCP["MCP Automation Server"] -->|"Session::execute"| Session
    Control["Control Protocol Channel"] -->|"Session::execute"| Session
    
    Session --> Registry["Command Registry crates/engine/src/commands/mod.rs"]
    Session --> History["History & Undo crates/engine/src/history.rs"]
    Session --> Project["Arc<Project> Copy-on-Write Model"]
    Session --> State["EditorState crates/engine/src/lib.rs"]

    sub-topic-1[Session, History and Editor State]
    sub-topic-2[Command Registry]
    sub-topic-3[Preferences and Config]
    sub-topic-4[Background Jobs]
    
    Session -.->|Detail in| sub-topic-1
    Registry -.->|Detail in| sub-topic-2
    Session -.->|Detail in| sub-topic-3
    Session -.->|Detail in| sub-topic-4
```
Sources: [crates/engine/src/lib.rs:1-110](), [crates/engine/src/commands/mod.rs:93-107](), [docs/agents.md:1-12]()

---

## 2.1 Session, History and Editor State

The `Session` struct acts as the primary state container and transaction manager for an active editing project. Projects are wrapped in an `Arc<Project>` to enable efficient copy-on-write (CoW) semantics where unmodified compositions and assets are shared across history snapshots [crates/engine/src/lib.rs:1-10](). Commands are executed via methods like `Session::edit`, `Session::execute`, and `Session::execute_checked`, which enforce validation, panic guards, and history journaling [crates/engine/src/lib.rs:1-110]().

The `EditorState` structure maintains non-project metadata such as the active composition ID, open timeline tabs, timeline playhead positions (CTI), layer selections, property selections, keyframe selections, and clipboards [crates/engine/src/lib.rs:169-186](). Host resource access (such as reading and writing files) is decoupled through the `Services` trait, with default implementations provided by `FsServices` [crates/engine/src/lib.rs:93-120](). The `Importer` trait allows frontends to provide media probing and registration capabilities, as seen in `effectcraft-host`'s `MediaImporter` [crates/engine/src/lib.rs:148-158](), [crates/host/src/lib.rs:17-22]().

For detailed information on copy-on-write snapshots, undo branching, event dispatching, panic guards, and logging infrastructure, see [Session, History and Editor State](#2.1).

Sources: [crates/engine/src/lib.rs:1-186](), [crates/host/src/lib.rs:17-22]()

---

## 2.2 Command Registry

The command registry maps stable string identifiers (such as `layer.newSolid`, `prop.set`, and `keys.easyEase`) to strongly typed metadata and executable handlers [crates/engine/src/lib.rs:1-10](). Each registered action is defined by a `CommandSpec` structure containing its unique ID, human-readable label, menu path, default keyboard shortcut, parameter documentation, enablement predicate (`Enabled`), and execution function (`Run`) [crates/engine/src/commands/mod.rs:93-107]().

Commands span across multiple functional families including layer manipulation, timeline retiming, keyframe interpolation, project item management, effect application, and mask editing [crates/engine/src/commands/mod.rs:135-208](). The `cmd!` and `query!` macros simplify the definition of these commands, distinguishing between actions that modify the project state (and are journaled) and those that merely query it [crates/engine/src/commands/mod.rs:118-153]().

For comprehensive breakdowns of command specifications, parameter validation schemas, enablement predicates, and specific command modules, see [Command Registry](#2.2).

Sources: [crates/engine/src/commands/mod.rs:1-210]()

---

## 2.3 Preferences, Settings and Session Config

User configurations, application preferences, and session-specific states are managed through dedicated configuration modules (`prefs.rs`, `session_settings.rs`, and `config.rs`) [crates/engine/src/lib.rs:13-48](). These modules handle persistent user settings, hardware capability detection (`sysinfo.rs`), autosave routines, and internationalization or theme bindings [crates/engine/src/lib.rs:13-48](). The `effectcraft-host` crate provides a fully wired `Session` that includes these configurations, along with media decoding, expression engine, and scripting capabilities [crates/host/src/lib.rs:84-97]().

For details on configuration serialization, preferences schema, and session initialization rules, see [Preferences, Settings and Session Config](#2.3).

Sources: [crates/engine/src/lib.rs:13-48](), [crates/host/src/lib.rs:84-97]()

---

## 2.4 Background Jobs and Offloading

To maintain responsive UI thread execution during heavy computations, the engine offloads intensive tasks through `jobs.rs` and `offload.rs` [crates/engine/src/lib.rs:21,30](). This subsystem manages render-queue job handles, background worker thread pools, web-target asynchronous offloading, and disk/memory cache gating [crates/engine/src/lib.rs:21,30](). The `Exporter` trait, implemented by `FileExporter` in `effectcraft-host`, demonstrates how export jobs are handled, potentially with a `sink` for web environments [crates/engine/src/lib.rs:73-75](), [crates/host/src/lib.rs:28-30]().

For implementation details on asynchronous task distribution, web worker integration, and cache management, see [Background Jobs and Offloading](#2.4).

Sources: [crates/engine/src/lib.rs:21,30](), [crates/host/src/lib.rs:28-30](), [crates/engine/src/lib.rs:73-75]()

---

