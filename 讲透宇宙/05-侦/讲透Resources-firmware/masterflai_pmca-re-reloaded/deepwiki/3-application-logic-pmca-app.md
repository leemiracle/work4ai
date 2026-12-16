<!-- source: DeepWiki mcp.deepwiki.com · repo masterflai/pmca-re-reloaded · page 3 Application Logic (pmca-app) · fetched 2026-11-16 -->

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

