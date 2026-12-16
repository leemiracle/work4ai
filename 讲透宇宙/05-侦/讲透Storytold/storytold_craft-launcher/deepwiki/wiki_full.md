# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [Cargo.lock](Cargo.lock)
- [README.md](README.md)

</details>



ArtCraft Launcher is a native application written entirely in Rust that manages the installation, updating, and execution of the entire Craft App Suite [README.md:13-16](), [AGENTS.md:3-7](). It eliminates manual release tracking by fetching version metadata, choosing the correct platform-specific binaries, verifying SHA-256 checksums, and interfacing with native package managers or system paths [README.md:59-71]().

The Craft App Suite managed by the launcher includes **PhotoCraft**, **LightCraft**, **FilmCraft**, **DesignCraft**, **VectorCraft**, **PdfCraft**, **EffectCraft**, **WordCraft**, **DeckCraft**, **GridCraft**, **CADCraft**, **SoundCraft**, and **FigCraft** [README.md:14-15](). The launcher is distributed as a native desktop application (using `eframe`/`egui`) as well as a WebAssembly browser build [README.md:78-83](), [AGENTS.md:5-6]().

### Workspace Topology

The codebase is organized as a Cargo workspace containing modular library crates, platform shells, task automation utilities, and packaging scripts [AGENTS.md:20-35](). 

Title: Workspace Component Map
```mermaid
graph TD
    subgraph Crates ["crates/"]
        Core["artcraft-launcher-core"]
        Native["artcraft-launcher-native"]
        UiEgui["artcraft-launcher-ui-egui"]
    end

    subgraph Apps ["apps/"]
        DesktopApp["artcraft-launcher"]
        WebApp["artcraft-launcher-web"]
    end

    subgraph Automation ["xtask/ & packaging/"]
        Xtask["cargo xtask"]
        Packaging["packaging scripts"]
    end

    Core --> Native
    Core --> UiEgui
    Native --> DesktopApp
    UiEgui --> DesktopApp
    UiEgui --> WebApp
    Xtask --> Packaging
```
Sources: [AGENTS.md:20-35]()

- `crates/core` (`artcraft-launcher-core`): Pure, WebAssembly-safe domain layer containing the app catalog, version data structures, GitHub release parsing algorithms, and platform asset selection logic [AGENTS.md:21-23]().
- `crates/native` (`artcraft-launcher-native`): Desktop-only crate managing networking via `ureq`, local application scanning, package manager verification, downloads, and binary installation routines [AGENTS.md:24-25]().
- `crates/ui-egui` (`artcraft-launcher-ui-egui`): Shared user interface crate built on `egui`, handling state management, themes, layout views, widgets, and internationalization for both desktop and web targets [AGENTS.md:26]().
- `apps/artcraft-launcher`: The native desktop application shell (`eframe` integration, window management, system tray, and background OS notifications) [AGENTS.md:28]().
- `apps/artcraft-launcher-web`: The WebAssembly target shell compiling the shared UI and core logic for browser deployment via `trunk` and `wasm-bindgen` [AGENTS.md:29]().
- `xtask/` and `packaging/`: Automation tasks (`cargo xtask`) and scripts for generating platform-specific installers (DMG, MSI, AppImage, `.deb`, `.rpm`) and application icons [AGENTS.md:30-35]().

Sources: [README.md:13-16](), [AGENTS.md:3-35]()

---

## 1.1. Getting Started & Development Workflow

Building, running, and testing the launcher locally involves specific Cargo workspace commands, xtask automation routines, and environment variables. The desktop shell can be executed directly, and specialized workflows exist for WebAssembly builds and local mirror testing.

