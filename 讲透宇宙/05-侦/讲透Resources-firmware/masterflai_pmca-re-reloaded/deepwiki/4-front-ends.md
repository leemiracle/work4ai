<!-- source: DeepWiki mcp.deepwiki.com · repo masterflai/pmca-re-reloaded · page 4 Front-Ends · fetched 2026-11-16 -->

# Front-Ends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pmca-cli/src/main.rs](crates/pmca-cli/src/main.rs)
- [crates/pmca-gui/src-tauri/src/lib.rs](crates/pmca-gui/src-tauri/src/lib.rs)

</details>



This page provides a high-level overview of the two user interfaces provided by PMCA-RE RELOADED: the command-line interface (`pmca-console`) and the desktop graphical user interface (Tauri + TypeScript web view). Both front-ends act as thin presentation layers over the shared orchestration and use-case logic implemented in `pmca-app`.

```mermaid
graph TD
    sub5[""CLI Front-End: pmca-console""] --> ["crates/pmca-cli/src/main.rs"]
    sub6[""GUI Web Layer: TypeScript Views""] --> ["crates/pmca-gui/src/"]
    sub7[""Tauri Backend""] --> ["crates/pmca-gui/src-tauri/src/lib.rs"]
    
    ["crates/pmca-cli/src/main.rs"] --> ["pmca-app"]
    ["crates/pmca-gui/src-tauri/src/lib.rs"] --> ["pmca-app"]
    ["pmca-app"] --> ["pmca-usb"]
```
*Sources: [crates/pmca-cli/src/main.rs:1-35](), [crates/pmca-gui/src-tauri/src/lib.rs:1-25]() *

---

## 4.1 pmca-console CLI

The command-line front-end (`pmca-console`) exposes a terminal-oriented interface matching the original Python toolkit's subcommands [crates/pmca-cli/src/main.rs:1-15](). It leverages `clap` for command tree parsing [crates/pmca-cli/src/main.rs:24-51]() and delegates business logic directly to `pmca_app` and `pmca_core` modules [crates/pmca-cli/src/main.rs:5-10]().

Terminal-specific features include:
* **Driver Helper Mode:** Manages driver binding/unbinding operations that require an elevated terminal process [crates/pmca-cli/src/main.rs:11-14]().
* **Interactive Shells:** Runs interactive updater-shell REPL loops with stdin/TCP tunneling directly inside firmware-write callbacks [crates/pmca-cli/src/main.rs:11-14]().

For detailed documentation on command arguments, subcommand structures, and terminal drivers, see [pmca-console CLI](#4.1).

*Sources: [crates/pmca-cli/src/main.rs:1-51]()*

---

## 4.2 Tauri Backend (`src-tauri`)

The Tauri backend (`crates/pmca-gui/src-tauri`) bridges the webview front-end with the native `pmca-app` Rust library [crates/pmca-gui/src-tauri/src/lib.rs:1-7](). It exposes stateful managed commands [crates/pmca-gui/src-tauri/src/lib.rs:121-163]() and serializes failures into structured [`CommandError`] types containing stable error codes, fallback messages, and recovery hints [crates/pmca-gui/src-tauri/src/lib.rs:54-65]().

```mermaid
graph TD
    sub1[""Webview Frontend""] -->|"Invoke Command"| sub2[""Tauri Command Layer: crates/pmca-gui/src-tauri/src/commands.rs""]
    sub2 -->|"State Management"| sub3[""AppState struct: crates/pmca-gui/src-tauri/src/lib.rs""]
    sub3 -->|"Orchestration"| sub4[""pmca-app Engine""]
    sub4 -->|"Structured Failure"| sub5[""CommandError struct: crates/pmca-gui/src-tauri/src/lib.rs""]
    sub5 -->|"Localized Output"| sub1
```
*Sources: [crates/pmca-gui/src-tauri/src/lib.rs:54-163]()*

For detailed information on Tauri configuration (`tauri.conf.json`), command modules per view, dialog integrations, and remote/update handling, see [Tauri Backend (src-tauri)](#4.2).

*Sources: [crates/pmca-gui/src-tauri/src/lib.rs:1-163]()*

---

## 4.3 GUI Web Layer (TypeScript Views)

The desktop GUI's web layer is built as a lightweight, no-framework TypeScript application. It communicates asynchronously with the Tauri backend via generated command bindings, managing view navigation, user preferences, drag-and-drop file inputs, and localized UI rendering.

For details on the view architecture, Vite/Rolldown tooling, and generated TypeScript types, see [GUI Web Layer (TypeScript Views)](#4.3).

*Sources: [crates/pmca-gui/src-tauri/src/lib.rs:1-7]() *

---

