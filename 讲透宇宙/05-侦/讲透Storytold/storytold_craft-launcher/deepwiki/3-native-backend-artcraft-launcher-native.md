<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/craft-launcher · page 3 Native Backend (artcraft-launcher-native) · fetched 2026-11-16 -->

# Native Backend (artcraft-launcher-native)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/native/src/backend.rs](crates/native/src/backend.rs)
- [crates/native/src/http.rs](crates/native/src/http.rs)
- [crates/native/src/install.rs](crates/native/src/install.rs)
- [crates/native/src/lib.rs](crates/native/src/lib.rs)
- [crates/native/src/proxy.rs](crates/native/src/proxy.rs)
- [crates/native/src/self_update.rs](crates/native/src/self_update.rs)

</details>



The `artcraft-launcher-native` crate provides the desktop-only backend implementation for the Craft App Suite launcher. It manages asynchronous task orchestration, local disk detection of installed applications, platform-specific installers, robust networking via `ureq`, proxy resolution, and self-update routines [crates/native/src/lib.rs:1-33](). By executing heavy or blocking operations on dedicated worker threads, it ensures the user interface (`artcraft-launcher-ui-egui`) remains responsive and communicates exclusively through event queues and command dispatches.

Sources: [crates/native/src/lib.rs:1-33]()

---

### Component Architecture

```mermaid
graph TD
    UI["artcraft-launcher-ui-egui"] -->|Command| NB["NativeBackend (backend.rs)"]
    NB -->|Spawns / Manages| Shared["Shared State (backend.rs)"]
    Shared -->|Events & Waker| UI
    NB --> Http["Http Client (http.rs)"]
    NB --> Paths["Paths & Portable (paths.rs)"]
    NB --> Detect["Detection Engine (detect.rs)"]
    NB --> Install["Install Routines (install.rs)"]
    NB --> Update["Self-Update (self_update.rs)"]
    Http --> Proxy["Proxy Resolution (proxy.rs)"]
```
*Figure 1: High-level architectural data flow between `NativeBackend` and desktop subsystems.*

Sources: [crates/native/src/backend.rs:1-143](), [crates/native/src/lib.rs:10-27]()

---

## 3.1. NativeBackend Orchestration

The orchestration layer centers around `NativeBackend` and its thread-safe `Shared` state structure defined in `backend.rs`. It handles command dispatches from the UI, manages a background worker pool (`WORKERS = 4`), queues update/install jobs, throttles feed requests, and captures application screenshots [crates/native/src/backend.rs:48-82]. 

For details on worker thread execution, command handling, event emission, job queues, and throttling algorithms, see [NativeBackend Orchestration](#3.1).

Sources: [crates/native/src/backend.rs:1-151]()

---

## 3.2. Install, Uninstall, and Launch

The installation subsystem (`install.rs`) handles per-platform installation routines for Craft Apps. Every downloaded asset undergoes strict SHA-256 verification before extraction or execution. The launcher implements atomic swaps to ensure running applications are never overwritten mid-execution, integrating with system package managers (`apt`, `dnf`, `rpm`), macOS `.app` bundles, Windows MSIs, and Linux AppImages or Flatpaks [crates/native/src/install.rs:1-21].

```mermaid
graph TD
    Start["install()"] --> CheckRunning["process::is_running()"]
    CheckRunning -->|Running| Err["Return Error"]
    CheckRunning -->|Stopped| Download["download() & SHA-256 Check"]
    Download --> Phase["JobPhase::Installing"]
    Phase --> PlatformKind{PackageKind}
    PlatformKind -->|Dmg| Mac["macos::install_dmg()"]
    PlatformKind -->|Msi| Win["windows::run_msi()"]
    PlatformKind -->|Deb/Rpm/Flatpak| LinPkg["linux::install_package()"]
    PlatformKind -->|AppImage| LinApp["linux::install_appimage()"]
    PlatformKind -->|TarGz| Tar["install_tree()"]
```
*Figure 2: Control flow of application installation and verification steps in `install.rs`.*

For details on platform-specific install scripts, sandboxed launching, and desktop entry integrations, see [Install, Uninstall, and Launch](#3.2).

Sources: [crates/native/src/install.rs:1-97]()

---

## 3.3. Detection & Local Installations

The detection module (`detect.rs`) scans standard system directories and queries local package managers (`packages.rs`) to locate pre-existing application installations. It works alongside process checks (`process.rs`) to determine if an app is currently executing, and manages path configuration and portable mode (`paths.rs`) [crates/native/src/lib.rs:11-20].

For details on disk scanning heuristics, process locking checks, and portable environment layouts, see [Detection & Local Installations](#3.3).

Sources: [crates/native/src/lib.rs:10-20]()

---

## 3.4. Networking: HTTP, Proxy, TLS

Networking in the native backend is powered by `ureq` inside `http.rs`. It configures platform-native TLS certificate verifiers (`TlsConfig::builder().root_certs(RootCerts::PlatformVerifier)`), manages specialized HTTP agents for API queries and binary downloads, handles rate limits, and resolves network proxies through `proxy.rs` via environment variables or OS system settings [crates/native/src/http.rs:52-102], [crates/native/src/proxy.rs:20-36].

For details on custom agents, timeout configurations, retry strategies, and OS proxy parsers, see [Networking: HTTP, Proxy, TLS](#3.4).

Sources: [crates/native/src/http.rs:1-102](), [crates/native/src/proxy.rs:1-50]()

---

## 3.5. Launcher Self-Update

The launcher self-update mechanism (`self_update.rs`) detects how the current launcher binary was deployed (macOS `.app` bundle, Windows MSI, portable zip, Linux AppImage, or system package). It downloads and verifies new builds like any Craft App, then spawns a detached helper process to wait for the main instance to release locks before swapping binaries and restarting [crates/native/src/self_update.rs:1-17].

For details on install kind detection, markers (`just_updated_to`), and binary replacement helpers, see [Launcher Self-Update](#3.5).

Sources: [crates/native/src/self_update.rs:1-93]()

---

