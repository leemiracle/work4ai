<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/soundcraft · page 6 Applications and Automation Interfaces · fetched 2026-11-16 -->

# Applications and Automation Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/soundcraft/src/main.rs](apps/soundcraft/src/main.rs)
- [apps/soundcraft/src/native_menu.rs](apps/soundcraft/src/native_menu.rs)

</details>



## Purpose and Scope
This section provides a high-level overview of the application binaries and external control interfaces that ship with SoundCraft, including the native desktop runner, the command-line interface, the web/WASM build, and external control protocols like the JSON-lines TCP control channel and the Model Context Protocol (MCP) server. 

As a parent page, this document summarizes the architecture of the application tier and delegates detailed technical breakdowns to its child pages:
- For the desktop GUI lifecycle, platform integration, and asset management, see [Desktop App](#6.1).
- For headless CLI execution, test suites, and browser-based WASM deployment, see [CLI and Web App](#6.2).
- For the TCP control channel, state inspection, and MCP automation services, see [Control Protocol and MCP](#6.3).

Sources:
- [apps/soundcraft/src/main.rs:1-11]()

---

## 6.1 Desktop App
The primary desktop application is built on top of `eframe` and `egui` [apps/soundcraft/src/main.rs:23-28](). It manages the root application controller (`SoundApp`), coordinates the realtime audio player instance, and ties into native windowing facilities.

Key integration surfaces handled by the desktop wrapper include:
- **Application Lifecycle:** Manages `eframe::App` hooks (`logic`, `ui`, `raw_input_hook`, `on_exit`) to run frame logic, dispatch audio-thread logs safely off-thread, and shut down plugin hosts cleanly upon exit [apps/soundcraft/src/main.rs:28-82]().
- **Native Menus (macOS):** On macOS, integrates with the system menu bar via the `muda` crate (`NativeMenu`), mapping native menu items back to application commands and synchronizing menu item states asynchronously [apps/soundcraft/src/native_menu.rs:1-120]().
- **File Drag-and-Drop:** Intercepts raw OS file drop events to open `.scraft` sessions, import MIDI files, or drop audio files onto the timeline at specific selection markers [apps/soundcraft/src/main.rs:44-97]().
- **Preferences & Configuration:** Loads and saves persistent user preferences (`ui.json`) from the system configuration directory, with provisions for disabling preferences during automated test runs [apps/soundcraft/src/main.rs:99-136]().
- **File Dialogs:** Bridges UI dialog requests to native open/save file pickers via the `rfd` library [apps/soundcraft/src/main.rs:138-161]().

```mermaid
graph TD
    sub5["Main Entry Point"] -->|spawns| sub6["App"]
    sub6 -->|drives| sub7["SoundApp"]
    sub6 -->|updates| sub8["NativeMenu"]
    sub6 -->|reads/writes| sub9["UiState"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Desktop Application Structure bridging entry point logic to UI controllers.*

For deep technical details on graphics backends, logging architecture, and window management, see [Desktop App](#6.1).

Sources:
- [apps/soundcraft/src/main.rs:23-161]()
- [apps/soundcraft/src/native_menu.rs:1-120]()

---

## 6.2 CLI and Web App
SoundCraft provides non-desktop deployment targets to support automated batch operations, headless test environments, and browser-based usage.

- **Command Line Interface (`soundcraft-cli`):** Provides headless command execution, parity checking, session validation, and MCP service hosting without requiring an active window manager or physical audio hardware.
- **Web App (WASM):** Compiles the core engine and UI to WebAssembly, packaging assets and setting up Trunk configurations for running the DAW directly inside modern web browsers.

For detailed command options, build flags, and Trunk configuration steps, see [CLI and Web App](#6.2).

Sources:
- [apps/soundcraft/src/main.rs:1-11]()

---

## 6.3 Control Protocol and MCP
To support remote control, external scripting, and AI-assisted automation agents, SoundCraft exposes external automation protocols:

- **JSON-Lines TCP Control Channel:** Enabled via the `--control <port>` argument (or `SOUNDCRAFT_CONTROL_PORT` environment variable), the application hosts a localhost TCP server that processes line-delimited JSON RPC requests (such as `ui.inspect`) [apps/soundcraft/src/main.rs:3-8]().
- **Model Context Protocol (`soundcraft-automation`):** Implements an MCP server that exposes SoundCraft's command catalog and session state inspection tools to external agent tasks.

```mermaid
graph TD
    sub10["ExternalAgent"] -->|TCP JSON-Lines| sub11["control_server"]
    sub11 -->|invokes| sub12["SoundApp"]
    sub12 -->|queries| sub13["Engine"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Remote Control and Automation data flow connecting external TCP clients to the core Engine.*

For protocol specifications, command schemas, and agent integration guidelines, see [Control Protocol and MCP](#6.3).

Sources:
- [apps/soundcraft/src/main.rs:3-8]()

---

