<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-desktop · page 2 Core Engine (agent-desktop-core) · fetched 2026-11-13 -->

# Core Engine (agent-desktop-core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONCEPTS.md](CONCEPTS.md)
- [crates/core/Cargo.toml](crates/core/Cargo.toml)
- [crates/core/src/adapter/observation.rs](crates/core/src/adapter/observation.rs)
- [crates/core/src/commands/status_tests.rs](crates/core/src/commands/status_tests.rs)
- [crates/core/src/commands/version.rs](crates/core/src/commands/version.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/core/src/session/mod.rs](crates/core/src/session/mod.rs)
- [crates/linux/Cargo.toml](crates/linux/Cargo.toml)
- [rust-toolchain.toml](rust-toolchain.toml)
- [src/cli/help_after.txt](src/cli/help_after.txt)

</details>



The `agent-desktop-core` crate (`crates/core/Cargo.toml:1-17`) serves as the platform-agnostic engine for the entire agent-desktop architecture. It defines the core data structures, session management logic, command processors, tree representations, and the unified `PlatformAdapter` trait contract (`crates/core/src/lib.rs:5,33`) implemented by platform-specific adapters (macOS, Windows, Linux). By abstracting operating system accessibility primitives into platform-neutral primitives, core allows AI agents to interact consistently across platforms using robust reference maps (`RefStore`) and high-level commands.

## Architecture Overview

The core engine sits between the CLI/FFI interface layers and the platform-specific native adapters. It processes commands, tracks active sessions, handles state storage under the state root, and resolves element references (`refs`).

```mermaid
graph TD
    subgraph "Natural Language & Interface Layer"
        CLI["CLI Command Dispatch"]
        FFI["C-ABI FFI Entrypoints"]
    end

    subgraph "Core Engine (agent-desktop-core)"
        CTX["CommandContext (crates/core/src/context.rs)"]
        RS["RefStore (crates/core/src/refs/refs_store.rs)"]
        SES["Session Management (crates/core/src/session/mod.rs)"]
        CMD["Command Modules (crates/core/src/commands/)"]
    end

    subgraph "Platform Abstraction"
        PA["PlatformAdapter Trait (crates/core/src/adapter/mod.rs)"]
    end

    CLI --> CTX
    FFI --> CTX
    CTX --> SES
    CMD --> RS
    CMD --> PA
    SES --> RS
```
*Sources: `crates/core/src/lib.rs:1-151`, `crates/core/Cargo.toml:1-17`*

---

## 2.1. Snapshots, Refs and Resolution

Core builds structured observation snapshots from accessibility trees and assigns qualified element references (`refs`) in depth-first order (`CONCEPTS.md:10-11`). The `RefStore` manages these reference mappings, ensuring elements can be retrieved safely across commands within a session namespace (`CONCEPTS.md:18-20`). Strict ref resolution and query predicates (`LocatorQuery`, `IdentityPredicate`, `StatePredicate`) allow agents to locate elements reliably while guarding against stale references or ambiguous targets (`crates/core/src/lib.rs:65-79`).

For complete details on snapshot building, refmap storage, strict ref resolution, and query locators, see [Snapshots, Refs and Resolution](#2.1).

*Sources: `crates/core/src/lib.rs:65-79`, `CONCEPTS.md:5-41`*

---

## 2.2. Actions and Actionability

Command execution involves evaluating interaction policies, actionability gates, and auto-wait conditions before executing actions like clicks, text entry, toggling, or expanding elements (`crates/core/src/lib.rs:23-32`). Action execution interacts with live platform elements via `ActionOps` and produces detailed `OperationReport` artifacts that record outcome telemetry (`crates/core/src/lib.rs:34,124`).

For detailed coverage of action command implementations, hit testing, auto-wait semantics, and operation reporting, see [Actions and Actionability](#2.2).

*Sources: `crates/core/src/lib.rs:23-32,34,124`, `crates/core/src/adapter/observation.rs:30-195`*

---

## 2.3. Waiting and Synchronization

To handle asynchronous UI updates and rendering latencies, core provides robust synchronization primitives through the `wait` command infrastructure (`crates/core/src/lib.rs:21,43`). This supports multiple wait modes—including sleep, element state, window availability, text presence, menus, notifications, and system events—backed by deadlines and retryable poll error handlers.

For details on wait command modes, deadlines, and selector waits, see [Waiting and Synchronization](#2.3).

*Sources: `crates/core/src/lib.rs:21,43`*

---

## 2.4. Pointer, Drag and Cursor Overlay Core

Core manages pointer interactions, including hover, drag-and-drop operations, and multi-modal input processing across headed and headless environments (`crates/core/src/lib.rs:8,44-64`). It also controls the cursor overlay subsystem, routing cursor motion profiles, highlight hold durations, and visual instruction payloads to platform overlay handlers.

For comprehensive information on pointer commands, input modes, and cursor overlay configuration, see [Pointer, Drag and Cursor Overlay Core](#2.4).

*Sources: `crates/core/src/lib.rs:8,44-64`*

---

## 2.5. System, Apps, Windows and Notifications

System-level operations—such as launching or closing applications, querying app inventories, manipulating windows, capturing screenshots, interacting with the system clipboard, and managing native notifications—are orchestrated through unified system modules (`crates/core/src/lib.rs:18,52-53,118-136`).

For details on system commands, surface handling, window filters, screenshots, and notification flows, see [System, Apps, Windows and Notifications](#2.5).

*Sources: `crates/core/src/lib.rs:18,52-53,118-136`*

---

