# Page: Overview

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

# Page: Installation and Quick Start

# Installation and Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [Formula/tui-test.rb](Formula/tui-test.rb)
- [README.md](README.md)
- [install/install.ps1](install/install.ps1)
- [install/install.sh](install/install.sh)

</details>



This page provides a comprehensive guide for installing `tui-test` across macOS, Linux, and Windows, alongside quick-start examples for the CLI and each supported language binding (Python, JavaScript/TypeScript, Rust, and Go). It details the underlying installation mechanics, release targets, and native library loading strategies.

---

## Purpose and Scope

`tui-test` controls, inspects, tests, and records real shell sessions and full-screen terminal applications [README.md:1-3](). This guide covers all official distribution channels, including Homebrew taps [README.md:24-25](), automated shell/PowerShell install scripts [README.md:33-39](), package managers for Rust, Python, Node.js, and Go [README.md:46-51](), and quick-start walkthroughs for running terminal automation [README.md:65-155]().

**Sources:** [README.md:1-55](), [Formula/tui-test.rb:1-5]()

---

## Installation Methods

`tui-test` distributes pre-compiled binaries via GitHub Releases and package managers [README.md:28-42](). The release pipeline targets multiple target triples as defined in the build configuration [Formula/tui-test.rb:7-29]().

### Homebrew (macOS and Linux)

For Homebrew users, a custom tap installs the pre-built CLI binary [README.md:24-25]():

```sh
brew tap microsoft/tui-test https://github.com/microsoft/tui-test
brew install tui-test
```

The Homebrew formula downloads platform-specific release tarballs and validates their SHA-256 checksums [Formula/tui-test.rb:7-30]().

### Install Scripts

Automated install scripts fetch the latest (or specified beta) release binary and place it on your `PATH` [install/install.sh:32](), [install/install.ps1:26]().

* **macOS and Linux (`install.sh`)**:
  ```sh
  curl --proto '=https' --tlsv1.2 -LsSf https://raw.githubusercontent.com/microsoft/tui-test/main/install/install.sh | sh
  ```
  The script detects OS (`Darwin` or Linux musl) and architecture (`x86_64` or `aarch64`), downloads the tarball, verifies archive contents, and updates shell profile files (`.zprofile`, `.bash_profile`, or fish config) [install/install.sh:15-28,109-179]().

* **Windows PowerShell (`install.ps1`)**:
  ```powershell
  irm https://raw.githubusercontent.com/microsoft/tui-test/main/install/install.ps1 | iex
  ```
  The script inspects environment architectures, downloads zip archives from GitHub releases, extracts `tui-test.exe` to `$env:LOCALAPPDATA\Programs\tui-test\bin`, and updates user `PATH` registry keys [install/install.ps1:11-24,84-199]().

### Package Registries (Libraries)

Language bindings wrap the core engine and native FFI adapter [README.md:44-58]().

