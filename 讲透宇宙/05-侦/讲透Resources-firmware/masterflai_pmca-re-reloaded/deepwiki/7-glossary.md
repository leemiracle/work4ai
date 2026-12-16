<!-- source: DeepWiki mcp.deepwiki.com · repo masterflai/pmca-re-reloaded · page 7 Glossary · fetched 2026-11-16 -->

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