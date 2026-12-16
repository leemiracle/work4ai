<!-- source: DeepWiki mcp.deepwiki.com · repo jamiepine/voicebox · page 2 Desktop Application (Tauri Layer) · fetched 2026-11-19 -->

# Desktop Application (Tauri Layer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [CHANGELOG.md](CHANGELOG.md)
- [app/package.json](app/package.json)
- [backend/__init__.py](backend/__init__.py)
- [backend/server.py](backend/server.py)
- [landing/package.json](landing/package.json)
- [package.json](package.json)
- [tauri/package.json](tauri/package.json)
- [tauri/src-tauri/Cargo.lock](tauri/src-tauri/Cargo.lock)
- [tauri/src-tauri/Cargo.toml](tauri/src-tauri/Cargo.toml)
- [tauri/src-tauri/src/main.rs](tauri/src-tauri/src/main.rs)
- [tauri/src-tauri/tauri.conf.json](tauri/src-tauri/tauri.conf.json)
- [web/package.json](web/package.json)

</details>



The Desktop Application layer provides a native OS wrapper for the Voicebox ecosystem using the [Tauri](https://tauri.app/) framework. It serves as the orchestration layer that binds the React-based user interface to the local system, managing the lifecycle of the Python inference server and exposing low-level hardware capabilities—such as system audio loopback capture and global hotkeys—that are unavailable to standard web browsers.

## Architecture Overview

Voicebox follows a "Sidecar" architecture. The Tauri Core (written in Rust) acts as the host process, which spawns and monitors bundled executables (the `voicebox-server` and `voicebox-mcp`). The React frontend communicates with this backend via a local REST API, while Tauri provides native primitives for window management, file system access, and audio processing.

### System Components Diagram

The following diagram illustrates how the Tauri layer bridges the gap between the TypeScript frontend and the native OS/Python environment, including the specialized "Dictate" window.

**Tauri Orchestration Layer**
```mermaid
graph TD
    subgraph "Frontend (React / @voicebox/app)"
        [App.tsx] -- "calls" --> [PlatformContext]
        [DictateWindow.tsx] -- "renders in" --> DW["DICTATE_WINDOW_LABEL"]
    end

    subgraph "Tauri Core (Rust / src-tauri)"
        [PlatformContext] -- "invokes" --> [main.rs]
        [main.rs] -- "manages" --> S["SERVER_PORT (17493)"]
        [main.rs] -- "spawns" --> E["externalBin: voicebox-server"]
        [main.rs] -- "controls" --> DW
        [main.rs] -- "utilizes" --> F["audio_capture.rs"]
        [main.rs] -- "utilizes" --> G["audio_output.rs"]
        [main.rs] -- "monitors" --> HK["hotkey_monitor.rs"]
    end

    subgraph "Native OS"
        E -- "Process" --> H["voicebox-server (FastAPI)"]
        F -- "API" --> I["ScreenCaptureKit / WASAPI"]
        G -- "API" --> J["CPAL / CoreAudio"]
        HK -- "Global Tap" --> K["keytap crate"]
    end

    H -- "REST API" --> [App.tsx]
```
Sources: [tauri/src-tauri/src/main.rs:19-25](), [tauri/src-tauri/src/main.rs:124-124](), [tauri/src-tauri/tauri.conf.json:16-16](), [tauri/src-tauri/Cargo.toml:63-63]()

### Native Logic and Command Mapping
The following diagram maps the high-level application features to their specific Rust modules and internal function calls within the Tauri layer.

**Native Feature Mapping**
```mermaid
graph LR
    subgraph "Native Capabilities"
        [Dictation Overlay] --> BW["build_dictate_window"]
        [Dictation Overlay] --> ED["ensure_dictate_window"]
        [Global Hotkeys] --> HM["hotkey_monitor.rs"]
        [Process Health] --> CH["check_health"]
        [Process Health] --> FP["find_voicebox_pid_on_port"]
        [System Audio] --> AC["audio_capture.rs"]
        [System Audio] --> AO["audio_output.rs"]
    end

    subgraph "Code Entity (Rust)"
        BW --- [tauri/src-tauri/src/main.rs:32-61]
        ED --- [tauri/src-tauri/src/main.rs:75-81]
        HM --- [tauri/src-tauri/src/hotkey_monitor.rs]
        CH --- [tauri/src-tauri/src/main.rs:175-189]
        FP --- [tauri/src-tauri/src/main.rs:134-165]
        AC --- [tauri/src-tauri/src/audio_capture.rs]
        AO --- [tauri/src-tauri/src/audio_output.rs]
    end
```
Sources: [tauri/src-tauri/src/main.rs:32-81](), [tauri/src-tauri/src/main.rs:134-189](), [tauri/src-tauri/src/main.rs:4-16]()

## Core Responsibilities

### 1. Server Lifecycle and Sidecar Management
Tauri is responsible for the "cold start" of the application. On launch, `main.rs` defines the default port `17493` [tauri/src-tauri/src/main.rs:124-124]() and manages the bundled `voicebox-server` and `voicebox-mcp` binaries defined in `tauri.conf.json` [tauri/src-tauri/tauri.conf.json:16-16](). It implements a watchdog protocol to ensure the backend exits when the UI is closed.

*   **Key Files:** `tauri/src-tauri/src/main.rs`, `tauri/src-tauri/tauri.conf.json`
*   **Details:** For more information on process monitoring, port discovery, and the sentinel file protocol, see [Server Lifecycle and Sidecar Management](#2.1).

### 2. Native Audio Hardware Access
While the browser can play audio, it cannot easily capture system-wide loopback audio or perform low-latency multi-device routing. The Tauri layer includes a dedicated Rust audio subsystem that handles:
*   **Capture:** Utilizing `screencapturekit` (macOS) [tauri/src-tauri/Cargo.toml:31]() and `wasapi` (Windows) [tauri/src-tauri/Cargo.toml:37]() for loopback.
*   **Output:** Managing `cpal` streams [tauri/src-tauri/Cargo.toml:26]() for multi-channel audio playback.

*   **Key Files:** `tauri/src-tauri/src/audio_capture.rs`, `tauri/src-tauri/src/audio_output.rs`
*   **Details:** For technical details on resampling pipelines and platform-specific capture drivers, see [Native Audio: Capture and Output](#2.2).

### 3. Platform Abstraction Layer (PAL)
The React application is designed to be "platform agnostic." It interacts with a `PlatformContext` which detects if the app is running inside a Tauri shell or a standard browser.
*   **In Tauri:** The context maps calls to native `invoke()` commands or `tauri-plugin-shell` [tauri/package.json:11-18]().
*   **In Web/Docker:** The context provides mock implementations or direct fetch calls to a remote server.

*   **Key Files:** `app/src/platform/PlatformContext.ts`
*   **Details:** For the implementation of the TypeScript-to-Rust bridge, see [Platform Abstraction Layer](#2.3).

### 4. Global Input and Overlays
Voicebox implements global hotkey capture using the `keytap` crate [tauri/src-tauri/Cargo.toml:63](). This allows users to trigger recording from any application. When active, Tauri manages a specialized transparent window (`DICTATE_WINDOW_LABEL`) [tauri/src-tauri/src/main.rs:23-23]() that displays a floating "pill" UI with specific dimensions [tauri/src-tauri/src/main.rs:24-25]().

## Configuration and Tooling

The Tauri layer is configured via `tauri.conf.json`, which defines the build pipeline, updater endpoints, and security permissions.

| Feature | Configuration Detail | Source |
| :--- | :--- | :--- |
| **Product Name** | `Voicebox` | [tauri/src-tauri/tauri.conf.json:3]() |
| **Version** | `0.5.0` | [tauri/src-tauri/tauri.conf.json:4]() |
| **Sidecar Binaries** | `voicebox-server`, `voicebox-mcp` | [tauri/src-tauri/tauri.conf.json:16]() |
| **Update Endpoint** | GitHub Releases | [tauri/src-tauri/tauri.conf.json:64]() |
| **Server Port** | `17493` | [tauri/src-tauri/src/main.rs:124]() |

### Native Command Mapping
The frontend interacts with the Rust core via several registered modules and window management functions defined in `main.rs`:

| Module/Function | Description | Source |
| :--- | :--- | :--- |
| `hotkey_monitor` | Manages global keyboard chords for dictation. | [tauri/src-tauri/src/main.rs:10]() |
| `ensure_dictate_window` | Idempotent creation of the floating pill overlay. | [tauri/src-tauri/src/main.rs:75]() |
| `check_health` | Verifies the Python server is responding correctly with `HealthResponse`. | [tauri/src-tauri/src/main.rs:175]() |

## Dependency Map

The Tauri layer relies on several critical Rust crates for its native capabilities:
*   `tauri`: The core framework [tauri/src-tauri/Cargo.toml:16]().
*   `cpal`: Cross-platform audio I/O library [tauri/src-tauri/Cargo.toml:26]().
*   `reqwest`: Used for health-checking the Python server [tauri/src-tauri/Cargo.toml:23]().
*   `keytap`: Global keyboard monitoring [tauri/src-tauri/Cargo.toml:63]().
*   `screencapturekit`: macOS system audio capture [tauri/src-tauri/Cargo.toml:31]().

---

**Next Steps:**
*   To understand how the Python process is managed, visit [Server Lifecycle and Sidecar Management](#2.1).
*   To explore the audio processing engine, visit [Native Audio: Capture and Output](#2.2).
*   To see how the React app bridges to these native features, visit [Platform Abstraction Layer](#2.3).

---

