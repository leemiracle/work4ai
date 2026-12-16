# Page: Overview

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

# Page: Getting Started and Building

# Getting Started and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/pmca-gui/package-lock.json](crates/pmca-gui/package-lock.json)
- [crates/pmca-gui/package.json](crates/pmca-gui/package.json)
- [docs/images/demo-dark.gif](docs/images/demo-dark.gif)
- [docs/images/demo-light.gif](docs/images/demo-light.gif)

</details>



## Purpose and Scope

This page details the local development setup, toolchain requirements, workspace layout, build pipelines, and platform-specific USB permission configurations for **PMCA-RE RELOADED**. It provides the technical procedures necessary to compile the Rust workspace, build the Tauri-based web GUI, and configure host environments (Linux, macOS, Windows) for direct USB camera communication.

Sources: [Cargo.toml:1-36](), [crates/pmca-gui/package.json:1-21]()

---

## Prerequisites and Toolchain

Compiling PMCA-RE RELOADED requires a modern Rust toolchain and Node.js environment. 

* **Rust Toolchain**: Edition 2024 is utilized across the workspace. The minimum required Rust version is `1.90`, as specified in the workspace metadata to satisfy Tauri 2.x and cryptographic dependencies [Cargo.toml:28-33]().
* **Node.js**: Version `22.12.0` or higher (or compatible Node versions specified by Rolldown and Vite dependencies) is required to build the frontend assets and run the Tauri CLI [crates/pmca-gui/package-lock.json:43]().

```mermaid
graph TD
    sub5["Host Environment"]
    sub5 -->|Installs| sub6["Rust 1.90+ Edition 2024"]
    sub5 -->|Installs| sub7["Node.js 22.12.0+"]
    sub6 -->|Compiles| sub8["Cargo Workspace Cargo.toml"]
    sub7 -->|Bundles| sub9["Tauri GUI pmca-gui"]
```
Sources: [Cargo.toml:28-33](), [crates/pmca-gui/package-lock.json:43]()

---

## Workspace Layout and Cargo Configuration

The project is structured as a Cargo workspace separating security-critical binary parsers and crypto from frontend application logic and GUI code [Cargo.toml:4-7](). The workspace includes several core crates and explicitly excludes specialized toolchain targets like `fuzz` and `macos-libusb-probe` [Cargo.toml:8-24]().

```mermaid
graph TD
    Root["Cargo.toml Workspace"] --> Core["crates/pmca-core"]
    Root --> I18n["crates/pmca-i18n"]
    Root --> Apk["crates/pmca-apk"]
    Root --> Usb["crates/pmca-usb"]
    Root --> Market["crates/pmca-market"]
    Root --> Platform["crates/pmca-platform"]
    Root --> App["crates/pmca-app"]
    Root --> Cli["crates/pmca-cli"]
    Root --> Sdk["crates/pmca-plugin-sdk"]
    Root --> Gui["crates/pmca-gui"]
```
Sources: [Cargo.toml:8-20](), [crates/pmca-gui/package.json:1-21]()

---

## Build and Development Commands

Building the project involves standard Cargo commands for the backend and npm scripts for the Tauri frontend. 

* **Backend Compilation**:
  * To build all workspace crates in debug mode: `cargo build --workspace`
  * To build optimized release binaries with link-time optimization (`lto = true`, `strip = true`, `codegen-units = 1`): `cargo build --release` [Cargo.toml:74-77]()
* **Frontend and GUI Toolchain**:
  * Install dependencies: `npm install` (executed inside `crates/pmca-gui/`)
  * Run Vite dev server: `npm run dev` [crates/pmca-gui/package.json:8]()
  * Perform TypeScript type checking: `npm run typecheck` [crates/pmca-gui/package.json:9]()
  * Build frontend assets: `npm run build` [crates/pmca-gui/package.json:10]()
  * Invoke Tauri build/dev: `npm run tauri dev` [crates/pmca-gui/package.json:11]()

```mermaid
graph LR
    Cmd1["npm run build"] -->|Typechecks TS| Cmd2["tsc --noEmit"]
    Cmd2 -->|Bundles Assets| Cmd3["vite build"]
    Cargo1["cargo build --release"] -->|Optimizes via Profile| Cargo2["crates/pmca-app"]
```
Sources: [Cargo.toml:74-77](), [crates/pmca-gui/package.json:7-12]()

---

## Linux System Preparation (`scripts/linux-prepare.sh`)

On Linux distributions, direct USB communication with Sony cameras requires appropriate `udev` subsystem rules so that user-space applications can access the USB endpoints without running as root. The repository includes automated preparation steps or helper scripts (such as `scripts/linux-prepare.sh`) to install these permission rules.

```mermaid
graph TD
    LinuxPrep["scripts/linux-prepare.sh"] -->|Generates| UdevRule["/etc/udev/rules.d/51-sony-pmca.rules"]
    UdevRule -->|Reloads Rules| UdevControl["udevadm control --reload-rules"]
    UdevControl -->|Triggers Changes| UdevTrigger["udevadm trigger"]
```
Sources: [README.md:65-70]()

---

## Platform Setup and Permissions

Platform-specific drivers and permissions govern how `pmca-usb` interacts with connected hardware:

* **Linux**: Relies on `udev` rules configured via `scripts/linux-prepare.sh` to grant non-root access to Sony MTP, mass-storage, and service mode interfaces.
* **macOS**: Uses `nusb` backends and native IOUSBHost/IOUSBLib device capture routines. No external kernel extensions are required.
* **Windows**: Relies on WinUSB binding via the `winusb_install` module. When raw USB control is needed (such as during service or updater modes), temporary signed driver packages or WinUSB bindings are dynamically managed to avoid manual Zadig configurations.

```mermaid
graph TD
    PlatformSetup["pmca-usb Transports"] -->|Linux| LinuxSub["udev Rules /dev/bus/usb"]
    PlatformSetup -->|macOS| MacSub["IOUSBHost / NUSBCapture"]
    PlatformSetup -->|Windows| WinSub["WinUSB Binding winusb_install"]
```
Sources: [README.md:65-70](), [Cargo.toml:8-20]()

---

# Page: Workspace and Crate Layout

# Workspace and Crate Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [THIRD-PARTY.md](THIRD-PARTY.md)
- [crates/pmca-app/src/lib.rs](crates/pmca-app/src/lib.rs)

</details>



## Purpose and Scope
This page details the structural layout of the `pmca-re-reloaded` Rust workspace [Cargo.toml:8-25](). It defines the architectural responsibilities of each crate, outlining how code is separated into security-critical, hardware-independent core modules, transport-specific USB and market protocol drivers, application orchestration layers, and front-end interfaces.

Sources: [Cargo.toml:1-35]()

---

## Workspace Crate Roles

The workspace is organized into focused crates to isolate security-critical and hardware-independent logic (such as binary parsing and cryptography) from hardware I/O and user interface code. 

```
+-----------------------------------------------------------------+
|                       Front-Ends Layer                          |
|     [pmca-cli] (crates/pmca-cli)    [pmca-gui] (src-tauri)      |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                    Application Orchestration                    |
|                [pmca-app] (crates/pmca-app)                     |
+-----------------------------------------------------------------+
          |                      |                      |
          v                      v                      v
+------------------+   +------------------+   +------------------+
| Protocol / I/O   |   | Parsing / Crypto |   | Localization     |
| [pmca-usb]       |   | [pmca-core]      |   | [pmca-i18n]      |
| [pmca-market]    |   | [pmca-apk]       |   | [pmca-platform]  |
| [pmca-plugin-sdk]|   | [pmca-market]    |   |                  |
+------------------+   +------------------+   +------------------+
```

### Crate Breakdown
* **`pmca-core`**: Houses binary parsers, cryptography, firmware structure analysis, and file format decoders (such as backup images, camset configurations, and usage logs). It operates completely independently of USB hardware.
* **`pmca-platform`**: Handles OS-specific routines, process elevation checks, and environment configurations.
* **`pmca-usb`**: Manages Sony camera enumeration, transport modes (Mass Storage, MTP, Service, Updater), and low-level bulk data transfers via backend drivers like `nusb`.
* **`pmca-market`**: Implements the local install server, TLS 1.0 compatibility layer for legacy camera firmware, and community store client requests [Cargo.toml:60-62]().
* **`pmca-apk`**: Inspects Android Package files (`.apk`), validates headers, and handles signature verification.
* **`pmca-app`**: Provides shared use-case logic and orchestration between front-ends and backend drivers [crates/pmca-app/src/lib.rs:1-12](). It exposes platform-agnostic DTOs [crates/pmca-app/src/lib.rs:12-14](), progress callbacks, and error definitions [crates/pmca-app/src/lib.rs:97-153]().
* **`pmca-i18n`**: Provides localization support utilizing the Fluent localization system across multiple locales.
* **`pmca-plugin-sdk`**: Defines plugin manifests (`.pmcaplugin`), Ed25519 signing structures, and `wasmi` sandbox execution parameters.
* **`pmca-cli`**: Implements the `pmca-console` command-line interface, parsing arguments via `clap` and invoking `pmca-app` routines.
* **`pmca-gui` / Tauri Shell (`src-tauri`)**: Bridges backend operations with the TypeScript frontend web view via Tauri command handlers.

Sources: [Cargo.toml:8-25](), [crates/pmca-app/src/lib.rs:1-45]()

---

## Dependency Rules and Architectural Layering

The codebase enforces strict unidirectional dependency rules to prevent circular references and maintain a clean separation of concerns:

1. **Downward Dependency Flow**: Higher-level crates (`pmca-cli`, Tauri backend, `pmca-app`) may depend on lower-level domain crates (`pmca-usb`, `pmca-core`, `pmca-apk`, `pmca-market`), but lower-level crates must never depend on application orchestration or front-ends.
2. **Core Isolation**: `pmca-core` and `pmca-i18n` sit at the base of the dependency tree. They contain no references to USB devices, GUI frameworks, or command-line parsers, enabling fast compilation and isolated unit testing.
3. **Front-End Equality**: Both the CLI (`pmca-console`) and GUI (`pmca-gui`) consume `pmca-app` uniformly. Business logic, error recovery actions, and data transformations reside exclusively inside `pmca-app` rather than duplicate implementations in front-end wrappers [crates/pmca-app/src/lib.rs:8-12]().

Sources: [Cargo.toml:8-25](), [crates/pmca-app/src/lib.rs:1-15]()

---

## Code Entity Space Mapping

The following diagram bridges natural language concepts of crate roles to concrete code entities, structs, and modules defined within the workspace.

```mermaid
graph TD
    subgraph "Front-Ends"
        CLI["pmca-cli (crates/pmca-cli)"]
        GUI["pmca-gui (src-tauri)"]
    end

    subgraph "Application Layer"
        APP["pmca-app (crates/pmca-app)"]
        ERR["pmca_app::Error [crates/pmca-app/src/lib.rs]"]
        SINK["pmca_app::ProgressSink"]
    end

    subgraph "Domain & Protocol Crates"
        USB["pmca-usb (crates/pmca-usb)"]
        MARKET["pmca-market (crates/pmca-market)"]
        APK["pmca-apk (crates/pmca-apk)"]
        CORE["pmca-core (crates/pmca-core)"]
    end

    CLI -->|Calls Use-Cases| APP
    GUI -->|Invokes Tauri Commands| APP
    APP -->|Returns DTOs / Errors| ERR
    APP -->|Emits Events| SINK
    APP -->|Enumerates Devices| USB
    APP -->|Spawns Install Server| MARKET
    APP -->|Inspects Packages| APK
    APP -->|Parses Binaries| CORE
```

Sources: [Cargo.toml:8-20](), [crates/pmca-app/src/lib.rs:52-153]()

---

# Page: Safety Model and Release History

# Safety Model and Release History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [crates/pmca-app/src/analysis/reference.rs](crates/pmca-app/src/analysis/reference.rs)
- [crates/pmca-app/src/backup.rs](crates/pmca-app/src/backup.rs)

</details>



This wiki page covers the safety mechanisms, guarded write pipelines, rollback tracking, key material validation, and feature evolution history of `pmca-re-reloaded`. It details how destructive operations on Sony camera flash storage are prevented, verified, and rolled back in the event of interruption.

---

## 1. Guarded Write Pipeline and Verification

The application enforces a strict write pipeline before any modification is persisted to the camera's internal flash memory. This is exemplified in the backup restore and tweak write implementations [crates/pmca-app/src/backup.rs:112-149]().

When a user initiates a write operation (such as restoring a `Backup.bin` image or applying a direct patch), the system executes a multi-stage validation and safety protocol:
1. **Validation**: The payload is parsed via `BackupPatch::new()` [crates/pmca-app/src/backup.rs:118]() to inspect structural integrity and layout headers.
2. **Key Binding Verification**: The camera key derived from the patch must match the connected camera's identity signature [crates/pmca-app/src/backup.rs:119-133]().
3. **Safety Snapshot**: Before writing, the current backup preset data is read from the camera and a local safety copy is persisted via `tweaks::save_original()` [crates/pmca-app/src/backup.rs:134]().
4. **Staged Write & Readback**: The payload is sent to the camera via `SenserCamera::set_backup_preset_data()` [crates/pmca-app/src/backup.rs:137](). Immediately afterward, the image is read back using `get_backup_preset_data(true)` [crates/pmca-app/src/backup.rs:138]() and verified byte-for-byte against the written buffer [crates/pmca-app/src/backup.rs:139-143]().
5. **Flash Persistence**: Only after verification succeeds does the host invoke `SenserCamera::save_backup(0)` [crates/pmca-app/src/backup.rs:144]() to commit the state to non-volatile flash.

```mermaid
graph TD
    sub5[""BackupRestoreOutcome""]
    sub4[""save_backup(0)""]
    sub3[""get_backup_preset_data(true)""]
    sub2[""set_backup_preset_data()""]
    sub1[""save_original()""]
    start[""restore()""] --> check[""BackupPatch::new()""]
    check --> match[""camera_key() match?""]
    match -- No --> err1[""Error: backup-other-camera""]
    match -- Yes --> sub1
    sub1 --> sub2
    sub2 --> sub3
    sub3 --> verify{"verified ok?"}
    verify -- No --> err2[""Error: tweaks-write-failed""]
    verify -- Yes --> sub4
    sub4 --> sub5

    classDef default font-family:monospace;
```
*Diagram 1: Guarded restore write pipeline controlling state transitions from `restore()` to flash commit.*

Sources: `crates/pmca-app/src/backup.rs`

---

## 2. Rollback Records and State Preservation

To handle unexpected session disruptions, loss of USB connectivity, or user-aborted workflows, the codebase implements automated rollback record generation. For instance, in reference check workflows [crates/pmca-app/src/analysis/reference.rs:1-15](), write tests append a dedicated suffix (`ROLLBACK_SUFFIX = "-reference"` [crates/pmca-app/src/analysis/reference.rs:22]()) to isolation keys, ensuring rollback states never collide with standard tweak operations or discovery runs.

If an operation is interrupted after staging changes but before committing or restoring the original value, the pending record remains stored. Upon subsequent application startup, pending rollback sequences are evaluated and can be automatically reversed or presented to the user for recovery.

```mermaid
graph TD
    refState[""ReferenceState""] --> checkRun[""ReferenceCheck::check()""]
    checkRun --> writeTest[""WriteTest""]
    writeTest --> suffix[""ROLLBACK_SUFFIX = -reference""]
    suffix --> persist[""Pending State Registry""]
    persist --> restart[""Application Restart""]
    restart --> recovery[""restore_pending_reference()""]

    classDef default font-family:monospace;
```
*Diagram 2: Rollback record generation and recovery path during reference write tests.*

Sources: `crates/pmca-app/src/analysis/reference.rs`, `crates/pmca-app/src/backup.rs`

---

## 3. Key Material Handling and Model Binding

To prevent cross-model flash corruption—such as writing an ILCE-7RM4 backup image onto an ILCE-7CR—the platform enforces strict model binding. 

The application reads the unique camera identifier via `direct::camera_key(&patch)` [crates/pmca-app/src/backup.rs:119]() and compares it against the live camera's reported signature (`direct::camera_key(&current_patch)` [crates/pmca-app/src/backup.rs:127]()). If a mismatch is detected, the pipeline halts immediately, returning a localized `backup-other-camera` error alongside the model name extracted via `pmca_platform::identity::list(&patch)` [crates/pmca-app/src/backup.rs:152-158]().

Sources: `crates/pmca-app/src/backup.rs`, `crates/pmca-app/src/analysis/reference.rs`

---

## 4. Feature Evolution and Changelog Highlights

The project follows Semantic Versioning (`SemVer`) and maintains a chronological record of changes in `CHANGELOG.md`. Major evolutionary milestones include:

- **v1.12.0**: Introduced the *Projects* page under *Applications* for tracking independent community repositories (`pmca-project.yaml`), a *Diagnosis* page under *Maintenance* displaying usage logs and Windows service checks, and enhanced `pmca-console print-camset` support for analyzing `CAMSET*.DAT` card configuration files [CHANGELOG.md:16-51]().
- **v1.11.0**: Addressed critical macOS transport bugs where unmounting mass-storage volumes lagged behind kernel disk driver release, and lifted artificial size restrictions on camera backup images exceeding 1 MB [CHANGELOG.md:111-126]().
- **USB and macOS Capture Enhancements**: Transitioned from strict control request retries on USB stalls to robust handling of camera service mode entry states [CHANGELOG.md:107-110]().

Sources: `CHANGELOG.md`

---

# Page: USB and Device Communication (pmca-usb)

# USB and Device Communication (pmca-usb)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/macos-probe.yml](.github/workflows/macos-probe.yml)
- [crates/pmca-usb/Cargo.toml](crates/pmca-usb/Cargo.toml)
- [crates/pmca-usb/examples/macos_probe.rs](crates/pmca-usb/examples/macos_probe.rs)
- [crates/pmca-usb/src/discovery.rs](crates/pmca-usb/src/discovery.rs)
- [crates/pmca-usb/src/lib.rs](crates/pmca-usb/src/lib.rs)
- [crates/pmca-usb/src/mtp.rs](crates/pmca-usb/src/mtp.rs)

</details>



## Purpose and Scope

The `pmca-usb` crate serves as the hardware-integration and transport layer for PMCA-RE RELOADED, sitting directly on top of the hardware-independent `pmca-core` [crates/pmca-usb/Cargo.toml:10-10]. It handles low-level USB communication, device discovery, protocol framing (Mass-Storage, PTP/MTP, SCSI pass-through, and vendor-specific service protocols), and platform-specific driver binding (such as `winusb` on Windows and `IOUSBHost` captures on macOS).

As a parent page, this section outlines the high-level architecture of device communication. For in-depth technical specifications, implementation internals, and troubleshooting guides, refer to the individual child pages linked below.

```mermaid
graph TD
    A["FrontendClient"] --> B["CameraDiscovery"]
    B --> C["CameraMode"]
    C -->|MassStorage| D["MscDevice"]
    C -->|Mtp| E["MtpDevice"]
    C -->|Updater| F["SonyUpdaterCamera"]
    C -->|AppInstall| G["AppInstallCamera"]
    C -->|Senser| H["SenserDevice"]

    subcode["Code Entities"]
    style subcode fill:none,stroke:none
    classDef file fill:#f9f,stroke:#333,stroke-width:1px;
    
    B:::file
    D:::file
    E:::file
    F:::file
    G:::file
    H:::file
```
*Sources: [crates/pmca-usb/src/discovery.rs:11-23](), [crates/pmca-usb/src/lib.rs:55-88]()*

---

## 2.1. Device Discovery and Modes

Sony cameras expose distinct operating states depending on user actions, camera menus, or connection triggers. The discovery subsystem identifies attached hardware by querying USB vendor/product IDs and inspecting interface classes or OS driver bindings [crates/pmca-usb/src/discovery.rs:115-132].

The detected state is mapped to the `CameraMode` enum, which distinguishes between Mass-Storage, MTP, Firmware Updater, Application Install, and Vendor-Specific Senser modes [crates/pmca-usb/src/discovery.rs:27-40]. Discovery routines continuously poll or enumerate available USB devices to establish a session, handling timeout buffers and waiting states when a camera rests at its USB connection prompt [crates/pmca-usb/src/discovery.rs:105-109].

