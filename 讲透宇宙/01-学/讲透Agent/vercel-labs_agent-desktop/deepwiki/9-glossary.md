<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-desktop · page 9 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CONCEPTS.md](CONCEPTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [crates/core/src/commands/status_tests.rs](crates/core/src/commands/status_tests.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/core/src/session/mod.rs](crates/core/src/session/mod.rs)
- [skills/agent-desktop-ffi/SKILL.md](skills/agent-desktop-ffi/SKILL.md)
- [skills/agent-desktop-linux/SKILL.md](skills/agent-desktop-linux/SKILL.md)
- [skills/agent-desktop-macos/SKILL.md](skills/agent-desktop-macos/SKILL.md)
- [skills/agent-desktop-windows/SKILL.md](skills/agent-desktop-windows/SKILL.md)
- [skills/agent-desktop/SKILL.md](skills/agent-desktop/SKILL.md)
- [src/cli/help_after.txt](src/cli/help_after.txt)

</details>



## Purpose and Scope

This page provides exact definitions and codebase pointers for domain-specific vocabulary, architecture components, error tokens, platform subsystems, and build configurations used across the `agent-desktop` workspace. Each entry specifies the conceptual definition and identifies where the corresponding types, functions, or configurations reside in the repository.

---

## Core Domain and Reference Terms

### ref
A qualified string identifier representing a unique interactive element within a specific observation snapshot. It follows the format `@<snapshot_id>:e<N>`, where `<snapshot_id>` is the base-36 snapshot hash and `<N>` is the depth-first traversal index of the element.
* **Code Pointers:** `crates/core/src/refs/ref_entry.rs`, `crates/core/src/refs/mod.rs` [crates/core/src/lib.rs:87-96]()
* **Sources:** `skills/agent-desktop/SKILL.md` [skills/agent-desktop/SKILL.md:48-56](), `CONTRIBUTING.md` [CONTRIBUTING.md:1-15]()

### snapshot_id
A compact, session-scoped hash identifying a persisted accessibility tree observation. It serves as the namespace prefix for element refs, ensuring refs from stale observations cannot collide with or resolve against newer trees.
* **Code Pointers:** `crates/core/src/snapshot/`, `crates/core/src/refs/refs_store.rs` [crates/core/src/lib.rs:96]()
* **Sources:** `CONCEPTS.md` [CONCEPTS.md:10-20]()

### RefStore
The storage manager responsible for persisting, retrieving, and garbage-collecting `RefMap` collections across snapshots within a session directory.
* **Code Pointers:** `crates/core/src/refs/refs_store.rs`, `crates/core/src/refs/ref_map.rs` [crates/core/src/lib.rs:87-96]()
* **Sources:** `CONTRIBUTING.md` [CONTRIBUTING.md:1-15](), `crates/core/src/lib.rs` [crates/core/src/lib.rs:87-96]()

### PlatformAdapter
The central core trait defining the unified interface for platform-agnostic commands to interact with operating system accessibility APIs. It coordinates observation (`ObservationOps`), actions (`ActionOps`), system queries (`SystemOps`), and input dispatch (`InputOps`).
* **Code Pointers:** `crates/core/src/adapter/mod.rs`, `crates/core/src/adapter/actions/` [crates/core/src/lib.rs:33-42]()
* **Sources:** `CONTRIBUTING.md` [CONTRIBUTING.md:1-15](), `crates/core/src/lib.rs` [crates/core/src/lib.rs:33-42]()

### STALE_REF
An error code returned when an attempted ref action references an element whose snapshot has expired, or whose underlying tree structure has changed such that the element identity is no longer valid.
* **Code Pointers:** `crates/core/src/response/error_code.rs`, `crates/core/src/refs/` [crates/core/src/lib.rs:100]()
* **Sources:** `skills/agent-desktop/SKILL.md` [skills/agent-desktop/SKILL.md:48-56](), `CONTRIBUTING.md` [CONTRIBUTING.md:1-15]()

### AMBIGUOUS_TARGET
An error code returned when a locator query or resolver matches multiple live elements simultaneously, refusing to guess the intended target and requiring the caller to narrow parameters (such as `--root` or `--role`).
* **Code Pointers:** `crates/core/src/locator/live_locator.rs`, `crates/core/src/response/error_code.rs` [crates/core/src/lib.rs:67-75]()
* **Sources:** `skills/agent-desktop/SKILL.md` [skills/agent-desktop/SKILL.md:48-56](), `CONCEPTS.md` [CONCEPTS.md:1-20]()

### disposition
A structured telemetry record attached to action results and action errors, containing `delivery` status and `retry` safety flags to inform agents whether an action landed or if a retry is permitted.
* **Code Pointers:** `crates/core/src/response/delivery_disposition.rs`, `crates/core/src/response/retry_disposition.rs` [crates/core/src/lib.rs:99-103]()
* **Sources:** `skills/agent-desktop/SKILL.md` [skills/agent-desktop/SKILL.md:57-66]()

### surface
A scoped, logical user interface layer (such as a window, menu, sheet, popover, or alert) that can be observed or targeted independently from the primary application window.
* **Code Pointers:** `crates/core/src/snapshot/snapshot_surface.rs`, `crates/core/src/system/surface_info.rs` [crates/core/src/lib.rs:112-131]()
* **Sources:** `CONCEPTS.md` [CONCEPTS.md:20-25](), `skills/agent-desktop/SKILL.md` [skills/agent-desktop/SKILL.md:42-47]()

### headed/headless
Execution modes dictating whether interactions use background semantic accessibility APIs without stealing focus or moving the pointer (`headless`, the default), or synthesize physical OS pointer and keyboard events and adjust focus (`headed`).
* **Code Pointers:** `crates/core/src/actions/headed_requirement.h`, `crates/core/src/actions/interaction_policy.rs` [crates/core/src/lib.rs:29-30]()
* **Sources:** `skills/agent-desktop/SKILL.md` [skills/agent-desktop/SKILL.md:67-70]()

---

## Architecture and System Terms

### command host
A private background helper process and socket communication protocol used by certain platform adapters to retain and manipulate native accessibility object handles across command invocations without premature garbage collection.
* **Code Pointers:** `src/command_host/`
* **Sources:** `AGENTS.md` [AGENTS.md:84-100]()

### OperationReport
A structured outcome summary returned by system operations, capturing detailed diagnostic metadata, success criteria, and step-by-step execution metrics.
* **Code Pointers:** `crates/core/src/system/operation_report.rs` [crates/core/src/lib.rs:124]()
* **Sources:** `crates/core/src/lib.rs` [crates/core/src/lib.rs:124]()

### state root
The base local filesystem directory (`~/.agent-desktop` or overridden via `AGENT_DESKTOP_HOME`) where sessions, traces, refmaps, and runtime sockets are stored.
* **Code Pointers:** `crates/core/src/storage/state_root.rs` [crates/core/src/lib.rs:117]()
* **Sources:** `src/cli/help_after.txt` [src/cli/help_after.txt:31-36]()

### cursor overlay
A click-through visual utility window rendered on screen to display animated agent cursor motion, click targets, and labels during automated interactions.
* **Code Pointers:** `crates/core/src/cursor_overlay/`, `crates/core/src/lib.rs` [crates/core/src/lib.rs:44-51]()
* **Sources:** `skills/agent-desktop/SKILL.md` [skills/agent-desktop/SKILL.md:78-80]()

### stub-adapter
A mock implementation of the `PlatformAdapter` trait used in unit testing, golden fixture evaluation, and cross-compilation target validation where real OS accessibility trees are unavailable.
* **Code Pointers:** `crates/core/src/adapter/`
* **Sources:** `CONTRIBUTING.md` [CONTRIBUTING.md:65-80]()

---

## Natural Language Space to Code Entity Space: Ref Resolution & Actions

```mermaid
graph TD
    NL_Ref["Natural Language Request: Click '@s8f3k2p9:e1'"] --> CLI_Dispatch["agent-desktop CLI Dispatch"]
    CLI_Dispatch --> Core_RefStore["RefStore & RefMap lookup"]
    Core_RefStore -->|Ref Not Found / Changed| StaleErr["ErrorResponse: STALE_REF"]
    Core_RefStore -->|Multiple Matches| AmbiguousErr["ErrorResponse: AMBIGUOUS_TARGET"]
    Core_RefStore -->|Valid Ref| Adapter_Exec["PlatformAdapter ActionOps"]
    Adapter_Exec --> Action_Report["OperationReport / ActionResult"]

    style NL_Ref fill:#fff,stroke:#000,stroke-width:1px
    style CLI_Dispatch fill:#fff,stroke:#000,stroke-width:1px
    style Core_RefStore fill:#fff,stroke:#000,stroke-width:1px
    style StaleErr fill:#fff,stroke:#000,stroke-width:1px
    style AmbiguousErr fill:#fff,stroke:#000,stroke-width:1px
    style Adapter_Exec fill:#fff,stroke:#000,stroke-width:1px
    style Action_Report fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: `skills/agent-desktop/SKILL.md` [skills/agent-desktop/SKILL.md:48-66](), `crates/core/src/refs/refs_store.rs`*

---

## Platform and Environment Terms

### HOST_PKGS
A shell array variable used in developer workflows and pre-commit hooks to scope `cargo` workspace commands strictly to the package set valid for the host operating system, avoiding compilation failures from platform-specific adapter crates.
* **Code Pointers:** `.githooks/pre-commit`, `CONTRIBUTING.md` [CONTRIBUTING.md:40-48]()
* **Sources:** `CONTRIBUTING.md` [CONTRIBUTING.md:40-58](), `AGENTS.md` [AGENTS.md:10-25]()

### MSRV
Minimum Supported Rust Version, pinned across the workspace to Rust 1.89.0 as enforced by `rust-toolchain.toml` and CI pipeline validation checks.
* **Code Pointers:** `rust-toolchain.toml`, `CONTRIBUTING.md` [CONTRIBUTING.md:20-25]()
* **Sources:** `CONTRIBUTING.md` [CONTRIBUTING.md:20-25]()

### TCC
Transparency, Consent, and Control — the macOS security and permission subsystem that governs user authorization for Accessibility and Screen Recording permissions.
* **Code Pointers:** `crates/macos/`, `skills/agent-desktop-macos/SKILL.md`
* **Sources:** `skills/agent-desktop-macos/SKILL.md` [skills/agent-desktop-macos/SKILL.md:19-35]()

### UIPI
User Interface Privilege Isolation — a Windows security architecture feature preventing lower-integrity processes from sending window messages or synthetic input to higher-integrity (elevated) application windows.
* **Code Pointers:** `crates/windows/`, `skills/agent-desktop-windows/SKILL.md`
* **Sources:** `skills/agent-desktop-windows/SKILL.md` [skills/agent-desktop-windows/SKILL.md:96-103]()

### AT-SPI
Assistive Technology Service Provider Interface — the D-Bus-based accessibility framework and tree protocol used by Linux desktop environments (GNOME, X11/Wayland) for UI inspection and event observation.
* **Code Pointers:** `crates/linux/`, `skills/agent-desktop-linux/SKILL.md`
* **Sources:** `skills/agent-desktop-linux/SKILL.md` [skills/agent-desktop-linux/SKILL.md:20-35]()

### UIA
UI Automation — the native accessibility framework provided by Microsoft Windows for traversing application trees, reading element properties, and executing automation patterns.
* **Code Pointers:** `crates/windows/`, `skills/agent-desktop-windows/SKILL.md`
* **Sources:** `skills/agent-desktop-windows/SKILL.md` [skills/agent-desktop-windows/SKILL.md:17-47]()

### AX
Accessibility (Accessibility APIs) — the native object-oriented framework provided by macOS for inspecting application element hierarchies and triggering accessibility actions.
* **Code Pointers:** `crates/macos/`, `skills/agent-desktop-macos/SKILL.md`
* **Sources:** `skills/agent-desktop-macos/SKILL.md` [skills/agent-desktop-macos/SKILL.md:15-38]()

---

## Natural Language Space to Code Entity Space: FFI and Adapter Subsystem

```mermaid
graph TD
    NL_Client["External Client Language (Python ctypes / Swift)"] --> FFI_Init["ad_init(AD_ABI_VERSION_MAJOR)"]
    FFI_Init --> FFI_Create["ad_adapter_create_with_session()"]
    FFI_Create --> FFI_Exec["ad_execute_by_ref()"]
    FFI_Exec --> Core_Adapter["PlatformAdapter Trait Dispatch"]
    Core_Adapter --> OS_Layer["macOS AX / Windows UIA / Linux AT-SPI"]

    style NL_Client fill:#fff,stroke:#000,stroke-width:1px
    style FFI_Init fill:#fff,stroke:#000,stroke-width:1px
    style FFI_Create fill:#fff,stroke:#000,stroke-width:1px
    style FFI_Exec fill:#fff,stroke:#000,stroke-width:1px
    style Core_Adapter fill:#fff,stroke:#000,stroke-width:1px
    style OS_Layer fill:#fff,stroke:#000,stroke-width:1px
```
*Sources: `skills/agent-desktop-ffi/SKILL.md` [skills/agent-desktop-ffi/SKILL.md:43-57](), `crates/core/src/adapter/mod.rs`*

---

## FFI and Build Configuration Terms

### release-ffi profile
A specialized Cargo build profile configured with `panic = "unwind"` (unlike standard release builds which use `panic = "abort"`) required for compiling `agent-desktop-ffi` so that Rust panic boundaries can safely cross the FFI boundary without aborting the host process.
* **Code Pointers:** `Cargo.toml`, `skills/agent-desktop-ffi/SKILL.md` [skills/agent-desktop-ffi/SKILL.md:18-30]()
* **Sources:** `skills/agent-desktop-ffi/SKILL.md` [skills/agent-desktop-ffi/SKILL.md:18-30]()

### ABI handshake
The mandatory runtime initialization check invoked via `ad_init(AD_ABI_VERSION_MAJOR)` that verifies header-to-library compatibility between callers and the compiled dynamic library (`libagent_desktop_ffi`).
* **Code Pointers:** `crates/ffi/src/lib.rs`, `skills/agent-desktop-ffi/SKILL.md` [skills/agent-desktop-ffi/SKILL.md:66-73]()
* **Sources:** `skills/agent-desktop-ffi/SKILL.md` [skills/agent-desktop-ffi/SKILL.md:66-73]()