For technical details on building, running (`cargo run -p artcraft-launcher`), executing `cargo xtask` targets (such as `ci`, `wasm`, `version`, and `ico`), configuring a local test mirror, utilizing the Nix flake, and handling runtime environment variables, see [Getting Started & Development Workflow](#1.1).

Sources: [AGENTS.md:30-35]()

---

## 1.2. Workspace Layout & Dependencies

The workspace enforces strict crate layering to ensure clean separation between platform-agnostic business logic, desktop-specific system integrations, and UI components [AGENTS.md:37-40]().

Title: Crate Dependency and Layering Hierarchy
```mermaid
graph BT
    Core["artcraft-launcher-core"]
    Native["artcraft-launcher-native"]
    UiEgui["artcraft-launcher-ui-egui"]
    Desktop["artcraft-launcher"]
    Web["artcraft-launcher-web"]

    Native --> Core
    UiEgui --> Core
    Desktop --> Native
    Desktop --> UiEgui
    Web --> UiEgui
    Web --> Core
```
Sources: [AGENTS.md:37-40]()

- **Crate Layering**: `artcraft-launcher-core` depends on no other workspace crates and targets `wasm32-unknown-unknown` safely [AGENTS.md:37](). `artcraft-launcher-native` consumes `core` [AGENTS.md:38](). `artcraft-launcher-ui-egui` consumes `core` directly and interacts with `native` exclusively behind target-conditional compilation flags (`cfg(not(target_arch = "wasm32"))`) or abstraction traits [AGENTS.md:38-39]().
- **Safety and Lint Policies**: The codebase prohibits panics in production code, forbidding `unwrap()`, `expect()`, `panic!`, and `unsafe` blocks across all crates [AGENTS.md:50-54]().

For deeper information regarding Cargo workspace configurations, build profiles, strict lint policies, and key third-party dependencies, see [Workspace Layout & Dependencies](#1.2).

Sources: [AGENTS.md:37-54]()

---

# Page: Getting Started & Development Workflow

# Getting Started & Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/core/src/feed.rs](crates/core/src/feed.rs)
- [crates/native/Cargo.toml](crates/native/Cargo.toml)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [xtask/src/local.rs](xtask/src/local.rs)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



## Purpose & Scope

This page covers the development workflow, build targets, workspace tooling tasks (`cargo xtask`), environment variables, local mirror testing configurations, and the Nix flake environment for the ArtCraft Launcher codebase. It serves as the primary operational guide for engineers setting up a local development environment to build, test, and contribute to the launcher suite.

Sources: `README.md:1-121`

---

## Building and Running the Desktop Launcher

The ArtCraft Launcher is organized as a Cargo workspace with multiple crates. The primary entry point for the desktop application is the `artcraft-launcher` package. To build and run the desktop application locally in debug mode, execute:

```bash
cargo run -p artcraft-launcher
```

This compiles the required workspace dependencies and launches the native `eframe`/`egui` desktop shell. For release or optimized performance profiling, standard Cargo profiles apply (`--release`).

Sources: `xtask/src/main.rs:1-125`, `flake.nix:1-82`

---

## Workspace Tooling via `cargo xtask`

Rather than relying on shell scripts or external task runners, workspace automation tasks are implemented via a pure Rust `xtask` binary located in the `xtask/` directory [xtask/src/main.rs:1-4]. Invoking `cargo xtask <command>` delegates execution to `main()` [xtask/src/main.rs:35-58], which routes to specific command handlers such as `cmd_ci()` [xtask/src/main.rs:98-124], `cmd_wasm()` [xtask/src/main.rs:84-96], version management [xtask/src/version.rs], and local mirror management [xtask/src/local.rs].

### Xtask Command Mapping

```mermaid
graph TD
  User["User Input"] --> Main["main() [xtask/src/main.rs:35-58]"]
  Main -->|"ci"| CmdCi["cmd_ci() [xtask/src/main.rs:98-124]"]
  Main -->|"wasm"| CmdWasm["cmd_wasm() [xtask/src/main.rs:84-96]"]
  Main -->|"version"| VersionRun["version::run() [xtask/src/version.rs]"]
  Main -->|"local"| LocalRun["local::run() [xtask/src/local.rs:86-99]"]
  Main -->|"ico / icns"| IconRun["ico::run() / icns::run() [xtask/src/main.rs:41-43]"]
  CmdCi --> StepFmt["fmt --check"]
  CmdCi --> StepClippy["clippy --workspace"]
  CmdCi --> StepTest["test --workspace"]
  CmdCi --> StepWasm["wasm check"]
```
*Figure 1: Mapping of `cargo xtask` command-line arguments to internal Rust entry points.*

Sources: `xtask/src/main.rs:1-125`, `xtask/src/local.rs:86-99`

---

## Local Mirror Development Setup

To test installation, updates, and feed processing without hitting GitHub rate limits or requiring published remote releases, developers can use the local mirror workflow provided by `cargo xtask local` [xtask/src/local.rs:1-11].

### Local Mirror Subcommands

* `cargo xtask local sync`: Pulls sibling checkouts of Craft apps, builds them, and stores artifacts locally under `<mirror>/<app>/<version>/` alongside `SHA256SUMS.txt` [xtask/src/local.rs:45-56].
* `cargo xtask local serve`: Serves the local build artifacts and a locally generated `release_info.json` feed on `127.0.0.1:8787` [xtask/src/local.rs:61-63].
* `cargo xtask local status`: Reports checked-out versions versus mirrored versions [xtask/src/local.rs:64-66].

To connect the launcher to the local mirror, enable the `local-mirror` feature [crates/native/Cargo.toml:13-17] and configure the download base environment variable [xtask/src/local.rs:67]:

```bash
ARTCRAFT_LAUNCHER_DOWNLOAD_BASE=http://127.0.0.1:8787/ cargo run -p artcraft-launcher --features local-mirror
```

### Local Mirror Data Flow

```mermaid
graph TD
  XtaskSync["xtask::local::sync() [xtask/src/local.rs:161-167]"] -->|"Builds & Packages"| MirrorDir["Local Mirror Directory (<mirror>/<app>/<version>/)"]
  XtaskServe["xtask::local::serve() [xtask/src/local.rs]"] -->|"Reads Metadata & Serves"| MirrorDir
  XtaskServe -->|"HTTP 127.0.0.1:8787"| TcpListener["TcpListener [xtask/src/local.rs:15]"]
  TcpListener -->|"Serves release_info.json & binaries"| LauncherNative["artcraft-launcher-native [crates/native/Cargo.toml:2]"]
  LauncherNative -->|"Feed::with_mirror() [crates/core/src/feed.rs:139-142]"| CoreFeed["Feed Parsing [crates/core/src/feed.rs:110-134]"]
```
*Figure 2: Data flow architecture connecting `xtask local serve` to the launcher core feed validation.*

Sources: `xtask/src/local.rs:1-752`, `crates/native/Cargo.toml:10-18`, `crates/core/src/feed.rs:1-143`

---

## Environment Variables & Localization Overrides

The launcher inspects specific environment variables at runtime to modify behavior during development and debugging:

* `ARTCRAFT_LAUNCHER_LOCALE`: Forces the interface language (e.g., `pt-BR`, `ru`, `ja`) without altering system settings [README.md:98].
* `ARTCRAFT_LAUNCHER_DOWNLOAD_BASE`: Overrides the release endpoint URL to point toward a local mirror or alternative staging server. This variable is only accepted when compiled with the `local-mirror` feature enabled [crates/native/Cargo.toml:13-17].

Sources: `README.md:85-100`, `crates/native/Cargo.toml:10-18`

---

## Nix Flake Integration

The workspace includes an experimental Nix Flake (`flake.nix` and `flake.lock`) to provide reproducible developer shells and package definitions across Linux and macOS platforms [flake.nix:1-82].

* **`devShells.default`**: Provisions a complete development environment including the Rust toolchain via `rust-overlay`, `cmake`, `ninja`, `libclang`, and all necessary graphics, wayland, X11, and audio dependencies (`commonDeps`) [flake.nix:24-58].
* **`packages.default`**: Uses `rustPlatform.buildRustPackage` to build the `artcraft-launcher` package natively through Nix [flake.nix:60-75].

Sources: `flake.nix:1-82`, `flake.lock:1-96`

---

# Page: Workspace Layout & Dependencies

# Workspace Layout & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/core/src/platform.rs](crates/core/src/platform.rs)
- [crates/ui-egui/Cargo.toml](crates/ui-egui/Cargo.toml)
- [packaging/linux/package.sh](packaging/linux/package.sh)

</details>



## Purpose and Scope

This page details the structural organization, workspace configuration, build profiles, lint policies, and key third-party dependencies of the `artcraft-launcher` codebase (`https://github.com/storytold/craft-launcher`). The workspace is structured into pure domain crates, native orchestration libraries, shared UI components, and application shells, all managed within a single Cargo workspace using Rust edition 2024.

Sources: [AGENTS.md:1-41](), [Cargo.toml:1-11]()

---

## Crate Layering and Architecture Topology

The workspace enforces a strict dependency layering model. Lower-level crates must never depend on higher-level crates. Specifically, the core domain layer (`artcraft-launcher-core`) is completely pure and WebAssembly-safe, depending on no other workspace crate [AGENTS.md:37]().

The architecture follows a strict hierarchy:
1. **Core Domain (`crates/core`)**: Pure logic, data models, app catalog definitions, release feed parsing, and platform asset resolution [AGENTS.md:21-23](). Must compile successfully for `wasm32-unknown-unknown` [AGENTS.md:37]().
2. **Native Backend (`crates/native`)**: Desktop-only operations including HTTP networking, process scanning, local app detection, secure downloads, SHA-256 verification, and binary installation [AGENTS.md:24-25](). Depends on `artcraft-launcher-core`.
3. **Shared UI (`crates/ui-egui`)**: Built on `egui`/`eframe`, sharing rendering logic between desktop and web builds [AGENTS.md:26](). Depends on `artcraft-launcher-core` and conditionally references `artcraft-launcher-native` behind `cfg(not(target_arch = "wasm32"))` or abstraction traits [AGENTS.md:38-40]().
4. **Application Shells (`apps/`)**: Native desktop eframe shell (`artcraft-launcher`) and WebAssembly browser shell (`artcraft-launcher-web`) [AGENTS.md:27-29]().

```mermaid
graph TD
    sub5["Applications Layer"]
    sub4["Shared UI Layer"]
    sub3["Native Layer"]
    sub2["Core Domain Layer"]

    sub5 -->|desktop| app1["artcraft-launcher<br/>apps/artcraft-launcher"]
    sub5 -->|web| app2["artcraft-launcher-web<br/>apps/artcraft-launcher-web"]

    app1 --> ui["artcraft-launcher-ui-egui<br/>crates/ui-egui"]
    app2 --> ui

    ui -->|cfg(not(wasm32))| nat["artcraft-launcher-native<br/>crates/native"]
    ui --> core["artcraft-launcher-core<br/>crates/core"]
    nat --> core
```
*Figure 1: Crate Layering & Dependency Flow bridging architectural components to workspace crate paths.*

Sources: [AGENTS.md:18-41]()

---

## Cargo Workspace Configuration & Members

The workspace root `Cargo.toml` defines the global resolver version, workspace members, shared package configurations, and dependency overrides [Cargo.toml:1-30](). 

The workspace members encompass all internal crates (`crates/*`), application entry points (`apps/*`), and maintenance task utilities (`xtask`) [Cargo.toml:3]().

```mermaid
graph LR
    root["Cargo.toml Workspace Root"] --> core["crates/core<br/>artcraft-launcher-core"]
    root --> native["crates/native<br/>artcraft-launcher-native"]
    root --> ui["crates/ui-egui<br/>artcraft-launcher-ui-egui"]
    root --> app_desktop["apps/artcraft-launcher"]
    root --> app_web["apps/artcraft-launcher-web"]
    root --> xtask["xtask"]
```
*Figure 2: Cargo Workspace Member Topology referencing structural directory mappings.*

Workspace-level package keys unify versioning (`0.4.1`), edition (`2024`), minimum supported Rust version (`rust-version = "1.90"`), licensing (`MIT OR Apache-2.0`), and the central repository URL [Cargo.toml:5-11]().

Sources: [Cargo.toml:1-11]()

---

## Build Profiles & Optimization Strategies

To balance compilation speed, binary size, and execution performance across native and WebAssembly targets, the workspace defines customized build profiles in the root `Cargo.toml` [Cargo.toml:32-46]():

* **`[profile.dev]`**: Sets `opt-level = 1` for workspace packages while applying `opt-level = 2` to all dependency packages (`[profile.dev.package."*"]`) to maintain responsive UI rendering during local debugging [Cargo.toml:32-37]().
* **`[profile.release]`**: Configures production builds with thin Link-Time Optimization (`lto = "thin"`) and single code generation units (`codegen-units = 1`) [Cargo.toml:38-41]().
* **`[profile.wasm-release]`**: Inherits from release settings but optimizes aggressively for size (`opt-level = "s"`), applies fat LTO (`lto = "fat"`), and strips debug information (`strip = "debuginfo"`) to ensure fast browser load times for `artcraft-launcher-web` [Cargo.toml:42-46]().

Sources: [Cargo.toml:32-46]()

---

## Lint Policy & Safety Constraints

The codebase implements strict safety and lint policies enforced globally via `Cargo.toml` and crate-level attributes:
* **Forbid Unsafe Code**: `unsafe_code = "forbid"` is set at the workspace level, completely prohibiting unsafe blocks across all crates [Cargo.toml:12-13](), [AGENTS.md:54]().
* **Clippy Lints**: Workspace lints warn on `dbg_macro` and `todo` [Cargo.toml:15-18](). Production crate roots enforce `#![deny(clippy::unwrap_used, clippy::expect_used, clippy::panic, clippy::unimplemented, clippy::todo, clippy::unreachable)]` [AGENTS.md:50-53]().
* **Crash Prevention**: Non-test code must never panic; any malformed network response, corrupt configuration, or I/O failure must be propagated safely via custom error types [AGENTS.md:44-51]().

Sources: [Cargo.toml:12-18](), [AGENTS.md:42-57]()

---

## Key Third-Party Dependencies

Core external dependencies are managed centrally via `[workspace.dependencies]` in the root `Cargo.toml` [Cargo.toml:19-30]():

| Dependency | Version / Features | Purpose |
| :--- | :--- | :--- |
| `egui` | `0.36` [Cargo.toml:23]() | Immediate mode GUI framework. |
| `eframe` | `0.36` (default-features = false) [Cargo.toml:24]() | Egui framework integration shell for native windowing. |
| `egui_extras` | `0.36` (features = `["image", "svg"]`) [Cargo.toml:25](), [crates/ui-egui/Cargo.toml:16]() | Extra widgets and image/SVG loaders for egui. |
| `egui_kittest` | `0.36` [Cargo.toml:26]() | UI testing and snapshot harness. |
| `serde` / `serde_json` | `1` (features = `["derive"]`) [Cargo.toml:27-28]() | Serialization/deserialization for catalogs and settings. |
| `semver` | `1` (features = `["serde"]`) [Cargo.toml:29]() | Semantic version parsing and comparison. |
| `sys-locale` | `0.3` (target-specific) [crates/ui-egui/Cargo.toml:21-23]() | Native OS locale detection without heavy subprocess spawning. |
| `skrifa` | `0.44` (default-features = false, `std`) [crates/ui-egui/Cargo.toml:24-25]() | Font collection querying for CJK system font fallback resolution. |

Sources: [Cargo.toml:19-30](), [crates/ui-egui/Cargo.toml:13-26]()

---

# Page: Core Library (artcraft-launcher-core)

# Core Library (artcraft-launcher-core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [crates/core/src/distro.rs](crates/core/src/distro.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/core/src/platform.rs](crates/core/src/platform.rs)
- [crates/core/src/protocol.rs](crates/core/src/protocol.rs)
- [crates/ui-egui/src/model.rs](crates/ui-egui/src/model.rs)
- [packaging/linux/package.sh](packaging/linux/package.sh)

</details>



The `artcraft-launcher-core` crate serves as the pure data and domain logic foundation for the ArtCraft Launcher ecosystem [crates/core/src/lib.rs:1-6](). Because it contains zero I/O operations, networking stacks, or OS-specific system calls, it compiles seamlessly to WebAssembly (`wasm32-unknown-unknown`) and is shared unchanged between the desktop client, the web application, and the test suites [crates/core/src/lib.rs:1-6](). 

The core library manages the application catalog, parses GitHub and feed release metadata, calculates platform-specific asset matches, and defines the message protocol used by the user interface to communicate with backends [crates/core/src/lib.rs:1-23]().

```mermaid
graph TD
    subg1 ["Domain Layer (artcraft-launcher-core)"]
    Protocol["protocol.rs (Command / Event)"] --> CoreLib["lib.rs (Pure Data & Logic)"]
    Catalog["catalog.rs & details.rs (App Suite)"] --> CoreLib
    Platform["platform.rs & distro.rs (Os / Arch / Kinds)"] --> CoreLib
    Release["release.rs & feed.rs (Metadata)"] --> CoreLib

    CoreLib --> UI["artcraft-launcher-ui-egui"]
    CoreLib --> Native["artcraft-launcher-native"]
    CoreLib --> Web["artcraft-launcher-web"]

    title "Core Library Domain Topology"
```
**Sources:** `crates/core/src/lib.rs:1-24()`, `crates/core/src/protocol.rs:1-54()`

---

## 2.1. Backend Protocol: Commands, Events, and Models

The core library defines the messaging contract that decouples the user interface from backend execution engines (such as the local desktop worker or the web-tier client). This protocol is structured around asynchronous command dispatch and event draining, ensuring that heavy operations never block the user interface render frame [crates/core/src/protocol.rs:1-5]().

For detailed information on `Command` and `Event` enumerations, the `Backend` trait contract, job phases, status models, and how the `artcraft-launcher-ui-egui` crate maps these structures via `AppEntry`, see [Backend Protocol: Commands, Events, Models](#2.1).

**Sources:** `crates/core/src/protocol.rs:1-203()`, `crates/ui-egui/src/model.rs:1-73()`

---

## 2.2. App Catalog & Release Metadata

ArtCraft Launcher manages a curated suite of applications (the Craft App Suite). The core crate holds definitions for these applications, their groupings, descriptive metadata, and release feeds [crates/core/src/lib.rs:9-18](). It parses raw release payloads from both GitHub repositories and the centralized ArtCraft API feed, applying robust version-parsing helpers and time utilities [crates/core/src/lib.rs:9-18]().

For detailed specifications on app suite definitions, release payload deserialization, and metadata parsing helpers, see [App Catalog & Release Metadata](#2.2).

**Sources:** `crates/core/src/lib.rs:9-18()`, `crates/core/src/catalog.rs:1-50()`

---

## 2.3. Platform & Asset Selection

Determining which installation asset matches a user's machine involves evaluating the target operating system, CPU architecture, preferred package formats, and distro-specific family identifiers [crates/core/src/platform.rs:1-101](). The core library provides robust parsing for release asset naming conventions (`<stem>-<version>-<os>-<arch>[-portable].<ext>`) and fallback token rules [crates/core/src/platform.rs:1-155]().

```mermaid
graph TD
    TargetPlatform["Platform::current()"] --> OSCheck["Os (Windows, MacOs, Linux, FreeBsd)"]
    TargetPlatform --> ArchCheck["Arch (X64, X86, Arm64, Riscv64)"]
    OSCheck --> DistroCheck["distro::native_package()"]
    DistroCheck --> PackageKind["PackageKind (Msi, AppImage, Deb, Rpm, TarGz)"]
    PackageKind --> AssetMatcher["platform::pick_asset()"]

    title "Platform and Asset Resolution Pipeline"
```
**Sources:** `crates/core/src/platform.rs:1-175()`, `crates/core/src/distro.rs:1-60()`

For detailed logic regarding architecture mapping, package format preferences, asset name parsing, and Linux `os-release` file evaluation, see [Platform & Asset Selection](#2.3).

---

# Page: Backend Protocol: Commands, Events, Models

# Backend Protocol: Commands, Events, Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [crates/core/src/distro.rs](crates/core/src/distro.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/core/src/protocol.rs](crates/core/src/protocol.rs)
- [crates/core/src/status.rs](crates/core/src/status.rs)
- [crates/core/src/version.rs](crates/core/src/version.rs)
- [crates/ui-egui/src/model.rs](crates/ui-egui/src/model.rs)

</details>



## Purpose and Scope
This page details the asynchronous communication protocol and data models used between the user interface (`artcraft-launcher-ui-egui`) and the backend orchestration layers (`artcraft-launcher-core` and `artcraft-launcher-native`). Because the UI runs at frame rates, blocking operations are strictly forbidden. Instead, the UI sends asynchronous `Command` variants and drains queued `Event` variants once per frame, ensuring zero frame drops [crates/core/src/protocol.rs:1-5]().

---

## 1. The Command and Event Protocol (`protocol.rs`)

The protocol is defined in `crates/core/src/protocol.rs`. It acts as the serialization boundary and message contract between the frontend shell and the backend workers.

### Commands
The `Command` enum represents asynchronous requests initiated by the user or UI state machine. Backends process these on background threads or via asynchronous tasks [crates/core/src/protocol.rs:13-15]():
* `CheckForUpdates { force: bool }`: Queries remote release endpoints, respecting or skipping the freshness cache window [crates/core/src/protocol.rs:16-19]().
* `Detect`: Triggers a disk and package-manager scan for installed applications [crates/core/src/protocol.rs:20-21]().
* `Install { app: String }` / `Uninstall { app: String }`: Manages app lifecycle [crates/core/src/protocol.rs:22-28]().
* `Launch { app: String }` / `Reveal { app: String }`: Executes sandboxed app binaries or reveals files within the native file manager [crates/core/src/protocol.rs:29-35]().
* `Pause { app: String }` / `Cancel { app: String }`: Controls active downloads and preserves partial progress via `PausedDownload` [crates/core/src/protocol.rs:36-43]().
* `UpdateLauncher`: Downloads, stages, and restarts into a newer launcher build [crates/core/src/protocol.rs:44-45]().
* `FetchScreenshots { app: String }`: Requests image assets for details views [crates/core/src/protocol.rs:46-51]().
* `Configure(BackendOptions)`: Modifies runtime configuration parameters such as preferred `PackageKind` targets and pre-release opt-in flags [crates/core/src/protocol.rs:52-63]().

### Events
Asynchronous answers and background notifications flow back to the UI as `Event` variants [crates/core/src/protocol.rs:153-154]():
* `Latest { app, latest, from }`: Delivers a `LatestRelease` resolution (`Found`, `None`, or `Failed`) alongside its `Origin` (ArtCraft API or GitHub) [crates/core/src/protocol.rs:65-73, 112-118, 156-161]().
* `LauncherUpdate(Release)`: Notifies when a newer launcher binary is available [crates/core/src/protocol.rs:162-163]().
* `Notices { announcements, alerts }`: Feeds operational announcements and alerts [crates/core/src/protocol.rs:166-170]().
* `Progress { app, phase }`: Reports active `JobPhase` updates during execution [crates/core/src/protocol.rs:175-178]().
* `JobFinished { app, result }`: Concludes worker execution with an `Ok` message or an `Err` reason [crates/core/src/protocol.rs:191-195]().

Sources: [crates/core/src/protocol.rs:1-203]()

---

## 2. Job Phases and Download States

Active background tasks transition through defined phases. The `JobPhase` enum tracks progress granularity for network transfers, file verification, and native installer coordination [crates/core/src/protocol.rs:75-76]():

```rust
pub enum JobPhase {
    Downloading { done: u64, total: u64 },
    Reconnecting { done: u64, total: u64 },
    Verifying,
    Waiting,
    Installing,
    Removing,
}
```
* `JobPhase::Downloading` and `JobPhase::Reconnecting` expose byte counters (`done` and `total`) for progress bars [crates/core/src/protocol.rs:78-86]().
* `JobPhase::Waiting` indicates queue contention when system installers (e.g., Windows MSI) are busy with concurrent tasks [crates/core/src/protocol.rs:87-89]().

Paused downloads are captured by `PausedDownload`, storing byte offsets to allow seamless resumption [crates/core/src/protocol.rs:95-101](). Job termination strings are standardized via protocol constants like `PAUSED`, `CANCELLED`, and `INSTALL_CANCELLED` [crates/core/src/protocol.rs:103-109]().

Sources: [crates/core/src/protocol.rs:75-109]()

---

## 3. UI Model Mapping (`ui-egui/src/model.rs`)

The `artcraft-launcher-ui-egui` crate maintains its own presentation state via `AppEntry`, bridging raw backend events into renderable view components [crates/ui-egui/src/model.rs:11-25]().

### The `AppEntry` Struct
`AppEntry` binds a static `CraftApp` definition from the catalog with dynamic runtime properties [crates/ui-egui/src/model.rs:12-25]():
* `latest`: Stores the cached `LatestRelease` [crates/ui-egui/src/model.rs:14]().
* `installed`: Records local installation metadata (`Installed`) [crates/ui-egui/src/model.rs:15]().
* `job`: Tracks active `JobPhase` execution [crates/ui-egui/src/model.rs:18]().
* `paused`: Holds `PausedDownload` metrics if interrupted [crates/ui-egui/src/model.rs:21]().

### Status Derivation and Tone Mapping
`AppEntry::status` synthesizes installed state and release availability into an `AppStatus` enum via core status logic [crates/ui-egui/src/model.rs:46-57](). The UI maps these statuses to text strings and color roles (`Tone`) using `entry_status_text` and `status_text` [crates/ui-egui/src/model.rs:75-108]():

| AppStatus Variant | Tone Role | UI Label Example |
| :--- | :--- | :--- |
| `AppStatus::Checking` | `Tone::Faint` | `Checking…` [crates/ui-egui/src/model.rs:87]() |
| `AppStatus::Available` | `Tone::Info` | `Available to install` [crates/ui-egui/src/model.rs:88]() |
| `AppStatus::UpToDate` | `Tone::Good` | `Installed · up to date` [crates/ui-egui/src/model.rs:90]() |
| `AppStatus::UpdateAvailable` | `Tone::Warn` | `Update available` [crates/ui-egui/src/model.rs:91]() |
| `AppStatus::Installed` | `Tone::Neutral` | `Installed` [crates/ui-egui/src/model.rs:92]() |

Sorting hierarchies for UI lists are defined by `status_rank`, which bubbles items requiring user attention (such as pending updates) to the top of grids and tables [crates/ui-egui/src/model.rs:110-121]().

Sources: [crates/ui-egui/src/model.rs:1-121](), [crates/core/src/status.rs:65-119]()

---

## 4. Architecture and Data Flow

### Diagram: Command and Event Data Flow
The following diagram connects the UI rendering loop to backend worker threads through `Command` dispatches and `Event` drains.

Diagram: Command and Event Data Flow
```mermaid
graph TD
    UI["artcraft-launcher-ui-egui (app.rs)"] -->|dispatch(Command)| CmdQueue["Command Queue"]
    CmdQueue -->|Worker Thread| Backend["NativeBackend / WebBackend"]
    Backend -->|emit(Event)| EvtQueue["Event Queue"]
    EvtQueue -->|drain per frame| UI
    UI -->|updates| AppEntry["AppEntry (model.rs)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class UI,CmdQueue,Backend,EvtQueue,AppEntry default;
```
Sources: [crates/core/src/protocol.rs:13-54, 153-203](), [crates/ui-egui/src/model.rs:11-25]()

### Diagram: AppStatus Resolution Pipeline
The status derivation pipeline combines local filesystem detection outputs (`Installed`) with remote metadata (`LatestRelease`) to determine UI presentation states.

Diagram: Status Resolution Pipeline
```mermaid
graph LR
    Inst["Installed (status.rs)"] --> Comb["status::status()"]
    Lat["LatestRelease (protocol.rs)"] --> Comb
    Comb --> Stat["AppStatus"]
    Stat --> Map["entry_status_text() (model.rs)"]
    Map --> Tone["Tone & Label"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class Inst,Lat,Comb,Stat,Map,Tone default;
```
Sources: [crates/core/src/protocol.rs:65-73](), [crates/core/src/status.rs:52-119](), [crates/ui-egui/src/model.rs:46-108]()

---

# Page: App Catalog & Release Metadata

# App Catalog & Release Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ATTRIBUTION.md](ATTRIBUTION.md)
- [crates/core/src/catalog.rs](crates/core/src/catalog.rs)
- [crates/core/src/details.rs](crates/core/src/details.rs)
- [crates/core/src/feed.rs](crates/core/src/feed.rs)
- [crates/core/src/time.rs](crates/core/src/time.rs)
- [crates/native/Cargo.toml](crates/native/Cargo.toml)
- [crates/ui-egui/src/icons.rs](crates/ui-egui/src/icons.rs)
- [packaging/windows/package.ps1](packaging/windows/package.ps1)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



## Purpose and Scope
This section covers the domain-layer architecture within `artcraft-launcher-core` responsible for managing the static catalog of the Craft App Suite (`catalog.rs`), embedded editorial page details (`details.rs`), release parsing from GitHub and the central ArtCraft feed (`feed.rs`, `release.rs`), and lightweight time/version helper utilities (`time.rs`). All components in this module are WebAssembly (WASM)-safe and operate without heavy external date, time, or networking dependencies.

Sources: [`crates/core/src/catalog.rs:1-10](), [`crates/core/src/details.rs:1-9](), [`crates/core/src/feed.rs:1-14](), [`crates/core/src/time.rs:1-15]()

---

## 1. App Catalog (`catalog.rs`)

The Craft App Suite comprises thirteen applications partitioned into two generations: `AppGroup::Classic` (the seven original apps) and `AppGroup::New` (subsequent additions) [crates/core/src/catalog.rs:10-17](). 

### Data Model & Key Structures
- **`AppGroup`**: Enum representing `Classic` or `New` generation lineage, providing display labels [crates/core/src/catalog.rs:10-26]().
- **`CraftApp`**: Struct defining static metadata for an individual application, including machine identifiers, display names, localized taglines, sRGB color definitions, repository coordinates, and former identifiers [crates/core/src/catalog.rs:28-50]().
- **`SUITE`**: Compile-time constant array containing all 13 `CraftApp` definitions in display order [crates/core/src/catalog.rs:98-207]().

```mermaid
graph TD
    subgraph Natural_Language_Space
        A[""PhotoCraft App Suite""] --> B[""Classic Generation""]
        A --> C[""New Generation""]
        B --> D[""Image editing & vector tools""]
        C --> E[""Spreadsheets & Presentations""]
    end

    subgraph Code_Entity_Space
        SUITE[""SUITE: [CraftApp; 13]""] --> CraftApp[""CraftApp struct""]
        CraftApp --> AppGroup[""AppGroup Enum: Classic / New""]
        CraftApp --> by_id[""CraftApp::by_id(id: &str)""]
        CraftApp --> stems[""CraftApp::stems()""]
    end

    A -.-> SUITE
    B -.-> AppGroup
```
*Figure 2.2.1: Mapping from natural language app suite categories to `catalog.rs` code structures.*

### Key Methods
- `CraftApp::bundle_id(&self) -> String`: Computes the reverse-DNS bundle identifier (`ai.storyteller.<id>`) [crates/core/src/catalog.rs:54-56]().
- `CraftApp::stems(&self)`: Yields active and historical asset file stems to maintain compatibility with legacy releases (e.g., `pdfcraft` matching former `printcraft` artifacts) [crates/core/src/catalog.rs:71-74]().
- `CraftApp::by_id(id: &str) -> Option<&'static CraftApp>`: O(N) lookup retrieving a static application reference by its string identifier [crates/core/src/catalog.rs:81-84]().

Sources: [`crates/core/src/catalog.rs:1-209]()

---

## 2. Editorial Details (`details.rs`)

Editorial copy, features, and screenshot metadata are compiled directly into the binary, ensuring offline and WebAssembly availability without reliance on network retrieval for core text [crates/core/src/details.rs:1-9]().

### Data Structures & Constants
- **`Feature`**: A feature record consisting of a static `title` and descriptive `text` [crates/core/src/details.rs:10-15]().
- **`Shot`**: Screenshot definition mapping an image key to a human-readable caption [crates/core/src/details.rs:17-22]().
- **`AppDetails`**: Complete editorial page definition containing headline, multi-paragraph overview (`about`), feature lists, screenshot metadata, and supported platform descriptions [crates/core/src/details.rs:28-42]().
- **`DETAILS`**: Static array mapping suite apps to their respective `AppDetails` entries [crates/core/src/details.rs:70-138]().

Remote screenshots are fetched dynamically via pinned repository revisions (`SCREENSHOTS_REV`) from `SCREENSHOTS_BASE` [crates/core/src/details.rs:48-56](). File safety is enforced via `looks_like_jpeg`, which validates magic bytes (`0xFF, 0xD8, 0xFF`) and guards against captive portals or malformed responses before caching [crates/core/src/details.rs:63-65]().

Sources: [`crates/core/src/details.rs:1-138]()

---

## 3. Release Feed & GitHub Parsing (`feed.rs`, `release.rs`)

To prevent GitHub rate limits (60 unauthenticated requests per hour), the launcher queries the central ArtCraft feed (`storyteller-web`), falling back to direct GitHub repository queries when necessary [crates/core/src/feed.rs:1-6]().

```mermaid
graph TD
    Start[""Feed::parse(json: &str)""] --> Deserialize[""serde_json::from_str::<RawResponse>""]
    Deserialize --> MapApps[""Map apps BTreeMap<String, FeedApp>""]
    MapApps --> ParseTime[""parse_rfc3339 for timestamps""]
    ParseTime --> BuildFeed[""Construct Feed struct""]
    BuildFeed --> CheckAnswer[""Feed::answer(app, now)""]
    CheckAnswer --> FreshCheck{"Age < MAX_AGE?"}
    FreshCheck -- Yes --> ReturnFresh[""FeedAnswer::Fresh(Some(Release))""]
    FreshCheck -- No --> ReturnGitHub[""FeedAnswer::AskGitHub""]
```
*Figure 2.2.2: Data flow and state resolution during feed parsing and cache validation in `feed.rs`.*

### Feed Structures and Methods
- **`Feed`**: Primary container holding application release info, renames, announcements, alerts, and optional local development mirrors (`mirror`) [crates/core/src/feed.rs:31-46]().
- **`Feed::parse(json: &str) -> Option<Self>`**: Leniently parses feed JSON payloads, discarding malformed records without corrupting valid application entries [crates/core/src/feed.rs:111-134]().
- **`Feed::answer(&self, app: &CraftApp, now: i64) -> FeedAnswer`**: Evaluates whether cached feed data is fresh (within `MAX_AGE` of 24 hours) or requires an direct query to GitHub (`FeedAnswer::AskGitHub`) [crates/core/src/feed.rs:28-30, 159-162]().
- **`Feed::with_mirror(mut self, base: &str) -> Self`**: Configures a local developer mirror URL for offline and loopback package testing (`cargo xtask local serve`) [crates/core/src/feed.rs:12-14, 136-142]().

Sources: [`crates/core/src/feed.rs:1-162](), [`crates/core/src/release.rs:1-50]()

---

## 4. Version & Time Helpers (`time.rs`)

Date calculations and relative timestamps are handled via zero-allocation utility functions in `time.rs` to remain WASM-safe without external time libraries [crates/core/src/time.rs:1-7]().

### Core Time Utilities
- **`TimeAgo`**: Enum representing relative age states (`JustNow`, `Minutes`, `Hours`, `Yesterday`, `Days`, `Date`) for localized UI formatting [crates/core/src/time.rs:20-34]().
- **`parse_rfc3339(text: &str) -> Option<i64>`**: Parses UTC timestamps (e.g., GitHub release publication times) into Unix epoch seconds using explicit ASCII validation and Howard Hinnant's civil calendar algorithm [crates/core/src/time.rs:36-79]().
- **`civil_from_unix(secs: i64) -> (i64, u32, u32)`**: Converts Unix epoch seconds into structural `(year, month, day)` tuples [crates/core/src/time.rs:81-93]().
- **`ago_kind(secs: i64, now: i64) -> TimeAgo`**: Classifies delta intervals into translation-neutral `TimeAgo` variants without allocating string buffers [crates/core/src/time.rs:114-129]().

Sources: [`crates/core/src/time.rs:1-143]()

---

# Page: Platform & Asset Selection

# Platform & Asset Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [crates/core/src/distro.rs](crates/core/src/distro.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/core/src/platform.rs](crates/core/src/platform.rs)
- [crates/core/src/protocol.rs](crates/core/src/protocol.rs)
- [crates/ui-egui/src/model.rs](crates/ui-egui/src/model.rs)
- [packaging/linux/package.sh](packaging/linux/package.sh)

</details>



The platform and asset selection module (`artcraft-launcher-core::platform` and `artcraft-launcher-core::distro`) provides the foundational types and matching logic required to identify the host execution environment, understand package distribution formats, parse remote release asset filenames, resolve architectural fallback chains, and detect native Linux package families.

---

### 2.3.1 Operating Systems, Architectures, and Platforms (`Os`, `Arch`, `Platform`)

The system models host environments using three core types defined in `crates/core/src/platform.rs`:
*   `Os`: Represents target operating systems (`Windows`, `MacOs`, `Linux`, `FreeBsd`) with human-readable label mappings via `Os::label` [crates/core/src/platform.rs:13-30]().
*   `Arch`: Represents CPU architectures (`X64`, `X86`, `Arm64`, `Riscv64`) with corresponding string labels via `Arch::label` [crates/core/src/platform.rs:33-49]().
*   `Platform`: A composite struct containing both `os` and `arch`. It provides `Platform::current()` to inspect compile-time target configs (`target_os` and `target_arch`) and returns `Option<Platform>` [crates/core/src/platform.rs:97-129]().

```mermaid
graph TD
  sub5["NaturalLanguageSpace: Host Environment"] -->|TargetOsConfig| nodeA["Os::current()"]
  sub5 -->|TargetArchConfig| nodeB["Arch::current()"]
  nodeA --> nodeC["Platform::current()"]
  nodeB --> nodeC
  nodeC --> nodeD["Platform::tokens()"]
  nodeC --> nodeE["Platform::default_kinds()"]
  
  classDef default font-family:monospace;
```
*Diagram 1: Natural Language Space to Code Entity Space mapping host environment discovery.*

Sources: [crates/core/src/platform.rs:13-129]()

---

### 2.3.2 Package Formats (`PackageKind`)

Craft App releases ship in multiple container or installer formats depending on the target OS. The `PackageKind` enum enumerates these formats [crates/core/src/platform.rs:52-66]():

| Variant | Label | Suffix Pattern | Target OS |
| :--- | :--- | :--- | :--- |
| `PackageKind::Msi` | `Installer (.msi)` | `.msi` | Windows |
| `PackageKind::PortableZip` | `Portable (.zip)` | `-portable.zip` | Windows |
| `PackageKind::Dmg` | `Disk image (.dmg)` | `.dmg` | macOS |
| `PackageKind::AppImage` | `AppImage` | `.AppImage` | Linux |
| `PackageKind::Deb` | `Debian package (.deb)` | `.deb` | Linux |
| `PackageKind::Rpm` | `RPM package (.rpm)` | `.rpm` | Linux |
| `PackageKind::Flatpak` | `Flatpak bundle` | `.flatpak` | Linux |
| `PackageKind::TarGz` | `Tarball (.tar.gz)` | `.tar.gz` | Linux, FreeBSD |

The platform implementation defines default installation strategies via `Platform::default_kinds()` and extended manual download options via `Platform::download_kinds()` [crates/core/src/platform.rs:157-174]().

Sources: [crates/core/src/platform.rs:52-174]()

---

### 2.3.3 Asset Name Parsing (`AssetName`, `parse_asset_name`)

Release assets follow a strict naming convention: `<app>-<version>-<os>-<arch>[-portable].<ext>` [crates/core/src/platform.rs:3-5](). 

The `parse_asset_name` function extracts structured metadata into an `AssetName` struct by matching known package suffixes and stripping application stems [crates/core/src/platform.rs:177-201](). Non-matching files (such as checksum manifests, `.zsync` deltas, or source tarballs) return `None` [crates/core/src/platform.rs:186-188]().

```mermaid
graph TD
  sub6["NaturalLanguageSpace: Release Filename"] -->|RawAssetName| nodeParse["parse_asset_name()"]
  nodeParse -->|MatchSuffix| nodeKind["PackageKind"]
  nodeParse -->|StripStem| nodeStem["AssetName.stem"]
  nodeParse -->|ExtractTokens| nodeTokens["AssetName.token"]
  
  classDef default font-family:monospace;
```
*Diagram 2: Asset filename parsing flow.*

Sources: [crates/core/src/platform.rs:177-201]()

---

### 2.3.4 Fallback Tokens & Asset Selection (`Platform::tokens`, `pick_asset`)

When selecting a downloadable asset for a given machine, the launcher evaluates compatibility using architecture-specific fallback tokens via `Platform::tokens()` [crates/core/src/platform.rs:140-154](). For instance:
*   `Windows` on `Arm64` falls back sequentially to `windows-arm64`, `windows-x64`, and `windows-x86` [crates/core/src/platform.rs:144]().
*   `MacOs` considers universal binaries first (`macos-universal`), followed by specific architectural slices [crates/core/src/platform.rs:146]().

The `pick_asset` helper iterates through these ordered fallback tokens and preferred package kinds to locate the optimal release `Asset`.

Sources: [crates/core/src/platform.rs:140-154]()

---

### 2.3.5 Linux Distribution Detection (`OsRelease`, `native_package`)

On Linux hosts, package manager integration depends on identifying the host distribution family. The `distro` module parses `/etc/os-release` files to populate an `OsRelease` structure [crates/core/src/distro.rs:9-35]().

```mermaid
graph TD
  sub7["NaturalLanguageSpace: Linux Distro File"] -->|OsReleaseText| nodeParse["parse_os_release()"]
  nodeParse -->|ExtractIDAndIDLike| nodeStruct["OsRelease"]
  nodeStruct -->|EvaluateFamily| nodeNative["native_package()"]
  nodeNative -->|DebianUbuntu| nodeDeb["PackageKind::Deb"]
  nodeNative -->|FedoraRhelSuse| nodeRpm["PackageKind::Rpm"]
  nodeNative -->|ArchUnknown| nodeNone["None (AppImage)"]
  
  classDef default font-family:monospace;
```
*Diagram 3: Natural Language Space to Code Entity Space mapping Linux distro detection.*

The `native_package()` function inspects `id` and `id_like` fields to determine whether the host system natively supports Debian packages (`PackageKind::Deb`), Red Hat/SUSE RPM packages (`PackageKind::Rpm`), or falls back to architecture-independent formats like AppImages [crates/core/src/distro.rs:48-59]().

Sources: [crates/core/src/distro.rs:1-60]()

---

# Page: Native Backend (artcraft-launcher-native)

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

# Page: NativeBackend Orchestration

# NativeBackend Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/native/src/backend.rs](crates/native/src/backend.rs)
- [crates/native/src/feed_throttle.rs](crates/native/src/feed_throttle.rs)
- [crates/native/src/install.rs](crates/native/src/install.rs)
- [crates/native/src/queue.rs](crates/native/src/queue.rs)
- [crates/native/src/screenshots.rs](crates/native/src/screenshots.rs)
- [crates/native/src/self_update.rs](crates/native/src/self_update.rs)

</details>



This page details the implementation of the desktop-only backend (`artcraft-launcher-native`), focusing on `backend.rs` worker orchestration, thread synchronization via `Shared`, command dispatch, event queues, feed throttling, system job queuing, and screenshot management.

---

## 1. Architectural Overview & State Sharing

The desktop backend implementation centers around `NativeBackend`, which serves as the concrete provider for the UI's abstract `Backend` trait `[crates/native/src/backend.rs:1]()`. Because the user interface runs on a single main thread (using `egui`/`eframe`), asynchronous operations—such as checking release feeds, downloading installers, invoking system package managers, and fetching screenshots—run on background threads. 

Thread safety and inter-thread communication are coordinated through an `Arc<Shared>` state container `[crates/native/src/backend.rs:52-82]`. Whenever a background task produces new data or changes status, it pushes an `Event` to the shared queue and invokes a registered `Waker` closure to trigger a UI repaint `[crates/native/src/backend.rs:85-89]`.

### Core Shared State Architecture

```mermaid
graph TD
    sub5["ui-egui thread"] -->|"Dispatches Command"| NB["NativeBackend"]
    NB -->|"Spawns/Delegates"| S["Shared (Arc)"]
    
    subgraph SharedState ["Shared Struct (crates/native/src/backend.rs)"]
        direction TB
        S_Events["events: Mutex<Vec<Event>>"]
        S_Waker["waker: Waker"]
        S_Latest["latest: Mutex<HashMap<String, Release>>"]
        S_Installed["installed: Mutex<HashMap<String, Installed>>"]
        S_Jobs["jobs: Mutex<HashMap<String, Arc<Stop>>>"]
        S_Throttle["feed_throttle: Mutex<FeedThrottle>"]
        S_Manifest["manifest: Mutex<Manifest>"]
    end

    S --> S_Events
    S_Events -->|"Calls waker()"| UI_Repaint["UI Repaint Loop"]
```

**Sources:** `[crates/native/src/backend.rs:52-89]`, `[crates/native/src/backend.rs:91-143]()`

---

## 2. Command Dispatch & Background Workers

The backend processes incoming UI commands asynchronously. Command dispatch routines validate options, check cache freshness, and spawn background tasks where appropriate.

### Polling & Fetching Strategies
To balance responsiveness against API limits, the background checker uses specific temporal constraints:
* **Freshness window (`FRESH_FOR`):** Automatic background checks separated by less than 4 minutes reuse cached responses to prevent request bursts from UI focus events or timer ticks `[crates/native/src/backend.rs:28-30]`.
* **Fallback cadence:** Once all applications have been loaded once (`loaded: AtomicBool`), GitHub fallback requests occur at most once per hour (`GITHUB_FALLBACK_EVERY`), or every 5 minutes during early boot (`EARLY_GITHUB_EVERY`) `[crates/native/src/backend.rs:31-35]`.
* **Worker concurrency:** Network requests during catalog/feed refresh are managed concurrently using a fixed worker pool limit (`WORKERS: usize = 4`) `[crates/native/src/backend.rs:48]`.

**Sources:** `[crates/native/src/backend.rs:25-49]()`, `[crates/native/src/backend.rs:101-143]()`

---

## 3. Feed Throttling (`FeedThrottle`)

Because every ArtCraft launcher polls the same central release feed API, `FeedThrottle` strictly rate-limits outgoing requests, preferring cached answers over aggressive network hammering `[crates/native/src/feed_throttle.rs:1-16]`.

### Throttling Mechanics
1. **Warmup vs. Steady State:** During initial load (`WARM_REQUESTS = 10`), requests can scale up to 10 per minute (`WARM_PER_WINDOW`), with gaps doubling after failures (`WARM_GAPS`) `[crates/native/src/feed_throttle.rs:26-32]`. In steady-state, it restricts requests to at most one per minute (`STEADY_PER_WINDOW`) `[crates/native/src/feed_throttle.rs:25-26]`.
2. **Failure Backoff:** Consecutive failures trigger an exponential backoff starting at 2 minutes (`FAILURE_BACKOFF`), capping at 1 hour (`MAX_FAILURE_BACKOFF`), modulated with jitter `[crates/native/src/feed_throttle.rs:33-37]`.
3. **HTTP 429 Protection:** Receiving an HTTP `429 Too Many Requests` status invokes a strict throttling penalty beginning at 15 minutes (`THROTTLE_BACKOFF`) and doubling up to 6 hours (`MAX_THROTTLE_BACKOFF`) `[crates/native/src/feed_throttle.rs:38-41]`. State is serialized to disk so that launcher restarts do not reset pending wait times `[crates/native/src/feed_throttle.rs:14-15]`.

```mermaid
graph TD
    Req["Request Initiated"] --> WaitCheck["FeedThrottle::wait(now)"]
    WaitCheck --> IsAllowed{{"Wait time == 0?"}}
    IsAllowed -->|No| Sleep["Backoff / Delay"]
    IsAllowed -->|Yes| Send["FeedThrottle::sending(now)"]
    Send --> Exec["HTTP Get Release Feed"]
    Exec --> Outcome["FeedThrottle::finished(outcome, now, jitter)"]
    Outcome -->|Answered| Reset["Reset failures & throttles"]
    Outcome -->|Failed| FailBackoff["Double backoff + jitter"]
    Outcome -->|Throttled 429| ThrottleBackoff["15m-6h backoff + Retry-After"]
```

**Sources:** `[crates/native/src/feed_throttle.rs:1-152]()`

---

## 4. System-Level Job Queue (`Queue`)

System package managers on Linux (`apt`, `dnf`, `rpm`) and Windows (`msiexec`) maintain system-wide locks. Running concurrent installer processes results in failures or database corruption. The `Queue` primitive coordinates exclusive execution slots `[crates/native/src/queue.rs:1-7]`.

### Queue Execution Modes
* **`Queue::alone`**: Executes exclusive tasks (such as standalone MSI executions or single-app tree extractions) that require the system installer lock to be free. It polls cancellation tokens periodically during waits `[crates/native/src/queue.rs:80-106]`.
* **`Queue::batched`**: Groups concurrent installation requests targeting the same underlying command line (`Vec<OsString>`) into a single execution batch, prompting the user for administrative credentials (e.g., via `polkit` or UAC) exactly once for multiple pending packages `[crates/native/src/queue.rs:108-165]`.

**Sources:** `[crates/native/src/queue.rs:1-166]()`

---

## 5. Screenshot Caching & Asynchronous Fetching

App details pages require high-resolution preview graphics. `screenshots.rs` manages local disk caching and validation to support offline viewing `[crates/native/src/screenshots.rs:1-4]`.

### Fetching and Validation Pipeline
1. **Cache Inspection (`saved_copy`):** Checks if a file exists on disk within size bounds (`MAX_SCREENSHOT_BYTES`) and verifies that its header bytes conform to JPEG standards (`looks_like_jpeg`) `[crates/native/src/screenshots.rs:14-19]`.
2. **Network Retrieval:** If a cached copy is missing or invalid, it downloads the asset via `Http::get_bytes` `[crates/native/src/screenshots.rs:32-37]`.
3. **Fail-Fast Circuit Breaker:** If a network error or server failure occurs, subsequent screenshot requests fail immediately with the recorded error string rather than hanging on individual timeouts, while valid cached copies continue to be served `[crates/native/src/screenshots.rs:48-82]`.

**Sources:** `[crates/native/src/screenshots.rs:1-82]()`

---

# Page: Install, Uninstall, and Launch

# Install, Uninstall, and Launch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/app-icons/figcraft.png](assets/app-icons/figcraft.png)
- [crates/native/src/backend.rs](crates/native/src/backend.rs)
- [crates/native/src/desktop_entry.rs](crates/native/src/desktop_entry.rs)
- [crates/native/src/install.rs](crates/native/src/install.rs)
- [crates/native/src/self_update.rs](crates/native/src/self_update.rs)

</details>



## Purpose and Scope

This section details the installation, uninstallation, upgrade, and desktop integration pipelines implemented within `artcraft-launcher-native`. The system manages per-platform native install routines (DMG, MSI, Debian/RPM packages, Flatpaks, AppImages, and FreeBSD tarball trees), cryptographic verification of downloaded assets via SHA-256 checksums, atomic swaps to prevent mid-install corruption, active process checks to avoid replacing running applications, and freedesktop `.desktop` entry management for AppImages [crates/native/src/install.rs:1-21]().

Sources: `crates/native/src/install.rs:1-21()`

---

## Per-Platform Install Routines

The central entry point for installing and updating Craft Apps is `install::install`, which takes a `CraftApp`, a `Release`, a target `Asset`, a `PackageKind`, and execution contexts encapsulated in a `Job` struct [crates/native/src/install.rs:34-52](). 

Depending on the target platform and package format, `install::install` branches to platform-specific helper routines:
- **macOS**: Installs the signed `.app` bundle from the release DMG into `/Applications` via `macos::install_dmg` [crates/native/src/install.rs:5-6, 68-69]().
- **Windows**: Executes the release MSI installer package via `windows::run_msi`, pointing it to `C:\Program Files\<App>` or user-selected directories [crates/native/src/install.rs:6-7, 70-71]().
- **Linux**: Integrates native system packages (`.deb` or `.rpm`) using system tools (`apt`, `dnf`, `rpm`) via `linux::install_package`, leveraging polkit for privilege elevation [crates/native/src/install.rs:7-9, 72-73](). If falling back or choosing an AppImage, `linux::install_appimage` places the binary into the user's application directory and invokes `linux::integrate` to register desktop icons and metadata [crates/native/src/install.rs:9-12, 75-78]().
- **FreeBSD**: Unpacks release trees into `/usr/local` or `~/.local` via `freebsd::install_tree` [crates/native/src/install.rs:13, 79-80]().

To determine which installation format to employ for an update or initial setup, `install::choose_kinds` evaluates existing installations, available system package managers, and user preferences [crates/native/src/install.rs:111-136]().

```mermaid
graph TD
    subcode ["Code Entity Space: install::install"]
    A["install(...)"] --> B{{"Match PackageKind"}}
    B -->|PackageKind::Dmg| C["macos::install_dmg"]
    B -->|PackageKind::Msi| D["windows::run_msi"]
    B -->|PackageKind::Deb / Rpm / Flatpak| E["linux::install_package"]
    B -->|PackageKind::AppImage| F["linux::install_appimage"]
    B -->|PackageKind::TarGz| G["linux::install_tree / freebsd::install_tree"]
    
    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
    style D fill:#fff,stroke:#000,stroke-width:2px
    style E fill:#fff,stroke:#000,stroke-width:2px
    style F fill:#fff,stroke:#000,stroke-width:2px
    style G fill:#fff,stroke:#000,stroke-width:2px
```

*Figure 1: Dispatch logic in `install::install` mapping package formats to native installation handlers.*

Sources: `crates/native/src/install.rs:34-136()`

---

## Integrity, Verification, and Safety Checks

Before any payload is unpacked or executed, the launcher enforces strict safety rules:
1. **Running Process Protection**: Before updating an app, `install::install` queries `process::is_running` on the installation location. If the target application is active, the installer rejects the operation, instructing the user to quit the application first [crates/native/src/install.rs:54-59]().
2. **SHA-256 Checksum Validation**: Downloaded binaries and archives fetched via `install::download` are verified against published cryptographic hashes before file system mutations occur [crates/native/src/install.rs:19-20, 61]().
3. **Download Retention on Failure**: If an installation phase fails or is cancelled, the downloaded file is preserved so subsequent attempts can bypass redundant network transfers, re-verifying the cached payload instead [crates/native/src/install.rs:90-94]().

```mermaid
sequenceDiagram
    participant UI as "NativeBackend"
    participant INS as "install::install"
    participant PROC as "process::is_running"
    participant DL as "download"
    
    UI->>INS: "install(app, release, asset, kind, ...)"
    INS->>PROC: "is_running(&inst.location)"
    alt App is Running
        PROC-->>INS: "true"
        INS-->>UI: "Err(App is running)"
    else App is Stopped
        PROC-->>INS: "false"
        INS->>DL: "download(release, asset, job)"
        DL-->>INS: "PathBuf (File)"
        INS->>INS: "Verify SHA-256 & Unpack"
    end
```

*Figure 2: Execution flow and safety guards prior to asset deployment.*

Sources: `crates/native/src/install.rs:34-97()`, `crates/native/src/backend.rs:1-1419()`

Sources: `crates/native/src/install.rs:34-97()`, `crates/native/src/backend.rs:1-1419()`

---

## Package Manager Integration and Desktop Entries

For formats lacking native system catalog integration (such as standalone AppImages), the launcher directly registers system integration artifacts. The `desktop_entry` module handles the rendering and parsing of freedesktop `.desktop` specification files [crates/native/src/desktop_entry.rs:1-9]().

Key components in `desktop_entry.rs`:
- `desktop_entry::render`: Constructs standard desktop entry text, populating `Name`, `Comment`, `Exec`, `Icon`, `Categories`, and `StartupWMClass` fields [crates/native/src/desktop_entry.rs:72-88]().
- `desktop_entry::exec_quote`: Safely escapes file paths for the `Exec=` directive according to the Desktop Entry specification [crates/native/src/desktop_entry.rs:43-63]().
- `MARKER`: Appends a special signature (`X-ArtCraft-Launcher=true`) to files it generates, ensuring the launcher only removes or replaces entries it previously created [crates/native/src/desktop_entry.rs:16-17, 85, 90-93]().

```mermaid
graph TD
    subcode ["Code Entity Space: desktop_entry"]
    A["desktop_entry::render"] --> B["desktop_entry::exec_quote"]
    A --> C["desktop_entry::meta"]
    A --> D["MARKER (X-ArtCraft-Launcher=true)"]
    E["desktop_entry::is_ours"] --> D
    F["desktop_entry::exec_program"] --> A
    
    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
    style D fill:#fff,stroke:#000,stroke-width:2px
    style E fill:#fff,stroke:#000,stroke-width:2px
    style F fill:#fff,stroke:#000,stroke-width:2px
```

*Figure 3: Function relationships within the `desktop_entry` module for Linux integration.*

Sources: `crates/native/src/desktop_entry.rs:1-132()`

---

# Page: Detection & Local Installations

# Detection & Local Installations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/artcraft-launcher/src/logging.rs](apps/artcraft-launcher/src/logging.rs)
- [crates/native/src/detect.rs](crates/native/src/detect.rs)
- [crates/native/src/packages.rs](crates/native/src/packages.rs)
- [crates/native/src/paths.rs](crates/native/src/paths.rs)
- [crates/native/src/process.rs](crates/native/src/process.rs)
- [packaging/linux/flatpak/ai.storyteller.artcraft-launcher.bundle.yml](packaging/linux/flatpak/ai.storyteller.artcraft-launcher.bundle.yml)
- [packaging/linux/flatpak/ai.storyteller.artcraft-launcher.yml](packaging/linux/flatpak/ai.storyteller.artcraft-launcher.yml)

</details>



The detection and local installations subsystem is responsible for discovering pre-existing or launcher-managed Craft applications across various host platforms, querying system package managers, resolving storage directories with portable mode support, and executing or spawning system processes safely. This functionality is primarily implemented across `crates/native/src/paths.rs`, `crates/native/src/detect.rs`, `crates/native/src/packages.rs`, and `crates/native/src/process.rs`.

---

## Path Resolution & Portable Mode (`paths.rs`)

The `Paths` struct defines the root locations where the launcher stores persistent data, cached archives, logs, and downloaded application packages [crates/native/src/paths.rs:6-12](). 

### Directory Structure and Portable Detection
Path resolution evaluates whether portable mode is active by inspecting the launcher directory for a `portable.txt` file [crates/native/src/paths.rs:18-20](). If present, all runtime data is anchored relative to an `ArtCraftLauncherData` folder adjacent to the executable [crates/native/src/paths.rs:88-94](). Otherwise, standard platform conventions (`dirs::data_local_dir` and `dirs::cache_dir`) are utilized [crates/native/src/paths.rs:21-23]().

```rust
pub struct Paths {
    pub data: PathBuf,
    pub cache: PathBuf,
}
```[crates/native/src/paths.rs:6-12]()

| Method / Function | Return Type | Description |
| :--- | :--- | :--- |
| `Paths::new()` | `Result<Self, String>` | Resolves standard user data/cache directories or falls back to portable mode root [crates/native/src/paths.rs:17-24](). |
| `portable_root()` | `Option<PathBuf>` | Detects `portable.txt` beside the current executable [crates/native/src/paths.rs:90-94](). |
| `write_atomic()` | `Result<(), String>` | Writes bytes via a temporary `.tmp` file followed by an atomic `std::fs::rename` [crates/native/src/paths.rs:79-86](). |
| `Paths::apps()` | `PathBuf` | Resolves the root directory for unpacked tarball installations (`<data>/apps`) [crates/native/src/paths.rs:64-67](). |
| `Paths::manifest()` | `PathBuf` | Returns the path to `installed.json` [crates/native/src/paths.rs:55-57](). |

### Diagram: Path Resolution & Portable Architecture

```mermaid
graph TD
    A["portable_root()"] -->|Finds portable.txt| B["ArtCraftLauncherData"]
    A -->|Not Found| C["System Dirs"]
    C -->|dirs::data_local_dir| D["data: Paths.data"]
    C -->|dirs::cache_dir| E["cache: Paths.cache"]
    B -->|Root Base| D
    B -->|Root Base| E
    D --> F["manifest(): installed.json"]
    D --> G["apps(): apps/"]
    E --> H["downloads(): cache/downloads"]
    E --> I["feed_cache(): cache/feed.json"]

    subCode["Code Entities: Paths, portable_root, write_atomic"]
```
Sources: [crates/native/src/paths.rs:6-94]()

---

## System Application Detection (`detect.rs`)

The `detect.rs` module scans the operating system to locate installed Craft applications regardless of how they were originally deployed [crates/native/src/detect.rs:1-10]().

### Snapshot and Detection Orchestration
To prevent redundant system queries, a `Snapshot` struct caches package lists once per scan pass [crates/native/src/detect.rs:17-22](). The primary entry point `detect()` checks the launcher's own installation manifest first, then falls back to platform-specific detection routines [crates/native/src/detect.rs:38-53]().

```rust
pub struct Snapshot {
    packages: Vec<crate::packages::Package>,
}
```[crates/native/src/detect.rs:17-22]()

- **macOS (`macos::detect`)**: Scans `/Applications` and `~/Applications` for bundles matching `.app`, reading version information from `Info.plist` [crates/native/src/detect.rs:3-3](), [crates/native/src/detect.rs:43-44](), [crates/native/src/detect.rs:146-168]().
- **Windows (`windows::detect`)**: Queries registry uninstaller entries matching the publisher (`Learning Machines LLC`) and checks program file locations via `exe_candidates()` [crates/native/src/detect.rs:4-5](), [crates/native/src/detect.rs:92-110]().
- **Linux (`linux::detect`)**: Evaluates AppImages (supporting naming conventions like `photocraft-0.6.0-linux-x86_64.AppImage` or Gear Lever's `photocraft.appimage`), native package managers (`dpkg`, `rpm`, `pacman`), and Flatpaks [crates/native/src/detect.rs:6-8](), [crates/native/src/detect.rs:78-89]().
- **FreeBSD (`freebsd::detect`)**: Scans tarball installations and `/usr/local/bin/<app>` [crates/native/src/detect.rs:9](), [crates/native/src/detect.rs:49-50]().

### Diagram: Detection Pipeline Flow

```mermaid
graph TD
    A["detect(app, manifest, snapshot)"] --> B["from_manifest(app, manifest)"]
    B -->|Found| C["Return Installed (Launcher Source)"]
    B -->|Not Found| D["Platform-Specific Scan"]
    
    D --> E["macos::detect(app)"]
    D --> F["windows::detect(app)"]
    D --> G["linux::detect(app, snapshot)"]
    D --> H["freebsd::detect(app)"]

    E --> I["Read Info.plist"]
    F --> J["Check Registry & Program Files"]
    G --> K["Check AppImages & packages::Snapshot"]

    subCode["Code Entities: detect, Snapshot, from_manifest, appimage_version"]
```
Sources: [crates/native/src/detect.rs:17-53](), [crates/native/src/detect.rs:78-89](), [crates/native/src/detect.rs:141-168]()

---

## Package Manager Queries (`packages.rs`)

The `packages.rs` module implements pure parsing functions for system package manager outputs across Debian (`dpkg`), RPM-based systems (`rpm`), Arch Linux (`pacman`), and Flatpak (`flatpak list`/`info`) [crates/native/src/packages.rs:1-4]().

### Package Struct and Parsers
Each discovered package is mapped to a unified `Package` struct containing its management source, package name, and raw version string [crates/native/src/packages.rs:9-16]().

```rust
pub struct Package {
    pub manager: InstallSource,
    pub name: String,
    pub version: String,
}
```[crates/native/src/packages.rs:9-16]()

| Function | Input Format | Output | Description |
| :--- | :--- | :--- | :--- |
| `parse_dpkg()` | `dpkg-query` output | `Vec<(String, String)>` | Filters installed packages and extracts package names and versions [crates/native/src/packages.rs:18-32](). |
| `parse_rpm()` | `rpm -qa` output | `Vec<(String, String)>` | Splits pipe-delimited name and version rows [crates/native/src/packages.rs:34-37](). |
| `parse_pacman()` | `pacman -Q` output | `Vec<(String, String)>` | Parses whitespace-separated name and version records [crates/native/src/packages.rs:39-47](). |
| `parse_flatpak_list()` | `flatpak list` tab output | `Vec<(String, String)>` | Extracts application IDs and versions [crates/native/src/packages.rs:49-59](). |
| `candidate_names()` | `CraftApp`, `InstallSource` | `Vec<String>` | Generates possible package names (e.g., handling `-bin`, `-git`, or reverse-DNS bundle IDs) [crates/native/src/packages.rs:70-79](). |

Sources: [crates/native/src/packages.rs:1-92]()

---

## Process Execution, Sandboxing & Checks (`process.rs`)

The `process.rs` module handles spawning child processes, capturing outputs, managing timeouts, detecting sandboxed environments, and opening files or URLs [crates/native/src/process.rs:1-3]().

### Key Functions and Sandbox Handling
- **`command(program)`**: Returns a `std::process::Command` configured with `CREATE_NO_WINDOW` on Windows [crates/native/src/process.rs:9-17]() and cleans AppImage-injected environment variables (`LD_LIBRARY_PATH`, `APPDIR`, etc.) on Unix to prevent library contamination in child processes [crates/native/src/process.rs:18-44]().
- **`run()` / `capture()`**: Spawns a process with piped I/O, polls execution status with non-blocking threads up to a specified `timeout`, and captures stdout/stderr [crates/native/src/process.rs:47-93]().
- **`in_sandbox()`**: Detects if the launcher is running inside a Flatpak container via `FLATPAK_ID` environment variable or the existence of `/.flatpak-info` [crates/native/src/process.rs:104-107]().
- **`flatpak_command()` / `capture_flatpak()`**: Automatically delegates execution to the host system via `flatpak-spawn --host` when sandboxed [crates/native/src/process.rs:109-129]().
- **`launch_binary()`**: Starts an application binary from its parent folder in a detached state (`spawn_detached`), handling flatpak host delegation when necessary [crates/native/src/process.rs:145-159]().

### Diagram: Process Execution & Sandbox Flow

```mermaid
graph TD
    A["command(program)"] -->|Windows| B["Apply CREATE_NO_WINDOW"]
    A -->|Unix| C["clean_appimage_env()"]
    
    D["run(program, args, timeout)"] --> E["Spawn Child Process"]
    E --> F["Read stdout/stderr via read_all()"]
    F --> G["Loop try_wait() with timeout"]
    G -->|Success| H["Return Ok(stdout)"]
    G -->|Timeout/Error| I["Kill Process & Return Err"]

    J["launch_binary(exe, args)"] --> K["Check in_sandbox()"]
    K -->|Sandboxed| L["flatpak-spawn --host exe"]
    K -->|Host| M["Direct execution"]
    L --> N["spawn_detached(cmd)"]
    M --> N

    subCode["Code Entities: command, clean_appimage_env, run, in_sandbox, launch_binary"]
```
Sources: [crates/native/src/process.rs:9-159]()

---
Sources:
- [crates/native/src/detect.rs:1-169]()
- [crates/native/src/process.rs:1-194]()
- [crates/native/src/paths.rs:1-94]()
- [crates/native/src/packages.rs:1-151]()

---

# Page: Networking: HTTP, Proxy, TLS

# Networking: HTTP, Proxy, TLS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/native/src/http.rs](crates/native/src/http.rs)
- [crates/native/src/lib.rs](crates/native/src/lib.rs)
- [crates/native/src/proxy.rs](crates/native/src/proxy.rs)

</details>



The networking subsystem of `artcraft-launcher-native` handles all outbound HTTPS traffic, including API queries to GitHub, fetching release metadata feeds, asset downloads, proxy discovery, and TLS certificate validation. It relies on the `ureq` HTTP client configured with specialized agent profiles tailored for distinct latency and timeout requirements.

---

## 1. The `Http` Client and Agent Profiles

The core networking operations are encapsulated within the `Http` struct defined in `crates/native/src/http.rs`. Rather than using a single global client, `Http` maintains four distinct `ureq::Agent` instances [crates/native/src/http.rs:32-40] configured for specific workloads:

*   `small`: Used for general API calls and text fetching, with a global timeout of 20 seconds [crates/native/src/http.rs:34,60-67].
*   `feed`: Configured for ArtCraft release feeds with a short connection timeout of 5 seconds and a global timeout of 10 seconds to prevent slow servers from blocking launcher checks [crates/native/src/http.rs:36,68-76].
*   `no_redirect`: Configured with `max_redirects(0)` to inspect intermediate redirect headers without following them [crates/native/src/http.rs:37,77-86].
*   `download`: Configured with extended timeouts (`timeout_connect` of 20 seconds, `timeout_recv_response` of 60 seconds, and custom body receive timeouts) for binary assets and installer downloads [crates/native/src/http.rs:38,87-97].

TLS validation utilizes the platform's native root certificate store (`TlsConfig::builder().root_certs(ureq::tls::RootCerts::PlatformVerifier)`) [crates/native/src/http.rs:57], ensuring that OS-specific trust stores and third-party antivirus HTTPS scanning roots are correctly recognized.

```mermaid
graph TD
    sub5[""Client Application""] -->|"Calls API / Feed / Download"| nodeHttp[""Http struct (crates/native/src/http.rs:32)""]
    nodeHttp -->|"small agent"| nodeSmall[""ureq::Agent (crates/native/src/http.rs:34)""]
    nodeHttp -->|"feed agent"| nodeFeed[""ureq::Agent (crates/native/src/http.rs:36)""]
    nodeHttp -->|"no_redirect agent"| nodeNoRedir[""ureq::Agent (crates/native/src/http.rs:37)""]
    nodeHttp -->|"download agent"| nodeDownload[""ureq::Agent (crates/native/src/http.rs:38)""]
    
    nodeSmall -->|"HTTPS"| targetGitHub[""GitHub API / Endpoints""]
    nodeFeed -->|"HTTPS"| targetFeed[""ArtCraft Release Feed""]
```
*Sources: `crates/native/src/http.rs:32-102`*

---

## 2. API Responses, Rate Limiting, and Headers

Requests made through `Http::get_api` process responses into a strongly-typed `Fetched` enum [crates/native/src/http.rs:18-30]:

*   `Fetched::Body`: Contains the response text and an optional `etag` header for caching [crates/native/src/http.rs:19-22].
*   `Fetched::NotModified`: Returned on HTTP `304` when an `If-None-Match` header matches the server state [crates/native/src/http.rs:23-24].
*   `Fetched::NotFound`: Returned on HTTP `404` [crates/native/src/http.rs:25].
*   `Fetched::RateLimited`: Returned on HTTP `403` or `429` when rate limits are exceeded, capturing the reset timestamp if provided by GitHub headers (`x-ratelimit-reset`) [crates/native/src/http.rs:26-29,127-135].

Optional authentication via `ARTCRAFT_LAUNCHER_GITHUB_TOKEN` can be supplied to raise GitHub API limits from 60 to 5,000 requests per hour [crates/native/src/http.rs:98-100], injected strictly for requests targeting `https://api.github.com/` [crates/native/src/http.rs:110-114].

Sources: `crates/native/src/http.rs:17-151`

---

## 3. Proxy Configuration & OS Integration

Proxy selection is managed by `crates/native/src/proxy.rs`. The launcher first checks standard environment variables (`http_proxy`, `HTTPS_PROXY`, etc.) via `Proxy::try_from_env()` [crates/native/src/proxy.rs:21]. If environment variables are absent, it queries native OS settings [crates/native/src/proxy.rs:25]:

*   **Windows**: Queries the registry path `Software\Microsoft\Windows\CurrentVersion\Internet Settings` to read `ProxyEnable`, `ProxyServer`, and `ProxyOverride` [crates/native/src/proxy.rs:51-65].
*   **macOS**: Executes and parses `/usr/sbin/scutil --proxy` to extract system proxy configurations and exception lists [crates/native/src/proxy.rs:67-71,131-167].
*   **Linux / BSDs**: Relies entirely on environment variables since desktop environments expose proxies via standard environment variables [crates/native/src/proxy.rs:73-77].

Loopback addresses (`localhost`, `127.0.0.1`, `[::1]`) and bypass rules defined in system configurations are automatically exempted from proxy routing [crates/native/src/proxy.rs:38-49].

```mermaid
graph TD
    nodePick[""proxy::pick() (crates/native/src/proxy.rs:20)""] -->|"Check Env"| nodeEnv[""Proxy::try_from_env() (crates/native/src/proxy.rs:21)""]
    nodeEnv -->|"Found"| nodeReturnEnv[""Return Environment Proxy""]
    nodeEnv -->|"Not Found"| nodeSystem[""system() (crates/native/src/proxy.rs:25)""]
    
    nodeSystem -->|"Windows"| nodeWin[""Windows Registry (crates/native/src/proxy.rs:51)""]
    nodeSystem -->|"macOS"| nodeMac[""scutil --proxy (crates/native/src/proxy.rs:67)""]
    nodeSystem -->|"Linux/BSD"| nodeLin[""Environment Only (crates/native/src/proxy.rs:73)""]
    
    nodeWin --> nodeToProxy[""to_proxy() (crates/native/src/proxy.rs:40)""]
    nodeMac --> nodeToProxy
    nodeToProxy -->|"Returns Proxy with Bypass Rules"| nodeFinal[""ureq Agent Config""]
```
*Sources: `crates/native/src/proxy.rs:20-77`, `crates/native/src/proxy.rs:131-167`*

---

## 4. Native Library Surface (`lib.rs`)

The `artcraft-launcher-native` crate exposes networking and proxy modules externally through `lib.rs`, alongside utility helpers such as Unix timestamp resolution via `now()` [crates/native/src/lib.rs:14,21,31-33]:

```rust
pub mod http;
pub mod proxy;
```

Sources: `crates/native/src/lib.rs:1-34`

---

# Page: Launcher Self-Update

# Launcher Self-Update

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/native/src/backend.rs](crates/native/src/backend.rs)
- [crates/native/src/install.rs](crates/native/src/install.rs)
- [crates/native/src/self_update.rs](crates/native/src/self_update.rs)
- [crates/native/src/single_instance.rs](crates/native/src/single_instance.rs)

</details>



The launcher self-update mechanism detects how the current launcher instance was deployed on the host system, downloads and cryptographically verifies new releases, and coordinates platform-specific binary replacement via detached helper processes or package managers. Because a running executable cannot be directly overwritten on all platforms (notably Windows), the launcher exits cleanly after spawning an update routine or helper sequence that performs the atomic swap and relaunches the updated binary.

Sources: `[crates/native/src/self_update.rs:1-18](), [crates/native/src/backend.rs:91-100]()`

---

## 3.5.1 Install Kind Detection

When the launcher starts, it inspects its own execution path (`std::env::current_exe()`) to determine how it was installed. This state is represented by the `Install` enum in `self_update.rs`.

```rust
pub enum Install {
    MacApp(PathBuf),
    Msi(PathBuf),
    Portable(PathBuf),
    AppImage(PathBuf),
    Package(PackageKind, PathBuf),
}
```

Platform-specific detection routines inspect filesystem markers, bundle structure, or system package databases:
- **macOS**: Walks ancestors of the executable to find a `.app` bundle, parsing `Contents/Info.plist` to verify `CFBundleIdentifier` matches the official launcher bundle ID (`[crates/native/src/self_update.rs:95-101]()`).
- **Windows**: Checks for a `portable.txt` file adjacent to the executable to identify portable installations, or queries registry keys (`Software\Learning Machines LLC\ArtCraft Launcher`) and default local application directories to identify per-user MSI deployments (`[crates/native/src/self_update.rs:103-126]()`).
- **Linux**: Inspects the `APPIMAGE` environment variable, checks standard system paths (`/usr/bin`), and queries package registries via `dpkg-query` or `rpm` to detect Debian packages, RPM packages, or AppImages (`[crates/native/src/self_update.rs:128-147]()`).

Diagram: Platform Install Kind Detection Architecture

```mermaid
graph TD
    subgraph "self_update.rs"
      A["current()"] --> B["detect()"]
      B -->|"macOS"| C["Install::MacApp"]
      B -->|"Windows"| D["Install::Portable / Install::Msi"]
      B -->|"Linux"| E["Install::AppImage / Install::Package"]
    end
```
Sources for diagram: `[crates/native/src/self_update.rs:89-147]()`

Sources: `[crates/native/src/self_update.rs:36-147]()`

---

## 3.5.2 Downloading and Verification

Once an update is triggered, the launcher downloads the appropriate release asset for the host platform. 

- **Download & Checksums**: Downloads are handled through `install::download`, which enforces SHA-256 cryptographic verification against published release manifests before any files are modified or extracted (`[crates/native/src/install.rs:61-64]()`).
- **Loop Prevention**: To prevent recursive update loops (where a newly updated binary reports a version tag mismatch or processes an environment override incorrectly), the launcher records a temporary marker file in data storage (`self-update.txt`) via `just_updated_to`, exempting the target version from being immediately re-offered (`[crates/native/src/self_update.rs:70-86]()`).
- **Pretend Versioning**: For testing or development workflows, the `ARTCRAFT_LAUNCHER_PRETEND_VERSION` environment variable can override `current_version()` to force self-update behaviors (`[crates/native/src/self_update.rs:62-69]()`).

Sources: `[crates/native/src/install.rs:44-97](), [crates/native/src/self_update.rs:62-86]()`

---

## 3.5.3 Detached Helper Processes and Binary Replacement Per Platform

Because operating systems handle running binary locks differently, the replacement strategy varies by `Install` kind:

| Installed As | Replacement Mechanism |
| :--- | :--- |
| **macOS (`.app`)** | Copies the new bundle from the downloaded DMG directly over the existing `.app` bundle (permitted while running on macOS), then reopens it (`[crates/native/src/self_update.rs:11-12]()`). |
| **Windows MSI** | Exits the application, executes the new MSI installer in silent/interactive upgrade mode to reinstall into the identical folder, and restarts the executable (`[crates/native/src/self_update.rs:12-13]()`). |
| **Windows Portable** | Exits the application, extracts the new portable ZIP over the existing folder structure (preserving user settings inside `ArtCraftLauncherData`), and restarts (`[crates/native/src/self_update.rs:13-14]()`). |
| **Linux AppImage** | Overwrites the existing AppImage file in-place or swaps the symlink, then spawns the new process (`[crates/native/src/self_update.rs:14-15]()`). |
| **Linux Package (`.deb`/`.rpm`)** | Invokes the system package manager with appropriate privilege elevation prompts, then restarts (`[crates/native/src/self_update.rs:15-16]()`). |

Diagram: Self-Update Execution and Replacement Pipeline

```mermaid
graph TD
    subgraph "self_update.rs & install.rs"
      AA["NativeBackend::update"] --> BB["install::download"]
      BB --> CC["self_update::update"]
      CC --> DD["SpawnHelperProcess"]
      DD --> EE["ExitLauncher"]
      EE --> FF["ReplaceBinaryOrRunInstaller"]
      FF --> GG["LaunchNewExecutable"]
    end
```
Sources for diagram: `[crates/native/src/self_update.rs:154-160]()`

Sources: `[crates/native/src/self_update.rs:1-18], [crates/native/src/install.rs:44-97]()`

---

## 3.5.4 Single-Instance Handshaking & Takeover

During self-update and normal startup, the launcher ensures single-instance exclusivity using a local loopback port (`PORT: u16 = 47_413`) managed by `single_instance.rs` (`[crates/native/src/single_instance.rs:26-28]()`).

- When a new launcher process starts while an older version is running, it transmits a `hello <version>` handshake payload (`[crates/native/src/single_instance.rs:29-32]()`).
- If the incoming process is newer than the running instance, the running instance evaluates whether it is safe to quit (i.e., not actively executing a critical file installation job) and returns a `Replace` request response (`[crates/native/src/single_instance.rs:36-44](), [crates/native/src/single_instance.rs:126-137]()`).
- The running instance exits, freeing the port so the new launcher can immediately claim primary control and complete its startup or update finalization (`[crates/native/src/single_instance.rs:79-91]()`).

Sources: `[crates/native/src/single_instance.rs:1-160]()`

---

# Page: User Interface (artcraft-launcher-ui-egui)

# User Interface (artcraft-launcher-ui-egui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/app.rs](crates/ui-egui/src/app.rs)
- [crates/ui-egui/src/views.rs](crates/ui-egui/src/views.rs)

</details>



The `artcraft-launcher-ui-egui` crate is the shared graphical user interface library for the Craft Launcher, built on top of the `egui` and `eframe` immediate-mode GUI frameworks. It defines the application state machine, layout views, design system widgets, modal dialogs, and internationalization infrastructure consumed by both the desktop and WebAssembly shells.

For details, see the child pages:
- [LauncherUi State Machine](#4.1)
- [Views: Grid, Table, Header & Footer](#4.2)
- [Widgets & Design System](#4.3)
- [Dialogs & Settings UI](#4.4)
- [Internationalization](#4.5)

```mermaid
graph TD
    UI["artcraft-launcher-ui-egui"] --> App["app.rs LauncherUi & Host"]
    UI --> Views["views.rs Grid & Table"]
    UI --> Widgets["widgets.rs & theme.rs"]
    UI --> Dialogs["dialogs.rs & settings.rs"]
    UI --> I18n["i18n.rs Engine"]
```
Sources: [crates/ui-egui/src/app.rs:1-63](), [crates/ui-egui/src/views.rs:1-50](), [crates/ui-egui/src/dialogs.rs:1-30]()

---

## 4.1 LauncherUi State Machine

The central coordinator of the user interface is `LauncherUi`, defined in `crates/ui-egui/src/app.rs`. It maintains application state, manages communication with backend workers through the `Backend` trait, processes incoming events, triggers background checks, and controls error popups and toasts [crates/ui-egui/src/app.rs:33-145]().

The UI lifecycle relies on the `Host` trait to abstract shell-specific capabilities that `egui` cannot handle natively, such as managing the system tray, opening native notifications, querying desktop environments, and checking system motion preferences [crates/ui-egui/src/app.rs:33-63]().

```mermaid
graph TD
    MainLoop["LauncherUi::update"] --> Poll["backend.poll_events"]
    Poll --> HandleEvent["Process Backend Events"]
    HandleEvent --> DrawHeader["header()"]
    DrawHeader --> DrawViews["toolbar() & views"]
    DrawViews --> DrawDialogs["dialogs()"]
```
Sources: [crates/ui-egui/src/app.rs:33-145]()

For comprehensive details on the state machine, event loops, and host abstractions, see [LauncherUi State Machine](#4.1).

---

## 4.2 Views: Grid, Table, Header & Footer

The primary layout engine is housed in `crates/ui-egui/src/views.rs`. It renders the top navigation header, toolbars, filtering controls, and the two core view modes: a card-based grid layout and a structured table layout [crates/ui-egui/src/views.rs:1-126]().

Views manage primary user actions such as installing, updating, retrying, and launching applications via the `Primary` action resolver [crates/ui-egui/src/views.rs:42-50](). They also coordinate context menus, release notes drawers, and screenshot inspectors.

For layout rendering rules, filter mechanics, and primary action routing, see [Views: Grid, Table, Header & Footer](#4.2).

---

## 4.3 Widgets & Design System

The visual identity of the launcher is defined by custom primitives in `crates/ui-egui/src/widgets.rs` and the design token system in `crates/ui-egui/src/theme.rs`. The design language emphasizes hairline borders, monochrome label styling, square controls, and explicit structural layout cells.

This crate manages typography tokens, font loading, custom window title bars, and asset icon rendering, ensuring consistent cross-platform presentation across Linux, macOS, and Windows.

For widget primitives, token definitions, and font configuration, see [Widgets & Design System](#4.3).

---

## 4.4 Dialogs & Settings UI

Modal interactions and user preferences are handled by `crates/ui-egui/src/dialogs.rs` and `crates/ui-egui/src/settings.rs`. The dialog engine supports confirmation modals for uninstalls, settings configuration panels, launcher update prompts, and release notes viewers [crates/ui-egui/src/app.rs:71-90]().

Preferences such as theme choices, filter states, and installation paths are serialized and persisted across sessions using structured models managed by the settings subsystem.

For modal implementations and preference persistence structures, see [Dialogs & Settings UI](#4.4).

---

## 4.5 Internationalization

The internationalization (i18n) engine powers localized rendering across multiple languages, including CJK font fallback resolution and plural rule handling [crates/ui-egui/src/app.rs:147-153](). Translation catalogs are parsed from tab-separated value (TSV) files, supporting runtime locale switching and string formatting macros (`tl!`, `tn!`, `trn!`).

For details on translation catalogs, pluralization rules, CJK font coverage, and locale detection, see [Internationalization](#4.5).

---

# Page: LauncherUi State Machine

# LauncherUi State Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/artcraft-launcher-web/Cargo.toml](apps/artcraft-launcher-web/Cargo.toml)
- [apps/artcraft-launcher-web/src/web.rs](apps/artcraft-launcher-web/src/web.rs)
- [apps/artcraft-launcher/Cargo.toml](apps/artcraft-launcher/Cargo.toml)
- [apps/artcraft-launcher/src/motion.rs](apps/artcraft-launcher/src/motion.rs)
- [crates/ui-egui/src/app.rs](crates/ui-egui/src/app.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/motion.rs](crates/ui-egui/src/motion.rs)

</details>



This section covers the core architecture of the shared user interface state machine within `artcraft-launcher-ui-egui`, focusing on `crates/ui-egui/src/app.rs` [crates/ui-egui/src/app.rs:1-696](). It orchestrates the asynchronous event loop, manages UI states, coordinates with platform-specific windowing shells via the `Host` trait, handles modal dialogs, manages transient toasts, and drives automated updates for the Craft App Suite.

---

## 1. The `Host` Trait and Platform Abstraction

The user interface crate is designed to be agnostic of the embedding shell (desktop vs. browser web assembly). Platform-specific capabilities—such as window decorations, system tray integration, login item registration, desktop space routing, and accessibility settings for reduced motion—are abstracted behind the `Host` trait (`crates/ui-egui/src/app.rs:33-63`).

```
+-----------------------------------+
|            LauncherUi             |  (crates/ui-egui/src/app.rs)
+-----------------------------------+
                  |
                  v calls methods on
+-----------------------------------+
|            Host Trait             |  (crates/ui-egui/src/app.rs:33-63)
+-----------------------------------+
     /                         \
    v                           v
+-----------------------+   +-----------------------+
|      Desktop Host     |   |       WebHost         |
| (apps/artcraft-launcher)|   | (apps/artcraft-launcher-web/src/web.rs)|
+-----------------------+   +-----------------------+
```

Sources: `crates/ui-egui/src/app.rs:33-63`, `apps/artcraft-launcher-web/src/web.rs:100-106`

The `Host` trait provides default implementations for all methods, ensuring that web builds or minimal headless environments require no platform-specific code. Key operations include:
- `title_bar(&self) -> TitleBar`: Determines whether the OS, the custom header renderer, or macOS traffic lights control window decorations (`crates/ui-egui/src/app.rs:18-37`).
- `notify(&mut self, _title: &str, _body: &str)`: Triggers native system notifications (`crates/ui-egui/src/app.rs:38-39`).
- `reduce_motion(&self) -> bool`: Queries the OS or browser for accessibility animation preferences (`crates/ui-egui/src/app.rs:57-60`, `apps/artcraft-launcher-web/src/web.rs:103-105`).

---

## 2. `LauncherUi` State Representation

The `LauncherUi` struct holds the complete mutable state of the application launcher during its runtime loop (`crates/ui-egui/src/app.rs:92-145`). 

```
+--------------------------------------------------------------------------+
|                               LauncherUi                                 |
|  - backend: Box<dyn Backend>                                            |
|  - settings: Settings                                                    |
|  - entries: Vec<AppEntry>                                                |
|  - caps: Capabilities                                                    |
|  - dialog: Option<Dialog>                                                |
|  - toasts: Vec<Toast>                                                    |
|  - detail: Option<String>                                                |
+--------------------------------------------------------------------------+
```

Sources: `crates/ui-egui/src/app.rs:92-145`

Core fields managed within `LauncherUi` include:
- `backend`: A trait object implementing `artcraft_launcher_core::protocol::Backend` for dispatching commands and processing events.
- `settings`: User preferences persisted across runs (`crates/ui-egui/src/settings.rs`).
- `entries`: A collection of `AppEntry` items representing the current installation state and release metadata of apps in the suite (`crates/ui-egui/src/model.rs`).
- `dialog`: Optional active modal dialog (such as confirmation prompts, app release notes, or launcher self-updates) (`crates/ui-egui/src/app.rs:71-90`).
- `toasts`: A stack of transient notification messages displayed in the corner of the UI (`crates/ui-egui/src/app.rs:65-69`).

---

## Code-to-System Architecture

The following diagram bridges the high-level operational flow of the UI loop to specific code entities and modules within `artcraft-launcher-ui-egui` and `artcraft-launcher-core`.

```mermaid
graph TD
    subgraph "Core Protocol Layer"
        Backend[artcraft_launcher_core::protocol::Backend]
        Command[artcraft_launcher_core::protocol::Command]
        Event[artcraft_launcher_core::protocol::Event]
    end

    subgraph "UI State Machine"
        Ui[LauncherUi] -->|Dispatches| Command
        Ui -->|Polls Events| Event
        Ui -->|Renders| Views[crates/ui-egui/src/views.rs]
        Ui -->|Manages Modals| Dialogs[crates/ui-egui/src/dialogs.rs]
    end

    subgraph "Host Integration"
        HostTrait[LauncherUi Host Trait] -->|Notifies| NativeHost[Desktop Shell]
        HostTrait -->|Queries Motion| WebHost[WebHost in web.rs]
    end

    Backend -->|Emits| Event
    Command -->|Executed By| Backend
```

Sources: `crates/ui-egui/src/app.rs:33-145`, `apps/artcraft-launcher-web/src/web.rs:100-128`

---

## 3. Event Handling and Update Loops

The UI update cycle alternates between logic processing and immediate-mode rendering. In the desktop and web shells, `LauncherUi::logic` is invoked to process incoming backend events, check for automatic updates, and recalculate window focus or rescan intervals.

```mermaid
sequenceDiagram
    participant Eframe as eframe App Loop
    participant UI as LauncherUi (app.rs)
    participant Backend as Backend Implementation

    Eframe->>UI: logic(ctx, host)
    UI->>Backend: Polls event queue
    Backend-->>UI: Returns Vec<Event>
    
    alt Event::JobProgress
        UI->>UI: Update installation phase / progress
    else Event::AppListChanged
        UI->>UI: Refresh AppEntry models
    end

    Eframe->>UI: ui(ui_context, host)
    UI->>UI: Render grid/table views, toasts, and active dialogs
    UI->>Host: Check reduce_motion() & title_bar()
```

Sources: `crates/ui-egui/src/app.rs:1-161`, `apps/artcraft-launcher-web/src/web.rs:112-128`

### Periodic Background Tasks
The state machine implements automatic background re-scanning (`RESCAN_EVERY`) to detect applications installed or removed outside the scope of the launcher (`crates/ui-egui/src/app.rs:138-159`). When the main window regains focus after being backgrounded, focus-loss tracking triggers a targeted check (`RESCAN_ON_FOCUS_AFTER`).

---

## 4. Dialogs and Transient Toasts

Modal dialogs are represented by the `Dialog` enum, which categorizes views like release notes, uninstall confirmations, settings, and launcher self-update prompts (`crates/ui-egui/src/app.rs:71-77`). Each dialog variant exposes a unique memory key via `Dialog::key` to guarantee persistent sizing memory across distinct instances (`crates/ui-egui/src/app.rs:79-90`).

Transient status messages are handled via the `Toast` struct (`crates/ui-egui/src/app.rs:65-69`), which stores display text, error state flags, and a monotonic timestamp (`until`) determining when the notification expires from the overlay stack.

Sources: `crates/ui-egui/src/app.rs:65-90`

---

# Page: Views: Grid, Table, Header & Footer

# Views: Grid, Table, Header & Footer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/details.rs](crates/ui-egui/src/details.rs)
- [crates/ui-egui/src/notes.rs](crates/ui-egui/src/notes.rs)
- [crates/ui-egui/src/views.rs](crates/ui-egui/src/views.rs)

</details>



The views and layout layer of the `artcraft-launcher-ui-egui` crate is responsible for rendering the primary application shell structure (`crates/ui-egui/src/views.rs` [crates/ui-egui/src/views.rs:1-3]()), contextual app item lists via grid cards and tabular modes, toolbars, filtering mechanisms, details drawers (`crates/ui-egui/src/details.rs` [crates/ui-egui/src/details.rs:1-158]()), and release notes rendering (`crates/ui-egui/src/notes.rs` [crates/ui-egui/src/notes.rs:1-74]()). It matches the minimalist aesthetic of getartcraft.com, incorporating hairline grid borders, monospaced typography flags, and square controls.

## Header & Toolbar Architecture

The header section serves as the global navigation boundary, incorporating platform-specific window controls (such as macOS traffic lights space handling) and the ArtCraft suite wordmark logo (`crates/ui-egui/src/views.rs:52-127]`).

```
+-------------------------------------------------------------------------------------------------------------------+
| LauncherUi::header                                                                                                |
|  +---------------------+  +-------------------------+  +------------------------------------+  +---------------+  |
|  | window_buttons      |  | Logo / TitleBar         |  | Navigation Links / View Switchers  |  | Status HUD    |  |
|  | (Custom / MacOs)    |  | (artcraft_logo & title) |  | (Grid · Table · Discord · Updates) |  | (Tags & Suite)|  |
|  +---------------------+  +-------------------------+  +------------------------------------+  +---------------+  |
+-------------------------------------------------------------------------------------------------------------------+
```
*Sources: [crates/ui-egui/src/views.rs:52-127]()*

The toolbar handles active filter criteria (`Filter::All`, `Filter::Installed`, `Filter::Hidden`) and displays alert notifications or self-update banners when `LauncherUi::launcher_update` is present (`crates/ui-egui/src/views.rs:129-145]`).

---

## View Modes: Grid vs. Table

Users can toggle between two primary visual representations of the application suite via `ViewMode` settings (`crates/ui-egui/src/views.rs:102-108]()`):

1. **Grid Mode (`ViewMode::Grid`)**: Lenders items as a collection of responsive cards (`CARD_MIN_W: f32 = 320.0`, `CARD_H: f32 = 280.0`). Each card features an app identification strip, version details, and primary interaction triggers (`crates/ui-egui/src/views.rs:59-63]`).
2. **Table Mode (`ViewMode::Table`)**: Lays out app records in a row-oriented configuration optimized for dense data inspection, showing status indicators, package paths, current versions, and direct modification actions.

```
+---------------------------------------------------------------------------------------+
| LauncherUi                                                                            |
|   ├── settings.view == ViewMode::Grid  -----> Renders responsive card layout          |
|   ├── settings.view == ViewMode::Table -----> Renders structured tabular rows         |
|   └── settings.filter                  -----> Filter::All / Installed / Hidden        |
+---------------------------------------------------------------------------------------+
```
*Sources: [crates/ui-egui/src/views.rs:102-108](), [crates/ui-egui/src/settings.rs]() (referenced via type usage)*

---

## Primary Actions & State Machine Mapping

The action triggered by an app card or table row depends on the runtime state of the application (`AppStatus`, `JobPhase`), resolved through the `Primary` enum (`crates/ui-egui/src/views.rs:41-50]()`):

* `Primary::Install`: Initiates the core download and install command sequence.
* `Primary::Retry(String)`: Retries a partial or failed package installation step.
* `Primary::Update(String)`: Triggers a binary upgrade when an out-of-date catalog version is detected.
* `Primary::Open`: Launches an already installed local package through the native backend execution layer.
* `Primary::Download(String)`: Pulls asset packages without immediate execution context.
* `Primary::Unavailable(&'static str)`: Renders disabled or platform-incompatible markers.

---

## Details Drawer & Media Gallery

When a user selects an application row or card, `LauncherUi::details_drawer` animates a sliding overlay from the right side of the viewport (`crates/ui-egui/src/details.rs:85-156]`).

```
+---------------------------------------------------------------------------------------+
| LauncherUi::details_drawer                                                            |
|   ├── Animation & Easing: ctx.animate_bool_with_time_and_easing (cubic_out)           |
|   ├── Requesting Assets:  LauncherUi::request_pictures -> Command::FetchScreenshots   |
|   ├── Hero Header:        App icon, title, headline, version details              |
|   ├── Gallery & Lightbox: Screenshot carousel with 8:5 aspect ratio (SHOT_ASPECT)     |
|   └── Release Notes:      notes::show integration for release documentation           |
+---------------------------------------------------------------------------------------+
```
*Sources: [crates/ui-egui/src/details.rs:46-156]()*

The drawer contains:
* **Hero Header**: Displays the application icon, tagline, and quick metadata (`crates/ui-egui/src/details.rs:138]`).
* **Screenshot Gallery**: Renders 8:5 aspect-ratio (`SHOT_ASPECT = 0.625`) screenshots loaded via asynchronous protocol commands (`Command::FetchScreenshots`), supporting zoom and lightbox modes (`crates/ui-egui/src/details.rs:20-25]`, `crates/ui-egui/src/details.rs:139-141]`).
* **Paragraph Content & Features**: Structured text layout detailing app suites and functionality flags (`crates/ui-egui/src/details.rs:143-147]`).

---

## Release Notes Parser

The release notes submodule (`crates/ui-egui/src/notes.rs`) parses GitHub-generated Markdown into readable egui components without pulling in heavy Markdown parsing engines (`crates/ui-egui/src/notes.rs:1-4]`). It uses the `classify` function to categorize input lines (`crates/ui-egui/src/notes.rs:17-35]()`):

* `Line::Heading`: Parsed from header hash tokens (`##`).
* `Line::Bullet`: Parsed from list markers (`*` or `-`), extracting optional pull request references (e.g., `… in https://…/pull/12`) to render direct hyperlinks (`crates/ui-egui/src/notes.rs:25-33]`).
* `Line::Text`: Standard string content or changelog redirect targets (`crates/ui-egui/src/notes.rs:61-66]`).
* `Line::Blank`: Vertical spacing adjustments.

```
+---------------------------------------------------------------------------------------+
| notes::show                                                                           |
|   └── notes.lines() -> notes::classify(line)                                          |
|         ├── Line::Heading(h)   -----> widgets::heading(...)                           |
|         ├── Line::Bullet(...)  -----> Bullet symbol, text, and parsed pull-request link |
|         ├── Line::Text(text)   -----> Label or "Full Changelog" hyperlink             |
|         └── Line::Blank        -----> Vertical padding                                |
+---------------------------------------------------------------------------------------+
```
*Sources: [crates/ui-egui/src/notes.rs:37-73]()*

---

Sources:
- `crates/ui-egui/src/views.rs` [crates/ui-egui/src/views.rs:1-145]()
- `crates/ui-egui/src/details.rs` [crates/ui-egui/src/details.rs:1-158]()
- `crates/ui-egui/src/notes.rs` [crates/ui-egui/src/notes.rs:1-74]()

---

# Page: Widgets & Design System

# Widgets & Design System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/artcraft-launcher/src/main.rs](apps/artcraft-launcher/src/main.rs)
- [assets/fonts/Inter-Variable.ttf](assets/fonts/Inter-Variable.ttf)
- [crates/core/src/catalog.rs](crates/core/src/catalog.rs)
- [crates/ui-egui/src/i18n/tests.rs](crates/ui-egui/src/i18n/tests.rs)
- [crates/ui-egui/src/icons.rs](crates/ui-egui/src/icons.rs)
- [crates/ui-egui/src/theme.rs](crates/ui-egui/src/theme.rs)
- [crates/ui-egui/src/widgets.rs](crates/ui-egui/src/widgets.rs)
- [packaging/windows/package.ps1](packaging/windows/package.ps1)

</details>



This page details the implementation of the UI design system and reusable primitives in `artcraft-launcher-ui-egui`. It covers design tokens and appearance management (`theme.rs`), typography and asset integration, low-level layout primitives and navigation bars (`widgets.rs`), brand icons (`icons.rs`), and cross-platform window decoration configurations.

---

## 1. Design Tokens and Theme Architecture (`theme.rs`)

The launcher implements a design system mirroring `getartcraft.com`, featuring hard edges, hairline rules, and distinct appearance tokens. The `Tokens` structure holds hardcoded sRGB color values for both dark and light modes, avoiding hard-coded colors within individual widgets.

### Theme Choices and Appearance Resolution

The user can choose between system settings, explicit dark mode, or explicit light mode via `ThemeChoice` [crates/ui-egui/src/theme.rs:13-20]`. The current theme tokens are retrieved dynamically from the egui context (`Tokens::get`) [crates/ui-egui/src/theme.rs:119-121]`.

```mermaid
graph TD
  A["ThemeChoice::System"] -->|Query Context| B["egui::Context::theme"]
  C["ThemeChoice::Dark"] --> D["Tokens::DARK"]
  E["ThemeChoice::Light"] --> F["Tokens::LIGHT"]
  B -->|Dark| D
  B -->|Light| F
  D --> G["visuals(t: &Tokens)"]
  F --> G
  G --> H["egui::Visuals"]
```
*Sources: [crates/ui-egui/src/theme.rs:13-20](), [crates/ui-egui/src/theme.rs:119-121](), [crates/ui-egui/src/theme.rs:169-197]()*

### Token Definitions and Visuals
`Tokens` defines properties such as page surfaces (`bg`), sunken wells (`sunken`), body text (`ink`), stronger text (`ink_strong`), muted secondary text (`muted`), faint labels (`faint`), hairlines (`line`), and structural accents [crates/ui-egui/src/theme.rs:38-67]`. 

The `visuals()` helper populates `egui::Visuals` with zero-radius corners, custom window shadows, and precise widget styling [crates/ui-egui/src/theme.rs:169-197]`:

* **`Tokens::DARK`**: Dark background (`#121316`) with high-contrast text and custom ink alphas [crates/ui-egui/src/theme.rs:80-98]`.
* **`Tokens::LIGHT`**: Light background (`#f2f1ee`) with deep charcoal ink tokens [crates/ui-egui/src/theme.rs:100-117]`.
* **`hairline()`**: Generates a 1-pixel `Stroke` using the current appearance's line token [crates/ui-egui/src/theme.rs:123-125]`.

*Sources: [crates/ui-egui/src/theme.rs:38-67](), [crates/ui-egui/src/theme.rs:80-117](), [crates/ui-egui/src/theme.rs:123-125](), [crates/ui-egui/src/theme.rs:169-197]()*

---

## 2. Typography and Font Assets

The design system embeds variable fonts to support clean scaling across UI surfaces:
* **Display Font**: Archivo (used for bold headings and primary brand surfaces).
* **Body Font**: Inter (used for paragraphs, descriptions, and UI text elements).
* **Mono Font**: Geist Mono (used for badges, status indicators, HUD widgets, and uppercase section eyebrows) [crates/ui-egui/src/widgets.rs:1-4]`.

Font weights and letter spacing are tightly controlled via custom layout builders (e.g., `caps()` and `hud_galley()`) [crates/ui-egui/src/widgets.rs:23-32]`.

*Sources: [crates/ui-egui/src/widgets.rs:1-32](), [packaging/windows/package.ps1:118-121]() *

---

## 3. UI Primitives & Widget Library (`widgets.rs`)

The `widgets.rs` module provides specialized components matching the branding style of the Craft App Suite website. Upper-case text elements are rendered in uppercase while preserving proper accessibility strings for screen readers [crates/ui-egui/src/widgets.rs:1-5]`.

### Key Primitives

| Widget Function | Description | Return Type |
| :--- | :--- | :--- |
| `caps()` | Lays out uppercase text with custom font size, family, and letter spacing [crates/ui-egui/src/widgets.rs:23-27] | `Arc<Galley>` |
| `hud()` | Renders an 11px Geist Mono upper-case label [crates/ui-egui/src/widgets.rs:46-52] | `Response` |
| `hud_elided()` | Truncates text with an ellipsis (`…`) if it exceeds `max_width`, providing tooltips on hover [crates/ui-egui/src/widgets.rs:56-71] | `Response` |
| `eyebrow()` | Renders section eyebrows in the format `01 / Features` with distinct faint/muted tones [crates/ui-egui/src/widgets.rs:74-82] | `()` |
| `tag()` | Displays a solid chip badge with bold mono text and zero-radius corners [crates/ui-egui/src/widgets.rs:85-92] | `Response` |
| `rule()` | Draws a vertical hairline of a given height for cell separation [crates/ui-egui/src/widgets.rs:95-99] | `()` |

```mermaid
graph TD
  A["widgets::hud"] -->|Calls| B["widgets::hud_galley"]
  B -->|Calls| C["widgets::caps"]
  C -->|Layout Job| D["egui::Galley"]
  D --> E["ui.allocate_exact_size"]
  E --> F["paint_left"]
  F --> G["Response with WidgetInfo"]
```
*Sources: [crates/ui-egui/src/widgets.rs:23-99]*

### Navigation and Header Components

* **`nav_link()`**: Renders a navigation button whose background inverts on hover or when `active` [crates/ui-egui/src/widgets.rs:102-114]`.
* **`nav_icon()`**: Creates a square header cell with a left hairline rule, supporting loading states via `egui::Spinner` when `busy` is true [crates/ui-egui/src/widgets.rs:118-135]`.

*Sources: [crates/ui-egui/src/widgets.rs:102-135]*

---

## 4. Custom Title Bars & Window Edges

Because the launcher suppresses standard OS window frames on non-macOS platforms, custom window management behaviors are implemented via `widgets.rs` and `main.rs` [apps/artcraft-launcher/src/main.rs:141-146, crates/ui-egui/src/widgets.rs:137-147].

### Dragging and Resizing

* **`title_bar_drag()`**: Interacts with the header's empty space to enable window dragging and double-click maximizing/restoring [crates/ui-egui/src/widgets.rs:143-147]`.
* **`RESIZE_EDGE`**: Defines a 5-pixel boundary around window edges reserved for native resizing handles, ensuring custom title bar components do not capture resize inputs [crates/ui-egui/src/widgets.rs:137-146]`.

```mermaid
graph TD
  A["Viewport Configuration"] -->|macOS| B["with_fullsize_content_view(true)"]
  A -->|Windows / Linux| C["with_decorations(false)"]
  C --> D["widgets::title_bar_drag"]
  D --> E["Interact with click_and_drag"]
  E -->|Drag Started| F["window_stage.drag_window"]
  E -->|Double Click| G["Toggle Maximize"]
```
*Sources: [apps/artcraft-launcher/src/main.rs:141-146](), [crates/ui-egui/src/widgets.rs:137-147]()*

---

## 5. Icons & Brand Assets (`icons.rs`)

The `icons.rs` module manages embedded raster and vector graphics for the launcher UI:

* **App Icons (`icons::app`)**: Maps each Craft App identifier (e.g., `"photocraft"`, `"vectorcraft"`) to its embedded 128px PNG asset using `egui::include_image!` [crates/ui-egui/src/icons.rs:6-23]`.
* **Brand Logos (`artcraft_logo`, `artcraft_mark`)**: Supplies vector wordmarks (`artcraft-logo.svg` / `artcraft-logo-white.svg`) and the brand "A" mark [crates/ui-egui/src/icons.rs:25-33, 50-53].
* **Social Logos (`icons::social`)**: Provides white monochrome Simple Icons SVGs for social media integrations (X, YouTube, TikTok, Instagram, LinkedIn) [crates/ui-egui/src/icons.rs:39-48]`.

*Sources: [crates/ui-egui/src/icons.rs:6-53]*

---

# Page: Dialogs & Settings UI

# Dialogs & Settings UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/artcraft-launcher/src/settings_file.rs](apps/artcraft-launcher/src/settings_file.rs)
- [crates/ui-egui/src/dialogs.rs](crates/ui-egui/src/dialogs.rs)
- [crates/ui-egui/src/settings.rs](crates/ui-egui/src/settings.rs)

</details>



This page documents the implementation of modal dialogs and alert popups within `crates/ui-egui/src/dialogs.rs`, the user preference data structures defined in `crates/ui-egui/src/settings.rs`, and the persistent storage mechanism using RON files implemented in `apps/artcraft-launcher/src/settings_file.rs`.

---

## 1. Modal Dialog Architecture (`dialogs.rs`)

Modal dialogs and popups are managed via the `LauncherUi::dialogs` method, which evaluates the active `Dialog` state enum on every UI frame [crates/ui-egui/src/dialogs.rs:13-34](). 

Dialogs utilize `egui::Modal` configured with custom frame styling derived from theme tokens (`Tokens`) [crates/ui-egui/src/dialogs.rs:22-23](). 

### Key Dialog Variants
* **`Dialog::Notes(id)`**: Fetches and renders release notes for a specified application identifier, falling back to a notice if release notes were rate-limited by GitHub [crates/ui-egui/src/dialogs.rs:26,87-109]().
* **`Dialog::ConfirmUninstall(id)`**: Prompts the user to confirm the removal of an application suite component.
* **`Dialog::Settings`**: Renders the complete settings and preference configuration interface [crates/ui-egui/src/settings.rs:84-117]().
* **`Dialog::LauncherUpdate(r)`**: Displays update availability details for the ArtCraft launcher itself, supporting self-update command dispatch [crates/ui-egui/src/dialogs.rs:29,111-134]().
* **`Feed Alerts`**: Evaluates unacknowledged notices from the release feed and presents them via `LauncherUi::alert_popup` [crates/ui-egui/src/dialogs.rs:37-67]().

```mermaid
graph TD
    LauncherUi[LauncherUi] -->|dialogs()| CheckState{dialog Some?}
    CheckState -->|Yes| Modal[egui::Modal]
    CheckState -->|No| AlertPopup[alert_popup]
    Modal -->|Dialog::Notes| NotesFn[notes_dialog]
    Modal -->|Dialog::ConfirmUninstall| UninstallFn[uninstall_dialog]
    Modal -->|Dialog::Settings| SettingsFn[settings_dialog]
    Modal -->|Dialog::LauncherUpdate| UpdateFn[launcher_update_dialog]
```
*Sources: [crates/ui-egui/src/dialogs.rs:13-34]()*, [crates/ui-egui/src/dialogs.rs:37-67]()

---

## 2. Preference Model & Configuration (`settings.rs`)

User preferences and UI state parameters are modeled in `crates/ui-egui/src/settings.rs` through the `Settings` struct and associated enums [crates/ui-egui/src/settings.rs:11-117]().

### Configuration Enums
* **`ViewMode`**: Controls catalog layout rendering (`Grid` or `Table`) [crates/ui-egui/src/settings.rs:11-16]().
* **`Filter`**: Determines visible application subsets (`All`, `Installed`, `Updates`, `NotInstalled`, `Hidden`) [crates/ui-egui/src/settings.rs:18-27]().
* **`SortKey`**: Specifies ordering criteria (`Suite`, `Name`, `Status`, `Installed`, `Latest`, `Released`) [crates/ui-egui/src/settings.rs:29-43]().
* **`CheckEvery`**: Governs background update polling frequency, resolving to polling intervals via `CheckEvery::seconds` [crates/ui-egui/src/settings.rs:53-82]().

### Platform Environment Detection
The module detects containerization and packaging wrappers on Linux to supply intelligent default package installation preferences (`default_preferred_kinds`) [crates/ui-egui/src/settings.rs:138-167]():
* `is_flatpak_sandbox`: Inspects `FLATPAK_ID` environment variable or existence of `/.flatpak-info` [crates/ui-egui/src/settings.rs:138-146]().
* `is_appimage`: Inspects the `APPIMAGE` environment variable [crates/ui-egui/src/settings.rs:148-156]().

```mermaid
graph TD
    SettingsStruct[Settings] --> View[ViewMode]
    SettingsStruct --> Filter[Filter]
    SettingsStruct --> Sort[SortKey]
    SettingsStruct --> Check[CheckEvery]
    SettingsStruct --> PreferredKinds[Vec<PackageKind>]
    DefaultRules[default_preferred_kinds] -->|is_flatpak_sandbox| Flatpak[PackageKind::Flatpak]
    DefaultRules -->|is_appimage| AppImage[PackageKind::AppImage]
```
*Sources: [crates/ui-egui/src/settings.rs:11-117](), [crates/ui-egui/src/settings.rs:138-167]()*

---

## 3. Persistence and Round-Tripping (`settings_file.rs`)

Because the launcher can operate in a background tray-only mode without an open window (particularly on Wayland environments), preferences and eframe window states are managed directly via `apps/artcraft-launcher/src/settings_file.rs` [apps/artcraft-launcher/src/settings_file.rs:1-7]().

### RonFile Serialization
The persistence layer wraps settings inside `app.ron` using the `ron` serialization crate [apps/artcraft-launcher/src/settings_file.rs:36](). 

* **`RonFile`**: Implements `eframe::Storage`, storing key-value pairs of serialized RON data [apps/artcraft-launcher/src/settings_file.rs:28-71]().
* **Atomic Write Operations**: `RonFile::write` serializes data to a temporary file (`.ron.tmp`) in the parent directory before replacing the target file via `std::fs::rename`, preventing partial write corruption [apps/artcraft-launcher/src/settings_file.rs:46-54]().

```mermaid
graph TD
    Launcher[ArtCraft Launcher] -->|load/save| RonFile[RonFile]
    RonFile -->|implements| Storage[eframe::Storage]
    RonFile -->|writes temp file| TmpFile[app.ron.tmp]
    TmpFile -->|atomic rename| TargetFile[app.ron]
```
*Sources: [apps/artcraft-launcher/src/settings_file.rs:1-71]()*

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/cjk_font.rs](crates/ui-egui/src/cjk_font.rs)
- [crates/ui-egui/src/i18n/catalog.rs](crates/ui-egui/src/i18n/catalog.rs)
- [crates/ui-egui/src/i18n/lang.rs](crates/ui-egui/src/i18n/lang.rs)
- [crates/ui-egui/src/i18n/mod.rs](crates/ui-egui/src/i18n/mod.rs)
- [crates/ui-egui/tests/chinese.rs](crates/ui-egui/tests/chinese.rs)
- [crates/ui-egui/tests/polish.rs](crates/ui-egui/tests/polish.rs)

</details>



## Purpose and Scope
This page provides a high-level overview of the internationalization (i18n) and localization architecture implemented in `artcraft-launcher-ui-egui`. The localization engine handles run-time string lookups, pluralization rules, system locale detection, and desktop CJK system font resolution without inflating the binary size with bundled Asian typography [crates/ui-egui/src/i18n/mod.rs:1-28](), [crates/ui-egui/src/cjk_font.rs:1-4]().

For detailed technical specifications, implementation internals, and contributor guides, refer to the child pages:
- [i18n Engine: Catalogs, Plurals, Detection](#4.5.1)
- [Translation Catalogs & CJK Fonts](#4.5.2)

---

## Localization Strategy & Architecture

The application codebase uses inline English strings as default fallback keys for user interface elements [crates/ui-egui/src/i18n/mod.rs:1-3](). At render time, these keys are intercepted by translation macros (`tl!`, `tn!`, `trn!`, `tr_id!`) and resolved against memory-mapped translation catalogs (`*.tsv`) corresponding to the active UI language [crates/ui-egui/src/i18n/mod.rs:18-28](), [crates/ui-egui/src/i18n/lang.rs:23-46]().

```mermaid
graph TD
    sub5["User Interface Code"] -->|Calls macro| sub6["tl! / tr_id / trn macros"]
    sub6 -->|Queries current language| sub7["translate::current()"]
    sub7 -->|Looks up key in| sub8["Catalog struct"]
    sub8 -->|Parses via| sub9["Catalog::parse()"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 1: Natural language query flow mapping UI translation macros to internal registry structures [crates/ui-egui/src/i18n/mod.rs:18-39](), [crates/ui-egui/src/i18n/catalog.rs:101-147]().*

Sources: [crates/ui-egui/src/i18n/mod.rs:1-39](), [crates/ui-egui/src/i18n/catalog.rs:101-147]()

---

## i18n Engine, Catalogs, and Plurals

Language definitions, writing scripts, and plural index evaluation functions are managed centrally inside the language registry [crates/ui-egui/src/i18n/lang.rs:8-46](). The registry maps BCP 47 locale codes (such as `en`, `ru`, `zh-CN`, `de`) to static TSV string slices via `include_str!` [crates/ui-egui/src/i18n/lang.rs:23-216](). 

For deep technical details on TSV parsing semantics, command-id contexts (`@id`), plural form categorization (such as East Slavic or Polish rules), and background system locale detection, see [i18n Engine: Catalogs, Plurals, Detection](#4.5.1).

Sources: [crates/ui-egui/src/i18n/lang.rs:1-216](), [crates/ui-egui/src/i18n/catalog.rs:1-153]()

---

## Translation Catalogs and CJK Font Resolution

Adding a new language involves creating a corresponding `.tsv` file and registering the metadata in `LANGUAGES` [crates/ui-egui/src/i18n/mod.rs:4-16](). For languages requiring complex writing systems (Simplified Chinese and Japanese), the engine avoids bundling multi-megabyte font files by querying host system font paths dynamically [crates/ui-egui/src/cjk_font.rs:1-4]().

```mermaid
graph TD
    sub10["LangInfo struct with Script::Chinese"] -->|Requests font load| sub11["cjk_font::load()"]
    sub11 -->|Iterates paths in| sub12["chinese_candidates()"]
    sub12 -->|Reads candidate file| sub13["cjk_font::read()"]
    sub13 -->|Locates face index| sub14["cjk_font::face_index()"]
    sub14 -->|Applies baseline tweak| sub15["FontTweak struct"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 2: Script-to-system-font resolution pipeline bridging language script requirements to operating system typography assets [crates/ui-egui/src/i18n/lang.rs:8-33](), [crates/ui-egui/src/cjk_font.rs:62-85]().*

For detailed instructions on structuring translation rows, adding languages, troubleshooting fallback states, and configuring CJK font metrics, see [Translation Catalogs & CJK Fonts](#4.5.2).

Sources: [crates/ui-egui/src/i18n/mod.rs:4-16](), [crates/ui-egui/src/i18n/lang.rs:8-33](), [crates/ui-egui/src/cjk_font.rs:1-156]()

---

# Page: i18n Engine: Catalogs, Plurals, Detection

# i18n Engine: Catalogs, Plurals, Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/cjk_font.rs](crates/ui-egui/src/cjk_font.rs)
- [crates/ui-egui/src/i18n/catalog.rs](crates/ui-egui/src/i18n/catalog.rs)
- [crates/ui-egui/src/i18n/detect.rs](crates/ui-egui/src/i18n/detect.rs)
- [crates/ui-egui/src/i18n/lang.rs](crates/ui-egui/src/i18n/lang.rs)
- [crates/ui-egui/src/i18n/mod.rs](crates/ui-egui/src/i18n/mod.rs)
- [crates/ui-egui/src/i18n/translate.rs](crates/ui-egui/src/i18n/translate.rs)
- [crates/ui-egui/tests/chinese.rs](crates/ui-egui/tests/chinese.rs)
- [crates/ui-egui/tests/polish.rs](crates/ui-egui/tests/polish.rs)

</details>



This section documents the internationalization (i18n) engine of the ArtCraft Launcher UI (`artcraft-launcher-ui-egui`), covering the language registry, TSV-based translation catalogs, pluralization rules, macro interfaces (`tl!`, `tn`, `trn`), and system locale detection pipelines.

Sources: `[crates/ui-egui/src/i18n/mod.rs:1-39]()`, `[crates/ui-egui/src/i18n/lang.rs:1-46]()`.

---

## 1. Language Registry and `Lang` Mapping

The UI language is managed via a static registry defined in `LANGUAGES`, containing entries for supported languages (`en`, `ru`, `zh-CN`, `de`, `fr`, `pt-BR`, `es`, `cs`, `pl`, `hu`, `ja`). Each language is described by the `LangInfo` structure which dictates its BCP 47 code, native/English names, associated CJK script type, bundled TSV catalog source, and plural evaluation function.

```rust
pub struct LangInfo {
    pub code: &'static str,
    pub name: &'static str,
    pub english_name: &'static str,
    pub script: Option<Script>,
    pub source: &'static str,
    pub plural: fn(u64) -> usize,
    pub plural_forms: usize,
    pub complete_menus: bool,
    catalog: OnceLock<Catalog>,
}
```
Sources: `[crates/ui-egui/src/i18n/lang.rs:23-46]()`, `[crates/ui-egui/src/i18n/lang.rs:97-216]()`.

### Supported Languages Table

| Code | Native Name | English Name | Script | Plural Rule | Forms | Complete Menus |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `en` | English | English | None | `plural_one_other` | 2 | `false` (fallback) |
| `ru` | Русский | Russian | None | `plural_east_slavic` | 3 | `true` |
| `zh-CN` | 简体中文 | Simplified Chinese | `Script::Chinese` | `plural_none` | 1 | `true` |
| `de` | Deutsch | German | None | `plural_one_other` | 2 | `true` |
| `fr` | Français | French | None | `plural_zero_one` | 2 | `true` |
| `pt-BR` | Português (Brasil) | Portuguese (Brazil) | None | `plural_one_other` | 2 | `true` |
| `es` | Español | Spanish | None | `plural_one_other` | 2 | `true` |
| `cs` | Čeština | Czech | None | `plural_czech` | 3 | `true` |
| `pl` | Polski | Polish | None | `plural_polish` | 3 | `true` |
| `hu` | Magyar | Hungarian | None | `plural_one_other` | 2 | `true` |
| `ja` | 日本語 | Japanese | `Script::Japanese` | `plural_none` | 1 | `true` |

Sources: `[crates/ui-egui/src/i18n/lang.rs:97-216]()`.

---

## 2. TSV Catalog Parsing and Contexts

Translation catalogs are stored as Tab-Separated Value (TSV) files (`*.tsv`) embedded via `include_str!`. At runtime, `Catalog::parse` reads these files line by line, unescaping control sequences (`\t`, `\n`, `\\`) and categorizing entries based on their context field.

```
context <TAB> source <TAB> translation
```

### Context Types

1. **Plain UI Strings (`""`):** Empty context represents default UI strings looked up by `t` or `tr`.
2. **Command IDs (`@id`):** Strings keyed by command identifiers, accessed via `tr_id` / `t_id` for menu items.
3. **Plurals (`@plural`):** Plural forms separated by `|`, keyed by the English `one|other` string.
4. **Messages (`@msg`):** Status or error messages, including templates with `{placeholders}` processed by `message` / `msg`.
5. **Contextual (`context`):** Arbitrary context strings used to disambiguate identical English words with different meanings via `tr_ctx`.

```rust
pub struct Catalog {
    plain: HashMap<String, String>,
    contextual: HashMap<String, HashMap<String, String>>,
    by_id: HashMap<String, String>,
    plural: HashMap<String, Vec<String>>,
    messages: HashMap<String, String>,
    templates: Vec<Template>,
}
```
Sources: `[crates/ui-egui/src/i18n/catalog.rs:1-45]`, `[crates/ui-egui/src/i18n/catalog.rs:101-147]()`.

### Template Matching for Messages
For `@msg` rows containing placeholders (e.g., `Couldn't open {name}: {e}`), `Template::new` splits the string into literal segments and placeholder names. During lookup, messages without exact matches are evaluated against sorted templates based on specificity (`Template::specificity`) to extract dynamic arguments and re-apply them to the translated template string.

Sources: `[crates/ui-egui/src/i18n/catalog.rs:38-99]()`.

---

## 3. Pluralization Rules and Macros

Different languages classify numeric noun inflections via dedicated plural rules (`fn(u64) -> usize`):

* **`plural_one_other`** (English, German, Spanish, Hungarian): `0` for `n == 1`, `1` for everything else.
* **`plural_zero_one`** (French): `0` for `n <= 1`, `1` for `n > 1`.
* **`plural_none`** (Chinese, Japanese): Always returns `0` (nouns do not inflect for number).
* **`plural_east_slavic`** (Russian, Ukrainian): Evaluates modulo operations (`1` vs `2..=4` vs `many`).
* **`plural_czech`** (Czech): `1` is `0`, `2..=4` is `1`, others `2`.
* **`plural_polish`** (Polish): Special rules handling numbers ending in digits `2..=4` while excluding `12..=14`.

### Plural Lookup Function (`trn` / `tn`)
```rust
pub fn trn(lang: Lang, n: u64, one: &str, other: &str) -> String {
    let idx = (lang.0.plural)(n);
    let english = if n == 1 { one } else { other };
    let text = lang.catalog().plural(&format!("{one}|{other}"), idx).unwrap_or(english);
    fmt(text, &[("n", &n.to_string())])
}
```
Sources: `[crates/ui-egui/src/i18n/lang.rs:48-94]`, `[crates/ui-egui/src/i18n/translate.rs:63-73]()`.

---

## 4. System Locale Detection

Locale resolution checks options sequentially to determine the active `Lang`:

1. **Environment Override:** Checks `ARTCRAFT_LAUNCHER_LOCALE` via `std::env::var`.
2. **OS Locales:** Queries preferred UI locales using the `sys_locale` crate (`LANGUAGE`/`LC_*`/`LANG` on Unix/BSD, preferred language arrays on macOS/Windows).
3. **Web Shell Inputs:** On WebAssembly, browser languages are passed explicitly through `set_system_locales(&["zh-CN"])` mapping to `navigator.languages`.
4. **Fallback:** Defaults to `Lang::EN`.

```rust
fn detect_system_lang() -> Lang {
    if let Some(l) = std::env::var("ARTCRAFT_LAUNCHER_LOCALE").ok().and_then(|v| first_supported(v.split(':'))) {
        return l;
    }
    let locales: Vec<String> = sys_locale::get_locales().collect();
    first_supported(locales.iter().map(String::as_str)).unwrap_or(Lang::EN)
}
```
Sources: `[crates/ui-egui/src/i18n/detect.rs:53-64]()`.

To prevent startup stutter, `detect_system_lang_in_background` spawns a background thread (`locale-probe`) to calculate the system language ahead of the first UI frame.

Sources: `[crates/ui-egui/src/i18n/detect.rs:11-21]()`.

---

## 5. Architecture and Data Flow

### Diagram 1: Translation Lookup and Plural Resolution Space
This diagram maps natural language strings and counts to internal code entities in the `artcraft-launcher-ui-egui` crate.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["English UI String"] -->|Lookup| B["Translated Text / Catalog Entry"]
        C["Count (u64) & Plural Forms"] -->|Evaluate Rule| D["Localized Plural Index"]
    end

    subgraph "Code Entity Space"
        B -.->|Calls| E["crates/ui-egui/src/i18n/translate.rs::tr()"]
        E -.->|Accesses| F["crates/ui-egui/src/i18n/lang.rs::LangInfo"]
        F -.->|Parses TSV| G["crates/ui-egui/src/i18n/catalog.rs::Catalog"]
        
        D -.->|Calls| H["crates/ui-egui/src/i18n/translate.rs::trn()"]
        H -.->|Evaluates| I["crates/ui-egui/src/i18n/lang.rs::plural_east_slavic()"]
        H -.->|Substitutes| J["crates/ui-egui/src/i18n/translate.rs::fmt()"]
    end
```
Sources: `[crates/ui-egui/src/i18n/translate.rs:32-73]`, `[crates/ui-egui/src/i18n/catalog.rs:101-152]`, `[crates/ui-egui/src/i18n/lang.rs:23-94]()`.

### Diagram 2: Locale Detection Pipeline
This diagram traces how host environment signals map to internal detection functions.

```mermaid
graph TD
    subgraph "Environment Space"
        K["ARTCRAFT_LAUNCHER_LOCALE Env Var"] --> L["sys_locale OS Probe"]
        M["Browser navigator.languages"] --> N["Web Shell Host Integration"]
    end

    subgraph "Code Entity Space"
        L -.-> O["crates/ui-egui/src/i18n/detect.rs::detect_system_lang()"]
        N -.-> P["crates/ui-egui/src/i18n/detect.rs::set_system_locales()"]
        O -.-> Q["crates/ui-egui/src/i18n/detect.rs::first_supported()"]
        P -.-> Q
        Q -.-> R["crates/ui-egui/src/i18n/detect.rs::system_lang()"]
        R -.-> S["std::sync::OnceLock<Lang> SYSTEM"]
    end
```
Sources: `[crates/ui-egui/src/i18n/detect.rs:8-70]()`.

---

# Page: Translation Catalogs & CJK Fonts

# Translation Catalogs & CJK Fonts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/i18n/cs.tsv](crates/ui-egui/src/i18n/cs.tsv)
- [crates/ui-egui/src/i18n/de.tsv](crates/ui-egui/src/i18n/de.tsv)
- [crates/ui-egui/src/i18n/es.tsv](crates/ui-egui/src/i18n/es.tsv)
- [crates/ui-egui/src/i18n/fr.tsv](crates/ui-egui/src/i18n/fr.tsv)
- [crates/ui-egui/src/i18n/hu.tsv](crates/ui-egui/src/i18n/hu.tsv)
- [crates/ui-egui/src/i18n/ja.tsv](crates/ui-egui/src/i18n/ja.tsv)
- [crates/ui-egui/src/i18n/pl.tsv](crates/ui-egui/src/i18n/pl.tsv)
- [crates/ui-egui/src/i18n/pt-BR.tsv](crates/ui-egui/src/i18n/pt-BR.tsv)
- [crates/ui-egui/src/i18n/ru.tsv](crates/ui-egui/src/i18n/ru.tsv)
- [crates/ui-egui/src/i18n/zh-CN.tsv](crates/ui-egui/src/i18n/zh-CN.tsv)

</details>



This section details the structure, file layout, and processing of per-language Tab-Separated Value (TSV) translation catalogs within `artcraft-launcher-ui-egui`, alongside the cross-platform system font resolution strategy for Chinese, Japanese, and Korean (CJK) scripts. It covers how localized strings are organized, how new languages are introduced to the workspace, and how system typography fallbacks guarantee complete visual coverage without embedding oversized font assets.

---

## 1. Per-Language TSV File Structure

ArtCraft Launcher manages internationalization strings through plain-text TSV files stored in the localization directory. Each file represents a target locale (e.g., `ru.tsv`, `zh-CN.tsv`, `ja.tsv`, `fr.tsv`) and follows a strict three-column or directive-based format: `context<TAB>source<TAB>translation`.

- **Empty Context (`""`)**: Represents standard user-interface literal strings resolved via macros like `tl!` or runtime helper functions `t` `[crates/ui-egui/src/i18n/ru.tsv:1-3]()`.
- **Command IDs (`@id`)**: Maps localized text directly to command identifiers (`tr_id`), allowing UI elements to query translations via stable identifiers rather than raw English text strings `[crates/ui-egui/src/i18n/ru.tsv:1-4](), [crates/ui-egui/src/i18n/zh-CN.tsv:181-191]()`.
- **Plural Rules (`@plural`)**: Defines grammatical pluralization variations (e.g., English `one|other` versus Slavic or East Asian rules) `[crates/ui-egui/src/i18n/ru.tsv:1-5](), [crates/ui-egui/src/i18n/zh-CN.tsv:178-180]()`.
- **Message Templates (`@msg`)**: Handles status and error formatting templates (`message`, `msg`) containing dynamic placeholders like `{version}`, `{n}`, `{done}`, and `{total}` `[crates/ui-egui/src/i18n/ru.tsv:1-6]()`.

Product names (such as "ArtCraft Launcher", "Craft App Suite"), third-party brand names ("GitHub", "Discord"), individual application IDs (`photocraft`, `vectorcraft`), and keyboard shortcut cap names (`Shift`, `Alt`, `Ctrl`, `Cmd`, `Esc`) are intentionally left untranslated or mapped explicitly per locale guidelines `[crates/ui-egui/src/i18n/ru.tsv:13-19](), [crates/ui-egui/src/i18n/zh-CN.tsv:3-6]()`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User Locale (zh-CN, ru, fr)"]
        B["TSV Catalog Files"]
    end

    subgraph "CodeEntitySpace"
        C["i18n Engine Parser"]
        D["HashMap<String, String> Lookup"]
        E["Macro Expansion (tl! / tn)"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
```

Sources: `[crates/ui-egui/src/i18n/ru.tsv:1-20](), [crates/ui-egui/src/i18n/zh-CN.tsv:1-7]()`

---

## 2. Adding and Integrating a New Language

Adding a new localized language to ArtCraft Launcher involves creating a structured TSV catalog and registering it within the UI crate initialization pipeline. 

1. **Create the Catalog File**: Add a new ISO-compliant TSV file under the localization directory (e.g., `crates/ui-egui/src/i18n/<locale-code>.tsv`).
2. **Define Metadata & Headers**: Insert comment headers outlining the locale name, plural forms, and clean-room translation rules.
3. **Populate Translations**: Provide translations for standard strings, contextual tags, and `@id` bindings, ensuring all formatting placeholders (e.g., `{name}`, `{v}`, `{ago}`) are preserved verbatim.
4. **Register in Rust Code**: Expose and include the new `.tsv` asset via the workspace's static asset compilation hooks so the runtime locale switcher recognizes the language code.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant TSV as "NewLocaleTSV"
    participant Engine as "i18nEngine"
    participant UI as "egui UI Layer"

    Dev->>TSV: "Create <locale>.tsv with context/source/translation"
    TSV->>Engine: "Include file contents via compile-time macro"
    Engine->>Engine: "Parse tab-separated lines & validate placeholders"
    UI->>Engine: "Request localized string for current Lang enum"
    Engine-->>UI: "Return translated string or fallback to English"
```

Sources: `[crates/ui-egui/src/i18n/ru.tsv:1-20](), [crates/ui-egui/src/i18n/zh-CN.tsv:1-7](), [crates/ui-egui/src/i18n/pt-BR.tsv:1-8]()`

---

## 3. CJK System Font Resolution

Non-Latin rendering for East Asian languages (Simplified/Traditional Chinese, Japanese, and Korean) requires native font fallback mapping. Because embedding complete CJK font files would excessively inflate binary sizes across WASM and desktop builds, ArtCraft Launcher resolves system-installed CJK typography dynamically.

- **System Font Detection**: The UI checks available platform fonts to locate standard typefaces such as `PingFang`, `Microsoft YaHei`, `Noto Sans CJK`, or `Meiryo` `[crates/ui-egui/src/i18n/zh-CN.tsv:3-6](), [crates/ui-egui/src/i18n/ja.tsv:21-23]()`.
- **Graceful Degradation**: If a system lacks native CJK font coverage (common on minimal Linux headless environments or specific container images), the launcher safely falls back to standard English rendering for the affected elements rather than rendering unresolvable glyph blocks (tofu) `[crates/ui-egui/src/i18n/ja.tsv:21-23]()`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["East Asian Locale (zh-CN, ja, ko)"]
    end

    subgraph "CodeEntitySpace"
        B["egui Context FontDefinitions"]
        C["Platform System Font Query"]
        D["CJK Fallback Priority List"]
        E["Galley Text Layout & Rendering"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
```

Sources: `[crates/ui-egui/src/i18n/zh-CN.tsv:3-6](), [crates/ui-egui/src/i18n/ja.tsv:21-23]()`

---

## 4. Font Coverage Guarantees

To maintain high visual fidelity across all supported platforms (Windows, macOS, Linux, and WebAssembly), the UI font system enforces strict coverage rules:

- **Latin & Symbol Baseline**: Essential UI icons, ASCII symbols, and numeric characters are bound to embedded high-performance vector fonts.
- **Dynamic Glyphs**: Complex scripts rely on system font chaining to inherit operating system rendering optimizations, subpixel antialiasing, and native font hinting.
- **Placeholder Safety**: Translation parsers validate that runtime string interpolation parameters (e.g., `{count}`, `{version}`) match expected template tokens to prevent formatting panics during rendering.

Sources: `[crates/ui-egui/src/i18n/ru.tsv:15-20](), [crates/ui-egui/src/i18n/zh-CN.tsv:1-7]()`

---

# Page: Applications (Shells)

# Applications (Shells)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/artcraft-launcher-web/Cargo.toml](apps/artcraft-launcher-web/Cargo.toml)
- [apps/artcraft-launcher-web/src/web.rs](apps/artcraft-launcher-web/src/web.rs)
- [apps/artcraft-launcher/Cargo.toml](apps/artcraft-launcher/Cargo.toml)
- [apps/artcraft-launcher/src/main.rs](apps/artcraft-launcher/src/main.rs)
- [apps/artcraft-launcher/src/motion.rs](apps/artcraft-launcher/src/motion.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/motion.rs](crates/ui-egui/src/motion.rs)
- [crates/ui-egui/src/theme.rs](crates/ui-egui/src/theme.rs)

</details>



## Purpose and Scope

The applications tier of the ArtCraft Launcher codebase provides the native and browser host environments that wrap and drive the platform-agnostic user interface defined in `artcraft-launcher-ui-egui`. Because the core business logic (`artcraft-launcher-core`) and UI rendering components are decoupled from specific platform runtimes, the launcher is deployed across two distinct target shells: a desktop shell (`artcraft-launcher`) built on `eframe` and native window management APIs [apps/artcraft-launcher/src/main.rs:36-130](), and a WebAssembly shell (`artcraft-launcher-web`) that compiles to the browser via `wasm-bindgen` [apps/artcraft-launcher-web/src/web.rs:68-97]().

This page serves as a high-level parent overview of these two shell implementations. For exhaustive low-level implementation details, refer to the child pages:
- [Desktop Shell: Window & Tray Lifecycle](#5.1)
- [Web (WASM) Shell](#5.2)

---

## Shell Architecture and Code Entities

The following diagram illustrates how the workspace shells interface with the shared UI library and runtime backends, mapping high-level concepts to code symbols.

```mermaid
graph TD
    sub0["Natural Language Space"] --- sub1["Code Entity Space"]
    
    style sub0 fill:none,stroke:none
    style sub1 fill:none,stroke:none

    DesktopShell[""Desktop Shell (Native Application)""] --> MainRs[""apps/artcraft-launcher/src/main.rs: main() & native_options()""]
    MainRs --> SingleInst[""artcraft-launcher-native::single_instance::claim()""]
    MainRs --> EframeRun[""eframe::run_native()""]
    
    WebShell[""Web Browser Shell (WASM)""] --> WebRs[""apps/artcraft-launcher-web/src/web.rs: start() & detect_language()""]
    WebRs --> WebRunner[""eframe::WebRunner""]

    MainRs --> SharedUi[""artcraft-launcher-ui-egui: LauncherUi & Host""]
    WebRs --> SharedUi
    
    SharedUi --> CoreLayer[""artcraft-launcher-core: Backend Protocol & Catalog""]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: High-level mapping of shell applications to core codebase entities.*

Sources: `apps/artcraft-launcher/src/main.rs:36-156`, `apps/artcraft-launcher-web/src/web.rs:19-97`

---

## 5.1 Desktop Shell: Window & Tray Lifecycle

The desktop application (`artcraft-launcher`) manages full desktop integration, single-instance claims across processes [apps/artcraft-launcher/src/main.rs:50-53](), system tray integration, window visibility states, system theme detection [apps/artcraft-launcher/src/main.rs:87-91](), and hardware-accelerated rendering options via `eframe` and `wgpu` [apps/artcraft-launcher/src/main.rs:106-114](). It coordinates graceful shutdown procedures and supports running entirely hidden in the system tray when invoked at user login [apps/artcraft-launcher/src/main.rs:95-99]().

For detailed information regarding window options, cross-platform single-instance locks, tray event loops, virtual desktop (Space) tracking on macOS, system theme monitoring on Linux, and logging integration, see [Desktop Shell: Window & Tray Lifecycle](#5.1).

Sources: `apps/artcraft-launcher/src/main.rs:36-130`

---

## 5.2 Web (WASM) Shell

The web application (`artcraft-launcher-web`) adapts the launcher UI to run inside standard web browsers via WebAssembly [apps/artcraft-launcher-web/src/web.rs:68-97](). It implements the `Host` trait through `WebHost` to query browser-level capabilities such as user motion preferences (`prefers-reduced-motion`) [apps/artcraft-launcher-web/src/web.rs:100-106](), parses URL search parameters like `?lang` for locale overrides [apps/artcraft-launcher-web/src/web.rs:31-42](), and bridges browser fetch APIs for asset and catalog inspection.

For detailed instructions on building with Trunk, initializing `wasm-bindgen`, interacting with the HTML DOM container, and managing browser-specific asynchronous command execution, see [Web (WASM) Shell](#5.2).

Sources: `apps/artcraft-launcher-web/src/web.rs:19-106`

---

# Page: Desktop Shell: Window & Tray Lifecycle

# Desktop Shell: Window & Tray Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/artcraft-launcher/src/logging.rs](apps/artcraft-launcher/src/logging.rs)
- [apps/artcraft-launcher/src/main.rs](apps/artcraft-launcher/src/main.rs)
- [apps/artcraft-launcher/src/spaces.rs](apps/artcraft-launcher/src/spaces.rs)
- [apps/artcraft-launcher/src/system_theme.rs](apps/artcraft-launcher/src/system_theme.rs)
- [apps/artcraft-launcher/src/tray.rs](apps/artcraft-launcher/src/tray.rs)
- [crates/native/src/paths.rs](crates/native/src/paths.rs)
- [crates/ui-egui/src/theme.rs](crates/ui-egui/src/theme.rs)
- [packaging/linux/flatpak/ai.storyteller.artcraft-launcher.bundle.yml](packaging/linux/flatpak/ai.storyteller.artcraft-launcher.bundle.yml)
- [packaging/linux/flatpak/ai.storyteller.artcraft-launcher.yml](packaging/linux/flatpak/ai.storyteller.artcraft-launcher.yml)

</details>



This leaf page documents the desktop shell implementation for the ArtCraft Launcher (`apps/artcraft-launcher/`). It covers main application startup, single-instance enforcement, window creation via `eframe` and `wgpu`, tray icon lifecycle, closing behavior (minimizing/closing to the system tray vs quitting), macOS spaces integration, Linux system theme monitoring via D-Bus portals, and robust file logging with automatic rotation.

---

## 1. Startup Sequence & Single Instance Enforcement

The application entry point is defined in `main()`, which initializes logging, parses command-line arguments (such as `--version` and `--hidden`), and claims a single-instance lock to ensure multiple launcher processes do not conflict over local data caches and installation state [apps/artcraft-launcher/src/main.rs:36-53]().

```mermaid
graph TD
    Start["main()"] --> LogInit["logging::install()"]
    LogInit --> PanicHook["logging::install_panic_hook()"]
    PanicHook --> LangDetect["detect_system_lang_in_background()"]
    LangDetect --> ArgCheck{"Args contain --version?"}
    ArgCheck -- Yes --> PrintVersion["Print version & Exit SUCCESS"]
    ArgCheck -- No --> ClaimInstance["single_instance::claim(wake)"]
    ClaimInstance -- Secondary --> ExitSec["Exit SUCCESS (Secondary)"]
    ClaimInstance -- Primary --> AttachLogs["Attach log file via Paths::new()"]

    style Start fill:none,stroke:#000,stroke-width:2px
    style ClaimInstance fill:none,stroke:#000,stroke-width:2px
```

Sources: [apps/artcraft-launcher/src/main.rs:36-53](), [apps/artcraft-launcher/src/logging.rs:171-176]()

---

## 2. Window Viewport, Dimensions, and WGPU Options

When launching the graphical user interface, `native_options` configures the `egui` viewport, app ID (`ai.storyteller.artcraft-launcher`), default and minimum inner sizes, and platform-specific window decorations [apps/artcraft-launcher/src/main.rs:132-156]().

- **macOS**: Configured with full-size content view, hidden native title bar, and hidden title to allow a custom drawn header/title bar while preserving native window controls [apps/artcraft-launcher/src/main.rs:142-143]().
- **Linux/Windows**: Window decorations are disabled (`with_decorations(false)`) to use the custom application frame [apps/artcraft-launcher/src/main.rs:145]().
- **Icons**: On macOS, an empty `egui::IconData::default()` is passed to prevent overriding the native `.icns` bundle icon in the Dock with a raw bitmap [apps/artcraft-launcher/src/main.rs:150-151](). On other platforms, the high-resolution PNG icon is loaded from assets [apps/artcraft-launcher/src/main.rs:133-134]().

Sources: [apps/artcraft-launcher/src/main.rs:132-156]()

---

## 3. Tray Integration & Menu Loop

The `Tray` struct manages the system menu bar / tray icon, supporting background notifications, localized labels, tooltips, and click actions [apps/artcraft-launcher/src/tray.rs:18-27]().

```mermaid
graph TD
    TrayInit["Tray::new()"] --> BuildMenu["Build Menu (Show, Check, URLs, Quit)"]
    BuildMenu --> BuildIcon["TrayIconBuilder::new().build()"]
    BuildIcon --> SetHandlers["MenuEvent & TrayIconEvent Handlers"]
    SetHandlers --> ChannelTx["Channel Sender (TrayAction)"]
    ChannelTx --> MainLoop["Launcher::wait_in_tray() / UI Pass"]

    style TrayInit fill:none,stroke:#000,stroke-width:2px
    style MainLoop fill:none,stroke:#000,stroke-width:2px
```

Left-clicking the tray icon toggles the launcher window visibility, while menu items trigger explicit states such as checking for updates, showing the window, opening external community links (Website, GitHub, Discord), or quitting the application [apps/artcraft-launcher/src/tray.rs:81-105]() [apps/artcraft-launcher/src/tray.rs:117-119]().

Sources: [apps/artcraft-launcher/src/tray.rs:18-144]()

---

## 4. Lifecycle: Closing to Tray vs Quitting

The launcher implements a persistent background lifecycle where closing the main window hides it to the system tray rather than terminating the process, unless a explicit quit action is requested [apps/artcraft-launcher/src/main.rs:102-130]().

```mermaid
graph TD
    WindowOpen["eframe::run_native()"] --> WindowClose["Window Close Requested"]
    WindowClose --> CheckTray{"launcher.closed_to_tray set?"}
    CheckTray -- Yes --> EnterWait["launcher.wait_in_tray(&woken)"]
    EnterWait --> TrayActionReceive{"TrayAction received?"}
    TrayActionReceive -- Show/Toggle --> ReopenWindow["Set window = true, loop"]
    TrayActionReceive -- Quit --> ExitApp["Exit SUCCESS"]
    CheckTray -- No --> ExitApp

    style WindowOpen fill:none,stroke:#000,stroke-width:2px
    style EnterWait fill:none,stroke:#000,stroke-width:2px
```

Sources: [apps/artcraft-launcher/src/main.rs:102-130]()

---

## 5. System Theme Watcher (Linux D-Bus Portal)

On Linux environments (especially Wayland compositors where `winit` cannot reliably query native window decoration themes), a background monitor connects to the FreeDesktop Appearance Portal over D-Bus to track system-wide light/dark preference changes [apps/artcraft-launcher/src/system_theme.rs:1-88]().

- **Proxy Setup**: Binds to `org.freedesktop.portal.Desktop` and subscribes to `SettingChanged` signals for `org.freedesktop.appearance` / `color-scheme` [apps/artcraft-launcher/src/system_theme.rs:74-78]().
- **State Synchronization**: Reads initial preferences via `ReadOne` / `Read`, updates an atomic state variable, and invokes the wake callback to trigger an immediate UI repaint [apps/artcraft-launcher/src/system_theme.rs:21-28]() [apps/artcraft-launcher/src/system_theme.rs:79-80]().

Sources: [apps/artcraft-launcher/src/system_theme.rs:1-88]()

---

## 6. macOS Spaces Integration

On macOS, window behavior across multiple virtual desktops (Spaces) is configured via `spaces::follow_current_desktop` [apps/artcraft-launcher/src/spaces.rs:1-22](). 

When enabled, it alters the `NSWindowCollectionBehavior` to include `MoveToActiveSpace`, ensuring the launcher window follows the user to the active desktop when invoked from the menu bar rather than forcefully switching back to a remote desktop [apps/artcraft-launcher/src/spaces.rs:14-22]().

Sources: [apps/artcraft-launcher/src/spaces.rs:1-22]()

---

## 7. Logging, Rotation, and Panic Handling

The logging system guarantees that all diagnostic records and panic reports are persisted even when launched without a controlling terminal (e.g., from desktop shortcuts or login items) [apps/artcraft-launcher/src/logging.rs:1-16]().

- **Rotation**: On startup, existing log files are rotated (`artcraft-launcher.log` → `artcraft-launcher.1.log` → `artcraft-launcher.2.log`) up to `KEEP = 2` backup files [apps/artcraft-launcher/src/logging.rs:24-25]() [apps/artcraft-launcher/src/logging.rs:39-50]().
- **Buffered Sink**: Records logged before the file path is fully resolved are held in an in-memory pending buffer (`MAX_PENDING = 512`) and flushed once the file sink is attached [apps/artcraft-launcher/src/logging.rs:28-29]() [apps/artcraft-launcher/src/logging.rs:81-92]().
- **Size Caps**: Log files are capped at `MAX_FILE_BYTES = 16 * 1024 * 1024` (16 MB) to prevent disk exhaustion from runaway warning loops [apps/artcraft-launcher/src/logging.rs:26-27]() [apps/artcraft-launcher/src/logging.rs:107-113]().

Sources: [apps/artcraft-launcher/src/logging.rs:1-176]()

---

# Page: Web (WASM) Shell

# Web (WASM) Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/artcraft-launcher-web/Cargo.toml](apps/artcraft-launcher-web/Cargo.toml)
- [apps/artcraft-launcher-web/index.html](apps/artcraft-launcher-web/index.html)
- [apps/artcraft-launcher-web/src/web.rs](apps/artcraft-launcher-web/src/web.rs)
- [apps/artcraft-launcher/Cargo.toml](apps/artcraft-launcher/Cargo.toml)
- [apps/artcraft-launcher/src/motion.rs](apps/artcraft-launcher/src/motion.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/motion.rs](crates/ui-egui/src/motion.rs)

</details>



## Purpose and Scope

This page documents the `artcraft-launcher-web` crate [apps/artcraft-launcher-web/Cargo.toml:1-16](), which compiles the ArtCraft Launcher UI to WebAssembly (`wasm32-unknown-unknown`). It details the browser host implementation using `wasm-bindgen` and `eframe` [apps/artcraft-launcher-web/src/web.rs:68-97](), the Trunk build pipeline and HTML shell structure [apps/artcraft-launcher-web/index.html:1-22](), URL-based language parameter parsing (`?lang`) [apps/artcraft-launcher-web/src/web.rs:30-42](), and system-level accessibility integration such as `prefers-reduced-motion` [apps/artcraft-launcher-web/src/web.rs:99-106]().

---

## 1. Crate Architecture and Build Configuration

The `artcraft-launcher-web` crate relies on `eframe` configured with `wgpu` (supporting WebGPU and WebGL2 fallbacks), `wasm-bindgen`, `wasm-bindgen-futures`, `js-sys`, and `web-sys` [apps/artcraft-launcher-web/Cargo.toml:23-29](). It interfaces with `artcraft-launcher-core` and `artcraft-launcher-ui-egui` to render the exact same application suite catalog as the desktop build inside a browser canvas [apps/artcraft-launcher-web/Cargo.toml:17-19]().

```mermaid
graph TD
    sub:Trunk["Trunk Build Tool"] -->|reads| html["index.html"]
    sub:HTML["index.html"] -->|data-trunk| cargo["cargo build --target wasm32-unknown-unknown"]
    cargo -->|compiles| crate["artcraft-launcher-web"]
    crate -->|uses| core["artcraft-launcher-core"]
    crate -->|uses| ui["artcraft-launcher-ui-egui"]
    crate -->|hosts via| eframe["eframe::WebRunner"]
    eframe -->|draws to| canvas["HTMLCanvasElement #launcher_canvas"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Build topology mapping Trunk configuration to WASM runtime targets.*

Sources: [apps/artcraft-launcher-web/Cargo.toml:1-29](), [apps/artcraft-launcher-web/index.html:1-22]()

---

## 2. HTML Shell and Trunk Integration

The web application is packaged using Trunk via the `index.html` entry point [apps/artcraft-launcher-web/index.html:1-22](). Trunk parses the `<link data-trunk rel="rust" ... />` directive to compile the crate using the `wasm-release` profile with `wasm-opt -z` optimization [apps/artcraft-launcher-web/index.html:7]().

The HTML template sets up an absolute-positioned canvas (`#launcher_canvas`) and a loading overlay (`#launcher_loading`) that displays a localized status string while the WASM module initializes [apps/artcraft-launcher-web/index.html:9-21]().

Sources: [apps/artcraft-launcher-web/index.html:1-22]()

---

## 3. Browser Initialization and Language Detection

When the WASM module loads, `web::start()` is invoked [apps/artcraft-launcher-web/src/web.rs:68-97](). Before initializing `eframe`, `detect_language()` runs to resolve the active UI locale [apps/artcraft-launcher-web/src/web.rs:19-67](). 

Language detection prioritizes the `?lang=xx` query parameter in the browser's address bar, falling back to `navigator.languages` and `navigator.language` [apps/artcraft-launcher-web/src/web.rs:30-54](). It then synchronizes the HTML root element's `lang` attribute and updates the `#launcher_loading` text content [apps/artcraft-launcher-web/src/web.rs:57-66]().

```mermaid
graph TD
    start["web::start()"] --> lang["detect_language()"]
    lang -->|parses URL| query["window.location.href() (?lang=xx)"]
    lang -->|queries browser| nav["navigator.languages & language"]
    query & nav -->|registers locales| i18n["i18n::set_system_locales()"]
    i18n -->|updates DOM| dom["document.getElementById('launcher_loading')"]
    dom -->|spawns| runner["eframe::WebRunner::start()"]
    runner -->|attaches to| canvas["HtmlCanvasElement #launcher_canvas"]

    classDef default stroke:#000,fill:none;
```
*Figure 2: Initialization sequence bridging `web::start()` and browser locale hooks.*

Sources: [apps/artcraft-launcher-web/src/web.rs:19-97]()

---

## 4. Browser Host Implementation and Reduced Motion

The browser shell implements the `Host` trait via `WebHost` [apps/artcraft-launcher-web/src/web.rs:99-106](). It queries the browser's native accessibility settings via `window.matchMedia("(prefers-reduced-motion: reduce)")` [apps/artcraft-launcher-web/src/web.rs:103-105]().

```rust
struct WebHost;

impl Host for WebHost {
    fn reduce_motion(&self) -> bool {
        web_sys::window().and_then(|w| w.match_media("(prefers-reduced-motion: reduce)").ok().flatten()).is_some_and(|query| query.matches())
    }
}
```

This boolean is polled by `LauncherUi` to disable UI transition animations and snap scroll behaviors instantly, matching user preferences set at the operating system or browser level [crates/ui-egui/src/motion.rs:1-19]().

Sources: [apps/artcraft-launcher-web/src/web.rs:99-106](), [crates/ui-egui/src/motion.rs:1-19]()

---

## 5. Web Backend and Asynchronous Data Flow

The `WebBackend` struct implements the `Backend` trait for browser environments [apps/artcraft-launcher-web/src/web.rs:130-176](). Unlike the native backend which performs local process execution and file system IO, `WebBackend` is specialized for browsing release metadata, downloading assets for the visitor's detected platform, and fetching application screenshots via asynchronous fetch requests (`wasm_bindgen_futures::spawn_local`) [apps/artcraft-launcher-web/src/web.rs:130-176]().

Sources: [apps/artcraft-launcher-web/src/web.rs:130-176]()

---

# Page: Packaging, Release & CI

# Packaging, Release & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/freebsd.yml](.github/workflows/freebsd.yml)
- [.github/workflows/packaging-lint.yml](.github/workflows/packaging-lint.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows-arm64.yml](.github/workflows/windows-arm64.yml)
- [Cargo.toml](Cargo.toml)
- [crates/core/src/platform.rs](crates/core/src/platform.rs)
- [packaging/linux/package.sh](packaging/linux/package.sh)

</details>



## Purpose and Scope
This page provides an overview of the distribution pipelines, packaging scripts, continuous integration (CI) and release workflows, and brand assets for the `craft-launcher` codebase. The project manages cross-platform packaging for Linux, macOS, Windows, and FreeBSD, alongside web builds and asset generation.

Because this is a PARENT page, deep technical dives into individual build scripts or workflow definitions are delegated to its child pages:
- **Platform Packaging Scripts** ([#6.1]()): Details Linux packaging (`tar`, `deb`, `rpm`, `AppImage`, `flatpak` via `nfpm` and `appimagetool`), macOS DMG signing, notarization, and verification, Windows WiX MSI installers, FreeBSD builds, web bundles, and icon generation.
- **CI & Release Workflows** ([#6.2]()): Details GitHub Actions workflows (`ci.yml`, `release.yml`, `windows-arm64`, `freebsd`, `packaging-lint`), and custom `xtask` commands (`ci`, `version`, `ico`).
- **Assets, Branding & Attribution** ([#6.3]()): Details `assets/` app icons, social marks, fonts, licenses, documentation branding, screenshots, and attribution (`NOTICE`/`ATTRIBUTION`).

---

## Workspace Packaging Layout
The root `Cargo.toml` file configures the workspace members, which include the `xtask` workspace member for automation tasks [Cargo.toml:1-3](). Packaging scripts and metadata files are organized primarily under the `packaging/` directory.

```mermaid
graph TD
    Root["root Cargo.toml"] --> Xtask["xtask crate"]
    Root --> Core["crates/core"]
    Root --> Native["crates/native"]
    Root --> Ui["crates/ui-egui"]
    Root --> Apps["apps/"]
    Xtask --> Packaging["packaging/"]
    Packaging --> Linux["linux/ (nfpm.yaml, AppRun, package.sh)"]
    Packaging --> Windows["windows/ (WiX MSI)"]
    Packaging --> FreeBsd["freebsd/"]
    Packaging --> Macos["macos/"]

    subgraph "Code Entity Space"
        Core
        Native
        Ui
        Xtask
    end
    subgraph "Distribution Space"
        Packaging
        Linux
        Windows
        FreeBsd
        Macos
    end
```
*Diagram 1: Workspace architecture bridging Rust crates in `crates/` to distribution pipelines in `packaging/`.*

Sources: [Cargo.toml:1-3]()

---

## Distribution Pipelines & Automation Architecture
The release process is triggered via GitHub Actions (`release.yml`) or workflow dispatch [.github/workflows/release.yml:1-12](). It delegates heavy lifting to shared workflows from `storytold/craft-common-actions` [.github/workflows/release.yml:23-23]() while utilizing local scripts located in `packaging/`.

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions (release.yml)"
    participant X as "cargo xtask"
    participant Script as "packaging/<os>/package.sh"
    participant Artifacts as "Dist Directory"

    GH->>X: "Trigger release / build tasks"
    X->>Script: "Invoke OS-specific packagers"
    Script->>Script: "Build release binaries via cargo"
    Script->>Script: "Generate installers (AppImage, MSI, DMG, etc.)"
    Script->>Artifacts: "Publish compiled bundles (.tar.gz, .deb, .rpm, .msi)"
```
*Diagram 2: Control flow from GitHub Actions dispatch down to platform packaging scripts.*

Sources: [.github/workflows/release.yml:1-42](), [packaging/linux/package.sh:1-64]()

---

## Platform Packaging & Supported Formats
The core platform package types and asset name parsing are defined in `crates/core/src/platform.rs`. The launcher supports multiple operating systems and architectures via `Os`, `Arch`, and `PackageKind` enums [crates/core/src/platform.rs:13-66]().

- **Linux**: Supports `AppImage`, `Debian (.deb)`, `RPM (.rpm)`, and `Tarball (.tar.gz)` formats via `packaging/linux/package.sh` [packaging/linux/package.sh:1-10](). Integrates with `nfpm` and `appimagetool` [packaging/linux/package.sh:11-12]().
- **Windows**: Supports MSI installers and portable ZIP bundles.
- **macOS**: Supports DMG packages with code signing and notarization.
- **FreeBSD**: Supports tarball (`.tar.gz`) FHS-style distributions.

For details on individual package generation routines, see [Platform Packaging Scripts](#6.1).

Sources: [crates/core/src/platform.rs:13-175](), [packaging/linux/package.sh:1-165]()

---

## CI & Release Workflows
Continuous integration is split across several GitHub Actions files:
- `ci.yml`: Standard workspace checks, tests, and formatting.
- `release.yml`: Automated cross-platform building and publishing [.github/workflows/release.yml:1-42]().
- `packaging-lint.yml`: Quick static validation for shell scripts, GitHub Actions syntax, and Linux desktop/AppStream metadata [.github/workflows/packaging-lint.yml:1-11]().
- `windows-arm64.yml` & `freebsd.yml`: Periodic validation jobs ensuring platform support does not regress [.github/workflows/windows-arm64.yml:1-17](), [.github/workflows/freebsd.yml:1-18]().

For details on CI pipeline configurations and `xtask` commands, see [CI & Release Workflows](#6.2).

Sources: [.github/workflows/release.yml:1-42](), [.github/workflows/packaging-lint.yml:1-23](), [.github/workflows/windows-arm64.yml:1-34](), [.github/workflows/freebsd.yml:1-29]()

---

## Assets, Branding & Attribution
Branding guidelines, screenshots, and visual identities reside under `assets/` and `docs/brand`. This includes app icons (`assets/app-icon/`), font licenses, and attribution texts (`NOTICE`/`ATTRIBUTION`).

For details on design tokens, icons, and legal notices, see [Assets, Branding & Attribution](#6.3).

Sources: [.github/workflows/packaging-lint.yml:8-10]()

---

# Page: Platform Packaging Scripts

# Platform Packaging Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [assets/app-icon/README.md](assets/app-icon/README.md)
- [crates/core/src/platform.rs](crates/core/src/platform.rs)
- [packaging/icons.sh](packaging/icons.sh)
- [packaging/linux/ai.storyteller.artcraft-launcher.metainfo.xml.in](packaging/linux/ai.storyteller.artcraft-launcher.metainfo.xml.in)
- [packaging/linux/nfpm.yaml](packaging/linux/nfpm.yaml)
- [packaging/linux/package.sh](packaging/linux/package.sh)
- [packaging/macos/dmg/generate.py](packaging/macos/dmg/generate.py)
- [packaging/macos/package.sh](packaging/macos/package.sh)
- [packaging/macos/verify.sh](packaging/macos/verify.sh)
- [packaging/windows/artcraft-launcher.en-us.wxl](packaging/windows/artcraft-launcher.en-us.wxl)
- [packaging/windows/artcraft-launcher.wxs](packaging/windows/artcraft-launcher.wxs)

</details>



## Purpose and Scope
This page details the platform packaging scripts, build pipelines, installation bundle generators, and icon pipelines used by Craft Launcher. The packaging architecture transforms compiled Rust binaries across targets (Linux, macOS, Windows, FreeBSD, and Web) into production-grade distribution artifacts, including AppImages, DEB/RPM packages, signed/notarized macOS DMGs, Windows WiX MSIs, FreeBSD tarballs, and automated cross-platform asset icon generation.

Sources: `Cargo.toml:1-47` [Cargo.toml:1-46](), `packaging/linux/package.sh:1-166` [packaging/linux/package.sh:1-165](), `packaging/macos/package.sh:1-176` [packaging/macos/package.sh:1-175]().

---

## 1. Linux Packaging Pipeline (`tar.gz`, `deb`, `rpm`, `AppImage`, `Flatpak`)

The Linux packaging pipeline is orchestrated by `packaging/linux/package.sh`, which compiles the binary (supporting cross-compilation like `riscv64` via `CROSS_TARGET` and `CROSS_ARCH`), stages a Filesystem Hierarchy Standard (FHS) tree under `$CARGO_TARGET_DIR/linux-package/root`, and dispatches the staging directory to format-specific packaging tools [packaging/linux/package.sh:2-109]().

```mermaid
graph TD
    A["Cargo Build Step"] -->|cargo build --release| B["FHS Root Staging Stage /usr/bin/ & /usr/share/"]
    B -->|packaging/linux/package.sh| C["Tarball Target (.tar.gz)"]
    B -->|packaging/linux/nfpm.yaml| D["DEB & RPM via nfpm"]
    B -->|packaging/linux/AppRun| E["AppImage via appimagetool"]
    E -->|zsyncmake| F["Delta Update .zsync"]

    subgraph "Code Entity Space"
    B[/"packaging/linux/package.sh"/]
    D[/"packaging/linux/nfpm.yaml"/]
    E[/"packaging/linux/package.sh"/]
    end
```
Sources: `packaging/linux/package.sh:1-146` [packaging/linux/package.sh:1-146](), `packaging/linux/nfpm.yaml:1-78` [packaging/linux/nfpm.yaml:1-77]().

### FHS Staging and Metadata Validation
The staging layout places the compiled binary at `/usr/bin/artcraft-launcher`, strips symbols using `${CROSS_COMPILE:-}strip`, copies the `.desktop` file to `/usr/share/applications/`, and populates AppStream metadata via `ai.storyteller.artcraft-launcher.metainfo.xml.in` [packaging/linux/package.sh:70-87](), [packaging/linux/ai.storyteller.artcraft-launcher.metainfo.xml.in:1-57](). Optional validation steps invoke `desktop-file-validate` and `appstreamcli validate` [packaging/linux/package.sh:82-87]().

### DEB and RPM Packaging via `nfpm`
DEB and RPM formats are generated using `nfpm` configured through `packaging/linux/nfpm.yaml` [packaging/linux/package.sh:100-109](), [packaging/linux/nfpm.yaml:1-77](). 
* **Dependencies & Overrides**: Because GUI windowing systems (X11/Wayland, `libxkbcommon`, Vulkan/EGL) are loaded dynamically via `dlopen`, they do not appear as ELF `NEEDED` entries [packaging/linux/nfpm.yaml:26-31](). Explicit package dependencies and soname provides are declared in `nfpm.yaml` for both `deb` and `rpm` overrides [packaging/linux/nfpm.yaml:32-65]().
* **Version Schema**: `version_schema: semver` ensures pre-releases (e.g., `0.2.0-rc.1`) transform into DEB-compatible tilde versions (`0.2.0~rc.1`) [packaging/linux/nfpm.yaml:10-12]().

Sources: `packaging/linux/package.sh:70-109` [packaging/linux/package.sh:70-109](), `packaging/linux/nfpm.yaml:1-78` [packaging/linux/nfpm.yaml:1-77]().

### AppImage and Delta Updates (`.zsync`)
The AppImage build packs the FHS root into an `AppDir`, injects a custom `AppRun` script to handle Wayland compositor icon mapping (`app_id`), and invokes `appimagetool` [packaging/linux/package.sh:112-146](). 
* **Update Information**: Delta updates are supported by embedding an `UPDATE_INFO` string pointing to GitHub releases (`gh-releases-zsync|...`) and generating a companion `.zsync` file via `zsyncmake` [packaging/linux/package.sh:5,142-146]().

Sources: `packaging/linux/package.sh:1-166` [packaging/linux/package.sh:1-165]().

---

## 2. macOS DMG Packaging, Signing, Notarization & Verification

The macOS pipeline compiles universal binaries (or single architecture slices), builds an `.app` bundle, signs it with the hardened runtime, notarizes it with Apple, and wraps it in a drag-to-Applications DMG [packaging/macos/package.sh:1-175]().

```mermaid
graph TD
    A["cargo build --release"] -->|lipo -create| B["Universal Executable Binary"]
    B -->|packaging/macos/package.sh| C["ArtCraft Launcher.app Bundle"]
    C -->|codesign --options runtime| D["Hardened Runtime Code Sign"]
    D -->|xcrun notarytool| E["Apple Notarization Service"]
    E -->|xcrun stapler staple| F["Ticket Stapled Bundle"]
    F -->|hdiutil create| G["Final DMG Artifact"]
    G -->|packaging/macos/verify.sh| H["Strict Gatekeeper & spctl Validation"]

    subgraph "Code Entity Space"
    C[/"packaging/macos/package.sh"/]
    D[/"packaging/macos/package.sh"/]
    G[/"packaging/macos/package.sh"/]
    H[/"packaging/macos/verify.sh"/]
    end
```
Sources: `packaging/macos/package.sh:1-176` [packaging/macos/package.sh:1-175](), `packaging/macos/verify.sh:1-161` [packaging/macos/verify.sh:1-160]().

### Inside-Out Code Signing & Hardened Runtime
`packaging/macos/package.sh` cleans extended attributes (`xattr -cr`), signs nested code inside-out using entitlements (`packaging/macos/entitlements.plist`), and ensures the secure timestamp flag (`--timestamp`) is passed for valid Developer ID identities [packaging/macos/package.sh:116-124]().

### Notarization & Stapling
When `APPLE_ID`, `APPLE_PASSWORD`, and `APPLE_TEAM_ID` are present, the `.app` bundle is zipped, submitted via `xcrun notarytool submit`, and upon acceptance, stapled with `xcrun stapler staple` [packaging/macos/package.sh:83-98,126-130]().

### DMG Window Layout Generation
`packaging/macos/dmg/generate.py` programmatically generates `background.tiff` (multi-resolution 1x/2x sRGB indexed PNGs packed via Pillow) and `dmg-layout.DS_Store` (setting window dimensions, background alias, icon coordinates for `ArtCraft Launcher.app` and `Applications`) without requiring an active macOS host [packaging/macos/dmg/generate.py:1-158]().

Sources: `packaging/macos/package.sh:1-176` [packaging/macos/package.sh:1-175](), `packaging/macos/verify.sh:1-161` [packaging/macos/verify.sh:1-160](), `packaging/macos/dmg/generate.py:1-159` [packaging/macos/dmg/generate.py:1-158]().

---

## 3. Windows WiX MSI Packaging

Windows distribution relies on a WiX Toolset v5 MSI configuration (`packaging/windows/artcraft-launcher.wxs`) paired with localization strings (`packaging/windows/artcraft-launcher.en-us.wxl`) [packaging/windows/artcraft-launcher.wxs:1-179](), [packaging/windows/artcraft-launcher.en-us.wxl:1-18]().

* **Per-User Installation**: The MSI package is configured with `Scope="perUser"`, installing into `%LOCALAPPDATA%\Programs\ArtCraft Launcher` to allow unprivileged background updates without triggering UAC prompts [packaging/windows/artcraft-launcher.wxs:11,34,51-55]().
* **AppUserModelID & Shortcuts**: Shortcuts created in the Start Menu and Desktop carry the AppUserModelID `ai.storyteller.artcraft-launcher`, which is required by Windows to group taskbar windows and dispatch native toast notifications [packaging/windows/artcraft-launcher.wxs:12-14]().
* **Registry Persistence**: Previous installation paths and desktop shortcut choices are queried and stored under `HKCU\Software\Learning Machines LLC\ArtCraft Launcher`, ensuring subsequent background updates (invoked via `/passive`) respect user preferences and retain target installation directories [packaging/windows/artcraft-launcher.wxs:61-78]().

Sources: `packaging/windows/artcraft-launcher.wxs:1-180` [packaging/windows/artcraft-launcher.wxs:1-179](), `packaging/windows/artcraft-launcher.en-us.wxl:1-18` [packaging/windows/artcraft-launcher.en-us.wxl:1-18]().

---

## 4. Icon Generation & Brand Assets

App icons, tray markers, and platform-specific containers are generated via `packaging/icons.sh` [packaging/icons.sh:1-66](). 

* **Source Art**: The root vector mark (`docs/brand/artcraft-mark.svg`) is rendered via `resvg` [packaging/icons.sh:17-33]().
* **Platform Icon Packs**:
  * **Linux**: Populated across standard resolutions (`16x16` through `512x512`) into `assets/app-icon/hicolor/` [packaging/icons.sh:37-43]().
  * **Windows**: Individual PNG sizes are packed into a multi-resolution `.ico` via `cargo xtask ico` [packaging/icons.sh:46-52]().
  * **macOS**: High-resolution renders with modified viewbox paddings for Apple's grid are packed into `.icns` via `cargo xtask icns` [packaging/icons.sh:25-30,54-60]().
  * **System Tray**: Generates the black template icon (`artcraft-mark-black-44.png`) for macOS menu bars and blue icons for Linux/Windows/BSD [packaging/icons.sh:62-65]().

Sources: `packaging/icons.sh:1-66](), `assets/app-icon/README.md:1-30` [assets/app-icon/README.md:1-29]().

---

## 5. FreeBSD and Web Bundles

* **FreeBSD**: Packaged as an FHS-compliant tarball (`PackageKind::TarGz`) housing binaries under `bin/` and shares under `share/`, corresponding to `Platform::default_kinds()` on `Os::FreeBsd` [crates/core/src/platform.rs:162]().
* **Web Bundles**: Built using the `wasm-release` cargo profile defined in `Cargo.toml`, optimizing for binary size (`opt-level = "s"`, fat LTO, and stripped debug info) to target WebAssembly runtimes via `artcraft-launcher-web` [Cargo.toml:42-46]().

Sources: `Cargo.toml:1-47` [Cargo.toml:1-46](), `crates/core/src/platform.rs:1-201` [crates/core/src/platform.rs:1-201]().

---

# Page: CI & Release Workflows

# CI & Release Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/freebsd.yml](.github/workflows/freebsd.yml)
- [.github/workflows/packaging-lint.yml](.github/workflows/packaging-lint.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows-arm64.yml](.github/workflows/windows-arm64.yml)
- [crates/core/src/feed.rs](crates/core/src/feed.rs)
- [crates/native/Cargo.toml](crates/native/Cargo.toml)
- [docs/screenshots/artcraft-launcher-grid.png](docs/screenshots/artcraft-launcher-grid.png)
- [docs/screenshots/artcraft-launcher-table.png](docs/screenshots/artcraft-launcher-table.png)
- [xtask/src/icns.rs](xtask/src/icns.rs)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



This page details the continuous integration (CI) pipelines, release automation workflows, platform-specific packaging verifications, and workspace tooling tasks defined in the codebase. It covers the GitHub Actions workflow definitions in `.github/workflows/` and the Rust-based task runner in `xtask/`.

---

## 1. Continuous Integration Workflows

The primary CI pipeline is defined in `.github/workflows/ci.yml` and triggers on pushes to `main`, pull requests, and manual dispatches [`/.github/workflows/ci.yml:1-8`]. Concurrency controls ensure that pushes to pull requests cancel older runs, while `main` runs execute to completion [`/.github/workflows/ci.yml:15-18`].

### 1.1 Matrix Testing and WASM Checks
The `test` job runs across a matrix of `os: [ubuntu-latest, windows-latest]` [`/.github/workflows/ci.yml:21-28`]. On Linux runners, system dependencies for `egui`, `winit`, and rendering are installed via `apt-get` [`/.github/workflows/ci.yml:34-40`]. The job executes formatting checks (`cargo fmt`), strict linting (`cargo clippy`), and workspace testing (`cargo test`) [`/.github/workflows/ci.yml:47-55`].

The `wasm` job runs on `ubuntu-latest`, targeting `wasm32-unknown-unknown` for `artcraft-launcher-core` and `artcraft-launcher-web` via `cargo xtask wasm` [`/.github/workflows/ci.yml:57-74`]. It also packages the web application using `packaging/web/package.sh` [`/.github/workflows/ci.yml:81-82`].

```mermaid
graph TD
    A["GitHub Actions Push/PR"] --> B["ci.yml test job"]
    A --> C["ci.yml wasm job"]
    B --> D["cargo fmt --all"]
    B --> E["cargo clippy --workspace"]
    B --> F["cargo test --workspace"]
    C --> G["cargo xtask wasm"]
    C --> H["cargo clippy wasm32"]
    C --> I["packaging/web/package.sh"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
```
*Diagram 1: CI execution flow bridging workflow triggers to `cargo` and `xtask` verification steps.*

Sources: `/.github/workflows/ci.yml:1-82`, `/.github/workflows/packaging-lint.yml:1-24`

---

## 2. Release & Specialized Platform Pipelines

Release operations and platform-specific validations are offloaded to dedicated workflows that interface with organization-level shared actions (`storytold/craft-common-actions`).

### 2.1 Release Pipeline (`release.yml`)
The release workflow triggers on pushes to the `release` branch or via `workflow_dispatch` with an optional version override [`/.github/workflows/release.yml:3-11`]. It delegates core release construction to `storytold/craft-common-actions/.github/workflows/release.yml@main`, providing app metadata and secrets required for macOS code signing and notarization (`APPLE_CERTIFICATE`, `APPLE_ID`, `APPLE_TEAM_ID`, etc.) and Windows Authenticode signing (`WINDOWS_CERTIFICATE`, Azure Key Vault credentials) [`/.github/workflows/release.yml:21-42`].

### 2.2 Windows ARM64 and FreeBSD Validation
* **Windows ARM64 (`windows-arm64.yml`):** Runs nightly on `main` and on pull requests affecting Windows packaging [`/.github/workflows/windows-arm64.yml:6-18`]. It packages the ARM64 release and executes per-user MSI installation and uninstallation tests on a Windows 11 ARM64 runner [`/.github/workflows/windows-arm64.yml:1-35`].
* **FreeBSD (`freebsd.yml`):** Runs nightly to compile the workspace inside a FreeBSD VM on Linux, executing `packaging/freebsd/package.sh` to guarantee that tarball structures and packaging scripts remain functional [`/.github/workflows/freebsd.yml:1-29`].

```mermaid
graph TD
    J["release.yml Push/Dispatch"] --> K["storytold/craft-common-actions release.yml"]
    L["windows-arm64.yml Schedule/PR"] --> M["Windows ARM64 Runner MSI Test"]
    N["freebsd.yml Schedule/PR"] --> O["FreeBSD VM Workspace Build"]

    style J fill:#none,stroke:#333,stroke-width:2px
    style K fill:#none,stroke:#333,stroke-width:2px
    style L fill:#none,stroke:#333,stroke-width:2px
    style M fill:#none,stroke:#333,stroke-width:2px
    style N fill:#none,stroke:#333,stroke-width:2px
    style O fill:#none,stroke:#333,stroke-width:2px
```
*Diagram 2: Release and specialized workflow dispatch pathways mapping workflow configurations to target environments.*

Sources: `/.github/workflows/release.yml:1-43`, `/.github/workflows/windows-arm64.yml:1-35`, `/.github/workflows/freebsd.yml:1-29`

---

## 3. Workspace Task Automation Engine (`xtask`)

Workspace tooling is implemented as a pure Rust crate located in `xtask/`, invoked via `cargo xtask <command>` [`/xtask/src/main.rs:1-3`]. The binary denies unsafe or partial code patterns via `#![deny(clippy::unwrap_used, clippy::expect_used, clippy::panic, ...)]` [`/xtask/src/main.rs:4`].

### 3.1 Key Tasks and Implementation
The entry point `main()` parses arguments and dispatches to specific command handlers [`/xtask/src/main.rs:35-50`]:
* `ci`: Sequentially runs formatting, clippy, workspace tests, and WASM checks via `cmd_ci()` [`/xtask/src/main.rs:39, 98-124`].
* `wasm`: Validates `WASM_PACKAGES` (`artcraft-launcher-core`, `artcraft-launcher-web`) against `wasm32-unknown-unknown` via `cmd_wasm()` [`/xtask/src/main.rs:33, 40, 84-96`].
* `version`: Inspects or updates workspace version strings across `Cargo.toml` and `Cargo.lock` (`version::run`) [`/xtask/src/main.rs:41`].
* `ico` / `icns`: Packs square PNG icons into Windows `.ico` or macOS `.icns` bundle formats (`ico::run`, `icns::run`) [`/xtask/src/main.rs:22-25, 42-43`].

```rust
// Conceptual command routing in xtask/src/main.rs
let result = match args.first().map(String::as_str) {
    Some("ci") => cmd_ci(),
    Some("wasm") => cmd_wasm(),
    Some("version") => version::run(&root(), &rest),
    Some("ico") => ico::run(&rest),
    Some("icns") => icns::run(&rest),
    Some("local") => local::run(&rest),
    // ...
};
```

Sources: `/xtask/src/main.rs:1-124`, `/xtask/src/icns.rs:1-64`

---

# Page: Assets, Branding & Attribution

# Assets, Branding & Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ATTRIBUTION.md](ATTRIBUTION.md)
- [NOTICE](NOTICE)
- [assets/app-icon/artcraft-launcher-1024.png](assets/app-icon/artcraft-launcher-1024.png)
- [assets/app-icon/artcraft-launcher.icns](assets/app-icon/artcraft-launcher.icns)
- [assets/app-icon/artcraft-launcher.ico](assets/app-icon/artcraft-launcher.ico)
- [assets/app-icon/artcraft-launcher.svg](assets/app-icon/artcraft-launcher.svg)
- [assets/app-icon/hicolor/128x128/apps/ai.storyteller.artcraft-launcher.png](assets/app-icon/hicolor/128x128/apps/ai.storyteller.artcraft-launcher.png)
- [assets/app-icon/hicolor/16x16/apps/ai.storyteller.artcraft-launcher.png](assets/app-icon/hicolor/16x16/apps/ai.storyteller.artcraft-launcher.png)
- [assets/app-icon/hicolor/24x24/apps/ai.storyteller.artcraft-launcher.png](assets/app-icon/hicolor/24x24/apps/ai.storyteller.artcraft-launcher.png)
- [assets/social/README.md](assets/social/README.md)
- [assets/social/instagram.svg](assets/social/instagram.svg)
- [assets/social/linkedin.svg](assets/social/linkedin.svg)
- [assets/social/tiktok.svg](assets/social/tiktok.svg)
- [assets/social/x.svg](assets/social/x.svg)
- [assets/social/youtube.svg](assets/social/youtube.svg)
- [crates/core/src/details.rs](crates/core/src/details.rs)
- [docs/brand/artcraft-mark-64.png](docs/brand/artcraft-mark-64.png)

</details>



This section details the organization, licensing, build pipelines, and runtime management of non-code assets, brand elements, typography, social marks, and legal attributions within the Craft Launcher codebase.

---

## 1. App Icons & Branding Assets (`assets/app-icon/` & `docs/brand/`)

The visual identity of ArtCraft Launcher centers around the ArtCraft "A" mark. All branding assets are divided into open-source code/infrastructure and proprietary trademarked assets.

The application icon source resides as a vector graphic at `docs/brand/artcraft-mark.svg`, which is rendered across multiple platforms and resolutions (such as `.ico` for Windows, `.icns` for macOS, and multi-resolution PNGs in `assets/app-icon/`) via packaging scripts like `packaging/icons.sh` [ATTRIBUTION.md:13-13](). 

### Trademark Restrictions
Files located within `docs/brand/` and `assets/app-icon/` represent the proprietary trademarks of the ArtCraft Team [NOTICE:6-11](). Unlike the application's source code—which is licensed under MIT OR Apache-2.0—the brand assets are **not** open-source [NOTICE:6-11](). Forks or modified distributions of the launcher must remove or replace these brand elements [NOTICE:11-11]().

```mermaid
graph TD
    A["docs/brand/artcraft-mark.svg"] -->|Rendered by packaging/icons.sh| B["assets/app-icon/hicolor/"]
    A -->|Converted| C["assets/app-icon/artcraft-launcher.ico"]
    A -->|Converted| D["assets/app-icon/artcraft-launcher.icns"]
    B --> E["Launcher Runtime Window & Tray"]
    C --> E
    D --> E

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: Asset generation pipeline for launcher application icons.*

**Sources:**
- `ATTRIBUTION.md:1-13`
- `NOTICE:1-12`

---

## 2. Typography & Design System Fonts (`assets/fonts/`)

ArtCraft Launcher bundles variable fonts to maintain a consistent cross-platform user interface layout via `egui`. These font files reside in `assets/fonts/` and are licensed under the SIL Open Font License 1.1 (OFL 1.1):

* **Inter Variable (`assets/fonts/Inter-Variable.ttf`)**: Used for body text and general interface text. Source: Google Fonts (Inter Project Authors / Rasmus Andersson) [ATTRIBUTION.md:21-21](). License text: `assets/fonts/OFL-Inter.txt` [NOTICE:21-21]().
* **Archivo Variable (`assets/fonts/Archivo-Variable.ttf`)**: Used for headings and application names. Source: Google Fonts (Archivo Project Authors / Omnibus-Type) [ATTRIBUTION.md:22-22](). License text: `assets/fonts/OFL-Archivo.txt` [NOTICE:22-22]().
* **Geist Mono Variable (`assets/fonts/GeistMono-Variable.ttf`)**: Used for numerical labels, code outputs, and buttons. Source: Google Fonts (Geist Project Authors / Vercel) [ATTRIBUTION.md:23-23](). License text: `assets/fonts/OFL-GeistMono.txt` [NOTICE:23-23]().

**Sources:**
- `ATTRIBUTION.md:21-23`
- `NOTICE:21-23`

---

## 3. Social Marks & Community Icons (`assets/social/`)

Links to external community profiles and social networks in the launcher interface use vector icons stored in `assets/social/`:

* **X, YouTube, TikTok, and Instagram (`assets/social/*.svg`)**: Sourced from [Simple Icons](https://simpleicons.org/) under the CC0 1.0 Universal license [ATTRIBUTION.md:16-16](). These files contain `fill="#ffffff"` modifications on their root elements to permit dynamic UI theme tinting [assets/social/README.md:1-7]().
* **LinkedIn (`assets/social/linkedin.svg`)**: Sourced from [Font Awesome Free](https://fontawesome.com) under the CC BY 4.0 license [ATTRIBUTION.md:15-15](). The viewBox was normalized to a centered square format (`-32 0 512 512`) with white fill attributes added for theme compatibility [assets/social/README.md:9-13]().

```mermaid
graph TD
    A["Simple Icons CC0 / Font Awesome CC BY 4.0"] -->|Applied fill='#ffffff'| B["assets/social/*.svg"]
    B --> C["Launcher UI Social Link Buttons"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: Social media asset adaptation pipeline.*

**Sources:**
- `ATTRIBUTION.md:15-16`
- `assets/social/README.md:1-17`

---

## 4. App Suite Icons & Screenshots (`assets/app-icons/` & `docs/screenshots/`)

### Craft App Suite Icons
The launcher renders individual application tiles using icons copied unmodified from their respective upstream repositories (`storytold/photocraft`, `storytold/lightcraft`, `storytold/filmcraft`, `storytold/designcraft`) [ATTRIBUTION.md:25-36](). These icons are licensed under MIT OR Apache-2.0 and copyrighted by the ArtCraft Team and individual contributors [NOTICE:24-26]().

### Remote Product Screenshots & Runtime Validation
Editorial text and product metadata for app details pages are compiled directly into the binary via `crates/core/src/details.rs` to ensure offline and web compatibility [crates/core/src/details.rs:1-8](). However, heavy screenshot assets are dynamically fetched at runtime from an external asset repository pinned to a specific Git revision (`SCREENSHOTS_REV`) [crates/core/src/details.rs:47-56]().

The codebase enforces strict runtime validation on downloaded screenshots to protect against proxy error pages, captive portals, or corrupted payloads:
* **Base URL & Revision**: Defined by `SCREENSHOTS_BASE` and `SCREENSHOTS_REV` in `crates/core/src/details.rs:53-56`.
* **Size Limit**: Bounded by `MAX_SCREENSHOT_BYTES` (`2 << 20` bytes / 2 MB) [crates/core/src/details.rs:58-59]().
* **Header Inspection**: Validated via `looks_like_jpeg(bytes: &[u8]) -> bool`, which asserts that incoming byte arrays start with the JPEG magic sequence (`0xFF, 0xD8, 0xFF`) [crates/core/src/details.rs:61-65]().

```mermaid
sequenceDiagram
    participant UI as "artcraft-launcher-ui-egui"
    participant Core as "crates/core/src/details.rs"
    participant Net as "SCREENSHOTS_BASE / SCREENSHOTS_REV"

    UI->>Core: "Request AppDetails & Shot Key"
    Core->>Net: "Fetch GET <SCREENSHOTS_BASE>/<SCREENSHOTS_REV>/<app>/<key>.jpg"
    Net-->>Core: "Return Raw Bytes"
    Core->>Core: "Check len <= MAX_SCREENSHOT_BYTES"
    Core->>Core: "Verify looks_like_jpeg(bytes)"
    alt Validation Passed
        Core-->>UI: "Render Screenshot Texture"
    else Validation Failed
        Core-->>UI: "Reject Payload & Fallback"
    end
```
*Diagram 3: Data flow and validation sequence for remote screenshot assets.*

**Sources:**
- `crates/core/src/details.rs:1-65`
- `ATTRIBUTION.md:18-36`
- `NOTICE:13-27`

---

## 5. Legal Declarations (`NOTICE` & `ATTRIBUTION.md`)

Compliance with third-party licensing obligations is maintained through two root-level documentation files:

1. **`NOTICE`**: A legal summary declaring project copyright, dual-licensing terms (MIT OR Apache-2.0), proprietary trademark caveats for `docs/brand/`, and an itemized overview of bundled third-party assets (fonts, social vectors, and app suite icons) [NOTICE:1-26]().
2. **`ATTRIBUTION.md`**: An exhaustive markdown table mapping every bundled file path to its exact title, author, source URL, and license identifier [ATTRIBUTION.md:1-36](). Developers adding assets to the repository must register them in `ATTRIBUTION.md` within the same change [ATTRIBUTION.md:3-7]().

**Sources:**
- `ATTRIBUTION.md:1-36`
- `NOTICE:1-27`

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/tests/ui.rs](crates/ui-egui/tests/ui.rs)

</details>



This page provides a high-level overview of the testing strategy across the `artcraft-launcher` workspace. The test suite is partitioned into UI integration tests that validate rendering and user interactions using a headless harness, and core tests covering protocol parsing, release metadata, and internationalization catalogs.

For detailed information on specific testing domains, refer to the child pages:
- [UI Integration & Snapshot Tests](#7.1) — covers `egui_kittest::Harness`, the `Fake` backend, mock `Host` implementations, snapshot assertions, and the `ARTCRAFT_LAUNCHER_SNAPSHOTS` environment variable.
- [Localization & Core Tests](#7.2) — covers per-language rendering verification, i18n catalog validation, and core fixtures for release parsing.

---

## 7.1. UI Integration & Snapshot Tests

The user interface crate (`artcraft-launcher-ui-egui`) employs integration tests that drive `LauncherUi` against a simulated environment without spawning a physical window or GPU context. This is achieved using the `egui_kittest` harness [crates/ui-egui/tests/ui.rs:19-20] coupled with a mock backend implementation (`Fake`) that conforms to the `Backend` trait [crates/ui-egui/tests/ui.rs:51-94].

Tests simulate asynchronous event polling, screenshot fetch behaviors, and user commands (`Command` and `Event` flow). By setting `ARTCRAFT_LAUNCHER_SNAPSHOTS`, developers can capture visual regression frames. Because graphics driver loaders may have thread-safety constraints, these tests run sequentially (`-- --test-threads=1`) [crates/ui-egui/tests/ui.rs:1-4].

```mermaid
graph TD
    TestRunner["ui.rs Test Runner"] -->|instantiates| HarnessNode["egui_kittest::Harness"]
    HarnessNode -->|drives| LauncherUiNode["LauncherUi"]
    LauncherUiNode -->|sends Command| FakeBackend["Fake (Backend)"]
    FakeBackend -->|polls Event| LauncherUiNode
    FakeBackend -->|generates test JPEGs| ScreenshotFlow["test_jpeg()"]

    sub5["Sources: crates/ui-egui/tests/ui.rs:19-94"]
    style sub5 fill:none,stroke:none
```
Sources: [crates/ui-egui/tests/ui.rs:19-94]()

For complete details on harness setup, mock host definitions, and snapshot workflows, see [UI Integration & Snapshot Tests](#7.1).

---

## 7.2. Localization & Core Tests

Core domain logic, feed parsers, and localization engines are tested independently of any graphical user interface. These tests ensure that version comparison rules, asset pickers, platform/architecture identification, and internationalization strings maintain correctness across updates.

The core test suite validates translation catalogs, pluralization rules, and TSV parsing, ensuring that missing keys or malformed translation entries fail the build or test pass.

```mermaid
graph TD
    CoreTest["Core Test Suite"] -->|validates| I18nEngine["i18n Catalogs & TSV"]
    CoreTest -->|parses fixtures| ReleaseParser["release.rs / feed.rs"]
    CoreTest -->|checks matching| AssetSelector["pick_asset() & Platform"]

    sub6["Sources: crates/ui-egui/tests/ui.rs:10-18"]
    style sub6 fill:none,stroke:none
```
Sources: [crates/ui-egui/tests/ui.rs:10-18]()

For complete details on per-language rendering assertions, catalog validation scripts, and core test fixtures, see [Localization & Core Tests](#7.2).

---

# Page: UI Integration & Snapshot Tests

# UI Integration & Snapshot Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/tests/ui.rs](crates/ui-egui/tests/ui.rs)

</details>



## Purpose and Scope
This page details the UI integration testing and snapshot assertion architecture implemented in `crates/ui-egui/tests/ui.rs`. The test harness drives the `LauncherUi` state machine against a `Fake` backend implementation, simulating various installation states, network conditions, and user interactions without requiring real operating system services or network connections.

Sources: `[crates/ui-egui/tests/ui.rs:1-164]()`

---

## Test Harness & Host Configuration

The test suite relies on `egui_kittest::Harness` to instantiate and interact with the `LauncherUi` component within an offscreen egui context. The harness simulates frames, mouse clicks, and keyboard inputs programmatically.

- `egui_kittest::Harness`: Manages the egui rendering loop and node query engine for assertions [crates/ui-egui/tests/ui.rs:19-20]().
- `NoHost`: Implements the `Host` trait stub for testing environments where window management or OS integration callbacks are unused [crates/ui-egui/tests/ui.rs:96-97]().
- `harness` / `harness_at`: Helper functions that initialize `LauncherUi` with specified view modes, themes, manage permissions, and scale factors [crates/ui-egui/tests/ui.rs:160-164]().

```mermaid
graph TD
    Harness["egui_kittest::Harness<'static, Option<LauncherUi>>"] --> Ui["LauncherUi"]
    Ui --> HostImpl["NoHost"]
    Ui --> BackendImpl["Fake"]

    sub5["Sources: crates/ui-egui/tests/ui.rs"]
```
*Diagram 1: UI Integration Test Harness and Component Topology*

Sources: `[crates/ui-egui/tests/ui.rs:19-20]`, `[crates/ui-egui/tests/ui.rs:96-97]`, `[crates/ui-egui/tests/ui.rs:160-164]()`

---

## The `Fake` Backend Implementation

To test UI responses deterministically, the test suite implements the `Backend` trait using the `Fake` struct. The fake backend tracks outgoing commands, simulates asynchronous event emission, and mocks asset/screenshot fetching.

```mermaid
sequenceDiagram
    participant LauncherUi as "LauncherUi"
    participant Fake as "Fake (Backend)"
    
    LauncherUi->>Fake: send(Command::FetchScreenshots)
    Note over Fake: Records command in sent RefCell
    LauncherUi->>Fake: poll()
    Note over Fake: Returns queued Event list & simulated JPEGs
    Fake-->>LauncherUi: Vec<Event> (Screenshot, Progress, Latest, etc.)
```
*Diagram 2: Command Dispatch and Event Polling Flow*

### Key Data Structures in `Fake`
- `Fake`: Contains event queues, sent command history (`Rc<RefCell<Vec<Command>>>`), management capability flags, screenshot simulation state (`Pictures`), and a mock clock (`Rc<Cell<i64>>`) [crates/ui-egui/tests/ui.rs:51-59]().
- `Pictures`: An enum controlling screenshot simulation behavior (`Online`, `Offline`, `Silent`, `SecondFails`) [crates/ui-egui/tests/ui.rs:25-36]().
- `test_jpeg()`: Generates a small synthetic JPEG programmatically using `image::codecs::jpeg::JpegEncoder` to avoid binary assets in the repository [crates/ui-egui/tests/ui.rs:38-49]().

Sources: `[crates/ui-egui/tests/ui.rs:25-94]()`

---

## Mock Scenarios & Event Generation

The test environment populates realistic suites of applications and asynchronous events via `events()` and `release()` helper functions [crates/ui-egui/tests/ui.rs:99-158]().

- `release(id, v, at)`: Constructs a mock `Release` struct with synthetic version metadata, archive names, and release notes [crates/ui-egui/tests/ui.rs:99-116]().
- `events()`: Generates a mixed set of `Event` enum variants covering:
  - `Event::Latest`: Found or missing release metadata [crates/ui-egui/tests/ui.rs:135-141]().
  - `Event::Detected`: Local installations across the `SUITE` [crates/ui-egui/tests/ui.rs:142-151]().
  - `Event::Progress`: Active downloads and reconnection states (`JobPhase::Downloading`, `JobPhase::Reconnecting`) [crates/ui-egui/tests/ui.rs:152-154]().
  - `Event::Paused`: Paused download states with byte counts [crates/ui-egui/tests/ui.rs:153]().
  - `Event::ReadyToInstall`: Apps ready for final installation [crates/ui-egui/tests/ui.rs:155]().
  - `Event::CheckFinished`: API check completion timestamps and rate limit status [crates/ui-egui/tests/ui.rs:156]().

Sources: `[crates/ui-egui/tests/ui.rs:99-158]()`

---

## Snapshot Assertions & `ARTCRAFT_LAUNCHER_SNAPSHOTS`

Visual regression testing is managed through `egui_kittest` snapshot assertions. When the `ARTCRAFT_LAUNCHER_SNAPSHOTS=<dir>` environment variable is provided, the test runner saves rendered frame buffers as PNG screenshots to the designated directory [crates/ui-egui/tests/ui.rs:1-4]().

### Execution Guidelines
- **Single-Threaded Execution**: Tests must be executed with `-- --test-threads=1` when capturing snapshots. Concurrent rendering across multiple threads can cause crashes in Vulkan loaders older than version `1.4.350` (`KhronosGroup/Vulkan-Loader#1863`) [crates/ui-egui/tests/ui.rs:2-4]().

Sources: `[crates/ui-egui/tests/ui.rs:1-4]()`

---

# Page: Localization & Core Tests

# Localization & Core Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/i18n/tests.rs](crates/ui-egui/src/i18n/tests.rs)
- [crates/ui-egui/src/widgets.rs](crates/ui-egui/src/widgets.rs)
- [crates/ui-egui/tests/french.rs](crates/ui-egui/tests/french.rs)
- [crates/ui-egui/tests/german.rs](crates/ui-egui/tests/german.rs)
- [crates/ui-egui/tests/hungarian.rs](crates/ui-egui/tests/hungarian.rs)
- [crates/ui-egui/tests/japanese.rs](crates/ui-egui/tests/japanese.rs)
- [crates/ui-egui/tests/portuguese.rs](crates/ui-egui/tests/portuguese.rs)
- [crates/ui-egui/tests/russian.rs](crates/ui-egui/tests/russian.rs)
- [crates/ui-egui/tests/spanish.rs](crates/ui-egui/tests/spanish.rs)

</details>



This page details the testing infrastructure for localization (i18n) validation, per-language rendering tests, and core test harnesses used across the `artcraft-launcher` codebase. The testing strategy combines static analysis of TSV catalog files with visual integration tests using `egui_kittest` across multiple locales.

---

## 1. I18n Catalog Validation & Static Integrity Checks

The localization engine's integrity is verified statically through a dedicated test suite located in `crates/ui-egui/src/i18n/tests.rs`. These tests ensure that all language catalogs conform to formatting requirements, contain no duplicate keys, preserve substitution placeholders, match plural form rules, and completely cover all user-facing UI literals.

The parser extracts rows from catalog sources, validating tab-separated fields (context, source text, and translation) [crates/ui-egui/src/i18n/tests.rs:12-26](). Key static checks include:
* **Non-empty translations**: Verifies that active catalogs contain no empty strings [crates/ui-egui/src/i18n/tests.rs:47-55]().
* **Unique keys**: Asserts that duplicate context/source pairs do not exist within a single catalog [crates/ui-egui/src/i18n/tests.rs:57-65]().
* **Placeholder parity**: Ensures that template variables (e.g., `{name}`) present in source strings are identically maintained in translations [crates/ui-egui/src/i18n/tests.rs:68-79]().
* **Plural rule alignment**: Verifies that plural form counts match the target language grammar rules [crates/ui-egui/src/i18n/tests.rs:81-95]().
* **Complete UI literal coverage**: Scans core UI source files (`app.rs`, `details.rs`, `dialogs.rs`, `model.rs`, `notes.rs`, `settings.rs`, `views.rs`, `widgets.rs`, and `tray.rs`) for `t("...")`, `tl!("...")`, `tn(...)`, and `trn(...)` macro calls, ensuring that completed language catalogs define translations for every discovered literal [crates/ui-egui/src/i18n/tests.rs:124-174]().

```mermaid
graph TD
    sub5["crates/ui-egui/src/i18n/tests.rs"] -->|"rows()"| parse["Catalog Parser"]
    sub5 -->|"complete_catalogs_cover_every_ui_literal()"| scan["Source String Scanner"]
    scan -->|"Extracts t() / tl!() / tn()"| keys["BTreeSet UI Literals"]
    keys -->|"Check presence"| lang["Lang::all()"]
    
    style sub5 fill:none,stroke:#000,stroke-width:1px
    style parse fill:none,stroke:#000,stroke-width:1px
    style scan fill:none,stroke:#000,stroke-width:1px
    style keys fill:none,stroke:#000,stroke-width:1px
    style lang fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Static validation flow mapping UI literals to catalog definitions.*

Sources: `crates/ui-egui/src/i18n/tests.rs:1-174`

---

## 2. Per-Language Rendering & Snapshot Tests

To validate localization rendering under various regional rules and scripts, the test suite implements separate integration test binaries for individual languages (e.g., German, Japanese, Hungarian, Spanish, Portuguese, French, and Russian). 

Each test binary initializes an `egui_kittest::Harness` instance configured with a mocked backend state and specific locale settings [crates/ui-egui/tests/german.rs:107-139](). When the environment variable `ARTCRAFT_LAUNCHER_SNAPSHOTS` is provided, these tests render the UI state into images and save them to disk for regression analysis [crates/ui-egui/tests/german.rs:141-145]().

```mermaid
graph TD
    TestBin["Language Test Binary (german.rs, japanese.rs, etc.)"] -->|"harness_language()"| Harness["egui_kittest::Harness"]
    Harness -->|"build_ui_state()"| LauncherUi["LauncherUi::new()"]
    LauncherUi -->|"logic() & ui()"| EguiCtx["egui::Context"]
    EguiCtx -->|"render()"| Snapshot["Image Snapshot (ARTCRAFT_LAUNCHER_SNAPSHOTS)"]
    
    style TestBin fill:none,stroke:#000,stroke-width:1px
    style Harness fill:none,stroke:#000,stroke-width:1px
    style LauncherUi fill:none,stroke:#000,stroke-width:1px
    style EguiCtx fill:none,stroke:#000,stroke-width:1px
    style Snapshot fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Integration test harness pipeline from test initialization to snapshot export.*

Sources: `crates/ui-egui/tests/german.rs:107-145`, `crates/ui-egui/tests/japanese.rs:108-146`, `crates/ui-egui/tests/hungarian.rs:90-119`, `crates/ui-egui/tests/spanish.rs:82-107`

---

## 3. Core Test Fixtures and Backend Fakes

Per-language tests implement a local `Fake` struct conforming to the core `Backend` trait [crates/ui-egui/tests/german.rs:19-42]() to simulate asynchronous worker events, download progress, and app detection without network dependencies.

```mermaid
classDiagram
    class Backend {
        <<trait>>
        +send(command: Command)
        +poll() Vec~Event~
        +capabilities() Capabilities
        +platform() Option~Platform~
        +now() i64
    }
    class Fake {
        +events: Vec~Event~
        +sent: Rc~RefCell~Vec~Command~~~
        +manage: bool
        +clock: Rc~Cell~i64~~
        +send(command: Command)
        +poll() Vec~Event~
        +capabilities() Capabilities
        +platform() Option~Platform~
        +now() i64
    }
    class Host {
        <<trait>>
        +has_tray() bool
        +login_item() Option~bool~
    }
    class NoHost {
        +has_tray() bool
        +login_item() Option~bool~
    }

    Backend <|-- Fake : implements
    Host <|-- NoHost : implements
```
*Figure 3: Core test double architecture connecting the `Backend` trait to `Fake` and `Host` implementations.*

The test backend populates standard test fixtures, including release metadata generation helpers `release(id, v, at)` [crates/ui-egui/tests/german.rs:47-64]() and realistic multi-app suite event streams (`events()`) covering active downloads, paused states, and up-to-date installations [crates/ui-egui/tests/german.rs:67-105]().

Sources: `crates/ui-egui/tests/german.rs:19-105`, `crates/ui-egui/tests/hungarian.rs:19-88`, `crates/ui-egui/tests/spanish.rs:19-80`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [crates/core/src/distro.rs](crates/core/src/distro.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/core/src/protocol.rs](crates/core/src/protocol.rs)
- [crates/ui-egui/src/i18n/tests.rs](crates/ui-egui/src/i18n/tests.rs)
- [crates/ui-egui/src/model.rs](crates/ui-egui/src/model.rs)
- [crates/ui-egui/src/widgets.rs](crates/ui-egui/src/widgets.rs)

</details>



## Purpose and Scope
This page provides comprehensive technical definitions for codebase-specific terms, domain concepts, data models, architectural roles, and external tool integrations used across the `artcraft-launcher` workspace. Every term links to its corresponding code implementation, defining data flows, structures, and system interactions.

---

## 1. Catalog, App Suite & Distribution Terms

### Craft App Suite
The collection of creative desktop applications managed by ArtCraft Launcher, including PhotoCraft, LightCraft, FilmCraft, DesignCraft, VectorCraft, PdfCraft, EffectCraft, WordCraft, DeckCraft, GridCraft, CADCraft, SoundCraft, and FigCraft (`README.md:14-15`). Defined statically in the core catalog structure `crates/core/src/catalog.rs`, each application entry defines its unique identifier, display name, group, and release repository mapping.

### AppEntry
The composite UI state model (`crates/ui-egui/src/model.rs:11-25`) representing an application in the user interface. It binds static catalog definitions (`CraftApp`) with dynamic runtime properties including `latest` release metadata (`LatestRelease`), `installed` status (`Installed`), job progress phases (`JobPhase`), API fetch `origin`, and `paused` download states.

### PackageKind
An enum (`crates/core/src/platform.rs`) representing target packaging formats supported across operating systems (`PackageKind::Dmg`, `PackageKind::Msi`, `PackageKind::Deb`, `PackageKind::Rpm`, `PackageKind::AppImage`, `PackageKind::Flatpak`, `PackageKind::Tarball`, `PackageKind::FreeBsdPkg`). It dictates asset selection heuristics via `pick_asset` (`crates/core/src/platform.rs`) based on host platform capabilities and distribution detection (`crates/core/src/distro.rs`).

### Feed
The centralized ArtCraft release metadata aggregation API (`crates/core/src/feed.rs`, `crates/core/src/protocol.rs:113-118`). It polls GitHub releases across all suite repositories and serves structured JSON feeds (`Origin::ArtCraftApi`) consumed by `crates/core/src/release.rs` as a primary alternative to direct GitHub API rate-limited queries (`Origin::GitHub`).

### FeedThrottle
Mechanism ensuring release check frequency is rate-limited and cached, preventing excessive network calls or hitting GitHub/API rate limits when users switch views or restart the application frequently.

### Local Mirror
A developer-specific loopback asset source enabled via `ARTCRAFT_LAUNCHER_DOWNLOAD_BASE` and the `local-mirror` cargo feature (`AGENTS.md:59-63`). It redirects release metadata and binary downloads to a local server instance, bypassing external network fetches during development and integration testing.

```mermaid
graph TD
    "CraftAppSuite" --> |InstantiatedAs| AppEntry["AppEntry (crates/ui-egui/src/model.rs)"]
    AppEntry --> |ResolvedVia| PackageKind["PackageKind (crates/core/src/platform.rs)"]
    Feed["Feed (crates/core/src/feed.rs)"] --> |ParsesRelease| Release["Release (crates/core/src/release.rs)"]
    LocalMirror["LocalMirror (ARTCRAFT_LAUNCHER_DOWNLOAD_BASE)"] --> |OverridesFeed| Feed
```

Sources: `README.md`, `crates/core/src/catalog.rs`, `crates/core/src/platform.rs`, `crates/core/src/feed.rs`, `crates/core/src/protocol.rs`, `crates/ui-egui/src/model.rs`, `AGENTS.md`

---

## 2. Execution, Jobs & System Integration Terms

### Install
The lifecycle routine handling verification of downloaded release assets against `SHA256SUMS.txt`, executing platform installers (such as Windows MSI via Windows Installer, package managers on Linux via `dpkg`/`rpm`, or atomic `.app` replacement on macOS), and updating installation registry state (`README.md:108-119`).

### JobPhase
An enum (`crates/core/src/protocol.rs:76-93`) representing the live progress state of an asynchronous background task (such as `JobPhase::Downloading`, `JobPhase::Reconnecting`, `JobPhase::Verifying`, `JobPhase::Waiting`, `JobPhase::Installing`, or `JobPhase::Removing`). It drives progress bars and status banners in `crates/ui-egui/src/model.rs`.

### Portable Mode
An execution mode where the launcher and its managed applications are contained within a single directory sandbox (e.g., inside Flatpak or standalone extraction roots), storing configuration files locally beside the executable rather than system global profile paths (`README.md:117`).

### Instance Claim
Single-instance locking mechanism ensuring only one instance of ArtCraft Launcher runs concurrently on the host system, focusing the existing window when a second launch is attempted.

### Waker
Asynchronous synchronization primitive used by background worker threads (`crates/native/src/backend.rs`) to signal the egui UI event loop (`crates/ui-egui/src/app.rs`) that new `Event` messages are ready for draining.

### StatusNotifierItem
The Linux desktop system tray integration interface (via `ksni`) supporting modern desktop environments implementing DBus status notifier specifications.

### OSTree
The transactional storage and filesystem revisioning system utilized by Flatpak containers to manage application runtimes and immutable layers.

### AppUserModelID
Windows application user model ID string registered by installers to group taskbar items and route desktop notifications correctly for the launcher and managed suite applications.

### flatpak-spawn
A host-command invocation utility allowing sandboxed Flatpak instances to execute commands or package management utilities on the host system securely.

### zsync
An HTTP file transfer utility supporting delta downloads, enabling efficient partial file updates by fetching only changed blocks of release packages.

### nfpm
A packaging tool utilized by `xtask` scripts to build native Linux distribution packages (`.deb` and `.rpm`) from compiled binaries and asset trees.

### xtask
The cargo task runner crate (`xtask/`) implementing workspace automation commands (`cargo xtask ci`, `cargo xtask wasm`, `cargo xtask version`, `cargo xtask ico`) for building, packaging, and version management (`AGENTS.md:30`).

```mermaid
graph TD
    JobPhase["JobPhase (crates/core/src/protocol.rs)"] --> |ReportedBy| BackgroundWorker["Background Worker (crates/native/src/backend.rs)"]
    BackgroundWorker --> |SignalledBy| Waker["Waker Thread Sync"]
    Waker --> |QueuedEvents| UiLoop["LauncherUi Loop (crates/ui-egui/src/app.rs)"]
    UiLoop --> |Orchestrates| InstallRoutine["Install Routine (SHA-256 + MSI/Deb/Dmg)"]
    InstallRoutine --> |AutomatedBy| Xtask["xtask Automation (xtask/)"]
```

Sources: `README.md`, `AGENTS.md`, `crates/core/src/protocol.rs`, `crates/ui-egui/src/model.rs`, `crates/ui-egui/src/app.rs`, `xtask/`

---

## 3. UI, Design System & Layout Terms

### Tokens
The design token structure (`crates/ui-egui/src/theme.rs`) defining color roles (`Tokens::good`, `Tokens::warn`, `Tokens::accent_ink`, `Tokens::muted`, `Tokens::faint`, `Tokens::hairline`), background fills, and text styling variables mirroring `getartcraft.com` design standards.

### ThemeChoice
User preference setting governing interface appearance (Dark, Light, or Auto matching system color schemes).

### Host
A platform-abstracting trait (`crates/ui-egui/src/app.rs`) implemented by shells (desktop eframe shell and web wasm shell) to provide platform-specific capabilities like opening URLs, reading clipboard data, managing windows, and querying reduced-motion preferences.

### TitleBar
Custom window title bar implementation (`crates/ui-egui/src/widgets.rs:143-147`) supporting window dragging (`title_bar_drag`), maximize/restore double-click behaviors, and custom window edge resizing controls.

### Hairline
A 1_px visual separator element (`crates/ui-egui/src/widgets.rs:95-99`) used extensively across tables, headers, and cards in place of drop shadows, adhering to the hard-edged design system.

### HUD Mono
An upper-case typography style using Geist Mono (`crates/ui-egui/src/widgets.rs:29-32`), characterized by 11 px font size and expanded letter spacing for badges, tags, section eyebrows, and metadata labels.

### Galley
An instance of `egui::Galley` (`crates/ui-egui/src/widgets.rs:24-27`), representing pre-laid-out, multi-section text ready for GPU painting and hit-testing by the egui painter.

### Cells
Structured grid and table cell layouts (`crates/ui-egui/src/views.rs`) used to render app attributes, status indicators, and version numbers across grid and sortable table view modes.

### Wordmark
The official brand typography and logo lockup representing ArtCraft across headers and splash screens.

### ViewMode
An enumerated view layout selector (`crates/ui-egui/src/views.rs`) toggling between card-based grid layouts (`ViewMode::Grid`) and sortable column-based tables (`ViewMode::Table`) (`README.md:54`).

### Filter
Catalog filtering logic narrowing displayed applications by installation status, search queries, or group membership.

### Primary action
The prominent interactive button on an application entry card (e.g., "Install", "Update", "Open") which triggers the default context-sensitive command (`Command::Install`, `Command::Launch`, etc.).

```mermaid
graph TD
    ThemeChoice["ThemeChoice / Tokens (crates/ui-egui/src/theme.rs)"] --> |AppliesStyling| Widgets["UI Primitives (crates/ui-egui/src/widgets.rs)"]
    Widgets --> HUD["hud_galley / HUD Mono"]
    Widgets --> Hairline["rule / Hairline"]
    Widgets --> TitleBar["title_bar_drag"]
    Host["Host Trait (crates/ui-egui/src/app.rs)"] --> |Drives| StateMachine["LauncherUi State Machine"]
    StateMachine --> ViewMode["ViewMode (Grid / Table)"]
    ViewMode --> Cells["Cells & Primary Action"]
```

Sources: `README.md`, `crates/ui-egui/src/theme.rs`, `crates/ui-egui/src/widgets.rs`, `crates/ui-egui/src/app.rs`, `crates/ui-egui/src/views.rs`