For comprehensive details on enumeration algorithms, candidate filtering, and mode-switching logic, see [Device Discovery and Modes](#2.1).

*Sources: [crates/pmca-usb/src/discovery.rs:1-158]()*

---

## 2.2. nusb Backend and macOS Capture

Low-level communication relies on the pure-Rust cross-platform `nusb` library, encapsulated behind the `UsbBackend` trait [crates/pmca-usb/Cargo.toml:17-17, crates/pmca-usb/src/lib.rs:11-14]. This abstraction allows protocol code to execute identically against physical endpoints or in-memory mock structures (`MockBackend`) during test cycles [crates/pmca-usb/src/lib.rs:11-14].

On macOS, standard mass-storage cameras are claimed automatically by the operating system's disk drivers, blocking direct userspace bulk endpoint access. The `macos_capture` module leverages `IOUSBHost` and `IOUSBLib` frameworks to capture the device from system drivers (requiring root elevation) and expose raw interfaces [crates/pmca-usb/src/lib.rs:37-39].

```mermaid
graph TD
    subgraph PlatformLayer["Platform Layer"]
        A["NusbBackend"] -->|CrossPlatform| B["nusb"]
        C["MacOSCapture"] -->|IOKit| D["IOUSBHost"]
    end
    
    subgraph Abstraction["Transport Abstraction"]
        B --> E["UsbBackend"]
        D --> E
    end

    classDef default stroke:#333,stroke-width:1px;
```
*Sources: [crates/pmca-usb/src/lib.rs:11-39](), [crates/pmca-usb/src/nusb_backend.rs:1-50]*

For deep dives into backend initialization, bulk transfer queues, `Link` abstractions, and macOS diagnostics, see [nusb Backend and macOS Capture](#2.2).

*Sources: [crates/pmca-usb/src/lib.rs:11-50](), [crates/pmca-usb/Cargo.toml:14-57]()*

---

## 2.3. Protocols: MSC, SCSI, Senser and Updater

Once a transport backend is bound, data is framed according to device mode specifications. Mass-storage devices use Bulk-Only Transport (CBW/CSW framing) via `msc` [crates/pmca-usb/src/lib.rs:15-16], while firmware updater routines and windows environments utilize SCSI pass-through direct commands to bypass OS storage restrictions [crates/pmca-usb/src/lib.rs:23-27].

PTP/MTP protocols coordinate container headers and parameters for session management [crates/pmca-usb/src/mtp.rs:1-5], tunneling application-installation handshakes and vendor-specific "senser" service payloads [crates/pmca-usb/src/lib.rs:18-20,75-76].

For detailed protocol structures, command codes, byte packing schemas, and payload handlers, see [Protocols: MSC, SCSI, Senser and Updater](#2.3).

*Sources: [crates/pmca-usb/src/lib.rs:15-32](), [crates/pmca-usb/src/mtp.rs:1-74]*

---

## 2.4. Windows Driver Handling (WinUSB)

Windows natively binds camera storage interfaces to `USBSTOR` and MTP interfaces to `WUDFWpdMtp`, which deny raw endpoint access required by service and updater modes [crates/pmca-usb/src/lib.rs:28-36]. 

The `winusb_install` module automates the temporary binding of WinUSB drivers to target interfaces [crates/pmca-usb/src/lib.rs:33-36]. It deploys temporary signed driver packages, manages registry bindings, executes sweeps, and cleans up configurations post-operation (substituting legacy manual tools like Zadig) [crates/pmca-usb/src/lib.rs:33-36]. Additionally, `wpd` facilitates alternative MTP operations without altering system drivers [crates/pmca-usb/src/lib.rs:28-32].

```mermaid
graph TD
    A["WindowsDevice"] -->|CheckDriver| B{"Is Usbstor / Wpd?"}
    B -->|Yes| C["winusb_install"]
    C -->|InstallPackage| D["WinUSB Driver Binding"]
    D --> E["Service / Updater Execution"]
    E --> F["Cleanup & Restore Original Driver"]

    classDef default stroke:#333,stroke-width:1px;
```
*Sources: [crates/pmca-usb/src/lib.rs:28-36](), [crates/pmca-usb/src/winusb_install.rs:1-50]*

For implementation specifics on driver installation helpers, catalog verification, unbinding logic, and WPD integration, see [Windows Driver Handling (WinUSB)](#2.4).

*Sources: [crates/pmca-usb/src/lib.rs:28-44](), [crates/pmca-usb/Cargo.toml:19-45]*

---

# Page: Device Discovery and Modes

# Device Discovery and Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/macos-probe.yml](.github/workflows/macos-probe.yml)
- [crates/pmca-usb/Cargo.toml](crates/pmca-usb/Cargo.toml)
- [crates/pmca-usb/examples/macos_probe.rs](crates/pmca-usb/examples/macos_probe.rs)
- [crates/pmca-usb/src/discovery.rs](crates/pmca-usb/src/discovery.rs)
- [crates/pmca-usb/src/lib.rs](crates/pmca-usb/src/lib.rs)
- [crates/pmca-usb/src/mtp.rs](crates/pmca-usb/src/mtp.rs)

</details>



This page details the implementation of Sony camera hardware enumeration, operating mode detection, and transport selection within the `pmca-usb` crate. It covers how connected USB devices are filtered, classified into distinct camera operating states (`CameraMode`), and mapped to appropriate protocol drivers across platforms.

---

## 1. Camera Operating Modes (`CameraMode`)

The `pmca-usb` crate defines a unified classification model for connected Sony devices through the `CameraMode` enum [crates/pmca-usb/src/discovery.rs:27-40](). Front-ends map these modes to stable string identifiers using `CameraMode::id()` [crates/pmca-usb/src/discovery.rs:44-54]().

| `CameraMode` Variant | Stable ID (`id()`) | Transport / Driver Stack | Description |
| :--- | :--- | :--- | :--- |
| `CameraMode::MassStorage` | `"mass-storage"` | MSC (`msc`), SCSI Pass-through [crates/pmca-usb/src/lib.rs:23-27]() | Standard mass-storage mode speaking the Sony external-command protocol. |
| `CameraMode::Mtp` | `"mtp"` | MTP (`mtp`), WPD on Windows [crates/pmca-usb/src/lib.rs:28-32]() | PTP/MTP image-transfer mode speaking Sony external commands. |
| `CameraMode::Updater` | `"updater"` | SCSI Pass-through [crates/pmca-usb/src/lib.rs:23-27](), Vendor Updater | Firmware update mode. Raw bulk endpoints reject standard WinUSB; SCSI pass-through required on Windows. |
| `CameraMode::AppInstall` | `"app-install"` | App Install Proxy (`app_install`), WPD | PTP/MTP mode tunneling TLS traffic to the local installation server for application deployment. |
| `CameraMode::Senser` | `"service"` | Senser Service Protocol (`senser`) | Vendor-specific service mode used for low-level diagnostics and custom writes. |
| `CameraMode::Unknown` | `"unknown"` | Unclaimed / Generic USB | Sony device whose interface descriptors or product IDs cannot be definitively classified. |

### Data Structures

Discovered devices are wrapped alongside their detected mode in `DetectedCamera`, and identity reports are gathered into `CameraInfoReport` [crates/pmca-usb/src/discovery.rs:56-80]():

```rust
pub struct DetectedCamera {
    pub device: DiscoveredDevice,
    pub mode: CameraMode,
}

pub struct CameraInfoReport {
    pub mode: String,
    pub model_name: Option<String>,
    pub model_code: Option<String>,
    pub serial: Option<String>,
    pub firmware: Option<String>,
    pub lens: Option<String>,
}
```

Sources: `crates/pmca-usb/src/discovery.rs:25-80`

---

## 2. Enumeration and Device Filtering Pipeline

Because Sony shares a single USB Vendor ID (VID) with consumer peripherals such as game controllers, headsets, and mice, the discovery layer applies strict filtering criteria before evaluating a device [crates/pmca-usb/src/discovery.rs:110-137]().

### Candidate Filtering Logic

The function `is_camera_candidate_from` evaluates interface class codes and OS-bound drivers to discard non-camera peripherals [crates/pmca-usb/src/discovery.rs:122-132]():

```rust
const CAMERA_CAPABLE_DRIVERS: [&str; 5] = ["usbstor", "usbccgp", "winusb", "libusbk", "wudfwpdmtp"];
```

1. **Interface Class Inspection**: If interface descriptors are present, the device must announce at least one relevant USB class code (`class::MSC`, `class::PTP`, or `class::VENDOR_SPECIFIC`) [crates/pmca-usb/src/discovery.rs:123-127]().
2. **OS Driver Binding Fallback**: On operating systems or configurations where interface descriptors are hidden (e.g., Windows devices bound directly to `USBSTOR`), the bound driver name must match `CAMERA_CAPABLE_DRIVERS` [crates/pmca-usb/src/discovery.rs:128-131]().

### Waiting State Detection

When a camera is switched off and charging, or prompting the user to select a USB connection mode on its physical display, its product ID may vary while its product string remains constant. The constants `WAITING_CAMERA_NAMES` identify these unconfigured states [crates/pmca-usb/src/discovery.rs:89-98]():

```rust
const WAITING_CAMERA_NAMES: [&str; 2] = ["USB Bus-powered Device", "USB Charger"];
```

To prevent premature timeouts while users interact with the physical camera display, discovery grants an extended patience threshold (`WAITING_PATIENCE = 240` polls at half-second intervals) [crates/pmca-usb/src/discovery.rs:107-108]().

```mermaid
graph TD
    A["list_sony_devices"] --> B["DiscoveredDevice"]
    B --> C{"is_camera_candidate"}
    C -- "No" --> D["Discard Device"]
    C -- "Yes" --> E["detect_mode"]
    E --> F{"Interface Classes & Driver"}
    F -- "MSC / Composite" --> G["CameraMode::MassStorage"]
    F -- "PTP / MTP" --> H{"App Install Check"}
    H -- "App Install Active" --> I["CameraMode::AppInstall"]
    H -- "Standard MTP" --> J["CameraMode::Mtp"]
    F -- "Vendor Specific" --> K["CameraMode::Senser"]
    F -- "Updater PID Match" --> L["CameraMode::Updater"]
    F -- "Waiting Product Name" --> M["CameraMode::Unknown (Waiting)"]
```
Sources: `crates/pmca-usb/src/discovery.rs:89-158`, `crates/pmca-usb/src/lib.rs:90-98`

---

## 3. Protocol Layers and Transport Abstraction

Once a device is discovered and classified, commands are dispatched over transport abstractions defined in `pmca-usb`.

### Transport Traits and MTP Framing

The core transport trait `UsbBackend` handles primitive bulk `read`, `write`, and `reset` operations [crates/pmca-usb/src/lib.rs:11-14](). Building upon this, `MtpDevice` implements the `PtpCommands` trait, processing 12-byte little-endian PTP container headers and 32-bit command parameters [crates/pmca-usb/src/mtp.rs:1-74]():

```rust
pub trait PtpCommands {
    fn send_command(&mut self, code: u16, args: &[u32]) -> Result<u16>;
    fn send_write_command(&mut self, code: u16, args: &[u32], data: &[u8]) -> Result<u16>;
    fn send_read_command(&mut self, code: u16, args: &[u32]) -> Result<(u16, Vec<u8>)>;
    fn send_read_command_opt(&mut self, code: u16, args: &[u32]) -> Result<(u16, Vec<u8>)>;
}
```

```mermaid
graph LR
    subcode["Code Entity Space"]
    A["UsbBackend"] --> B["MtpDevice"]
    B --> C["PtpCommands"]
    C --> D["SonyExtCmdCamera"]
    C --> E["AppInstallCamera"]
    
    F["WpdDevice"] --> C
    G["MockBackend"] --> A
```
Sources: `crates/pmca-usb/src/mtp.rs:60-74`, `crates/pmca-usb/src/lib.rs:11-14`

---

## 4. Platform-Specific Drivers and Handling

Platform restrictions require specialized handling for raw USB access:

* **Windows WinUSB & WPD**: Cameras in MTP or application-install mode are claimed by the in-box `WUDFWpdMtp` driver, which denies raw endpoint access. The `wpd` module reaches them through COM-based Windows Portable Devices interfaces [crates/pmca-usb/src/lib.rs:28-32](). For mass-storage and service modes, `winusb_install` temporarily binds WinUSB to the device, removing the need for manual Zadig steps [crates/pmca-usb/src/lib.rs:33-36]().
* **Windows SCSI Pass-Through**: Firmware updater mode rejects standard WinUSB bulk-only transfers; `scsi_passthrough` communicates directly with the OS `USBSTOR` stack via `IOCTL_SCSI_PASS_THROUGH_DIRECT` [crates/pmca-usb/src/lib.rs:23-27]().
* **macOS Capture**: Mass-storage interfaces captured from the system disk driver require root privileges via the IOUSBHost framework [crates/pmca-usb/src/lib.rs:37-39](). Diagnostic validation is provided by the `macos_probe` example binary [crates/pmca-usb/examples/macos_probe.rs:1-9]().

Sources: `crates/pmca-usb/src/lib.rs:23-50`, `crates/pmca-usb/examples/macos_probe.rs:1-10`, `.github/workflows/macos-probe.yml:1-56`

---

# Page: nusb Backend and macOS Capture

# nusb Backend and macOS Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/macos-libusb-probe.yml](.github/workflows/macos-libusb-probe.yml)
- [crates/pmca-usb/examples/probe_senser_mtp.rs](crates/pmca-usb/examples/probe_senser_mtp.rs)
- [crates/pmca-usb/src/macos_capture.rs](crates/pmca-usb/src/macos_capture.rs)
- [crates/pmca-usb/src/macos_capture/iokit_usb.rs](crates/pmca-usb/src/macos_capture/iokit_usb.rs)
- [crates/pmca-usb/src/macos_capture/probe.rs](crates/pmca-usb/src/macos_capture/probe.rs)
- [crates/pmca-usb/src/nusb_backend.rs](crates/pmca-usb/src/nusb_backend.rs)
- [macos-libusb-probe/Cargo.toml](macos-libusb-probe/Cargo.toml)
- [macos-libusb-probe/src/main.rs](macos-libusb-probe/src/main.rs)

</details>



## Purpose and Scope
This page details the hardware USB communication layer in `pmca-usb`, focusing on the pure-Rust `nusb` backend (`NusbBackend`), the `UsbBackend` link abstraction, bulk transfer mechanisms, and specialized macOS device capture routines using `IOUSBHost`, `IOUSBLib`, and diagnostic probes.

Sources: [`crates/pmca-usb/src/nusb_backend.rs:1-12`](), [`crates/pmca-usb/src/macos_capture.rs:1-19`](), [`crates/pmca-usb/src/macos_capture/iokit_usb.rs:1-29`]()

---

## 1. The `nusb` Backend and Device Discovery

The `nusb` backend provides a pure-Rust, cross-platform USB interface compiled under the `hardware` feature flag. It avoids unsafe platform code within the crate by delegating to the safe `nusb` crate abstractions.

### Key Data Structures and Functions
* `DiscoveredDevice`: Wraps `nusb::DeviceInfo` with vendor ID, product ID, and device-level class descriptors [`crates/pmca-usb/src/nusb_backend.rs:28-38`].
* `BulkInterface`: Represents a claimed bulk interface with its `interface_number`, `ep_in`, and `ep_out` addresses [`crates/pmca-usb/src/nusb_backend.rs:41-49`].
* `BulkEndpoints`: Collects all bulk IN and OUT endpoints in descriptor order, supporting multi-endpoint interfaces like the vendor-specific "senser" service [`crates/pmca-usb/src/nusb_backend.rs:51-63`].
* `list_sony_devices()`: Enumerates connected USB devices filtering specifically for Sony vendor ID (`0x054c`) [`crates/pmca-usb/src/nusb_backend.rs:65-79`].
* `find_bulk_interface()`: Scans active configurations for an interface matching a specified class with valid bulk IN/OUT endpoints [`crates/pmca-usb/src/nusb_backend.rs:83-117`].
* `DEFAULT_TIMEOUT`: Configured to 5 seconds to prevent stalled endpoints from blocking `block_on` indefinitely [`crates/pmca-usb/src/nusb_backend.rs:21-25`].

### Device Discovery and nusb Backend Architecture

```mermaid
graph TD
    A["list_sony_devices"] --> B["nusb::list_devices"]
    B --> C["Filter SONY_ID_VENDOR 0x054c"]
    C --> D["DiscoveredDevice"]
    D --> E["interface_classes"]
    D --> F["NusbBackend::open_class"]
    F --> G["find_bulk_interface"]
    G --> H["BulkInterface"]
    H --> I["UsbBackend Read/Write Operations"]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [`crates/pmca-usb/src/nusb_backend.rs:1-117`]()

---

## 2. macOS Device Capture Mechanisms

On macOS, mass-storage cameras are held exclusively by the system's disk driver, which prevents standard user-client access via `nusb` or `libusb`. To bypass this restriction, the codebase implements two distinct capture strategies depending on the macOS version and framework capability: `IOUSBHost` device capture and `IOUSBLib` seizure.

### IOUSBHost Framework Integration
The `macos_capture` module utilizes the `IOUSBHost` framework via the Objective-C runtime (`objc_msgSend`) to issue device capture options [`crates/pmca-usb/src/macos_capture.rs:1-19`, `67-74`]:
* `HostInterface`: Manages the captured device handle, opened interfaces, and endpoint pipes [crates/pmca-usb/src/macos_capture.rs:167-175].
* `INIT_DEVICE_CAPTURE`: The initialization option (`IOUSBHostObjectInitOptionsDeviceCapture`) that terminates competing kernel drivers [`crates/pmca-usb/src/macos_capture.rs:45-46`].
* `wait_quiet()`: Monitors registry state via `IOServiceWaitQuiet` to ensure device stabilization after capture or release [`crates/pmca-usb/src/macos_capture.rs:97-113`].

### IOUSBLib Fallback Path
To handle environments where `IOUSBHost` encounters user client limits on specific interfaces, `iokit_usb.rs` ports the legacy `IOUSBLib` path [`crates/pmca-usb/src/macos_capture/iokit_usb.rs:1-29`]:
1. Opens the device via `USBDeviceOpenSeize` [`crates/pmca-usb/src/macos_capture/iokit_usb.rs:11()`].
2. Re-enumerates with `CAPTURE_DEVICE_MASK` (`0x40000000`) to detach kernel drivers without resetting bus topology [`crates/pmca-usb/src/macos_capture/iokit_usb.rs:62-65`].
3. Claims the mass-storage interface (`USBInterfaceOpen`) for bulk pipe reads and writes [`crates/pmca-usb/src/macos_capture/iokit_usb.rs:16-17()`].

### macOS Capture and USB Communication Flow

```mermaid
graph TD
    A["HostInterface::capture"] --> B["IOServiceGetMatchingService"]
    B --> C["IOUSBHostObjectInitOptionsDeviceCapture"]
    C --> D["Terminate Kernel Drivers"]
    D --> E["WaitQuiet Registry Stabilization"]
    E --> F["Open Pipes by Endpoint Address"]
    F --> G["Execute Bulk Transfers"]
    G --> H["HostInterface::surrender / Drop"]
    H --> I["Device Reset & Re-match Drivers"]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [`crates/pmca-usb/src/macos_capture.rs:1-175`](), [`crates/pmca-usb/src/macos_capture/iokit_usb.rs:1-29`]()

---

## 3. Diagnostic Probes and Exploratory Shells

The package includes diagnostic utilities and test probes to evaluate hardware behavior under various USB modes and OS constraints.

### Diagnostic Probes
* `macos_capture::probe`: Interactively guides users through device connection modes (Auto, Mass Storage, MTP), executing test transfers and generating a sanitized report (`pmca-macos-probe.txt`) [`crates/pmca-usb/src/macos_capture/probe.rs:1-78`, `112-130`].
* `pmca-libusb-probe`: A standalone workspace crate (`macos-libusb-probe/`) statically linking `rusb` ("vendored") to verify whether official libusb can seize mass-storage endpoints independently of `IOUSBHost` [`macos-libusb-probe/Cargo.toml:1-17`, `macos-libusb-probe/src/main.rs:1-19`].
* `probe_senser_mtp`: Evaluates direct service mode transitions from MTP mode rather than mass storage by sending authentication handshakes across PTP endpoints [`crates/pmca-usb/examples/probe_senser_mtp.rs:1-22`].

Sources: [`crates/pmca-usb/src/macos_capture/probe.rs:1-78`](), [`macos-libusb-probe/Cargo.toml:1-17`](), [`crates/pmca-usb/examples/probe_senser_mtp.rs:1-33`]()

---

# Page: Protocols: MSC, SCSI, Senser and Updater

# Protocols: MSC, SCSI, Senser and Updater

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pmca-app/src/firmware.rs](crates/pmca-app/src/firmware.rs)
- [crates/pmca-app/src/service_mode.rs](crates/pmca-app/src/service_mode.rs)
- [crates/pmca-usb/examples/probe_senser_charger.rs](crates/pmca-usb/examples/probe_senser_charger.rs)
- [crates/pmca-usb/src/msc.rs](crates/pmca-usb/src/msc.rs)
- [crates/pmca-usb/src/scsi_passthrough.rs](crates/pmca-usb/src/scsi_passthrough.rs)
- [crates/pmca-usb/src/senser.rs](crates/pmca-usb/src/senser.rs)

</details>



## Purpose and Scope
This section details the low-level USB protocols and transport mechanisms used by `pmca-re-reloaded` to communicate with Sony cameras across different device operating modes. This includes the Mass-Storage Bulk-Only Transport (BBB) driver, the Windows SCSI pass-through kernel layer, the vendor-specific Senser service protocol with its cryptographic handshake, and the Firmware Updater protocol modules.

---

## 1. USB Mass-Storage Bulk-Only Transport (MSC / BBB)

The Mass-Storage Bulk-Only Transport (BBB) module provides generic SCSI command encapsulation over standard USB bulk endpoints. It manages the transmission of a 31-byte Command Block Wrapper (CBW), handles optional data transfer phases, and reads a 13-byte Command Status Wrapper (CSW).

Key structures and logic within the MSC module include:
* `MscDevice`: Encapsulates a USB backend `B`, bulk input/output endpoint addresses, and sequence tags [crates/pmca-usb/src/msc.rs:103-108]().
* `build_cbw()`: Constructs the little-endian 31-byte CBW containing the SCSI command block (up to 16 bytes), data length, and direction flags [crates/pmca-usb/src/msc.rs:58-81]().
* `parse_csw()`: Validates the `USBS` signature and extracts the status byte from the returned CSW [crates/pmca-usb/src/msc.rs:84-92]().
* Error mapping (`sense_error()`): Translates non-zero SCSI sense triples `(key, asc, ascq)` into domain errors, mapping illegal requests to unsupported operations [crates/pmca-usb/src/msc.rs:49-56]().

```mermaid
graph TD
    subgraph "MSC Transport Layer"
        M[MscDevice] -->|writes CBW| BC[build_cbw]
        BC -->|sends 31 bytes| BE[UsbBackend::write]
        BE -->|data phase| DT[Data Transfer]
        DT -->|reads CSW| PC[parse_csw]
        PC -->|status != 0| RS[request_sense]
        RS -->|returns Sense| SE[sense_error]
    end
```
Sources: `crates/pmca-usb/src/msc.rs`

---

## 2. Windows SCSI Pass-Through (`IOCTL_SCSI_PASS_THROUGH_DIRECT`)

On Windows operating systems, Sony cameras in firmware-updater mode require routing SCSI commands directly through the Windows `USBSTOR` kernel stack rather than raw WinUSB bulk pipes. This is because raw WinUSB command block wrappers can stall on certain firmware updater endpoints.

The `scsi_passthrough` module uses Win32 FFI calls to execute `IOCTL_SCSI_PASS_THROUGH_DIRECT` [crates/pmca-usb/src/scsi_passthrough.rs:1-19]().

* `ScsiPassThroughDevice`: Manages file handles opened via `CreateFileW` against logical volume paths and performs direct IOCTL dispatches [crates/pmca-usb/src/scsi_passthrough.rs:138-146]().
* `ScsiPassThroughDirect`: C-compatible layout defining timeout values, data direction (`SCSI_IOCTL_DATA_IN` / `SCSI_IOCTL_DATA_OUT`), transfer lengths, CDB storage, and auto-sense buffers [crates/pmca-usb/src/scsi_passthrough.rs:97-112]().
* Error mitigation: Implements transient failure recovery loops for `ERROR_GEN_FAILURE` codes frequently returned by the camera's updater during initialization [crates/pmca-usb/src/scsi_passthrough.rs:50-58]().

```mermaid
graph TD
    subgraph "Code Entity Space: Windows SCSI & MSC Integration"
        SPT[ScsiPassThroughDevice] -->|invokes DeviceIoControl| IO[IOCTL_SCSI_PASS_THROUGH_DIRECT]
        IO -->|interacts with| US[Windows USBSTOR Kernel Stack]
        US -->|drives device in| UM[Firmware Updater Mode]
        MSC[MscDevice] -->|uses generic bulk pipes| BE[UsbBackend]
    end
```
Sources: `crates/pmca-usb/src/scsi_passthrough.rs`, `crates/pmca-usb/src/msc.rs`

---

## 3. Senser Service Protocol and Authentication

When switched into service mode ("senser"), Sony cameras expose a proprietary vendor-specific USB interface. This mode grants low-level access to memory, filesystems, and calibration partitions, but requires completing an explicit authentication challenge before executing commands [crates/pmca-usb/src/senser.rs:1-20]().

### Protocol Mechanics and Structure
* `SenserPacketHeader`: Prefixed to every senser packet (12 bytes), containing payload size, target function selector (`p_func`), sequence numbers, and response flags [crates/pmca-usb/src/senser.rs:92-108]().
* `SenserDevice`: Manages packet-level framing, bulk endpoints, and sequence increments across `SENSER_CHUNK_SIZE` and padding boundaries [crates/pmca-usb/src/senser.rs:158-169]().
* Mode Switching: Controlled via vendor control requests such as `VENDOR_REQUEST_START_SENSER` and `VENDOR_REQUEST_STOP_SENSER` [crates/pmca-usb/src/senser.rs:65-69]().

### Authentication Flow and Key Management
Authentication requires three rounds (`SENSER_ROUNDS = 3`) using keys retrieved from `pmca_core::keystore` [crates/pmca-usb/src/senser.rs:33-47](). Depending on the camera generation, it uses SHA-256 or Sony's faulty SHA-1 implementation (`sha1_faulty`) [crates/pmca-usb/src/senser.rs:7-10]().

Leftover service mode states are cleaned up via `leave_service_mode()` and `sweep_leftovers()` to prevent camera lockouts and unreleased WinUSB driver bindings [crates/pmca-app/src/service_mode.rs:33-119]().

```mermaid
graph TD
    subgraph "Code Entity Space: Senser Protocol and Lifecycle"
        SL[service_mode::sweep_leftovers] -->|checks stranded state| RC[restore_camera_mode]
        RC -->|sends vendor stop| VSS[VENDOR_REQUEST_STOP_SENSER]
        SD[SenserDevice] -->|initializes handshake| AK[senser_key]
        AK -->|applies SHA-1/SHA-256| AUTH[SenserAuthDevice::authenticate]
        AUTH -->|sends packets with| SP[SenserPacketHeader]
        SP -->|transfers via endpoints| EP[SenserEndpoints]
        LS[service_mode::leave_service_mode] -->|tears down session| CAM[SenserCamera]
    end
```
Sources: `crates/pmca-usb/src/senser.rs`, `crates/pmca-app/src/service_mode.rs`, `crates/pmca-usb/examples/probe_senser_charger.rs`

---

## 4. Sony ExtCmd & Firmware Updater Protocol

Firmware flashing and extended commands are handled via the `firmware` module and `SonyUpdaterCamera` abstractions [crates/pmca-app/src/firmware.rs:1-25]().

* `FlashRequest`: Specifies the target `.dat` firmware file, flash execution flags, confirmation statuses, and version-forcing overrides (`reflash`) [crates/pmca-app/src/firmware.rs:48-63]().
* Validation Pipeline: Separates validation from writing. The image is parsed via `pmca_core::firmware::read_dat`, and guards are verified via `updater.check_guard()` before any write occurs [crates/pmca-app/src/firmware.rs:7-16, 90-136]().
* Reflashing: If requested, `crate::fdat::force_version()` dynamically patches the `FDAT` container payload to a version step just above the currently installed firmware, enabling firmware downgrades or re-flashes when service keys are present [crates/pmca-app/src/firmware.rs:84-127]().

```mermaid
graph TD
    subgraph "Firmware Validation and Flashing Flow"
        FR[FlashRequest] -->|reads .dat file| RD[pmca_core::firmware::read_dat]
        RD -->|extracts FDAT payload| CHK[updater.check_guard]
        CHK -->|checks reflash flag| RF{reflash enabled?}
        RF -->|yes| FV[fdat::force_version]
        RF -->|no| NW[Use Raw Payload]
        FV -->|writes payload| WR[updater.write_firmware]
        NW -->|writes payload| WR
        WR -->|completes flash| CMP[updater.complete]
    end
```
Sources: `crates/pmca-app/src/firmware.rs`

---

# Page: Windows Driver Handling (WinUSB)

# Windows Driver Handling (WinUSB)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [crates/pmca-gui/src/i18n.ts](crates/pmca-gui/src/i18n.ts)
- [crates/pmca-market/src/tls10/mod.rs](crates/pmca-market/src/tls10/mod.rs)
- [crates/pmca-platform/src/languages.rs](crates/pmca-platform/src/languages.rs)
- [crates/pmca-platform/src/tweaks.rs](crates/pmca-platform/src/tweaks.rs)
- [crates/pmca-usb/src/winusb_install/mod.rs](crates/pmca-usb/src/winusb_install/mod.rs)
- [crates/pmca-usb/src/winusb_install/setup.rs](crates/pmca-usb/src/winusb_install/setup.rs)
- [crates/pmca-usb/src/winusb_install/signing.rs](crates/pmca-usb/src/winusb_install/signing.rs)

</details>



This page details the implementation of the `winusb_install` module within `pmca-usb`, which manages WinUSB driver bindings for Sony cameras on Windows. It replaces manual workflows involving third-party tools like Zadig by automating temporary INF generation, throw-away certificate code-signing, driver staging, device binding/unbinding, startup sweeps, and elevation handling.

---

## 1. Module Architecture and File Layout

The `winusb_install` subsystem is organized into several internal submodules handling specific responsibilities under Windows SetupAPI and CryptoAPI.

```mermaid
graph TD
    A["winusb_install::bind()"] --> B["signing::TempCertificate::create()"]
    A --> C["signing::create_signed_catalog()"]
    A --> D["setup::stage_package()"]
    A --> E["setup::install_package()"]
    
    subgraph "Code Entity Space"
        B --> B_code["crates/pmca-usb/src/winusb_install/signing.rs:115-121"]
        C --> C_code["crates/pmca-usb/src/winusb_install/signing.rs:1-827"]
        D --> D_code["crates/pmca-usb/src/winusb_install/setup.rs:35-72"]
        E --> E_code["crates/pmca-usb/src/winusb_install/setup.rs:78-89"]
    end
```

*Sources: [crates/pmca-usb/src/winusb_install/mod.rs:40-48](), [crates/pmca-usb/src/winusb_install/setup.rs:1-123](), [crates/pmca-usb/src/winusb_install/signing.rs:1-19]()*

---

## 2. Zero-Code INF and Ephemeral Code-Signing

Sony cameras expose raw USB interfaces during service mode and mass-storage transitions. Windows binds `USBSTOR` by default and offers no driver for service mode (`senser`). Rather than shipping compiled kernel drivers, `pmca-usb` generates a minimal, zero-code INF file on the fly [crates/pmca-usb/src/winusb_install/mod.rs:10-22]().

### Zero-Code INF Generation
The generated INF maps a target USB hardware ID (e.g., `USB\VID_054C&PID_0336`) directly to Microsoft's in-box `winusb.inf` using standard `Include` and `Needs` directives [crates/pmca-usb/src/winusb_install/mod.rs:10-22](). Every generated INF contains a distinct marker comment:

```rust
const PACKAGE_MARKER: &str = "; pmca-winusb-managed-package";
```
This marker enables startup sweeps to identify packages managed by `pmca-usb` without maintaining state files, ensuring recovery even after abrupt application crashes [crates/pmca-usb/src/winusb_install/mod.rs:51-56]().

### Ephemeral Certificates and Catalog Signing
Windows requires third-party INF packages to be covered by a signed catalog (`.cat`) file (`SPAPI_E_NO_CATALOG_FOR_OEM_INF`) [crates/pmca-usb/src/winusb_install/signing.rs:1-19](). To satisfy this securely without persisting a trusted root key:
1. `TempCertificate::create()` generates an ephemeral RSA key pair and a self-signed code-signing certificate [crates/pmca-usb/src/winusb_install/signing.rs:113-121]().
2. The certificate is temporarily published to the `Root` and `TrustedPublisher` machine trust stores [crates/pmca-usb/src/winusb_install/signing.rs:71-73]().
3. A catalog file (`pmca_winusb.cat`) is created and signed using `SignerSignEx` [crates/pmca-usb/src/winusb_install/signing.rs:1-826]().
4. `setup::stage_package()` copies the package into the Windows DriverStore via `SetupCopyOEMInfW` [crates/pmca-usb/src/winusb_install/setup.rs:35-72]().
5. The `TempCertificate` guard drops immediately after staging completes, removing the certificate from the machine stores [crates/pmca-usb/src/winusb_install/mod.rs:131-140](). Trust for the staged package thereafter persists natively within the DriverStore [crates/pmca-usb/src/winusb_install/signing.rs:8-15]().

```mermaid
sequenceDiagram
    participant Caller as winusb_install::bind()
    participant Cert as TempCertificate
    participant Crypto as Windows CryptoAPI
    participant Store as SetupAPI (DriverStore)

    Caller->>Cert: create()
    Cert->>Crypto: CertCreateSelfSignCertificate()
    Cert->>Crypto: Publish to Root & TrustedPublisher
    Caller->>Crypto: create_signed_catalog()
    Caller->>Store: stage_package() (SetupCopyOEMInfW)
    Note over Caller,Store: Certificate is dropped here, removing trust roots
    Caller->>Store: install_package() (DiInstallDriverW)
```

*Sources: [crates/pmca-usb/src/winusb_install/mod.rs:122-144](), [crates/pmca-usb/src/winusb_install/setup.rs:35-89](), [crates/pmca-usb/src/winusb_install/signing.rs:71-121]*

---

## 3. Binding, Unbinding, and Device Re-Enumeration

Once the driver package is staged, the installation and cleanup routines handle binding assignments and device re-discovery.

### Installation & Binding (`install_package`)
Binding is invoked via `DiInstallDriverW` using `DIIRFLAG_FORCE_INF` to override Windows' default ranking (which normally prefers the in-box `USBSTOR` driver over generic WinUSB packages) [crates/pmca-usb/src/winusb_install/setup.rs:78-89]():

```rust
pub(super) fn install_package(inf: &Path) -> Result<bool> {
    let path = wide(&inf.to_string_lossy());
    let mut reboot = windows::core::BOOL::default();
    unsafe { DiInstallDriverW(None, PCWSTR(path.as_ptr()), DIIRFLAG_FORCE_INF, Some(&mut reboot)) }
        .map_err(|e| Error::Install(format!("Windows refused to assign the driver: {e}")))?;
    Ok(reboot.as_bool())
}
```

### Unbinding and Cleanup (`remove_package`)
Because mass-storage and firmware-updater workflows require `USBSTOR`, failing to unbind WinUSB leaves the camera unresponsive on subsequent operations [crates/pmca-usb/src/winusb_install/mod.rs:26-34](). 

Unbinding is performed by `remove_package`:
1. `DiUninstallDriverW` is invoked to hand active devices back to the default in-box drivers and remove the published INF (`oem<n>.inf`) [crates/pmca-usb/src/winusb_install/setup.rs:99-123]().
2. As a fallback for packages with no active device bindings, `SetupUninstallOEMInfW` is executed with `SUOI_FORCEDELETE` [crates/pmca-usb/src/winusb_install/setup.rs:115-120]().

### Device Re-Enumeration (`rescan_devices`)
After removing a package, affected device nodes retain dangling driver bindings until re-enumeration occurs. `rescan_devices` triggers a Configuration Manager re-scan via `CM_Locate_DevNodeW` and `CM_Reenumerate_DevNode` [crates/pmca-usb/src/winusb_install/setup.rs:130-139]():

```rust
pub(super) fn rescan_devices() {
    let mut root = 0u32;
    unsafe {
        if CM_Locate_DevNodeW(&mut root, PCWSTR::null(), CM_LOCATE_DEVNODE_NORMAL) == CR_SUCCESS {
            let _: CONFIGRET = CM_Reenumerate_DevNode(root, CM_REENUMERATE_NORMAL);
        }
    }
}
```

*Sources: [crates/pmca-usb/src/winusb_install/setup.rs:78-139]()*

---

## 4. Startup Sweeps and Foreign Cleanup

To prevent orphaned temporary packages and leftover certificates resulting from ungraceful process termination, `winusb_install` executes cleanups at application startup [crates/pmca-usb/src/winusb_install/mod.rs:26-36]().

### Startup Sweep (`sweep`)
The sweep routine scans published OEM INF files (`oem*.inf`) in the Windows INF directory, inspecting file contents for `PACKAGE_MARKER`. Any matching leftover package is safely uninstalled and purged, alongside orphaned temporary signing certificates found in the machine certificate stores.

### Foreign Package Cleanup (`foreign_packages` / `remove_foreign`)
The module also detects and cleans up third-party manual bindings (such as those previously created by Zadig or legacy libusb installers) via `foreign::foreign_packages()` and `remove_foreign()` [crates/pmca-usb/src/winusb_install/mod.rs:47]().

*Sources: [crates/pmca-usb/src/winusb_install/mod.rs:24-38](), [crates/pmca-usb/src/winusb_install/setup.rs:148-155]()*

---

## 5. Elevation Helper

Modifying system driver stores and certificate pools requires administrative privileges. When SetupAPI or registry calls fail with `ERROR_ACCESS_DENIED`, the module maps the failure to `Error::NeedsElevation` [crates/pmca-usb/src/winusb_install/setup.rs:54-61]():

```rust
    if let Err(error) = result {
        if error.code().0 as u32 == 0x8007_0000 | ERROR_ACCESS_DENIED.0 {
            return Err(Error::NeedsElevation);
        }
        return Err(Error::Install(format!(
            "Windows refused to store the driver package: {error}"
        )));
    }
```

This distinct error variant allows front-ends (such as the Tauri GUI or CLI runner) to catch permission errors and trigger elevation workflows or prompt the user accordingly [crates/pmca-usb/src/winusb_install/mod.rs:66-74]().

*Sources: [crates/pmca-usb/src/winusb_install/mod.rs:66-74](), [crates/pmca-usb/src/winusb_install/setup.rs:54-61]()*

---

# Page: Application Logic (pmca-app)

# Application Logic (pmca-app)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pmca-app/src/dto.rs](crates/pmca-app/src/dto.rs)
- [crates/pmca-app/src/lib.rs](crates/pmca-app/src/lib.rs)

</details>



The `pmca-app` crate acts as the shared application-level orchestration layer for the project [crates/pmca-app/src/lib.rs:1-14](). Its primary role is to bridge the narrow lower-level crates (`pmca-usb`, `pmca-market`, `pmca-core`) with front-end consumers—specifically the Tauri GUI and the `pmca-console` CLI [crates/pmca-app/src/lib.rs:6-11](). By centralizing use-cases (such as camera app installation, backups, tweaks, and firmware updates) into `pmca-app`, both front-ends execute identical business logic and only differ in how they render progress and events [crates/pmca-app/src/lib.rs:10-14]().

Front-ends interact with `pmca-app` modules through serializable data transfer objects (DTOs) and report execution state via a unified `ProgressSink` abstraction [crates/pmca-app/src/lib.rs:13-14]().

```mermaid
graph TD
    subgraph FrontEnds["Front-Ends"]
        CLI["pmca-console CLI"]
        GUI["Tauri GUI (TypeScript Views)"]
    end

    subgraph AppLayer["Application Layer (pmca-app)"]
        DTO["dto.rs (Serializable DTOs)"]
        LIB["lib.rs (Orchestration & Error Handling)"]
        MODS["Feature Modules (tweaks, firmware, store, etc.)"]
    end

    subgraph LowerCrates["Lower-Level Crates"]
        USB["pmca-usb"]
        MARKET["pmca-market"]
        CORE["pmca-core"]
    end

    CLI --> LIB
    GUI --> LIB
    LIB --> MODS
    MODS --> DTO
    MODS --> USB
    MODS --> MARKET
    MODS --> CORE
```
*Sources: [crates/pmca-app/src/lib.rs:1-45](), [crates/pmca-app/src/dto.rs:1-16]()*

---

## 3.1 App Installation, Stores and Projects

The installation and store subsystems handle communication with community app sources, remote catalogs, and local install servers. Modules under `crates/pmca-app/src/sources.rs`, `crates/pmca-app/src/store.rs`, and `crates/pmca-app/src/projects.rs` manage community app discovery, APK verification, and payload delivery using the camera's application install protocol.

For details, see [App Installation, Stores and Projects](#3.1).

*Sources: [crates/pmca-app/src/lib.rs:21-40]()*

---

## 3.2 Tweaks and Settings Memory

Tweaks and settings management are driven by `crates/pmca-app/src/tweaks.rs`, `crates/pmca-app/src/backup.rs`, and `crates/pmca-app/src/direct.rs`. This subsystem evaluates camera system properties against a tweak catalogue, handles direct parameter modifications (`DirectPatch`), and implements guarded write pipelines with rollback safety records for `Backup.bin` modifications.

For details, see [Tweaks and Settings Memory](#3.2).

*Sources: [crates/pmca-app/src/lib.rs:22-42]()*

---

## 3.3 Function Analysis and Comparison

The analysis and snapshot comparison features reside in `crates/pmca-app/src/analysis.rs` and `crates/pmca-app/src/compare.rs`. These components supply reference analysis workflows for firmware and system snapshots, allowing the toolchain to diff states, execute class comparisons, and generate structured camera comparison reports.

For details, see [Function Analysis and Comparison](#3.3).

*Sources: [crates/pmca-app/src/lib.rs:20-24]()*

---

## 3.4 Firmware, Updater and Service Shells

Firmware management and low-level device control are coordinated across `crates/pmca-app/src/firmware.rs`, `crates/pmca-app/src/updater.rs`, `crates/pmca-app/src/service.rs`, `crates/pmca-app/src/service_mode.rs`, and `crates/pmca-app/src/fdat.rs`. This layer manages firmware flashing procedures, version restoration sequences, `fdat` payload construction, and command sets for both the updater shell and service shell.

For details, see [Firmware, Updater and Service Shells](#3.4).

*Sources: [crates/pmca-app/src/lib.rs:29-38]()*

---

## 3.5 Plugins and WASM Sandbox

The plugin subsystem (`crates/pmca-app/src/plugins.rs`) implements support for `.pmcaplugin` packages. It handles Ed25519 signature verification against known developer keys, processes plugin manifests, and coordinates execution within a secure `wasmi` sandbox using the `pmca-plugin-sdk`.

For details, see [Plugins and WASM Sandbox](#3.5).

*Sources: [crates/pmca-app/src/lib.rs:34-34]()*

---

## 3.6 Offline File Tools and Parsers

The offline tooling layer (`crates/pmca-app/src/tools.rs`) exposes parsers from `pmca-core` for file-based inspection without requiring an attached camera. This includes support for parsing `Backup.bin` images, `camset` configuration structures, firmware files, SPK packages, XPD descriptors, usage logs (`KikiLog`), and photo shutter count metadata.

For details, see [Offline File Tools and Parsers](#3.6).

*Sources: [crates/pmca-app/src/lib.rs:41-41](), [crates/pmca-app/src/dto.rs:70-182]*

---

# Page: App Installation, Stores and Projects

# App Installation, Stores and Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [crates/pmca-apk/src/axml.rs](crates/pmca-apk/src/axml.rs)
- [crates/pmca-app/src/projects.rs](crates/pmca-app/src/projects.rs)
- [crates/pmca-app/src/sources.rs](crates/pmca-app/src/sources.rs)
- [crates/pmca-app/src/store.rs](crates/pmca-app/src/store.rs)
- [crates/pmca-cli/src/commands/projects.rs](crates/pmca-cli/src/commands/projects.rs)
- [crates/pmca-market/src/appstore.rs](crates/pmca-market/src/appstore.rs)
- [docs/app-sources.md](docs/app-sources.md)

</details>



## Purpose and Scope

This section details the subsystem responsible for decentralized application distribution, community app sources, independent project discovery, binary Android manifest parsing (`axml`), and cryptographic signature verification. PMCA-RE RELOADED avoids centralized hosting; instead, it consumes decentralized app feeds from public GitHub repositories (`pmca-source.yaml`) and tracks independent tool repositories (`pmca-project.yaml`) [docs/app-sources.md:1-50, crates/pmca-market/src/appstore.rs:1-30]().

Sources: `docs/app-sources.md:1-50`, `SECURITY.md:1-40`

---

## 1. Community App Sources and Store Architecture

Apps and plugins are discovered through **sources**—public GitHub repositories containing a `pmca-source.yaml` manifest [docs/app-sources.md:3-10, crates/pmca-market/src/appstore.rs:3-9](). 

### Data Structures and Resolution

The store layer (`pmca-app/src/store.rs`) acts as a caching bridge over `pmca-market::appstore`. To prevent rate-limiting on GitHub's unauthenticated API (60 requests/hour), listing metadata and resolved releases are cached in process-local `Mutex` maps (`RELEASE_SOURCES` and `RELEASES`) [crates/pmca-app/src/store.rs:7-39]().

```mermaid
graph TD
    User["User Interface"] -->|Calls| CommunityApps["pmca_app::store::community_apps()"]
    CommunityApps -->|Iterates| SourceFiles["pmca_app::sources::configured()"]
    SourceFiles -->|Fetches Yaml| AppStore["pmca_market::appstore::get_store_apps()"]
    AppStore -->|Parses Entries| ParseAppList["pmca_market::appstore::parse_app_list()"]
    ParseAppList -->|Returns| StoreAppDTO["pmca_market::appstore::StoreApp"]
    
    subgraph CodeEntitySpace
        CommunityApps
        SourceFiles
        AppStore
        ParseAppList
        StoreAppDTO
    end

    subgraph NaturalLanguageSpace
        User["Client UI Layer"]
        CommunitySources["Configured Sources (.json)"]
    end

    User -.-> CommunitySources
    CommunitySources -.-> SourceFiles
```
*Diagram 1: Natural Language to Code Entity mapping for Community App Source resolution.*

Sources: `crates/pmca-app/src/store.rs:1-70`, `crates/pmca-market/src/appstore.rs:30-162`, `crates/pmca-app/src/sources.rs:25-74`

---

## 2. Manifest Parsing and Signature Verification

When an APK is downloaded from a community source, it undergoes rigorous structural and cryptographic validation before being handed to the camera installation routine [crates/pmca-app/src/store.rs:162-178]().

### AXML Binary Parser (`pmca-apk`)

Android APKs package manifests as binary XML (`AndroidManifest.xml`). The custom decoder in `crates/pmca-apk/src/axml.rs` avoids external parser vulnerabilities by performing bounds-checked extraction of the string pool, resource map, and start elements [crates/pmca-apk/src/axml.rs:1-12]().

```rust
// Core entry point for binary XML decoding (crates/pmca-apk/src/axml.rs)
pub fn parse(data: &[u8]) -> Result<Vec<Element>>
```
[crates/pmca-apk/src/axml.rs:105-105]()

### Certificate Pinning and V1 Signatures

Every APK must bear a valid v1 (JAR) signature. The verification routine computes the SHA-256 fingerprint of the signer's certificate. On the first download from a source, this fingerprint is locked into `sources.json`. Subsequent updates are strictly checked against this pinned fingerprint [docs/app-sources.md:130-142, crates/pmca-app/src/sources.rs:35-40]().

```mermaid
graph TD
    Download["Downloaded APK Bytes"] -->|Inspects Signature| SignerCheck["pmca_app::store::signer()"]
    SignerCheck -->|Decodes JAR Signature| ApkSig["pmca_apk::Signature"]
    ApkSig -->|Extracts Certificate| CertHash["SHA-256 Fingerprint Calculation"]
    CertHash -->|Compares Pin| PinValidation{Pinned in sources.json?}
    PinValidation -->|Matches| AllowInstall["Proceed to Installation"]
    PinValidation -->|Mismatches/Unsigned| Reject["Reject APK"]

    subgraph CodeEntitySpace
        SignerCheck
        ApkSig
        CertHash
    end

    subgraph NaturalLanguageSpace
        Download
        PinValidation
        AllowInstall
        Reject
    end
```
*Diagram 2: APK Download and Cryptographic Fingerprint Verification Pipeline.*

Sources: `crates/pmca-apk/src/axml.rs:1-115`, `crates/pmca-app/src/store.rs:162-180`, `docs/app-sources.md:130-158`

---

## 3. Independent Projects Discovery

Independent repositories publishing `pmca-project.yaml` are tracked via the `pmca-app/src/projects.rs` module [crates/pmca-app/src/projects.rs:1-12](). Unlike store apps, project binaries are *not* downloaded or installed directly by PMCA-RE RELOADED; the interface simply surfaces metadata, GitHub stars, and the newest stable release [crates/pmca-app/src/projects.rs:1-13]().

### Core Structs and Pinning File

Pinned repositories are stored under the user's local data directory in `projects.json`:

* `PinnedProject` [crates/pmca-app/src/projects.rs:56-64](): Represents a user-pinned `owner/repo` tuple.
* `ProjectRepo` [crates/pmca-app/src/projects.rs:66-93](): Reflects GitHub API repository metadata (stars, forks, description, license, archiving status).
* `ProjectDetails` [crates/pmca-app/src/projects.rs:95-114](): Parsed contents of `pmca-project.yaml` (`name`, `summary`, `category`, `cameras`, `platforms`).
* `ProjectRelease` [crates/pmca-app/src/projects.rs:116-127](): Tracks the newest stable release tag and publication timestamp.

CLI interactions for projects are implemented in `crates/pmca-cli/src/commands/projects.rs`, exposing subcommands for listing, pinning, unpinning, searching via GitHub topics, and refreshing release states [crates/pmca-cli/src/commands/projects.rs:1-75]().

Sources: `crates/pmca-app/src/projects.rs:1-197`, `crates/pmca-cli/src/commands/projects.rs:1-130`

---

# Page: Tweaks and Settings Memory

# Tweaks and Settings Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pmca-app/src/analysis/reference.rs](crates/pmca-app/src/analysis/reference.rs)
- [crates/pmca-app/src/backup.rs](crates/pmca-app/src/backup.rs)
- [crates/pmca-app/src/ownership.rs](crates/pmca-app/src/ownership.rs)
- [crates/pmca-gui/src-tauri/src/commands/tweaks.rs](crates/pmca-gui/src-tauri/src/commands/tweaks.rs)
- [crates/pmca-gui/src-tauri/src/main.rs](crates/pmca-gui/src-tauri/src/main.rs)
- [crates/pmca-platform/src/lib.rs](crates/pmca-platform/src/lib.rs)

</details>



This page details the implementation of camera settings modification, tweak catalogues, patch mechanics (`BackupPatch` and `DirectPatch`), safety verification pipelines, language unlocking, and raw `Backup.bin` save/restore functionality located in the `pmca-platform` and `pmca-app` crates [crates/pmca-platform/src/lib.rs:1-16](), [crates/pmca-app/src/backup.rs:1-24]().

---

## 1. Tweak Catalogue and Property Definitions

The platform layer operates on camera properties without holding direct dependencies on USB transports [crates/pmca-platform/src/lib.rs:4-8](). Settings are catalogued through property maps that associate human-readable strings with camera property IDs (`u32`), part sizes, and chunk counts [crates/pmca-platform/src/lib.rs:138-154]().

- **Property Resolution**: Handled via `pmca-core` parsers, ensuring bounds checks and eliminating un-safe memory accesses [`#![forbid(unsafe_code)]`]([crates/pmca-platform/src/lib.rs:17]()).
- **Multi-Part Properties**: Larger properties are split into sequential chunks, validated against individual `part_size` constraints, and concatenated upon reading [crates/pmca-platform/src/lib.rs:138-154]().

```mermaid
graph TD
    sub5["UserInterface"] -->|Calls| sub4["TauriCommandCommandsTweaks"]
    sub4 -->|Invokes Session| sub3["PmcaAppTweaksSession"]
    sub3 -->|Reads/Writes Image| sub2["PmcaPlatformBackupPatch"]
    sub2 -->|Resolves Props| sub1["PmcaCoreBackupFile"]

    style sub5 fill:#none,stroke:#333,stroke-width:2px
    style sub4 fill:#none,stroke:#333,stroke-width:2px
    style sub3 fill:#none,stroke:#333,stroke-width:2px
    style sub2 fill:#none,stroke:#333,stroke-width:2px
    style sub1 fill:#none,stroke:#333,stroke-width:2px
```
*Figure 1: Natural Language Space to Code Entity Space mapping for tweak execution.*

Sources: [crates/pmca-platform/src/lib.rs:1-8](), [crates/pmca-platform/src/lib.rs:138-171](), [crates/pmca-gui/src-tauri/src/commands/tweaks.rs:29-42]()

---

## 2. Patch Architectures: `BackupPatch` and `DirectPatch`

Modifications to camera memory utilize two distinct patch interfaces depending on whether a complete memory snapshot is available or if single properties are accessed dynamically:

1. **`BackupPatch`**: Operates on an in-memory copy of a complete `Backup.bin` file parsed via `BackupFile` [crates/pmca-platform/src/lib.rs:88-104](). Changes accumulate in an internal `BTreeMap<u32, Vec<u8>>` patch map and are only materialized when `BackupPatch::build_images` is invoked [crates/pmca-platform/src/lib.rs:93-97](), [crates/pmca-platform/src/lib.rs:173-185]().
2. **`DirectPatch`**: Operates property-by-property without maintaining a full backup mirror, suited for light adjustments or session-bound environments where a full image transfer is inefficient or unsupported [crates/pmca-platform/src/lib.rs:61-66]().

### Two-Phase Build Process
When `BackupPatch::build_images(protect)` is called, it handles properties marked as read-only (`attr & 1`) by returning up to two sequential images that must be written in order [crates/pmca-platform/src/lib.rs:173-185]():
- **Phase 1**: Clears read-only attribute bits temporarily so the camera accepts the new values.
- **Phase 2**: Restores the original attribute bits on a subsequent write image to return the camera memory layout to its nominal state.

Sources: [crates/pmca-platform/src/lib.rs:61-185]()

---

## 3. Guarded Writes, Safety Verification, and Language Unlocking

To prevent bricking or corruption, the application layer implements strict verification pipelines around all write operations.

- **Guards and Rollback Records**: Before writing modifications, the system saves an original state copy (`save_original`), enabling rollback operations if a session is interrupted [crates/pmca-app/src/analysis/reference.rs:10-14]().
- **Camera Identity Locking**: Writes and restores require model and serial number validation to ensure the image matches the connected device [crates/pmca-app/src/backup.rs:117-133]().
- **Language Unlock**: The `languages` module handles region and language bitmask expansions, enabling hidden interface languages on restricted regional models by patching specific property fields [crates/pmca-platform/src/lib.rs:28]().

```mermaid
graph TD
    Start[RequestRestoreOrTweak] --> ReadImage["ReadCurrentBackupImage"]
    ReadImage --> ValidateKey["ValidateCameraKeyAndModel"]
    ValidateKey -->|Mismatch| ErrRefusal["ReturnCameraMismatchError"]
    ValidateKey -->|Match| MakeSafety["SaveOriginalSafetyCopy"]
    MakeSafety --> WriteCam["SetBackupPresetDataToCamera"]
    WriteCam --> VerifyRead["ReadBackAndCompareBytes"]
    VerifyRead -->|Mismatch| ErrWrite["ReturnWriteFailedError"]
    VerifyRead -->|Match| Commit["PersistWithSaveBackup"]

    style Start fill:#none,stroke:#333,stroke-width:2px
    style ReadImage fill:#none,stroke:#333,stroke-width:2px
    style ValidateKey fill:#none,stroke:#333,stroke-width:2px
    style ErrRefusal fill:#none,stroke:#333,stroke-width:2px
    style MakeSafety fill:#none,stroke:#333,stroke-width:2px
    style WriteCam fill:#none,stroke:#333,stroke-width:2px
    style VerifyRead fill:#none,stroke:#333,stroke-width:2px
    style ErrWrite fill:#none,stroke:#333,stroke-width:2px
    style Commit fill:#none,stroke:#333,stroke-width:2px
```
*Figure 2: Natural Language Space to Code Entity Space validation flow for backup/restore operations.*

Sources: [crates/pmca-app/src/backup.rs:17-23](), [crates/pmca-app/src/backup.rs:112-149](), [crates/pmca-platform/src/lib.rs:28]()

---

## 4. Backup Image Save and Restore Operations

The `pmca-app::backup` module provides routines for dumping and restoring a camera's entire `Backup.bin` image [crates/pmca-app/src/backup.rs:1-15]().

```rust
pub fn save(l: &Localizer, sink: &mut dyn ProgressSink, path: &Path) -> Result<BackupSaveOutcome>
pub fn restore(l: &Localizer, sink: &mut dyn ProgressSink, path: &Path) -> Result<BackupRestoreOutcome>
```
*(Reference: [crates/pmca-app/src/backup.rs:85-85](), [crates/pmca-app/src/backup.rs:112-116]())*

### Implementation Characteristics
- **Size Agnosticism**: Neither save nor restore paths enforce rigid static size constraints on the raw image buffer, accommodating variances across camera models (e.g., ILCE-7CR moves ~2.39 MB) [crates/pmca-app/src/backup.rs:7-14]().
- **Session Recovery Retry**: Reading is attempted twice. Certain cameras drop the USB session upon initial memory read requests; the retry mechanism instantiates a fresh service session automatically [crates/pmca-app/src/backup.rs:81-92]().
- **Post-Write Verification**: During a restore, the image is written, read back from the device, and byte-compared (skipping verification header ranges) before the final commit command `cam.0.save_backup(0)` is issued [crates/pmca-app/src/backup.rs:136-146]().

Sources: [crates/pmca-app/src/backup.rs:1-158]()

---

## 5. Ownership and Privilege Persistence (`OwnershipGuard`)

Because operations on certain platforms (such as macOS) require administrative privileges (running under `sudo` or via an elevated helper daemon) to detach kernel mass-storage drivers, files created during a run risk being assigned `root` ownership [crates/pmca-app/src/ownership.rs:1-7]().

- **`OwnershipGuard`**: Automatically tracks and restores ownership of user data directories and created rollback files back to the invoking user upon scope drop using `SUDO_UID` and `SUDO_GID` environment markers [crates/pmca-app/src/ownership.rs:8-33]().

Sources: [crates/pmca-app/src/ownership.rs:1-81]()

---

# Page: Function Analysis and Comparison

# Function Analysis and Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [crates/pmca-app/src/analysis/mod.rs](crates/pmca-app/src/analysis/mod.rs)
- [crates/pmca-app/src/compare.rs](crates/pmca-app/src/compare.rs)
- [crates/pmca-app/src/drivers.rs](crates/pmca-app/src/drivers.rs)
- [crates/pmca-app/src/tweaks.rs](crates/pmca-app/src/tweaks.rs)
- [crates/pmca-cli/src/commands/analyze.rs](crates/pmca-cli/src/commands/analyze.rs)
- [crates/pmca-cli/src/commands/backup.rs](crates/pmca-cli/src/commands/backup.rs)
- [crates/pmca-gui/src/views/compare.ts](crates/pmca-gui/src/views/compare.ts)

</details>



## Purpose and Scope

This page documents the function analysis workflow, snapshot diffing mechanics, comparison classes, and camera comparison reports within `pmca-re-reloaded`. These features reside primarily in `pmca-app` (`crates/pmca-app/src/analysis/mod.rs`, `crates/pmca-app/src/compare.rs`), building on top of pure logic in `pmca-platform` and exposed through both the Tauri GUI (`crates/pmca-gui/src/views/compare.ts`) and the CLI (`crates/pmca-cli/src/commands/analyze.rs`).

---

## 1. Function Analysis Workflow and Architecture

Function analysis allows a user to discover where a specific camera menu setting is stored in the backup memory (`Backup.bin`) by taking consecutive snapshots while changing the menu value on the physical camera [crates/pmca-app/src/analysis/mod.rs:1-15]. 

The workflow consists of an interactive sequence of service-mode reads and user-driven menu changes, capped at `MAX_VALUES` (8) steps [crates/pmca-app/src/analysis/mod.rs:40-41]. If a write test is requested, the system executes a guarded write back to the candidate property, confirms the setting, and creates a rollback record under a dedicated suffix (`ROLLBACK_SUFFIX = "-analysis"`) [crates/pmca-app/src/analysis/mod.rs:10-15, crates/pmca-app/src/analysis/mod.rs:43-45].

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        UserMenuAction["UserChangesMenuSetting"]
        AnalysisPrompt["CLIOrGUIInteractivePrompt"]
    end

    subgraph "CodeEntitySpace"
        AnalysisRun["pmca_app::analysis::AnalysisRun"]
        SnapshotMethod["AnalysisRun::take_snapshot"]
        EvalMethod["AnalysisRun::evaluate"]
        SaveReport["AnalysisRun::save_report"]
        SenserCam["pmca_usb::senser_camera::SenserCamera"]
    end

    AnalysisPrompt --> AnalysisRun
    UserMenuAction --> AnalysisRun
    AnalysisRun --> SnapshotMethod
    SnapshotMethod --> SenserCam
    AnalysisRun --> EvalMethod
    EvalMethod --> SaveReport
```
*Figure 1: Mapping natural-language analysis steps to code entities in `pmca-app`.*

Sources: `crates/pmca-app/src/analysis/mod.rs:1-45`, `crates/pmca-cli/src/commands/analyze.rs:93-125`

---

## 2. Snapshot Diffing and Property Evaluation

During an analysis run, each snapshot records the complete set of properties parsed from the camera's backup image. The diffing engine compares property states across snapshots to find candidates that strictly follow the menu selections [crates/pmca-app/src/analysis/mod.rs:100-148].

The evaluation results are structured into DTOs consumed by front-ends:
* `SnapshotInfo`: Metadata for an individual snapshot index, total count, label, and property count [crates/pmca-app/src/analysis/mod.rs:101-114].
* `StepValue`: Hex representation (for values up to `MAX_WRITE_SIZE`) and changed byte offsets relative to the first snapshot [crates/pmca-app/src/analysis/mod.rs:115-127].
* `CandidateView`: Details on candidate properties, including property ID, size, attribute flags, consistency flag, and values across steps [crates/pmca-app/src/analysis/mod.rs:129-147].
* `EvaluationView`: Aggregates compared counts, found candidates, running values, and an optional `WritePreview` [crates/pmca-app/src/analysis/mod.rs:170-188].

```mermaid
flowchart TD
    subgraph "CodeEntitySpace"
        Snap1["Snapshot 1 (Base)"] --> DiffEngine["Property Diff Engine"]
        SnapN["Snapshot N"] --> DiffEngine
        DiffEngine --> CandidateCheck["Candidate Consistency Check"]
        CandidateCheck --> CandidateView["pmca_app::analysis::CandidateView"]
        CandidateView --> EvalView["pmca_app::analysis::EvaluationView"]
    end
    
    EvalView --> WritePreview["pmca_app::analysis::WritePreview"]
```
*Figure 2: Data flow of snapshot diffing and evaluation.*

Sources: `crates/pmca-app/src/analysis/mod.rs:100-189`

---

## 3. Settings Dumps and Compare Classes

Settings comparison transforms raw `Backup.bin` files into serialised, human-readable JSON documents (`DUMP_SCHEMA = "pmca-backup-dump/1"`, `COMPARE_SCHEMA = "pmca-backup-compare/1"`) [crates/pmca-app/src/compare.rs:41-44]. To protect user privacy when sharing dumps, the `Privacy` struct enforces strict masking rules for serial numbers, photographer tags, and copyright fields unless explicitly requested [crates/pmca-app/src/compare.rs:58-96].

Cross-dump comparisons evaluate up to `MAX_SOURCES` (8) image sources simultaneously [crates/pmca-app/src/compare.rs:46-50]. Properties are classified into seven discrete categories (`CLASS_ORDER`):

| Compare Class | Description |
|---|---|
| `identical` | Property values match across all compared sources. |
| `similar` | Property values are within the configured distance threshold. |
| `different` | Property values diverge significantly between sources. |
| `structural` | Property presence or layout differs. |
| `empty` | Property contains zero or uninitialized data across all sources. |
| `absent` | Property is missing in one or more sources. |
| `noise` | High-entropy volatile properties (e.g. timestamps, counters). |

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        RawDump["RawCameraBackupBin"]
        PrivacyRules["UserPrivacyMasking"]
    end

    subgraph "CodeEntitySpace"
        BackupFile["pmca_core::backup::BackupFile"]
        DumpStruct["pmca_app::compare::Dump"]
        PrivacyStruct["pmca_app::compare::Privacy"]
        CompareReport["pmca_platform::compare::CompareReport"]
    end

    RawDump --> BackupFile
    BackupFile --> PrivacyStruct
    PrivacyStruct --> DumpStruct
    DumpStruct --> CompareReport
```
*Figure 3: Mapping backup ingestion and privacy configuration to core comparison models.*

Sources: `crates/pmca-app/src/compare.rs:22-116`, `crates/pmca-gui/src/views/compare.ts:25-34`

---

## 4. Front-End Integration (CLI and GUI Views)

Both front-ends share the underlying data structures and execution semantics of `pmca-app`:
* **CLI (`pmca-console`)**: Implements interactive steps via `analyze_command` and `analyze_steps`, printing formatted tables and prompts to `stdin`/`stdout` [crates/pmca-cli/src/commands/analyze.rs:93-190].
* **GUI (`pmca-gui`)**: The `viewCompare` function in `crates/pmca-gui/src/views/compare.ts` manages up to `MAX_SOURCES` entries, source panel rendering (camera, image, or pre-existing dump), filter toggles for compare classes (`CLASS_ORDER`), and row-limit safety caps (`MAX_ROWS = 500`) [crates/pmca-gui/src/views/compare.ts:20-142].

Sources: `crates/pmca-gui/src/views/compare.ts:1-150`, `crates/pmca-cli/src/commands/analyze.rs:93-190`

---

# Page: Firmware, Updater and Service Shells

# Firmware, Updater and Service Shells

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pmca-app/src/firmware.rs](crates/pmca-app/src/firmware.rs)
- [crates/pmca-app/src/service.rs](crates/pmca-app/src/service.rs)
- [crates/pmca-cli/src/commands/service.rs](crates/pmca-cli/src/commands/service.rs)
- [crates/pmca-cli/src/commands/updater.rs](crates/pmca-cli/src/commands/updater.rs)
- [crates/pmca-gui/src/views/firmware.ts](crates/pmca-gui/src/views/firmware.ts)
- [crates/pmca-usb/src/scsi_passthrough.rs](crates/pmca-usb/src/scsi_passthrough.rs)

</details>



## Purpose and Scope

This page covers the technical implementation of official Sony firmware deployment, firmware validation, version re-flashing logic, embedded `FDAT` payload manipulation, the interactive updater platform shell, and the raw memory/filesystem service shell (`senser`). These components represent the most powerful and potentially destructive features in `pmca-re-reloaded`, interacting directly with low-level device firmware flash partitions, hardware registers, and calibration blocks.

---

## 1. Firmware Flashing Architecture and Validation

Official Sony firmware images are distributed inside `.dat` container files. The flashing engine separates **validation and safety checks** from actual disk writes, allowing a front-end (GUI or CLI) to query device compatibility, compare versions, and verify the internal update guard before committing destructive writes.

The core data structures and request parameters for firmware operations are defined in `crates/pmca-app/src/firmware.rs`:

- `FlashRequest`: Specifies the target `.dat` file, flash boolean flag, user confirmation gate, and reflash options [crates/pmca-app/src/firmware.rs:48-63]().
- `BoxedUpdater`: A mode-agnostic wrapper around `SonyUpdaterCamera` driven by dynamic transport objects [crates/pmca-app/src/firmware.rs:29-33]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    CLI["firmware_command()"] --> FF["flash_firmware()"]
    GUI["viewFirmware()"] --> FF
    FF --> PD["pmca_core::firmware::read_dat()"]
    PD --> RC["raw payload slice"]
    RC --> ST["discovery::find_single_camera()"]
    ST --> SUC["SonyUpdaterCamera::new()"]
    SUC --> CG["updater.check_guard()"]
    CG --> WN["updater.write_firmware()"]
    end

    style subcode fill:none,stroke:none
    classDef default stroke:#000,stroke-width:1px,fill:none;
```
*Sources: [crates/pmca-app/src/firmware.rs:70-154](), [crates/pmca-cli/src/commands/updater.rs:52-89](), [crates/pmca-gui/src/views/firmware.ts:90-196]()*

When `flash_firmware` is invoked, the image bytes are loaded, the embedded `FDAT` binary section is extracted via `pmca_core::firmware::read_dat`, and the camera is opened via `discovery::find_single_camera` [crates/pmca-app/src/firmware.rs:70-98](). The updater camera checks the internal guard mechanism (`updater.check_guard(raw)`) to let the device validate its own compatibility prior to flashing [crates/pmca-app/src/firmware.rs:130]().

Sources: [crates/pmca-app/src/firmware.rs:1-154](), [crates/pmca-cli/src/commands/updater.rs:52-89](), [crates/pmca-gui/src/views/firmware.ts:90-196]()

---

## 2. Reflashing and Version Management

Sony cameras reject firmware images whose declared version is equal to or lower than the installed version. To allow users to reflash the exact same firmware version or downgrade, the toolkit implements a **reflash mechanism** that programmatically raises the declared image version.

1. **Version Reading**: The installed version is queried via `updater.get_firmware_version()` [crates/pmca-app/src/firmware.rs:115-116]().
2. **Version Elevation**: The major and minor version numbers are parsed, and `next_version()` increments the minor version by one step above the active installation [crates/pmca-app/src/firmware.rs:117-119]().
3. **Payload Patching**: `fdat::force_version()` patches the header checksums and version metadata inside the `FDAT` binary payload [crates/pmca-app/src/firmware.rs:120]().
4. **Service-Mode Restoration**: Because the camera now records a temporary raised placeholder version (often manifesting as `9.99`), a secondary service-mode step restores the genuine version record upon completion [crates/pmca-app/src/firmware.rs:58-61]().

If a reflash is interrupted, a pending rollback marker records the state, allowing manual or automated recovery via `restore_pending_version()` [crates/pmca-cli/src/commands/updater.rs:64-70]().

Sources: [crates/pmca-app/src/firmware.rs:48-154](), [crates/pmca-cli/src/commands/updater.rs:52-89](), [crates/pmca-gui/src/views/firmware.ts:30-88]()

---

## 3. Updater Shell and Platform Shell

Once the firmware payload is streaming into the camera during `updater.write_firmware()`, a progress callback provides access to the raw transport. This enables the **Platform Shell** (`PlatformShell`), which communicates directly with the active updater code running on the camera processor [crates/pmca-cli/src/commands/updater.rs:97-123]().

The interactive console REPL (`run_platform_shell`) parses commands using shared logic from `pmca_app::updater`, reading standard input lines and dispatching commands over the Sony extension command channel [crates/pmca-cli/src/commands/updater.rs:134-180]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    IN["stdin read_stdin_line()"] --> PRS["pmca_app::updater::parse()"]
    PRS --> REQ["UpdaterRequest"]
    REQ --> EXEC["pmca_app::updater::execute()"]
    EXEC --> PS["PlatformShell::new()"]
    PS --> TRN["SonyExtCmdTransport"]
    end

    style subcode fill:none,stroke:none
    classDef default stroke:#000,stroke-width:1px,fill:none;
```
*Sources: [crates/pmca-cli/src/commands/updater.rs:102-180]*

Sources: [crates/pmca-cli/src/commands/updater.rs:1-181]()

---

## 4. Service Shell and Raw Memory Access

Service mode (`senser`) grants raw, unmediated access to the camera's memory space, filesystem mounts, and calibration parameters (`Backup.bin`). To prevent drift between interfaces, the command set, parser, and dispatcher live entirely inside `crates/pmca-app/src/service.rs` [crates/pmca-app/src/service.rs:1-18]().

### Command Reference (`ServiceRequest`)

The parser supports a line-based DSL mapped to the `ServiceRequest` enum:

| Command Syntax | Description | Write Operation |
| -------------- | ----------- | --------------- |
| `hasp` | Read the HASP hardware security block | Read-only |
| `pull <remote> [local]` | Copy a camera file to the host computer | Read-only |
| `push <local> <remote>` | Copy a local file to the camera filesystem | **WRITES** |
| `rm <remote>` | Delete a file on the camera filesystem | **WRITES** |
| `rmem <hexoff> <hexlen> <outfile>` | Dump raw device memory to a local file | Read-only |
| `bk r <hexid>` | Read a specific backup flash entry | Read-only |
| `bk d <outfile>` | Save the complete backup image (rollback copy) | Read-only |
| `bk w <hexid> <hex...>` | Overwrite an entry in the backup region | **WRITES** |
| `bk lock` / `bk unlock` | Toggle protected backup settings (`ID1`) | **WRITES** |
| `term` | Open the interactive BusyBox serial console | **WRITES** |

Sources: [crates/pmca-app/src/service.rs:38-164](), [crates/pmca-cli/src/commands/service.rs:15-60]()

---

## 5. Low-Level Transports and Win32 SCSI Passthrough

When Sony cameras enter firmware-updater mode on Windows, standard raw WinUSB endpoints stall on bulk OUT control transfers. To bypass this restriction, the toolkit implements a SCSI passthrough module (`crates/pmca-usb/src/scsi_passthrough.rs`) that leverages the OS `USBSTOR` stack [crates/pmca-usb/src/scsi_passthrough.rs:1-19]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    CMD["ScsiPassThroughDevice::send_scsi()"] --> WIN["CreateFileW()"]
    WIN --> IOCTL["DeviceIoControl(IOCTL_SCSI_PASS_THROUGH_DIRECT)"]
    IOCTL --> KRN["Windows USBSTOR Kernel Stack"]
    KRN --> DEV["Sony Camera Updater Mode"]
    end

    style subcode fill:none,stroke:none
    classDef default stroke:#000,stroke-width:1px,fill:none;
```
*Sources: [crates/pmca-usb/src/scsi_passthrough.rs:65-182]*

The FFI wrapper invokes `DeviceIoControl` with `IOCTL_SCSI_PASS_THROUGH_DIRECT` (`0x4d014`), passing a C-layout `ScsiPassThroughDirect` buffer containing Command Data Blocks (CDBs) directly to the removable drive interface (`\\.\X:`) [crates/pmca-usb/src/scsi_passthrough.rs:45-112](). Transient `ERROR_GEN_FAILURE` codes (`31`) returned by the camera during updates are intercepted and automatically retried up to 8 times [crates/pmca-usb/src/scsi_passthrough.rs:50-58]().

Sources: [crates/pmca-usb/src/scsi_passthrough.rs:1-421]()

---

# Page: Plugins and WASM Sandbox

# Plugins and WASM Sandbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pmca-app/src/plugins/manifest.rs](crates/pmca-app/src/plugins/manifest.rs)
- [crates/pmca-app/src/plugins/mod.rs](crates/pmca-app/src/plugins/mod.rs)
- [crates/pmca-cli/src/commands/plugins.rs](crates/pmca-cli/src/commands/plugins.rs)
- [crates/pmca-gui/src/bindings/PluginInfo.ts](crates/pmca-gui/src/bindings/PluginInfo.ts)
- [crates/pmca-gui/src/views/plugins.ts](crates/pmca-gui/src/views/plugins.ts)
- [crates/pmca-plugin-sdk/src/lib.rs](crates/pmca-plugin-sdk/src/lib.rs)

</details>



## Purpose and Scope
This section covers the plugin system of PMCA-RE RELOADED, which enables extending the application's capabilities via user-installed `.pmcaplugin` archive files [crates/pmca-app/src/plugins/mod.rs:1-23](). It details the archive layout, manifest schema validation, Ed25519 cryptographic signature verification, management workflows across the GUI, CLI, and core application layers, and sandboxed WebAssembly execution via `pmca-plugin-sdk` [crates/pmca-plugin-sdk/src/lib.rs:1-10]().

---

## 1. Plugin Archive Structure and Manifest Specification (`.pmcaplugin`)
A `.pmcaplugin` file is a standard ZIP archive constrained by strict size limits to prevent denial-of-service vulnerabilities. Archives are parsed and validated by the backend application logic [crates/pmca-app/src/plugins/mod.rs:44-54]().

```text
plugin.json            - Manifest file (required)
locales/en-US.ftl      - English names and labels for entries (required if entries exist)
locales/<lang>.ftl     - Additional translations or complete language packs
*.wasm                 - WebAssembly bytecode modules for tools and diagnostics
signature.json         - Optional Ed25519 signature over archive contents
```

### Manifest Schema (`plugin.json`)
The manifest structure is defined by `Manifest` and related sub-structs in the manifest parser [crates/pmca-app/src/plugins/manifest.rs:11-97](). 

| Struct | Key Fields | Description |
| :--- | :--- | :--- |
| `Manifest` | `api`, `id`, `name`, `version`, `author`, `description`, `tweaks`, `compatibility`, `tools`, `diagnostics` | Root container defining interface version compatibility and contributed capabilities. |
| `TweakDef` | `id`, `property`, `count`, `partSize`, `off`, `on`, `models` | Defines a backup property memory patch switch [crates/pmca-app/src/plugins/manifest.rs:33-48](). |
| `CompatEntry` | `model`, `arch`, `apps`, `service`, `updater`, `note` | Appends rows to the device compatibility matrix [crates/pmca-app/src/plugins/manifest.rs:55-76](). |
| `ToolDef` | `id`, `module`, `input` | Registers an executable WebAssembly tool accepting user files [crates/pmca-app/src/plugins/manifest.rs:80-87](). |
| `DiagnosticDef` | `id`, `module`, `host` | Registers an executable WebAssembly diagnostic requesting specific host operations [crates/pmca-app/src/plugins/manifest.rs:89-97](). |

Validation rules are enforced during inspection via `Manifest::validate`, verifying that `api` matches `API_VERSION` (`1`), identifiers follow strict lowercase ASCII kebab-case (`valid_id`), and sensitive properties (such as camera model/serial identity) cannot be overwritten by tweaks [crates/pmca-app/src/plugins/manifest.rs:100-156]() [crates/pmca-app/src/plugins/manifest.rs:158-189]().

Sources: [crates/pmca-app/src/plugins/mod.rs:44-54](), [crates/pmca-app/src/plugins/manifest.rs:1-189]()

---

## 2. Plugin Lifecycle and Management (App, CLI, and GUI Layers)
Plugins go through several lifecycle states: inspection, validation, installation into user data directories, session loading, and tool execution.

### Data Transfer Objects (DTOs)
Exposed backend structures are serialized and exported to TypeScript via `ts-rs` [crates/pmca-app/src/plugins/mod.rs:55-175]() [crates/pmca-gui/src/bindings/PluginInfo.ts:1-72](). Key DTOs include:
* `PluginInfo`: Describes installed or inspected plugin metadata, permissions, authors, signers, and entry definitions [crates/pmca-app/src/plugins/mod.rs:55-93]().
* `PluginEntry`: Details an individual tool or diagnostic entry point (`PluginEntry`) [crates/pmca-app/src/plugins/mod.rs:96-112]().
* `PluginFailure`: Captures parsing or validation errors along with unknown fields [crates/pmca-app/src/plugins/mod.rs:115-133]().
* `PluginList`: Summarizes active plugins, failures, and whether a application restart is required (`restart_required`) [crates/pmca-app/src/plugins/mod.rs:136-146]().
* `PluginRunOutcome`: Represents the output status (`ok`, `warning`, `error`), text report, and binary outputs returned from a sandboxed execution [crates/pmca-app/src/plugins/mod.rs:162-175]().

### Component Architecture
```mermaid
graph TD
    UI["plugins.ts (cardPlugins)"] -->|invoke| TauriCmd["Tauri IPC Commands"]
    CLI["plugins.rs (plugins_command)"] --> AppCore["pmca-app/plugins"]
    TauriCmd --> AppCore
    AppCore --> Manifest["manifest.rs (Manifest::validate)"]
    AppCore --> Sig["signature.json (Ed25519)"]
    AppCore --> Wasm["wasm.rs (wasmi Sandbox)"]
    
    subgraph CodeEntitySpace
        Manifest
        Sig
        Wasm
        AppCore
    end

    subgraph NaturalLanguageSpace
        UI
        CLI
    end
```
*Bridge Explanation:* The natural language user interfaces (`plugins.ts` and `plugins_command`) invoke core backend operations processed by `pmca-app/plugins` modules, which delegate parsing to `Manifest::validate` [crates/pmca-app/src/plugins/manifest.rs:158-189]() and runtime execution to `wasmi` sandboxes (`wasm.rs`).

Sources: [crates/pmca-app/src/plugins/mod.rs:55-175](), [crates/pmca-gui/src/bindings/PluginInfo.ts:1-72](), [crates/pmca-cli/src/commands/plugins.rs:1-136](), [crates/pmca-gui/src/views/plugins.ts:50-169]()

---

## 3. Ed25519 Cryptographic Verification and Key Material
Signed plugins include a `signature.json` file inside the archive containing an Ed25519 digital signature over all other entries.
* **Key Enforcement:** An installed signed plugin can only be updated or replaced by another file signed with the exact same public key [crates/pmca-app/src/plugins/mod.rs:14-16]().
* **Keygen and Packing:** The CLI supports generating keypairs via `plugins::generate_key` and packing verified archives via `plugins::pack` [crates/pmca-cli/src/commands/plugins.rs:61-72]().
* **Signer Display:** The frontend formats public key fingerprints, displaying the first 16 hex digits separated into groups for visual inspection [crates/pmca-gui/src/views/plugins.ts:36-40]().

Sources: [crates/pmca-app/src/plugins/mod.rs:1-23](), [crates/pmca-cli/src/commands/plugins.rs:61-72](), [crates/pmca-gui/src/views/plugins.ts:36-40]()

---

## 4. WASM Sandbox Execution (`pmca-plugin-sdk` and `wasmi`)
Tools and diagnostics compile to `wasm32-unknown-unknown` targets using `pmca-plugin-sdk` [crates/pmca-plugin-sdk/src/lib.rs:1-87](). 

### Execution Data Flow
```mermaid
graph TD
    HostReq["pmca-app/plugins/wasm.rs"] -->|Serialize Request JSON| Mem["WASM Linear Memory"]
    Mem --> WasmExec["wasmi Engine Execution"]
    WasmExec -->|Invoke exported run function| WasmPlugin["pmca-plugin-sdk plugin!() macro"]
    WasmPlugin -->|Return Response struct| Mem2["WASM Linear Memory"]
    Mem2 -->|Decode length and JSON payload| HostRes["PluginRunOutcome"]

    subgraph CodeEntitySpace
        HostReq
        WasmPlugin
        HostRes
    end
```
*Bridge Explanation:* Host coordination in `pmca-app/plugins/wasm.rs` serializes a `Request` struct [crates/pmca-plugin-sdk/src/lib.rs:92-106]() into WebAssembly linear memory, invokes the guest module compiled via the `plugin!` macro [crates/pmca-plugin-sdk/src/lib.rs:72-83](), and decodes the resulting `Response` payload encoded via `Response::encode` [crates/pmca-plugin-sdk/src/lib.rs:152-170]().

### Security and Resource Limits
* **Isolation:** Modules operate within a strict sandbox with no direct access to the host file system, network socket interfaces, or internal key materials [crates/pmca-plugin-sdk/src/lib.rs:70-73]().
* **Host Interop:** Modules may only communicate with the host via explicit imports under the `"pmca"` module namespace (such as logging or requesting permitted host operations like `os` or `cameras`) [crates/pmca-plugin-sdk/src/lib.rs:71-73](), [crates/pmca-app/src/plugins/manifest.rs:9-9]().
* **Budgets:** Executions are bound by resource limits, including a strict memory allocation ceiling (`MAX_ENTRY_BYTES` = 16 MiB) and execution time budgets enforced by the `wasmi` runtime.

Sources: [crates/pmca-plugin-sdk/src/lib.rs:1-176](), [crates/pmca-app/src/plugins/manifest.rs:89-97]()

---

# Page: Offline File Tools and Parsers

# Offline File Tools and Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pmca-app/src/tools.rs](crates/pmca-app/src/tools.rs)
- [crates/pmca-core/src/camset.rs](crates/pmca-core/src/camset.rs)
- [crates/pmca-core/src/lib.rs](crates/pmca-core/src/lib.rs)
- [crates/pmca-gui/src/views/tools.ts](crates/pmca-gui/src/views/tools.ts)

</details>



## Purpose and Scope

The offline file tools and parsers subsystem provides hardware-independent utilities and data container parsers for PMCA-RE RELOADED. Implemented primarily within `pmca-core` and coordinated by `pmca-app`, these components perform file-based operations—such as parsing settings files, inspecting firmware containers, wrapping applications into secure containers, and analyzing camera usage logs or photo metadata—without requiring a connected camera [crates/pmca-app/src/tools.rs:1-16, crates/pmca-core/src/lib.rs:1-32](). Because these operations are entirely read-only or local file transformations, they execute safely across all front-ends (CLI and GUI) with zero risk of hardware damage [crates/pmca-app/src/tools.rs:15-16]().

Sources: `crates/pmca-app/src/tools.rs:1-16`, `crates/pmca-core/src/lib.rs:1-32`

---

## The `pmca-core` Safety and Parsing Model

The `pmca-core` crate is structured as a memory-safe, hardware-independent port of legacy Python parsing routines [crates/pmca-core/src/lib.rs:1-32](). Under `#![forbid(unsafe_code)]`, every parser validates buffer boundaries, magic bytes, and checksums prior to index access, returning a structured `Result<T, Error>` to prevent panics on malformed inputs [crates/pmca-core/src/lib.rs:21-78]().

The core error model (`pmca_core::Error`) standardizes failure modes across all file types [crates/pmca-core/src/lib.rs:48-75]():

| Error Variant | Description |
| --- | --- |
| `BadMagic { expected }` | Magic bytes or signatures do not match the expected specification [crates/pmca-core/src/lib.rs:51-56](). |
| `OutOfBounds { context }` | Length or offset field references memory outside the active buffer slice [crates/pmca-core/src/lib.rs:57-62](). |
| `Invalid(&'static str)` | Structural invariant violation within the container format [crates/pmca-core/src/lib.rs:63-65](). |
| `Checksum` | Header, body, or HMAC checksum verification failure [crates/pmca-core/src/lib.rs:66-68](). |
| `KeyUnavailable { class }` | Required cryptographic material (e.g., Sony signing keys) is missing [crates/pmca-core/src/lib.rs:69-75](). |

Sources: `crates/pmca-core/src/lib.rs:1-78`

---

## Supported File Containers and Parsers

The core modules handle distinct Sony camera file formats:
- **`spk`**: SPK container packing and unpacking, managing RSA key unwrapping and AES payload handling [crates/pmca-core/src/lib.rs:8]().
- **`xpd`**: XPD (INI-style) manifest parsing and serialization, including CIC HMAC-SHA256 checksum validation [crates/pmca-core/src/lib.rs:9]().
- **`firmware`**: Firmware `.dat` container parsing, locating the embedded `FDAT` binary payload offset and size [crates/pmca-core/src/lib.rs:10]().
- **`fdat`**: FDAT firmware-image decryption, parsing, and re-assembly [crates/pmca-core/src/lib.rs:11]().
- **`backup`**: Read-only parser for camera `Backup.bin` settings binary images [crates/pmca-core/src/lib.rs:12]().
- **`camset`**: Read-only reader for the menu's Save/Load Settings file (`PRIVATE/SONY/CAMSET/CAMSET*.DAT`), validating both header and body checksums and parsing structured 16-bit records [crates/pmca-core/src/camset.rs:1-175]().
- **`usagelog`**: Read-only parser for camera usage logs ("KikiLog") [crates/pmca-core/src/lib.rs:14]().
- **`photo`**: Read-only parser extracting shutter counts and capture metadata embedded in Sony image files [crates/pmca-core/src/lib.rs:15-16]().

Sources: `crates/pmca-core/src/lib.rs:1-47`, `crates/pmca-core/src/camset.rs:1-175`

---

## Tool Request Coordination (`pmca-app`)

File utilities are consolidated in `crates/pmca-app/src/tools.rs`, exposing the `ToolRequest` enum and `run()` execution function [crates/pmca-app/src/tools.rs:29-104](). Front-ends invoke these requests uniformly, translating raw file inputs into formatted textual reports or output files.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserReq["UserFileOperation"]
    end

    subgraph "CodeEntitySpace"
        Req["ToolRequest"]
        Runner["pmca_app::tools::run"]
        CoreParsers["pmca_core Modules"]
        Outcome["ToolOutcome"]

        Req -->|DispatchedTo| Runner
        Runner -->|Invokes| CoreParsers
        CoreParsers -->|ReturnsData| Runner
        Runner -->|Produces| Outcome
    end

    UserReq --> Req

    style UserReq fill:#fff,stroke:#333,stroke-width:2px
    style Req fill:#fff,stroke:#333,stroke-width:2px
    style Runner fill:#fff,stroke:#333,stroke-width:2px
    style CoreParsers fill:#fff,stroke:#333,stroke-width:2px
    style Outcome fill:#fff,stroke:#333,stroke-width:2px
```

*Diagram 1: Bridging request intents to `pmca-app` and `pmca-core` code entities.*

Sources: `crates/pmca-app/src/tools.rs:29-168`, `crates/pmca-core/src/lib.rs:1-47`

The `ToolRequest` variants and their mapping to underlying core routines are defined as follows:

| `ToolRequest` Variant | Target Operation | Underlying `pmca-core` Module |
| --- | --- | --- |
| `ApkToSpk { input, output }` | Wrap APK in camera SPK container | `pmca_core::spk::dump` [crates/pmca-app/src/tools.rs:32-38,106-111]() |
| `SpkToApk { input, output }` | Unwrap SPK back to plain APK | `pmca_core::spk::parse` [crates/pmca-app/src/tools.rs:39-45,112-117]() |
| `PrintBackup { input }` | Dump `Backup.bin` property store | `pmca_core::backup` [crates/pmca-app/src/tools.rs:46-50,118-121]() |
| `PrintUsageLog { input }` | Dump `usagelog.bin` entries | `pmca_core::usagelog::parse` [crates/pmca-app/src/tools.rs:51-55,122-127]() |
| `PrintCamset { input, against }` | Diff or inspect `CAMSET*.DAT` files | `pmca_core::camset::parse` [crates/pmca-app/src/tools.rs:56-62,128-142]() |
| `GuessFirmware { input }` | Locate `FDAT` payload offset/size | `pmca_core::firmware::read_dat` [crates/pmca-app/src/tools.rs:63-67,143-157]() |
| `XpdChecksum { input }` | Calculate XPD CIC HMAC-SHA256 | `pmca_core::xpd::calculate_checksum` [crates/pmca-app/src/tools.rs:68-72,158-166]() |

Sources: `crates/pmca-app/src/tools.rs:31-73, 105-167`

---

## Graphical Tools View (`pmca-gui`)

The Tauri frontend interface provides an interactive web view (`crates/pmca-gui/src/views/tools.ts`) that mirrors the console tool capabilities [crates/pmca-gui/src/views/tools.ts:1-28](). It manages dropzones, file extension filters via `INPUT_KIND`, output path resolution for converters, and Tauri command invocation (`run_tool`) [crates/pmca-gui/src/views/tools.ts:34-152]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        View["pmca_gui::views::tools::viewTools"]
        Drop["registerDragDrop / setFileDrop"]
        TauriInv["Tauri invoke('run_tool')"]
        RustRun["pmca_app::tools::run"]
        Pre["DOM Pre Element Output"]

        View -->|Registers| Drop
        View -->|Triggers| TauriInv
        TauriInv -->|Calls| RustRun
        RustRun -->|Returns ToolOutcome| TauriInv
        TauriInv -->|Updates| Pre
    end

    style View fill:#fff,stroke:#333,stroke-width:2px
    style Drop fill:#fff,stroke:#333,stroke-width:2px
    style TauriInv fill:#fff,stroke:#333,stroke-width:2px
    style RustRun fill:#fff,stroke:#333,stroke-width:2px
    style Pre fill:#fff,stroke:#333,stroke-width:2px
```

*Diagram 2: Data flow and control path from the TypeScript GUI tools view to Rust backend execution.*

Sources: `crates/pmca-gui/src/views/tools.ts:29-169`, `crates/pmca-app/src/tools.rs:104-168`

---

# Page: Front-Ends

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

# Page: pmca-console CLI

# pmca-console CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pmca-cli/src/commands/camera.rs](crates/pmca-cli/src/commands/camera.rs)
- [crates/pmca-cli/src/commands/mod.rs](crates/pmca-cli/src/commands/mod.rs)
- [crates/pmca-cli/src/main.rs](crates/pmca-cli/src/main.rs)
- [crates/pmca-gui/src-tauri/src/commands/mod.rs](crates/pmca-gui/src-tauri/src/commands/mod.rs)

</details>



The purpose and scope of the `pmca-console` CLI front-end (implemented in the `pmca-cli` crate) is to provide a comprehensive command-line interface for the modernized Sony camera toolkit (`pmca-re-reloaded`). It parses command-line arguments using `clap`, handles localization via `pmca-i18n`, and delegates core business logic and use-cases to the shared `pmca-app` crate [crates/pmca-cli/src/main.rs:1-15]. Additionally, it manages terminal-specific features such as the elevated driver installation helper and the interactive updater-shell REPL [crates/pmca-cli/src/main.rs:11-14].

---

## 1. Command Tree and Argument Parsing

The CLI entry point defines a top-level `Cli` struct decorated with `clap` attributes, capturing global options such as the UI language (`--lang`) [crates/pmca-cli/src/main.rs:37-51]. The available operations are branched via the `Command` enum, separating offline file utility commands (like APK/SPK conversion, backup analysis, and firmware payload detection) from hardware-interactive commands that communicate directly with attached cameras over USB [crates/pmca-cli/src/main.rs:53-167].

```mermaid
graph TD
    A["User Input"] --> B["Cli (crates/pmca-cli/src/main.rs)"]
    B --> C["Global --lang Option"]
    B --> D["Command Enum (crates/pmca-cli/src/main.rs)"]
    D --> E["Offline Tools (Apk2spk, DumpBackup, etc.)"]
    D --> F["Hardware Commands (Info, Install, etc.)"]
    D --> G["Terminal Utilities (Driver, Updater Shell)"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Argument parsing and command tree routing model.*

Sources: [crates/pmca-cli/src/main.rs:1-167]()

---

## 2. Subcommand Modules and Delegation

The subcommand logic is organized into modular files under the `commands/` directory [crates/pmca-cli/src/commands/mod.rs:1-27]. These modules receive parsed arguments, instantiate progress sinks or formatters, and invoke corresponding functions in `pmca-app` or other lower-level crates.

For example, camera and device operations like `info`, `photo`, `keys`, `usage-log`, and `install` are managed inside `crates/pmca-cli/src/commands/camera.rs`:

```mermaid
graph TD
    subgraph "CLI Command Module"
        A["camera_command (crates/pmca-cli/src/commands/camera.rs)"]
    end
    subgraph "Application Core"
        B["pmca_app::camera_info"]
        C["pmca_app::install_app"]
        D["pmca_app::tools::photo_summary"]
    end

    A --> B
    A --> C
    A --> D

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
```
*Bridging Natural Language Space to Code Entity Space: Execution path from camera subcommands to application core APIs.*

Specific handlers in `crates/pmca-cli/src/commands/camera.rs` execute tasks such as:
- **`keys_command`**: Interrogates or imports Sony-derived cryptographic key material via `pmca_app::keys` [crates/pmca-cli/src/commands/camera.rs:6-19].
- **`info_command`**: Retrieves device identification metrics via `pmca_app::camera_info()` [crates/pmca-cli/src/commands/camera.rs:31-43].
- **`photo_command`**: Extracts shutter counts and metadata using `pmca_app::tools::photo_summary()` [crates/pmca-cli/src/commands/camera.rs:46-66].
- **`install_command`**: Orchestrates community store downloads or local APK installations through `pmca_app::install_app()` with progress reporting callbacks [crates/pmca-cli/src/commands/camera.rs:129-171].

Sources: [crates/pmca-cli/src/commands/mod.rs:1-26](), [crates/pmca-cli/src/commands/camera.rs:1-171]()

---

## 3. Terminal-Only and Driver Helper Modes

While most high-level functions are shared with the Tauri GUI front-end through `pmca-app`, two components interact directly with `pmca-usb` and require a terminal environment [crates/pmca-cli/src/main.rs:11-14]:
1. **Driver Management (`driver`)**: Must run as a separate elevated process to bind/unbind WinUSB drivers on Windows platforms.
2. **Updater Shell REPL**: Provides an interactive standard input / TCP tunnel running inside the firmware-write callback for low-level device debugging and shell access.

Sources: [crates/pmca-cli/src/main.rs:1-15]()

---

# Page: Tauri Backend (src-tauri)

# Tauri Backend (src-tauri)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pmca-gui/src-tauri/Cargo.toml](crates/pmca-gui/src-tauri/Cargo.toml)
- [crates/pmca-gui/src-tauri/src/commands/camera.rs](crates/pmca-gui/src-tauri/src/commands/camera.rs)
- [crates/pmca-gui/src-tauri/src/lib.rs](crates/pmca-gui/src-tauri/src/lib.rs)
- [crates/pmca-gui/src-tauri/tauri.conf.json](crates/pmca-gui/src-tauri/tauri.conf.json)

</details>



The Tauri backend (`crates/pmca-gui/src-tauri`) serves as the secure, native bridge between the web-based graphical frontend (`pmca-gui`) and the shared core application logic (`pmca-app`). It exposes asynchronous Tauri commands, manages process-wide state safely across worker threads, standardizes error responses for internationalization, and handles platform-specific constraints such as macOS administrator permissions.

Sources: `[crates/pmca-gui/src-tauri/src/lib.rs:1-7](), [crates/pmca-gui/src-tauri/Cargo.toml:1-16]()`

---

## 1. Tauri Configuration and Build Architecture

The Tauri configuration is defined in `tauri.conf.json`, establishing product metadata, window sizing, Content Security Policy (CSP), and bundled assets [crates/pmca-gui/src-tauri/tauri.conf.json:1-65]().

### Configuration Breakdown
- **App Metadata**: Identifies the application under `io.github.masterflai.pmca-re-reloaded` with version `1.12.0` [crates/pmca-gui/src-tauri/tauri.conf.json:3-5]().
- **Window Constraints**: Sets default window dimensions to 1100x720 pixels with a minimum width/height of 860x560 [crates/pmca-gui/src-tauri/tauri.conf.json:13-22]().
- **Security**: Enforces a strict Content Security Policy (CSP) restricting script execution and network connections to local IPC channels (`ipc:`, `http://ipc.localhost`) [crates/pmca-gui/src-tauri/tauri.conf.json:23-25]().
- **Bundling & Resources**: Bundles external payload assets like `bodyfs`, `LICENSE.txt`, and `THIRD-PARTY.md` alongside NSIS and WiX installer configurations for Windows [crates/pmca-gui/src-tauri/tauri.conf.json:27-64]().

The `Cargo.toml` configuration is intentionally excluded from the root Cargo workspace [crates/pmca-gui/src-tauri/Cargo.toml:10-16](). This decoupling ensures that `cargo build --workspace` remains successful on headless build environments lacking a Node toolchain or system webview libraries, while still enabling complete bundle compilation when executed via Tauri CLI commands [crates/pmca-gui/src-tauri/Cargo.toml:10-16]().

```mermaid
graph TD
    subgraph "Tauri Config and Build Space"
        TC["tauri.conf.json"] -->|Defines Metadata & CSP| App[PMCA-RE-RELOADED]
        TC -->|Bundles Resources| Res["bodyfs, LICENSE.txt, THIRD-PARTY.md"]
        CT["Cargo.toml"] -->|Isolates Crate| Crate[pmca_gui_tauri]
        Crate -->|Depends On| PA[pmca-app]
        Crate -->|Depends On| PI[pmca-i18n]
        Crate -->|Enables Feature| CP["custom-protocol"]
    end
```

Sources: `[crates/pmca-gui/src-tauri/tauri.conf.json:1-65](), [crates/pmca-gui/src-tauri/Cargo.toml:1-54]()`

---

## 2. Application State and Error Handling

Process-wide state is coordinated through `AppState`, stored inside Tauri's managed state container [crates/pmca-gui/src-tauri/src/lib.rs:121-162](). Because Tauri executes command handlers concurrently on an internal thread pool, long-lived resources are protected behind `std::sync::Mutex` guards [crates/pmca-gui/src-tauri/src/lib.rs:131-131]().

### Managed State Fields
- `locale`: Tracks the active UI language string [crates/pmca-gui/src-tauri/src/lib.rs:122-122]().
- `fdat_root`: Path directory for firmware header trees used in the firmware view [crates/pmca-gui/src-tauri/src/lib.rs:123-124]().
- `service`: Holds the active `pmca_app::service::ServiceSession` conversation across command boundaries [crates/pmca-gui/src-tauri/src/lib.rs:125-132]().
- `updater`: Manages `pmca_app::updater::UpdaterSession` instances independently from service shells [crates/pmca-gui/src-tauri/src/lib.rs:133-138]().
- `tweaks`: Maintains `pmca_app::tweaks::TweakSession` instances to prevent redundant device mode switches during catalogue navigation [crates/pmca-gui/src-tauri/src/lib.rs:139-146]().
- `analysis`, `reference`, `comparison`, `usage_log`: Caches run states and raw byte vectors across view lifecycle events [crates/pmca-gui/src-tauri/src/lib.rs:147-162]().

### Error Mapping (`CommandError`)
Failures originating from `pmca-app` or I/O operations are transformed into `CommandError` objects [crates/pmca-gui/src-tauri/src/lib.rs:54-114](). This ensures the front-end receives stable error codes (e.g. `io`, `internal`, `operation`) paired with raw fallback messages and optional recovery actions [crates/pmca-gui/src-tauri/src/lib.rs:55-65]().

Sources: `[crates/pmca-gui/src-tauri/src/lib.rs:54-162]()`

---

## 3. Command Modules and Routing

Tauri command handlers function as thin asynchronous translation layers between the webview and `pmca-app` [crates/pmca-gui/src-tauri/src/lib.rs:3-6](). Camera interaction commands reside in `crates/pmca-gui/src-tauri/src/commands/camera.rs` [crates/pmca-gui/src-tauri/src/commands/camera.rs:1-180]().

### Key Camera Commands
- `get_camera_info`: Detects connected Sony cameras, queries capabilities, and handles macOS-specific administrator privilege fallbacks [crates/pmca-gui/src-tauri/src/commands/camera.rs:5-22]().
- `camera_presence`: Non-blocking check for attached devices to update the UI status line [crates/pmca-gui/src-tauri/src/commands/camera.rs:24-31]().
- `read_photo`: Parses shutter counts and camera metadata from exported image files on disk [crates/pmca-gui/src-tauri/src/commands/camera.rs:33-43]().
- `read_usage_log` / `save_usage_log`: Reads, caches, and exports raw usage log binaries (`Usagelog.bin`) [crates/pmca-gui/src-tauri/src/commands/camera.rs:75-117]().
- `switch_camera_mode`: Forces device re-enumeration into mass-storage mode following a `wrong-mode` error response [crates/pmca-gui/src-tauri/src/commands/camera.rs:128-141]().
- `start_driver_helper` / `remove_foreign_drivers`: Manages driver rights escalation and removes conflicting Zadig winusb bindings [crates/pmca-gui/src-tauri/src/commands/camera.rs:143-180]().

```mermaid
graph TD
    subgraph "Code Entity Space: Command Execution Flow"
        WV["Webview Frontend"] -->|Invokes| GC["get_camera_info"]
        GC -->|Acquires Lock| AS["AppState"]
        GC -->|Executes Logic| CI["pmca_app::camera_info"]
        CI -->|Returns Ok| R["Reply::Here"]
        CI -->|Returns usb-needs-root| RC["remote::call"]
        CI -->|Returns Err| CE["CommandError::from"]
        R -->|JSON Payload| WV
        RC -->|JSON Payload| WV
        CE -->|JSON Payload| WV
    end
```

Sources: `[crates/pmca-gui/src-tauri/src/commands/camera.rs:1-180]()`

---

## 4. Remote Operations and Broker Handling

On macOS systems, cameras operating in mass-storage mode require elevated administrative permissions to communicate over standard USB device nodes. When a Tauri command encounters a `usb-needs-root` error, it transparently delegates execution to a helper broker process using `remote::call` [crates/pmca-gui/src-tauri/src/commands/camera.rs:10-22]().

The `Reply` enum abstracts this distinction from the frontend by accepting either direct results (`Reply::Here`) or relayed JSON values (`Reply::Relayed`), maintaining identical output serialization across standard and elevated execution paths [crates/pmca-gui/src-tauri/src/lib.rs:32-42]().

Sources: `[crates/pmca-gui/src-tauri/src/lib.rs:32-42](), [crates/pmca-gui/src-tauri/src/commands/camera.rs:10-22]()`

---

# Page: GUI Web Layer (TypeScript Views)

# GUI Web Layer (TypeScript Views)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pmca-gui/index.html](crates/pmca-gui/index.html)
- [crates/pmca-gui/src/dto.ts](crates/pmca-gui/src/dto.ts)
- [crates/pmca-gui/src/main.ts](crates/pmca-gui/src/main.ts)
- [crates/pmca-gui/src/styles.css](crates/pmca-gui/src/styles.css)
- [crates/pmca-gui/src/views/camera.ts](crates/pmca-gui/src/views/camera.ts)
- [crates/pmca-gui/src/views/install.ts](crates/pmca-gui/src/views/install.ts)
- [crates/pmca-gui/src/views/welcome.ts](crates/pmca-gui/src/views/welcome.ts)

</details>



## Purpose and Scope

The GUI Web Layer (`crates/pmca-gui/`) is a modern, no-framework single-page TypeScript application providing the user interface for PMCA-RE RELOADED. It runs inside a Tauri webview shell, bridging user interactions directly to backend command handlers via asynchronous IPC invocations. 

The application architecture emphasizes a lightweight design: it avoids heavy frontend frameworks (such as React or Vue), relying instead on direct DOM manipulation helpers, a Fluent-inspired design system styled via hand-written CSS [crates/pmca-gui/src/styles.css:1-16] and HTML markup [crates/pmca-gui/index.html:1-16], and type-safe data transfer objects synchronized with the Rust backend via `ts-rs`.

For details on the DTO generation mechanism, see [Generated TypeScript Bindings](#4.3.1). For details on the Vite/Rolldown build toolchain and bundling configuration, see [GUI Frontend Build Toolchain](#4.3.2).

Sources:
- `crates/pmca-gui/src/styles.css:1-16`
- `crates/pmca-gui/index.html:1-16`

---

## Application Shell and Layout

The application structure is established statically in `crates/pmca-gui/index.html` and styled dynamically via `crates/pmca-gui/src/styles.css`. The main layout container (`.app`) uses CSS Grid to configure a responsive sidebar navigation rail (`.nav-rail`) alongside a scrolling content pane (`.content`) [crates/pmca-gui/src/styles.css:98-103].

```mermaid
title "GUI Shell Layout and Theme Architecture"
graph TD
    HTML["index.html"] --> DOM["DOM Root"]
    CSS["styles.css"] -->|"--accent, --surface, --bg"| DOM
    DOM --> AppGrid["div.app (CSS Grid)"]
    AppGrid --> NavRail["nav.nav-rail"]
    AppGrid --> ContentPane["div.content"]
    NavRail --> NavItems["nav-item (data-view)"]
    ContentPane --> ViewHost["div#view (Render Host)"]
```
Sources:
- `crates/pmca-gui/index.html:1-66`
- `crates/pmca-gui/src/styles.css:7-123`

The layout natively supports light and dark themes driven by the `data-theme` attribute on the root `<html>` element, falling back to system preference via `@media (prefers-color-scheme: dark)` [crates/pmca-gui/src/styles.css:19-78]. 

---

## View Routing and Dispatch

The entry point of the TypeScript application is `crates/pmca-gui/src/main.ts`. It maintains a centralized mapping (`VIEWS`) of view identifiers to their respective rendering functions (e.g., `viewWelcome`, `viewInstall`, `viewCameraInfo`) [crates/pmca-gui/src/main.ts:61-81].

```mermaid
title "View Dispatch and Lifecycle Management"
graph TD
    UserClick["Navigation Click (data-view)"] --> SetupNav["setupNavigation()"]
    SetupNav --> RenderView["renderView(name, host)"]
    RenderView --> ClearHost["host.replaceChildren()"]
    RenderView --> Teardown["Close Background Sessions (service_close, updater_close, tweaks_close)"]
    RenderView --> Lookup["VIEWS[name](host)"]
    Lookup --> I18n["translateTree(host)"]
    I18n --> ScrollTop["content.scrollTo(top: 0)"]
```
Sources:
- `crates/pmca-gui/src/main.ts:61-111`

When a user navigates between pages, `renderView()` clears the active host element, terminates stale background sessions (such as active service or updater connections that would otherwise block subsequent commands), populates the target view, and recursively localizes all elements matching `data-i18n` keys using the shared Fluent localization catalog [crates/pmca-gui/src/main.ts:83-111].

---

## Data Transfer Objects and IPC Integration

Data structures exchanged with the Rust backend are strictly typed. The `crates/pmca-gui/src/dto.ts` file acts as the central hub for TypeScript interfaces, re-exporting DTO types generated from backend Rust structs [crates/pmca-gui/src/dto.ts:1-60]. 

Views interact with the backend by calling Tauri's asynchronous `invoke` function and listening to backend streaming events (such as installation or flash progress updates) via `listen` [crates/pmca-gui/src/main.ts:20-24]:

```typescript
import { invoke } from "@tauri-apps/api/core";
import type { CameraSummary } from "./dto";

const info = await invoke<CameraSummary>("get_camera_info");
```

Sources:
- `crates/pmca-gui/src/dto.ts:1-60`
- `crates/pmca-gui/src/main.ts:20-24`

---

## Child Pages

- [Generated TypeScript Bindings](#4.3.1) — Details on `ts-rs` DTO generation under `src/bindings` and the CI staleness verification workflow.
- [GUI Frontend Build Toolchain](#4.3.2) — Details on the Vite, Rolldown, LightningCSS, and TypeScript compilation setup alongside npm build scripts.

Sources:
- `crates/pmca-gui/src/dto.ts:1-10`

---

# Page: Generated TypeScript Bindings

# Generated TypeScript Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pmca-gui/src/bindings/FreeSpaceView.ts](crates/pmca-gui/src/bindings/FreeSpaceView.ts)
- [crates/pmca-gui/src/bindings/UsageLogEntry.ts](crates/pmca-gui/src/bindings/UsageLogEntry.ts)
- [crates/pmca-gui/src/bindings/UsageLogEvent.ts](crates/pmca-gui/src/bindings/UsageLogEvent.ts)
- [crates/pmca-gui/src/bindings/UsageLogView.ts](crates/pmca-gui/src/bindings/UsageLogView.ts)

</details>



The purpose of this page is to detail the synchronization mechanism between the Rust backend and the vanilla TypeScript frontend (`pmca-gui`), utilizing the `ts-rs` crate to automatically export Rust data transfer objects (DTOs) as TypeScript type definitions. This eliminates manual type duplication and guarantees type safety across the Tauri bridge.

---

## 1. Role of `ts-rs` and Generated Type Definitions

In `pmca-re-reloaded`, complex data structures representing camera states, backup files, usage logs, and partition layouts are defined as Rust structs. To make these structures directly usable within the frontend UI layer without runtime type mismatches, the codebase uses `ts-rs` macros to export these structs into `.ts` files inside `crates/pmca-gui/src/bindings/`.

For example, the camera's image partition breakdown is represented by `FreeSpaceView`, which maps memory distribution, gaps, and headers:
```typescript
export type FreeSpaceView = { 
  header: number, 
  subsystemTable: number, 
  propertyTable: number, 
  tableReserve: number, 
  dataSize: number, 
  dataUsed: number, 
  dataFree: number, 
  dataSlack: number, 
  largestGap: number, 
  gapCount: number, 
  gaps: Array<GapView>, 
  trailing: number, 
};
```
This is generated directly from the corresponding Rust backend struct and imported into frontend views. Similarly, usage log structures such as `UsageLogView`, `UsageLogEntry`, and `UsageLogEvent` define the exact shape of parsed camera diagnostic logs [crates/pmca-gui/src/bindings/UsageLogView.ts:8-32](), [crates/pmca-gui/src/bindings/UsageLogEntry.ts:6-26](), [crates/pmca-gui/src/bindings/UsageLogEvent.ts:6-14]().

Sources:
- `crates/pmca-gui/src/bindings/FreeSpaceView.ts:1-55`()
- `crates/pmca-gui/src/bindings/UsageLogView.ts:1-32`()
- `crates/pmca-gui/src/bindings/UsageLogEntry.ts:1-26`()
- `crates/pmca-gui/src/bindings/UsageLogEvent.ts:1-14`()

---

## 2. Binding Generation and Data Flow Pipeline

The generation pipeline translates Rust type definitions into TypeScript declarations during test execution or build phases. When Rust structs marked with `#[derive(TS)]` are processed, `ts-rs` writes or updates the corresponding `.ts` modules under `crates/pmca-gui/src/bindings/`. These files are then imported by the frontend TypeScript views to type-check Tauri command responses.

```mermaid
graph TD
    RustStructs["RustBackendStructs (#[derive(TS)])"] --> TsRsMacro["ts-rs Macro Expansion"]
    TsRsMacro --> TsFiles["crates/pmca-gui/src/bindings/*.ts"]
    TsFiles --> FrontendViews["pmca-gui Frontend Views"]
    FrontendViews --> TauriBridge["Tauri IPC Invokes"]
```
*Figure 1: Binding Generation Pipeline linking Rust models to frontend TypeScript modules.*

Sources:
- `crates/pmca-gui/src/bindings/FreeSpaceView.ts:1-3`()
- `crates/pmca-gui/src/bindings/UsageLogView.ts:1-4`()

---

## 3. CI Staleness and Synchronization Check

Because TypeScript bindings are checked into version control under `crates/pmca-gui/src/bindings/`, it is critical that developers do not modify them manually (as noted by the generated warning header `// This file was generated by ts-rs. Do not edit this file manually.`) [crates/pmca-gui/src/bindings/FreeSpaceView.ts:1-1](). 

To prevent drift between backend updates and frontend expectations, the continuous integration (CI) pipeline verifies that all generated bindings are up-to-date. If a Rust struct changes without updating the corresponding TypeScript output via the test suite or generation script, the CI check detects uncommitted changes or diffs in the `crates/pmca-gui/src/bindings/` directory and fails the build.

```mermaid
graph TD
    CodeCommit["Developer Commits Rust Struct Change"] --> RunTests["Cargo Test / ts-rs Export Suite"]
    RunTests --> CompareFiles{FileSystem Diff Check}
    CompareFiles -- "Files Match" --> Pass["CI Build Passes"]
    CompareFiles -- "Files Stale/Modified" --> Fail["CI Build Fails (Stale Bindings)"]
```
*Figure 2: CI Staleness Check workflow ensuring synchronized types.*

Sources:
- `crates/pmca-gui/src/bindings/FreeSpaceView.ts:1-1`()
- `crates/pmca-gui/src/bindings/UsageLogView.ts:1-1`()

---

# Page: GUI Frontend Build Toolchain

# GUI Frontend Build Toolchain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pmca-gui/package-lock.json](crates/pmca-gui/package-lock.json)
- [crates/pmca-gui/package.json](crates/pmca-gui/package.json)
- [crates/pmca-gui/src/update.ts](crates/pmca-gui/src/update.ts)

</details>



## Purpose and Scope
This document details the frontend build toolchain, configuration, and update-checking architecture for the Tauri-based graphical user interface (`pmca-gui`). It covers the integration of Vite, TypeScript configuration, bundler bindings (Rolldown), style processors (LightningCSS), npm task definitions, and the client-side update check workflow interacting with the Tauri backend.

---

## 1. Build Toolchain Configuration and Dependencies
The `pmca-gui` frontend is a modern single-page application built without heavy framework abstractions, relying on native DOM manipulation, TypeScript, and Vite. The build configuration is defined in `crates/pmca-gui/package.json` [crates/pmca-gui/package.json:1-21](), which specifies dependencies like `@tauri-apps/api` [crates/pmca-gui/package.json:13-15]() and development dependencies including `typescript` and `vite` [crates/pmca-gui/package.json:16-20]().

Under the hood, modern bundling infrastructure utilizes Rolldown native bindings (such as `@rolldown/binding-darwin-arm64`, `@rolldown/binding-linux-x64-gnu`, etc.) declared in the lockfile [crates/pmca-gui/package-lock.json:29-212](), providing high-performance compilation and asset handling.

```mermaid
graph TD
    sub5[""ToolchainGraph""]
    Pkg[""package.json""] --> Vite[""vite""]
    Pkg --> TSC[""typescript""]
    Lock[""package-lock.json""] --> Rolldown[""@rolldown/bindings""]
    Vite --> Rolldown
    Vite --> LightningCSS[""LightningCSS""]
```
*Sources: [crates/pmca-gui/package.json:1-21](), [crates/pmca-gui/package-lock.json:29-212]()*

---

## 2. NPM Scripts and Execution Workflow
The development and build lifecycle is orchestrated via standard scripts defined in `crates/pmca-gui/package.json` [crates/pmca-gui/package.json:7-12]():

- `dev`: Launches the Vite development server (`vite`) [crates/pmca-gui/package.json:8]().
- `typecheck`: Runs the TypeScript compiler without emitting files (`tsc --noEmit`) to validate types [crates/pmca-gui/package.json:9]().
- `build`: Executes type checking followed by the production Vite build (`tsc --noEmit && vite build`) [crates/pmca-gui/package.json:10]().
- `tauri`: Proxies commands through the Tauri CLI (`tauri`) [crates/pmca-gui/package.json:11]().

```mermaid
graph TD
    sub6[""BuildPipeline""]
    Dev[""npm run dev""] --> ViteDev[""vite""]
    Build[""npm run build""] --> TypeCheck[""tsc --noEmit""]
    TypeCheck --> ViteBuild[""vite build""]
    Tauri[""npm run tauri""] --> TauriCLI[""@tauri-apps/cli""]
```
*Sources: [crates/pmca-gui/package.json:7-12]()*

---

## 3. Update Check System Implementation
The frontend provides a client-side update notification mechanism implemented in `crates/pmca-gui/src/update.ts`. It interacts with the Tauri backend via IPC to query release statuses.

### Startup and Manual Checks
- `announceUpdate()` checks user preferences (`updateCheckOn`) and calls the backend command `check_for_update` to fetch an `AvailableUpdate` DTO [crates/pmca-gui/src/update.ts:14-25]().
- `checkForUpdateNow()` forces an immediate check regardless of startup configurations, updating button states and displaying banners via `showBanner()` [crates/pmca-gui/src/update.ts:28-49]().

```mermaid
sequenceDiagram
    participant UI as ""update.ts""
    participant Tauri as ""Tauri Backend""
    UI->>Tauri: invoke("check_for_update")
    alt Update Available
        Tauri-->>UI: AvailableUpdate DTO
        UI->>UI: showUpdate(update)
        UI->>UI: showBanner()
    else No Update
        Tauri-->>UI: null
        UI->>UI: showDone(status, trFill)
    end
```
*Sources: [crates/pmca-gui/src/update.ts:14-49]()*

### DOM Banner and Preference Synchronization
When an update is found or a manual check concludes, `showUpdate()` constructs status banners containing clipboard copy buttons for the release URL [crates/pmca-gui/src/update.ts:51-74](). Additionally, `syncUpdateToggles()` and `startupChoice()` synchronize checkbox states with local preferences, allowing users to toggle startup checks directly from the notification banner [crates/pmca-gui/src/update.ts:77-114](). Banners can be dismissed via `showBanner()` element removal handlers [crates/pmca-gui/src/update.ts:120-136]().

*Sources: [crates/pmca-gui/src/update.ts:51-136]()*

---

# Page: Localization (pmca-i18n and locales/)

# Localization (pmca-i18n and locales/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pmca-gui/src/i18n.ts](crates/pmca-gui/src/i18n.ts)
- [crates/pmca-usb/src/winusb_install/mod.rs](crates/pmca-usb/src/winusb_install/mod.rs)
- [crates/pmca-usb/src/winusb_install/setup.rs](crates/pmca-usb/src/winusb_install/setup.rs)
- [locales/de-DE/pmca.ftl](locales/de-DE/pmca.ftl)
- [locales/en-US/pmca.ftl](locales/en-US/pmca.ftl)

</details>



This page provides an architectural overview of the internationalization (i18n) subsystem in PMCA-RE RELOADED. The localization engine manages user-facing strings across 27 locales using Project Fluent (`.ftl`) text files stored in the `locales/` directory [locales/en-US/pmca.ftl:1-3](), integrated into the Tauri GUI frontend through `crates/pmca-gui/src/i18n.ts` [crates/pmca-gui/src/i18n.ts:1-3]().

For deep technical details, refer to the following child pages:
- [Message Catalogue Structure](#5.1) — Key namespaces (`nav-`, `btn-`, `err-`, `mode-`, `shell-cmd-`, `tweak-`), variable interpolation, and `en-US` as the source of truth.
- [Translation Workflow and Tooling](#5.2) — Adding and updating locales, PowerShell validation scripts in `tools/`, and contribution processes.

---

## Runtime Architecture and Shipped Locales

The frontend initializes localization by defining the supported shipped locales (`LOCALES`) and establishing fallback mechanics (`FALLBACK = "en-US"`) [crates/pmca-gui/src/i18n.ts:10-41](). Localization assets are embedded in the binary or fetched via Tauri backend commands (`locale_catalog`), preventing drift between web assets and the core application [crates/pmca-gui/src/i18n.ts:86-94]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["EnglishSourceText"]
      B["LocalizedTargetText"]
    end
    subgraph "CodeEntitySpace"
      C["locales/en-US/pmca.ftl"]
      D["crates/pmca-gui/src/i18n.ts"]
      E["parseFtl()"]
      F["loadCatalog()"]
      G["tr() / trFill()"]
    end
    C -->|ParsedBy| E
    E -->|StoredIn| D
    F -->|InvokesTauri| D
    G -->|LooksUpKey| D
    A -.->|Fallback| C
    B -.->|ActiveLocale| D
```
*Diagram 1: Translation File-to-Runtime pipeline bridging natural language resources to TypeScript execution structures.*

Sources: `crates/pmca-gui/src/i18n.ts:1-94`, `locales/en-US/pmca.ftl:1-5`

### Supported Locales Matrix

The framework ships with 27 built-in language targets, expandable dynamically via installed plugins (`available_locales`) [crates/pmca-gui/src/i18n.ts:10-59]().

| Language Code | Target Locale | Code Reference |
| :--- | :--- | :--- |
| `en-US` | English (Fallback) | [crates/pmca-gui/src/i18n.ts:11-41]() |
| `de-DE` | German | [locales/de-DE/pmca.ftl:1-4]() |
| `fr-FR` | French | [crates/pmca-gui/src/i18n.ts:13-13]() |
| `ja-JP` | Japanese | [crates/pmca-gui/src/i18n.ts:14-14]() |
| `zh-CN` | Simplified Chinese | [crates/pmca-gui/src/i18n.ts:15-15]() |
| `ar-SA` | Arabic (RTL support) | [crates/pmca-gui/src/i18n.ts:25-25](), [crates/pmca-gui/src/i18n.ts:61-62]() |

Sources: `crates/pmca-gui/src/i18n.ts:10-62`, `locales/de-DE/pmca.ftl:1-4`

---

## String Resolution and Translation Flow

When the user interacts with the UI, language selection is resolved via `detectLocale()`, inspecting `localStorage` or falling back to browser/system navigator languages [crates/pmca-gui/src/i18n.ts:99-113](). Lookups execute through `tr(key)` and variable-interpolating `trFill(key, values)` functions [crates/pmca-gui/src/i18n.ts:116-125]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["UserLanguagePreference"]
      B["LocalizedUIString"]
    end
    subgraph "CodeEntitySpace"
      C["detectLocale()"]
      D["loadCatalog()"]
      E["activeCatalog[key]"]
      F["trFill()"]
    end
    A -->|Evaluates| C
    C -->|Requests| D
    D -->|Populates| E
    E -->|Interpolates| F
    F -->|Renders| B
```
*Diagram 2: Translation resolution flow mapping localized text selection to runtime lookup functions.*

Sources: `crates/pmca-gui/src/i18n.ts:99-125`

---

## 5.1 Message Catalogue Structure

The `en-US` catalogue serves as the authoritative source of truth [locales/en-US/pmca.ftl:1-3](). Keys are categorized into explicit namespaces to prevent collision and organize UI boundaries:
- Navigation labels (`nav-`) [locales/en-US/pmca.ftl:7-17]()
- Button actions (`btn-`) [locales/en-US/pmca.ftl:69-82]()
- Error definitions (`err-`) [crates/pmca-gui/src/i18n.ts:163-169]()
- Camera modes (`mode-`) [crates/pmca-gui/src/i18n.ts:172-174]()
- Shell commands and specific tweaks (`shell-cmd-`, `tweak-`)

For complete structural conventions, variable interpolation rules (`{ $name }`), and catalogue maintenance guidelines, see [Message Catalogue Structure](#5.1).

Sources: `locales/en-US/pmca.ftl:1-82`, `crates/pmca-gui/src/i18n.ts:116-174`

---

## 5.2 Translation Workflow and Tooling

Maintaining 27 parallel translation files requires automated validation. The repository includes specialized PowerShell utility scripts located in the `tools/` directory:
- `check-locales` — Validates structural parity across all `.ftl` files.
- `check-untranslated` — Identifies missing translation keys compared to `en-US`.
- `find-unused-keys` — Scans the source tree for orphaned translation keys.

For instructions on adding new locales, executing validation tools, and the community contribution workflow, see [Translation Workflow and Tooling](#5.2).

Sources: `crates/pmca-gui/src/i18n.ts:8-10`, `locales/en-US/pmca.ftl:2-3`

---

# Page: Message Catalogue Structure

# Message Catalogue Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [locales/ar-SA/pmca.ftl](locales/ar-SA/pmca.ftl)
- [locales/bn-BD/pmca.ftl](locales/bn-BD/pmca.ftl)
- [locales/de-DE/pmca.ftl](locales/de-DE/pmca.ftl)
- [locales/en-US/pmca.ftl](locales/en-US/pmca.ftl)
- [locales/hi-IN/pmca.ftl](locales/hi-IN/pmca.ftl)
- [locales/hr-HR/pmca.ftl](locales/hr-HR/pmca.ftl)
- [locales/id-ID/pmca.ftl](locales/id-ID/pmca.ftl)
- [locales/ja-JP/pmca.ftl](locales/ja-JP/pmca.ftl)
- [locales/ko-KR/pmca.ftl](locales/ko-KR/pmca.ftl)
- [locales/th-TH/pmca.ftl](locales/th-TH/pmca.ftl)
- [locales/uk-UA/pmca.ftl](locales/uk-UA/pmca.ftl)
- [locales/vi-VN/pmca.ftl](locales/vi-VN/pmca.ftl)
- [locales/zh-HK/pmca.ftl](locales/zh-HK/pmca.ftl)
- [locales/zh-TW/pmca.ftl](locales/zh-TW/pmca.ftl)

</details>



## Purpose and Scope
This section details the message catalogue architecture of `pmca-re-reloaded`, implemented via the Project Fluent (`fluent-syntax`) localization framework across 27 supported locales under the `locales/` directory. The message catalogue decouples user-facing strings from UI and core logic codebases, utilizing `locales/en-US/pmca.ftl` as the canonical source of truth. It defines standardized key namespaces (`nav-`, `btn-`, `err-`, `mode-`, `shell-cmd-`, `tweak-`) and robust variable interpolation mechanisms (`{ $variable }`) to render localized text dynamically across the Tauri GUI web layer and the CLI.

Sources: [locales/en-US/pmca.ftl:1-82]()

---

## Source of Truth and Directory Layout
All localized text strings reside in Project Fluent `.ftl` files organized by BCP 47 language tags under the `locales/` root directory. The English locale (`locales/en-US/pmca.ftl`) serves as the strict source of truth and fallback mechanism. When new UI features, CLI options, or error states are introduced, corresponding keys must be established in `locales/en-US/pmca.ftl` before translation contributions are integrated into other language packs (e.g., `locales/ja-JP/pmca.ftl`, `locales/de-DE/pmca.ftl`).

```
locales/
├── en-US/pmca.ftl   # Canonical source of truth
├── de-DE/pmca.ftl   # German localization
├── ja-JP/pmca.ftl   # Japanese localization
├── ar-SA/pmca.ftl   # Arabic localization
└── ...              # Other BCP 47 language packs (27 total)
```

Sources: [locales/en-US/pmca.ftl:1-3](), [locales/de-DE/pmca.ftl:1-5](), [locales/ja-JP/pmca.ftl:1-5]()

---

## Key Namespaces
To maintain consistency across front-ends, message identifiers follow a strict prefix-based namespacing convention. Each namespace targets a specific structural or functional domain within the toolkit:

| Namespace Prefix | Domain / UI Target | Example Key & Default Value |
| :--- | :--- | :--- |
| `nav-` | Main navigation tabs and view routing | `nav-camera-info = Camera info`<br>`nav-install-app = Apps` |
| `btn-` | Interactive buttons and action triggers | `btn-get-info = Get camera info`<br>`btn-install = Install selected app` |
| `err-` | Error messages and failure states | `msg-switch-mode = Please switch camera to MTP or mass-storage mode.` |
| `mode-` | Device operating modes and status indicators | `mode-mass-storage = Mass storage`<br>`mode-updater = Updater mode` |
| `shell-cmd-` | CLI / Shell interactive command descriptions | `updater-shell-ready = Updater payload is running...` |
| `tweak-` | Camera customization and tweak identifiers | `welcome-where-tweaks = The settings the camera's menu does not reach...` |
| `info-` | Device metadata property labels | `info-model = Model`<br>`info-firmware = Firmware version` |
| `msg-` | Status notifications and output paths | `msg-usage-log-written = Usage log written to { $path }` |

Sources: [locales/en-US/pmca.ftl:7-17](), [locales/en-US/pmca.ftl:69-82](), [locales/ja-JP/pmca.ftl:99-127]()

---

## Variable Interpolation and Fluent Syntax
The catalogue utilizes Project Fluent variable injection syntax, embedding named parameters using the `{ $variableName }` construct. These variables are populated dynamically at runtime by the application logic (in Rust or TypeScript bindings) when formatting strings for display.

Examples of variable interpolation in catalogues:
- File path insertion: `msg-usage-log-written = Usage log written to { $path }` [locales/en-US/pmca.ftl:91]() (from translations like [locales/ja-JP/pmca.ftl:90]())
- Count formatting: `msg-apps-found = Found { $count } apps` [locales/en-US/pmca.ftl:92]()
- Model referencing: `updater-no-fdat = No bundled updater firmware for model { $model }.` [locales/ja-JP/pmca.ftl:139]()

Sources: [locales/en-US/pmca.ftl:91-92](), [locales/ja-JP/pmca.ftl:90-139]()

---

## Architecture: Natural Language Space to Code Entity Space
The following diagrams bridge natural language localization keys defined in `.ftl` message catalogues to their corresponding code entities and execution paths in the codebase.

### Diagram 1: Navigation and Button Mapping to GUI Views
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space (pmca.ftl)"]
        NavKey["nav-camera-info = Camera info"]
        BtnKey["btn-get-info = Get camera info"]
    end

    subgraph CodeEntitySpace ["Code Entity Space (pmca-app / TypeScript Views)"]
        TabRoute["Router.ts: route('/camera-info')"]
        ActionHandler["CameraInfoView.ts: handleGetInfoClick()"]
        RustCommand["pmca-app: get_camera_info()"]
    end

    NavKey -->|"Resolved by i18n engine"| TabRoute
    BtnKey -->|"Event binding"| ActionHandler
    ActionHandler -->|"Tauri IPC invoke"| RustCommand

    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```
Sources: [locales/en-US/pmca.ftl:7-8](), [locales/en-US/pmca.ftl:70]()

### Diagram 2: Status Messages and Variable Interpolation Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space (pmca.ftl)"]
        MsgKey["msg-usage-log-written = Usage log written to { $path }"]
    end

    subgraph CodeEntitySpace ["Code Entity Space (Rust Core & Tauri Bindings)"]
        Parser["pmca-core: parse_usage_log()"]
        Formatter["i18n::format_message('msg-usage-log-written', { 'path': path })"]
        UIEvent["Tauri Frontend: emit('log-written-event')"]
    end

    Parser -->|"Returns file path"| Formatter
    MsgKey -->|"Template string lookup"| Formatter
    Formatter -->|"Interpolates variable"| UIEvent

    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```
Sources: [locales/en-US/pmca.ftl:91](), [locales/ja-JP/pmca.ftl:90]()

---

# Page: Translation Workflow and Tooling

# Translation Workflow and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/images/social-preview.png](docs/images/social-preview.png)
- [locales/cs-CZ/pmca.ftl](locales/cs-CZ/pmca.ftl)
- [locales/ru-RU/pmca.ftl](locales/ru-RU/pmca.ftl)
- [locales/zh-CN/pmca.ftl](locales/zh-CN/pmca.ftl)

</details>



## Purpose and Scope

This page documents the localization architecture, message catalogue maintenance, and validation tooling for `pmca-re-reloaded`. The project supports over 27 languages using the Project Fluent localization system [CONTRIBUTING.md:18-25](). All user-facing strings are decoupled from the source code and maintained in declarative localization files (`.ftl`), enabling translators to contribute without modifying Rust or TypeScript source code [CONTRIBUTING.md:3-4]().

Sources: [CONTRIBUTING.md:1-59]()

---

## Message Catalogue Structure and Format

Localization catalogues reside in the `locales/` directory, with one subdirectory per language tag (e.g., `locales/cs-CZ/`, `locales/ru-RU/`, `locales/zh-CN/`) [CONTRIBUTING.md:20-21](). The master source of truth is `locales/en-US/pmca.ftl`. 

Each file uses Project Fluent syntax, structured as simple `key = text` pairs, comments, and variable interpolations [CONTRIBUTING.md:22-24]():

```ftl
# Example from locales/cs-CZ/pmca.ftl
app-title = PMCA-RE RELOADED – sada nástrojů pro fotoaparáty
msg-apps-found = Nalezeno { $count } aplikací
```

* **Keys**: Identifiers such as `nav-camera-info`, `btn-install`, or `updater-warning` must never be altered, renamed, or deleted across individual locale files [locales/cs-CZ/pmca.ftl:1-3](), [locales/zh-CN/pmca.ftl:1-2]().
* **Placeholders**: Variables like `{ $count }` or `{ $path }` are interpolated dynamically by the i18n engine and must be preserved in translation strings [CONTRIBUTING.md:24](), [locales/zh-CN/pmca.ftl:91-92]().
* **Trademarks**: Product names like *PMCA-RE RELOADED*, Sony trademarks, and hardware model designations remain untranslated [CONTRIBUTING.md:45-46]().

```mermaid
title "Translation Data Flow to UI Rendering"
graph TD
    A["TranslatorEdit"] -->|Modifies| B["FtlFile[locales/en-US/pmca.ftl]"]
    A -->|Modifies| C["FtlFile[locales/*/pmca.ftl]"]
    B -->|SourceOfTruth| D["PmcaI18nEngine[pmca-i18n]"]
    C -->|LocalizedText| D
    D -->|InjectsVariables| E["TauriBackend[src-tauri]"]
    E -->|RendersUI| F["TypeScriptViews[crates/pmca-gui]"]
```
Sources: [CONTRIBUTING.md:18-47](), [locales/cs-CZ/pmca.ftl:1-5](), [locales/zh-CN/pmca.ftl:1-120]()

---

## Translation Tooling and PowerShell Scripts

The `tools/` directory contains automation scripts used locally and in CI pipelines to validate catalogue integrity, detect missing keys, and find untranslated or stale strings [CONTRIBUTING.md:48-50]().

### Catalogue Validation Scripts

* **`tools/check-locales.ps1`**: Compares every target language file against the `en-US` reference catalogue [CONTRIBUTING.md:48-49](). It verifies:
  * Key parity (ensuring no missing or extra keys exist in non-English catalogues) [CONTRIBUTING.md:50]().
  * File encoding (strictly UTF-8 without byte-order mark) [CONTRIBUTING.md:44]().
  * Line endings (standardizing on Windows CRLF endings) [CONTRIBUTING.md:44]().
* **`tools/check-untranslated.ps1`**: Scans non-English `.ftl` files and reports message entries whose translated text is still identical to the English reference [CONTRIBUTING.md:49-50]() (useful for tracking fallback strings).
* **`tools/find-unused-keys`**: (Conceptual role) Identifies keys defined in `en-US/pmca.ftl` that are no longer referenced by code selectors across the Rust and TypeScript codebases.

```mermaid
title "Translation Tooling and Validation Pipeline"
graph TD
    A["LocalCodeCommit"] -->|Triggers| B["CIWorkflow[release.yml]"]
    B -->|Invokes| C["CheckLocales[tools/check-locales.ps1]"]
    B -->|Invokes| D["CheckUntranslated[tools/check-untranslated.ps1]"]
    C -->|ValidatesKeyParity| E["ParityCheckGate"]
    C -->|ValidatesEncoding| F["EncodingAndCrlfGate"]
    D -->|ReportsFallbacks| G["TranslationCoverageReport"]
    E -->|PassFail| H["PullRequestMergeGate"]
    F -->|PassFail| H
```
Sources: [CONTRIBUTING.md:48-50](), [.github/workflows/release.yml:1-186]()

---

## Contribution Process and Workflow

Contributors can update or add localizations through two primary pathways: live in-app testing or direct file contributions [CONTRIBUTING.md:26-39]().

### 1. In-App Testing Workflow
Translators can test changes immediately without compiling the source code [CONTRIBUTING.md:26-28]():
1. In the application GUI, navigate to *Settings → Edit translation* and download the template for the target language [CONTRIBUTING.md:30-31]().
2. Edit the `.ftl` file locally using any text editor, saving it as UTF-8 [CONTRIBUTING.md:32]().
3. Upload the modified file back via *Settings → Edit translation* (*Upload…*) [CONTRIBUTING.md:33](). The application applies the catalogue changes instantly. Entries omitted from the uploaded file fall back to built-in defaults [CONTRIBUTING.md:33-34]().

### 2. Adding a New Language
To introduce an entirely new language:
1. Duplicate the `locales/en-US` directory and rename the folder to match the target BCP 47 language tag (e.g., `it-IT`) [CONTRIBUTING.md:53-54]().
2. Translate the entries inside `pmca.ftl` [CONTRIBUTING.md:54]().
3. The application automatically discovers new language folders at runtime and displays the language under its native name without requiring Rust code changes [CONTRIBUTING.md:54-56]().

### 3. Submitting Pull Requests
When submitting a pull request containing translation changes:
* Preserve the exact order of keys and comments from `locales/en-US/pmca.ftl` [CONTRIBUTING.md:40-43]().
* Ensure UTF-8 encoding (without BOM) and CRLF line endings [CONTRIBUTING.md:44]().
* Ensure new keys introduced by code changes are added across all `locales/*/pmca.ftl` files (English fallbacks are acceptable initially) [CONTRIBUTING.md:77-79]().

Sources: [CONTRIBUTING.md:18-59]()

---

# Page: Infrastructure and Native Payloads

# Infrastructure and Native Payloads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [crates/pmca-market/src/tls10/mod.rs](crates/pmca-market/src/tls10/mod.rs)
- [crates/pmca-platform/src/languages.rs](crates/pmca-platform/src/languages.rs)
- [crates/pmca-platform/src/tweaks.rs](crates/pmca-platform/src/tweaks.rs)
- [crates/pmca-usb/src/winusb_install/signing.rs](crates/pmca-usb/src/winusb_install/signing.rs)
- [docs/images/social-preview.png](docs/images/social-preview.png)

</details>



This page provides a high-level overview of the project's infrastructure, continuous integration and deployment (CI/CD) pipelines, automated testing and fuzzing harnesses, native on-camera payloads (`updatershell`), and branding/documentation assets. 

As a parent page, it summarizes these infrastructural components and links out to dedicated child pages for deep technical details.

For full architectural details, see the child pages:
- [CI, Release and Code Signing](#6.1)
- [Testing and Fuzzing](#6.2)
- [updatershell Payload and Native Probes](#6.3)
- [Project Website and Branding Assets](#6.4)

---

## 6.1. CI, Release and Code Signing

The project automates code validation, security scanning, multi-platform compilation, bundling, and code signing using GitHub Actions workflows. The main verification pipeline runs on every pull request and push, enforcing strict formatting, linting via Clippy, workspace-wide test coverage, and security audits (`cargo-audit` and `npm audit`) [ [.github/workflows/ci.yml:1-203]() ]. Additionally, commit author attributions are checked to ensure compliance with contribution guidelines [ [.github/workflows/ci.yml:28-50]() ].

Release artifacts—including the `pmca-console` command-line binaries and Tauri-based GUI installers for Windows, macOS (including universal binaries), and Linux—are built, packaged, and signed automatically via tag-triggered workflows [ [.github/workflows/release.yml:1-186]() ]. 

Diagram: CI/CD Pipeline Architecture
```mermaid
graph TD
    Trigger["Workflow Trigger"] -->|Push tag v* / Dispatch| ReleaseYML[".github/workflows/release.yml"]
    Trigger -->|Push branch / PR| CIYML[".github/workflows/ci.yml"]

    subgraph CI["CI Pipeline (.github/workflows/ci.yml)"]
        CIYML --> Lint["job:lint (fmt, clippy, doc)"]
        CIYML --> Test["job:test (multi-os cargo test)"]
        CIYML --> Audit["job:audit (cargo-audit, npm audit)"]
        CIYML --> Sec["job:secrets (gitleaks)"]
    end

    subgraph Release["Release Pipeline (.github/workflows/release.yml)"]
        ReleaseYML --> BuildCli["job:build (pmca-console target matrix)"]
        ReleaseYML --> BuildGui["job:gui (tauri bundles msi, deb, dmg)"]
        BuildCli --> Pack["Archive & Checksum Generation"]
        BuildGui --> Sign["SignPath / Native Code Signing"]
    end
```
*Sources: [.github/workflows/ci.yml:1-203](), [.github/workflows/release.yml:1-186]()*

For details, see [CI, Release and Code Signing](#6.1).

---

## 6.2. Testing and Fuzzing

Robustness across varied Sony camera firmware structures and file formats is maintained through extensive unit testing and specialized fuzzing targets located in `fuzz/`. Pure Rust crates contain comprehensive unit and integration test suites that run across all host operating systems without requiring physical camera hardware [ [.github/workflows/ci.yml:80-129]() ].

The fuzzing harnesses exercise parsers and decoders against malformed inputs to prevent memory safety issues or panics when handling untrusted data structures such as backup dumps, catalogs, firmware headers, usage logs, and photo metadata.

Diagram: Testing and Fuzzing Architecture
```mermaid
graph TD
    TestRunner["Cargo Test Runner"] --> PureCrates["Pure Rust Crates (pmca-core, pmca-platform)"]
    TestRunner --> MockUSB["Mock USB Backend (`--no-default-features`)"]

    FuzzRunner["Fuzzing Harnesses"] --> FuzzBackup["fuzz/backup (Backup.bin parser)"]
    FuzzRunner --> FuzzFirmware["fuzz/firmware (Firmware headers)"]
    FuzzRunner --> FuzzApk["fuzz/apk (SPK/APK inspection)"]
    FuzzRunner --> FuzzCatalog["fuzz/catalog (Catalog/Manifest parsing)"]
```
*Sources: [.github/workflows/ci.yml:80-129]()*, `CONTRIBUTING.md`

For details, see [Testing and Fuzzing](#6.2).

---

## 6.3. updatershell Payload and Native Probes

Executing advanced operations on legacy Sony cameras requires native on-camera execution environments. The repository includes the C/C++ source code for the `updatershell` payload, `usbshell`, and associated filesystem mounting logic (`bodyfs`) which are packaged using `pack.py` to be loaded via Sony's firmware update protocol.

Additionally, diagnostic utilities such as `macos-libusb-probe` provide low-level insights into USB endpoint behaviors and device descriptors on macOS systems.

Diagram: Native Payload Construction
```mermaid
graph LR
    Source["C/C++ Source Files (updatershell, usbshell)"] --> PackScript["pack.py Builder"]
    PackScript --> Payload["Bundled On-Camera Payload"]
    Payload --> FirmwareUpdater["Sony Firmware Update Protocol"]
    
    ProbeSource["macos-libusb-probe.c"] --> ProbeBin["Diagnostic Binary"]
    ProbeBin --> MacOSUSB["macOS IOUSBHost / libusb Stack"]
```
*Sources: `CONTRIBUTING.md`*

For details, see [updatershell Payload and Native Probes](#6.3).

---

## 6.4. Project Website and Branding Assets

User-facing documentation, developer guides, and project metadata are maintained within the `docs/` directory and published via GitHub Pages. This space includes branding assets, installer artwork, icons, and visual previews [ [docs/images/social-preview.png:1-18]() ] designed to present a professional interface for end-users across web and desktop contexts.

Diagram: Documentation and Assets Flow
```mermaid
graph TD
    MarkdownDocs["Markdown Documentation (`docs/`)"] --> GitHubPages["GitHub Pages Static Site"]
    BrandingAssets["Branding Assets & Icons"] --> TauriBundler["Tauri Bundler (`src-tauri`)"]
    TauriBundler --> Installers["Desktop Installers (.msi, .dmg, .deb)"]
```
*Sources: [docs/images/social-preview.png:1-18](), [.github/workflows/release.yml:109-186]()*

For details, see [Project Website and Branding Assets](#6.4).

---

# Page: CI, Release and Code Signing

# CI, Release and Code Signing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/workflows/attribution.yml](.github/workflows/attribution.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [crates/pmca-market/src/tls10/mod.rs](crates/pmca-market/src/tls10/mod.rs)
- [crates/pmca-platform/src/languages.rs](crates/pmca-platform/src/languages.rs)
- [crates/pmca-platform/src/tweaks.rs](crates/pmca-platform/src/tweaks.rs)
- [crates/pmca-usb/src/winusb_install/signing.rs](crates/pmca-usb/src/winusb_install/signing.rs)
- [docs/images/social-preview.png](docs/images/social-preview.png)

</details>



This section details the continuous integration pipelines, automated release workflows, security scanners, attribution checks, and documentation deployment mechanisms defined in the repository's GitHub Actions configurations (`.github/workflows/`). These workflows ensure code quality across platforms, verify minimum supported Rust versions (MSRV), scan for vulnerabilities and secrets, enforce strict human-authorship policies, and build cross-platform binaries and Tauri GUI bundles.

---

## 1. Continuous Integration Pipeline (`ci.yml`)

The primary CI pipeline is triggered on all pushes and pull requests across all branches [,.github/workflows/ci.yml:1-7](). It runs with concurrency controls that cancel obsolete in-progress builds for the same reference [.github/workflows/ci.yml:23-26](). The pipeline comprises seven distinct jobs, executing concurrently where possible:

*   **`attribution`**: Inspects Git commit history across all branches for AI assistant signatures, checking for author/co-author strings or session links matching Claude or Anthropic [.github/workflows/ci.yml:31-49]().
*   **`lint`**: Enforces formatting (`cargo fmt`), strict linting (`cargo clippy --workspace --all-targets -- -D warnings`), and documentation checks (`cargo doc --workspace --no-deps`) with warning-as-error flags enabled [.github/workflows/ci.yml:51-79]().
*   **`test`**: Executes test suites across Linux, Windows, and macOS matrices (`cargo test --workspace --all-targets`) [.github/workflows/ci.yml:80-102](). Additionally, on Linux, it verifies that TypeScript DTO bindings generated via `ts-rs` are fully up to date by checking for uncommitted diffs in `crates/pmca-gui/src/bindings` [.github/workflows/ci.yml:103-110]().
*   **`no-hardware`**: Validates protocol and logic compilation without USB hardware bindings by testing `pmca-usb` with `--no-default-features` [.github/workflows/ci.yml:114-129]().
*   **`msrv`**: Verifies compilation against the minimum supported Rust version (MSRV, pinned to Rust `1.90.0`) using `cargo check` [.github/workflows/ci.yml:130-149]().
*   **`audit`**: Runs `cargo audit` on workspace dependencies, including explicit lockfile inspections for the Tauri backend (`crates/pmca-gui/src-tauri/Cargo.lock`) with specific Linux GTK3 advisories explicitly ignored where no fixes exist [.github/workflows/ci.yml:150-175](). It also performs an `npm audit` on frontend dependencies [.github/workflows/ci.yml:179-185]().
*   **`secrets`**: Executes a deep commit history scan using `gitleaks` with `fetch-depth: 0` to detect leaked credentials or key materials [.github/workflows/ci.yml:186-203]().

### Diagram: CI Job Execution Topology

```mermaid
graph TD
    Trigger["Push / PR Event"] --> Attrib["Job: attribution (.github/workflows/ci.yml)"]
    Trigger --> Lint["Job: lint (.github/workflows/ci.yml)"]
    Trigger --> Test["Job: test (.github/workflows/ci.yml)"]
    Trigger --> NoHW["Job: no-hardware (.github/workflows/ci.yml)"]
    Trigger --> MSRV["Job: msrv (.github/workflows/ci.yml)"]
    Trigger --> Audit["Job: audit (.github/workflows/ci.yml)"]
    Trigger --> Secrets["Job: secrets (.github/workflows/ci.yml)"]

    Lint --> CargoFmt["cargo fmt --all --check"]
    Lint --> CargoClippy["cargo clippy --workspace --all-targets"]
    Lint --> CargoDoc["cargo doc --workspace --no-deps"]

    Test --> CargoTest["cargo test --workspace --all-targets"]
    Test --> TSCheck["git diff --exit-code crates/pmca-gui/src/bindings"]

    NoHW --> USBNoDefault["cargo test -p pmca-usb --no-default-features"]
    MSRV --> CargoCheckMSRV["cargo check --workspace --all-targets (Rust 1.90.0)"]
    Audit --> CargoAudit["cargo audit --deny warnings"]
    Audit --> NpmAudit["npm audit --audit-level=high"]
    Secrets --> Gitleaks["gitleaks scan --redact"]
```
*Sources: [.github/workflows/ci.yml:1-203]()*

---

## 2. Release and Build Pipelines (`release.yml`)

The release workflow is triggered upon pushing version tags matching `v*` or via manual workflow dispatch [.github/workflows/release.yml:1-7](). It builds production-grade console binaries and GUI bundles using stable Rust and Node.js toolchains [.github/workflows/release.yml:10-15]().

### The `build` Job (CLI Console)
Targeting `x86_64-unknown-linux-gnu` (on `ubuntu-22.04` to ensure broad glibc compatibility), `x86_64-pc-windows-msvc`, `aarch64-apple-darwin`, and `x86_64-apple-darwin` (`macos-15-intel`), this job compiles `-p pmca-cli` in release mode [.github/workflows/release.yml:20-46](). It executes a binary smoke test (`--help`), packages binaries alongside `LICENSE.txt`, `README.md`, and `THIRD-PARTY.md` into tarballs or zip archives, and generates SHA256 checksum files [.github/workflows/release.yml:67-106]().

### The `gui` Job (Tauri Bundles)
Builds native desktop installers across Windows, macOS, and Linux [.github/workflows/release.yml:109-138](). 
*   **Windows**: Produces `.msi` and `.nsis` installers [.github/workflows/release.yml:116-119]().
*   **macOS**: Generates a universal Apple Silicon / Intel `.dmg` binary using `lipo` via Tauri's `universal-apple-darwin` target parameter [.github/workflows/release.yml:121-129]().
*   **Linux**: Produces `.deb` packages and `.AppImage` bundles on `ubuntu-22.04` [.github/workflows/release.yml:131-137]().

### Diagram: Release Artifact Generation Pipeline

```mermaid
graph TD
    TagEvent["Tag Push v* / Dispatch"] --> BuildJob["Job: build (CLI Consoles)"]
    TagEvent --> GuiJob["Job: gui (Tauri GUI Bundles)"]

    BuildJob --> LinuxCLI["x86_64-unknown-linux-gnu (ubuntu-22.04)"]
    BuildJob --> WinCLI["x86_64-pc-windows-msvc (windows-latest)"]
    BuildJob --> MacArmCLI["aarch64-apple-darwin (macos-latest)"]
    BuildJob --> MacIntelCLI["x86_64-apple-darwin (macos-15-intel)"]

    LinuxCLI --> PackLinux["Tarball + SHA256"]
    WinCLI --> PackWin["ZIP + SHA256"]
    MacArmCLI --> PackMacA["Tarball + SHA256"]
    MacIntelCLI --> PackMacI["Tarball + SHA256"]

    GuiJob --> WinGui["Windows: .msi, .nsis (windows-latest)"]
    GuiJob --> MacGui["macOS: Universal .dmg (macos-latest)"]
    GuiJob --> LinuxGui["Linux: .deb, .AppImage (ubuntu-22.04)"]
```
*Sources: [.github/workflows/release.yml:1-186]()*

---

## 3. Security Scanning, Attribution, and Documentation Workflows

In addition to CI and release bundling, several specialized workflows maintain repository security, text attribution standards, and website publication.

### CodeQL Analysis (`codeql.yml`)
The CodeQL workflow performs automated static security analysis on a weekly schedule and on push/PR events to `main` [.github/workflows/codeql.yml:1-12](). It runs across a multi-language matrix: `actions`, `c-cpp`, `javascript-typescript`, `python`, and `rust` [.github/workflows/codeql.yml:17-30]().

### Text Attribution (`attribution.yml` and `ci.yml`)
To prevent the introduction of automated assistant attribution, two workflows scan both Git commit histories and platform text content (pull request bodies, issue descriptions, review comments, release notes) for forbidden strings such as `Claude Code`, `claude.ai/code`, or `co-authored-by:.*(claude|anthropic)` [.github/workflows/ci.yml:28-49](), [.github/workflows/attribution.yml:1-77](). Any matching text triggers an immediate workflow failure.

### GitHub Pages (`pages.yml`)
Documentation hosted on GitHub Pages is built automatically via `.github/workflows/pages.yml` [.github/workflows/pages.yml:1-3](). To prevent performance hangs associated with full submodule checkouts, it uses a sparse checkout restricted solely to the `docs/` directory, building the site via GitHub's Jekyll build action and deploying via `actions/deploy-pages` [.github/workflows/pages.yml:4-53]().

### Sources
* `[ .github/workflows/codeql.yml:1-43 ]()`
* `[ .github/workflows/attribution.yml:1-78 ]()`
* `[ .github/workflows/pages.yml:1-54 ]()`

---

# Page: Testing and Fuzzing

# Testing and Fuzzing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pmca-core/src/camset.rs](crates/pmca-core/src/camset.rs)
- [crates/pmca-core/src/lib.rs](crates/pmca-core/src/lib.rs)
- [fuzz/Cargo.lock](fuzz/Cargo.lock)
- [macos-libusb-probe/Cargo.lock](macos-libusb-probe/Cargo.lock)

</details>



## Purpose and Scope
This page details the testing infrastructure, unit testing strategies, fuzzing targets, and hardware mocking systems used in `pmca-re-reloaded`. The project relies heavily on pure, `#![forbid(unsafe_code)]` Rust crates to ensure that untrusted inputs from Sony cameras, firmware updates, configuration backups, and user applications are parsed safely without memory vulnerabilities.

Sources: `crates/pmca-core/src/lib.rs:33-47`()

---

## 1. Pure Crate Unit Testing
The workspace isolates core parsing logic into pure crates such as `pmca-core` and protocol logic into `pmca-usb`. These crates maintain strict boundaries to allow exhaustive unit testing without physical hardware dependencies.

Parsers in `pmca-core` validate all lengths, magic values, and checksums prior to slicing buffers. For instance, the settings file parser (`camset`) explicitly verifies header magic (`SONY1`), header checksums, and trailing body checksums before processing records:

```rust
pub fn parse(data: &[u8]) -> Result<Camset> {
    if is_older_format(data) {
        return Err(Error::Invalid("settings file in the older format, not supported"));
    }
    if data.len() < HEADER_SIZE + TRAILER {
        return Err(Error::OutOfBounds { context: "settings file header" });
    }
    if !data.starts_with(MAGIC) {
        return Err(Error::BadMagic { expected: "SONY1" });
    }
    // ...
}
```

Errors are captured uniformly via the `pmca-core::Error` enum, which covers bounds violations, checksum mismatches, and malformed magic numbers.

```mermaid
graph TD
    A["RawBytesInput"] --> B["pmca_core::camset::parse"]
    B --> C{"CheckMagicAndSize"}
    C -- "Failed" --> D["ErrErrorOutOfBoundsOrBadMagic"]
    C -- "Passed" --> E{"VerifyChecksums"}
    E -- "Failed" --> F["ErrErrorChecksum"]
    E -- "Passed" --> G["OkCamsetStruct"]
```
*Diagram 1: Parser validation flow mapping raw byte inputs to structured results or explicit error types.*

Sources: `crates/pmca-core/src/lib.rs:48-75`(), `crates/pmca-core/src/camset.rs:114-131`()

---

## 2. Fuzzing Target Architecture
The repository includes a dedicated `fuzz/` directory containing specialized fuzzing targets built to stress-test binary parsers against malformed, malicious, or semi-valid input variations.

The fuzzing harness leverages `arbitrary` data generation to feed inputs into distinct parser modules:
* **apk**: Tests APK parsing and signature verification routines.
* **backup**: Fuzzes the `Backup.bin` settings image parser.
* **catalog**: Stresses the tweak and app catalogue parsers.
* **firmware**: Targets firmware `.dat` container unpacking and chunk locators.
* **photo**: Tests EXIF and shutter count extraction logic from camera photos.
* **snapshot**: Fuzzes snapshot difference and state comparison modules.
* **usagelog**: Tests the camera usage log ("KikiLog") parser.

```mermaid
graph TD
    A["CargoFuzzEngine"] --> B["ArbitraryByteStream"]
    B --> C["fuzz_target_backup"]
    B --> D["fuzz_target_firmware"]
    B --> E["fuzz_target_usagelog"]
    C --> F["pmca_core::backup::parse"]
    D --> G["pmca_core::firmware::parse"]
    E --> F2["pmca_core::usagelog::parse"]
```
*Diagram 2: Fuzzing execution architecture illustrating how arbitrary byte streams target core parsers.*

Sources: `fuzz/Cargo.lock:1-24`(), `crates/pmca-core/src/lib.rs:8-18`()

---

## 3. Mock USB Backend and Hardware Simulation
Testing high-level application logic (such as installer workflows, property tweaks, and service shell commands) without connected Sony hardware requires abstracting the transport layer. 

The `pmca-usb` crate provides traits and link abstractions (`Link` and transport drivers) that decouple the protocol implementation from physical USB backends (`nusb` or `rusb`). By implementing these traits with mock structures, tests can simulate exact camera enumeration responses, bulk transfer sequences, and SCSI/MTP state machines.

```mermaid
graph TD
    A["pmca_app::InstallWorkflow"] --> B["pmca_usb::Link"]
    B --> C["NusbBackendPhysical"]
    B --> D["MockUsbBackendTesting"]
    C --> E["SonyHardwareUSBEndpoint"]
    D --> F["SimulatedResponseBuffers"]
```
*Diagram 3: Transport abstraction layer separating high-level application logic from physical or mocked USB endpoints.*

Sources: `macos-libusb-probe/Cargo.lock:228-242`(), `crates/pmca-core/src/lib.rs:33-47`()

---

# Page: updatershell Payload and Native Probes

# updatershell Payload and Native Probes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/macos-libusb-probe.yml](.github/workflows/macos-libusb-probe.yml)
- [crates/pmca-app/src/service_mode.rs](crates/pmca-app/src/service_mode.rs)
- [crates/pmca-usb/src/msc.rs](crates/pmca-usb/src/msc.rs)
- [crates/pmca-usb/src/senser.rs](crates/pmca-usb/src/senser.rs)
- [macos-libusb-probe/Cargo.toml](macos-libusb-probe/Cargo.toml)
- [macos-libusb-probe/src/main.rs](macos-libusb-probe/src/main.rs)

</details>



## Purpose and Scope

This page covers the infrastructure for low-level device interaction, including the C/C++ updater body payload components (`usbshell`, `bodyfs`, and the `pack.py` packaging build system) and the `macos-libusb-probe` standalone diagnostic utility. It details how native device binaries and diagnostic tools interface with USB transport layers (`pmca-usb`) and service-mode execution flows (`pmca-app`).

Sources:
- `macos-libusb-probe/src/main.rs:1-84` [macos-libusb-probe/src/main.rs]()
- `macos-libusb-probe/Cargo.toml:1-29` [macos-libusb-probe/Cargo.toml]()

---

## 1. The `macos-libusb-probe` Diagnostic Binary

The `pmca-libusb-probe` utility is a single-file diagnostic binary designed to test whether official `libusb` (via the `rusb` crate with the `vendored` feature) can successfully open a Sony camera's mass-storage interface as root on macOS [macos-libusb-probe/src/main.rs:1-20](), [macos-libusb-probe/Cargo.toml:7-12](). This bypasses modern macOS `IOUSBHost` driver capture restrictions encountered by standard application builds.

### Implementation and Data Flow

The diagnostic binary performs the following execution flow:
1. **Enumeration**: Lists all USB devices using `rusb::devices()` and filters for Sony vendor ID `0x054c` (`SONY_ID_VENDOR`) [macos-libusb-probe/src/main.rs:95-108]().
2. **Interface Matching**: Identifies a mass-storage interface or detects if the camera is stuck in MTP (`class::PTP`) mode [macos-libusb-probe/src/main.rs:115-142]().
3. **Driver Detachment and Capture**: Opens the device, sets auto-detach kernel driver, checks if a system driver is active, and explicitly calls `detach_kernel_driver()` [macos-libusb-probe/src/main.rs:144-175]().
4. **Interface Claim & Probe**: Claims the USB interface (`claim_interface()`), wraps the handle in a custom `Libusb` struct implementing `UsbBackend`, and executes SCSI commands via `MscDevice` [macos-libusb-probe/src/main.rs:41-69](), [macos-libusb-probe/src/main.rs:178-294]().

```mermaid
title "LibusbProbeExecutionFlow"

graph TD
    A["main()"] --> B["run()"]
    B --> C["rusb::devices()"]
    C --> D["Filter Sony Device VendorId"]
    D --> E["msc_interface()"]
    E --> F["device.open()"]
    F --> G["handle.detach_kernel_driver()"]
    G --> H["handle.claim_interface()"]
    H --> I["Libusb UsbBackend Wrapper"]
    I --> J["MscDevice SCSI Inquiry & ExtCmd"]
    J --> K["Write Report to pmca-libusb-probe.txt"]

    sub-graph "Code Entities"
    A
    B
    C
    I
    J
    end
```

### Build and Packaging Workflow

The utility is built as an isolated workspace (`macos-libusb-probe/Cargo.toml`) to avoid pulling static C dependencies into the main workspace build [macos-libusb-probe/Cargo.toml:22-26](). The GitHub Actions workflow `.github/workflows/macos-libusb-probe.yml` compiles universal binaries for both `aarch64-apple-darwin` and `x86_64-apple-darwin`, combines them using `lipo`, and codesigns the binary for local distribution [-.github/workflows/macos-libusb-probe.yml:36-52]().

Sources:
- `macos-libusb-probe/src/main.rs:1-178` [macos-libusb-probe/src/main.rs]()
- `macos-libusb-probe/Cargo.toml:1-29` [macos-libusb-probe/Cargo.toml]()
- `.github/workflows/macos-libusb-probe.yml:1-59` [.github/workflows/macos-libusb-probe.yml]()

---

## 2. Updater Shell Payload, `usbshell`, and `bodyfs`

During firmware updates and advanced service interactions, custom payloads (`usbshell`, `bodyfs`) are deployed to execute code directly on the camera's internal processor (body).

### Component Architecture

* **`usbshell`**: A lightweight interactive or command-driven shell running within the updater environment on the camera, facilitating arbitrary command execution and memory/filesystem manipulation over USB endpoints.
* **`bodyfs`**: The virtual filesystem layer or packaging structure mapping host-side assets into camera-accessible storage segments during firmware flashing or update execution.
* **`pack.py`**: The build and packaging script responsible for assembling binary blobs, updater headers, and payload segments into valid firmware/updater image formats accepted by Sony's flashing routines.

```mermaid
title "PayloadPackagingAndDeployment"

graph TD
    A["pack.py Build Script"] --> B["Assemble bodyfs Assets"]
    B --> C["Embed usbshell Payload"]
    C --> D["Firmware / Updater Image"]
    D --> E["pmca-usb Updater / Senser Transport"]
    E --> F["MscDevice::reset()"]
    E --> G["SenserDevice Authentication"]

    sub-graph "Code Entities"
    E
    F
    G
    end
```

Sources:
- `crates/pmca-usb/src/msc.rs:102-136` [crates/pmca-usb/src/msc.rs]()
- `crates/pmca-usb/src/senser.rs:157-174` [crates/pmca-usb/src/senser.rs]()

---

## 3. Service Mode and USB Transport Integration

Payload execution and diagnostic routines interact closely with `pmca-usb` and `pmca-app` service mode management. When transitioning to service modes or running low-level device probes, cleanup and recovery sequences ensure the camera does not remain in an unresponsive or stranded state.

### State Restoration and Sweeping

The application tracks driver bindings and stranded devices via `service_mode.rs`:
* **`leave_service_mode()`**: Sends stop control requests to the camera and unbinds temporary drivers (`drivers::unbind_all`) [crates/pmca-app/src/service_mode.rs:50-53]().
* **`sweep_leftovers()`**: Restores camera modes and cleans up leftover WinUSB package assignments upon application startup if a previous session crashed or was abruptly terminated [crates/pmca-app/src/service_mode.rs:116-119]().
* **`MscDevice::reset()`**: Performs Bulk-Only Mass Storage Reset and clears pipe halts to resynchronize command/data/status state machines after reboots into updater modes [crates/pmca-usb/src/msc.rs:132-136]().

Sources:
- `crates/pmca-app/src/service_mode.rs:50-130` [crates/pmca-app/src/service_mode.rs]()
- `crates/pmca-usb/src/msc.rs:132-136` [crates/pmca-usb/src/msc.rs]()

---

# Page: Project Website and Branding Assets

# Project Website and Branding Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pmca-gui/src-tauri/icons/icon-on-dark.png](crates/pmca-gui/src-tauri/icons/icon-on-dark.png)
- [crates/pmca-gui/src-tauri/icons/icon.icns](crates/pmca-gui/src-tauri/icons/icon.icns)
- [crates/pmca-gui/src-tauri/icons/icon.ico](crates/pmca-gui/src-tauri/icons/icon.ico)
- [crates/pmca-gui/src-tauri/icons/icon.png](crates/pmca-gui/src-tauri/icons/icon.png)
- [crates/pmca-gui/src-tauri/windows/nsis-header.bmp](crates/pmca-gui/src-tauri/windows/nsis-header.bmp)
- [crates/pmca-gui/src-tauri/windows/nsis-sidebar.bmp](crates/pmca-gui/src-tauri/windows/nsis-sidebar.bmp)
- [crates/pmca-gui/src-tauri/windows/wix-banner.bmp](crates/pmca-gui/src-tauri/windows/wix-banner.bmp)
- [crates/pmca-gui/src-tauri/windows/wix-dialog.bmp](crates/pmca-gui/src-tauri/windows/wix-dialog.bmp)
- [docs/_config.yml](docs/_config.yml)
- [docs/images/analysis-dark.png](docs/images/analysis-dark.png)
- [docs/images/analysis-light.png](docs/images/analysis-light.png)
- [docs/images/icon.png](docs/images/icon.png)
- [docs/index.html](docs/index.html)
- [docs/robots.txt](docs/robots.txt)
- [docs/sitemap.xml](docs/sitemap.xml)

</details>



## Purpose and Scope
This page details the project website infrastructure, documentation hosting configuration, search engine optimization (SEO) meta-tags, structured schema definitions, multi-platform application icons, and native installer artwork used by PMCA-RE RELOADED. The scope encompasses the GitHub Pages landing page (`docs/`), Tauri window icons (`crates/pmca-gui/src-tauri/icons/`), and Windows installer branding bitmaps (`crates/pmca-gui/src-tauri/windows/`).

---

## Project Website (`docs/`)
The project website serves as the primary public-facing documentation and binary download portal. It is structured as a self-contained single-page application located in `docs/index.html`, backed by auxiliary routing and configuration files (`docs/_config.yml`, `docs/robots.txt`, and `docs/sitemap.xml`).

The landing page establishes SEO metrics, OpenGraph protocol properties for social media previews, and a `SoftwareApplication` structured data block adhering to Schema.org standards (`[docs/index.html:1-41]()`).

```mermaid
graph TD
  A["docs/index.html"] --> B["GitHubPagesHosting"]
  A --> C["SchemaOrgJSON-LD"]
  A --> D["OpenGraphMetaTags"]
  C --> E["SoftwareApplicationMetadata"]
  D --> F["SocialPreviewImages"]
```
*Sources: `docs/index.html:1-41`*

### Styling and Theme Handling
The presentation layer relies on native CSS custom properties defined in `:root` with automatic media query detection for dark mode (`[docs/index.html:43-78]()`). It supports overriding via the `[data-theme="dark"]` attribute without requiring external JavaScript dependencies.

```css
:root {
  --bg: #ffffff;
  --fg: #1b1f24;
  --accent: #0078d4;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --bg: #0d1117;
    --fg: #e6edf3;
    --accent: #4aa3f0;
  }
}
```
*Sources: `docs/index.html:43-78`*

---

## Application Icons (`crates/pmca-gui/src-tauri/icons/`)
Tauri bundles multi-resolution icon assets to represent the application across Windows, macOS, and Linux desktop environments. 

- **Windows**: `icon.ico` embeds multiple raster sizes (16x16 up to 256x256) into a single icon container [crates/pmca-gui/src-tauri/icons/icon.ico:1-3]().
- **macOS**: `icon.icns` encodes the Apple icon family format, incorporating multiple PNG-compressed resolution tiers [crates/pmca-gui/src-tauri/icons/icon.icns:1-3]().
- **Linux & Web**: `icon.png`, `icon-on-dark.png`, and specific resolutions (`ic07`, `ic11`, `ic12`, etc.) provide transparent high-DPI raster representation [crates/pmca-gui/src-tauri/icons/icon.png:1-3](), [crates/pmca-gui/src-tauri/icons/icon-on-dark.png:1-3]().

```mermaid
graph TD
  A["crates/pmca-gui/src-tauri/icons/icon.ico"] -->|WindowsTarget| B["TauriDesktopApp"]
  C["crates/pmca-gui/src-tauri/icons/icon.icns"] -->|MacOStarget| D["TauriDesktopApp"]
  E["crates/pmca-gui/src-tauri/icons/icon.png"] -->|LinuxTarget| F["TauriDesktopApp"]
```
*Sources: `crates/pmca-gui/src-tauri/icons/icon.ico`, `crates/pmca-gui/src-tauri/icons/icon.icns`, `crates/pmca-gui/src-tauri/icons/icon.png`*

---

## Installer Artwork and Packaging Assets (`crates/pmca-gui/src-tauri/windows/`)
Windows packaging toolchains (WiX Toolset for MSI generation and NSIS for EXE generation) require specific bitmap dimensions and color depths for their installation wizards and dialog banners.

- **WiX Installer**: Uses `wix-banner.bmp` (top banner) and `wix-dialog.bmp` (welcome/completion dialog background) [crates/pmca-gui/src-tauri/windows/wix-banner.bmp:1-2](), [crates/pmca-gui/src-tauri/windows/wix-dialog.bmp:1-2]().
- **NSIS Installer**: Uses `nsis-header.bmp` and `nsis-sidebar.bmp` to brand the legacy Nullsoft scriptable installer workflow [crates/pmca-gui/src-tauri/windows/nsis-header.bmp:1-2](), [crates/pmca-gui/src-tauri/windows/nsis-sidebar.bmp:1-2]().

```mermaid
graph TD
  A["wix-banner.bmp"] -->|WiXMSIBuilder| B["WindowsInstallerPackage"]
  C["wix-dialog.bmp"] -->|WiXMSIBuilder| B
  D["nsis-header.bmp"] -->|NSISCompiler| E["WindowsExecutableInstaller"]
  F["nsis-sidebar.bmp"] -->|NSISCompiler| E
```
*Sources: `crates/pmca-gui/src-tauri/windows/wix-banner.bmp`, `crates/pmca-gui/src-tauri/windows/wix-dialog.bmp`, `crates/pmca-gui/src-tauri/windows/nsis-header.bmp`, `crates/pmca-gui/src-tauri/windows/nsis-sidebar.bmp`*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/images/demo-dark.gif](docs/images/demo-dark.gif)
- [docs/images/demo-light.gif](docs/images/demo-light.gif)
- [locales/de-DE/pmca.ftl](locales/de-DE/pmca.ftl)
- [locales/en-US/pmca.ftl](locales/en-US/pmca.ftl)

</details>



This page provides technical definitions for domain-specific terms, protocols, file formats, and architectural concepts used throughout the `pmca-re-reloaded` codebase. It serves as a reference mapping high-level camera toolkit terminology to their concrete Rust implementations across the workspace crates (`pmca-core`, `pmca-usb`, `pmca-app`, `pmca-cli`, and `pmca-gui`).

Sources: [README.md:1-50]()

---

## 1. Protocol and Device Modes

### PMCA
**PlayMemories Camera Apps**. Sony's legacy Android-based application platform deployed on mid-2010s Alpha, NEX, and compact cameras. In the context of this toolkit, PMCA refers both to the original software architecture and the reverse-engineered mechanisms used to restore app installation capabilities after Sony shut down the official store.
* **Code pointers**: App installation logic, APK parsing, and store integrations [README.md:97-103]().

### Senser
A proprietary Sony service protocol utilized over USB to exchange low-level control commands, probe device registers, and navigate operational states. It acts as a foundational transport layer for advanced camera interactions outside standard MTP or mass-storage profiles.
* **Code pointers**: Protocol implementations in USB transport modules [README.md:48-56]().

### Service Mode
A specialized, hidden operational mode on Sony cameras. When entered, it permits raw filesystem access, memory inspection, and execution of diagnostic routines necessary for advanced tweaks and recovery operations.
* **Code pointers**: Mode detection and switching logic [README.md:104-115]().

### Updater Mode
The restricted bootloader environment executed when a camera boots into firmware update routines. The toolkit exploits updater mode to flash custom payloads (such as `updatershell`) or read protected storage areas like app partitions without modifying the permanent firmware image.
* **Code pointers**: Payload generation and updater shell execution [README.md:104-115]().

Sources: [README.md:48-115](), [locales/en-US/pmca.ftl:25-50]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["Service Mode"]
    B["Updater Mode"]
    C["Senser Protocol"]
    end

    subgraph "CodeEntitySpace"
    D["pmca_usb::transport::service"]
    E["pmca_usb::transport::updater"]
    F["pmca_core::protocols::senser"]
    end

    A --> D
    B --> E
    C --> F

    style A fill:#none,stroke:#000,stroke-width:1px
    style B fill:#none,stroke:#000,stroke-width:1px
    style C fill:#none,stroke:#000,stroke-width:1px
    style D fill:#none,stroke:#000,stroke-width:1px
    style E fill:#none,stroke:#000,stroke-width:1px
    style F fill:#none,stroke:#000,stroke-width:1px
```
*Diagram 1: Bridging Device Modes and Protocols to USB Transport Code Entities*

Sources: [README.md:48-115]()

---

## 2. File Formats and Data Payloads

### camset (`CAMSET*.DAT`)
The binary settings export file format written by Sony cameras to SD cards via the camera's "Save/Load Settings" menu. It encodes model metadata, save timestamps, firmware versions, video systems, and indexed configuration records.
* **Code pointers**: `pmca-console print-camset` command parsing and container validation [CHANGELOG.md:41-47]().

### KikiLog
The internal camera usage and event logging structure stored in non-volatile memory. It records error codes, operational milestones, and event frequencies, which are parsed by the GUI diagnosis view into filtered, chronological records.
* **Code pointers**: Usage log reader and diagnostic parser modules [CHANGELOG.md:31-38]().

### Backup.bin
A complete binary dump of the camera's non-volatile settings memory (EEPROM/flash parameter store). It contains all configuration properties, region locks, and tweakable parameters, serving as the source of truth for settings backup, comparison, and restoration.
* **Code pointers**: Backup serialization and memory image handlers [CHANGELOG.md:124-126]().

### SPK
Sony Package format. A container format utilized for distributing firmware updates and system packages. The toolkit includes unpackers and inspectors to extract internal payloads from SPK files.
* **Code pointers**: File tools and unpacking modules [locales/en-US/pmca.ftl:47-48]().

### fdat
Firmware data payloads and container structures parsed during firmware analysis and flashing workflows.
* **Code pointers**: Core firmware parsing utilities [locales/en-US/pmca.ftl:47-48]().

### XPD Checksum
Cryptographic and structural checksum verification mechanisms applied to Sony package files and manifests to ensure data integrity before transmission or flashing.
* **Code pointers**: Validation logic in core package parsers [locales/en-US/pmca.ftl:47-48]().

Sources: [CHANGELOG.md:31-50](), [locales/en-US/pmca.ftl:35-48]()

---

## 3. Application Logic and Architectural Entities

### Tweak & BackupPatch / DirectPatch
A **tweak** is a modification applied to hidden camera settings (such as removing video recording limits or unlocking all menu languages). **BackupPatch** applies these modifications offline to a `Backup.bin` image, whereas **DirectPatch** writes them directly to the camera's live memory under guarded verification.
* **Code pointers**: Tweak catalogues and patch application logic [README.md:114-115](), [locales/en-US/pmca.ftl:39-40]().

### WinUSB / USBSTOR
On Windows operating systems, cameras normally bind to the standard Mass Storage (`USBSTOR`) driver. Advanced operations (such as tweaks, service shells, and function analysis) temporarily unbind `USBSTOR` and bind the device to a signed `WinUSB` driver package for raw USB access, reverting the binding upon session termination.
* **Code pointers**: Driver installation and binding helpers [README.md:70-71](), [locales/en-US/pmca.ftl:31-32]().

### ProgressSink
A shared trait and progress-reporting structure used across asynchronous use-cases in `pmca-app`. It decouples business logic execution from UI front-ends (CLI and Tauri GUI), broadcasting percentage completion, status messages, and abort signals.
* **Code pointers**: Progress reporting traits in shared application logic [README.md:69-70]().

### pmcaplugin
An extension package format (`.pmcaplugin`) featuring a structured manifest, Ed25519 signature verification, and secure execution within a `wasmi` WebAssembly sandbox environment. Plugins add custom languages, compatibility notes, and sandboxed utility tools.
* **Code pointers**: Plugin SDK and WASM sandbox execution modules [README.md:74-75]().

Sources: [README.md:69-75](), [locales/en-US/pmca.ftl:31-40]()

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["Tweak / BackupPatch"]
    B["WinUSB Driver Binding"]
    C["ProgressSink"]
    D["pmcaplugin / WASM"]
    end

    subgraph "CodeEntitySpace"
    E["pmca_app::tweaks::BackupPatch"]
    F["pmca_usb::winusb_install"]
    G["pmca_app::ProgressSink"]
    H["pmca_app::plugin::wasmi"]
    end

    A --> E
    B --> F
    C --> G
    D --> H

    style A fill:#none,stroke:#000,stroke-width:1px
    style B fill:#none,stroke:#000,stroke-width:1px
    style C fill:#none,stroke:#000,stroke-width:1px
    style D fill:#none,stroke:#000,stroke-width:1px
    style E fill:#none,stroke:#000,stroke-width:1px
    style F fill:#none,stroke:#000,stroke-width:1px
    style G fill:#none,stroke:#000,stroke-width:1px
    style H fill:#none,stroke:#000,stroke-width:1px
```
*Diagram 2: Bridging Architectural Concepts to Core Rust Code Entities*

Sources: [README.md:69-75](), [locales/en-US/pmca.ftl:31-40]()