<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/soundcraft · page 3 Engine and Command System · fetched 2026-11-16 -->

# Engine and Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dsp/src/lib.rs](crates/dsp/src/lib.rs)
- [crates/dsp/src/pitch_detect.rs](crates/dsp/src/pitch_detect.rs)
- [crates/engine/src/cmd/audio_midi.rs](crates/engine/src/cmd/audio_midi.rs)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/demo.rs](crates/engine/src/demo.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/tests/session_transport.rs](crates/engine/tests/session_transport.rs)

</details>



The `soundcraft-engine` crate (`crates/engine/src/lib.rs`) provides the core application logic, command execution engine, undo/redo history management, session document state via copy-on-write semantics, and transport coordination for SoundCraft `[crates/engine/src/lib.rs:1-5]()`. Every user-visible action, menu item, keyboard shortcut, CLI command, JSON control channel request, and Model Context Protocol (MCP) task is routed through a uniform command registry [`crates/engine/src/lib.rs:3-5]()`.

```mermaid
title "Command Dispatch and Session Ownership Architecture"

graph TD
    UI["ui-egui"] -->|dispatch| Engine["Engine (crates/engine/src/lib.rs)"]
    CLI["soundcraft-cli"] -->|dispatch| Engine
    MCP["soundcraft-automation"] -->|dispatch| Engine
    
    Engine -->|looks up| Catalog["command_specs() (crates/engine/src/cmd/mod.rs)"]
    Catalog -->|returns| Spec["CommandSpec (crates/engine/src/cmd/mod.rs)"]
    Spec -->|runs handler| Handler["Run fn(&mut Engine, &Value)"]
    Handler -->|mutates COW doc| Session["Arc<Session> (crates/engine/src/lib.rs)"]
    Handler -->|pushes undo| History["HistoryEntry (crates/engine/src/lib.rs)"]

    subpair1["Engine struct"] -.->|owns| Session
    subpair2["CommandSpec struct"] -.->|defines| Spec
```
Sources: `crates/engine/src/lib.rs:98-118`, `crates/engine/src/cmd/mod.rs:41-95`, `crates/engine/src/cmd/mod.rs:97-129`

---

## 3.1. Command Catalog and Dispatch

The engine relies on a comprehensive catalog of commands defined across dedicated submodules in `crates/engine/src/cmd/` [crates/engine/src/cmd/mod.rs:1-36]. Each command is registered via [`CommandSpec`](crates/engine/src/cmd/mod.rs:41-54), specifying its unique identifier, human-readable label, menu path, keyboard shortcut, parameter schema description, enablement predicate (`Enabled`), execution handler (`Run`), and journaling/undo behavior `[crates/engine/src/cmd/mod.rs:42-54]()`.

Commands are aggregated into a global static array using `OnceLock` in [`command_specs`](crates/engine/src/cmd/mod.rs:97-129). This allows external control surfaces and the UI to inspect all available actions, query parameter schemas, and verify enablement rules dynamically without hardcoding menu structures `[crates/engine/src/cmd/mod.rs:68-81]()`.

For full details on registration macros, parameter validation utilities (`f64_or`, `str_param`, `track_param`), and introspection APIs, see [Command Catalog and Dispatch](#3.1).

```mermaid
title "Command Definition and Lookup Flow"

graph LR
    SubMod["Submodules (e.g. edit.rs, track.rs)"] -->|returns Vec<CommandSpec>| Specs["command_specs() (crates/engine/src/cmd/mod.rs)"]
    Specs -->|OnceLock cache| GlobalCatalog["Static Command Registry"]
    GlobalCatalog -->|find_command(id)| CmdSpec["CommandSpec (crates/engine/src/cmd/mod.rs)"]
    CmdSpec -->|enabled(Engine)| EnableCheck["Result<(), String>"]
    CmdSpec -->|run(Engine, Value)| RunExec["Result<Value, EngineError>"]
```
Sources: `crates/engine/src/cmd/mod.rs:1-36`, `crates/engine/src/cmd/mod.rs:41-81`, `crates/engine/src/cmd/mod.rs:97-133`

Sources: `crates/engine/src/cmd/mod.rs:1-133`, `crates/engine/src/lib.rs:1-5`

---

## 3.2. Editing Commands

Editing operations encompass track creation/deletion, clip manipulation (split, trim, move, copy, paste), mixing adjustments (volume, pan, mutes, solos, plugin inserts), instrument configuration, and MIDI/event editing `[crates/engine/src/cmd/mod.rs:9-35]()`. 

The engine implements copy-on-write (`Arc<Session>`) snapshotting [crates/engine/src/lib.rs:5], making undo and redo operations extremely lightweight `[crates/engine/src/lib.rs:180-215]()`. When a command executes, the previous session document state is pushed to the `undo` history stack (`HistoryEntry`) along with an undo label `[crates/engine/src/lib.rs:92-118]()`. Selection states, clipboard buffers (`Clipboard`), and undo coalescing keys (`merge_key`) are managed atomically during command execution `[crates/engine/src/lib.rs:78-118]()`.

For details on specific command categories, selection semantics, and undo grouping behavior, see [Editing Commands](#3.2).

Sources: `crates/engine/src/lib.rs:1-118`, `crates/engine/src/lib.rs:180-215`, `crates/engine/src/cmd/mod.rs:9-35`

---

## 3.3. Session File I/O, Import and Bounce

Session documents are persisted via `.scraft` files. The engine handles session serialization and deserialization, media asset importing, stem/mix bouncing, consolidation of fragmented audio clips, track committing (rendering virtual instruments and heavy plugin chains to audio), and live recording capture plumbing `[crates/engine/src/lib.rs:110]`.

The transport state and audio routing graphs are synchronized with file operations, ensuring that opening or replacing a session cleanly resets transport queues via `TransportRequest::ResetSession` without leaking stale playback state [crates/engine/src/lib.rs:53-68, crates/engine/tests/session_transport.rs:7-18].

For complete documentation on file formats, bounce options, and media asset management, see [Session File I/O, Import and Bounce](#3.3).

Sources: `crates/engine/src/lib.rs:53-171`, `crates/engine/tests/session_transport.rs:6-30`

---

## 3.4. Engine Testing and Robustness

To maintain a zero-crash policy, the engine and its command handlers undergo rigorous automated testing. This includes property-based testing for random edit sequences, fuzzing with hostile or out-of-range parameters and malformed session files, health-check commands (`health.rs`), and strict panic-free annotations (`#![deny(clippy::panic, clippy::unwrap_used)]`) `[crates/engine/src/lib.rs:6]()`.

Test suites verify that unexpected parameter values, division by zero, or missing tracks result in structured `EngineError` responses rather than panics or undefined behavior `[crates/engine/src/lib.rs:33-51, crates/engine/tests/session_transport.rs:21-30]` (e.g., failed session creation preserving existing transport state `[crates/engine/tests/session_transport.rs:20-30]()`).

For details on test harnesses, property test strategies, and health validation commands, see [Engine Testing and Robustness](#3.4).

Sources: `crates/engine/src/lib.rs:1-51`, `crates/engine/tests/session_transport.rs:20-30`

---

