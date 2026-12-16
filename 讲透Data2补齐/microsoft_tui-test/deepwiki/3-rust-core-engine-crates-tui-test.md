<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/tui-test · page 3 Rust Core Engine (crates/tui-test) · fetched 2026-11-22 -->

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