| Language / Runtime | Package Install Command | API Reference |
| :--- | :--- | :--- |
| **Rust 1.90+** | `cargo add tui-test-rs@0.1.1` | [docs.rs](https://docs.rs/tui-test-rs/latest/tui_test/) [README.md:48]() |
| **Python 3.8+** | `pip install tui-test` | [Python API](bindings/python/README.md) [README.md:49]() |
| **Node.js 20+** | `npm install @microsoft/tui-test` | [JavaScript API](bindings/js/README.md) [README.md:50]() |
| **Go 1.26+** | `go get github.com/microsoft/tui-test/bindings/go@v0.1.1` | [Go API](bindings/go/README.md) [README.md:51]() |

Python, JavaScript, and Go interact with the native Rust engine via the `crates/tui-test-ffi` adapter crate using `ctypes`, `Koffi`, and `purego` respectively [README.md:55-56](). You can set `TUI_TEST_NATIVE_LIBRARY` to explicitly override and select a matching compiled library [README.md:57]().

**Sources:** [README.md:21-58](), [Formula/tui-test.rb:1-38](), [install/install.sh:1-180](), [install/install.ps1:1-206]()

---

## Quick Start: CLI and Bindings

The CLI and language libraries expose identical terminal actions [README.md:60-61](). Python, JavaScript, Rust, and Go sessions execute in-process and do not require a separate daemon process [README.md:60]().

### CLI Quick Start

```sh
tui-test run my-app
tui-test expect text "Ready"
tui-test click text "Continue"
tui-test expect text "Done"
tui-test screenshot -o result.svg
tui-test close
```

### Python Quick Start

```python
import asyncio
from tui_test import TuiTest

async def main():
    async with TuiTest.ephemeral() as terminal:
        await terminal.run("my-app")
        await terminal.get_by_text("Ready").expect()
        await terminal.get_by_text("Continue").click()
        await terminal.get_by_text("Done").expect()

asyncio.run(main())
```
*[Python API reference](bindings/python/README.md) [README.md:90]*

### JavaScript Quick Start

```js
import { TuiTest } from "@microsoft/tui-test";

const terminal = TuiTest.ephemeral();

try {
  await terminal.run("my-app");
  await terminal.getByText("Ready").expect();
  await terminal.getByText("Continue").click();
  await terminal.getByText("Done").expect();
} finally {
  await terminal.closeQuiet();
}
```
*[JavaScript API reference](bindings/js/README.md) [README.md:109]*

### Rust Quick Start

```rust
use tui_test::{OpenOptions, Operation, Session};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let terminal = Session::new("example");
    terminal.open(OpenOptions::default())?;
    terminal.execute(Operation::Submit {
        data: Some("echo hello".into()),
    })?;
    terminal.get_by_text("hello").last().expect()?;
    terminal.close()?;
    Ok(())
}
```
*[Rust API reference](https://docs.rs/tui-test-rs/latest/tui_test/) [README.md:128]*

### Go Quick Start

```go
package main

import (
    "log"

    "github.com/microsoft/tui-test/bindings/go"
)

func main() {
    terminal, err := tuitest.Ephemeral("example", tuitest.ClientOptions{})
    if err != nil {
        log.Fatal(err)
    }
    defer terminal.CloseQuiet()

    if _, err := terminal.Run("my-app", nil, tuitest.SpawnOptions{}); err != nil {
        log.Fatal(err)
    }
    if err := terminal.GetByText("Ready", tuitest.TextSelectorOptions{}).Expect(tuitest.LocatorExpectOptions{}); err != nil {
        log.Fatal(err)
    }
}
```
*[Go installation and API reference](bindings/go/README.md) [README.md:157]*

**Sources:** [README.md:63-157]()

---

## Installation Architecture and Native Loading Flow

The diagram below maps user installation workflows and script entry points to code artifacts and repository structures.

**Installation Pipeline to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        HB["Homebrew Formula Installation"]
        SH["Shell Install Script"]
        PS["PowerShell Install Script"]
        PKG["Package Manager Install"]
    end

    subgraph "Code Entity Space"
        FORMULA["Formula/tui-test.rb"]
        INSTALL_SH["install/install.sh"]
        INSTALL_PS["install/install.ps1"]
        FFI["crates/tui-test-ffi"]
        LIB["TUI_TEST_NATIVE_LIBRARY"]
    end

    HB -- "Evaluates url & sha256" --> FORMULA
    SH -- "Downloads release asset" --> INSTALL_SH
    PS -- "Downloads zip archive" --> INSTALL_PS
    PKG -- "Resolves bindings & C ABI" --> FFI
    FFI -- "Loaded via override" --> LIB
```

**Sources:** [Formula/tui-test.rb:1-38](), [install/install.sh:1-180](), [install/install.ps1:1-206](), [README.md:44-58]()

---

## Runtime Native Loading Data Flow

When client libraries in Python, JavaScript, or Go initialize, they resolve the native FFI library dynamically.

**Binding Native Loading Flow**
```mermaid
graph LR
    subgraph "Client Bindings"
        JS_BIND["JavaScript @microsoft/tui-test"]
        PY_BIND["Python tui-test package"]
        GO_BIND["Go bindings/go"]
    end

    subgraph "Native Resolution Code"
        ENV_VAR["TUI_TEST_NATIVE_LIBRARY"]
        FFI_CRATE["crates/tui-test-ffi"]
        EXPORT_HEADER["tui_test.h"]
    end

    JS_BIND -- "Koffi loader" --> ENV_VAR
    PY_BIND -- "ctypes loader" --> ENV_VAR
    GO_BIND -- "purego loader" --> ENV_VAR
    ENV_VAR -- "Falls back to" --> FFI_CRATE
    FFI_CRATE -- "Exposes C ABI via" --> EXPORT_HEADER
```

**Sources:** [README.md:55-58]()

---

# Page: Core Concepts and Architecture

# Core Concepts and Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/tui-test-cli/tests/session_lifecycle.rs](crates/tui-test-cli/tests/session_lifecycle.rs)
- [crates/tui-test/src/api.rs](crates/tui-test/src/api.rs)
- [crates/tui-test/src/engine.rs](crates/tui-test/src/engine.rs)
- [crates/tui-test/src/session.rs](crates/tui-test/src/session.rs)
- [crates/tui-test/tests/runtime.rs](crates/tui-test/tests/runtime.rs)

</details>



## Purpose and Scope
This page explains the foundational concepts and architecture of `tui-test`, a cross-platform engine designed to control, inspect, test, and record shell sessions and full-screen terminal programs [README.md:1-3](). It covers the dual execution models (in-process engine vs. CLI daemon), the PTY and pluggable terminal emulator pipeline, viewports and scrollback, locators, and the recording and tracing systems. For deeper exploration of specific subsystems, refer to the linked child sections and architecture guides.

Sources: [README.md:1-3]()

---

## In-Process Engine vs. CLI Daemon Models
`tui-test` supports two primary integration models depending on how it is invoked:

1. **In-Process Engine Model (`tui-test-rs` / FFI)**: In Rust, Python, JavaScript, and Go, test scripts run sessions *in-process* [README.md:61](). The language bindings talk directly to the native `tui-test-rs` library via C FFI [README.md:55-56]() or Rust native calls, instantiating an `Engine` [crates/tui-test/src/engine.rs:44-59]() or `Session` [crates/tui-test/src/session.rs:93-109]() directly in memory without IPC overhead.
2. **CLI Daemon Model (`tui-test-cli`)**: When using the CLI, each session is managed by a background daemon process. The stateless CLI client connects to the daemon via local sockets or named pipes using a JSON-over-IPC protocol, allowing multiple CLI commands to inspect and manipulate the same long-running terminal session.

```mermaid
graph TD
    subgraph "In-Process Model (Rust / Python / JS / Go)"
        A1["Test Script"] --> B1["Language Binding"]
        B1 --> C1["tui-test-ffi / native lib"]
        C1 --> D1["Engine / Session"]
    end

    subgraph "CLI Daemon Model"
        A2["tui-test CLI Client"] -- "JSON IPC (Unix Socket / Named Pipe)" --> B2["Daemon Process"]
        B2 --> C2["Engine / Session"]
    end

    style D1 stroke-dasharray: 5 5
    style C2 stroke-dasharray: 5 5
```
Sources: [README.md:55-61](), [crates/tui-test/src/engine.rs:44-59](), [crates/tui-test/src/session.rs:93-109]()

---

## Session Lifecycle and Concurrency
The core execution runtime is managed by `Engine` [crates/tui-test/src/engine.rs:44-59]() and `Session` [crates/tui-test/src/session.rs:93-109](). 

- `Engine` coordinates operations, locking (`Mutex`, `RwLock`), lifecycle states, background recording, and trace retention [crates/tui-test/src/engine.rs:44-59]().
- `Session` owns the pseudo-terminal (`Pty`), the terminal emulator state (`TermState`), the command tracker (`CommandTracker`), and the recorder (`Recorder`) [crates/tui-test/src/session.rs:93-109]().
- A background reader thread continuously drains output bytes from the PTY master end and feeds them into the active terminal emulator backend [crates/tui-test/src/session.rs:1-9]().

```mermaid
graph TD
    subgraph "Engine & Session Runtime"
        E["Engine (engine.rs)"] --> S["Session (session.rs)"]
        S --> P["Pty (pty.rs)"]
        S --> T["TermState (emu / tracker)"]
        S --> R["Recorder (record.rs)"]
        P -- "Raw Byte Stream" --> T
        P -- "Raw Byte Stream" --> R
    end

    style E stroke-dasharray: 5 5
    style S stroke-dasharray: 5 5
```
Sources: [crates/tui-test/src/engine.rs:44-59](), [crates/tui-test/src/session.rs:93-109]()

---

## PTY and Terminal Emulator Pipeline
The engine transforms raw PTY byte streams into a structured, queryable grid through a pluggable terminal emulator architecture [README.md:1-3]().

- **PTY Layer**: Spawns shell or target processes using portable PTY abstractions, configuring dimensions (columns and rows), environment variables, and working directories [crates/tui-test/src/session.rs:120-141]().
- **Pluggable Emulators (`Backend`)**: Supports multiple terminal emulator backends (including Alacritty, Ghostty, Rio, and xterm.js via an embedded JS runtime engine) that conform to the `Emulator` trait [crates/tui-test/src/api.rs:79](), processing ANSI/DEC escape sequences into a grid of `EmuCell` instances [crates/tui-test/src/session.rs:41-43]().

```mermaid
graph TD
    subgraph "Terminal Pipeline"
        OS["Target Process / Shell"] -- "Stdout / Stderr (ANSI Bytes)" --> PTY["Pty (pty.rs)"]
        PTY -- "Raw Bytes" --> EMU["Emulator Backend (alacritty / ghostty / xterm.js)"]
        EMU -- "Grid Cell Updates" --> GRID["TermState & EmuCell Grid"]
    end

    style PTY stroke-dasharray: 5 5
    style EMU stroke-dasharray: 5 5
    style GRID stroke-dasharray: 5 5
```
Sources: [crates/tui-test/src/api.rs:79](), [crates/tui-test/src/session.rs:41-43](), [crates/tui-test/tests/session_lifecycle.rs:22-66]()

---

## Viewport and Scrollback Navigation
Terminal applications often generate output exceeding the visible screen rows. `tui-test` maintains scrollback history via `ScreenHistory` [crates/tui-test/src/session.rs:57]() while distinguishing between the active viewport and full-grid scrollback [crates/tui-test-cli/tests/session_lifecycle.rs:22-66]().
- Users and test scripts can inspect the viewport, scroll up/down/top/bottom, and query text either within the visible viewport or across the entire scrollback history (`--full`) [crates/tui-test-cli/tests/session_lifecycle.rs:30-46]().
- Viewport state tracking ensures assertions and mouse coordinates account for active scroll offsets [crates/tui-test-cli/tests/session_lifecycle.rs:32-45]().

Sources: [crates/tui-test/src/session.rs:57](), [crates/tui-test-cli/tests/session_lifecycle.rs:22-66]()

---

## Locators and Text Queries
Instead of rigid coordinate-based testing, `tui-test` provides high-level locators (`LocatorQuery`, `LocatorSelector`) to find elements by text content, regex patterns, styles, or directional anchors [crates/tui-test/tests/runtime.rs:6-12]().
- **Locators in Action**: Queries can be used to wait for text (`WaitLocator`), click elements (`Click`), or assert visibility and expectations (`Expect`) with built-in polling and timeout handling [crates/tui-test/tests/runtime.rs:81-94]().

Sources: [crates/tui-test/tests/runtime.rs:6-12](), [crates/tui-test/tests/runtime.rs:81-94]()

---

## Recording and Tracing
Observability and debugging are built directly into the engine core:
- **Automatic Recording (`Recorder`)**: Captures terminal sessions into `asciinema` (`.cast`) streams automatically (`OnFailure` or `Always` modes) or manually upon request [crates/tui-test/src/api.rs:11-18](), [crates/tui-test/src/session.rs:105]().
- **Tracing (`TraceOptions`, `TraceMode`)**: When enabled (`TraceMode::On` or `TraceMode::OnFailure`), the engine records complete failure artifacts and trace bundles containing `trace.json`, `trace.md`, `trace.html`, `session.cast`, and timeline events [crates/tui-test/tests/runtime.rs:55-144]().

Sources: [crates/tui-test/src/api.rs:11-18](), [crates/tui-test/src/session.rs:105](), [crates/tui-test/tests/runtime.rs:55-144]()

---

# Page: Configuration and Profiles

# Configuration and Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/js/src/config.ts](bindings/js/src/config.ts)
- [bindings/js/src/types.ts](bindings/js/src/types.ts)
- [crates/tui-test/src/profile.rs](crates/tui-test/src/profile.rs)
- [references/cli.md](references/cli.md)
- [references/javascript.md](references/javascript.md)
- [references/python.md](references/python.md)

</details>



## Purpose and Scope

This page documents the configuration subsystem of `tui-test`, focusing on `tui-test.toml` profiles, scrollback limits, color palette resolution, recording styles, trace modes, diagnostics limits, and configuration resolution across `crates/tui-test/src/profile.rs`, binding configuration logic (`bindings/js/src/config.ts`), and client constructors.

Sources: `crates/tui-test/src/profile.rs`, `bindings/js/src/config.ts`, `references/javascript.md`

---

## Profile Structure and `tui-test.toml`

Terminal profiles configure sessions with consistent defaults, independent of host machine terminal settings. A profile is chosen when a session opens and remains fixed for its lifetime [crates/tui-test/src/profile.rs:1-6](). Profiles are defined in `tui-test.toml` under the configuration directory [crates/tui-test/src/profile.rs:34-34]().

The default profile name constant is `DEFAULT_PROFILE` (`"default"`) [crates/tui-test/src/profile.rs:37-37](), and the fallback scrollback limit is `DEFAULT_SCROLLBACK` (`10,000` rows) [crates/tui-test/src/profile.rs:31-31](). Because terminal emulators disagree on defaults (e.g., Alacritty defaults to 10,000 while xterm.js defaults to 1,000), scrollback is always set explicitly rather than inherited [crates/tui-test/src/profile.rs:27-31]().

Sources: `crates/tui-test/src/profile.rs`

---

## Color Palette Resolution and ANSI Slots

Terminal grids store color indices rather than resolved RGB values (e.g., a cell painted with SGR 31 records palette slot 1) [crates/tui-test/src/profile.rs:7-10](). To ensure consistency between screenshot rendering and cell assertions (such as `expect --fg "#800000"`), `tui-test` uses a single `Colors` structure defined in `crates/tui-test/src/profile.rs` [crates/tui-test/src/profile.rs:11-18]().

Only the sixteen ANSI slots are configurable via TOML [crates/tui-test/src/profile.rs:95-97](). Indices 16 through 255 correspond to the standard xterm color cube and gray ramp, which are computed algorithmically rather than stored in custom themes to prevent session disagreements over color definitions [crates/tui-test/src/profile.rs:96-100]().

The `Rgb` type parses hex strings supporting both `#rgb` and `#rrggbb` formats, automatically handling optional leading hash prefixes [crates/tui-test/src/profile.rs:39-79]().

```mermaid
graph TD
    sub: "Color Resolution Architecture"
    A["SGRColorIndex"] --> B["Colors::ansi"]
    B --> C["RgbStruct"]
    C --> D["ScreenshotRenderer"]
    C --> E["LocatorAssertionEngine"]

    sub: "Code Entities"
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Relationship between SGR indices, `Colors::ansi()`, and validation components.*

Sources: `crates/tui-test/src/profile.rs`

---

## Scrollback, Recording, and Trace Modes

Client options and profile payloads accept configurations for tracing, recording, and failure artifacts across all language bindings and the CLI [bindings/js/src/types.ts:98-131](), [references/python.md:102-106]().

### Trace Modes
Traces can be configured with the following modes via `tracePayload` [bindings/js/src/config.ts:158-170]():
- `"off"`: Tracing is disabled (default).
- `"on"`: Tracing is active for all test runs.
- `"on-failure"`: Traces are only persisted when a test or assertion fails.

Traces are stored in a designated directory (defaulting to a local trace folder) and output artifacts such as `trace.html`, `session.cast`, `trace.md`, `trace.json`, and `timeline.json` [references/python.md:104-104]().

### Recording Options
Automatic recordings capture asciicast streams independently of raster screenshots [references/cli.md:96-96](). The directory for automatic recordings is validated by `recordingPayload` [bindings/js/src/config.ts:136-156]().

Sources: `bindings/js/src/types.ts`, `bindings/js/src/config.ts`, `references/python.md`

---

## Diagnostics and Failure Artifact Limits

When operations fail, diagnostic handlers output failure artifacts based on configured failure artifact modes (`"none"`, `"text"`, `"html"`, or `"all"`) [bindings/js/src/types.ts:117-121](), [bindings/js/src/config.ts:178-211]().

Artifact options include:
- `dir`: Target directory for failure reports, resolved via path utilities [bindings/js/src/config.ts:191-207]().
- `onFailure`: Controls when reports are written (`"all"`, `"html"`, `"text"`, `"none"`) [bindings/js/src/config.ts:194-199]().
- `includeRecording`: Boolean flag determining whether the asciicast recording is bundled into failure directories [bindings/js/src/config.ts:200-205]().
- `screenHistoryLimit`: Limits the number of retained recent screens for failure diagnostics [references/cli.md:20-20]().

Sources: `bindings/js/src/types.ts`, `bindings/js/src/config.ts`, `references/cli.md`

---

## Configuration Resolution Flow

Configuration is resolved hierarchically: default values are defined in `crates/tui-test/src/profile.rs`, overridden by `tui-test.toml`, further overridden by client constructor options in language bindings (`bindings/js/src/config.ts`), and finally modulated by runtime call parameters.

```mermaid
graph TD
    TOML["tui-test.toml"] -->|ParsedBy| ProfileRs["profile.rs"]
    ClientOpts["ClientOptions"] -->|ValidatedBy| ConfigTs["config.ts"]
    ProfileRs --> EngineInit["Engine Runtime Initialization"]
    ConfigTs --> EngineInit
    EngineInit --> SessionSpawn["Session Open"]

    sub: "Code Space Routing"
    style TOML fill:none,stroke:#000,stroke-width:1px
    style ProfileRs fill:none,stroke:#000,stroke-width:1px
    style ConfigTs fill:none,stroke:#000,stroke-width:1px
    style EngineInit fill:none,stroke:#000,stroke-width:1px
    style SessionSpawn fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Configuration data flow from static files and client options to the engine runtime.*

Sources: `crates/tui-test/src/profile.rs`, `bindings/js/src/config.ts`

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test-cli/src/cli.rs](crates/tui-test-cli/src/cli.rs)
- [crates/tui-test-cli/src/main.rs](crates/tui-test-cli/src/main.rs)
- [references/cli.md](references/cli.md)
- [references/javascript.md](references/javascript.md)
- [references/python.md](references/python.md)

</details>



The `tui-test` command-line interface provides a comprehensive set of tools for controlling headless terminal sessions. The CLI operates on a client-daemon architecture where most commands communicate with a background process via a local socket [crates/tui-test-cli/src/main.rs:166-216](). It is designed for both human use and AI agent integration, featuring a stable exit-code taxonomy and machine-readable JSON outputs [crates/tui-test-cli/src/cli.rs:139-178]().

## Command Architecture

The CLI is structured into several functional groups, all accessible via the primary `tui-test` binary [crates/tui-test-cli/src/cli.rs:139-178](). Global flags such as `--session` allow targeting specific named environments, while `--json` enables machine-readable responses [crates/tui-test-cli/src/cli.rs:139-178]().

### Natural Language to Code Mapping

The following diagram illustrates how high-level CLI commands map to internal `Request` types sent to the daemon through `run_remote` and `build_request`.

"CLI to Daemon Request Mapping"
```mermaid
graph TD
    subgraph "CLI Module (crates/tui-test-cli/src/cli.rs)"
        C_OPEN["Command::Open"]
        C_TYPE["Command::Type"]
        C_WAIT["Command::Wait"]
        C_EXPECT["Command::Expect"]
    end

    subgraph "Protocol Module (crates/tui-test-cli/src/protocol.rs)"
        R_OPEN["Request::Open"]
        R_WRITE["Request::Write"]
        R_WAIT["Request::WaitText"]
        R_ASSERT["Request::ExpectText"]
    end

    C_OPEN -->|build_request| R_OPEN
    C_TYPE -->|build_request| R_WRITE
    C_WAIT -->|map_wait| R_WAIT
    C_EXPECT -->|map_expect| R_ASSERT
```
Sources: [crates/tui-test-cli/src/main.rs:166-216](), [crates/tui-test-cli/src/cli.rs:1-207]()

## Command Groups

### Session and Process Commands
These commands manage the lifecycle of terminal sessions. `open` initializes a shell, while `run` executes a specific program directly [references/cli.md:7-16](). The daemon is automatically started if not already running when a session command is issued [crates/tui-test-cli/src/main.rs:58-119]().
For details, see [Session and Process Commands](#2.1).

### Input Commands
Input is handled through high-level abstractions like `type` for literal strings and `press` for named key combinations (e.g., `Ctrl+C`) [references/cli.md:58-76](). It also supports complex mouse interactions including clicks, drags, and scrolling [references/cli.md:67-73]().
For details, see [Input Commands](#2.2).

### Inspection and Wait Commands
Inspection commands like `state` and `text` retrieve the current status of the terminal emulator [references/cli.md:115-127](). The `wait` family allows scripts to block until specific conditions are met, such as the screen becoming `idle` or specific `text` appearing [references/cli.md:101-112]().
For details, see [Inspection and Wait Commands](#2.3).

### Locator and Assertion Commands
The `expect` group provides testing capabilities by asserting the state of the terminal. It supports regex matching, color-aware assertions (foreground/background), and snapshot-based testing to ensure UI consistency [references/cli.md:24-55]().
For details, see [Locator and Assertion Commands](#2.4).

### Observability Commands
Observability tools facilitate debugging and recording. `monitor` provides a live view of a session [references/cli.md:146](), while `screenshot` can generate full-color SVG or PNG images [references/cli.md:123](). `get-recording` exports the session history in asciinema format [references/cli.md:145]().
For details, see [Observability Commands](#2.5).

Sources: [references/cli.md:1-162](), [crates/tui-test-cli/src/main.rs:58-119]()

## Exit Code Taxonomy

`tui-test` employs a stable exit-code taxonomy to allow callers (especially AI agents) to programmatically distinguish between different types of outcomes [crates/tui-test-cli/src/main.rs:58-119]().

| Code | Meaning | Description |
| :--- | :--- | :--- |
| `0` | Success | Command completed successfully. |
| `1` | Assertion Failure | An `expect` command condition was not met. |
| `2` | Usage Error | Invalid CLI arguments or malformed input. |
| `3` | Session Missing | The target session does not exist or is closed. |
| `4` | IPC Error | Communication with the daemon failed. |
| `5` | Internal Error | An unexpected error occurred within the daemon. |

"Process Lifecycle and Exit Flow"
```mermaid
graph LR
    START["main"] --> PARSE["Cli::parse_from"]
    PARSE --> CMD{Command Type}
    CMD -->|Internal| DAEMON["daemon::run"]
    CMD -->|Remote| REMOTE["run_remote"]
    
    REMOTE --> REQ["build_request"]
    REQ -->|Error| EXIT2["Exit 2 (Usage)"]
    REQ --> SEND["ipc::exchange"]
    
    SEND -->|Success| RESP["print_response"]
    SEND -->|Failure| EXIT4["Exit 4 (IPC)"]
    
    RESP -->|Match Result| EXIT0["Exit 0 (Success)"]
    RESP -->|Assertion Fail| EXIT1["Exit 1 (Fail)"]
```
Sources: [crates/tui-test-cli/src/main.rs:58-119](), [crates/tui-test-cli/src/main.rs:166-216]()

## Global Options

The CLI supports several global flags that modify the behavior of all subcommands [crates/tui-test-cli/src/cli.rs:139-178]():

*   `--session <NAME>`: Targets a specific named session (also settable via `TUI_TEST_SESSION` environment variable) [crates/tui-test-cli/src/cli.rs:139-144](), [crates/tui-test-cli/src/main.rs:60]().
*   `--json`: Formats the output as a JSON object for easier parsing by scripts [crates/tui-test-cli/src/cli.rs:146-148]().
*   `--verbose`: Enables detailed logging of PTY data (`~/.tui-test/<session>.log`), useful for debugging terminal emulation issues [crates/tui-test-cli/src/cli.rs:150-153]().
*   `--failure-artifacts <DIR>`: Specifies a directory for structured failure diagnostics and reports [crates/tui-test-cli/src/cli.rs:155-157]().

Sources: [crates/tui-test-cli/src/cli.rs:139-178](), [crates/tui-test-cli/src/main.rs:58-119]()

---

# Page: Session and Process Commands

# Session and Process Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test-cli/src/cli.rs](crates/tui-test-cli/src/cli.rs)
- [crates/tui-test-cli/src/main.rs](crates/tui-test-cli/src/main.rs)
- [references/cli.md](references/cli.md)
- [references/javascript.md](references/javascript.md)
- [references/python.md](references/python.md)

</details>



This page documents the commands used to manage the lifecycle of shell sessions, underlying PTY processes, and the background daemon architecture in `tui-test`.

---

## Session and Daemon Lifecycle Architecture

`tui-test` operates on a client-daemon model implemented in `crates/tui-test-cli`. A session represents a single PTY process (either an interactive shell or a direct program execution) managed by a per-session background daemon [crates/tui-test-cli/src/main.rs:166-216]().

### Named Sessions and Sockets
Sessions are identified by a session name. If not specified via the `--session` global flag or the `TUI_TEST_SESSION` environment variable, the session defaults to `"default"` [crates/tui-test-cli/src/main.rs:60](). The daemon communicates over a local Unix domain socket or named pipe resolved via `config::socket_name(session)` [crates/tui-test-cli/src/main.rs:184]().

### Daemon Lifecycle Commands (`daemon start`, `status`, `stop`)
The CLI manages daemon processes explicitly through the `daemon` command group or implicitly via lazy spawning:
*   **`daemon start`**: Spawns the background daemon process (`Command::InternalDaemon`) for the target session [crates/tui-test-cli/src/main.rs:75-81,101-103]().
*   **`daemon status`**: Queries whether the daemon socket is active and returns process health information [crates/tui-test-cli/src/main.rs:104-106]().
*   **`daemon stop`**: Sends a termination request to the daemon, causing it to clean up its socket, PID files, and child processes [crates/tui-test-cli/src/main.rs:107-114]().

Sources: [crates/tui-test-cli/src/main.rs:60-117](), [crates/tui-test-cli/src/cli.rs:141-154]()

---

## Session and Process Command Reference

### Core Commands

| Command | Description |
| :--- | :--- |
| `open [options]` | Spawns a new shell session [references/cli.md:11](). |
| `run [options] PROGRAM [ARGS...]` | Spawns a session running a specific program directly [references/cli.md:12](). |
| `restart [--graceful-timeout MS]` | Restarts the session using the last successful spawn options [references/cli.md:14](). |
| `sessions` | Lists all active sessions [references/cli.md:15](). |
| `close [--all]` | Closes active sessions and terminates daemon processes [references/cli.md:16](). |
| `resize COLS ROWS` | Resizes the terminal grid and underlying PTY dimensions [references/cli.md:74](). |
| `signal NAME` | Sends an operating system signal (e.g., `INT`, `TERM`, `KILL`) to the process group [references/cli.md:75](). |
| `kill` | Forcefully terminates the process (shorthand or signal mapping). |

*   **`open` and `run`**: Reuse existing sessions unless `--restart` or a distinct session name is provided [references/cli.md:18](). They accept `--screen-history-limit COUNT` to configure failure diagnostic retention [references/cli.md:20]().
*   **`restart`**: Replays the last successful spawn while preserving its original working directory, options, and terminal size [references/cli.md:22](). It sends `Ctrl+C` and waits up to the graceful timeout (default 5000 ms) before forcing replacement [references/cli.md:22]().
*   **`resize`**: Adjusts dimensions for both the terminal grid and the PTY device [references/cli.md:74]().

Sources: [references/cli.md:7-23](), [references/cli.md:74-75]()

---

## Implementation Diagrams

### Command Dispatch and Daemon Spawning Flow
The following diagram bridges natural language CLI commands to code entities in `crates/tui-test-cli/src/main.rs` and `crates/tui-test-cli/src/daemon.rs`.

```mermaid
sequenceDiagram
    participant User as "User CLI"
    participant Main as "main.rs (main)"
    participant Remote as "main.rs (run_remote)"
    participant Daemon as "daemon.rs (daemon::run)"

    User->>Main: "tui-test open --session default"
    Main->>Main: "config::session_name_from_env()"
    Main->>Remote: "run_remote(session, command, ...)"
    Remote->>Remote: "connect_to_daemon()"
    Note over Remote: If socket missing, spawns Command::InternalDaemon
    Main->>Daemon: "Command::InternalDaemon -> daemon::run()"
    Daemon->>Daemon: "Listener loop / IPC handler"
    Remote->>Daemon: "ipc::exchange(conn, &request)"
    Daemon-->>Remote: "Response"
    Remote-->>Main: "Exit code"
```
Sources: [crates/tui-test-cli/src/main.rs:58-118](), [crates/tui-test-cli/src/main.rs:166-216]()

### Natural Language to Code Entity Space: Lifecycle Mapping
This diagram maps user-facing session and process commands to their corresponding internal protocol requests and daemon handlers.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_OPEN["tui-test open"]
        NL_RUN["tui-test run PROGRAM"]
        NL_RESIZE["tui-test resize COLS ROWS"]
        NL_SIGNAL["tui-test signal NAME"]
        NL_DAEMON["tui-test daemon start/stop"]
    end

    subgraph "Code_Entity_Space"
        CLI_MAIN["main.rs (main)"]
        REQ_BUILD["main.rs (build_request)"]
        PROTO_REQ["protocol.rs (Request enum)"]
        DAEMON_RUN["daemon.rs (daemon::run)"]
    end

    NL_OPEN --> CLI_MAIN
    NL_RUN --> CLI_MAIN
    NL_RESIZE --> CLI_MAIN
    NL_SIGNAL --> CLI_MAIN
    NL_DAEMON --> CLI_MAIN

    CLI_MAIN --> REQ_BUILD
    REQ_BUILD --> PROTO_REQ
    CLI_MAIN --> DAEMON_RUN
```
Sources: [crates/tui-test-cli/src/main.rs:74-117](), [crates/tui-test-cli/src/protocol.rs:1-50]()

---

## Request Mapping and Protocol Data Structures

The CLI translates command line arguments into serialized `Request` payloads defined in `crates/tui-test-cli/src/protocol.rs` before transmitting them over the IPC socket.

| CLI Subcommand | Protocol Request Variant | Associated Parameters |
| :--- | :--- | :--- |
| `open` / `run` | `Request::Open` / `Request::Run` | `shell`, `program`, `cols`, `rows`, `cwd`, `env` |
| `close` | `Request::Close` | None |
| `resize` | `Request::Resize` | `cols`, `rows` |
| `signal` | `Request::Signal` | `name` |
| `daemon start` | Internal / Process spawn | `session`, `verbose` |

Sources: [crates/tui-test-cli/src/main.rs:173-179](), [crates/tui-test-cli/src/protocol.rs:1-60]()

---

# Page: Input Commands

# Input Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test/src/input/keys.rs](crates/tui-test/src/input/keys.rs)
- [crates/tui-test/src/input/mouse.rs](crates/tui-test/src/input/mouse.rs)
- [references/cli.md](references/cli.md)
- [references/javascript.md](references/javascript.md)
- [references/python.md](references/python.md)

</details>



## Purpose and Scope

Input commands provide the primary interface for interacting with terminal sessions in `tui-test`. These commands enable typing literal text, writing raw bytes, submitting lines, sending granular keyboard events (`press`, `down`, `repeat`, `up`), executing mouse operations (`click`, `move`, `down`, `up`, `drag`, `scroll`), and navigating the session viewport and native scrollback history. 

This section covers the implementation of input translation, key name syntax, modifier encoding, SGR mouse escaping rules, scroll/viewport navigation mechanics, and Windows ConPTY input translation caveats.

Sources: [references/cli.md:58-73](), [references/python.md:72-76](), [references/javascript.md:75-79]()

---

## Keyboard Input Commands

Keyboard interaction spans high-level string helpers and low-level key event injection:
- `type TEXT`: Sends literal text character sequences to the session.
- `write DATA`: Writes raw bytes directly to the PTY stream.
- `submit [TEXT]`: Types text (if provided) followed by a return/enter key action.
- `key press KEYS...`: Evaluates key names and modifier combinations into terminal escape sequences or control codes.
- `key down KEYS...`, `key repeat KEYS...`, `key up KEYS...`: Sends explicit keyboard lifecycle events when terminal emulation modes request event reporting (`REPORT_EVENT_TYPES`).

Sources: [references/cli.md:60-66](), [crates/tui-test/src/input/keys.rs:36-51]()

---

## Key Name Syntax, Modifiers, and Input Modes

Key translation is implemented in `crates/tui-test/src/input/keys.rs`. The engine maps user-facing token strings (e.g., `Ctrl+Alt+Delete` or `F1`) into precise control sequences based on active terminal modes represented by `InputModes` [crates/tui-test/src/input/keys.rs:17-21]() and `KeyEventKind` [crates/tui-test/src/input/keys.rs:36-41]().

### Modifiers and Parsing

Modifiers are parsed via `parse_token` [crates/tui-test/src/input/keys.rs:92-122](), supporting `ctrl` / `control`, `alt` / `option`, `shift`, `super` / `command` / `cmd` / `win` / `windows`, `hyper`, and `meta`. The `Mods` struct [crates/tui-test/src/input/keys.rs:53-61]() computes standard XTerm and Kitty modifier parameter bits via `Mods::param` [crates/tui-test/src/input/keys.rs:77-84]().

### Data Flow: Natural Language Space to Code Entity Space

The following diagram illustrates how natural language keyboard commands transition from user-facing expressions through parsing routines in `crates/tui-test/src/input/keys.rs` into terminal byte sequences.

**Keyboard Translation Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Command: press Ctrl+C"]
    end

    subgraph "CodeEntitySpace"
        B["parse_token(\"Ctrl+C\")"]
        C["Mods { ctrl: true, .. }"]
        D["named(\"c\", mods, event, mode)"]
        E["control_key(...) / character(...)"]
    end

    subgraph "TerminalOutputSpace"
    F["Resulting Esc / Control Bytes"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```
Sources: [crates/tui-test/src/input/keys.rs:53-122](), [crates/tui-test/src/input/keys.rs:132-171]()

---

## ConPTY Translation Caveats

When running on Windows, terminal sessions interact with the ConPTY subsystem. This introduces specific input translation behaviors for raw byte writes (`write(data)`):
- A written `\n` arrives at the underlying application as a `Ctrl` key down followed by `Ctrl+Enter`.
- A written `\r\n` arrives as `Enter` followed by `Ctrl+Enter`.
- A written `\r` is evaluated identically to `press("Enter")`.

To correctly model a cross-platform paste operation or line break, tests should send the line break native to the platform's terminal expectation (`\r` on Windows, `\r\n` elsewhere).

Sources: [references/python.md:92-96](), [references/javascript.md:95-99]()

---

## Mouse Commands and SGR Encoding

Mouse commands simulate terminal pointer interactions using SGR mouse reporting mode (`CSI < ... M/m`). The encoder functions are defined in `crates/tui-test/src/input/mouse.rs`.

### Mouse Action Functions

| Function / Action | Implementation Reference | Description |
| :--- | :--- | :--- |
| `down` | [crates/tui-test/src/input/mouse.rs:8-15]() | Encodes an SGR mouse button press at zero-based coordinates `(x, y)` adjusted to 1-based coordinates. |
| `up` | [crates/tui-test/src/input/mouse.rs:18-25]() | Encodes an SGR mouse button release event. |
| `motion` | [crates/tui-test/src/input/mouse.rs:28-30]() | Encodes pointer motion with button-motion bit set (`35`). |
| `drag_motion` | [crates/tui-test/src/input/mouse.rs:33-40]() | Encodes drag motion preserving button and modifier bitfields (`+32`). |
| `scroll` | [crates/tui-test/src/input/mouse.rs:43-46]() | Encodes scroll wheel events (code 64 for up, 65 for down). |
| `click` | [crates/tui-test/src/input/mouse.rs:49-51]() | Combines a `down` and `up` sequence into a single click action. |

### Data Flow: Mouse Command Entity Mapping

The following diagram bridges user-facing mouse commands to SGR escape sequence generation functions in `crates/tui-test/src/input/mouse.rs`.

**Mouse Encoding Pipeline**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        MC["Mouse Click / Drag / Scroll"]
    end

    subgraph "CodeEntitySpace"
        SGR["MouseOptions::sgr_code()"]
        FN1["crates/tui-test/src/input/mouse.rs:down()"]
        FN2["crates/tui-test/src/input/mouse.rs:up()"]
        FN3["crates/tui-test/src/input/mouse.rs:scroll()"]
    end

    subgraph "PTYStreamSpace"
        ESC["CSI < button ; x ; y M/m"]
    end

    MC --> SGR
    SGR --> FN1
    SGR --> FN2
    MC --> FN3
    FN1 --> ESC
    FN2 --> ESC
    FN3 --> ESC
```
Sources: [crates/tui-test/src/input/mouse.rs:1-51]()

---

## Scroll and Viewport Navigation Commands

Viewport navigation and scrollback history commands allow inspection and traversal of terminal history buffers outside the live screen:
- `scroll up [LINES]` / `scroll down [LINES]`: Moves through native history by positive integer row offsets (default: 1 row).
- `scroll top` / `scroll bottom`: Jumps directly to the oldest available history output or returns to the live screen.
- `get viewport`: Returns viewport state metrics (`{"value":{"offset":N,"history":M}}`), where `offset` counts rows above the live screen (0 indicating live view) and `history` counts total available history rows.

### Viewport Behavioral Rules
- Ascending into scrollback history retains the historical view for text queries, locators, and screenshots (`text --full` reads history plus live independent of the viewport offset).
- New terminal output preserves historical viewing offsets until retained history expires.
- Live output follows automatically when history clears or when a terminal resize brings the viewport back to the live screen.
- Keyboard input automatically returns the active viewport to the live screen.
- Mouse input and historical locator clicks fail while the viewport displays history; callers must invoke `scroll bottom` prior to mouse interaction.

Sources: [references/cli.md:71-73](), [references/cli.md:81-93](), [references/python.md:75-77]()

---

# Page: Inspection and Wait Commands

# Inspection and Wait Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test-cli/src/cli.rs](crates/tui-test-cli/src/cli.rs)
- [crates/tui-test-cli/src/main.rs](crates/tui-test-cli/src/main.rs)
- [references/cli.md](references/cli.md)
- [references/javascript.md](references/javascript.md)
- [references/python.md](references/python.md)

</details>



Inspection and wait commands allow users, automated agents, and test scripts to observe the runtime state of a terminal session and synchronize execution based on terminal outputs, screen properties, or event milestones. These features bridge the asynchronous nature of PTY applications with the deterministic requirements of automated testing.

---

## 1. Inspection Commands

Inspection commands query the current point-in-time state of the terminal emulator grid, application process, and session metadata without altering execution flow.

### Available Inspection Subcommands

| Command | Description | Code Reference |
| :--- | :--- | :--- |
| `state` | Returns a summary of session state, modes, color palettes, and viewport text. | `[references/cli.md:119-119]()`, `[references/python.md:79-79]()` |
| `text [--full]` | Extracts plain text from the viewport or entire scrollback history (`--full`). | `[references/cli.md:120-120]()`, `[references/python.md:79-79]()` |
| `cells X Y [W H]` | Reads character cells, foreground/background colors, and styling attributes in a region. | `[references/cli.md:121-121]()`, `[references/python.md:79-79]()` |
| `get FIELD` | Retrieves a specific structured telemetry or metadata field. | `[references/cli.md:122-122]()`, `[references/python.md:80-81]()` |
| `screenshot [PATH]` | Captures terminal text or exports an SVG/PNG snapshot with background options. | `[references/cli.md:123-123]()`, `[references/python.md:88-88]()` |

Sources: `[references/cli.md:115-127](), [references/python.md:79-88]()`

### Detailed `get` Fields

The `get` command accepts specific target fields corresponding to session and emulator state structures:

*   `command`: The last command detected via shell integration OSC 133 sequences (`[references/cli.md:125-126]()`).
*   `output`: The output captured from the last executed command (`[references/cli.md:125-126]()`).
*   `exit-code`: The exit status code of the last command (`[references/cli.md:125-126]()`).
*   `cwd`: The current working directory reported via OSC 7 (`[references/cli.md:125-126]()`).
*   `cursor`: The current `(x, y)` coordinate of the application cursor (`[references/cli.md:125-126]()`).
*   `modes`: Terminal operational modes (`[references/cli.md:125-126]()`).
*   `colors`: Active palette definitions (`[references/cli.md:125-126]()`).
*   `size`: Active terminal dimensions as columns and rows (`[references/cli.md:125-126]()`).
*   `title`: The active window or tab title set by the application (`[references/cli.md:125-126]()`).
*   `clipboard`: Content currently held in the session clipboard (`[references/cli.md:125-126]()`).
*   `bells` / `bell-events`: Cumulative counts and logs of terminal audio bell events (`[references/cli.md:125-126]()`).

Sources: `[references/cli.md:115-127](), [references/python.md:80-83]()`

---

## 2. Wait Family and Polling Behavior

Wait commands block execution until a defined target condition is satisfied or a specified timeout elapses. If the condition fails to materialize within the allotted time window, an expectation or timeout failure is raised.

### Wait Commands Overview

| Command | Target Condition | Default Timeout | Code Reference |
| :--- | :--- | :--- | :--- |
| `wait command` | OSC 133 command lifecycle sequence completes | 30,000 ms | `[references/cli.md:105-105]`, `[crates/tui-test-cli/src/cli.rs:108-110]()` |
| `wait exit` | Child process termination | 30,000 ms | `[references/cli.md:106-106]`, `[crates/tui-test-cli/src/cli.rs:111-113]()` |
| `wait ready` | Prompt appearance via shell integration | 30,000 ms | `[references/cli.md:107-107]`, `[crates/tui-test-cli/src/cli.rs:114-117]()` |
| `wait idle` | Screen inactivity (no PTY writes) | 5,000 ms | `[references/cli.md:108-108]`, `[crates/tui-test-cli/src/cli.rs:105-107]()` |
| `wait title TEXT` | Window title matches pattern | 5,000 ms | `[references/cli.md:109-109]`, `[crates/tui-test-cli/src/cli.rs:102-104]()` |
| `wait clipboard [TEXT]`| Clipboard state matches or updates | 5,000 ms | `[references/cli.md:110-110]()` |
| `wait bell` | Audio bell event is dispatched | 5,000 ms | `[references/cli.md:111-111]()` |

Sources: `[references/cli.md:101-114]`, `[crates/tui-test-cli/src/cli.rs:100-130]()`

### Timeout Configuration Architecture
Timeouts are configured per category via `TimeoutArgs` in the CLI and underlying options structs in bindings:

```rust
pub struct TimeoutArgs {
    pub text: Option<u64>,
    pub idle: Option<u64>,
    pub command: Option<u64>,
    pub exit: Option<u64>,
    pub ready: Option<u64>,
}
```
Sources: `[crates/tui-test-cli/src/cli.rs:100-130]()`

---

## 3. Architecture and Data Flow

### Natural Language Space to Code Entity Space: Inspection and Wait Mapping

The following diagram maps high-level user commands and queries to their respective internal code structures and runtime operations.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["User requests 'get cursor'"]
        NL2["User requests 'wait idle'"]
        NL3["User requests 'expect text'"]
    end

    subgraph "CodeEntitySpace"
        CE1["protocol::GetField::Cursor"]
        CE2["tui_test::Session::wait_idle"]
        CE3["tui_test::LocatorQuery"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3

    CE1 --> D1["crates/tui-test-cli/src/main.rs"]
    CE2 --> D1
    CE3 --> D2["crates/tui-test/src/terminal/locator.rs"]
```
Sources: `[crates/tui-test-cli/src/cli.rs:1-30](), [crates/tui-test-cli/src/main.rs:20-30]()`

### Request Execution Sequence

This sequence diagram illustrates how an inspection or wait request flows from the CLI client through IPC to the terminal emulator backends.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CliMain [main.rs]"
    participant IPC as "IpcExchange [ipc.rs]"
    participant Protocol as "Request [protocol.rs]"
    participant Emulator as "Emulator [emu.rs]"

    User->>CLI: "tui-test get cursor"
    CLI->>IPC: "connect_to_daemon()"
    IPC->>Protocol: "Request::Get { field: GetField::Cursor }"
    Protocol->>Emulator: "emu.cursor_position()"
    Emulator-->>Protocol: "CursorCoordinates"
    Protocol-->>IPC: "Response::Value"
    IPC-->>CLI: "print_response()"
    CLI-->>User: "JSON or plaintext representation"
```
Sources: `[crates/tui-test-cli/src/main.rs:166-216]`, `[crates/tui-test-cli/src/protocol.rs:1-30]()`

---

## Summary of Cited Sources

*   `[references/cli.md]` — CLI command groupings, options, inspection output fields, and wait behavior descriptions.
*   `[crates/tui-test-cli/src/main.rs]` — Entrypoint, remote execution loop, and daemon IPC dispatch.
*   `[crates/tui-test-cli/src/cli.rs]` — CLI options parser, `TimeoutArgs`, and value conversions.
*   `[references/python.md]` / `[references/javascript.md]` — Language-specific API equivalents for inspection, `get` fields, and wait helpers.

---

# Page: Locator and Assertion Commands

# Locator and Assertion Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test/src/assert/color.rs](crates/tui-test/src/assert/color.rs)
- [crates/tui-test/src/assert/snapshot.rs](crates/tui-test/src/assert/snapshot.rs)
- [crates/tui-test/src/terminal/locator.rs](crates/tui-test/src/terminal/locator.rs)
- [references/cli.md](references/cli.md)
- [references/javascript.md](references/javascript.md)
- [references/python.md](references/python.md)

</details>



## Purpose and Scope

This page documents locator commands (`find`, `click`, `highlight`, `expect text`) and the `expect` assertion family (`title`, `exit-code`, `output`, `bell`, `snapshot`). It covers query selector construction, style filters, directional anchors, `nth` match selection, color parsing, and snapshot comparison/updating workflows in the `tui-test` engine.

Sources: [references/cli.md:24-56](), [references/cli.md:128-138]()

---

## 1. Locator Commands and Query Engine

Locator commands identify specific text or regions on the terminal screen or scrollback buffer. The CLI commands `find`, `click`, `highlight`, and `expect text` construct a structured `LocatorQuery` which is evaluated against the terminal grid via `evaluate_query` [crates/tui-test/src/terminal/locator.rs:57-65]().

### Selector Types and Options
- **Text & Regex Match**: Matches literal text or regular expressions via `Pattern::new` [crates/tui-test/src/terminal/locator.rs:126-132](). The `--full` flag expands the query scope from the active viewport to the entire scrollback buffer [references/cli.md:37-38]().
- **Style Filters**: Target specific foreground (`--fg`), background (`--bg`), and attributes (bold, dim, italic, underline, inverse, hidden, strikethrough, blink) [references/cli.md:45]().
- **Anchors**: `--after-text` and `--before-text` apply directional constraints relative to an anchor string [references/cli.md:40-41]().
- **Match Selection**: Controls which match is selected using `--match any|unique|first|last` or `--nth N` [references/cli.md:42-43]().

### Color Parsing and Attribute Matching
Color filters are parsed by `Expected::parse` in `crates/tui-test/src/assert/color.rs` supporting ANSI 256 indices (`0-255`), hex codes (`#rrggbb`), and RGB triples (`r,g,b`) [crates/tui-test/src/assert/color.rs:19-38](). The `matches` function evaluates cell colors against the session profile and emulator color table [crates/tui-test/src/assert/color.rs:77-91]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    NLText["Text: 'Save', --regex, --fg '#ff0000'"]
    NLAnchor["Anchor: --after-text 'Settings'"]
    end

    subgraph "CodeEntitySpace"
    LocatorQuery["LocatorQuery (api.rs)"]
    EvalQuery["evaluate_query() (crates/tui-test/src/terminal/locator.rs)"]
    ExpectedColor["Expected::parse() (crates/tui-test/src/assert/color.rs)"]
    ColorMatch["matches() (crates/tui-test/src/assert/color.rs)"]
    end

    NLText --> LocatorQuery
    NLAnchor --> LocatorQuery
    LocatorQuery --> EvalQuery
    NLText --> ExpectedColor
    ExpectedColor --> ColorMatch
```
Sources: [crates/tui-test/src/terminal/locator.rs:57-118](), [crates/tui-test/src/assert/color.rs:19-38](), [crates/tui-test/src/assert/color.rs:77-91]()

Sources: [references/cli.md:24-57](), [crates/tui-test/src/terminal/locator.rs:57-118](), [crates/tui-test/src/assert/color.rs:19-91]()

---

## 2. The Expect Family

Expectations evaluate terminal state immediately, returning success (exit code `0`) or failure (`1`). Unlike `wait` commands, `expect` assertions do not poll indefinitely unless wrapped by retry mechanisms in higher-level bindings.

| Command | Description |
| :--- | :--- |
| `expect text TEXT` | Asserts locator match validity [references/cli.md:132](). |
| `expect title TEXT` | Asserts window title matches `TEXT` [references/cli.md:133](). |
| `expect output TEXT` | Asserts output of the last command [references/cli.md:134](). |
| `expect exit-code CODE` | Asserts the exit code of the last completed process [references/cli.md:135](). |
| `expect bell COUNT` | Asserts cumulative bell event count [references/cli.md:136](). |
| `expect snapshot NAME` | Asserts terminal layout against a stored `.snap` baseline [references/cli.md:137](). |

### Snapshot Assertions and Updating
The `expect snapshot NAME` command serializes the current terminal grid and compares it against files stored in `__snapshots__/<name>.snap` [crates/tui-test/src/assert/snapshot.rs:16-28]().
- **Flags**: `-u` updates the snapshot baseline; `--include-style` records per-cell style shifts (colors, attributes, links); `--include-title` includes the window title [references/cli.md:137](), [crates/tui-test/src/assert/snapshot.rs:97-142]().
- **Status Types**: `SnapshotStatus` yields `Passed`, `Written`, `Updated`, or `Failed` with expected/actual string diffs [crates/tui-test/src/assert/snapshot.rs:9-14]().

```mermaid
graph TD
    subgraph "TerminalGridSpace"
    Cells["Vec<Vec<EmuCell>> (emu.rs)"]
    end

    subgraph "SerializationPipeline"
    Serialize["serialize() (src/assert/snapshot.rs)"]
    Shift["shift() (src/assert/snapshot.rs)"]
    BoxView["box_view() (src/assert/snapshot.rs)"]
    end

    subgraph "ComparisonPersistenceSpace"
    Compare["compare() (src/assert/snapshot.rs)"]
    SnapFile["__snapshots__/<name>.snap"]
    end

    Cells --> Serialize
    Serialize --> Shift
    Serialize --> BoxView
    BoxView --> Compare
    SnapFile -->|Read/Write| Compare
```
Sources: [crates/tui-test/src/assert/snapshot.rs:9-14](), [crates/tui-test/src/assert/snapshot.rs:97-142](), [crates/tui-test/src/assert/snapshot.rs:180-183]()

Sources: [references/cli.md:128-138](), [crates/tui-test/src/assert/snapshot.rs:9-183]()

---

# Page: Observability Commands

# Observability Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test-cli/src/agent_context.rs](crates/tui-test-cli/src/agent_context.rs)
- [crates/tui-test-cli/src/ansi.rs](crates/tui-test-cli/src/ansi.rs)
- [crates/tui-test-cli/src/console_input.rs](crates/tui-test-cli/src/console_input.rs)
- [crates/tui-test-cli/src/monitor.rs](crates/tui-test-cli/src/monitor.rs)
- [crates/tui-test/src/lib.rs](crates/tui-test/src/lib.rs)
- [crates/tui-test/src/record.rs](crates/tui-test/src/record.rs)
- [crates/tui-test/src/record/cast.rs](crates/tui-test/src/record/cast.rs)
- [crates/tui-test/src/record/frames.rs](crates/tui-test/src/record/frames.rs)
- [crates/tui-test/src/record/worker.rs](crates/tui-test/src/record/worker.rs)
- [crates/tui-test/src/render/encode.rs](crates/tui-test/src/render/encode.rs)
- [crates/tui-test/src/runtime.rs](crates/tui-test/src/runtime.rs)

</details>



Observability commands in `tui-test` provide mechanisms for inspecting, monitoring, recording, and documenting the state of headless terminal sessions. These commands cater to both human operators (via live monitoring, interactive capture, and SVG screenshots) and automated agents (via machine-readable context, usage manifests, and exit-code taxonomies).

## Visual Monitoring and Capture

`tui-test` supports high-fidelity visual observability through live streaming, frame rendering, and vector-based screenshots.

### Monitor (Live View)
The `monitor` command allows a human operator to watch an agent's terminal session in real time. The implementation uses a client-server frame streaming model handled in the CLI daemon [crates/tui-test-cli/src/monitor.rs:1-7]().

*   **Implementation**: The daemon renders the current terminal grid into a framed ANSI representation using `render_frame` [crates/tui-test-cli/src/monitor.rs:39-56]().
*   **Data Flow**: Frames are streamed over the session socket at approximately 20fps [crates/tui-test-cli/src/monitor.rs:4-7](). The client takes over an alternate screen in raw mode to display these frames [crates/tui-test-cli/src/monitor.rs:5-7]().
*   **UI Elements**: The frame renderer constructs borders [crates/tui-test-cli/src/monitor.rs:180-182](), embeds session metadata (shell type, dimensions, status) [crates/tui-test-cli/src/monitor.rs:111-124](), and displays a placeholder message when no session is active [crates/tui-test-cli/src/monitor.rs:156-178]().

Sources: [crates/tui-test-cli/src/monitor.rs:1-182]()

### Screenshot and Rendering
The `screenshot` command produces either plain text snapshots or full-color vector outputs.

*   **SVG Rendering**: Generates a standalone SVG document styled after terminal visualization tools, featuring window controls and styled grid cells [crates/tui-test/src/render/encode.rs:12-39]().
*   **Visual Fidelity**: Preserves true color SGR attributes, bold, italic, underline styles, and inverse video.
*   **Implementation**: Raster and SVG renderers map terminal attributes to precise pixel buffers and coordinate layouts.

Sources: [crates/tui-test/src/render/encode.rs:12-67]()

## Session Recording and Retrieval

Sessions are tracked via an asynchronous recording architecture built around asciicast v2 formats and worker threads.

### Recorder and CastWriter
The recording pipeline captures terminal byte streams, resizes, and metadata without blocking the primary engine execution loop.

*   **`Recorder`**: Manages a background worker thread via message passing (`mpsc::Sender<Message>`) [crates/tui-test/src/record.rs:17-26](). It initializes session logs and handles automatic recording state snapshots [crates/tui-test/src/record.rs:81-125]().
*   **`CastWriter`**: Responsible for writing asciinema v2 JSON headers and timestamped event rows (`"o"` for output, `"r"` for resize) to disk [crates/tui-test/src/record/cast.rs:13-126]().
*   **`worker_loop`**: Processes asynchronous `Data`, `Resize`, `Start`, `Stop`, and `Flush` messages, piping output through incremental decoders and maintaining session seed states [crates/tui-test/src/record/worker.rs:22-165]().

```mermaid
graph TD
    subgraph "Execution Runtime"
        ENG["Engine"] -->|Bytes/Resize| REC["Recorder (crates/tui-test/src/record.rs)"]
    end

    subgraph "Worker Thread"
        REC -->|mpsc::Receiver| WL["worker_loop (crates/tui-test/src/record/worker.rs)"]
        WL -->|Writes Events| CW["CastWriter (crates/tui-test/src/record/cast.rs)"]
    end

    CW -->|Asciicast v2| DISK[(".cast File")]
```
Sources: [crates/tui-test/src/record.rs:17-125](), [crates/tui-test/src/record/cast.rs:13-126](), [crates/tui-test/src/record/worker.rs:22-165]()

### Get-Recording
The `get-recording` command retrieves the `.cast` file associated with a session. Users can redirect this output to analyze timing, replay sessions using `asciinema play`, or transcode recordings into GIFs and MP4s via the raster rendering pipeline.

Sources: [crates/tui-test/src/record/cast.rs:1-126]()

## Agent Self-Documentation

To facilitate integration with Large Language Models (LLMs) and autonomous agents, `tui-test` provides self-describing commands that expose its full CLI surface and operational semantics.

### Agent Context
The `agent-context` command generates a comprehensive, versioned JSON schema of the CLI structure [crates/tui-test-cli/src/agent_context.rs:1-34]().

*   **Implementation**: Reflectively traverses the `clap` command model to ensure documentation never drifts from code [crates/tui-test-cli/src/agent_context.rs:13-21]().
*   **Content**: Emits `schema_version`, global flags, subcommand trees, argument definitions, type constraints, default values, and the stable exit-code taxonomy [crates/tui-test-cli/src/agent_context.rs:23-45]().

Sources: [crates/tui-test-cli/src/agent_context.rs:1-45]()

### Skill and Usage
*   **`skill`**: Outputs the long-form manifest guiding agent workflows.
*   **`usage`**: Prints a compact command cheatsheet for rapid lookup.

**Natural Language to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["'Show me the CLI json schema'"]
        NL2["'Watch the session live'"]
        NL3["'Start recording session'"]
    end

    subgraph "Code Entity Space"
        NL1 --> AC["agent_context::render() in crates/tui-test-cli/src/agent_context.rs"]
        NL2 --> MON["monitor::render_frame() in crates/tui-test-cli/src/monitor.rs"]
        NL3 --> REC["Recorder::start() in crates/tui-test/src/record.rs"]
    end

    AC -- "Reflects" --> CLAP["clap::CommandFactory"]
    MON -- "Streams" --> EMU["tui-test::Engine"]
    REC -- "Spawns" --> WKR["worker_loop() in crates/tui-test/src/record/worker.rs"]
```

Sources: [crates/tui-test-cli/src/agent_context.rs:13-34](), [crates/tui-test-cli/src/monitor.rs:39-56](), [crates/tui-test/src/record.rs:137-147]()

---

# Page: Rust Core Engine (crates/tui-test)

# Rust Core Engine (crates/tui-test)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test/Cargo.toml](crates/tui-test/Cargo.toml)
- [crates/tui-test/src/api.rs](crates/tui-test/src/api.rs)
- [crates/tui-test/src/engine.rs](crates/tui-test/src/engine.rs)

</details>



The core Rust library `tui-test-rs` (`crates/tui-test`) provides a headless, in-process execution engine for terminal automation, session management, input injection, text/grid inspection, assertion processing, and recording. It acts as the foundational engine leveraged by the CLI, FFI layer, and multi-language bindings.

## Core Architecture Overview

The core library coordinates terminal pseudo-terminals (PTYs), pluggable terminal emulators, structured locator queries, assertion handlers, and diagnostics/recording pipelines into a unified thread-safe runtime.

```mermaid
graph TD
    subgraph "Engine Runtime [crates/tui-test/src/engine.rs]"
        ENG["Engine [crates/tui-test/src/engine.rs:44-59]"]
        OPS["Operations & Mutex"]
        SES["Session [crates/tui-test/src/session.rs]"]
    end

    subgraph "Terminal & PTY Subsystems"
        EMU["Emulator Backends [crates/tui-test/src/terminal/emu.rs]"]
        PTY["PTY Layer [crates/tui-test/src/terminal/pty.rs]"]
        LOC["Locator Engine [crates/tui-test/src/terminal/locator.rs]"]
    end

    subgraph "Diagnostics & Recording"
        REC["Recorder [crates/tui-test/src/diagnostics/]"]
        RND["Renderer [crates/tui-test/src/render/]"]
    end

    ENG --> OPS
    ENG --> SES
    SES --> PTY
    SES --> EMU
    EMU --> LOC
    SES --> REC
    SES --> RND
```
Sources: [crates/tui-test/src/engine.rs:44-59](), [crates/tui-test/Cargo.toml:11-14]()

---

## 3.1. Engine and Operation API

The `Engine` type serves as the top-level execution runtime coordinates, managing concurrency, operation execution safety, locking strategies, and execution options via `OpenOptions` and `RunOptions` [crates/tui-test/src/api.rs:78-139](). The API defines the `TuiTestError` taxonomy to capture assertion failures, usage violations, and operational timeouts [crates/tui-test/src/api.rs:29-40]().

For details, see [Engine and Operation API](#3.1).

Sources: [crates/tui-test/src/engine.rs:44-59](), [crates/tui-test/src/api.rs:78-139]()

---

## 3.2. Session Lifecycle and Runtime Registry

Sessions manage the interactive lifetime of a spawned process or shell. The `Session` struct handles core control flows such as opening, writing, resizing, and scrolling [crates/tui-test/src/session.rs](). Background reader and watcher threads process raw PTY byte streams into the terminal emulator state (`TermState`), guarded by runtime registry mechanisms.

For details, see [Session Lifecycle and Runtime Registry](#3.2).

Sources: [crates/tui-test/src/engine.rs:34-37]()

---

## 3.3. PTY and Terminal Backends

The PTY layer interfaces with the operating system using `portable-pty`, feeding raw byte streams into pluggable terminal emulator backends (`Alacritty`, `Ghostty`, `Rio`, and `xterm.js`) over a shared `EmuCell` grid model.

For details, see [PTY and Terminal Backends](#3.3).

Sources: [crates/tui-test/src/terminal/pty.rs:1-15](), [crates/tui-test/Cargo.toml:17-48]()

### 3.3.1. Emulator Abstraction and Conformance

Terminal emulation relies on `emu.rs` for grid and cell representations, governed by the `Backend` trait [crates/tui-test/src/terminal/emu.rs](). A shared conformance test harness validates that all plugged backends execute state transitions identically.

For details, see [Emulator Abstraction and Conformance](#3.3.1).

Sources: [crates/tui-test/src/terminal/emu.rs:1-45]()

### 3.3.2. Ghostty and xterm.js Backends

Advanced terminal features are supported via optional backends: the `libghostty-vt` adapter (`ghostty/mod.rs`, `core.rs`) and the `rquickjs`-driven `xterm.js` backend utilizing a vendored `shim.js` asset.

For details, see [Ghostty and xterm.js Backends](#3.3.2).

Sources: [crates/tui-test/Cargo.toml:17-20]()

### 3.3.3. Locators and Text Queries

The locator engine parses `LocatorQuery` and `LocatorSelector` definitions to perform advanced text, style, and link queries, supporting directional anchors, composite filtering, and trace-backed match selection [crates/tui-test/src/api.rs:10-14]().

For details, see [Locators and Text Queries](#3.3.3).

Sources: [crates/tui-test/src/api.rs:10-14](), [crates/tui-test/src/terminal/locator.rs:1-45]()

---

## 3.4. Recording and Rendering

The recording and rendering pipelines capture execution sessions as asciicasts, sample frames, and render raster or SVG assets via font resolution engines.

For details, see [Recording and Rendering](#3.4).

Sources: [crates/tui-test/Cargo.toml:20-23]()

### 3.4.1. Asciicast Recording Pipeline

Session recording uses `Recorder`, `Capture`, and `CastWriter` to asynchronously capture terminal byte streams and frame timestamps into structured `.cast` files.

For details, see [Asciicast Recording Pipeline](#3.4.1).

Sources: [crates/tui-test/src/engine.rs:137-141]()

### 3.4.2. Raster, SVG and Media Encoding

The rendering subsystem (`raster.rs`, `svg.rs`) handles font resolution (`font.rs`, `nerd_font.rs`) and encodes visual terminal states into PNG, APNG, GIF, or MP4 formats.

For details, see [Raster, SVG and Media Encoding](#3.4.2).

Sources: [crates/tui-test/Cargo.toml:20-23]()

---

## 3.5. Diagnostics, Traces and Failure Artifacts

The diagnostics subsystem captures `FailureObservation` objects, logs expectation and input discrepancies, and generates comprehensive markdown, HTML, and JSON failure reports within structured artifact directories.

For details, see [Diagnostics, Traces and Failure Artifacts](#3.5).

Sources: [crates/tui-test/src/engine.rs:23-30]()

---

## 3.6. Shell Integration

To track prompt boundaries and working directories accurately, `tui-test` injects shell-specific integration scripts (supporting bash, zsh, fish, PowerShell, pwsh, cmd, xonsh, elvish, and nushell) implementing OSC 133 prompt telemetry and OSC 7 CWD reporting.

For details, see [Shell Integration](#3.6).

Sources: [crates/tui-test/src/api.rs:9-10]()

---

# Page: Engine and Operation API

# Engine and Operation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test/src/api.rs](crates/tui-test/src/api.rs)
- [crates/tui-test/src/engine.rs](crates/tui-test/src/engine.rs)
- [crates/tui-test/src/locator_query.rs](crates/tui-test/src/locator_query.rs)

</details>



This page documents the core execution runtime of `tui-test`, focusing on the `Engine` architecture, session options (`OpenOptions` and `RunOptions`), the operation lifecycle, thread synchronization and cancellation strategies, and the `TuiTestError` taxonomy defined in `crates/tui-test/src/api.rs` and `crates/tui-test/src/engine.rs`.

---

## 1. Engine Execution Runtime

The `Engine` struct serves as the primary in-process controller for a single managed terminal session. It coordinates background reader threads, terminal emulator states, PTY allocation, recording pipelines, and synchronous operation execution.

### Engine Architecture and Locking Topology

The runtime utilizes a multi-layered locking strategy to handle concurrent execution, session re-spawning, and cancellation interrupts without deadlocking. 

```mermaid
graph TD
    subgraph "Engine Struct [crates/tui-test/src/engine.rs:44-59]"
        O["operations: Mutex<()>"]
        L["lifecycle: RwLock<()>"]
        P["pending_lifecycle: AtomicUsize"]
        S["session: RwLock<Option<TerminalSession>>"]
        Sp["spawn_spec: Mutex<Option<SpawnSpec>>"]
        It["interrupt: Mutex<Option<InterruptTarget>>"]
    end
    O -->|"serializes"| OpExec["Operation Execution"]
    L -->|"guards"| Lifecyle["Open / Close / Restart"]
    S -->|"accesses"| TermSession["TerminalSession State"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Engine struct locking primitives mapping to runtime operations.*

Sources: `[crates/tui-test/src/engine.rs:44-59]()`

---

## 2. Configuration Options (`OpenOptions`, `RunOptions`, and `Timeouts`)

Sessions are instantiated via explicit configuration structs that separate terminal emulation parameters from process execution arguments.

### `OpenOptions` and `RunOptions`

`OpenOptions` targets shell-based sessions (using a resolved `Shell` configuration), while `RunOptions` targets explicit program execution with command arguments (`program` and `args`). Both share common terminal layout parameters (`cols`, `rows`), environment variables (`env`), working directory (`cwd`), timeouts, recording policies, and styling rules.

```mermaid
graph TD
    subgraph "Configuration API [crates/tui-test/src/api.rs:78-139]"
        OO["OpenOptions"]
        RO["RunOptions"]
        TO["Timeouts"]
        AR["AutomaticRecording"]
        
        OO -->|contains| TO
        RO -->|contains| TO
        OO -->|contains| AR
        RO -->|contains| AR
    end
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Session options hierarchy and timeout delegation.*

Sources: `[crates/tui-test/src/api.rs:78-139]()`

Timeout resolution utilizes a cascading precedence model where operation-specific timeouts override session defaults, which in turn override global profile defaults:

```rust
// crates/tui-test/src/api.rs:66-74
pub fn with_overrides(self, overrides: Self) -> Self {
    Self {
        text: overrides.text.or(self.text),
        idle: overrides.idle.or(self.idle),
        command: overrides.command.or(self.command),
        exit: overrides.exit.or(self.exit),
        ready: overrides.ready.or(self.ready),
    }
}
```
Sources: `[crates/tui-test/src/api.rs:66-74]()`

---

## 3. The Operation Enum and Execution Flow

Operations executed against the `Engine` are tracked via `OperationMetadata`, recording sequence numbers, start times, interruption generations, and screen state differentials.

```mermaid
sequenceDiagram
    participant Client as "Client / Binding"
    participant Eng as "Engine [crates/tui-test/src/engine.rs]"
    participant Sess as "TerminalSession"
    
    Client->>Eng: Execute Operation
    Eng->>Eng: Acquire operations Mutex
    Eng->>Sess: Check cancellation / WaitContext
    Sess-->>Eng: Visual State / Buffer
    Eng->>Eng: Record OperationMetadata
    Eng-->>Client: OperationResult / Error
```
*Figure 3: Operation execution data flow through the Engine runtime.*

Sources: `[crates/tui-test/src/engine.rs:44-210]()`

---

## 4. Locking and Cancellation Strategy

To support asynchronous cancellation and clean session termination, the engine employs a `LifecycleRequest` RAII guard combined with atomic generation counters (`interrupt_generation`) and atomic pending counters (`pending_lifecycle`).

```rust
// crates/tui-test/src/engine.rs:61-74
struct LifecycleRequest<'a>(&'a AtomicUsize);

impl<'a> LifecycleRequest<'a> {
    fn new(pending: &'a AtomicUsize) -> Self {
        pending.fetch_add(1, Ordering::AcqRel);
        Self(pending)
    }
}

impl Drop for LifecycleRequest<'_> {
    fn drop(&mut self) {
        self.0.fetch_sub(1, Ordering::AcqRel);
    }
}
```
Sources: `[crates/tui-test/src/engine.rs:61-74]()`

When an operation checks for cancellation during long-polling waits (e.g., waiting for text matching or process exit), it evaluates the `WaitContext`:

```rust
// crates/tui-test/src/engine.rs:76-89
struct WaitContext<'a> {
    session: &'a TerminalSession,
    request_cancelled: &'a dyn Fn() -> bool,
}

impl WaitContext<'_> {
    fn check_cancelled(&self) -> Result<(), TuiTestError> {
        if (self.request_cancelled)() {
            Err(TuiTestError::assertion("operation was cancelled"))
        } else {
            Ok(())
        }
    }
}
```
Sources: `[crates/tui-test/src/engine.rs:76-89]()`

---

## 5. `TuiTestError` and Error Taxonomy

Errors generated across the engine, assertion suites, and locator expression parsers are unified under the `TuiTestError` structure, mapping directly to stable exit codes across CLI and FFI boundaries.

Locator expression validation further ensures that complex node graphs (such as combined text, style, and filter queries) remain within bounded memory and depth constraints:

```rust
// crates/tui-test/src/locator_query.rs:49-55
pub fn into_query(self) -> Result<LocatorQuery, TuiTestError> {
    if self.nodes.is_empty() || self.nodes.len() > 256 || self.root >= self.nodes.len() {
        return Err(TuiTestError::usage(
            "locator expression requires 1..256 nodes and a valid root",
        ));
    }
...
```
Sources: `[crates/tui-test/src/locator_query.rs:49-55]()`

---

# Page: Session Lifecycle and Runtime Registry

# Session Lifecycle and Runtime Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test-cli/tests/session_lifecycle.rs](crates/tui-test-cli/tests/session_lifecycle.rs)
- [crates/tui-test/src/lib.rs](crates/tui-test/src/lib.rs)
- [crates/tui-test/src/record.rs](crates/tui-test/src/record.rs)
- [crates/tui-test/src/record/cast.rs](crates/tui-test/src/record/cast.rs)
- [crates/tui-test/src/record/frames.rs](crates/tui-test/src/record/frames.rs)
- [crates/tui-test/src/record/worker.rs](crates/tui-test/src/record/worker.rs)
- [crates/tui-test/src/render/encode.rs](crates/tui-test/src/render/encode.rs)
- [crates/tui-test/src/runtime.rs](crates/tui-test/src/runtime.rs)
- [crates/tui-test/src/session.rs](crates/tui-test/src/session.rs)
- [crates/tui-test/tests/core_lifecycle.rs](crates/tui-test/tests/core_lifecycle.rs)
- [crates/tui-test/tests/runtime.rs](crates/tui-test/tests/runtime.rs)

</details>



## Purpose and Scope
This document details the session lifecycle and runtime registry architecture within the core Rust library (`tui-test`). It covers how a terminal session is initialized via `Session::open`, the internal structure of `TermState`, active PTY communication channels handled by reader and process watcher threads, core operations like writing, resizing, and scrolling, and the thread-safe management of sessions through `SessionRegistry` and its concurrency primitives.

---

## Session Opening and `TermState`
A managed terminal session links an underlying pseudo-terminal (`Pty`) with a terminal emulator backend and a background recorder. The entry point for creating a session is `Session::open`, which validates parameters, configures display styles, builds the emulator backend, and spawns background worker threads [crates/tui-test/src/session.rs:120-187]().

Before spawning the PTY, `Session::open` validates the rendering style, terminal dimensions via `validate_size`, and the working directory via `validate_cwd` [crates/tui-test/src/session.rs:136-141](). It instantiates a `TermState` structure to encapsulate the active grid model and metadata [crates/tui-test/src/session.rs:41-69]().

```mermaid
graph TD
    A["Session::open"] --> B["style.validate"]
    A --> C["validate_size"]
    A --> D["validate_cwd"]
    A --> E["backend.build_with_bells"]
    E --> F["TermState"]
    F --> G["Recorder::create_at"]
    G --> H["Pty::spawn"]
```
*Sources: [crates/tui-test/src/session.rs:120-187]()*

The `TermState` struct maintains session metrics and display buffers:
* `emu`: A boxed `dyn Emulator` implementation storing the active grid cells [crates/tui-test/src/session.rs:42]().
* `profile`: The color and capability profile assigned at startup [crates/tui-test/src/session.rs:45]().
* `tracker`: A `CommandTracker` monitoring shell-integration OSC sequences [crates/tui-test/src/session.rs:52]().
* `screen_history`: A rolling buffer governed by `DiagnosticRetentionOptions` [crates/tui-test/src/session.rs:57]().
* Exit statuses (`exited`, `exit_signal`, `exit_error`) tracking process termination [crates/tui-test/src/session.rs:65-67]().

*Sources: [crates/tui-test/src/session.rs:41-91]()*

---

## Core Operations: Write, Resize, and Scroll
The `Session` struct exposes runtime control primitives that manipulate the terminal state without blocking output ingestion streams.

### Writing Input
Data written to the session is transmitted directly to the PTY file descriptor via the `pty` handle (`Arc<Pty>`) [crates/tui-test/src/session.rs:99](). Concurrently, the byte stream is funneled through the `Recorder` and parsed by the terminal emulator.

### Resizing
Resizing a session updates the PTY window geometry (`cols` and `rows`), notifying both the underlying operating system PTY driver and the terminal emulator grid reflow algorithm. Resize events are propagated to any active recording stream via `Recorder::on_resize` [crates/tui-test/src/record.rs:181-187]().

### Scrolling and Viewport Navigation
Scrollback and viewport navigation are handled directly against the emulator history buffers. Operations such as `scroll up`, `scroll down`, `scroll top`, and `scroll bottom` modify the active rendering offset without mutating the backing text history [crates/tui-test-cli/tests/session_lifecycle.rs:22-66]().

```mermaid
graph TD
    Client["Test Client / CLI"] -->|Write Input| PTY["Pty (Bytes)"]
    Client -->|Resize(cols, rows)| Emulator["Emulator Grid Reflow"]
    Client -->|Scroll(Direction)| Viewport["TermState Viewport Offset"]
    PTY --> Reader["Reader Thread"]
    Reader --> Emulator
```
*Sources: [crates/tui-test/src/session.rs:93-109](), [crates/tui-test-cli/tests/session_lifecycle.rs:22-66]()*

*Sources: [crates/tui-test/src/session.rs:93-109](), [crates/tui-test-cli/tests/session_lifecycle.rs:22-66]()*

---

## Reader and Process Watcher Threads
Each active `Session` instance maintains two background threads to process asynchronous output and manage child process lifecycles [crates/tui-test/src/session.rs:107-108]().

1. **Reader Thread**: Continuously reads raw output bytes from the PTY output stream, feeds them to the terminal emulator `Emulator::process` parser, logs activity via `Logger`, and records telemetry via `Recorder` [crates/tui-test/src/session.rs:107]().
2. **Process Watcher Thread**: Monitors the child process PID (`child_pid`), capturing exit codes, signals, and execution termination states to populate `TermState::exited` [crates/tui-test/src/session.rs:108]().

```mermaid
graph TD
    subgraph "SessionRuntime"
        Session["Session struct"]
        ReaderThread["JoinHandle (Reader)"]
        WatcherThread["JoinHandle (Process Watcher)"]
    end
    subgraph "OS_Layer"
        PTYStream["PTY Master File Descriptor"]
        ChildProcess["Child Process (PID)"]
    end

    Session -->|Spawns| ReaderThread
    Session -->|Spawns| WatcherThread
    ReaderThread -->|Reads Output| PTYStream
    WatcherThread -->|Waits On| ChildProcess
```
*Sources: [crates/tui-test/src/session.rs:93-109]()*

*Sources: [crates/tui-test/src/session.rs:93-109]()*

---

## Runtime Registry and Generation Concurrency Primitive
The `SessionRegistry` coordinates session ownership, lookups, and concurrent access within the engine runtime [crates/tui-test/src/runtime.rs](). It handles named session namespaces and provides thread-safe access control using generation counters and lock primitives.

Sessions managed by the registry ensure that stale references or overlapping test executions cannot mutate active terminal states inconsistently.

```mermaid
graph TD
    Registry["SessionRegistry"] -->|Maps Name to SessionHandle| SessionsMap["HashMap<String, SessionHandle>"]
    SessionsMap --> Handle["SessionHandle"]
    Handle --> Engine["Engine Instance"]
    Engine --> ActiveSession["Session Runtime"]
```
*Sources: [crates/tui-test/src/runtime.rs:1-35]()*

*Sources: [crates/tui-test/src/runtime.rs:1-35]()*

---

## Session Lifecycle Tests
The core engine and CLI layers are validated via rigorous integration test suites covering startup errors, concurrent input handling, trace retention policies, and clean teardowns.

* **Core Lifecycle Tests**: Defined in `crates/tui-test/tests/core_lifecycle.rs`, these tests validate child process fixtures, named session waits, and invalid capture style rejections [crates/tui-test/tests/core_lifecycle.rs:175-220]().
* **Session Lifecycle CLI Tests**: Defined in `crates/tui-test-cli/tests/session_lifecycle.rs`, these tests exercise scrollback mechanics, native bounds checks, capture background parsing errors, and terminal dimension constraints [crates/tui-test-cli/tests/session_lifecycle.rs:22-96]().
* **Runtime Trace Tests**: Defined in `crates/tui-test/tests/runtime.rs`, validating trace bundle retention across different `TraceMode` configurations (`Off`, `On`, `OnFailure`) [crates/tui-test/tests/runtime.rs:55-145]().

*Sources: [crates/tui-test/tests/core_lifecycle.rs:1-220](), [crates/tui-test-cli/tests/session_lifecycle.rs:1-96](), [crates/tui-test/tests/runtime.rs:1-145]()*

---

# Page: PTY and Terminal Backends

# PTY and Terminal Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test/src/terminal/backend.rs](crates/tui-test/src/terminal/backend.rs)
- [crates/tui-test/src/terminal/mod.rs](crates/tui-test/src/terminal/mod.rs)
- [crates/tui-test/src/terminal/pty.rs](crates/tui-test/src/terminal/pty.rs)

</details>



## Purpose and Scope
This page provides a high-level overview of the Pseudo-Terminal (PTY) layer and the pluggable terminal emulator backends in the `tui-test` core library (`crates/tui-test`). The subsystem is responsible for spawning shell processes, managing cross-platform PTY streams, normalizing process signals, and feeding raw ANSI bytes into pluggable terminal emulation backends (`Alacritty`, `Ghostty`, `Rio`, and `xterm.js`) which maintain a shared cell grid abstraction.

As this is a parent page, it introduces the architecture and links to detailed child pages for specific subsystems:
- For emulator traits, cell models, and backend conformance tests, see [Emulator Abstraction and Conformance](#3.3.1).
- For native bindings and wrapper details for `libghostty-vt` and `rquickjs`-driven `xterm.js`, see [Ghostty and xterm.js Backends](#3.3.2).
- For text queries, style filtering, and spatial locators, see [Locators and Text Queries](#3.3.3).

Sources: [crates/tui-test/src/terminal/mod.rs:1-15](), [crates/tui-test/src/terminal/backend.rs:1-30]()

---

## PTY Management and Process Control
The PTY layer (`crates/tui-test/src/terminal/pty.rs`) encapsulates platform-specific process spawning via the `portable-pty` crate. It manages the master PTY descriptor, input writer handles, and child process status monitoring.

*   **Spawning**: `Pty::spawn` configures dimensions, environment variables (defaulting `TERM` to `xterm-256color`), and working directories [crates/tui-test/src/terminal/pty.rs:176-188]().
*   **Non-Blocking IO**: On Unix platforms, a `CancellableReader` wraps the master descriptor with polling mechanisms to handle clean shutdowns and output draining without blocking indefinitely [crates/tui-test/src/terminal/pty.rs:23-70]().
*   **Process Status**: `child_status` queries process exit codes and signals cross-platform, handling Windows handles and Unix status codes [crates/tui-test/src/terminal/pty.rs:93-121]().

Title: "PTY Spawning and IO Architecture"
```mermaid
graph TD
    subgraph "crates/tui-test/src/terminal/pty.rs"
        A["Pty::spawn"] --> B["portable-pty::native_pty_system"]
        B --> C["Pty"]
        C --> D["CancellableReader"]
        C --> E["child_status"]
    end
    
    A -- "spawns" --> F["MasterPty & ChildProcess"]
    D -- "reads raw bytes" --> G["Emulator::process"]
```
Sources: [crates/tui-test/src/terminal/pty.rs:1-189]()

---

## Pluggable Terminal Emulators and Backends
The terminal emulation layer abstracts different underlying terminal emulators behind the `Backend` enum and the `Emulator` trait (`crates/tui-test/src/terminal/backend.rs`). This design allows sessions to execute tests against multiple distinct ANSI parsing engines to guarantee fidelity across tools.

Supported backends include:
*   **Alacritty**: The default high-performance Rust terminal emulator backend (`AlacrittyEmu`) [crates/tui-test/src/terminal/backend.rs:21-23]().
*   **Ghostty**: Powered by `libghostty-vt` when the `ghostty` feature is enabled (`GhosttyEmu`) [crates/tui-test/src/terminal/backend.rs:24-25]().
*   **Rio**: High-performance WebGPU-oriented terminal parser backend (`RioEmu`) [crates/tui-test/src/terminal/backend.rs:26-27]().
*   **xterm.js**: JavaScript-based parser executed via `rquickjs` (`XtermJsEmu`) [crates/tui-test/src/terminal/backend.rs:28-29]().

Title: "Backend Construction and Emulator Trait Mapping"
```mermaid
classDiagram
    class Backend {
        <<enumeration>>
        Alacritty
        Ghostty
        Rio
        Xtermjs
        +build(cols, rows, profile) Box~Emulator~
        +build_with_bells(...) Box~Emulator~
    }
    class Emulator {
        <<trait>>
        +process(bytes)
        +viewable_rows()
        +cursor()
    }
    class AlacrittyEmu {
        +new()
    }
    class GhosttyEmu {
        +new()
    }
    class RioEmu {
        +new()
    }
    class XtermJsEmu {
        +new()
    }

    Backend --> Emulator : "builds"
    Emulator <|.. AlacrittyEmu
    Emulator <|.. GhosttyEmu
    Emulator <|.. RioEmu
    Emulator <|.. XtermJsEmu
```
Sources: [crates/tui-test/src/terminal/backend.rs:18-97](), [crates/tui-test/src/terminal/mod.rs:1-15]()

For further details on how these backends implement the `Emulator` trait and ensure identical behavior through conformance test suites, see [Emulator Abstraction and Conformance](#3.3.1) and [Ghostty and xterm.js Backends](#3.3.2).

---

## Locators and Text Queries
To inspect terminal state, `tui-test` provides a locator engine (`crates/tui-test/src/terminal/locator.rs`) that searches the normalized terminal cell grid for specific strings, styles, links, and directional anchors. 

For complete documentation on query composition, filtering, and match selection, see [Locators and Text Queries](#3.3.3).

Sources: [crates/tui-test/src/terminal/mod.rs:1-15]()

---

# Page: Emulator Abstraction and Conformance

# Emulator Abstraction and Conformance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test/src/terminal/alacritty.rs](crates/tui-test/src/terminal/alacritty.rs)
- [crates/tui-test/src/terminal/backend.rs](crates/tui-test/src/terminal/backend.rs)
- [crates/tui-test/src/terminal/conformance.rs](crates/tui-test/src/terminal/conformance.rs)
- [crates/tui-test/src/terminal/emu.rs](crates/tui-test/src/terminal/emu.rs)
- [crates/tui-test/src/terminal/mod.rs](crates/tui-test/src/terminal/mod.rs)
- [crates/tui-test/src/terminal/rio.rs](crates/tui-test/src/terminal/rio.rs)

</details>



This page documents the terminal emulator abstraction layer (`emu.rs`), the backend registry and construction trait (`backend.rs`), and the backend-agnostic conformance test harness (`conformance.rs`) located in the `crates/tui-test` core engine [crates/tui-test/src/terminal/mod.rs]().

---

## 1. The Emulator Seam and Backend Selection

The `tui-test` core engine drives a PTY byte stream and interprets the results through a neutral terminal emulator abstraction. [`Emulator`] is the core trait defining the contract between PTY execution and cell grid inspection [crates/tui-test/src/terminal/emu.rs:1-6]. By abstracting the emulator backend, alternative emulation engines (`Alacritty`, `Ghostty`, `Rio`, and `xterm.js`) can be swapped interchangeably without altering rendering, assertion engines, monitors, or IPC daemons.

Command, exit code, and current working directory (CWD) tracking are deliberately excluded from the `Emulator` trait. Instead, these are derived from raw PTY byte streams by [`crate::terminal::integration`] [crates/tui-test/src/terminal/emu.rs:7-11]. This decoupled design ensures that all backends exhibit identical shell-integration behavior by construction.

Terminal backends are enumerated by the [`Backend`] type, which handles configuration parsing and builder routing [crates/tui-test/src/terminal/backend.rs:18-70]:

```mermaid
graph TD
    sub1["CLIOrConfiguration"] -->|ParseStr| B["Backend"]
    B -->|Calls| BB["Backend::build"]
    BB -->|Alacritty| AA["AlacrittyEmu::new"]
    BB -->|Ghostty| GG["GhosttyEmu::new"]
    BB -->|Rio| RR["RioEmu::new"]
    BB -->|Xtermjs| XX["XtermJsEmu::new"]
    AA --> EM["Box<dyn Emulator>"]
    GG --> EM
    RR --> EM
    XX --> EM
```
*Sources: [crates/tui-test/src/terminal/emu.rs:1-12](), [crates/tui-test/src/terminal/backend.rs:18-70]()*

The `Backend` enum defines methods to select and construct emulator instances, supporting optional compilation features for `ghostty`, `rio`, and `xtermjs` [crates/tui-test/src/terminal/backend.rs:32-97].

Sources: [crates/tui-test/src/terminal/emu.rs:1-12](), [crates/tui-test/src/terminal/backend.rs:18-97]()

---

## 2. Grid and Neutral Cell Vocabulary

To unify different terminal implementations, `tui-test` translates backend-specific cell grids into a neutral vocabulary centered around [`EmuCell`] [crates/tui-test/src/terminal/alacritty.rs:1-5].

### Cursor Shapes and Terminal Modes
* **[`CursorShape`]**: Represents cursor rendering shapes (`Block`, `Underline`, `Bar`) set via `DECSCUSR` (`CSI Ps SP q`) [crates/tui-test/src/terminal/emu.rs:18-29].
* **[`TerminalMode`]**: A closed set of terminal modes (`ApplicationCursorKeys`, `ApplicationKeypad`, `Origin`, `Wraparound`, `Insert`, `FocusEvents`, `BracketedPaste`, `AlternateScreen`, `CursorVisible`) that every backend must report uniformly [crates/tui-test/src/terminal/emu.rs:64-105].

### Cell Normalization Data Flow
Each backend maps its native grid cells to [`EmuCell`] structures containing character sequences, foreground/background colors, attributes (`Attrs`), underline formatting (`UnderlineStyle`), and hyperlinks [crates/tui-test/src/terminal/alacritty.rs:108-154]:

```mermaid
graph TD
    PTY["PTYByteStream"] -->|FeedsBytes| PROC["Emulator::process"]
    PROC -->|AlacrittyInternalGrid| CFA["cell_from_alac"]
    PROC -->|RioInternalGrid| CFR["cell_from_rio"]
    CFA --> EC["EmuCell"]
    CFR --> EC
    EC --> VIEW["viewable_rows / full_rows"]
    EC --> RENDER["Raster / SVG / Asciicast Renderer"]
```
*Sources: [crates/tui-test/src/terminal/alacritty.rs:108-154](), [crates/tui-test/src/terminal/rio.rs:121-141]()*

For example, `cell_from_alac` handles wide character spacing (`WIDE_CHAR_SPACER` and `LEADING_WIDE_CHAR_SPACER`) and maps alacritty cell attributes to neutral bitflags [crates/tui-test/src/terminal/alacritty.rs:108-154]. Similarly, `cell_from_rio` maps `rio-vt` squares and styles into the same `EmuCell` representation [crates/tui-test/src/terminal/rio.rs:121-141].

Sources: [crates/tui-test/src/terminal/emu.rs:18-105](), [crates/tui-test/src/terminal/alacritty.rs:108-154](), [crates/tui-test/src/terminal/rio.rs:121-141]()

---

## 3. The Conformance Test Harness

Because multiple emulator implementations exist behind the [`Emulator`] trait, swapping emulators must not alter assertions or test outcomes. The backend-agnostic conformance suite defined in [`crate::terminal::conformance`] validates all backends against identical byte inputs and behavioral checks [crates/tui-test/src/terminal/conformance.rs:1-17].

### The Conformance Macro and Divergences
Backends opt into the test suite using the `emulator_conformance_tests!` macro, optionally declaring known architectural limitations via the [`Divergence`] enum [crates/tui-test/src/terminal/conformance.rs:18-85]:

* **[`Divergence::UnderlineColorNeedsAStyle`]**: The backend records underline colors only if an underline style is explicitly present.
* **[`Divergence::ClipboardUnsupported`]**: Clipboard OSC 52 read/write is unavailable.
* **[`Divergence::HyperlinkHasNoId`]**: The backend stores hyperlink URIs but drops the `id=` parameter.
* **[`Divergence::NoKittyKeyboard`]**: Kitty keyboard protocol is not implemented.
* **[`Divergence::RisDoesNotResetCursorVisibility`]**: `RIS` reset sequence does not restore `DECTCEM` cursor visibility.
* **[`Divergence::NoLegacyAlternateScreen`]**: Older alternate screen codes like `CSI ?47 h` are ignored in favor of `CSI ?1049 h`.

```mermaid
graph TD
    MACRO["emulator_conformance_tests!"] -->|ExpandsTests| TC1["conformance_viewport_scrolls_without_input"]
    MACRO -->|ExpandsTests| TC2["conformance_sgr_and_color_translation"]
    MACRO -->|ExpandsTests| TC3["conformance_cursor_and_mode_tracking"]
    TC1 --> ALAC["AlacrittyEmu"]
    TC2 --> GHOST["GhosttyEmu"]
    TC3 --> RIO["RioEmu"]
    TC3 --> XTERM["XtermJsEmu"]
    ALAC -->|AssertsIdenticalGrid| PASS["ConformancePassed"]
    GHOST -->|AssertsIdenticalGrid| PASS
    RIO -->|AssertsIdenticalGrid| PASS
    XTERM -->|AssertsIdenticalGrid| PASS
```
*Sources: [crates/tui-test/src/terminal/conformance.rs:1-85]()*

Sources: [crates/tui-test/src/terminal/conformance.rs:1-85]()

---

# Page: Ghostty and xterm.js Backends

# Ghostty and xterm.js Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/vendor-xtermjs.sh](.github/scripts/vendor-xtermjs.sh)
- [.github/workflows/xtermjs-update.yml](.github/workflows/xtermjs-update.yml)
- [crates/tui-test/assets/xtermjs/shim.js](crates/tui-test/assets/xtermjs/shim.js)
- [crates/tui-test/src/terminal/ghostty/core.rs](crates/tui-test/src/terminal/ghostty/core.rs)
- [crates/tui-test/src/terminal/ghostty/mod.rs](crates/tui-test/src/terminal/ghostty/mod.rs)
- [crates/tui-test/src/terminal/xtermjs.rs](crates/tui-test/src/terminal/xtermjs.rs)

</details>



## Purpose and Scope
This document covers the implementation details of two alternative terminal emulator backends supported by `tui-test`: the Rust-native `libghostty-vt` backend (`ghostty/mod.rs` and `core.rs`) and the embedded QuickJS-driven `@xterm/headless` backend (`xterm.js`) along with its host shim (`shim.js`) and automated vendoring pipeline. These backends conform to the shared `Emulator` trait abstraction to evaluate text streams into neutral terminal grid cells (`EmuCell`).

---

## 1. The `libghostty-vt` Backend (`ghostty/`)

The Ghostty backend wraps the `ghostty-vt` terminal emulator library. Because Ghostty handles are deliberately marked `!Send`, the native terminal instance lives inside a dedicated worker thread. Communication with the rest of the engine occurs via an `mpsc` channel using closure-based jobs (`Job`).

### Thread Confinement and Job Dispatch
`GhosttyEmu` spawns a dedicated worker thread named `tui-test-ghostty` [crates/tui-test/src/terminal/ghostty/mod.rs:163-174] which instantiates a `GhosttyCore` [crates/tui-test/src/terminal/ghostty/core.rs:187] holding the `Terminal` and `RenderState` instances. Synchronous operations block on a single-item synchronous channel (`response`), which receives the evaluated return value from the worker thread job closure [crates/tui-test/src/terminal/ghostty/mod.rs:191-205].

### Sequence Tracking and OSC/CSI Dispatches
A `SequenceTracker` utilizes an Alacritty VTE parser and a custom `SequenceState` structure implementing the `Perform` trait [crates/tui-test/src/terminal/ghostty/mod.rs:49-115]. This parser tracks:
* Window titles via OSC 0 and OSC 2 [crates/tui-test/src/terminal/ghostty/mod.rs:51-59].
* Clipboard read/write operations via OSC 52 [crates/tui-test/src/terminal/ghostty/mod.rs:60-85].
* Saved window title stacks via CSI window operations (`CSI 22 t` and `CSI 23 t`) [crates/tui-test/src/terminal/ghostty/mod.rs:90-114].

### Grid and Cell Translation
`GhosttyCore` transforms Ghostty grid cells into neutral `EmuCell` structures [crates/tui-test/src/terminal/ghostty/core.rs:95-143]. Hyperlinks are extracted via `grid_hyperlink`, deduplicating URIs into an `Arc<Hyperlink>` cache (`LinkCache`) [crates/tui-test/src/terminal/ghostty/core.rs:68-93].

```mermaid
graph TD
    subgraph "Natural Language Space: Thread Confinement"
        A["GhosttyEmu Handle"] -->|Sends Job| B["mpsc::Sender<Job>"]
        B -->|Worker Loop| C["tui-test-ghostty Thread"]
        C -->|Mutates| D["GhosttyCore"]
        D -->|Wraps| E["Terminal<'static, 'static>"]
    end

    Sources: crates/tui-test/src/terminal/ghostty/mod.rs:141-205, crates/tui-test/src/terminal/ghostty/core.rs:187-190
```

**Sources:** `crates/tui-test/src/terminal/ghostty/mod.rs:1-205`, `crates/tui-test/src/terminal/ghostty/core.rs:1-190`

---

## 2. The QuickJS-Driven xterm.js Backend (`xterm.js`)

The xterm.js backend embeds `@xterm/headless`, the Unicode 11 addon, and a custom JavaScript host shim directly into the binary [crates/tui-test/src/terminal/xtermjs.rs:34-36]. These assets are evaluated into a fresh QuickJS context per session, completely eliminating external Node.js runtime dependencies.

### Threading and QuickJS Runtime
`XtermJsEmu` holds an `rquickjs::Runtime` and a `Context` [crates/tui-test/src/terminal/xtermjs.rs:121-123]. By leveraging `rquickjs`'s `parallel` feature, the `Runtime` and `Context` implement `Send + Sync`, allowing `XtermJsEmu` to conform to `Send` without tying the interpreter to a dedicated OS thread [crates/tui-test/src/terminal/xtermjs.rs:15-23]. Access is externally synchronized via session mutexes.

### Grid Flattening and Performance Optimization
To avoid crossing the FFI boundary thousands of times per poll (inspecting individual cell properties for an entire grid), the JS shim flattens row spans into a single string and a packed integer array (`meta`) using a fixed stride (`STRIDE = 7`) [crates/tui-test/src/terminal/xtermjs.rs:9-45]. Rows are processed in batches (`PACK_BATCH_ROWS = 256`) to cap temporary memory usage [crates/tui-test/src/terminal/xtermjs.rs:55-57].

### Error Handling
JavaScript exceptions are captured via `describe()`, which retrieves stack traces and error messages from the active QuickJS context [crates/tui-test/src/terminal/xtermjs.rs:146-164].

```mermaid
graph TD
    subgraph "Code Entity Space: xterm.js Evaluation Pipeline"
        F["XtermJsEmu::new"] -->|Includes assets| G["XTERM_BUNDLE"]
        G -->|Evaluates| H["rquickjs::Context"]
        H -->|Boots via shim| I["__boot JS Function"]
        I -->|Packs grid rows| J["meta: i32[] and String"]
        J -->|Decodes in Rust| K["EmuCell Grid"]
    end

    Sources: crates/tui-test/src/terminal/xtermjs.rs:34-142
```

**Sources:** `crates/tui-test/src/terminal/xtermjs.rs:1-164`

---

## 3. The xterm.js Host Shim (`shim.js`)

The vendored shim asset (`crates/tui-test/assets/xtermjs/shim.js`) bridges `@xterm/headless` to the headless QuickJS environment:

1. **Global Stubs**: Defines mock objects for `process`, `performance`, `console`, and timers (`setTimeout`, `clearTimeout`, `queueMicrotask`) to prevent browser/Node environment checks from failing [crates/tui-test/assets/xtermjs/shim.js:24-37].
2. **Synchronous Writes**: Because `Terminal.write()` is inherently asynchronous (draining from a `setTimeout` callback), timers are collected into an internal queue (`__timers`) that `feed()` drains synchronously before returning control to Rust [crates/tui-test/assets/xtermjs/shim.js:11-17].
3. **Unicode 11 Addon**: Loads the UMD Unicode 11 addon to ensure correct column width calculation for emojis and astral characters, aligning with Alacritty's measurement [crates/tui-test/assets/xtermjs/shim.js:59-67].
4. **Underline Attribute Fixes**: Corrects SGR underline color resets so that explicit extended attribute colors are accurately distinguished from default states [crates/tui-test/assets/xtermjs/shim.js:76-87].

**Sources:** `crates/tui-test/assets/xtermjs/shim.js:1-115`

---

## 4. The xterm.js Vendoring and Update Pipeline

Since vendored bundles lack direct package manager locks or automated dependency updates in normal cargo workflows, `tui-test` utilizes a scheduled maintenance workflow and shell script to keep xterm.js current.

### Vendoring Script (`vendor-xtermjs.sh`)
The script `.github/scripts/vendor-xtermjs.sh` manages fetching packages from npm:
* Without arguments, it re-fetches the versions explicitly pinned in `pinned.json` [.github/scripts/vendor-xtermjs.sh:4-12].
* With `--latest`, it queries npm for the latest versions of `@xterm/headless` and `@xterm/addon-unicode11`, updates `pinned.json`, packs the tgz files, and extracts the headless bundles into the assets directory [.github/scripts/vendor-xtermjs.sh:14-33].

### Automated Update Workflow (`xtermjs-update.yml`)
The GitHub Actions workflow `.github/workflows/xtermjs-update.yml` runs weekly on a cron schedule (`0 6 * * 1`) or via manual dispatch [.github/workflows/xtermjs-update.yml:1-10]:
1. Checks for newer npm releases [.github/workflows/xtermjs-update.yml:16-45].
2. Runs the conformance test suite (`cargo test -p tui-test-rs --features xtermjs`) to verify that internal private API hooks in `shim.js` remain compatible with the new bundle release [.github/workflows/xtermjs-update.yml:66-76].
3. Automatically opens a pull request if updates are detected and tests pass [.github/workflows/xtermjs-update.yml:77-125].

| Asset File | Source Package | Role |
| :--- | :--- | :--- |
| `xterm-headless.js` | `@xterm/headless` | Headless terminal core execution engine |
| `addon-unicode11.js` | `@xterm/addon-unicode11` | Unicode 11 character width tables |
| `pinned.json` | N/A | Version pin metadata for npm packages |

**Sources:** `.github/workflows/xtermjs-update.yml:1-131`, `.github/scripts/vendor-xtermjs.sh:1-41`

---

# Page: Locators and Text Queries

# Locators and Text Queries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test/src/locator_query.rs](crates/tui-test/src/locator_query.rs)
- [crates/tui-test/src/terminal/locator.rs](crates/tui-test/src/terminal/locator.rs)

</details>



## Purpose and Scope
This document details the locator engine implemented in `crates/tui-test`, which provides robust text, regex, style, and link queries over terminal grids (`EmuCell`). It covers the translation of typed expressions (`LocatorExpression`) into execution queries (`LocatorQuery`), selector variations, directional anchors, composition operators, match occurrences, and diagnostics tracing.

Sources: `crates/tui-test/src/terminal/locator.rs:1-24`, `crates/tui-test/src/locator_query.rs:1-9`

---

## 1. Locator Engine Architecture and `LocatorQuery`

The locator system translates high-level test assertions into terminal grid coordinates. Client bindings transport queries using a non-recursive, serializable representation called `LocatorExpression`, containing a flat array of `LocatorNode` elements [crates/tui-test/src/locator_query.rs:21-46](). 

The `LocatorExpression::into_query` function validates node constraints, structural limits (max 256 nodes, depth <= 64, size <= 4096), and acyclic parent references before materializing the structure into a recursive `LocatorQuery` [crates/tui-test/src/locator_query.rs:48-134]().

```mermaid
graph TD
    sub5["Client Binding Space"]
    sub5 -->|serialize| A["LocatorExpression"]
    
    sub4["Validation & Transport Space"]
    A -->|into_query| B["LocatorExpression::materialize_query"]
    B -->|checks limits & acyclic graph| C["LocatorQuery"]
    
    sub3["Engine Execution Space"]
    C -->|evaluate_query| D["QueryGrid"]
    D -->|evaluates nodes| E["Trace"]
    E -->|returns matches & diagnostics| F["LocatorEvaluation"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Locator translation pipeline bridging client expression structures to core execution.*

Sources: `crates/tui-test/src/locator_query.rs:43-167()`, `crates/tui-test/src/terminal/locator.rs:57-118()`

---

## 2. Selectors: Text, Style, and Link Selectors

Locators target three primary primitive types defined by `LocatorNodeKind`: `Text`, `Style`, and `Link` [crates/tui-test/src/locator_query.rs:10-19]().

- **Text Selectors**: Evaluated via `Pattern`, which supports literal substring matching (`Pattern::Text`) and regular expressions (`Pattern::Regex`). Text matching operates on flattened character grids (`FlatGrid`) handling whitespace normalization modes (`WhitespaceMode`) [crates/tui-test/src/terminal/locator.rs:120-146]().
- **Style Selectors**: Match cells against specific text style attributes (`TextStyle`) through `StyleSelector`, requiring at least one populated property [crates/tui-test/src/locator_query.rs:99-106]() and evaluating cell styles via `evaluate_query` callbacks [crates/tui-test/src/terminal/locator.rs:57-65]().
- **Link Selectors**: Match terminal hyperlink URIs (`LinkSelector`) embedded in cell metadata.

```mermaid
graph TD
    sub2["Selector Classification"]
    sub2 --> A["LocatorSelector::Text"]
    sub2 --> B["LocatorSelector::Style"]
    sub2 --> C["LocatorSelector::Link"]

    sub1["Execution Matcher"]
    A -->|Pattern::new| D["Pattern::Text / Pattern::Regex"]
    B -->|TextStyle check| E["Cell Style Evaluation"]
    C -->|URI match| F["Hyperlink Metadata Check"]

    classDef default stroke:#000,fill:none;
```
*Figure 2: Selector types mapped to internal matching logic.*

Sources: `crates/tui-test/src/locator_query.rs:95-167()`, `crates/tui-test/src/terminal/locator.rs:120-174()`

---

## 3. Directional Anchors and Composition

Locators support logical composition (`And`, `Or`, `Filter`) and directional relationship modifiers (`LocatorDirection` and `within`). 

During query materialization, nodes reference antecedent nodes by index (`node.within`, `node.left`, `node.right`, `node.has`, `node.has_not`) [crates/tui-test/src/locator_query.rs:58-76](). `QueryGrid` manages caching of flattened exact and normalized character grids (`FlatGrid`), ensuring efficient spatial lookups across the terminal viewport or full scrollback history [crates/tui-test/src/terminal/locator.rs:191-226]().

Sources: `crates/tui-test/src/locator_query.rs:58-134()`, `crates/tui-test/src/terminal/locator.rs:191-226()`

---

## 4. Match Selection, Occurrence, and Filtering

Once candidate regions are located on the grid, matches are wrapped into `LocatedMatch` objects containing structured text values (`TextMatch`) and an array of individual cell coordinates (`Vec<MatchedCell>`) [crates/tui-test/src/terminal/locator.rs:176-189]().

Selection filters allow narrowing matches by occurrence (`MatchOccurrence`), ensuring assertions target the exact expected index (e.g., first, last, or specific ordinal) or fail if multiple ambiguous candidates are encountered without explicit selection.

Sources: `crates/tui-test/src/terminal/locator.rs:176-189()`, `crates/tui-test/src/locator_query.rs:38-38()`

---

## 5. Locator Tracing and Diagnostics

When locator queries fail or require verification, the engine records execution steps in a `Trace` structure embedded within `LocatorEvaluation` [crates/tui-test/src/terminal/locator.rs:20-23](). 

The `evaluate_query` function catches evaluation failures (`EvaluationFailure`), computes final candidate counts, samples matched elements, and compiles comprehensive `LocatorDiagnostics` containing the search scope (`full_grid` vs `viewport`), stage-by-stage evaluation statistics, failure reasons (`LocatorFailureReason`), and error messages [crates/tui-test/src/terminal/locator.rs:57-118]().

Sources: `crates/tui-test/src/terminal/locator.rs:20-118()`

---

# Page: Recording and Rendering

# Recording and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test/src/lib.rs](crates/tui-test/src/lib.rs)
- [crates/tui-test/src/record.rs](crates/tui-test/src/record.rs)
- [crates/tui-test/src/record/cast.rs](crates/tui-test/src/record/cast.rs)
- [crates/tui-test/src/record/frames.rs](crates/tui-test/src/record/frames.rs)
- [crates/tui-test/src/record/worker.rs](crates/tui-test/src/record/worker.rs)
- [crates/tui-test/src/render/encode.rs](crates/tui-test/src/render/encode.rs)
- [crates/tui-test/src/render/font.rs](crates/tui-test/src/render/font.rs)
- [crates/tui-test/src/render/mod.rs](crates/tui-test/src/render/mod.rs)
- [crates/tui-test/src/render/nerd_font.rs](crates/tui-test/src/render/nerd_font.rs)
- [crates/tui-test/src/render/raster/font.rs](crates/tui-test/src/render/raster/font.rs)
- [crates/tui-test/src/runtime.rs](crates/tui-test/src/runtime.rs)

</details>



## Purpose and Scope

This page provides a high-level overview of the recording and rendering pipelines within the `tui-test` engine (`crates/tui-test`). The recording subsystem captures terminal state and PTY output streams into asciicast files (`.cast`), while the rendering subsystem transforms terminal grid frames into raster images (PNG, APNG, GIF), MP4 videos, and standalone SVGs. 

This is a PARENT page. For detailed breakdowns, consult the child pages:
- For asciicast recording mechanics, capture workers, seed states, and incremental decoding, see [Asciicast Recording Pipeline](#3.4.1).
- For rendering stacks, font resolution, layout drawing, and media encoding, see [Raster, SVG and Media Encoding](#3.4.2).

---

## Pipeline Architecture

The recording and rendering systems operate concurrently with terminal emulation. PTY events are streamed to the `Recorder` worker thread [crates/tui-test/src/record.rs:117-119](), while the rendering stack samples terminal views to produce visual artifacts [crates/tui-test/src/record/frames.rs:101-107]() and encoded media [crates/tui-test/src/render/encode.rs:12-39]().

### System Architecture Overview

```mermaid
graph TD
    subgraph "Execution Runtime"
        A["Session"] --> B["Emulator"]
    end

    subgraph "Recording Pipeline (3.4.1)"
        B --> C["Capture"]
        C --> D["Recorder"]
        D --> E["cast::CastWriter"]
    end

    subgraph "Rendering Pipeline (3.4.2)"
        B --> F["frames::FrameCapture"]
        F --> G["raster::FrameRenderer"]
        G --> H["encode::encode"]
    end

    style E fill:none
    style H fill:none
```
Sources: [crates/tui-test/src/record.rs:18-26](), [crates/tui-test/src/record/frames.rs:73-80](), [crates/tui-test/src/render/encode.rs:12-39]()

---

## Asciicast Recording Summary

The recording subsystem monitors terminal session output and writes asciinema v2 compatible `.cast` streams. The `Recorder` manages a background worker thread (`worker_loop`) that processes asynchronous messages [crates/tui-test/src/record.rs:117-119]() containing PTY data updates, resizes, and manual capture commands [crates/tui-test/src/record/worker.rs:35-118]().

Key components include:
- `CastWriter`: Serializes header metadata, output chunks (`"o"`), and resize events (`"r"`) to disk [crates/tui-test/src/record/cast.rs:13-75]().
- `IncrementalDecoder`: Handles buffered UTF-8 parsing to prevent split multi-byte characters from corrupting the stream [crates/tui-test/src/record/worker.rs:39]().
- Seed State: Injects initial terminal content when starting manual recordings mid-session [crates/tui-test/src/record/worker.rs:30]().

For detailed mechanics, see [Asciicast Recording Pipeline](#3.4.1).

### Recorder Code Flow

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["Session::open()"] --> B["Recorder::create_at()"]
        B --> C["worker::worker_loop()"]
        C --> D["cast::CastWriter"]
        C --> E["cast::IncrementalDecoder"]
    end

    style C fill:none
    style D fill:none
```
Sources: [crates/tui-test/src/record.rs:94-125](), [crates/tui-test/src/record/worker.rs:22-28]()

---

## Raster, SVG and Media Encoding Summary

The rendering subsystem converts terminal frames into high-fidelity visual representations. It supports direct SVG export (`svg.rs`), single-frame PNG snapshots, and animated media formats (APNG, GIF, MP4) [crates/tui-test/src/render/encode.rs:29-38](). 

The stack relies on font catalogs (`font.rs`, `raster/font.rs`) to resolve monospace and Nerd Font glyph outlines [crates/tui-test/src/render/font.rs:86-112](), layout engines to paint cells, and optional external integration with `ffmpeg` for video encoding [crates/tui-test/src/render/encode.rs:91-124]().

For detailed rendering algorithms and font resolution strategies, see [Raster, SVG and Media Encoding](#3.4.2).

### Renderer and Encoder Code Space

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["frames::FrameCapture"] --> B["raster::FrameRenderer"]
        B --> C["render::font::Catalog"]
        B --> D["render::nerd_font::NerdFont"]
        B --> E["encode::encode"]
        E --> F["encode::encode_mp4"]
    end

    style B fill:none
    style E fill:none
```
Sources: [crates/tui-test/src/record/frames.rs:73-80](), [crates/tui-test/src/render/encode.rs:12-39](), [crates/tui-test/src/render/font.rs:86-112]()

---

# Page: Asciicast Recording Pipeline

# Asciicast Recording Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test/src/lib.rs](crates/tui-test/src/lib.rs)
- [crates/tui-test/src/record.rs](crates/tui-test/src/record.rs)
- [crates/tui-test/src/record/cast.rs](crates/tui-test/src/record/cast.rs)
- [crates/tui-test/src/record/frames.rs](crates/tui-test/src/record/frames.rs)
- [crates/tui-test/src/record/worker.rs](crates/tui-test/src/record/worker.rs)
- [crates/tui-test/src/render/encode.rs](crates/tui-test/src/render/encode.rs)
- [crates/tui-test/src/runtime.rs](crates/tui-test/src/runtime.rs)
- [crates/tui-test/src/trace/recorder.rs](crates/tui-test/src/trace/recorder.rs)

</details>



This page documents the asciicast recording pipeline inside `tui-test` (`crates/tui-test/src/record`), covering session capture, the background worker loop, streaming via `CastWriter`, incremental parsing, seed state initialization, automatic vs. manual recording lifecycles, and sidecar path protection.

---

## 1. Recorder and Capture Architecture

The recording subsystem is split into two primary handles: `Recorder`, which manages the background worker thread and file lifecycle, and `Capture`, a lightweight cloneable handle passed to the terminal engine to funnel raw PTY byte streams (`[crates/tui-test/src/record.rs:17-26]`).

Communication between the active terminal session and the background writer occurs through an unbuffered or bounded multi-producer, single-consumer (`mpsc`) channel (`[crates/tui-test/src/record.rs:118]`).

```mermaid
graph TD
    subgraph "Engine Space"
        Session["SessionRuntime"] -->|on_data| Capture["Capture (crates/tui-test/src/record.rs)"]
    end
    subgraph "Worker Thread Space"
        Capture -->|mpsc::Sender<Message>| Channel["mpsc::Receiver<Message>"]
        Channel -->|Dispatch| WorkerLoop["worker_loop (crates/tui-test/src/record/worker.rs)"]
        WorkerLoop -->|Write Events| CastWriter["CastWriter (crates/tui-test/src/record/cast.rs)"]
    end
```

Sources: `crates/tui-test/src/record.rs:17-26`, `crates/tui-test/src/record/worker.rs:22-28`

---

## 2. The Worker Loop

The core message-driven engine for recording is `worker_loop`, residing in `crates/tui-test/src/record/worker.rs`. It runs in a dedicated background thread spawned when a `Recorder` is instantiated (`[crates/tui-test/src/record.rs:119]`).

The loop processes the `Message` enum variants:
- `Message::Data`: Feeds raw byte slices into an `IncrementalDecoder` to extract printable strings, updates the tracking `seed::State`, and writes `o` (output) events to the automatic sink and/or active manual recording (`[crates/tui-test/src/record/worker.rs:37-59]`).
- `Message::Resize`: Updates grid dimensions in the seed state and records an `r` (resize) event (`[crates/tui-test/src/record/worker.rs:60-73]`).
- `Message::Start`: Initializes a new manual recording (`ActiveRecording`), checks path protection constraints, and writes out the current terminal seed state so the recording opens with an accurate visual snapshot (`[crates/tui-test/src/record/worker.rs:74-118]`).
- `Message::Stop`: Finalizes the active recording, flushes buffers, and returns a `StoppedRecording` handle (`[crates/tui-test/src/record/worker.rs:119-155]`).
- `Message::Flush` & `Message::SnapshotAutomatic`: Manages file sync and automatic recording snapshots (`[crates/tui-test/src/record/worker.rs:156-336]`).

Sources: `crates/tui-test/src/record/worker.rs:22-155`, `crates/tui-test/src/record.rs:119`

---

## 3. CastWriter and Asciicast v2 Format

`CastWriter` (`crates/tui-test/src/record/cast.rs`) encapsulates file operations for [Asciicast v2](https://docs.asciinema.org/manual/asciicast/v2/) format streams. 

When created via `CastWriter::create` or `CastWriter::create_guarded`, it immediately writes a JSON header object containing terminal dimensions, start timestamp, and environment variables (`[crates/tui-test/src/record/cast.rs:21-67, 93-115]`):

```json
{
  "version": 2,
  "width": 80,
  "height": 24,
  "timestamp": 1700000000,
  "env": { "TERM": "xterm-256color" }
}
```

Events are written as JSON array lines containing elapsed time floats, event types (`"o"` for output, `"r"` for resize), and payload data (`[crates/tui-test/src/record/cast.rs:117-125]`):

```json
[0.123456, "o", "Hello world"]
[0.543210, "r", "120x30"]
```

Sources: `crates/tui-test/src/record/cast.rs:13-126`

---

## 4. IncrementalDecoder and Seed State

When a manual recording starts midway through a session, it cannot simply capture future bytes; it requires the current visual state of the terminal. The recording pipeline achieves this through **seed state rendering** (`[crates/tui-test/src/record/seed.rs]`) and `snapshot_to_ansi` (`[crates/tui-test/src/record/cast.rs:130-181]`).

```mermaid
graph TD
    subgraph "Parser Pipeline"
        RawBytes["Raw PTY Data Stream"] -->|IncrementalDecoder| CleanText["Parsed Text Increments"]
        CleanText -->|seed::State| GridModel["Active Terminal Grid"]
    end
    subgraph "Snapshot Serialization"
        GridModel -->|snapshot_to_ansi| AnsiStream["ANSI Control Sequence Stream"]
        AnsiStream -->|Initial Output| ManualCast["Manual Recording Start"]
    end
```

`snapshot_to_ansi` iterates over active rows, cell attributes, cursor shapes, and palette modifications in the emulator, translating them into a synthetic ANSI byte sequence. This sequence is injected as the initial output of a manual recording so that players rendering the asciicast start with an exact pixel-and-text replica of the live screen (`[crates/tui-test/src/record/cast.rs:130-181]`, `[crates/tui-test/src/record/worker.rs:104]`).

Sources: `crates/tui-test/src/record/cast.rs:130-181`, `crates/tui-test/src/record/worker.rs:37-116`

---

## 5. Automatic vs. Manual Recordings

The engine supports two parallel recording categories:

1. **Automatic Recordings**: Configured at session start via profile or command options. They run continuously in the background thread (`primary: Option<CastWriter>`), capturing all session output from startup without manual intervention. If file creation fails for an optional automatic recording, it logs a warning rather than aborting the test (`[crates/tui-test/src/record.rs:103-116]`).
2. **Manual Recordings**: Toggled explicitly via test commands (`record start` / `record stop`). These instantiate an `ActiveRecording` inside the worker loop, routing output to a separate destination path with an injected seed state header (`[crates/tui-test/src/record/worker.rs:74-155]`).

Sources: `crates/tui-test/src/record.rs:103-125`, `crates/tui-test/src/record/worker.rs:74-155`

---

## 6. Sidecar Paths and Path Protection

To prevent path spoofing, directory traversal, or unauthorized file overwrites when recordings are written to disk, `CastWriter::create_guarded` integrates with `ProtectedFile` (`[crates/tui-test/src/record/path.rs]`). 

Before truncating or writing to target files, the pipeline verifies that:
- Parent directories exist and can be safely created (`[crates/tui-test/src/record/cast.rs:42-47]`).
- File descriptors match expected inodes and path constraints, preventing symlink redirection attacks during concurrent test execution (`[crates/tui-test/src/record/cast.rs:39-57]`).

Sources: `crates/tui-test/src/record/cast.rs:31-67`, `crates/tui-test/src/record/path.rs`

---

# Page: Raster, SVG and Media Encoding

# Raster, SVG and Media Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test/src/render/font.rs](crates/tui-test/src/render/font.rs)
- [crates/tui-test/src/render/mod.rs](crates/tui-test/src/render/mod.rs)
- [crates/tui-test/src/render/nerd_font.rs](crates/tui-test/src/render/nerd_font.rs)
- [crates/tui-test/src/render/raster.rs](crates/tui-test/src/render/raster.rs)
- [crates/tui-test/src/render/raster/draw.rs](crates/tui-test/src/render/raster/draw.rs)
- [crates/tui-test/src/render/raster/font.rs](crates/tui-test/src/render/raster/font.rs)
- [crates/tui-test/src/render/raster/tests.rs](crates/tui-test/src/render/raster/tests.rs)
- [crates/tui-test/src/render/snapshot_tests.rs](crates/tui-test/src/render/snapshot_tests.rs)
- [crates/tui-test/src/render/svg.rs](crates/tui-test/src/render/svg.rs)
- [crates/tui-test/tests/render-snapshots/nerd-fonts.gif](crates/tui-test/tests/render-snapshots/nerd-fonts.gif)
- [crates/tui-test/tests/render-snapshots/nerd-fonts.png](crates/tui-test/tests/render-snapshots/nerd-fonts.png)
- [crates/tui-test/tests/render-snapshots/pixel-alignment.gif](crates/tui-test/tests/render-snapshots/pixel-alignment.gif)
- [crates/tui-test/tests/render-snapshots/pixel-alignment.png](crates/tui-test/tests/render-snapshots/pixel-alignment.png)

</details>



## Purpose and Scope
This document details the rendering subsystem within `tui-test`, responsible for transforming terminal grid states (`Frame`) into pixel-accurate raster graphics, scalable vector graphics (SVG), and encoded media outputs (PNG/APNG, GIF, and MP4). It covers the rasterization engine (`raster.rs` and `draw.rs`), vector SVG generation (`svg.rs`), the font resolution catalog and caching layer (`font.rs`, `nerd_font.rs`, and `raster/font.rs`), container encoding, and the regression snapshot test suite (`snapshot_tests.rs`).

---

## 1. Vector and Raster Rendering Pipeline
The rendering architecture bridges terminal grid cell states with high-performance vector graphics and raster rendering libraries. 

- **`FrameRenderer` Trait**: The core abstraction defined in `crates/tui-test/src/render/raster.rs` [crates/tui-test/src/render/raster.rs:50-53]() which defines methods to render a `Frame` into an `RgbaFrame` and query pixel dimensions.
- **`GridRenderer`**: Implements `FrameRenderer` to manage bitmap allocations using `tiny_skia::Pixmap` [crates/tui-test/src/render/raster.rs:55-67](). It handles layout calculations, zoom levels, device-pixel ratios, frame scaling, padding, and background color overrides.
- **Drawing Primitives**: The `draw` module (`crates/tui-test/src/render/raster/draw.rs`) houses low-level shape and glyph rendering functions using `tiny_skia` [crates/tui-test/src/render/raster/draw.rs:1-120](). This includes `draw_glyph` for TrueType/OpenType vectors, `fill_rounded_rect`, `stroke_rounded_rect`, `fill_antialiased_rect`, and `fill_circle`.

```mermaid
graph TD
    subgraph "Rendering Pipeline"
        A["Frame"] --> B["GridRenderer::render"]
        B --> C["svg::RenderState"]
        B --> D["FontSystem::resolve"]
        D --> E["raster::font::FontSystem"]
        E --> F["catalog::Catalog"]
        B --> G["draw::draw_glyph"]
        G --> H["tiny_skia::Pixmap"]
        H --> I["RgbaFrame"]
    end
```
*Sources: [crates/tui-test/src/render/raster.rs:50-67](), [crates/tui-test/src/render/raster/draw.rs:1-60](), [crates/tui-test/src/render/raster/font.rs:25-81]()*

### Vector SVG Generation
Vector output is managed by `crates/tui-test/src/render/svg.rs`, which produces crisp, standalone SVG terminal snapshots styled after window managers with macOS-style controls (`DOT_R`, `RED_DOT_R`) [crates/tui-test/src/render/svg.rs:1-26](). 
- **`RenderColors` Trait**: Unifies color palette resolution across `Emulator`, `Profile`, and captured `RenderState` structs [crates/tui-test/src/render/svg.rs:53-131]().
- **Exact Width Enforcement**: Runs of styled cells calculate exact column widths via SVG `textLength` attributes to ensure alignment is independent of runtime font metric discrepancies [crates/tui-test/src/render/svg.rs:1-10]().

---

## 2. Font Resolution and Glyph Management
To maintain deterministic rendering across operating systems without requiring host fonts, `tui-test` bundles JetBrains Mono font variants and a specialized Nerd Font symbol dataset.

- **`Catalog` and Database**: `crates/tui-test/src/render/font.rs` sets up a global `fontdb::Database` initialized with bundled fonts, system fallback fonts, and size-bounded custom font loader rules (`MAX_FONT_FILE_BYTES = 64 MB`) [crates/tui-test/src/render/font.rs:86-144]().
- **`FontSystem`**: Implemented in `crates/tui-test/src/render/raster/font.rs`, it queries the catalog for matching `GlyphKey` items (character, bold, italic flags) and extracts vector outlines using `ttf_parser::Face` and `OutlineBuilder` [crates/tui-test/src/render/raster/font.rs:25-81]().
- **Synthetic Styles and Special Handling**: Handles synthetic bolding/italicization shear transforms and identifies private-use / Powerline separator characters (`nerd_font::is_powerline_separator`) [crates/tui-test/src/render/raster/font.rs:51-72]().

```mermaid
graph TD
    subgraph "Font Resolution Architecture"
        AA["FontFamilies"] --> BB["font::catalog_for"]
        BB --> CC["font::Catalog"]
        CC --> DD["fontdb::Database"]
        DD --> EE["Bundled JetBrains Mono"]
        DD --> FF["Nerd Font Symbols"]
        CC --> GG["FontSystem::load"]
        GG --> HH["ttf_parser::Face"]
        HH --> II["GlyphOutline"]
    end
```
*Sources: [crates/tui-test/src/render/font.rs:86-141](), [crates/tui-test/src/render/raster/font.rs:25-81]()*

---

## 3. Media Encoding Subsystem
When recordings are finalized or exported, frame sequences are processed by the media encoding layer (`crates/tui-test/src/render/encode.rs` / `render/mod.rs`). 

- **Formats**: Supports APNG, GIF, and container formats via configurable frame-rate, duration, and color quantization.
- **Integration**: The encoding function orchestrates the iteration over captured `Frame` collections, invoking the `FrameRenderer` to generate raw RGBA pixel buffers, which are then passed to target encoders.

*Sources: [crates/tui-test/src/render/mod.rs:5-11](), [crates/tui-test/tests/render-snapshots/snapshot_tests.rs:44]*

---

## 4. Render Snapshot Tests and Fixtures
Visual regression testing is implemented in `crates/tui-test/src/render/snapshot_tests.rs`. 

- **Snapshot Suite**: The test `single_frame_gif_and_png_renders_match_snapshots` loops through defined `SnapshotCase` structs (`regular`, `styles`, `nerd-fonts`, `pixel-alignment`) and compares generated APNG/GIF outputs against committed binary fixtures in `crates/tui-test/tests/render-snapshots/` [crates/tui-test/src/render/snapshot_tests.rs:18-86]().
- **Update Mode**: Setting the environment variable `UPDATE_TUI_TEST_RENDER_SNAPSHOTS=1` automatically overwrites expected snapshot fixtures during local test runs (`UPDATE_ENV`) [crates/tui-test/src/render/snapshot_tests.rs:16]().

*Sources: [crates/tui-test/src/render/snapshot_tests.rs:1-50]()*

---

# Page: Diagnostics, Traces and Failure Artifacts

# Diagnostics, Traces and Failure Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test/src/diagnostics.rs](crates/tui-test/src/diagnostics.rs)
- [crates/tui-test/src/diagnostics/expectation.rs](crates/tui-test/src/diagnostics/expectation.rs)
- [crates/tui-test/src/diagnostics/failure.rs](crates/tui-test/src/diagnostics/failure.rs)
- [crates/tui-test/src/diagnostics/html.rs](crates/tui-test/src/diagnostics/html.rs)
- [crates/tui-test/src/diagnostics/input.rs](crates/tui-test/src/diagnostics/input.rs)
- [crates/tui-test/src/diagnostics/markdown.rs](crates/tui-test/src/diagnostics/markdown.rs)
- [crates/tui-test/src/diagnostics/strings.rs](crates/tui-test/src/diagnostics/strings.rs)
- [crates/tui-test/src/diagnostics/test_fixture.rs](crates/tui-test/src/diagnostics/test_fixture.rs)
- [crates/tui-test/src/terminal/locator/trace.rs](crates/tui-test/src/terminal/locator/trace.rs)
- [crates/tui-test/tests/diagnostic_failures.rs](crates/tui-test/tests/diagnostic_failures.rs)

</details>



This leaf page documents the diagnostics subsystem of `tui-test-rs` (`crates/tui-test/src/diagnostics.rs`), which handles the capture of screen state (`FailureObservation`), execution telemetry (`OperationDiagnostics`), input history (`InputDetails`), expectations (`OperationExpectation`), and multi-format report generation (JSON, Markdown, and interactive HTML timelines).

---

## 1. Failure Observation and Telemetry Capture

When an operation fails or times out, the engine records a comprehensive snapshot of the terminal session state. This is encapsulated by `FailureObservation` and associated metadata structs defined in the diagnostics subsystem.

### Core Data Structures

*   **`FailureReason`**: Categorizes the root cause of a failure (e.g., `TimedOut`, `SessionExited`, `LocatorNoMatch`, `LocatorAmbiguous`, `SnapshotMismatch`, `ScalarMismatch`) [crates/tui-test/src/diagnostics.rs:53-69]().
*   **`LocatorFailureReason`**: Sub-categorizes locator-specific failures such as `AnchorNotFound`, `AnchorAmbiguous`, `StyleFilterRemovedAll`, `IntersectionEmpty`, or `OutsideViewport` [crates/tui-test/src/diagnostics.rs:73-87]().
*   **`OperationDiagnostics`**: Tracks execution timing and screen sequence checkpoints (`started_screen_sequence`, `failed_screen_sequence`) for an operation [crates/tui-test/src/diagnostics.rs:110-117]().
*   **`LocatorStageDiagnostics`**: Records evaluation metrics per stage in a locator expression, including raw candidate counts, style-filtered candidate counts, and captured `CellMismatch` items [crates/tui-test/src/diagnostics.rs:132-159]().

```mermaid
graph TD
    subgraph "Natural Language & Code Entity Space"
        Session["Session::execute()"] --> Op["Operation Evaluation"]
        Op -->|Failure/Timeout| Obs["FailureObservation"]
        Obs --> Hist["ScreenHistory"]
        Obs --> Proc["ProcessDiagnostics"]
        Obs --> Run["RuntimeDiagnostics"]
        Op --> Rep["FailureReport"]
        Rep --> Details["FailureDetails"]
    end
```

Sources: `crates/tui-test/src/diagnostics.rs:53-159`, `crates/tui-test/src/diagnostics/failure.rs:11-35`

---

## 2. Input and Expectation Diagnostics

The engine records the exact inputs and expectations associated with an operation to assist debugging when assertions fail.

### Input Diagnostics (`InputDetails`)

Input arguments for keyboard writes, submits, key sequences, and mouse actions are intercepted and stored via `InputDetails::capture` [crates/tui-test/src/diagnostics/input.rs:75-165](). 
*   **`InputArguments`**: Tagged enum covering `Write`, `Submit`, `Key`, `MouseClick`, `MouseMove`, `MouseDown`, `MouseUp`, `MouseDrag`, `MouseScroll`, or `Unavailable` [crates/tui-test/src/diagnostics/input.rs:17-61]().
*   **Retention Limits**: Inputs exceeding `MAX_INPUT_BYTES` (8 KB) are scrubbed and marked as `Unavailable` to prevent memory exhaustion [crates/tui-test/src/diagnostics/input.rs:5,90-92]().
*   **`sent_bytes`**: Records the raw byte stream accepted by the PTY writer during input execution [crates/tui-test/src/diagnostics/input.rs:66-69]().

### Operation Expectations (`OperationExpectation`)

Expected states are captured using `OperationExpectation::capture` [crates/tui-test/src/diagnostics/expectation.rs:34-180]().
*   **`Locator`**: Records locator queries and required outcomes (`Matches`, `Visible`, `Hidden`, `Unique`, `Actionable`) [crates/tui-test/src/diagnostics/expectation.rs:7-31]().
*   **`Value`**: Captures scalar expectations such as terminal titles, command output patterns, exit codes, bell counts, cursor states, and terminal color palettes [crates/tui-test/src/diagnostics/expectation.rs:24-27]().

Sources: `crates/tui-test/src/diagnostics/input.rs:1-205`, `crates/tui-test/src/diagnostics/expectation.rs:1-181`

---

## 3. Report Generation: Markdown, HTML, and JSON

Diagnostics can be materialized into multiple formats for CLI output, log persistence, or interactive review.

```mermaid
graph TD
    subgraph "Report Generation Pipeline"
        Report["FailureReport"] -->|markdown::explanation| Md["Markdown Explanation"]
        Report -->|html::timeline| Html["Interactive HTML Timeline"]
        Report -->|FailureReport::failure_details| Json["FailureDetails JSON"]
    end
```

### JSON Failure Details
`FailureDetails` implements strict schemas (`FAILURE_SCHEMA_VERSION = 1`) suitable for machine consumption across FFI and language bindings [crates/tui-test/src/diagnostics/failure.rs:12-22](). Field values (such as summaries, mismatched cell characters, and selector paths) are bounded and truncated dynamically to remain within payload limits [crates/tui-test/src/diagnostics/failure.rs:135-145]().

### Markdown Explanations
`markdown::explanation` analyzes `FailureReport` structures to produce human-readable diagnostic hints and explanations [crates/tui-test/src/diagnostics/markdown.rs:47-169](). It translates raw ANSI color slots into descriptive names (e.g., `ANSI 2 (green slot)`) and formats cell style mismatches into structured comparison blocks [crates/tui-test/src/diagnostics/markdown.rs:17-45,71-97]().

### HTML Timeline Generation
`html::timeline` constructs a serializable `Timeline` structure [crates/tui-test/src/diagnostics/html.rs:111-118]().
*   **`Geometry`**: Defines grid scaling, cell widths, and cell heights [crates/tui-test/src/diagnostics/html.rs:35-40]().
*   **`Frame`**: Encapsulates screen snapshots across historical screen sequences [crates/tui-test/src/diagnostics/html.rs:42-53]().
*   **Cell Dictionary Compression**: To prevent HTML blowup under `TIMELINE_LIMIT` (8 MB), identical cell properties and styles are deduplicated into a shared dictionary referenced by coordinate indices within the `grid` matrix [crates/tui-test/src/diagnostics/html.rs:46-48,165-186]().

Sources: `crates/tui-test/src/diagnostics/failure.rs:11-133`, `crates/tui-test/src/diagnostics/markdown.rs:47-169`, `crates/tui-test/src/diagnostics/html.rs:19-118`

---

## 4. Trace Modes and Failure Artifact Directories

When test profiles enable tracing (`TraceMode`), the engine collects intermediate AST evaluation stages during locator resolution.

### Locator Tracing (`Trace` and `NodeStats`)
*   **`Trace`**: Manages a vector of `LocatorStageDiagnostics` up to `MAX_STAGES` (128) [crates/tui-test/src/terminal/locator/trace.rs:6,33-37]().
*   **`NodeStats`**: Accumulates candidate metrics, mismatch budgets (`mismatch_budget`), and sampling parameters during recursive locator traversal [crates/tui-test/src/terminal/locator/trace.rs:40-95]().
*   **Stage Bounding**: `bound_stage` enforces strict byte limits (`MAX_STAGE_BYTES = 8 KB`) per stage by selectively truncating candidate lists or mismatch logs if output size grows excessive [crates/tui-test/src/terminal/locator/trace.rs:10-30]().

Sources: `crates/tui-test/src/terminal/locator/trace.rs:6-141`

---

# Page: Shell Integration

# Shell Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/tui-test-cli/tests/session_lifecycle.rs](crates/tui-test-cli/tests/session_lifecycle.rs)
- [crates/tui-test/src/session.rs](crates/tui-test/src/session.rs)
- [crates/tui-test/tests/runtime.rs](crates/tui-test/tests/runtime.rs)

</details>



This page explains how `tui-test` injects integration scripts across various supported shells (`bash`, `zsh`, `fish`, `PowerShell`, `pwsh`, `cmd`, `xonsh`, `elvish`, `nushell`) to enable semantic prompt tracking via OSC 133 escape sequences and current working directory (CWD) reporting via OSC 7 escape sequences.

---

## Purpose and Scope

When testing shell sessions or running shell-based workflows, `tui-test` needs to distinguish between output generated by a program, prompt boilerplate, and user input. By injecting shell-specific integration hooks, `tui-test` captures precise lifecycle events (such as command start, prompt start, command exit codes, and directory changes) directly from the raw PTY stream through `CommandTracker` [crates/tui-test/src/session.rs:50-52]().

---

## Integration Architecture and Script Materialization

`tui-test` materializes bundled integration scripts into local directories upon session initialization, configuring environment variables or startup arguments (such as `ZDOTDIR` for zsh or `--init-file` for bash) to load the integration without mutating global user dotfiles.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User requests a new shell session"]
    end

    subgraph "Code Entity Space"
        SessionOpen["Session::open()"]
        ShellModule["shell::* (Shell integration module)"]
        Tracker["CommandTracker"]
        PTY["Pty::spawn()"]
    end

    User --> SessionOpen
    SessionOpen --> ShellModule
    ShellModule -- "Materializes & injects scripts" --> PTY
    PTY -- "Emits OSC 133 / OSC 7" --> Tracker
```
**Sources:** [crates/tui-test/src/session.rs:120-184]()

---

## Supported Shells and OSC Sequences

The integration scripts rely on standard terminal escape sequences to communicate state changes from the child shell to the emulator stream parser:

- **OSC 133 ; A**: Prompt start marking.
- **OSC 133 ; B**: Prompt end / input start.
- **OSC 133 ; C**: Command execution start / output start.
- **OSC 133 ; D ; `<ExitCode>`**: Command termination with exit code.
- **OSC 7**: Reports file URI for CWD tracking.

| Shell | Injection Mechanism | Target Script / Hook |
| :--- | :--- | :--- |
| **Bash** | `--init-file` / sourcing | Bash prompt hooks & traps |
| **Zsh** | `ZDOTDIR` override | `precmd` / `preexec` hooks |
| **Fish** | Initialization flags | Event handlers for prompt/execute |
| **PowerShell / pwsh** | Profile / command sourcing | Prompt function wrappers |
| **Cmd** | AutoRun registry / command args | Prompt macro injection |
| **Xonsh** | Python event hooks | `@events.on_precommand` / postcommand |
| **Elvish** | `-rc` initialization | Edit:after-readline hooks |
| **Nushell** | Config source hooks | Environment hooks |

```mermaid
graph TD
    subgraph "Natural Language Space"
        ShellEvent["Shell executes command or draws prompt"]
    end

    subgraph "Code Entity Space"
        Script["Shell Integration Script"]
        OSCEmit["Emit OSC 133 / OSC 7 Escape Sequences"]
        CmdTracker["CommandTracker::handle_osc()"]
        TermState["TermState / Session"]
    end

    ShellEvent --> Script
    Script --> OSCEmit
    OSCEmit -- "Stream parsing" --> CmdTracker
    CmdTracker --> TermState
```
**Sources:** [crates/tui-test/src/session.rs:50-52]()

---

# Page: CLI Daemon and IPC

# CLI Daemon and IPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test-cli/Cargo.toml](crates/tui-test-cli/Cargo.toml)
- [crates/tui-test-cli/src/cli.rs](crates/tui-test-cli/src/cli.rs)
- [crates/tui-test-cli/src/main.rs](crates/tui-test-cli/src/main.rs)

</details>



Overview of the `tui-test-cli` daemon architecture: per-session background daemons, detached spawning, local socket IPC and the request/response protocol. Links to child pages.

For details, see the child pages:
- [Daemon Process Management](#4.1) — Document `daemon.rs`: lazy/detached spawning, file locking, PID and socket/log paths, idle shutdown and cleanup.
- [IPC Protocol](#4.2) — Document `protocol.rs`: the serialized request/response types, error kinds, socket naming conventions and cross-platform transport differences.
- [Monitor, ANSI and Console Input](#4.3) — Document the interactive monitor live view, ANSI rendering helpers, console input handling and `agent_context` generation inside the CLI crate.

## Architecture Overview

The `tui-test` CLI and per-session background daemon manage the execution, monitoring, and IPC communication for terminal testing. Commands issued via the CLI (`crates/tui-test-cli/src/main.rs`) can run locally or connect over local socket IPC to a long-lived background daemon process [`crates/tui-test-cli/src/main.rs:166-216`]().

The following diagram illustrates how the CLI communicates with the background daemon and how it relates to core code structures.

### CLI to Daemon IPC Flow
```mermaid
graph TD
    subgraph "Client Space"
        CLI["Cli [crates/tui-test-cli/src/cli.rs:141]"]
        RUN["run_remote() [crates/tui-test-cli/src/main.rs:166]"]
        CONNECT["connect_to_daemon() [crates/tui-test-cli/src/main.rs:191]"]
    end

    subgraph "IPC & Protocol"
        SOCKET["Socket Name [crates/tui-test-cli/src/config.rs]"]
        IPC["ipc::exchange() [crates/tui-test-cli/src/ipc.rs]"]
        PROTO["Request / Response [crates/tui-test-cli/src/protocol.rs]"]
    end

    subgraph "Daemon Process"
        DAEMON["daemon::run() [crates/tui-test-cli/src/daemon.rs]"]
    end

    CLI --> RUN
    RUN --> CONNECT
    CONNECT --> SOCKET
    CONNECT --> IPC
    IPC --> PROTO
    IPC <--> DAEMON
```
Sources: [crates/tui-test-cli/src/main.rs:141-216](), [crates/tui-test-cli/src/cli.rs:141-178]()

## Core Subsystems

### 1. Daemon Process Management
The daemon handles lazy and detached spawning, file locking, tracking via PID files, socket and log path resolution under platform configuration directories, and idle shutdown and cleanup logic. 

For details, see [Daemon Process Management](#4.1).

Sources: [crates/tui-test-cli/src/main.rs:75-81](), [crates/tui-test-cli/src/daemon.rs:1-50]()

### 2. IPC Protocol
IPC communication relies on serialized request and response types, error definitions, platform-specific socket naming conventions, and transport mechanisms bridging Unix domain sockets and Windows named pipes.

For details, see [IPC Protocol](#4.2).

Sources: [crates/tui-test-cli/src/ipc.rs:1-50](), [crates/tui-test-cli/src/protocol.rs:1-50]()

### 3. Monitor, ANSI and Console Input
The CLI crate also hosts interactive live viewing capabilities via the monitor subsystem, ANSI rendering helpers, platform-specific console input handling (`console_input.rs` on Windows), and agent context self-documentation generators (`agent_context.rs`, `skill.rs`).

For details, see [Monitor, ANSI and Console Input](#4.3).

Sources: [crates/tui-test-cli/src/main.rs:1-12](), [crates/tui-test-cli/src/monitor.rs:1-30]()

---

# Page: Daemon Process Management

# Daemon Process Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test-cli/src/cli.rs](crates/tui-test-cli/src/cli.rs)
- [crates/tui-test-cli/src/daemon.rs](crates/tui-test-cli/src/daemon.rs)
- [crates/tui-test-cli/src/main.rs](crates/tui-test-cli/src/main.rs)

</details>



## Purpose and Scope

This page documents the CLI daemon architecture implemented in `crates/tui-test-cli/src/daemon.rs`. The daemon is a background process that hosts the reusable in-process `Engine` [crates/tui-test/src/engine.rs]() for a specific named session. It handles local socket IPC requests, manages background connection permits, enforces idle timeouts, and performs clean lifecycle termination.

Sources: [crates/tui-test-cli/src/daemon.rs:1-15](), [crates/tui-test-cli/src/main.rs:75-81]()

---

## Spawning, Paths, and Initialization

The daemon is designed to be spawned lazily by the CLI client when a command targets a session with no active background listener. Paths for control sockets, PID files, and verbose logs are centralized under the user configuration directory.

### Initialization Sequence

When `daemon::run` is invoked [crates/tui-test-cli/src/daemon.rs:54-149](), it executes the following startup sequence:
1.  **Console Control Setup (Windows)**: Unsets console control handlers to ensure signals are not inadvertently propagated to child PTY shells [crates/tui-test-cli/src/daemon.rs:55-60]().
2.  **Directory Verification**: Ensures the global home/config directory exists via `config::ensure_home()` [crates/tui-test-cli/src/daemon.rs:61-61]().
3.  **Recording Sweep**: Removes stale or orphaned trace/recording artifacts for inactive sessions via `sweep_recordings()` [crates/tui-test-cli/src/daemon.rs:62-62]().
4.  **Socket Binding**: Establishes a non-blocking local IPC listener (`ipc::listen`) using session-derived socket names [crates/tui-test-cli/src/daemon.rs:63-65]().
5.  **PID Persistence**: Writes the current process ID (`std::process::id()`) to the session's `.pid` file [crates/tui-test-cli/src/daemon.rs:66-70]().
6.  **Logging Initialization**: If `verbose` is enabled, instantiates a file `Logger` targeting the session log path [crates/tui-test-cli/src/daemon.rs:72-80]().
7.  **Engine Instantiation**: Creates an `Engine` instance wrapping the session name, logger, and recording sink [crates/tui-test-cli/src/daemon.rs:81-89]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLIStart[""CLI Client Launch""]
        DaemonHost[""Daemon Host Process""]
    end

    subgraph "CodeEntitySpace"
        MainFn[""main()""]
        DaemonRun[""daemon::run()""]
        EnsureHome[""config::ensure_home()""]
        IpcListen[""ipc::listen()""]
        PidFile[""config::pid_file()""]
        EngineNew[""Engine::new()""]
    end

    CLIStart --> MainFn
    MainFn --> DaemonRun
    DaemonRun --> EnsureHome
    DaemonRun --> IpcListen
    DaemonRun --> PidFile
    DaemonRun --> EngineNew
    EngineNew --> DaemonHost
```
*Figure 1: Bridging launch commands to daemon initialization functions.*

Sources: [crates/tui-test-cli/src/daemon.rs:54-99](), [crates/tui-test-cli/src/main.rs:75-81]()

---

## Connection Handling and Concurrency

The daemon manages incoming local socket connections using a non-blocking accept loop coupled with a bounded worker model and concurrency primitives.

### Structs and Concurrency Control

*   `Host`: Central state container holding the shared `Engine`, session name, logging flag, cached `Mutex<Response>` status, last activity timestamp, and shutdown flags [crates/tui-test-cli/src/daemon.rs:23-31]().
*   `ConnectionPermit`: An RAII guard over an `AtomicUsize` counter (`MAX_PENDING_REQUESTS`) that limits concurrent client connection threads [crates/tui-test-cli/src/daemon.rs:33-52]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SocketListener[""Local Socket Listener""]
        RequestWorker[""Worker Pool""]
    end

    subgraph "CodeEntitySpace"
        ListenerAccept[""listener.accept()""]
        TryAcquire[""try_acquire_permit()""]
        PermitGuard[""ConnectionPermit""]
        HandleConn[""handle_connection()""]
    end

    SocketListener --> ListenerAccept
    ListenerAccept --> TryAcquire
    TryAcquire --> PermitGuard
    PermitGuard --> HandleConn
    HandleConn --> RequestWorker
```
*Figure 2: Connection acceptance and concurrency control mapping.*

Sources: [crates/tui-test-cli/src/daemon.rs:23-52](), [crates/tui-test-cli/src/daemon.rs:110-123]()

---

## Idle Shutdown and Watchdog

To prevent orphaned background daemons from consuming resources indefinitely, the daemon hosts an idle watchdog thread.

### Watchdog Behavior
*   The watchdog periodically checks the `last_activity` timestamp stored in `Host` [crates/tui-test-cli/src/daemon.rs:28]().
*   Every incoming valid request processed via `handle_connection` updates `last_activity` to `Instant::now()` [crates/tui-test-cli/src/daemon.rs:162-162]().
*   If the elapsed idle duration exceeds configured thresholds, the daemon triggers an automatic graceful shutdown, terminating child PTY processes and unlinking socket/PID files.

Sources: [crates/tui-test-cli/src/daemon.rs:28-28](), [crates/tui-test-cli/src/daemon.rs:99-100](), [crates/tui-test-cli/src/daemon.rs:162-162]()

---

## Cleanup and Termination

The daemon exits via explicit client requests (`Request::Close`, `Request::Shutdown`), idle timeout triggers, or listener errors.

### Cleanup Logic
Upon exiting the main event loop, the daemon executes cleanup procedures:
1.  Marks the session state as stopping via `host.stopping` atomic flags [crates/tui-test-cli/src/daemon.rs:140-140]().
2.  Shuts down the underlying `Engine` instance [crates/tui-test-cli/src/daemon.rs:142-142]().
3.  Invokes `cleanup(&session_name)` to remove the PID file and unlink local domain sockets [crates/tui-test-cli/src/daemon.rs:147-147]().

Sources: [crates/tui-test-cli/src/daemon.rs:140-149]()

---

# Page: IPC Protocol

# IPC Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test-cli/src/protocol.rs](crates/tui-test-cli/src/protocol.rs)

</details>



## Purpose and Scope

This page documents the inter-process communication (IPC) protocol implemented in `crates/tui-test-cli/src/protocol.rs`. It covers the serialized `Request` and `Response` types, error kinds, protocol versioning, socket naming conventions, and cross-platform transport differences between Unix domain sockets and Windows named pipes.

Sources: [crates/tui-test-cli/src/protocol.rs:1-1207]()

---

## Transport Layer and Socket Naming

The `tui-test-cli` architecture relies on a stateless CLI that communicates with a long-running daemon via a local IPC mechanism. The transport layer facilitates the exchange of JSON-encoded commands and results, allowing the CLI to remain lightweight while the daemon manages complex PTY and terminal emulation state.

### Socket Naming and Platform Differences
The daemon identifies sessions by a socket name. The underlying transport mechanism varies by platform to adhere to OS-specific conventions:

| Feature | Unix (Linux/macOS) | Windows |
| :--- | :--- | :--- |
| **Mechanism** | Unix Domain Sockets (UDS) | Named Pipes |
| **Namespace** | Filesystem Path | `\\.\pipe\` Namespace |
| **Implementation** | `GenericFilePath` | `GenericNamespaced` |
| **Cleanup** | Stale socket files are manually removed | Handled by OS |

### IPC Request-Response Lifecycle
The following sequence diagram illustrates the lifecycle of a single IPC exchange between the CLI client and the daemon.

**IPC Request-Response Flow**
```mermaid
sequenceDiagram
    participant CLI as "CLI(protocol.rs)"
    participant OS as "OS Socket Layer"
    participant D as "Daemon(protocol.rs:Request::execute)"

    CLI->>OS: "Stream::connect(socket_name)"
    OS->>D: "Accept Connection"
    CLI->>D: "Write Request JSON + '\n'"
    D->>D: "deserialize(Request)"
    D->>D: "execute(engine)"
    D->>CLI: "Write Response JSON + '\n'"
    CLI->>CLI: "deserialize(Response)"
    CLI->>OS: "Close Connection"
```
Sources: [crates/tui-test-cli/src/protocol.rs:249-254]()

---

## Protocol Schema and Request Types

The protocol uses a tagged JSON format with `PROTOCOL_VERSION = 7` [crates/tui-test-cli/src/protocol.rs:13](). Every message is serialized with `serde` using a `snake_case` tag named `kind` [crates/tui-test-cli/src/protocol.rs:23-25]().

### The Request Enum
The `Request` enum defines all valid commands the CLI can send to the daemon [crates/tui-test-cli/src/protocol.rs:23-247](). Key categories include:
*   **Session Management**: `Open`, `Restart`, `Close`, `Status`, `Shutdown` [crates/tui-test-cli/src/protocol.rs:35-71, 246]()
*   **Input Injection**: `Write`, `Submit`, `Key`, `Press`, `Mouse` [crates/tui-test-cli/src/protocol.rs:85-101]()
*   **Inspection**: `State`, `Text`, `Cells`, `Get` [crates/tui-test-cli/src/protocol.rs:72-84]()
*   **Synchronization & Waits**: `WaitTitle`, `WaitClipboard`, `WaitIdle`, `WaitCommand`, `WaitExit`, `WaitReady`, `WaitBell` [crates/tui-test-cli/src/protocol.rs:109-143]()
*   **Locators & Assertions**: `FindLocator`, `ClickLocator`, `HighlightLocator`, `ExpectLocator`, `ExpectTitle`, `ExpectExitCode`, `ExpectOutput`, `ExpectMode`, `ExpectColors`, `ExpectCursor`, `ExpectBellCount`, `Snapshot` [crates/tui-test-cli/src/protocol.rs:144-214]()
*   **Observability & Streaming**: `Screenshot`, `StartRecording`, `StopRecording`, `FlushRecording`, `Monitor`, `MonitorInputStream` [crates/tui-test-cli/src/protocol.rs:215-245]()

Sources: [crates/tui-test-cli/src/protocol.rs:13-247]()

---

## Error Handling and Exit Codes

The protocol integrates with `tui-test`'s error taxonomy via `ErrorKind` [crates/tui-test-cli/src/protocol.rs:11](). This allows the daemon to communicate failure classifications so the CLI can map them to process exit codes.

**Error Mapping to Code Entities**
```mermaid
graph TD
    subgraph "tui_test::ErrorKind"
        EK["enum ErrorKind"]
        EK_A["Assertion"]
        EK_U["Usage"]
        EK_N["NoSession"]
        EK_I["Internal"]
        
        EK --> EK_A
        EK --> EK_U
        EK --> EK_N
        EK --> EK_I
    end

    subgraph "CLI Exit Code Mapping"
        R["Request::execute"]
        EC["Exit Code Taxonomy"]
    end

    EK_A -.->|Exit Code 1| EC
    EK_U -.->|Exit Code 2| EC
    EK_N -.->|Exit Code 3| EC
    EK_I -.->|Exit Code 5| EC
    
    R -.->|returns Response| EK
```
Sources: [crates/tui-test-cli/src/protocol.rs:4-12], [crates/tui-test-cli/src/protocol.rs:249-254]()

| ErrorKind | Exit Code | Description |
| :--- | :--- | :--- |
| `Assertion` | `1` | An `expect` or `wait` condition failed or timed out. |
| `Usage` | `2` | Malformed requests, invalid arguments, or bad syntax. |
| `NoSession` | `3` | The target socket or session does not exist or is inactive. |
| `Internal` | `5` | Uncaught I/O exceptions, PTY spawn failures, or rendering errors. |

Sources: [crates/tui-test-cli/src/protocol.rs:4-12]()

---

## Specialized Transports (Monitor Mode)

While most commands follow a single request-response exchange, streaming requests like `Monitor` [crates/tui-test-cli/src/protocol.rs:236-241]() and `MonitorInputStream` [crates/tui-test-cli/src/protocol.rs:242-245]() transition the connection into an ongoing stream where the daemon continually pushes terminal grid updates and events back to the CLI client.

Sources: [crates/tui-test-cli/src/protocol.rs:236-245]()

---

# Page: Monitor, ANSI and Console Input

# Monitor, ANSI and Console Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test-cli/src/agent_context.rs](crates/tui-test-cli/src/agent_context.rs)
- [crates/tui-test-cli/src/ansi.rs](crates/tui-test-cli/src/ansi.rs)
- [crates/tui-test-cli/src/console_input.rs](crates/tui-test-cli/src/console_input.rs)
- [crates/tui-test-cli/src/monitor.rs](crates/tui-test-cli/src/monitor.rs)

</details>



## Purpose and Scope

This page documents the interactive terminal monitor, ANSI rendering helpers, console input management, and machine-readable agent context generation inside the `tui-test-cli` crate. These modules enable human observation of active test sessions via a live streaming ANSI view, support cross-platform terminal input parsing (including Windows console APIs), and expose self-documenting metadata for AI agent integration.

Sources: `[crates/tui-test-cli/src/monitor.rs:1-7](), [crates/tui-test-cli/src/ansi.rs:1-5](), [crates/tui-test-cli/src/agent_context.rs:1-4]()`

---

## 1. Live Session Monitor Architecture

The live session monitor allows a human operator to observe or interact with an active session while an automated agent drives it through the background daemon (`crates/tui-test-cli/src/monitor.rs:1-7`). 

### Core Components and Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Background Daemon Session"] -->|Streams Live Frame| B["Monitor Client Viewer"]
        B -->|Captures Terminal Input| C["Input Parser / Mode Mirror"]
    end
    subgraph "Code Entity Space"
        D["tui_test::engine::LiveFrame"] -->|Parsed by| E["monitor::render_frame"]
        E -->|Applies Modes| F["ModeMirror struct"]
        F -->|Writes ANSI Stream| G["ConsoleInput / Stdin"]
    end
```
Sources: `[crates/tui-test-cli/src/monitor.rs:14-32](), [crates/tui-test-cli/src/monitor.rs:39-109]()`

### Frame Rendering and Mode Mirroring

The monitor client maintains a `ModeMirror` struct to track the target's terminal input modes and avoid redundant ANSI escape sequences (`[crates/tui-test-cli/src/monitor.rs:26-32]()`):

```rust
pub(crate) struct ModeMirror {
    keyboard: Option<KeyboardMode>,
    cursor_key_application: Option<bool>,
    bracketed_paste: Option<bool>,
    mouse: Option<MouseMode>,
}
```

The primary rendering function `render_frame` constructs a framed, full-color ANSI snapshot clipped to the viewer terminal dimensions (`[crates/tui-test-cli/src/monitor.rs:39-109]()`):

| Function / Helper | File Path | Role |
| :--- | :--- | :--- |
| `render_frame` | `crates/tui-test-cli/src/monitor.rs` | Renders the emulator grid, borders, title headers, and status line. |
| `header` | `crates/tui-test-cli/src/monitor.rs` | Formats the top border line with session state, shell name, and dimensions. |
| `content` | `crates/tui-test-cli/src/monitor.rs` | Iterates through grid rows/cells, handling inverse cursor cell attributes and SGR styling. |
| `placeholder` | `crates/tui-test-cli/src/monitor.rs` | Renders a centered "no active session" message when no frame is available. |

Sources: `[crates/tui-test-cli/src/monitor.rs:26-178]()`

---

## 2. ANSI Rendering Helpers

The `ansi` module defines standard SGR (Select Graphic Rendition) style constants, cursor controls, mouse reporting modes, and terminal feature toggles (`[crates/tui-test-cli/src/ansi.rs:1-34]()`).

```mermaid
graph TD
    subgraph "ANSI Control Subsystem"
        H["ansi.rs Constants"] -->|Configures| I["Application Cursor Mode"]
        H -->|Configures| J["Bracketed Paste Mode"]
        H -->|Configures| K["Kitty Keyboard Protocol"]
        H -->|Configures| L["SGR Mouse Modes"]
    end
```
Sources: `[crates/tui-test-cli/src/ansi.rs:1-34]()`

### Key ANSI Constants and Functions

* **Borders and Resets**: `BORDER` (`\x1b[38;5;240m`), `RESET` (`\x1b[0m`), `HOME` (`\x1b[H`), `ERASE_DISPLAY` (`\x1b[J`), `ERASE_LINE` (`\x1b[K`) `[crates/tui-test-cli/src/ansi.rs:1-6]()`.
* **Application Cursor & Paste**: `APPLICATION_CURSOR_ENABLE` (`\x1b[?1h`), `BRACKETED_PASTE_ENABLE` (`\x1b[?2004h`) `[crates/tui-test-cli/src/ansi.rs:8-14]()`.
* **Mouse Reporting**: `MOUSE_CLICK_ENABLE` (`\x1b[?1006h\x1b[?1000h`), `MOUSE_DRAG_ENABLE`, `MOUSE_MOTION_ENABLE` `[crates/tui-test-cli/src/ansi.rs:24-26]()`.
* **Dynamic Builders**: 
  * `kitty_keyboard_mode(flags: u8)`: Generates `\x1b[={flags}u` (`[crates/tui-test-cli/src/ansi.rs:28-30]()`).
  * `sgr_mouse(button: u16, x: u16, y: u16, final_byte: u8)`: Generates SGR mouse coordinate sequences `\x1b[<{button};{x};{y}{char}` (`[crates/tui-test-cli/src/ansi.rs:32-34]()`).

Sources: `[crates/tui-test-cli/src/ansi.rs:1-34]()`

---

## 3. Console Input Handling & Windows ConPTY Integration

On Windows platforms, standard stdin reading mechanisms strip certain sequences or interact poorly with ConPTY. The CLI implements a dedicated `ConsoleInput` wrapper leveraging Win32 console APIs (`[crates/tui-test-cli/src/console_input.rs:1-20]()`).

```mermaid
graph TD
    subgraph "Windows Console Subsystem"
        M["GetStdHandle(STD_INPUT_HANDLE)"] -->|Invokes| N["ReadConsoleW"]
        N -->|Returns UTF-16 Buffer| O["High Surrogate Pair Check"]
        O -->|Flushes UTF-8 Bytes| P["Cursor<Vec<u8>> Reader"]
    end
```
Sources: `[crates/tui-test-cli/src/console_input.rs:6-76]()`

### Implementation Details

* **`ConsoleInput` Struct**: Manages the Win32 input `HANDLE`, an internal byte cursor, and UTF-16 surrogate pair tracking (`[crates/tui-test-cli/src/console_input.rs:6-19]()`).
* **UTF-16 to UTF-8 Conversion**: `ReadConsoleW` is called directly to preserve trailing control characters like Ctrl+Z and avoid code-page dependency issues (`[crates/tui-test-cli/src/console_input.rs:41-55]`).
* **Surrogate Handling**: Detects incomplete UTF-16 high surrogate pairs (`0xd800..=0xdbff`) across read boundaries, preserving correctness for multi-byte Unicode input (`[crates/tui-test-cli/src/console_input.rs:66-70]()`).

Sources: `[crates/tui-test-cli/src/console_input.rs:1-76]()`

---

## 4. Agent Context Generation

To support AI agent integration and dynamic tool discovery, `agent_context.rs` introspects the `clap` command model to generate a machine-readable JSON representation of the entire CLI surface (`[crates/tui-test-cli/src/agent_context.rs:1-9]()`).

### Schema Structure

The rendered JSON document contains:
1. `schema_version`: Version string (`"1"`) (`[crates/tui-test-cli/src/agent_context.rs:10-24]()`).
2. `name`, `version`, and `about` metadata (`[crates/tui-test-cli/src/agent_context.rs:25-27]()`).
3. `exit_codes`: Comprehensive mapping of numeric exit codes to failure categories (`[crates/tui-test-cli/src/agent_context.rs:28,36-45]()`).
4. `global_flags` and nested `commands` definitions derived directly from `Cli::command()` (`[crates/tui-test-cli/src/agent_context.rs:14-31]()`).

### Exit Code Taxonomy

| Exit Code | Category | Description |
| :--- | :--- | :--- |
| `0` | Success | Operation completed successfully. |
| `1` | Assertion / Wait | Assertion or wait condition failed. |
| `2` | Usage / Argument | Invalid argument or command usage. |
| `3` | No Session | No active session (run `open` or `run` first). |
| `4` | Daemon / IPC | Background daemon or IPC communication error. |
| `5` | Internal | Internal engine or unrecoverable error. |

Sources: `[crates/tui-test-cli/src/agent_context.rs:1-45]()`

---

# Page: FFI Layer and Binding Generation

# FFI Layer and Binding Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test-ffi/include/tui_test.h](crates/tui-test-ffi/include/tui_test.h)
- [crates/tui-test-ffi/src/lib.rs](crates/tui-test-ffi/src/lib.rs)

</details>



## Purpose and Scope

The FFI layer provides a stable C ABI boundary that enables high-performance language bindings (JavaScript/TypeScript, Python, and Go) to interact directly with the Rust core engine without spawning intermediate CLI processes for every operation. This section provides a high-level overview of the `tui-test-ffi` crate, the generated C header contract (`tui_test.h`), and the binding generation tooling that maintains synchronization between the core engine and foreign language adapters.

For deep technical dives, refer to the child pages:
- [tui-test-ffi Crate](#5.1)
- [Bindgen Tool and Generated Artifacts](#5.2)

---

## 5.1 tui-test-ffi Crate

The `tui-test-ffi` crate defines the FFI surface exposed by the native compiled library, implementing thread-owned asynchronous tasks, structured output encodings, memory ownership boundaries, and robust panic-catching wrappers [crates/tui-test-ffi/src/lib.rs:1-44](). Foreign language bindings invoke exported C functions (such as `tui_open`, `tui_run`, and viewport queries) which marshal arguments across the ABI boundary and delegate execution to the underlying session runtime [crates/tui-test-ffi/src/lib.rs:66-175]().

Memory ownership is strictly divided: input buffers must remain valid for the duration of the call, while output structures (returned via pointers like `*mut TuiResult`) belong exclusively to Rust until they are explicitly released by the caller via `tui_result_free` [crates/tui-test-ffi/src/lib.rs:111-113](). Panic safety is enforced at every boundary crossing using `catch_unwind`, transforming unexpected panics into internal FFI error results [crates/tui-test-ffi/src/lib.rs:21-27]().

```mermaid
graph TD
    A["Foreign Caller (JS/Python/Go)"] -->|Calls C ABI| B["tui_open / tui_run / tui_get_viewport"]
    B -->|boundary() / catch_unwind| C["crates/tui-test-ffi/src/lib.rs:execute()"]
    C -->|Delegates Operation| D["tui_test Engine Core"]
    D -->|Returns OperationResult| E["crates/tui-test-ffi/src/output.rs"]
    E -->|Allocates *mut TuiResult| A
    A -->|Releases via tui_result_free| F["crates/tui-test-ffi/src/lib.rs:tui_result_free"]
```
*Sources: `crates/tui-test-ffi/src/lib.rs` (1-113)*

For details, see [tui-test-ffi Crate](#5.1).

---

## 5.2 Bindgen Tool and Generated Artifacts

To maintain strict alignment between Rust type definitions and foreign language wrappers, the project utilizes the `tui-test-bindgen` tool. This utility inspects the Rust boundary definitions, emits the C header `tui_test.h` [crates/tui-test-ffi/include/tui_test.h:1-2], generates helper bindings (`tasks_generated.rs`), and produces interface stubs for JavaScript/TypeScript and other consumers [crates/tui-test-ffi/src/lib.rs:15-16]().

Continuous integration pipelines enforce synchronization by running `bindgen --check` during validation checks, failing builds if generated artifacts drift from the canonical source code. This eliminates manual synchronization overhead and guards against ABI version mismatches (governed by `ABI_VERSION = 5`) [crates/tui-test-ffi/include/tui_test.h:11] [crates/tui-test-ffi/src/lib.rs:18].

```mermaid
graph TD
    sub52["Bindgen Pipeline"]
    A["Rust Boundary Types (tui-test-ffi)"] -->|Inspected by| B["tools/bindgen (tui-test-bindgen)"]
    B -->|Emits C Header| C["crates/tui-test-ffi/include/tui_test.h"]
    B -->|Emits Rust Helpers| D["crates/tui-test-ffi/src/tasks_generated.rs"]
    B -->|Emits Language Stubs| E["Language Bindings (TS/Python/Go)"]
    C -->|Validated in CI| F["cargo run -p tui-test-bindgen --check"]
```
*Sources: `crates/tui-test-ffi/include/tui_test.h` (1-11), `crates/tui-test-ffi/src/lib.rs` (15-18)*

For details, see [Bindgen Tool and Generated Artifacts](#5.2).

---

# Page: tui-test-ffi Crate

# tui-test-ffi Crate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test-ffi/src/lib.rs](crates/tui-test-ffi/src/lib.rs)
- [crates/tui-test-ffi/src/output.rs](crates/tui-test-ffi/src/output.rs)
- [crates/tui-test-ffi/src/tests.rs](crates/tui-test-ffi/src/tests.rs)
- [crates/tui-test-ffi/src/type_helpers.rs](crates/tui-test-ffi/src/type_helpers.rs)
- [crates/tui-test-ffi/src/types.rs](crates/tui-test-ffi/src/types.rs)

</details>



The `tui-test-ffi` crate (`[crates/tui-test-ffi/src/lib.rs:1-3]()`) provides a typed C Foreign Function Interface (FFI) ABI boundary shared by all language adapters (JavaScript/TypeScript, Python, and Go). It bridges the native Rust core engine (`crates/tui-test`) with foreign runtimes by wrapping operations in safe C-compatible structs, managing memory ownership across the FFI boundary, trapping panics, and supporting asynchronous task polling.

Sources: `[crates/tui-test-ffi/src/lib.rs:1-3]()`

---

## FFI Surface and ABI Boundary

The crate exposes a stable ABI version `ABI_VERSION` (`[crates/tui-test-ffi/src/lib.rs:18]()`), queried via `tui_abi_version()` (`[crates/tui-test-ffi/src/lib.rs:59-62]`). All FFI entrypoints are marked with `#[no_mangle]` and `pub extern "C"`. 

To prevent Rust panics from unwinding across the FFI boundary (which is undefined behavior in C), every top-level call wraps its execution logic using `std::panic::catch_unwind` and `AssertUnwindSafe` (`[crates/tui-test-ffi/src/lib.rs:9,21-27]()`). 

The primary helper functions driving the ABI are:
* `boundary()`: Executes a synchronous closure that returns a `Result<OperationResult>`, catching panics and translating errors into an allocated `*mut TuiResult` (`[crates/tui-test-ffi/src/lib.rs:21-27]()`).
* `execute()`: Parses input session descriptions, prepares the operation, and dispatches it to the asynchronous task execution runtime (`[crates/tui-test-ffi/src/lib.rs:28-44]()`).
* `finish_trace_and_close()`: Combines trace finalization and session closure while tolerating missing sessions (`[crates/tui-test-ffi/src/lib.rs:46-58]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["ForeignCaller"] -->|Invokes| B["tui_open / tui_run / tui_get_viewport"]
    end

    subgraph "Code Entity Space"
      B --> C["lib::boundary() / lib::execute()"]
      C --> D["std::panic::catch_unwind"]
      D -->|Ok| E["input::session() / Operation"]
      D -->|Panic| F["output::error(TuiTestError::internal)"]
      E --> G["tasks::execute() / session::execute()"]
      G --> H["output::operation()"]
      F --> I["*mut TuiResult"]
      H --> I
    end
```

Sources: `[crates/tui-test-ffi/src/lib.rs:9-62]()`

---

## Memory Ownership and Lifecycle Rules

Memory ownership across the FFI boundary follows strict rules defined in the crate documentation (`[crates/tui-test-ffi/src/lib.rs:2-3]()`):
1. **Inputs**: C ABI input buffers (such as `TuiString`) must remain valid and readable *only* for the duration of the FFI call (`[crates/tui-test-ffi/src/lib.rs:2]()`). Foreign callers pass borrowed pointers; the Rust adapter immediately copies inputs into owned Rust structures before execution (`[crates/tui-test-ffi/src/lib.rs:2]()`).
2. **Outputs**: All returned output structures (`*mut TuiResult`) belong entirely to Rust until explicitly freed by the foreign caller via `tui_result_free()` (`[crates/tui-test-ffi/src/lib.rs:3,111-113]()`).
3. **Internal Storage**: Heap allocations for strings, cells, matches, and spans are anchored inside an auxiliary `Storage` struct (`[crates/tui-test-ffi/src/output.rs:6-16]()`). When an operation completes, `complete()` wraps both the `TuiResult` and the backing `Storage` box into raw pointers via `Box::into_raw()` (`[crates/tui-test-ffi/src/output.rs:94-97]()`). Calling `tui_result_free()` reconstructs the box and drops all associated allocations.

Sources: `[crates/tui-test-ffi/src/lib.rs:2-3]`, `[crates/tui-test-ffi/src/output.rs:6-16,94-113]()`

---

## Type Helpers and ABI Definitions

The FFI definitions are housed in `types.rs` (`[crates/tui-test-ffi/src/types.rs:1-266]()`) (and mirrored in `type_helpers.rs` (`[crates/tui-test-ffi/src/type_helpers.rs:1-91]()`)). All structures are annotated with `#[repr(C)]` to ensure a stable C layout.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Foreign Language Structs"] -->|Maps to| B["C-Compatible ABI Layout"]
    end

    subgraph "Code Entity Space"
      B --> C["TuiString"]
      B --> D["TuiResult"]
      B --> E["TuiOpenOptions"]
      B --> F["TuiCell"]
      C --> C1["data: *const u8, len: usize"]
      D --> D1["error_kind: u32, error_message: TuiString, private_data: *mut c_void"]
      E --> E1["backend, shell, cols, rows, cwd, env, timeouts"]
      F --> F1["x, y, character, fg, bg, bold, dim, link"]
    end
```

Key type definitions include:
* `TuiString`: A borrowed UTF-8 byte pointer and length (`[crates/tui-test-ffi/src/types.rs:7-12]()`). A `NULL` data pointer denotes absence, while a non-NULL pointer with zero length represents an explicitly empty string.
* `TuiResult`: The unified return type for FFI operations (`[crates/tui-test-ffi/src/types.rs:67-92]()`). It contains error indicators (`error_kind`, `error_message`, `error_details`, `error_artifact`), scalar results (`text`, `number`, `exit_code`), compound results (`viewport`, `cursor`, `size`, `state`), pointer arrays (`cells`, `matches`, `bells`, `strings`), and `private_data` holding the heap-allocated `Storage` pointer.
* `TuiOpenOptions`: Configuration options for opening a new session (`[crates/tui-test-ffi/src/types.rs:213-229]`).
* `TuiColor`: Encodes color modes where `kind` is `0` (default), `1` (indexed), or `2` (RGB) (`[crates/tui-test-ffi/src/types.rs:54-63]()`).

Sources: `[crates/tui-test-ffi/src/type_helpers.rs:1-92]`, `[crates/tui-test-ffi/src/types.rs:1-266]()`

---

## Generated Output and Tasks Modules

The FFI crate relies on code-generated helper modules to keep serialization and task polling boilerplate synchronized with the core engine:
* `output_generated.rs`: Included directly inside `output.rs` (`[crates/tui-test-ffi/src/output.rs:4]()`), providing conversion helpers for complex engine responses into C-compatible types.
* `tasks_generated.rs`: Declares asynchronous task handles (`TuiTask`) and polling bindings (`[crates/tui-test-ffi/src/lib.rs:15-16]()`). Asynchronous operations return a task handle that language bindings can poll without blocking the main thread.

Sources: `[crates/tui-test-ffi/src/lib.rs:15-16]`, `[crates/tui-test-ffi/src/output.rs:4]()`

---

## FFI Test Suite and Safety Validation

The FFI test suite (`[crates/tui-test-ffi/src/tests.rs:1-332]()`) validates safety guarantees, asynchronous task polling, panic containment, and input conversions.

Key test scenarios include:
* **Asynchronous Polling (`completed`)**: Helper function that polls an asynchronous `TuiTask` until completion within a timeout window (`[crates/tui-test-ffi/src/tests.rs:4-19]()`).
* **Panic Containment**: Validates that intentional native panics (`tui_panic_probe_start()`) are safely caught and reported as internal errors (`error_kind == 5`) without crashing the test runner (`[crates/tui-test-ffi/src/tests.rs:38-44,134-147]()`).
* **Pointer Option Validation**: Ensures that pointer-based variants (e.g., `tui_open_ptr`, `tui_run_ptr`, `tui_screenshot_ptr`) correctly reject null pointers with usage error codes (`[crates/tui-test-ffi/src/tests.rs:102-132]()`).
* **Input Conversion**: Verifies that explicit zero values, boolean flags, and empty strings are correctly preserved during option parsing (`[crates/tui-test-ffi/src/tests.rs:168-201]()`).

Sources: `[crates/tui-test-ffi/src/tests.rs:1-332]()`

---

# Page: Bindgen Tool and Generated Artifacts

# Bindgen Tool and Generated Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/check-native-header.c](.github/scripts/check-native-header.c)
- [.github/scripts/release/package-node.test.mjs](.github/scripts/release/package-node.test.mjs)
- [crates/tui-test-ffi/src/output_generated.rs](crates/tui-test-ffi/src/output_generated.rs)
- [crates/tui-test-ffi/src/tasks_generated.rs](crates/tui-test-ffi/src/tasks_generated.rs)
- [tools/bindgen/src/boundaries.rs](tools/bindgen/src/boundaries.rs)
- [tools/bindgen/src/javascript.rs](tools/bindgen/src/javascript.rs)

</details>



This leaf page details `tools/bindgen` (`tui-test-bindgen`), the internal code-generation tool responsible for keeping the FFI boundary, C headers, and JavaScript/TypeScript bindings synchronized with the Rust core models in `tui-test`. It covers AST parsing of core types, the emitter pipelines, the resulting generated artifacts (`*_generated.rs`), and how continuous integration enforces strict regeneration checks.

---

## 5.2.1 Boundary Definitions and Model Parsing

The bindgen engine starts by loading source models directly from the Rust core crate (`crates/tui-test/src/`). Instead of maintaining a separate schema definition file, it parses the authoritative Rust structs and enums at compile time using the `syn` crate.

The `Models::load` function reads specific subsystem modules such as `api.rs`, `locator_query.rs`, `diagnostics.rs`, `profile.rs`, `shell/mod.rs`, `terminal/backend.rs`, and `terminal/cell.rs` [tools/bindgen/src/boundaries.rs:23-42](). The helper `Models::parse` iterates through the AST items, capturing named structs and enums into memory structures (`BTreeMap` collections of fields and variants) [tools/bindgen/src/boundaries.rs:44-82]().

```mermaid
graph TD
    subgraph "Rust Source Modules"
        API["crates/tui-test/src/api.rs"]
        LOC["crates/tui-test/src/locator_query.rs"]
        CELL["crates/tui-test/src/terminal/cell.rs"]
    end

    subgraph "Bindgen Parsing Engine"
        LOAD["Models::load"]
        PARSE["Models::parse"]
        SYN["syn::parse_file"]
    end

    API --> LOAD
    LOC --> LOAD
    CELL --> LOAD
    LOAD --> PARSE
    PARSE --> SYN
    SYN --> MAP["BTreeMap Fields & Enums"]
```
*Figure 1: Model parsing pipeline loading Rust AST structs into bindgen.*

Sources: [tools/bindgen/src/boundaries.rs:23-82]()

---

## 5.2.2 JavaScript/TypeScript and Header Emitters

Once core models and boundary specifications are loaded, separate emitters format the metadata into target-specific definitions. 

The JavaScript and TypeScript emitter (`tools/bindgen/src/javascript.rs`) maps Rust methods, owned operations, and result variants (`METHODS`) alongside input payloads (`INPUTS`) and enums (`ENUMS`) into corresponding TypeScript typings [tools/bindgen/src/javascript.rs:6-104](). The core function `ts_type()` translates Rust primitives, vectors, options, and complex structures into valid TypeScript types (e.g., converting `Option<T>` to `T | null`, and `BTreeMap` to `Record<string, boolean>`) [tools/bindgen/src/javascript.rs:105-141](). Parameter transformations are applied via `parameter()` and `parameters()` to normalize optional flags, button descriptors, and queries for Koffi FFI consumption [tools/bindgen/src/javascript.rs:143-180]().

Header emission builds corresponding C-compatible structs (`#[repr(C)]`) and helper functions to allow non-Rust callers (such as C, Python, or Go via `ctypes` or `purego`) to interact with FFI task handles and serialization layers [tools/bindgen/src/boundaries.rs:180-210]().

```mermaid
graph TD
    subgraph "Emitter Pipeline"
        MODS["BTreeMap Fields & Enums"]
        JS["javascript.rs ts_type"]
        BOUND["boundaries.rs c_type / c_output"]
    end

    subgraph "Targets"
        TS["TypeScript Bindings"]
        HDR["C Header tui_test.h"]
        RSGEN["*_generated.rs Files"]
    end

    MODS --> JS
    MODS --> BOUND
    JS --> TS
    BOUND --> HDR
    BOUND --> RSGEN
```
*Figure 2: Emitter pipeline transforming parsed models into language artifacts.*

Sources: [tools/bindgen/src/boundaries.rs:180-210](), [tools/bindgen/src/javascript.rs:6-180]()

---

## 5.2.3 Generated Artifacts

Code generation writes directly into the `crates/tui-test-ffi/` directory, producing deterministic files prefixed with `_generated.rs`. These files must never be edited manually; they bear the explicit warning: `// Generated by cargo run -p tui-test-bindgen. Do not edit.` [crates/tui-test-ffi/src/output_generated.rs:1-2]().

Key generated artifacts include:
* **`output_generated.rs`**: Contains mapping functions that convert Rust API output structures into C-repr equivalents. For instance, `open_value`, `cursor`, `size`, `viewport`, `state`, and `cell` convert structures like `tui_test::api::Cell` into FFI-safe `TuiCell` instances with explicit bitfields and string pointer mappings [crates/tui-test-ffi/src/output_generated.rs:1-137]().
* **`tasks_generated.rs`**: Automatically generates the `_start` asynchronous task wrappers (`#[no_mangle] pub unsafe extern "C` functions) for every FFI operation, such as `tui_get_viewport_start`, `tui_scroll_start`, `tui_open_start`, and `tui_run_start` [crates/tui-test-ffi/src/tasks_generated.rs:3-168]().

Sources: [crates/tui-test-ffi/src/output_generated.rs:1-137](), [crates/tui-test-ffi/src/tasks_generated.rs:3-168]()

---

## 5.2.4 CI `--check` Mode and Regeneration Enforcement

To prevent drift between the Rust core business logic and generated bindings, the codebase relies on an automated check within the CI pipeline. 

Developers and CI workflows run `cargo run -p tui-test-bindgen -- --check` (or equivalent workspace validations) to verify that no modified Rust models lack corresponding updates in generated FFI outputs and headers. Additionally, test scripts such as `.github/scripts/check-native-header.c` compile against `tui_test.h` to ensure header integrity and type safety across C compilation units [.github/scripts/check-native-header.c:1-7](). If any generated file differs from the expected bindgen output, the build fails immediately.

Sources: [.github/scripts/check-native-header.c:1-7]()

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [bindings/js/README.md](bindings/js/README.md)
- [bindings/js/native/index.js](bindings/js/native/index.js)
- [bindings/python/README.md](bindings/python/README.md)
- [references/rust.md](references/rust.md)

</details>



The `tui-test` project provides cross-platform client libraries in JavaScript/TypeScript, Python, Go, and Rust. These language bindings wrap the native core engine via a shared typed C ABI (`tui-test-ffi`), exposing consistent API shapes for controlling, inspecting, and testing terminal sessions.

### Native Loading and Architecture Overview

Each language client relies on a native binding adapter that loads the compiled `tui-test-ffi` shared library (`.dylib`, `.so`, or `.dll`) for the current platform [bindings/js/README.md:13-14](), [bindings/python/README.md:13-14](). The client libraries manage memory boundaries, cross-language task handles, and ABI version validation [bindings/python/README.md:17](), [bindings/js/native/index.js:63-66]().

**Entity Mapping: Language Clients to Native Engine**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1["UserTestScript"] --> N2["ClientSession"]
    end

    subgraph "CodeEntitySpace"
        N2 --> JS["TuiTestClass @microsoft/tui-test"]
        N2 --> PY["TuiTestClass tui_test"]
        N2 --> GO["ClientStruct bindings/go"]
        N2 --> RS["SessionStruct tui-test-rs"]
        
        JS --> KF["KoffiAdapter bindings/js/native/index.js"]
        PY --> CT["CtypesLoader bindings/python"]
        GO --> PG["PuregoLoader bindings/go"]
        RS --> EN["EngineRustCore crates/tui-test"]
        
        KF --> FFI["TuiTestFFI tui-test-ffi"]
        CT --> FFI
        PG --> FFI
        EN --> FFI
    end

    style N1 stroke-width:2px
    style FFI stroke-width:2px
```
**Sources:**
- `bindings/js/README.md:13-16`()
- `bindings/js/native/index.js:28-66`()
- `bindings/python/README.md:13-17`()

---

### JavaScript / TypeScript Bindings

The `@microsoft/tui-test` package provides an ESM-only TypeScript interface for Node.js, Bun, and Deno environments [bindings/js/README.md:11](). It uses Koffi to interface directly with the typed C ABI [bindings/js/README.md:14]().

- **Primary Class:** `TuiTest` [bindings/js/README.md:65]()
- **Runtime Target:** Node.js 20+ [bindings/js/README.md:11]()
- **Native Loader:** Koffi adapter loading platform binaries [bindings/js/README.md:13-14]()

For detailed documentation on the `TuiTest` class, Locator/Keyboard/Mouse APIs, and configuration options, see [JavaScript / TypeScript Bindings](#6.1).

**Entity Mapping: JavaScript Runtime to FFI**
```mermaid
graph LR
    subgraph "CodeEntitySpace"
        JS_API["TuiTest bindings/js"] --> JS_ADAPTER["createAdapter bindings/js/native/adapter.js"]
        JS_ADAPTER --> KOFFI["koffi.load bindings/js/native/index.js"]
        KOFFI --> SHARED["tui_test_ffi shared library"]
    end

    style JS_API stroke-width:2px
    style SHARED stroke-width:2px
```
**Sources:**
- `bindings/js/README.md:11-20`()
- `bindings/js/native/index.js:4-67`()

---

### Python Bindings

The `tui-test` Python package offers an `asyncio`-based client library designed for Python 3.8+ [bindings/python/README.md:11]() and test runners like `pytest`. It communicates with the native engine via generated `ctypes` bindings without requiring a custom Python extension module [bindings/python/README.md:13-14]().

- **Primary Class:** `TuiTest` [bindings/python/README.md:79]()
- **Build System:** Hatchling / `setuptools-rust` [bindings/python/README.md:29]()
- **Native Loader:** `ctypes` ABI verification and library loader [bindings/python/README.md:13-17]()

For detailed documentation on the async client, error handling, and `pytest` helpers, see [Python Bindings](#6.2).

**Sources:**
- `bindings/python/README.md:1-55`()

---

### Go Bindings

The Go bindings located under `bindings/go` provide a native client library wrapping the core engine [bindings/go/README.md:1]() (covered in child page #6.3). It utilizes `purego` to perform dynamic symbol loading without cgo dependencies, extracting embedded libraries and enforcing ABI compatibility checks.

For detailed documentation on the Go client, engine types, and library extraction, see [Go Bindings](#6.3).

**Sources:**
- `bindings/go/README.md:1-20`()

---

### Rust Library API

For Rust projects, `tui-test-rs` (`crates/tui-test`) can be consumed directly as a native dependency [references/rust.md:3-8](). It provides complete programmatic access to the terminal session, terminal backends, operational controls, and structured diagnostics [references/rust.md:24-37]().

- **Primary Type:** `Session` [references/rust.md:28]()
- **Core Abstractions:** `Locator`, `Operation`, `OpenOptions` [references/rust.md:30-33]()

For detailed usage guidelines and API references, see [Rust Library API](#6.4).

**Sources:**
- `references/rust.md:1-47`()

---

### Binding Test Suites

To ensure behavioral parity across all languages, the repository includes shared test suites that validate protocol conformance, integration behavior, and option handling across JavaScript, Python, and Go bindings.

For information on running these test suites and validating multi-language compatibility, see [Binding Test Suites](#6.5).

**Sources:**
- `SKILL.md:112-118`()

---

# Page: JavaScript / TypeScript Bindings

# JavaScript / TypeScript Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/js/native/index.d.ts](bindings/js/native/index.d.ts)
- [bindings/js/package.json](bindings/js/package.json)
- [bindings/js/src/client.ts](bindings/js/src/client.ts)
- [bindings/js/src/config.ts](bindings/js/src/config.ts)
- [bindings/js/src/errors.ts](bindings/js/src/errors.ts)
- [bindings/js/src/index.ts](bindings/js/src/index.ts)
- [bindings/js/src/native.ts](bindings/js/src/native.ts)
- [bindings/js/src/test/index.ts](bindings/js/src/test/index.ts)
- [bindings/js/src/types.ts](bindings/js/src/types.ts)
- [bindings/js/src/version.ts](bindings/js/src/version.ts)
- [bindings/js/test/helpers.test.mjs](bindings/js/test/helpers.test.mjs)
- [bindings/js/test/native.test.mjs](bindings/js/test/native.test.mjs)
- [bindings/js/test/options.test.mjs](bindings/js/test/options.test.mjs)
- [bindings/python/src/tui_test/types.py](bindings/python/src/tui_test/types.py)

</details>



The `@microsoft/tui-test` npm package provides high-level JavaScript and TypeScript bindings for the `tui-test` native terminal engine. It enables developers to programmatically control, inspect, automate, and test terminal sessions and full-screen TUI programs using a modern, promise-based API. The package relies on `koffi` to interface with the compiled Rust core library via a native FFI boundary and supports execution across multiple JavaScript runtimes including Node.js, Bun, and Deno [bindings/js/package.json:1-72](), [bindings/js/src/native.ts:83-110]().

## Core API: The `TuiTest` Class

The primary entry point for interaction is the `TuiTest` class, which manages session handles and provides high-level orchestration methods for spawning shells, executing commands, typing, and reading terminal states.

### Initialization and Configuration
When a `TuiTest` instance is instantiated, it binds to a specific session name (resolving defaults via environment variables if omitted) and configures optional client settings such as terminal profiles, timeouts, and artifact collection [bindings/js/src/client.ts:1-36](), [bindings/js/src/config.ts:18-20]().

*   **`open(options)`**: Spawns a shell session (e.g., `bash`, `pwsh`, `zsh`) with specified dimensions, environment variables, and prompt-readiness waits [bindings/js/src/client.ts:1-149]().
*   **`run(program, args, options)`**: Directly launches a program inside the terminal session without an intermediate shell wrapper [bindings/js/src/client.ts:151-166]().
*   **`close(options)`**: Terminates the active session and cleans up native resources [bindings/js/src/client.ts:1-311]().

Sources: [bindings/js/src/client.ts:1-166](), [bindings/js/src/config.ts:18-20]()

---

## Locator, Keyboard, and Mouse APIs

The library exposes expressive helper classes for fine-grained interaction with terminal content and UI elements:

*   **`Locator`**: Implements query selectors modeled after web automation tools. Methods like `getByText()`, `getByStyle()`, `getByLink()`, `and()`, `or()`, `filter()`, `first()`, `last()`, and `nth()` allow precise targeting of terminal screen regions, leading to methods like `click()`, `highlight()`, `expect()`, and `locations()` [bindings/js/src/client.ts:139-160]().
*   **`Keyboard`**: Accessed via the terminal instance, providing methods for raw key injection: `press()`, `down()`, `repeat()`, and `up()` [bindings/js/src/client.ts:230-252]().
*   **`Mouse`**: Handles coordinate-based and text-anchored mouse interactions including `click()`, `down()`, `up()`, `drag()`, and `scroll()`, supporting modifiers like `alt`, `ctrl`, and `shift` [bindings/js/src/client.ts:90-112](), [bindings/js/test/options.test.mjs:150-204]().

Sources: [bindings/js/src/client.ts:90-252](), [bindings/js/test/options.test.mjs:150-204]()

---

## Native Koffi Adapter and Data Flow

The package bridges JavaScript execution to the compiled Rust engine using `koffi` to load shared libraries (`.so`, `.dylib`, `.dll`) dynamically based on the host operating system and architecture [bindings/js/package.json:27-35](), [bindings/js/src/native.ts:83-110]().

```mermaid
graph TD
    subgraph "JavaScript Space"
      A["TuiTest.type()"] --> B["NativeRuntime.press()"]
      B --> C["loadBinding()"]
    end
    subgraph "Native FFI Boundary"
      C --> D["koffi.load('tui-test')"]
      D --> E["NativeSession Handle"]
      E --> F["tui_run_start / tui_session_write"]
    end
    subgraph "Rust Engine Core"
      F --> G["Engine Session Registry"]
      G --> H["PTY / Emulator Backend Grid"]
    end
    style A fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```

When an asynchronous method is called, `NativeRuntime` invokes native functions through the adapter layer [bindings/js/src/native.ts:216-228](). Errors thrown by the native engine are intercepted, parsed via `mapNativeError()`, and converted into typed exception structures [bindings/js/src/native.ts:155-204]().

Sources: [bindings/js/package.json:27-35](), [bindings/js/src/native.ts:83-228]()

---

## Types, Configuration, and Error Taxonomy

The bindings enforce robust typing and structured error mapping across the FFI boundary:

*   **Error Taxonomy**: Maps engine error envelopes to `ExpectationError` (assertions), `UsageError` (invalid arguments or type errors), `NoSessionError` (missing sessions), and `InternalError` (unexpected crashes) [bindings/js/src/errors.ts](), [bindings/js/src/native.ts:116-204]().
*   **Configuration Payloads**: Functions like `backendPayload()`, `timeoutsPayload()`, `profilePayload()`, and `artifactPayload()` sanitize options before passing them to the native layer [bindings/js/src/config.ts:62-216]().
*   **Data Structures**: Defines comprehensive TypeScript interfaces for `Cell`, `State`, `Cursor`, `Viewport`, `TextMatch`, and failure diagnostics [bindings/js/src/types.ts:1-215]().

Sources: [bindings/js/src/config.ts:62-216](), [bindings/js/src/errors.ts](), [bindings/js/src/native.ts:116-204](), [bindings/js/src/types.ts:1-215]()

---

## Test Helpers and Utilities

The package exports a specialized test helper module (`@microsoft/tui-test/test`) designed for test runners [bindings/js/package.json:11-15]():

*   **`createTerminal(options)`**: Automatically provisions a unique ephemeral session and registers a lifecycle safety net [bindings/js/test/index.ts:20-138]().
*   **`withTerminal(options, fn)`**: Wraps test execution blocks, ensuring automatic cleanup and failure marking via `close({ failed: true })` on exceptions [bindings/js/test/index.ts:139-161]().
*   **`terminalSnapshot(text)`**: Normalizes terminal screen output by stripping trailing whitespace for stable snapshot assertions [bindings/js/test/index.ts:165-171]().

Sources: [bindings/js/test/index.ts:1-171]()

---

## Packaging, Version Checks, and Multi-Runtime Support

Distributed as an ECMAScript Module (ESM), `@microsoft/tui-test` requires Node.js 20 or higher and provides native targets across Linux, macOS, and Windows [bindings/js/package.json:1-35]().

```mermaid
graph LR
    subgraph "Package Distribution"
      A["package.json"] --> B["index.ts (Exports)"]
      B --> C["client.ts"]
      B --> D["native.ts"]
    end
    subgraph "JavaScript Runtimes"
      D --> E["Node.js (node --test)"]
      D --> F["Bun (bun test)"]
      D --> G["Deno (deno test)"]
    end
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
```

Version checks verify compatibility between the TypeScript wrapper and the loaded native library binary [bindings/js/src/version.ts:1-1](), while package scripts run parallel test suites across Node, Bun, and Deno [bindings/js/package.json:36-47]().

Sources: [bindings/js/package.json:1-47](), [bindings/js/src/version.ts:1-1]()

---

# Page: Python Bindings

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/pyproject.toml](bindings/python/pyproject.toml)
- [bindings/python/src/tui_test/__init__.py](bindings/python/src/tui_test/__init__.py)
- [bindings/python/src/tui_test/_abi.py](bindings/python/src/tui_test/_abi.py)
- [bindings/python/src/tui_test/_config.py](bindings/python/src/tui_test/_config.py)
- [bindings/python/src/tui_test/_native.py](bindings/python/src/tui_test/_native.py)
- [bindings/python/src/tui_test/_native.pyi](bindings/python/src/tui_test/_native.pyi)
- [bindings/python/src/tui_test/client.py](bindings/python/src/tui_test/client.py)
- [bindings/python/src/tui_test/diagnostics.py](bindings/python/src/tui_test/diagnostics.py)
- [bindings/python/src/tui_test/errors.py](bindings/python/src/tui_test/errors.py)
- [bindings/python/src/tui_test/testing.py](bindings/python/src/tui_test/testing.py)
- [bindings/python/tests/test_native_api.py](bindings/python/tests/test_native_api.py)
- [bindings/python/tests/test_options.py](bindings/python/tests/test_options.py)

</details>



The `tui-test` Python package provides an asynchronous Python client wrapping the native Rust FFI library (`libtui_test_ffi`) via `ctypes`. It offers programmatic control of terminal sessions, robust locators, terminal inspection, recording, and diagnostics integration tailored for test runners like `pytest`.

## Overview and Scope

The Python bindings expose an idiomatic `asyncio` client that communicates directly with the Rust core engine through a typed C Application Binary Interface (ABI). Key modules within `bindings/python/src/tui_test/` include:
*   `_config.py`: Configuration resolution, session naming, timeout mapping, and profile normalization [bindings/python/src/tui_test/_config.py:1-187]().
*   `_abi.py`: `ctypes` structure definitions matching the generated FFI types and ABI version [bindings/python/src/tui_test/_abi.py:1-320]().
*   `_native.py`: Dynamic loading of `libtui_test_ffi`, ABI version checking, and asynchronous wrapper execution [bindings/python/src/tui_test/_native.py:49-204]().
*   `client.py`: The core `TuiTest` asynchronous client and `Locator` query builder [bindings/python/src/tui_test/client.py:1-236]().
*   `errors.py` & `diagnostics.py`: Structured error mapping (Assertion, Usage, NoSession, Internal) and failure artifact refs [bindings/python/src/tui_test/errors.py:1-44](), [bindings/python/src/tui_test/diagnostics.py:8-152]().
*   `testing.py`: Pytest helper utilities, context managers, and terminal option defaults [bindings/python/src/tui_test/testing.py:1-219]().

Sources: [bindings/python/src/tui_test/__init__.py:1-79](), [bindings/python/src/tui_test/_config.py:1-187]()

## Packaging and Project Metadata

The package is packaged using `setuptools` and `setuptools-rust` as specified in `pyproject.toml` [bindings/python/pyproject.toml:1-3](). It targets Python 3.8+ [bindings/python/pyproject.toml:10]() and bundles type stubs (`*.pyi`) and inline type markers (`py.typed`) [bindings/python/pyproject.toml:30]().

```mermaid
graph TD
    subgraph "Pyproject Packaging"
        PT["pyproject.toml"] --> ST["setuptools.build_meta"]
        ST --> SR["setuptools-rust"]
        PT --> PKG["tui_test Package"]
        PKG --> TYP["py.typed & *.pyi Stubs"]
    end
```
Sources: [bindings/python/pyproject.toml:1-30]()

## Native Loading and C ABI Boundary (`_native.py` & `_abi.py`)

The native bridge loads the compiled shared library (`tui_test_ffi.dll`, `libtui_test_ffi.dylib`, or `libtui_test_ffi.so`) depending on the host platform [bindings/python/src/tui_test/_native.py:53-57](). 

### Library Loading and ABI Verification
When `_load()` is invoked, it locates the native library via `TUI_TEST_NATIVE_LIBRARY` environment variable or falls back to the package directory [bindings/python/src/tui_test/_native.py:58-60](). It verifies the library's exported version against `abi.ABI_VERSION` [bindings/python/src/tui_test/_native.py:66-70]().

**Native Loading and Invocation Flow**
```mermaid
sequenceDiagram
    participant App as "Python Application"
    participant Native as "_native.py"
    participant ABI as "_abi.py"
    participant Lib as "libtui_test_ffi"

    App->>Native: _invoke(name, args)
    Native->>Native: _load()
    Native->>Lib: tui_abi_version()
    Lib-->>Native: version integer
    Native->>ABI: configure(library)
    Native->>Lib: tui_<name>(*args)
    Lib-->>Native: pointer to TuiResult
    Native->>Native: _result(result, kind)
    Native-->>App: Decoded Python Objects / Exceptions
```
Sources: [bindings/python/src/tui_test/_native.py:49-196](), [bindings/python/src/tui_test/_abi.py:1-5]дою

## Asynchronous Client (`client.py`) and Locator API

The `TuiTest` class provides high-level asynchronous operations on terminal sessions. It delegates execution to an underlying `NativeSession` instance created via `_native.py` [bindings/python/src/tui_test/_native.py:37-40]().

### Exception Translation
Native errors returned from the FFI boundary are intercepted by `_await_native` and decoded from JSON error envelopes via `_decode_native_error` into structured exceptions (`ExpectationError`, `UsageError`, `NoSessionError`, `InternalError`) [bindings/python/src/tui_test/client.py:68-112]().

**Client Request and Error Translation Flow**
```mermaid
graph TD
    subgraph "Python Client Space"
        TC["TuiTest (client.py)"] --> AN["_await_native()"]
        AN --> DN["_decode_native_error()"]
    end
    subgraph "Native C ABI Space"
        NS["NativeSession (_native.py)"] --> INV["_invoke()"]
        INV --> LIB["libtui_test_ffi"]
    end
    DN --> ERR["errors.py (ExpectationError / UsageError)"]
```
Sources: [bindings/python/src/tui_test/client.py:68-112](), [bindings/python/src/tui_test/_native.py:178-196]()

## Errors and Diagnostics (`errors.py` & `diagnostics.py`)

The error hierarchy inherits from `TuiTestError`, mapping directly to stable exit codes and error kinds:
*   `ExpectationError`: `kind = "assertion"`, exit code `1` [bindings/python/src/tui_test/errors.py:25-27]()
*   `UsageError`: `kind = "usage"`, exit code `2` [bindings/python/src/tui_test/errors.py:30-32]()
*   `NoSessionError`: `kind = "no_session"`, exit code `3` [bindings/python/src/tui_test/errors.py:35-37]()
*   `InternalError`: `kind = "internal"`, exit code `5` [bindings/python/src/tui_test/errors.py:40-42]()

Diagnostics data classes such as `FailureDetails`, `FailureArtifactRef`, and `FailureReason` parse failure payload structures to expose reports, screen text snapshots, and timelines [bindings/python/src/tui_test/diagnostics.py:8-152]().

Sources: [bindings/python/src/tui_test/errors.py:1-44](), [bindings/python/src/tui_test/diagnostics.py:8-152]()

## Testing Helpers and Pytest Integration (`testing.py`)

The `testing.py` module supplies helper utilities for test suites, including `TerminalOptions`, `create_terminal`, and the asynchronous context manager `terminal()` [bindings/python/src/tui_test/testing.py:42-61](), [bindings/python/src/tui_test/testing.py:176-210]().

*   `set_terminal_defaults(**values)`: Configures global test defaults [bindings/python/src/tui_test/testing.py:68-76]().
*   `terminal()`: Async context manager that initializes a terminal session, tracks it for cleanup via an atexit safety net, and yields the `TuiTest` instance [bindings/python/src/tui_test/testing.py:94-118](), [bindings/python/src/tui_test/testing.py:202-210]().
*   `terminal_snapshot(text)`: Trims trailing whitespace and empty lines for snapshot assertion testing [bindings/python/src/tui_test/testing.py:215-219]().

Sources: [bindings/python/src/tui_test/testing.py:1-219]()

---

# Page: Go Bindings

# Go Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [bindings/go/README.md](bindings/go/README.md)
- [bindings/go/client.go](bindings/go/client.go)
- [bindings/go/engine.go](bindings/go/engine.go)
- [bindings/go/examples/smoke/main.go](bindings/go/examples/smoke/main.go)
- [bindings/go/integration_test.go](bindings/go/integration_test.go)
- [bindings/go/internal/native/abi.go](bindings/go/internal/native/abi.go)
- [bindings/go/internal/native/abi_check.go](bindings/go/internal/native/abi_check.go)
- [bindings/go/internal/native/embedded.go](bindings/go/internal/native/embedded.go)
- [bindings/go/internal/native/functions.go](bindings/go/internal/native/functions.go)
- [bindings/go/internal/native/loader.go](bindings/go/internal/native/loader.go)
- [bindings/go/internal/native/loader_test.go](bindings/go/internal/native/loader_test.go)
- [bindings/go/internal/native/models.go](bindings/go/internal/native/models.go)
- [bindings/go/internal/native/session.go](bindings/go/internal/native/session.go)
- [bindings/go/types.go](bindings/go/types.go)
- [bindings/js/native/abi.js](bindings/js/native/abi.js)
- [bindings/js/native/adapter.js](bindings/js/native/adapter.js)
- [bindings/js/native/models.js](bindings/js/native/models.js)
- [bindings/js/scripts/build-native.mjs](bindings/js/scripts/build-native.mjs)
- [crates/tui-test-ffi/README.md](crates/tui-test-ffi/README.md)

</details>



## Purpose and Scope

The Go bindings package (`github.com/microsoft/tui-test/bindings/go`) provides a native client library for controlling, inspecting, testing, and recording terminal applications directly from Go [bindings/go/README.md:1-3](). It executes the Rust engine in-process using `purego` without requiring an external CLI daemon or toolchain binaries [bindings/go/README.md:1-3](), [crates/tui-test-ffi/README.md:3-4](). This page documents package modularization (`client`, `engine`, `types`), the `purego` native loader, embedded library extraction, ABI version validation, and integration execution patterns.

---

## Package Structure and Architecture

The Go package is organized into a public API layer and a low-level FFI integration layer under `internal/native`:

* `client.go`: High-level user client exposing session management, input execution, and assertions.
* `engine.go`: Engine runtime wrappers managing lifecycle interactions.
* `types.go`: Public configuration options, state structures, styles, and error definitions.
* `internal/native/`: Contains the purego loader, embedded dynamic library asset management, ABI structure definitions [bindings/go/internal/native/abi.go:1-238](), and the generated function symbol table [bindings/go/internal/native/functions.go:1-128]().

```mermaid
graph TD
    subgraph "Go Client Space"
      GoApp["Application Code"] --> Client["tuitest.Client (client.go)"]
      Client --> Engine["tuitest.Engine (engine.go)"]
      Engine --> Types["tuitest.Types (types.go)"]
    end
    subgraph "Native FFI Boundary"
      Engine --> NativePkg["native Package (internal/native/session.go)"]
      NativePkg --> Loader["native.loadNativeEngine (internal/native/loader.go)"]
      Loader --> PureGo["ebitengine/purego"]
    end
    subgraph "Rust Core"
      PureGo --> LibFFI["libtui_test_ffi.so / .dylib / .dll"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [bindings/go/README.md:1-116](), [bindings/go/internal/native/loader.go:1-62](), [bindings/go/internal/native/session.go:1-53]() textSize*

---

## PureGo Native Loader and Embedded Extraction

The package loads the compiled Rust engine via `ebitengine/purego` without requiring cgo or a C compiler [bindings/go/README.md:14-15](). Compressed OS and architecture-specific library archives are embedded directly into the Go module binary [bindings/go/README.md:24-25]().

### Extraction and Caching
On first initialization, the loader extracts the appropriate native library binary for the running operating system and architecture into the user cache directory at `tui-test/native/<sha256>/` [bindings/go/README.md:29-30](). Subsequent executions verify and reuse the extracted file, keeping it loaded for the process lifetime [bindings/go/README.md:30-33]().

### Explicit Override via Environment
Users can bypass extraction entirely by specifying an absolute path to an existing precompiled native library via the `TUI_TEST_NATIVE_LIBRARY` environment variable [bindings/go/README.md:63-70]():

```sh
export TUI_TEST_NATIVE_LIBRARY=/absolute/path/to/libtui_test_ffi.so
```

If an override path is configured, the loader attempts to load it directly; an invalid path returns an error without falling back to the embedded bundle [bindings/go/README.md:73-74]().

### Loader Initialization Flow

```mermaid
sequenceDiagram
    participant User as "Session.NewSession"
    participant Loader as "native.loadNativeEngine"
    participant Path as "native.nativeLibraryPath"
    participant PureGo as "purego.RegisterFunc"
    participant FFI as "libtui_test_ffi"

    User->>Loader: "checkNativeVersion()"
    Loader->>Path: "Resolve bundled or TUI_TEST_NATIVE_LIBRARY"
    Path-->>Loader: "Library Path"
    Loader->>FFI: "openNativeLibrary(path)"
    FFI-->>Loader: "Library Handle"
    Note over Loader,FFI: "Iterate nativeRegistrations()"
    loop Register Symbols
        Loader->>FFI: "library.symbol(registration.symbol)"
        FFI-->>Loader: "Function Address"
        Loader->>PureGo: "purego.RegisterFunc(target, address)"
    end
    Loader->>FFI: "table.AbiVersion()"
    FFI-->>Loader: "abiVersion"
    Loader-->>User: "Initialization Complete"
```
*Sources: [bindings/go/internal/native/loader.go:18-48](), [bindings/go/internal/native/functions.go:66-128](), [bindings/go/internal/native/session.go:14-53]() textSize*

---

## ABI Version Checks and Generated Function Tables

To ensure compatibility between the Go binding code and the loaded Rust native library, an strict ABI version check is performed on startup [bindings/go/internal/native/loader.go:44-46](), [bindings/go/internal/native/session.go:45-53]().

### ABI Version Definition
The required ABI version is declared as a constant in `bindings/go/internal/native/abi.go` [bindings/go/internal/native/abi.go:9]():
```go
const abiVersion = 5
```
When `loadNativeFunctions` loads the library, it compares the version returned by `table.AbiVersion()` against `abiVersion` [bindings/go/internal/native/loader.go:44-46](). A mismatch returns an error indicating incompatibility [bindings/go/internal/native/loader.go:44-46]().

### Function Table Mapping
Low-level entrypoints are mapped through `nativeFunctionTable` in `bindings/go/internal/native/functions.go` [bindings/go/internal/native/functions.go:4-64](). The `nativeRegistrations` function links string symbols exported by `tui-test-ffi` (such as `"tui_open_ptr"`, `"tui_run_ptr"`, `"tui_result_free"`) to typed Go function signatures [bindings/go/internal/native/functions.go:66-128]():

```go
func nativeRegistrations(table *nativeFunctionTable) []nativeRegistration {
    return []nativeRegistration{
        {symbol: "tui_abi_version", target: &table.AbiVersion},
        {symbol: "tui_open_ptr", target: &table.Open},
        {symbol: "tui_run_ptr", target: &table.Run},
        {symbol: "tui_result_free", target: &table.ResultFree},
        // ... additional symbol registrations
    }
}
```
*Sources: [bindings/go/internal/native/functions.go:4-128](), [bindings/go/internal/native/abi.go:9]() textSize*

---

## Smoke Example and Integration Testing

The Go package includes a smoke example and a comprehensive suite of integration tests verifying sessions, process spawning, locator queries, styling, and native scrollback [bindings/go/README.md:121-125](), [bindings/go/integration_test.go:45-87]().

### Smoke Example Usage
The smoke test program initializes an ephemeral session, launches a process or shell, submits input, waits for output, and asserts correctness without requiring external daemons [bindings/go/README.md:121-125]() [bindings/go/README.md:79-116]():

```go
package main

import (
    "fmt"
    "log"

    "github.com/microsoft/tui-test/bindings/go"
)

func main() {
    terminal, err := tuitest.Ephemeral("example", tuitest.ClientOptions{})
    if err != nil {
        log.Fatal(err)
    }
    defer terminal.CloseQuiet()

    if _, err := terminal.Open(tuitest.OpenOptions{}); err != nil {
        log.Print(err)
        return
    }
    if err := terminal.Submit(tuitest.Ptr("echo hello")); err != nil {
        log.Print(err)
        return
    }
    if err := terminal.WaitCommand(tuitest.WaitOptions{}); err != nil {
        log.Print(err)
        return
    }
    output, err := terminal.GetOutput()
    if err != nil {
        log.Print(err)
        return
    }
    if output != nil {
        fmt.Print(*output)
    }
}
```
*Sources: [bindings/go/README.md:79-116]() textSize*

### Scrollback and Native Operation Validation
Integration tests such as `TestNativeScrollback` validate terminal history navigation, viewport offsets, and clamping boundaries directly against the native engine [bindings/go/integration_test.go:45-87]():

```go
func TestNativeScrollback(t *testing.T) {
    terminal := newTerminal(t, tuitest.ClientOptions{Backend: tuitest.Alacritty})
    requireNoError(t, terminal.Submit(tuitest.Ptr("history")))
    requireNoError(t, terminal.GetByText("history-99", tuitest.TextSelectorOptions{}).Expect(tuitest.LocatorExpectOptions{}))
    
    bottom, err := terminal.GetViewport()
    requireNoError(t, err)
    if bottom.Offset != 0 || bottom.History == 0 {
        t.Fatalf("unexpected bottom viewport: %+v", bottom)
    }
    requireNoError(t, terminal.Scroll(2))
    requireNoError(t, terminal.ScrollToTop())
    // ... assertions on viewport offset and history limits
}
```
*Sources: [bindings/go/integration_test.go:45-87]() textSize*

---

# Page: Rust Library API

# Rust Library API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/js/native/index.js](bindings/js/native/index.js)
- [crates/tui-test/src/api.rs](crates/tui-test/src/api.rs)
- [crates/tui-test/src/engine.rs](crates/tui-test/src/engine.rs)
- [references/rust.md](references/rust.md)

</details>



## Purpose and Scope

This page documents the direct usage of the `tui-test-rs` library (`crates/tui-test`) within Rust applications and test suites. Using the library directly in-process eliminates IPC overhead and daemon management, allowing developers to instantiate terminal sessions, drive operations through the `Engine` and `Operation` primitives, query terminal screens via the `Locator` system, and collect structured diagnostic artifacts upon test failures.

Sources: `references/rust.md:1-47`(), `crates/tui-test/src/api.rs:1-116`()

---

## Core Types and Session Management

The primary entry point for controlling a single terminal instance from Rust is `Session`, accompanied by `SessionRegistry` for managing multiple named terminal instances [references/rust.md:24-29](). Sessions are configured using `OpenOptions` or `RunOptions` [references/rust.md:33](), which encapsulate terminal backends, shell configurations, dimensions, environment variables, working directories, timeouts, and rendering styles [crates/tui-test/src/api.rs:78-139]().

```mermaid
graph TD
    UserCode["User Code"] -->|Calls| SessionNew["Session::new(\"example\")"]
    SessionNew -->|Initializes| SessionStruct["Session"]
    SessionStruct -->|Configures via| OpenOpts["OpenOptions"]
    OpenOpts -->|Spawns via| EngineRuntime["Engine::open()"]
    EngineRuntime -->|Manages| TermSession["TerminalSession"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Session initialization data flow from user code to the internal Engine runtime.*

Sources: `references/rust.md:11-33`(), `crates/tui-test/src/api.rs:78-116`()

---

## Engine and Operation Execution API

The underlying execution runtime is governed by `Engine`, which coordinates process lifecycle events, thread synchronization, recording states, and trace tracing [crates/tui-test/src/engine.rs:44-59](). Operations executed against a session map to specific `SpawnSpec` configurations and `OperationMetadata` tracking structures [crates/tui-test/src/engine.rs:100-193]().

```mermaid
graph TD
    OpRequest["Operation Request"] -->|Metadata| OpMeta["OperationMetadata"]
    OpMeta -->|Validates| EngineLock["Engine Mutex & RwLock"]
    EngineLock -->|Executes| PtyAction["Pty & Terminal Emulation"]
    PtyAction -->|Records| RecState["RecordingState"]
    PtyAction -->|Captures| FailObs["FailureObservation"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Operation execution path through `Engine` synchronization guards and diagnostics tracking.*

Sources: `crates/tui-test/src/engine.rs:44-210`(), `crates/tui-test/src/api.rs:78-139`()

---

## Locators and Query API

Interactions with terminal screen contents are mediated through the `Locator` API [references/rust.md:30](). Locators support selecting screen regions or text blocks via methods such as `get_by_text`, `get_by_style`, `any`, `unique`, `first`, `last`, `nth`, `locations`, `location`, `count`, `all`, `wait`, `wait_hidden`, `expect`, `click`, and `highlight` [references/rust.md:38](). Timeout variants include `wait_with_timeout`, `expect_with`, `click_with`, and `highlight_with_timeout` [references/rust.md:38]().

Sources: `references/rust.md:30-38`()

---

## Diagnostics and Error Handling

Failures during terminal operations or assertions return a structured `TuiTestError` [references/rust.md:44](). By integrating `ExecutionContext` with `FailureArtifactOptions`, test runners can automatically capture failure observations, render markdown/HTML/JSON reports, and write failure artifacts to disk without manual string parsing of terminal outputs [references/rust.md:35-44]().

Sources: `references/rust.md:35-44`(), `crates/tui-test/src/api.rs:1-116`()

---

# Page: Binding Test Suites

# Binding Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/go/internal/native/embedded_test.go](bindings/go/internal/native/embedded_test.go)
- [bindings/js/test/conformance.test.mjs](bindings/js/test/conformance.test.mjs)
- [bindings/js/test/integration.test.mjs](bindings/js/test/integration.test.mjs)
- [bindings/python/tests/test_conformance.py](bindings/python/tests/test_conformance.py)
- [bindings/python/tests/test_integration.py](bindings/python/tests/test_integration.py)
- [bindings/python/tests/test_testing.py](bindings/python/tests/test_testing.py)

</details>



The `tui-test` project maintains a rigorous, multi-layered testing strategy across its language bindings (JavaScript/TypeScript, Python, and Go) to ensure that client libraries remain fully synchronized with the native engine, CLI commands, and IPC protocol. These suites validate conformance, native loading mechanics, options plumbing, and real-world integration.

---

## 1. Conformance Test Suites

Conformance tests ensure that language SDKs provide complete coverage of the features exposed by the native binary. They dynamically compare the SDK surface area against the core engine's self-documentation schema.

### Implementation and Mechanism
Both the JavaScript and Python bindings execute the `tui-test agent-context` command [bindings/js/test/conformance.test.mjs:10-13]() [bindings/python/tests/test_conformance.py:67-68]() to retrieve a versioned JSON schema of all supported CLI commands, options, and exit codes.

1. **Command Mapping Validation**: Every entry in the schema's `commands` dictionary must have a corresponding method or module export in the SDK [bindings/js/test/conformance.test.mjs:68-80]() [bindings/python/tests/test_conformance.py:71-81]().
2. **Exclusion Handling**: Interactive or diagnostic-only commands (such as `monitor`, `daemon`, `usage`, `agent-context`, and `skill`) are explicitly filtered via an exclusion set [bindings/js/test/conformance.test.mjs:64]() [bindings/python/tests/test_conformance.py:53]().
3. **Exit Code Taxonomy Alignment**: Tests assert that SDK error classes (`ExpectationError`, `UsageError`, `NoSessionError`, `InternalError`) correctly map to stable numeric exit codes (1, 2, 3, 5 respectively) defined by the engine [bindings/js/test/conformance.test.mjs:90-95]() [bindings/python/tests/test_conformance.py:88-95]().

### Natural Language to Code Entity Space: Conformance Validation
This diagram shows how the natural language requirement for feature parity is enforced programmatically by comparing the CLI schema against SDK classes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ[""Every CLI command must be mapped in the SDK""]
    end

    subgraph "Code Entity Space"
        BIN[""tui-test binary""]
        SCHEMA[""agent-context JSON""]
        MAPPING[""MAPPING Object / Dict""]
        JS_SDK[""TuiTest Class (JS)""]
        PY_SDK[""TuiTest Class (Python)""]
    end

    REQ --> BIN
    BIN -- "execFileSync / subprocess.run" --> SCHEMA
    SCHEMA -- "Iterate commands" --> MAPPING
    MAPPING -- "assert.ok" --> JS_SDK
    MAPPING -- "self.assertIn" --> PY_SDK
```
Sources: [bindings/js/test/conformance.test.mjs:10-81](), [bindings/python/tests/test_conformance.py:64-81]()

---

## 2. Native Loading and Options Suites

The Go and Python binding test suites validate low-level adapter mechanics, such as dynamic library resolution, checksum verification, cache management, and default options plumbing.

### Go Native Library Extraction & Caching
The Go native loader tests (`bindings/go/internal/native/embedded_test.go`) validate cross-platform target resolution, tar/gzip extraction, and concurrent safety:
* **Target Resolution**: Validates `bundleTarget` maps OS/architecture/libc combinations (e.g., Linux, macOS, Windows) to correct binary distributions [bindings/go/internal/native/embedded_test.go:39-60]().
* **Cache Integrity**: `TestCacheLibraryReusesFileAndSeparatesVersions` and `TestCacheLibraryRejectsCorruptFile` verify that cached shared libraries are reused safely and that checksum mismatches trigger strict rejection [bindings/go/internal/native/embedded_test.go:91-130]().
* **Concurrency Safety**: `TestCacheLibraryConcurrentProcesses` exercises multiple parallel subprocesses extracting libraries into a shared cache directory without file corruption [bindings/go/internal/native/embedded_test.go:168-190]().

### Python Testing Helpers and Option Plumbing
The Python `test_testing.py` and `test_conformance.py` modules validate helper utilities, test context managers, and terminal option merging:
* **Snapshot Normalization**: `TerminalSnapshotTests` validates that `terminal_snapshot` correctly trims trailing whitespace per line and drops trailing blank lines while preserving interior blank lines [bindings/python/tests/test_testing.py:21-33]().
* **Session Lifecycle Safety**: `RegistryTests` and `SafetyNetTests` ensure that ephemeral terminals are tracked and reliably closed via `atexit` hooks [bindings/python/tests/test_testing.py:48-88]().
* **Defaults Merging**: `DefaultsTests` and `OptionPlumbingTests` verify that default terminal options (such as column counts, timeouts, and profiles) merge correctly with per-call arguments [bindings/python/tests/test_testing.py:126-188]().

### Natural Language to Code Entity Space: Native Library Verification
This diagram maps the specification of fallback and caching behavior to Go internal test functions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ[""Cached libraries must be verified and concurrency-safe""]
    end

    subgraph "Code Entity Space"
        TEST_FILE[""bindings/go/internal/native/embedded_test.go""]
        CACHE_FN[""cacheLibrary()""]
        TARGET_FN[""bundleTarget()""]
        TEST_CACHE[""TestCacheLibraryConcurrentProcesses()""]
    end

    REQ --> TEST_FILE
    TEST_FILE -- "selects OS/Arch" --> TARGET_FN
    TEST_FILE -- "extracts and verifies checksum" --> CACHE_FN
    TEST_FILE -- "spawns parallel processes" --> TEST_CACHE
```
Sources: [bindings/go/internal/native/embedded_test.go:39-190](), [bindings/python/tests/test_testing.py:21-188]()

---

## 3. End-to-End Integration Test Suites

Integration suites (`bindings/js/test/integration.test.mjs` and `bindings/python/tests/test_integration.py`) execute real-world scenarios by spawning live terminal sessions.

### Key Scenarios Validated
* **Echo Roundtrip**: Spawns a shell or process, submits text (e.g., `echo hello-sdk`), waits for command completion, verifies grid contents via `getByText().expect()`, and asserts cursor position, terminal size, and CWD [bindings/js/test/integration.test.mjs:50-81]() [bindings/python/tests/test_integration.py:64-75]().
* **Session Restart & Recovery**: Validates `restart()` semantics across sessions, ensuring named sessions retain properties and proper error typing (`NoSessionError`) when closed [bindings/js/test/integration.test.mjs:84-101]() [bindings/python/tests/test_integration.py:149-172]().
* **Invalid Spawn Options & Retries**: Verifies that invalid configuration (such as negative column bounds or invalid timeouts) rejects cleanly with `UsageError` without destroying existing active sessions [bindings/js/test/integration.test.mjs:103-124]() [bindings/python/tests/test_integration.py:77-103]().
* **Recording and Artifact Retention**: Tests automated asciicast generation, recording start/stop APIs, and failure artifact retention without requiring explicit tracing options [bindings/js/test/integration.test.mjs:166-173]() [bindings/python/tests/test_integration.py:105-172]().

### Data Flow: Integration Execution Pipeline
The following sequence diagram illustrates the control and data flow during an integration test run across the binding layer, native engine, and PTY.

```mermaid
sequenceDiagram
    participant Test as "Integration Test"
    participant SDK as "TuiTest (JS/Py)"
    participant Engine as "Native Engine / CLI"
    participant PTY as "PTY / Shell"

    Test->>SDK: su.submit("echo hello-sdk")
    SDK->>Engine: Send command payload
    Engine->>PTY: Write raw bytes to terminal
    PTY-->>Engine: Stream output back
    Engine->>Engine: Update EmuCell Grid
    Test->>SDK: su.getByText("hello-sdk").expect()
    SDK->>Engine: Query text locator match
    Engine-->>SDK: Return match success
    SDK-->>Test: Resolve promise / assertion pass
```
Sources: [bindings/js/test/integration.test.mjs:50-81](), [bindings/python/tests/test_integration.py:64-75]()

---

## 4. Running the Test Suites

All binding test suites depend on locating a compiled `tui-test` binary. The executable path is communicated to the test runner via environment variables.

### JavaScript
Run the Node.js native test runner from the JavaScript binding directory:
```bash
export TUI_TEST_BIN=../../target/debug/tui-test
npm test
```
Sources: [bindings/js/test/conformance.test.mjs:8-13](), [bindings/js/test/integration.test.mjs:50-82]()

### Python
Run the Python test suite via `unittest`:
```bash
export TUI_TEST_BIN=../../target/debug/tui-test
python3 -m unittest discover bindings/python/tests
```
Sources: [bindings/python/tests/test_conformance.py:9-10](), [bindings/python/tests/test_integration.py:60-75]()

### Go
Run the Go native and unit test suites:
```bash
go test ./bindings/go/...
```
Sources: [bindings/go/internal/native/embedded_test.go:39-190]()

---

# Page: Trace Viewer

# Trace Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test/src/diagnostics/html.rs](crates/tui-test/src/diagnostics/html.rs)
- [trace-viewer/package-lock.json](trace-viewer/package-lock.json)
- [trace-viewer/package.json](trace-viewer/package.json)
- [trace-viewer/playwright.config.mjs](trace-viewer/playwright.config.mjs)
- [trace-viewer/test/viewer.spec.mjs](trace-viewer/test/viewer.spec.mjs)

</details>



The Trace Viewer is a Svelte-5-based web application housed in the `trace-viewer` directory. Its purpose is to deserialize and render diagnostic trace artifacts (`trace.html` and `trace.json`) generated by the Rust diagnostic engine [crates/tui-test/src/diagnostics/html.rs:19-110](). It provides an interactive debugging interface featuring timeline scrubbing, terminal grid visualization, cell-level mismatch inspection, and action filtering.

As a parent page, this document provides a high-level overview of the Trace Viewer's architecture, build workflow, and verification pipeline. For detailed technical specifications, refer to the child pages.

```mermaid
graph TD
    subgraph "Rust Core Engine"
        A[html.rs] -->| "Serializes Timeline/FrameCell" | B(trace.json / trace.html)
    end
    subgraph "Trace Viewer Application"
        B -->| "Parsed by Model" | C[App.svelte]
        C -->| "Renders Components" | D[components/]
    end
    subgraph "Testing & Verification"
        E[viewer.spec.mjs] -->| "Drives Playwright" | C
    end

    classDef default stroke:#000,fill:none;
```
Sources: `crates/tui-test/src/diagnostics/html.rs:19-110`, `trace-viewer/package.json:1-23`, `trace-viewer/test/viewer.spec.mjs:1-33`

---

## 7.1. Viewer Architecture and Components

The viewer's front-end logic is written in Svelte 5 and TypeScript, structured around modular state management, data models, and a shared report data contract. The Rust core diagnostics writer constructs a structured `Timeline` payload containing geometry, frame metadata, and delta-encoded cell grids (`FrameCell`), which is embedded directly into self-contained HTML reports [crates/tui-test/src/diagnostics/html.rs:19-71]().

Inside `trace-viewer/src`, the application bootstraps through `App.svelte`, orchestrating child components that represent timeline controls, inspection tabs, and terminal displays. 

For complete details on the component hierarchy, state modules, schema validation, and the JSON/HTML report data contract, see [Viewer Architecture and Components](#7.1).

Sources: `crates/tui-test/src/diagnostics/html.rs:19-110`, `trace-viewer/package.json:1-23`

---

## 7.2. Viewer Build and Tests

The viewer is packaged using `esbuild` [trace-viewer/package.json:14](), with npm scripts defining the build, type-checking, and test workflows [trace-viewer/package.json:5-12](). End-to-end correctness is verified via Playwright tests located in `trace-viewer/test/viewer.spec.mjs`, configured through `trace-viewer/playwright.config.mjs` to execute headless Chromium runs under offline conditions [trace-viewer/playwright.config.mjs:1-17]().

The test suite validates portable single-file execution (ensuring HTML artifacts operate correctly when moved or stripped of external resource dependencies), failure explanation rendering, action timeline filtering, and checkpoint accuracy [trace-viewer/test/viewer.spec.mjs:48-133]().

For detailed instructions on running the esbuild bundler, configuring Playwright, writing end-to-end tests, and enforcing bundle validation in CI, see [Viewer Build and Tests](#7.2).

Sources: `trace-viewer/package.json:1-23`, `trace-viewer/test/viewer.spec.mjs:48-133`, `trace-viewer/playwright.config.mjs:1-17`

---

# Page: Viewer Architecture and Components

# Viewer Architecture and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test/src/diagnostics.rs](crates/tui-test/src/diagnostics.rs)
- [crates/tui-test/src/diagnostics/expectation.rs](crates/tui-test/src/diagnostics/expectation.rs)
- [crates/tui-test/src/diagnostics/input.rs](crates/tui-test/src/diagnostics/input.rs)
- [crates/tui-test/src/diagnostics/strings.rs](crates/tui-test/src/diagnostics/strings.rs)
- [crates/tui-test/src/terminal/locator/trace.rs](crates/tui-test/src/terminal/locator/trace.rs)
- [crates/tui-test/tests/diagnostic_failures.rs](crates/tui-test/tests/diagnostic_failures.rs)
- [trace-viewer/package-lock.json](trace-viewer/package-lock.json)
- [trace-viewer/package.json](trace-viewer/package.json)
- [trace-viewer/playwright.config.mjs](trace-viewer/playwright.config.mjs)
- [trace-viewer/test/viewer.spec.mjs](trace-viewer/test/viewer.spec.mjs)

</details>



This page documents the architecture, directory structure, module design, and shared report data contract of the Svelte-based trace viewer (`trace-viewer`) used to inspect diagnostic failure artifacts, timelines, and screen recordings produced by the `tui-test` diagnostic engine.

---

## 1. Purpose and Scope

The trace viewer is a zero-dependency (at runtime) single-page application built with Svelte [trace-viewer/package.json:13-15]() and bundled via esbuild [trace-viewer/package.json:14](). It consumes self-contained HTML/JSON trace reports [trace-viewer/test/viewer.spec.mjs:17]() generated by the Rust diagnostic writer (`crates/tui-test/src/diagnostics.rs`) [crates/tui-test/src/diagnostics.rs:1-213]() and provides an interactive UI for stepping through test timelines, examining terminal cell mismatches, analyzing locator evaluation stages, and inspecting input arguments.

Sources: [trace-viewer/package.json:1-23](), [trace-viewer/test/viewer.spec.mjs:1-27](), [crates/tui-test/src/diagnostics.rs:1-45]()

---

## 2. Report Data Contract Shared with Rust Diagnostics Writer

The trace viewer relies on a stable JSON data contract serialized by the Rust diagnostics engine (`crates/tui-test/src/diagnostics.rs`) and embedded into the diagnostic HTML report. This schema governs how failure observations, operation history, terminal frames, and locator diagnostics are communicated across the FFI/CLI boundary.

```mermaid
graph TD
    subcode["Rust Diagnostics Engine"]
    RustEngine["tui-test/src/diagnostics.rs"] -->|Serializes| ReportSchema["FailureReport Schema"]
    ReportSchema -->|Embedded JSON| HTMLArtifact["trace.html / trace.json"]
    HTMLArtifact -->|Parsed by| SvelteViewer["trace-viewer/src (App.svelte)"]
    SvelteViewer -->|Renders| UIComponents["Timeline, Terminal, Cell Inspector"]
```
*Figure 1: Report Data Contract and Data Flow Bridge from Rust Diagnostics to the Svelte Viewer.*

Sources: [crates/tui-test/src/diagnostics.rs:1-213](), [trace-viewer/test/viewer.spec.mjs:16-23]()

The shared schema includes:
* **`FailureReport`**: Contains the root failure reason (`FailureReason`), operation diagnostics (`OperationDiagnostics`), locator failure context (`LocatorFailureDiagnostics`), and cell mismatches (`CellMismatch`) [crates/tui-test/src/diagnostics.rs:53-159]().
* **`InputDetails` & `InputArguments`**: Captures input data (`Write`, `Submit`, `Key`, `MouseClick`, etc.) and PTY acceptance stats [crates/tui-test/src/diagnostics/input.rs:7-72]().
* **`OperationExpectation`**: Encapsulates expected vs actual comparison data [crates/tui-test/src/diagnostics/expectation.rs:17-31]().

Sources: [crates/tui-test/src/diagnostics.rs:53-185](), [crates/tui-test/src/diagnostics/input.rs:7-72](), [crates/tui-test/src/diagnostics/expectation.rs:17-31]()

---

## 3. Viewer Architecture (`trace-viewer/src`)

The source directory `trace-viewer/src` is organized into modular subsystems handling state management, data validation schema, UI formatting, external resource loading, and root Svelte components.

```mermaid
graph LR
    subcode["trace-viewer/src Module Architecture"]
    App["App.svelte"] --> State["state.ts"]
    State --> Model["model.ts"]
    Model --> Schema["schema.ts"]
    App --> Components["components/"]
    Components --> Format["format.ts"]
    Components --> Resources["resources.ts"]
```
*Figure 2: Component-to-Module Relationships within `trace-viewer/src`.*

Sources: [trace-viewer/package.json:1-23](), [trace-viewer/test/viewer.spec.mjs:1-33]()

---

## 4. Root Application Entry (`App.svelte`) and Components Directory

The main entry point `App.svelte` coordinates report loading, URL hash routing, timeline frame navigation, and pane switching (such as switching between failure details, cell mismatches, and call properties) [trace-viewer/test/viewer.spec.mjs:16-86]().

Key sub-components housed in the components directory handle specific inspection facets:
* **Timeline and Action Points**: Renders chronological operation points [trace-viewer/test/viewer.spec.mjs:77](), filtering actions by expression or assertion status [trace-viewer/test/viewer.spec.mjs:102-119]().
* **Terminal Grid & Viewport**: Renders terminal cell contents, handles mouse coordinate scaling across resized frames, and highlights mismatch coordinates [trace-viewer/test/viewer.spec.mjs:35-46]().
* **Expectation Banners**: Displays pass/fail outcome banners and decisive locator evaluation paths [trace-viewer/test/viewer.spec.mjs:63-80]().

Sources: [trace-viewer/test/viewer.spec.mjs:1-133]()

---

## 5. Model, State, Schema, Format, and Resources Modules

The core logic supporting `App.svelte` is decoupled into dedicated TypeScript modules:

* **`schema.ts`**: Implements TypeScript interfaces matching the Rust `FailureReport` and timeline data contract, ensuring strict adherence to version `FAILURE_SCHEMA_VERSION` (`1`) [crates/tui-test/src/diagnostics.rs:32]().
* **`model.ts`**: Provides domain logic for processing timelines, resolving checkpoint eviction states, and filtering operation lists.
* **`state.ts`**: Manages reactive UI state, active frame indices, filter criteria, and playback timers.
* **`format.ts`**: Handles text formatting, hex encoding for byte sequences (e.g. input buffer validation) [trace-viewer/test/viewer.spec.mjs:131](), and duration/timestamp representations.
* **`resources.ts`**: Manages embedded asset loading, ensuring self-contained HTML reports remain functional even when moved or viewed offline without external network dependencies [trace-viewer/test/viewer.spec.mjs:48-61]().

Sources: [trace-viewer/test/viewer.spec.mjs:48-133](), [crates/tui-test/src/diagnostics.rs:32-45]()

---

# Page: Viewer Build and Tests

# Viewer Build and Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [trace-viewer/package-lock.json](trace-viewer/package-lock.json)
- [trace-viewer/package.json](trace-viewer/package.json)
- [trace-viewer/playwright.config.mjs](trace-viewer/playwright.config.mjs)
- [trace-viewer/test/viewer.spec.mjs](trace-viewer/test/viewer.spec.mjs)

</details>



## Purpose and Scope

This page documents the build pipeline, configuration, end-to-end testing infrastructure, and CI integration for the Svelte-based trace viewer located in `trace-viewer/`. The trace viewer compiles into a standalone, portable HTML artifact containing embedded assets, models, and UI components used to inspect `tui-test` trace recordings and diagnostic reports.

---

## 1. NPM Build and Asset Bundling

The trace viewer project is managed as an independent npm package (`tui-test-trace-viewer`) with dependencies anchored around Svelte 5 (`5.57.0`), TypeScript (`5.9.3`), and Esbuild (`0.28.2`) [trace-viewer/package.json:1-23](). 

The build lifecycle and script definitions inside `trace-viewer/package.json` govern compilation, type checking, unit testing, and full integration testing:

* `npm run build`: Executes `node build.mjs` to bundle the application into a standalone HTML artifact.
* `npm run check`: Executes type checking via `svelte-check` followed by build verification (`node build.mjs --check`) [trace-viewer/package.json:7]().
* `npm run typecheck`: Runs `svelte-check` against `tsconfig.json` with strict warning flags enabled [trace-viewer/package.json:8]().
* `npm run dev`: Starts a live-reloading development server via `node build.mjs --watch` [trace-viewer/package.json:9]().
* `npm run test:unit`: Executes isolated unit tests over models using Node.js built-in test runner (`node --test test/model.test.mjs`) [trace-viewer/package.json:10]().
* `npm run test`: Executes the complete validation pipeline including type checks, unit tests, and Playwright end-to-end tests [trace-viewer/package.json:11]().

```mermaid
title "TraceViewerBuildPipeline"
graph TD
  A["package.json"] -->|npm run check| B["svelte-check"]
  A -->|npm run build| C["build.mjs"]
  C -->|Bundles via esbuild| D["Standalone HTML Artifact"]
  D -->|npm run test| E["Playwright viewer.spec.mjs"]
```
*Sources: [trace-viewer/package.json:1-23]()*

---

## 2. Playwright Configuration

End-to-end testing for the trace viewer is driven by Playwright and configured via `trace-viewer/playwright.config.mjs` [trace-viewer/playwright.config.mjs:1-17](). The runner targets chromium and establishes a standardized browser viewport and offline execution profile.

Key configuration parameters defined in `trace-viewer/playwright.config.mjs`:
* `testDir`: Set to `./test` to discover test specifications [trace-viewer/playwright.config.mjs:4]().
* `testMatch`: Matches all files ending with `**/*.spec.mjs` [trace-viewer/playwright.config.mjs:5]().
* `fullyParallel`: Enabled (`true`) to execute tests concurrently [trace-viewer/playwright.config.mjs:6]().
* `workers`: Fixed to `2` concurrent workers to prevent resource contention during DOM rendering tests [trace-viewer/playwright.config.mjs:7]().
* `forbidOnly`: Automatically enabled if `process.env.CI` is present [trace-viewer/playwright.config.mjs:8]().
* `use`: Configures browser execution rules [trace-viewer/playwright.config.mjs:10-16]():
  * `browserName`: `"chromium"` [trace-viewer/playwright.config.mjs:11]()
  * `viewport`: `{ width: 1280, height: 900 }` [trace-viewer/playwright.config.mjs:12]()
  * `colorScheme`: `"dark"` [trace-viewer/playwright.config.mjs:13]()
  * `offline`: `true` (ensures tests run entirely disconnected from external networks) [trace-viewer/playwright.config.mjs:14]()
  * `trace`: `"retain-on-failure"` [trace-viewer/playwright.config.mjs:15]()

```mermaid
title "PlaywrightConfigurationFlow"
graph TD
  A["playwright.config.mjs"] -->|Defines| B["Chromium Browser Context"]
  B -->|Sets Viewport| C["1280x900 Dark Mode"]
  B -->|Enforces| D["Offline Mode: true"]
  A -->|Discovers| E["test/viewer.spec.mjs"]
```
*Sources: [trace-viewer/playwright.config.mjs:1-17]()*

---

## 3. End-to-End Tests (`viewer.spec.mjs`)

The end-to-end test suite (`trace-viewer/test/viewer.spec.mjs`) validates runtime interactivity, fixture loading, error boundaries, and state filters [trace-viewer/test/viewer.spec.mjs:1-133]().

### Test Setup and Fixture Extension

The test suite extends the base Playwright test object to inject an `openReport` fixture [trace-viewer/test/viewer.spec.mjs:8-27](). This fixture listens for unhandled page errors and network requests, guaranteeing that the viewer operates entirely standalone without external asset fetching (`file:`, `data:`, or `blob:` protocols only) [trace-viewer/test/viewer.spec.mjs:10-26]().

```mermaid
title "OpenReportFixtureExecution"
graph TD
  A["openReport Fixture"] -->|Intercepts| B["page.on pageerror"]
  A -->|Intercepts| C["page.on request"]
  A -->|Writes Report| D["writeReport testInfo.outputPath"]
  D -->|Navigates| E["pathToFileURL file href"]
  E -->|Validates| F["Expected DOM Elements Visible"]
```
*Sources: [trace-viewer/test/viewer.spec.mjs:8-27]()*

### Core Test Scenarios

1. **Standalone Portability**: Validates that the generated HTML report functions correctly even after its original directory is deleted and relocated to a path containing spaces (`the HTML still works alone after its original directory is removed`) [trace-viewer/test/viewer.spec.mjs:48-61](). It asserts zero external script/link dependencies (`script[src], link[href], iframe, object`) [trace-viewer/test/viewer.spec.mjs:58]().
2. **Locator Stage Mismatches**: Asserts that failure explanations and cell highlight mechanics resolve correctly against the decisive locator stage without polluting passing checkpoints (`failure explanation and highlights use only the decisive locator stage`) [trace-viewer/test/viewer.spec.mjs:63-73]().
3. **Checkpoint Isolation**: Ensures that passing actions sharing a failure frame do not inherit mismatch annotations (`passing actions sharing a failure frame do not inherit mismatches`) [trace-viewer/test/viewer.spec.mjs:75-86]().
4. **Evidence Limit Eviction**: Verifies that evicted completion checkpoints do not substitute retained frames when evidence limits are breached (`evicted completion checkpoints never substitute a retained frame`) [trace-viewer/test/viewer.spec.mjs:88-100]().
5. **Action Filtering and Navigation**: Tests that filter inputs query locators and input text effectively to control point-to-point step navigation (`filters search locator and input text and drive action navigation`) [trace-viewer/test/viewer.spec.mjs:102-120]().
6. **Repeated Checkpoints & Input Precision**: Confirms that repeated checkpoints remain distinct actions and that captured input byte sequences render accurately (`repeated checkpoints remain separate actions and input bytes remain exact`) [trace-viewer/test/viewer.spec.mjs:121-132]().

*Sources: [trace-viewer/test/viewer.spec.mjs:1-133]()*

---

## 4. Validation in CI and Release

The trace viewer bundle and its tests are integrated into continuous integration pipelines to guarantee correctness before publishing or merging.

* **CI Checks**: In `.github/workflows/ci.yml`, Node.js setup steps install script dependencies via `npm ci --prefix .github/scripts --ignore-scripts` [.github/workflows/ci.yml:62](). Workspace validation runs typechecks and bundle integrity tests.
* **Release Verification**: The release workflow (`.github/workflows/release.yml`) verifies version consistency across package descriptors and executes publishing dry-runs [.github/workflows/release.yml:39-71]().

*Sources: [.github/workflows/ci.yml:1-162](), [.github/workflows/release.yml:1-71]()*

---

# Page: Agent Integration

# Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [bindings/js/README.md](bindings/js/README.md)
- [bindings/python/README.md](bindings/python/README.md)
- [crates/tui-test-cli/src/agent_context.rs](crates/tui-test-cli/src/agent_context.rs)
- [crates/tui-test-cli/src/ansi.rs](crates/tui-test-cli/src/ansi.rs)
- [crates/tui-test-cli/src/console_input.rs](crates/tui-test-cli/src/console_input.rs)
- [crates/tui-test-cli/src/monitor.rs](crates/tui-test-cli/src/monitor.rs)

</details>



`tui-test` is designed as an "AI-native" toolset, providing structured programmatic and CLI interfaces that allow LLM-based agents to discover capabilities, understand the command surface without manual documentation parsing, and handle errors via a stable, machine-readable exit-code taxonomy.

For deep technical details, see the child pages:
- For the JSON schema, versioning, and self-documentation tools, see [Agent Context and Self-Documentation](#8.1).
- For the full mapping of error kinds and exit codes across CLI, FFI, and language bindings, see [Error and Exit Code Taxonomy](#8.2).

### Agent Discovery and Self-Documentation

The CLI provides dedicated commands to bridge the gap between natural language instructions and the technical command space. These commands allow an agent to self-correct and explore the available capabilities dynamically:

*   **`agent-context`**: Prints a versioned JSON schema of the entire CLI surface, derived directly from the underlying command model to prevent drift [crates/tui-test-cli/src/agent_context.rs:1-34]().
*   **`usage`**: Provides a high-level cheatsheet of common patterns and command invocation styles.
*   **`skill`**: Outputs a long-form workflow guide based on `SKILL.md` that explains terminal sessions, PTY interaction, and locator assertions [SKILL.md:1-19]().

For details on the JSON schema and how to use these commands, see [Agent Context and Self-Documentation](#8.1).

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_INTENT[""Check if the server started""]
        NL_HELP[""How do I send a Ctrl+C?""]
    end

    subgraph "Code Entity Space (tui-test CLI)"
        direction LR
        CMD_CONTEXT["agent_context::render"]
        CMD_SKILL["SKILL.md"]
        CMD_EXPECT["expect"]
        CMD_PRESS["press"]
    end

    NL_INTENT -->|"Agent decides to use"| CMD_EXPECT
    NL_HELP -->|"Agent queries"| CMD_CONTEXT
    NL_HELP -->|"Agent reads"| CMD_SKILL
    CMD_CONTEXT -.->|"Describes"| CMD_PRESS
    CMD_SKILL -.->|"Explains"| CMD_EXPECT
```
Sources: [crates/tui-test-cli/src/agent_context.rs:1-34](), [SKILL.md:1-118]()

### Skill Quick-Start

To enable an agent to use `tui-test` effectively within a repository, the workflow guide can be projected into standard agent directories:

```sh
# Install the workflow guide for the agent to reference
mkdir -p .agents/skills/tui-test && tui-test skill > .agents/skills/tui-test/SKILL.md
```
Sources: [SKILL.md:1-20]()

### Stable Exit-Code Taxonomy

Unlike standard CLIs that often return generic error codes, `tui-test` implements a stable exit-code taxonomy. This allows agents to immediately distinguish between a logical assertion failure and a transport or usage error.

| Code | Meaning | Implementation Reference |
| :--- | :--- | :--- |
| `0` | Success | `Response::Ok` [crates/tui-test-cli/src/agent_context.rs:36-45]() |
| `1` | Assertion or wait condition not met | `Response::Failure` [crates/tui-test-cli/src/agent_context.rs:36-45]() |
| `2` | Usage / invalid argument | Argument parsing / validation [crates/tui-test-cli/src/agent_context.rs:36-45]() |
| `3` | No active session | Session missing / uninitialized [crates/tui-test-cli/src/agent_context.rs:36-45]() |
| `4` | Daemon or IPC error | Transport / socket failure [crates/tui-test-cli/src/agent_context.rs:36-45]() |
| `5` | Internal error | Panic or unexpected state [crates/tui-test-cli/src/agent_context.rs:36-45]() |

For a complete breakdown of error categories across bindings and FFI, see [Error and Exit Code Taxonomy](#8.2).

**Error Handling Flow**
```mermaid
graph TD
    CLI["Cli::command()"] --> REQ["build_request()"]
    REQ -->|"Invalid Args"| E2["Exit 2 (Usage)"]
    REQ --> SEND["ipc::send()"]
    SEND -->|"Socket Error"| E4["Exit 4 (IPC)"]
    SEND --> RESP["print_response()"]
    RESP -->|"Response::Ok"| E0["Exit 0 (Success)"]
    RESP -->|"Response::Failure"| E1["Exit 1 (Assertion)"]
```
Sources: [crates/tui-test-cli/src/agent_context.rs:36-45]()

## Child Pages
- [Agent Context and Self-Documentation](#8.1) — Document the agent-context command output, versioned JSON schema, usage output, skill --add workflow, and the recipes reference.
- [Error and Exit Code Taxonomy](#8.2) — Document the error kinds (Assertion/Usage/NoSession/Internal) and their mapping to exit codes 1/2/3/5 across CLI, FFI and all language bindings.

---

# Page: Agent Context and Self-Documentation

# Agent Context and Self-Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [bindings/js/README.md](bindings/js/README.md)
- [bindings/python/README.md](bindings/python/README.md)
- [crates/tui-test-cli/src/agent_context.rs](crates/tui-test-cli/src/agent_context.rs)
- [crates/tui-test-cli/src/ansi.rs](crates/tui-test-cli/src/ansi.rs)
- [crates/tui-test-cli/src/console_input.rs](crates/tui-test-cli/src/console_input.rs)
- [crates/tui-test-cli/src/monitor.rs](crates/tui-test-cli/src/monitor.rs)
- [references/recipes.md](references/recipes.md)
- [static/trace-viewer.png](static/trace-viewer.png)

</details>



## Overview and Scope

`tui-test` is designed as an "AI-native" CLI and testing engine, providing structured metadata and documentation directly to Large Language Models (LLMs) and autonomous agents. This eliminates the need for agents to rely on brittle scraping of help text or outdated training data. Instead, the tool provides a versioned JSON schema of its entire command surface, a concise usage cheatsheet, workflow guides via `SKILL.md`, and a reference set of recipes, ensuring the agent always has an accurate view of the current binary's capabilities and operational best practices.

Sources: `[crates/tui-test-cli/src/agent_context.rs:1-34](), [SKILL.md:1-24]()`

---

## Self-Documentation Commands

The system provides primary entry points for an agent or developer to discover how to use the tool:

| Command | Output Format | Purpose |
| :--- | :--- | :--- |
| `agent-context` | JSON | Machine-readable schema of every command, flag, enum, and exit code. |
| `usage` | Plain Text | A concise, one-screen cheatsheet for quick reference. |
| `skill` | Markdown | The full workflow guide (`SKILL.md`) containing best practices and examples. |

Sources: `[crates/tui-test-cli/src/agent_context.rs:1-34](), [SKILL.md:16-24]()`

---

## Agent Context JSON Schema

The `agent-context` command generates a comprehensive JSON document derived directly from the `clap` command model in the Rust source code. This ensures that the documentation is always in sync with the implementation.

### Implementation Details

The context generation logic is implemented in `crates/tui-test-cli/src/agent_context.rs`. It reflects the `Cli` struct defined in the crate's command-line interface module.

**Data Flow: Code to JSON**
1. The `Cli::command()` factory is invoked to retrieve the `clap::Command` definition `[crates/tui-test-cli/src/agent_context.rs:14-14]()`.
2. Global flags (e.g., `--session`, `--json`) are extracted using `is_global_set()` `[crates/tui-test-cli/src/agent_context.rs:17-21]()`.
3. The command hierarchy is recursively traversed via `commands_json` to build a map of subcommands `[crates/tui-test-cli/src/agent_context.rs:48-57]()`.
4. Argument metadata (types, defaults, enums) is serialized via `arg_json` `[crates/tui-test-cli/src/agent_context.rs:80-139]()`.

### Schema Structure

The output follows a versioned format (`schema_version: "1"`) `[crates/tui-test-cli/src/agent_context.rs:10-10]()`.

```json
{
  "schema_version": "1",
  "name": "tui-test",
  "version": "0.1.0",
  "about": "Control, inspect, test, and record real terminal apps...",
  "exit_codes": {
    "0": "success",
    "1": "assertion or wait condition not met",
    "2": "usage / invalid argument",
    "3": "no active session (run `open` or `run` first)",
    "4": "daemon or IPC error",
    "5": "internal error"
  },
  "global_flags": [...],
  "commands": {
    "open": {
      "about": "Spawn a shell session",
      "args": [...]
    },
    "expect": {
      "subcommands": {
        "text": { ... }
      }
    }
  }
}
```

### Argument Type Mapping

The generator maps internal Rust types to a simplified set for agents:
*   **`bool`**: Flags using `ArgAction::SetTrue` `[crates/tui-test-cli/src/agent_context.rs:82-82]()`.
*   **`enum`**: Arguments with a defined list of possible values (e.g., signal types like `INT`, `TERM`) `[crates/tui-test-cli/src/agent_context.rs:92-93]()`.
*   **`value`**: Positional arguments `[crates/tui-test-cli/src/agent_context.rs:94-95]()`.
*   **`string`**: Standard named options `[crates/tui-test-cli/src/agent_context.rs:97-97]()`.

Sources: `[crates/tui-test-cli/src/agent_context.rs:1-178]()`

---

## Skill Workflow and Injection (`SKILL.md`)

The `SKILL.md` file is a specialized workflow guide intended to be injected into an agent's skill directory. This allows agents (such as GitHub Copilot or Claude) to understand high-level workflows, such as driving a TUI, writing test assertions, handling session persistence, and interpreting failure diagnostics.

### Injection Workflows

To provide `tui-test` capabilities to an agent workspace, the output of `tui-test skill` or the repository's `SKILL.md` can be placed into the agent's skill path:

```sh
# For GitHub Copilot / Codex
mkdir -p .agents/skills/tui-test && tui-test skill > .agents/skills/tui-test/SKILL.md

# For Claude
mkdir -p .claude/skills/tui-test && tui-test skill > .claude/skills/tui-test/SKILL.md
```

Sources: `[SKILL.md:1-118]()`

---

## Recipes Reference (`references/recipes.md`)

The recipes document (`references/recipes.md`) provides ready-to-use patterns for common terminal testing operations across CLI, Python, and JavaScript bindings:

*   **Run a command:** Open a session, submit a command, wait for completion, and check exit status `[references/recipes.md:5-12]()`.
*   **Drive an app:** Spawn an application, wait for ready text, click elements, and assert completion `[references/recipes.md:14-21]()`.
*   **Match relative text:** Use directional anchors (`--after-text`, `direction="after"`) to locate elements relative to stable markers `[references/recipes.md:23-46]()`.
*   **Wait for loading:** Wait for loading indicators to appear and disappear before asserting target state `[references/recipes.md:47-55]()`.
*   **Click with modifiers:** Perform mouse clicks with modifier keys (`ctrl`, `alt`, `shift`) and custom button selection `[references/recipes.md:56-69]()`.
*   **Wait for clipboard:** Assert or wait for clipboard updates matching text or regex patterns `[references/recipes.md:70-79]()`.
*   **Keep failure artifacts:** Configure failure preservation directories, HTML/Markdown reports, and recording sidecars `[references/recipes.md:80-110]()`.

Sources: `[references/recipes.md:1-110]()`

---

## System Mapping Diagrams

### Diagram 1: Discovery Data Flow
This diagram illustrates how the `Cli` definition in the Rust source code is transformed into various documentation and schema formats for AI agents.

```mermaid
graph TD
    subgraph "Code Entity Space"
        CLI_DEF["Cli::command() (clap::Command)"]
        AC_MOD["crates/tui-test-cli/src/agent_context.rs"]
        SKILL_FILE["SKILL.md"]
        RECIPES_FILE["references/recipes.md"]
    end

    subgraph "Natural Language Space"
        AGENT_JSON["agent-context (JSON)"]
        USAGE_TEXT["usage (Cheatsheet)"]
        SKILL_MD["skill (Workflow Guide)"]
        RECIPES_REF["Recipes Reference"]
    end

    CLI_DEF -->|Reflected by| AC_MOD
    AC_MOD -->|render()| AGENT_JSON
    CLI_DEF -->|Short Help| USAGE_TEXT
    SKILL_FILE -->|Stdout| SKILL_MD
    RECIPES_FILE -->|Content| RECIPES_REF

    AGENT_JSON -.->|Informs| AgentLogic["AI Agent / LLM"]
    SKILL_MD -.->|Context for| AgentLogic
    RECIPES_REF -.->|Patterns for| AgentLogic
```
Sources: `[crates/tui-test-cli/src/agent_context.rs:13-34](), [SKILL.md:1-118](), [references/recipes.md:1-110]()`

### Diagram 2: Agent Interaction Lifecycle
This diagram shows how an agent uses self-documentation interfaces to discover commands and execute test scenarios against the daemon.

```mermaid
sequenceDiagram
    participant Agent as AI Agent
    participant CLI as tui-test CLI
    participant Daemon as tui-test Daemon (daemon.rs)

    Note over Agent: Phase 1: Discovery
    Agent->>CLI: tui-test agent-context
    CLI-->>Agent: Returns SCHEMA_VERSION 1 JSON
    Agent->>CLI: tui-test skill
    CLI-->>Agent: Returns SKILL.md content

    Note over Agent: Phase 2: Execution
    Agent->>CLI: tui-test open --session "research"
    CLI->>Daemon: RequestKind::Open
    Daemon-->>CLI: ResponseKind::Ok
    CLI-->>Agent: Exit Code 0

    Note over Agent: Phase 3: Validation
    Agent->>CLI: tui-test expect text "Results"
    CLI->>Daemon: RequestKind::GetText
    Daemon-->>CLI: ResponseKind::Text(...)
    CLI-->>Agent: Exit Code 1 (Failure) or 0 (Success)
```
Sources: `[SKILL.md:1-118](), [crates/tui-test-cli/src/agent_context.rs:1-178]()`

---

## Usage Cheatsheet

The `usage` command provides a condensed summary of command categories for quick reference:

| Category | Key Commands |
| :--- | :--- |
| **Lifecycle** | `open`, `run`, `close`, `sessions`, `daemon status` |
| **Input** | `type`, `submit`, `press`, `keys`, `mouse click` |
| **Inspection** | `state`, `text`, `screenshot`, `cells`, `get` |
| **Wait** | `wait text`, `wait idle`, `wait command`, `wait exit` |
| **Assertion** | `expect text`, `expect exit-code`, `expect output`, `expect snapshot` |

Sources: `[SKILL.md:1-118](), [crates/tui-test-cli/src/agent_context.rs:1-178]()`

---

# Page: Error and Exit Code Taxonomy

# Error and Exit Code Taxonomy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/js/src/errors.ts](bindings/js/src/errors.ts)
- [bindings/python/src/tui_test/diagnostics.py](bindings/python/src/tui_test/diagnostics.py)
- [bindings/python/src/tui_test/errors.py](bindings/python/src/tui_test/errors.py)
- [crates/tui-test/src/api.rs](crates/tui-test/src/api.rs)
- [crates/tui-test/src/engine.rs](crates/tui-test/src/engine.rs)

</details>



## Purpose and Scope

This page documents the stable error kinds and exit code taxonomy used across the `tui-test` ecosystem. The engine standardizes failure reporting into four distinct error kinds (`assertion`, `usage`, `no_session`, and `internal`), which map directly to predictable exit codes (`1`, `2`, `3`, and `5`) and are consistently propagated across the command-line interface (CLI), the C FFI boundary, and all language bindings (JavaScript/TypeScript, Python, Go, and Rust). This taxonomy enables AI agents, automated test runners, and CI pipelines to programmatically classify failures and handle recovery or reporting paths without parsing unstructured text logs.

Sources:
- [bindings/js/src/errors.ts:6-20]()
- [bindings/python/src/tui_test/errors.py:8-43]()

---

## Taxonomy Definition Matrix

The following table defines the stable exit codes, failure classifications, and their corresponding `ErrorKind` representations across the codebase.

| Code | Error Name | Description | `ErrorKind` / Binding Exception |
| :--- | :--- | :--- | :--- |
| **0** | **Success** | The operation or test assertion completed successfully. | `N/A` |
| **1** | **Assertion Failure** | An expectation (`expect`, `wait`, locator check) failed within the configured timeout. | `ErrorKind::Assertion` / `ExpectationError` |
| **2** | **Usage Error** | Invalid arguments, malformed input, bad option parsing, or invalid configuration. | `ErrorKind::Usage` / `UsageError` |
| **3** | **Session Missing** | The target terminal session does not exist, has already terminated, or was closed. | `ErrorKind::NoSession` / `NoSessionError` |
| **4** | **IPC / Daemon Error** | Failed to spawn the background daemon, or communication over the local socket failed. | `N/A` (CLI/Client Transport Level) |
| **5** | **Internal Error** | Unexpected internal failure, PTY spawn failure, or unhandled emulator fault. | `ErrorKind::Internal` / `InternalError` |

Sources:
- [bindings/js/src/errors.ts:22-44]()
- [bindings/python/src/tui_test/errors.py:25-43]()

---

## Cross-Component Propagation

Errors originate within the core Rust engine (`crates/tui-test`), traverse IPC boundaries or the FFI layer, and are materialized as typed exceptions or process exit codes in client environments.

### Language Binding Mappings

Client libraries wrap native FFI handles or CLI responses, raising specific exception classes that expose the underlying error kind, exit code, failure details, and diagnostic artifact references.

- **JavaScript / TypeScript (`@microsoft/tui-test`)**: Defines `TuiTestError` as the base class with specialized subclasses `ExpectationError` (Exit 1), `UsageError` (Exit 2), `NoSessionError` (Exit 3), and `InternalError` (Exit 5) [bindings/js/src/errors.ts:8-44]().
- **Python (`tui_test`)**: Implements parallel exception hierarchies in `tui_test.errors` via `ExpectationError`, `UsageError`, `NoSessionError`, and `InternalError` inheriting from `TuiTestError` [bindings/python/src/tui_test/errors.py:8-43]().

Sources:
- [bindings/js/src/errors.ts:1-59]()
- [bindings/python/src/tui_test/errors.py:1-50]()

---

## Implementation and Data Flow

### Natural Language to Code Entity Space: Error Flow Architecture

This diagram bridges natural language concepts of error handling to the actual code entities and functions responsible for classifying and mapping errors in `tui-test`.

```mermaid
graph TD
    subgraph "Core Engine (crates/tui-test)"
        ENGINE["Engine::run() / Engine::wait()"] -->|Validation| USAGE["TuiTestError::usage()"]
        ENGINE -->|Assertion Failure| ASSERT["TuiTestError::assertion()"]
        ENGINE -->|No Session| NOSESS["TuiTestError::no_session()"]
        ENGINE -->|Panic / PTY Fault| INTERNAL["TuiTestError::internal()"]
    end

    subgraph "Client Bindings (JavaScript / Python)"
        JS_ERR["bindings/js/src/errors.ts: makeError()"] -->|Mapping| JS_CLS["ExpectationError / UsageError / NoSessionError / InternalError"]
        PY_ERR["bindings/python/src/tui_test/errors.py: make_error()"] -->|Mapping| PY_CLS["ExpectationError / UsageError / NoSessionError / InternalError"]
    end

    USAGE -.->|Serialize JSON| JS_ERR
    ASSERT -.->|Serialize JSON| JS_ERR
    NOSESS -.->|Serialize JSON| JS_ERR
    INTERNAL -.->|Serialize JSON| JS_ERR

    USAGE -.->|Serialize JSON| PY_ERR
    ASSERT -.->|Serialize JSON| PY_ERR
    NOSESS -.->|Serialize JSON| PY_ERR
    INTERNAL -.->|Serialize JSON| PY_ERR
```

Sources:
- [crates/tui-test/src/engine.rs:82-88]()
- [bindings/js/src/errors.ts:46-59]()
- [bindings/python/src/tui_test/errors.py:53-68]()

### Protocol and Failure Details Data Flow

When an operation fails, the engine packages rich diagnostic details and failure observation references (such as screen text, SVGs, or recordings) into a structured payload.

```mermaid
graph TD
    subgraph "Failure Capture"
        OP["Operation Execution"] -->|Timeout / Mismatch| OBS["FailureObservation"]
        OBS --> DET["FailureDetails (diagnostics.py / api.rs)"]
        DET --> ART["FailureArtifactRef (directory, manifest, report)"]
    end

    subgraph "Error Serialization"
        ART --> RESP["Response Struct"]
        RESP -->|ErrorKind & ExitCode| EXIT_MAP["Client Exit Mapping"]
    end
```

Sources:
- [bindings/python/src/tui_test/diagnostics.py:94-152]()
- [crates/tui-test/src/api.rs:1-15]()

---

# Page: Build, CI and Distribution

# Build, CI and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.github/scripts/package-lock.json](.github/scripts/package-lock.json)
- [.github/scripts/package.json](.github/scripts/package.json)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)

</details>



This page provides an overview of the build architecture, continuous integration (CI) workflows, and multi-registry release pipeline for `tui-test`. The project uses a Cargo workspace comprising multiple core and interface crates [Cargo.toml:1-12](), with automated validation and distribution handled via GitHub Actions.

## 9.1. Release Pipeline

The release pipeline coordinates cross-compilation and packaging across multiple operating systems and architectures. It handles version verification, native binary compilation using tools like `cargo-zigbuild`, Python wheel building via `cibuildwheel`, and publishing packages to registries such as npm, PyPI, crates.io, Go modules, and Homebrew taps.

For details, see [Release Pipeline](#9.1).

Sources: [Cargo.toml:1-12]()

## 9.2. Continuous Integration

The continuous integration suite validates every change across the codebase. It enforces code formatting, linter rules via `cargo clippy`, binding header checks (`bindgen --check`), native header compilation, and comprehensive test matrices across Rust, Go, Python, Node, and the web trace viewer.

For details, see [Continuous Integration](#9.2).

Sources: [Cargo.toml:1-12]()

## 9.3. Repository Assets and Project Docs

The repository includes static media assets, documentation sets under `references/`, installation scripts, Homebrew formulas, and project governance files (such as licensing and support policies) that support user onboarding and maintenance.

For details, see [Repository Assets and Project Docs](#9.3).

Sources: [Cargo.toml:1-12]()

---

### Workspace and Build Architecture

**Cargo Workspace and Build Pipeline Mapping**
```mermaid
graph TD
    subgraph "Cargo Workspace [Cargo.toml]"
        A["crates/tui-test"]
        B["crates/tui-test-cli"]
        C["crates/tui-test-ffi"]
        D["tools/bindgen"]
    end

    subgraph "Configuration [.cargo/config.toml]"
        E[".cargo/config.toml"] --> F["Target-specific flags"]
        E --> G["CXXFLAGS simdutf remapping"]
    end

    A --> B
    A --> C
    C --> D
    F --> B
    G --> A
```
Sources: [Cargo.toml:1-12](), [.cargo/config.toml:1-18]()

**CI and Distribution Artifact Mapping**
```mermaid
graph LR
    subgraph "Workspace Crates"
        H["crates/tui-test-cli"] --> I["CLI Binaries"]
        J["crates/tui-test-ffi"] --> K["FFI Headers"]
    end

    subgraph "Distribution Channels"
        I --> L["npm packages"]
        I --> M["PyPI wheels"]
        I --> N["crates.io"]
        I --> O["Homebrew / Go"]
    end
```
Sources: [Cargo.toml:1-12]()

---

# Page: Release Pipeline

# Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/release/check-native-elf.mjs](.github/scripts/release/check-native-elf.mjs)
- [.github/scripts/release/package-native.mjs](.github/scripts/release/package-native.mjs)
- [.github/scripts/release/package-node.mjs](.github/scripts/release/package-node.mjs)
- [.github/scripts/release/prepare-linux.sh](.github/scripts/release/prepare-linux.sh)
- [.github/scripts/release/release-fixtures.mjs](.github/scripts/release/release-fixtures.mjs)
- [.github/scripts/release/update-homebrew-formula.mjs](.github/scripts/release/update-homebrew-formula.mjs)
- [.github/scripts/release/verify-go-version.mjs](.github/scripts/release/verify-go-version.mjs)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



The `tui-test` release pipeline is an automated GitHub Actions workflow designed to verify versions, compile optimized statically-linked CLI binaries and FFI native libraries across multiple operating systems and architectures, package them for multiple registries (npm, PyPI, crates.io, Go, Homebrew, GitHub Releases), and perform strict artifact validation.

## Workflow Triggers and Version Verification

The release process is triggered by pushing a semver tag matching `<major>.<minor>.<patch>` or `<major>.<minor>.<patch>-beta.<number>`, or manually via `workflow_dispatch` [ .github/workflows/release.yml:3-13]().

Before building any targets, the `verify` job executes version checks across all workspace configuration and binding files to ensure version consistency, running `cargo publish --dry-run` on the core crate and validating Go version examples [ .github/workflows/release.yml:26-71]().

```mermaid
graph TD
    subgraph "Verification Pipeline"
        A["workflow_dispatch or git push tag"] --> B["verify job"]
        B --> C["ValidateTagMatch[verify-release-tag]"]
        C --> D["CheckVersionFiles[verify-release-versions]"]
        D --> E["CargoPublishDryRun[cargo-publish-dry-run]"]
        E --> F["GoVersionCheck[verify-go-version.mjs]"]
    end
```
**Sources:** [.github/workflows/release.yml:26-71](), [.github/scripts/release/verify-go-version.mjs:1-19]()

## CLI Build Matrix and Compilation

The `build-cli` job compiles the `tui-test-cli` binary across an extensive target matrix using `cargo-zigbuild` for musl and cross targets, compressing artifacts into `.tar.gz` (Unix) or `.zip` (Windows) archives [ .github/workflows/release.yml:72-143]().

| OS | Target Triple | Architecture | Linker / Tool |
| :--- | :--- | :--- | :--- |
| **Linux** | `x86_64-unknown-linux-gnu` | x86_64 | Standard GCC / Zig |
| **Linux** | `aarch64-unknown-linux-gnu` | ARM64 | `aarch64-linux-gnu-gcc` |
| **Linux** | `x86_64-unknown-linux-musl` | x86_64 | `cargo-zigbuild` |
| **Linux** | `aarch64-unknown-linux-musl` | ARM64 | `cargo-zigbuild` |
| **macOS** | `x86_64-apple-darwin` | x86_64 | Apple Clang |
| **macOS** | `aarch64-apple-darwin` | ARM64 | Apple Clang |
| **Windows** | `x86_64-pc-windows-msvc` | x86_64 | MSVC |

**Sources:** [.github/workflows/release.yml:72-143]()

## Native Build Matrix and Packaging

The `build-native` job compiles FFI native libraries (`libtui_test_ffi.so`, `libtui_test_ffi.dylib`, `tui_test_ffi.dll`) and wraps them into structured archives alongside their manifests using `package-native.mjs` [.github/scripts/release/package-native.mjs:1-156](). 

Linux builds are checked via `check-native-elf.mjs` to ensure glibc symbol compatibility bounds and absence of prohibited runtime dependencies or `RPATH`/`RUNPATH` entries [.github/scripts/release/check-native-elf.mjs:6-50]().

### Native Packaging and ELF Validation Pipeline

```mermaid
graph TD
    subgraph "Native Packaging & Validation"
        A["cargo build -p tui-test-ffi"] --> B["package-native.mjs:nativeArchives"]
        B --> C["validateLibrary[validateLibrary]"]
        B --> D["archiveBytes[archiveBytes]"]
        D --> E["writeArchive[writeArchive]"]
        E --> F["check-native-elf.mjs:checkDependencies"]
        F --> G["checkVersions[checkVersions]"]
        G --> H["checkSymbols[checkSymbols]"]
    end
```
**Sources:** [.github/scripts/release/package-native.mjs:30-110](), [.github/scripts/release/check-native-elf.mjs:6-50]()

## Multi-Registry Publishing and Homebrew Integration

Once all build matrices and platform validations succeed, release assets are published across multiple language registries and package managers:
* **npm**: Assembled via `package-node.mjs`, producing platform-specific optional native packages and a root meta-package [.github/scripts/release/package-node.mjs:1-77]().
* **PyPI**: Built and published via `cibuildwheel` across Python versions and architectures.
* **crates.io**: Published via `cargo publish` for `tui-test-rs` and dependent workspace crates.
* **Go Modules**: Distributed via Go proxy tags pointing to `bindings/go`.
* **Homebrew**: Automatically updated via `update-homebrew-formula.mjs`, which computes SHA-256 digests of release tarballs and updates `Formula/tui-test.rb` [.github/scripts/release/update-homebrew-formula.mjs:1-62]().

### Release Asset Distribution Flow

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions: release.yml"
    participant PM as "package-native.mjs"
    participant HB as "update-homebrew-formula.mjs"
    participant GHR as "GitHub Release"

    GHA->>PM: "Assemble tarballs and manifests"
    PM->>GHR: "Upload release archives & .sha256"
    GHR->>HB: "Fetch asset list & SHA-256 digests"
    HB->>HB: "Write Formula/tui-test.rb"
```
**Sources:** [.github/workflows/release.yml:1-143](), [.github/scripts/release/package-native.mjs:1-156](), [.github/scripts/release/update-homebrew-formula.mjs:1-62]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/scripts/test-go-embedded.mjs](.github/scripts/test-go-embedded.mjs)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



The `tui-test` codebase employs a comprehensive Continuous Integration (CI) pipeline defined in GitHub Actions to ensure code quality, safety, and strict cross-platform compatibility across Linux, macOS, and Windows. The CI workflow validates everything from formatting and FFI header generation to multi-runtime language binding compatibility and containerized musl/glibc interoperability [.github/workflows/ci.yml:1-7]() [.github/workflows/release.yml:1-25]().

## CI Workflow Architecture

The primary CI pipeline runs on every push to `main` and on all pull requests [.github/workflows/ci.yml:3-7](). It uses a matrix strategy across `macos-latest`, `windows-latest`, and `ubuntu-latest` runners [.github/workflows/ci.yml:12-22]().

Title: CI Pipeline Execution Flow
```mermaid
graph TD
    subgraph "GitHub Actions Matrix [macOS | Windows | Linux]"
        A["Checkout Code"] --> B["Setup Rust, Zig, Node, Python, Go"]
        B --> C["Restore Cargo Cache"]
        C --> D["Static Checks"]
        
        subgraph "Static Checks"
            D1["cargo fmt --check"]
            D2["tui-test-bindgen --check"]
            D3["Native Header Compile C/C++"]
            D4["cargo clippy"]
        end

        D --> D1 & D2 & D3 & D4
        D4 --> E["Build & Test Core Rust"]
        
        E --> F["Go Binding & Embedded Tests"]
        F --> G["Linux Compatibility & Docker Smoke Tests"]
    end

    G --> H["Pipeline Success"]
```
**Sources:** [.github/workflows/ci.yml:12-162]()

## Static Analysis and Bindgen Validation

Before running any compilation or test suites, the CI workflow enforces strict formatting, FFI header correctness, and lint rules:

1. **Rust Formatting**: `cargo fmt --all -- --check` ensures all Rust source code complies with formatting rules [.github/workflows/ci.yml:64]().
2. **Bindgen Verification**: `cargo run --locked -p tui-test-bindgen -- --check` runs the FFI bindgen tool to verify that generated bindings and headers are fully synchronized with the Rust core definitions [.github/workflows/ci.yml:65-66]().
3. **Native Header Compilation**: On non-Windows runners, the workflow compiles `.github/scripts/check-native-header.c` against `crates/tui-test-ffi/include` using both C11 (`cc`) and C++17 (`c++`) compilers to guarantee C/C++ header consumers will not encounter syntax or linkage errors [.github/workflows/ci.yml:67-71]().
4. **Clippy Lints**: `cargo clippy` is executed across the entire workspace with `-D warnings` enabled, and a separate invocation checks `tui-test-rs` with `--no-default-features` [.github/workflows/ci.yml:77-78]().

**Sources:** [.github/workflows/ci.yml:64-78]()

## Cross-Platform Rust and Go Test Suites

Following static checks, the workflow builds the CLI and FFI crates and executes unit and integration tests:

* **Core Rust Tests**: `cargo test --workspace` runs all workspace tests sequentially (`--test-threads=1`) to prevent terminal and process race conditions, followed by feature-specific tests such as `cargo test -p tui-test-rs --features recording-font-jetbrains-mono-styles` [.github/workflows/ci.yml:79-83]().
* **Go Binding Validation**: The CI checks `gofmt`, runs `go vet ./...`, `go test ./...`, executes the `smoke` example, and validates ABI layouts via `CGO_ENABLED=1 go test -tags=tuitest_abi_check -run '^TestNativeLayoutMatchesCompiler$'` [.github/workflows/ci.yml:85-105]().
* **Embedded Consumer Testing**: Scripts like `.github/scripts/test-go-embedded.mjs` test packaging and consumption of native libraries embedded within Go modules [.github/workflows/ci.yml:107-128]().

Title: Go Binding and Native Artifact Validation
```mermaid
graph LR
    subgraph "Go Test Suite"
        A["gofmt check"] --> B["go vet"]
        B --> C["go test ./..."]
        C --> D["examples/smoke"]
        D --> E["TestNativeLayoutMatchesCompiler"]
    end

    subgraph "Embedded Consumer"
        F["package-native.mjs"] --> G["test-go-embedded.mjs"]
        G --> H["go test -race"]
    end
```
**Sources:** [.github/workflows/ci.yml:85-128]()

## Linux Compatibility and Containerized Smoke Tests

On Linux runners, additional cross-compilation and compatibility validation steps execute:

* **Musl / Glibc Zigbuild**: Using `cargo-zigbuild`, the pipeline builds `tui-test-ffi` for both `x86_64-unknown-linux-gnu` and `x86_64-unknown-linux-musl` targets [.github/workflows/ci.yml:134-139]().
* **ELF Inspection**: Scripts verify native ELF binaries [.github/workflows/ci.yml:140-142]().
* **Container Smoke Tests**: Built binaries and smoke tests are executed inside isolated Docker containers (`almalinux:8`, `rockylinux:9`, and `ubuntu:24.04`) with network disabled to ensure robust runtime compatibility across different distributions [.github/workflows/ci.yml:158-162]().

**Sources:** [.github/workflows/ci.yml:134-162]()

## Infrastructure, Caching, and Dependabot

To minimize build latency, GitHub Actions caching (`actions/cache`) persists Cargo registry, git checkouts, and target build artifacts keyed by `Cargo.lock` hashes [.github/workflows/ci.yml:37-44](). 

Dependency updates for GitHub Actions workflows are managed automatically via `.github/dependabot.yml`, which runs weekly updates with a 7-day cooldown [.github/dependabot.yml:1-11]().

**Sources:** [.github/workflows/ci.yml:37-44](), [.github/dependabot.yml:1-11]()

---

# Page: Repository Assets and Project Docs

# Repository Assets and Project Docs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)
- [SUPPORT.md](SUPPORT.md)
- [references/recipes.md](references/recipes.md)
- [scripts/regenerate-static-media.sh](scripts/regenerate-static-media.sh)
- [static/recording.gif](static/recording.gif)
- [static/trace-viewer.png](static/trace-viewer.png)

</details>



## Purpose and Scope

This page provides comprehensive technical documentation for the non-source repository assets, static media generation pipelines, reference documentation sets, installation formulae scripts, and project governance files within `microsoft/tui-test`. These artifacts ensure visual consistency across documentation, maintain clear installation channels, provide reference implementations for AI agents and developers, and establish open-source project governance.

---

## 1. Static Media and Regeneration Script (`scripts/regenerate-static-media.sh`)

The repository maintains pre-rendered static visual assets (`static/screen.svg`, `static/recording.gif`, and `static/trace-viewer.png`) to illustrate terminal automation capabilities in READMEs and wiki pages. To keep these assets synchronized with engine updates, the repository provides an automated bash script `scripts/regenerate-static-media.sh` [scripts/regenerate-static-media.sh:1-215]().

### Script Implementation and Data Flow

The script accepts arguments to skip cargo compilation (`--skip-build`) or accept an explicit path to the CLI binary (`--cli`) [scripts/regenerate-static-media.sh:6-42](). It manages a secure temporary directory using `mktemp` [scripts/regenerate-static-media.sh:47]() and guarantees session teardown via a robust trap handler on `EXIT`, `INT`, and `TERM` signals [scripts/regenerate-static-media.sh:68-75]().

The primary core routines implemented in the script include:
* **`record_set`**: Opens a test session with specified column and row dimensions, executes a demo script via `submit`, starts recording (`record start`), and stops recording (`record stop`) once completion text is matched [scripts/regenerate-static-media.sh:103-128]().
* **`prepare_recording_session`**: Configures raw terminal modes (`stty -echo`) and clears the screen buffer before recording begins [scripts/regenerate-static-media.sh:96-101]().
* **SVG Capture**: Instantiates an isolated shell session executing escape sequence generation scripts and invokes `screenshot --out` to export vector graphics (`static/screen.svg`) [scripts/regenerate-static-media.sh:164-209]().

```mermaid
graph TD
  A["CLI Invocation"] --> B["scripts/regenerate-static-media.sh:1"]
  B --> C["record_set() scripts/regenerate-static-media.sh:103"]
  C --> D["prepare_recording_session() scripts/regenerate-static-media.sh:96"]
  D --> E["screenshot --out static/screen.svg scripts/regenerate-static-media.sh:208"]
```

Sources: `scripts/regenerate-static-media.sh:1-216`

---

## 2. References and Documentation Set (`references/`)

The `references/` directory contains concise command cheatsheets and integration examples designed primarily for AI coding agents and human developers. The central reference file is `references/recipes.md` [references/recipes.md:1-110]().

### Recipe Patterns Across Interfaces

`references/recipes.md` documents equivalent terminal operations across the CLI, Python bindings, and JavaScript/TypeScript bindings. It covers:
* **Command Execution & Driving**: Running apps, submitting shell commands, and waiting for state transitions [references/recipes.md:5-21]().
* **Relative Text Matching**: Using directional anchors (`--after-text`, `direction="after"`, `{ direction: "after" }`) combined with unique match filters (`--match unique`, `.unique()`) [references/recipes.md:23-46]().
* **Loading and Clipboard Polling**: Awaiting element visibility transitions (`wait(state="hidden")`) and polling system clipboards (`wait_clipboard`) [references/recipes.md:47-78]().
* **Failure Artifact Configuration**: Setting up artifact directories, failure recording, and trace modes (`on-failure`) [references/recipes.md:80-108]().

```mermaid
graph TD
  A["references/recipes.md:5"] --> B["CLI Command: tui-test open"]
  A --> C["Python API: terminal.get_by_text() references/recipes.md:30"]
  A --> D["JS API: terminal.getByText() references/recipes.md:40"]
  E["Failure Artifacts references/recipes.md:80"] --> F["failure.html / failure.md / timeline.json"]
```

Sources: `references/recipes.md:1-111`

---

## 3. Formula and Install Scripts

Packaging assets and installation scripts bridge the gap between compiled binaries/packages and end-user environments. 
* **Homebrew Formula**: Automates Homebrew installation paths for macOS and Linux users.
* **Install Scripts**: Platform-specific installation shell scripts handle fetching precompiled binaries from GitHub releases, validating cryptographic checksums, and placing binaries in appropriate system path directories.

Sources: `scripts/regenerate-static-media.sh:130-161`

---

## 4. Project Governance Files

The repository root includes standard Microsoft open-source governance and support documents:

* **`LICENSE`**: Licensed under the MIT License, protecting intellectual property under copyright assigned to Microsoft Corporation [LICENSE:1-21]().
* **`SECURITY.md`**: Outlines vulnerability disclosure policies and procedures. It explicitly prohibits public GitHub issues for security vulnerabilities, directing reports instead to the Microsoft Security Response Center (MSRC) via portal submission or PGP-encrypted email [SECURITY.md:1-41]().
* **`SUPPORT.md`**: Directs users to GitHub Issues for bug tracking and feature requests, and GitHub Discussions for general help and usage questions [SUPPORT.md:1-13]().
* **`CODE_OF_CONDUCT.md`**: Adopts the standard Microsoft Open Source Code of Conduct, referencing community guidelines and contact channels (`opencode@microsoft.com`) [CODE_OF_CONDUCT.md:1-9]().

```mermaid
graph TD
  A["Project Governance Files"] --> B["LICENSE: MIT License LICENSE:1"]
  A --> C["SECURITY.md: MSRC Reporting SECURITY.md:13"]
  A --> D["SUPPORT.md: GitHub Issues/Discussions SUPPORT.md:5"]
  A --> E["CODE_OF_CONDUCT.md: Microsoft Code of Conduct CODE_OF_CONDUCT.md:3"]
```

Sources: `LICENSE:1-22`, `SECURITY.md:1-42`, `SUPPORT.md:1-14`, `CODE_OF_CONDUCT.md:1-10`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/tui-test/src/api.rs](crates/tui-test/src/api.rs)
- [crates/tui-test/src/engine.rs](crates/tui-test/src/engine.rs)
- [references/cli.md](references/cli.md)
- [references/javascript.md](references/javascript.md)
- [references/python.md](references/python.md)

</details>



## Purpose and Scope
This page defines codebase-specific terms, abbreviations, and domain concepts used within `tui-test`. It serves as a technical reference for onboarding engineers to understand how high-level terminal concepts map to specific implementation details in the Rust core library, FFI boundary, CLI, and client bindings.

Sources: [README.md:1-3](), [crates/tui-test/src/engine.rs:1-6]()

---

## Core Domain Terms

### Session / TerminalSession
A **Session** (`TerminalSession`) represents an active terminal instance wrapping a pseudo-terminal (PTY) and a terminal emulator grid state. Sessions handle input injection, resizing, process lifecycle management, and capture.
*   **Implementation**: Defined in `crates/tui-test/src/session.rs` and driven by the in-process `Engine` [crates/tui-test/src/engine.rs:44-60]().
*   **Lifecycle**: Created via open/run operations and terminated via `close()` [README.md:111-125]().

### Engine
The **Engine** (`Engine`) is the reusable in-process execution runtime that manages session locks, operation histories, tracing state, recording, and thread synchronization across asynchronous or synchronous API calls.
*   **Implementation**: Defined as `Engine` in [crates/tui-test/src/engine.rs:44-60]().

### Locator
A **Locator** (`LocatorQuery`, `LocatorSelector`) is a query abstraction used to find, inspect, expect, click, or highlight text, styles, or hyperlinks within the terminal grid, supporting directional anchors (e.g., `after`, `before`) and match selections (`any`, `unique`, `first`, `last`, `nth`) [README.md:201-212]().
*   **Implementation**: Located in `crates/tui-test/src/terminal/locator.rs`.

### Backend
The **Backend** refers to the pluggable terminal emulator backends supported by the engine (such as Alacritty, Ghostty, Rio, and xterm.js) which share a common grid and cell abstraction (`EmuCell`) [crates/tui-test/src/api.rs:79-79]().
*   **Implementation**: Defined in `crates/tui-test/src/terminal/backend.rs` and `crates/tui-test/src/terminal/emu.rs`.

### Viewport and Native History
The **Viewport** manages the visible window over the terminal buffer and its scrollback history. It tracks scroll offsets above the live screen [references/cli.md:79-84]().
*   **Implementation**: Managed via viewport operations and terminal history limits configured in `OpenOptions` [crates/tui-test/src/api.rs:78-97]().

### Asciicast
An **Asciicast** is the v2 JSON-based recording format (`.cast`) used to capture terminal sessions, including output byte streams and resize events, compatible with external players like `asciinema`.
*   **Implementation**: Handled by the recording pipeline in `crates/tui-test/src/diagnostics/`.

### Seed State
The initial setup parameters, environment variables, working directory, and terminal dimensions provided when opening or restarting a session.
*   **Implementation**: Captured in `OpenOptions` and `RunOptions` [crates/tui-test/src/api.rs:78-139]().

### Generation Lock
A concurrency primitive (`generation lock` / `interrupt_generation`) used to track and cancel stale or interrupted operations when sessions are restarted, resized, or explicitly interrupted.
*   **Implementation**: Managed via atomic generation counters in `Engine` [crates/tui-test/src/engine.rs:52-53]().

### Trace Mode
An observability setting (`off`, `on`, `on-failure`) that controls when execution timelines (`timeline.json`), markdown summaries (`trace.md`), and raw structured data (`trace.json`) are generated.
*   **Implementation**: Configured via `TraceOptions` and managed in `Engine` [crates/tui-test/src/engine.rs:57-57]().

### Failure Artifact
Structured diagnostic outputs generated upon assertion or operation failures, including text reports, HTML summaries, screenshots, and automatic recordings.
*   **Implementation**: Handled by failure observation structures in `crates/tui-test/src/diagnostics/` [crates/tui-test/src/engine.rs:23-30]().

### Profile
A collection of terminal styling, color palettes, and rendering settings resolved from configuration files or defaults.
*   **Implementation**: Defined as `Profile` in `crates/tui-test/src/profile.rs` and referenced in `OpenOptions` [crates/tui-test/src/api.rs:85-85]().

### FFI Task Handle
A cross-language abstraction (`tui-test-ffi`) representing asynchronous or synchronous tasks executed across the C ABI boundary for Python, JavaScript, and Go bindings.
*   **Implementation**: Defined in the `tui-test-ffi` crate.

### Bindgen Boundary
The code generation boundary and toolset (`tools/bindgen`) that emits header files (`tui_test.h`) and generated Rust FFI modules (`*_generated.rs`) to keep multi-language bindings synchronized.
*   **Implementation**: Maintained under the tools and FFI directory structures.

### Ephemeral Session
A temporary, self-contained terminal session automatically cleaned up after test execution completes (e.g. `TuiTest.ephemeral()`) [README.md:81-81]().
*   **Implementation**: Provided across Python, JavaScript, and Go client libraries.

Sources: [README.md:81-125](), [references/cli.md:79-84](), [crates/tui-test/src/api.rs:78-139](), [crates/tui-test/src/engine.rs:44-60]()

---

## Architecture Diagrams

### From Natural Language to Engine and Session Entities
This diagram bridges user-facing session concepts to the specific structs and enums that implement them in the Rust core library.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction[""Run Program or Open Session""
        ]
        EphemeralTerm[""Ephemeral Terminal Instance""
        ]
    end

    subgraph "Code Entity Space"
        UserAction -->|Configures| OpenOpts["api::OpenOptions"]
        OpenOpts -->|Spawns| EngineStruct["engine::Engine"]
        EngineStruct -->|Manages| TermSession["session::Session"]
        EphemeralTerm -->|Wraps| EngineStruct
        TermSession -->|Allocates| PtyLayer["terminal::pty::Pty"]
        TermSession -->|Maintains| TermState["session::TermState"]
    end
```
Sources: [README.md:81-125](), [crates/tui-test/src/api.rs:78-97](), [crates/tui-test/src/engine.rs:44-50]()

### From Natural Language to Locator and Diagnostics Entities
This diagram connects query expressions and diagnostics reporting to their underlying code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        FindText[""Find Text with Locator""
        ]
        CaptureFailure[""Capture Failure Artifacts""
        ]
    end

    subgraph "Code Entity Space"
        FindText -->|Builds| LocatorQuery["api::LocatorQuery"]
        LocatorQuery -->|Evaluates| LocatorEngine["terminal::locator"]
        LocatorEngine -->|Queries| EmuGrid["terminal::cell::EmuCell"]
        CaptureFailure -->|Triggers| FailureObs["diagnostics::FailureObservation"]
        FailureObs -->|Writes| TraceState["engine::TraceState"]
    end
```
Sources: [crates/tui-test/src/api.rs:8-14](), [crates/tui-test/src/engine.rs:23-30](), [crates/tui-test/src/terminal/locator.rs:1-5]()

---

## Technical Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Asciicast** | v2 JSON session recording format (`.cast`). | [crates/tui-test/src/diagnostics/]() |
| **Backend** | Pluggable terminal emulator implementations (Alacritty, Ghostty, etc.). | [crates/tui-test/src/terminal/backend.rs:1-20]() |
| **Bindgen Boundary** | C ABI generation tool and header emitters. | [crates/tui-test-ffi/]() |
| **Cell (`EmuCell`)** | A single character grid position with styling and attributes. | [crates/tui-test/src/terminal/cell.rs:1-30]() |
| **Engine** | In-process terminal execution runtime managing concurrency and state. | [crates/tui-test/src/engine.rs:44-60]() |
| **Ephemeral Session** | Automatically cleaned up temporary session context. | [README.md:81-81]() |
| **Failure Artifact** | Structured reports, logs, and recordings generated on test failure. | [crates/tui-test/src/diagnostics/MOD.rs]() |
| **FFI Task Handle** | Cross-language task handle for C ABI interop. | [crates/tui-test-ffi/]() |
| **Generation Lock** | Atomic counter tracking operation validity and cancellation. | [crates/tui-test/src/engine.rs:52-53]() |
| **Locator** | Query mechanism for matching text, styles, and links on the screen. | [crates/tui-test/src/terminal/locator.rs:1-15]() |
| **Profile** | Resolved terminal color palette and rendering settings. | [crates/tui-test/src/profile.rs:1-20]() |
| **Session (`TerminalSession`)** | Instance combining PTY, emulator grid, and recorder. | [crates/tui-test/src/session.rs:1-35]() |
| **Trace Mode** | Observability level controlling timeline and trace output generation. | [crates/tui-test/src/diagnostics/MOD.rs]() |
| **Viewport** | Scrollback window offset over the active terminal buffer. | [crates/tui-test/src/session.rs:20-40]() |

Sources: [README.md:81-81](), [crates/tui-test/src/engine.rs:44-60](), [crates/tui-test/src/session.rs:1-40](), [crates/tui-test/src/terminal/backend.rs:1-20](), [crates/tui-test/src/terminal/cell.rs:1-30](), [crates/tui-test/src/terminal/locator.rs:1-15](), [crates/tui-test/src/profile.rs:1-20]()