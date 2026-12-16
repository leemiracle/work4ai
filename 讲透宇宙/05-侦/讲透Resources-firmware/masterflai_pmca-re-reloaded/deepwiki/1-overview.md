<!-- source: DeepWiki mcp.deepwiki.com · repo masterflai/pmca-re-reloaded · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [crates/pmca-app/src/analysis/mod.rs](crates/pmca-app/src/analysis/mod.rs)
- [crates/pmca-app/src/drivers.rs](crates/pmca-app/src/drivers.rs)
- [crates/pmca-app/src/tweaks.rs](crates/pmca-app/src/tweaks.rs)
- [docs/images/demo-dark.gif](docs/images/demo-dark.gif)
- [docs/images/demo-light.gif](docs/images/demo-light.gif)

</details>



PMCA-RE RELOADED is a cross-platform desktop toolkit designed to communicate with Sony cameras and imaging devices over plain USB across Windows, macOS, and Linux [README.md:8-9](). Built entirely in Rust with a TypeScript/Tauri front-end and a companion CLI (`pmca-console`), it provides unified access to camera identification, app installation, firmware management, and settings memory manipulation without requiring external vendor tools or Python [README.md:55-56, ARCHITECTURE.md:12-15]().

## System Architecture and Crate Layering

The codebase is organized into modular crates with strict dependency rules: front-ends hold no business logic, platform decisions are performed on byte buffers without requiring connected hardware, and unsafe blocks are strictly isolated to low-level Windows driver assignment modules [ARCHITECTURE.md:38-53].

```mermaid
flowchart TD
    CLI["pmca-cli<br/>(pmca-console)"]
    GUI["pmca-gui<br/>(Tauri + TS)"]
    APP["pmca-app<br/>(use cases)"]
    PLATFORM["pmca-platform<br/>(settings/tweaks)"]
    MARKET["pmca-market<br/>(TLS 1.0/install)"]
    USB["pmca-usb<br/>(nusb / trans)"]
    APK["pmca-apk<br/>(manifests)"]
    CORE["pmca-core<br/>(parsers/crypto)"]
    I18N["pmca-i18n<br/>(Fluent)"]

    CLI --> APP
    GUI --> APP
    CLI --> I18N
    GUI --> I18N
    APP --> PLATFORM
    APP --> MARKET
    APP --> USB
    APP --> APK
    APP --> I18N
    PLATFORM --> CORE
    MARKET --> CORE
    USB --> CORE
```
Sources: [ARCHITECTURE.md:10-36]()

The coordination between front-ends, core application logic (`pmca-app`), platform decision engines (`pmca-platform`), and USB transport drivers (`pmca-usb`) ensures that both the graphical user interface and the command-line utility execute identical core code paths [ARCHITECTURE.md:38-44].

```mermaid
sequenceDiagram
    participant User as User
    participant Frontend as pmca-gui / pmca-cli
    participant App as pmca-app
    participant Platform as pmca-platform
    participant Usb as pmca-usb
    participant Camera as Camera

    User->>Frontend: Invoke Action (e.g. Tweak/Analysis)
    Frontend->>App: Call Use-Case Function + ProgressSink
    App->>Usb: open_service_camera()
    Usb->>Camera: USB Vendor Commands
    App->>Usb: Read Backup / Properties
    App->>Platform: Compute Modifications (Pure)
    Platform-->>App: Serialized Bytes
    App->>Usb: Guarded Write & Read-Back Verification
    App->>Usb: leave_service_mode()
    App-->>Frontend: Report DTO / Error
    Frontend-->>User: Localized Output
```
Sources: [ARCHITECTURE.md:71-91]()

## Sub-Topics and Navigation

For detailed information regarding setup, workspace layout, and safety mechanics, consult the child pages:

- **[Getting Started and Building](#1.1)** — Covers environment prerequisites (Rust, Node 22), workspace layout, cargo/npm build commands, preparation scripts, platform setup, and USB permissions.
- **[Workspace and Crate Layout](#1.2)** — Details the roles of individual crates (`pmca-core`, `pmca-platform`, `pmca-usb`, `pmca-market`, `pmca-apk`, `pmca-app`, `pmca-i18n`, `pmca-cli`, `pmca-gui`) and enforces architectural boundaries.
- **[Safety Model and Release History](#1.3)** — Explains the guarded write pipelines, rollback records, cryptographic key material handling, and highlights architectural evolution through the changelog.

Sources: [README.md:8-76](), [ARCHITECTURE.md:1-141]()

---

