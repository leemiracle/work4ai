<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/tui-test · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)

</details>



`tui-test` is a cross-platform engine designed to control, inspect, test, and record shell sessions and full-screen terminal TUI programs on Windows, Linux, and macOS [README.md:1-4](). It provides a unified engine accessible via a CLI, direct Rust library calls, or language bindings for Python, JavaScript, and Go, making it suitable for human operators, test automation, and AI agents requiring structured access to terminal state [README.md:1-4]().

---

## Repository Topology and Architecture

The codebase is structured as a Cargo workspace containing core Rust crates, an FFI adapter, a CLI daemon, language binding clients, and a web trace viewer [Cargo.toml:1-12]().

### System Architecture: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Open session or run app'"]
        B["'Simulate typing or click'"]
        C["'Wait for text or match locator'"]
        D["'Capture recording or snapshot'"]
    end

    subgraph "Code Entity Space"
        A --> E["Session (crates/tui-test/src/session.rs)"]
        B --> F["Operation (crates/tui-test/src/api.rs)"]
        C --> G["LocatorQuery (crates/tui-test/src/locator.rs)"]
        D --> H["Recorder (crates/tui-test/src/recorder.rs)"]
    end

    E --> I["Engine (crates/tui-test/src/engine.rs)"]
    F --> I
    G --> I
    H --> I
```
Sources: [crates/tui-test/src/session.rs:1-25](), [crates/tui-test/src/api.rs:1-30](), [crates/tui-test/src/locator.rs:1-25](), [crates/tui-test/src/recorder.rs:1-25](), [crates/tui-test/src/engine.rs:1-30]()

### Crate Topology

```mermaid
graph LR
    subgraph "Workspace Members"
        Core["tui-test-rs (crates/tui-test)"]
        CLI["tui-test-cli (crates/tui-test-cli)"]
        FFI["tui-test-ffi (crates/tui-test-ffi)"]
        Bindgen["tools/bindgen (tools/bindgen)"]
    end

    subgraph "Language Bindings"
        Python["Python (bindings/python)"]
        JS["JavaScript (bindings/js)"]
        Go["Go (bindings/go)"]
    end

    subgraph "Web Trace Viewer"
        Viewer["trace-viewer"]
    end

    Python --> FFI
    JS --> FFI
    Go --> FFI
    FFI --> Core
    CLI --> Core
    Bindgen --> FFI
```
Sources: [Cargo.toml:1-12](), [README.md:44-58]()

---

## Component Overview

| Component | Description | Crate / Path |
| :--- | :--- | :--- |
| **Core Rust Library** | PTY management, pluggable terminal emulators (Alacritty, Ghostty, Rio, xterm.js), locators, and recording pipelines. | `crates/tui-test` [Cargo.toml:3-3]() |
| **CLI & Daemon** | Command-line interface and background IPC daemon supporting stateless execution and session persistence. | `crates/tui-test-cli` [Cargo.toml:4-4]() |
| **FFI Adapter** | C ABI boundary exporting safe task handles and output encoding for cross-language wrappers. | `crates/tui-test-ffi` [Cargo.toml:5-5]() |
| **Bindgen Tool** | Code generation utility keeping language binding headers and bindings in sync. | `tools/bindgen` [Cargo.toml:6-6]() |
| **Language Bindings** | Native clients for Python (`tui-test`), JavaScript (`@microsoft/tui-test`), and Go (`bindings/go`). | `bindings/` [README.md:46-51]() |
| **Trace Viewer** | Svelte-based web application rendering trace artifacts and debugging session telemetry. | `trace-viewer/` |

Sources: [Cargo.toml:1-51](), [README.md:44-58]()

---

## Child Pages and Documentation

For deeper technical details, configuration guidelines, and quick-start tutorials, refer to the child pages:

- **[Installation and Quick Start](#1.1)** — Homebrew formulas, install scripts, package manager installation (`npm`, `PyPI`, `crates.io`, `Go module`), and quick-start code examples across all interfaces [README.md:17-158]().
- **[Core Concepts and Architecture](#1.2)** — In-depth coverage of sessions, in-process Engine vs CLI daemon models, PTY and terminal emulator pipelines, locators, viewport/scrollback management, and recording/tracing.
- **[Configuration and Profiles](#1.3)** — Detailed documentation of `tui-test.toml` configuration files, profile resolution, color palettes, recording styles, and diagnostics limits.

Sources: [README.md:1-168](), [Cargo.toml:1-12]()

---

