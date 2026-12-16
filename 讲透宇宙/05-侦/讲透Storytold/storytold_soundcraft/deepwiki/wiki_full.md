# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/architecture.md](docs/architecture.md)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



## Purpose and Scope

SoundCraft is a clean-room, pure-Rust digital audio workstation (DAW) designed to emulate and exceed the workflow, performance, and feature breadth of Avid Pro Tools [README.md:13-14, ROADMAP.md:7-8]. It operates natively across macOS, Windows, Linux, FreeBSD, and within the browser via WebAssembly [README.md:17-18, AGENTS.md:3]. This wiki page provides a high-level summary of the SoundCraft codebase organization, workspace structure, and the strict L0–L6 crate layering enforced by repository gates [Cargo.toml:1-4, AGENTS.md:37]. 

For granular details on building, architecture enforcement, or parity tracking, refer to the respective child pages:
- Getting Started and Build: see [Getting Started and Build](#1.1)
- Architecture and Layering Rules: see [Architecture and Layering Rules](#1.2)
- Roadmap and Parity Tracking: see [Roadmap and Parity Tracking](#1.3)

Sources: [README.md:10-28], [Cargo.toml:1-4], [AGENTS.md:1-4], [ROADMAP.md:7-12]

---

## Repository Layout and Workspace

The SoundCraft repository is structured as a Cargo workspace with workspace-level dependencies, lints, and build profiles [Cargo.toml:1-71]. The workspace contains standalone core crates, plugin host abstractions, engine components, automation protocols, user interface layers, and final application binaries [Cargo.toml:1-4, AGENTS.md:37-47].

```
workspace/
├── crates/
│   ├── time/            # L0: Tempo and meter maps
│   ├── audio-io/        # L0: Audio file decoding/encoding and peaks
│   ├── midi/            # L0: Standard MIDI File parsing and operations
│   ├── video/           # L0: H.264, ProRes, MJPEG decoders and demuxing
│   ├── dsp/             # L1: DSP algorithms, meters, and built-in plugins
│   ├── clap-host/       # L1: CLAP plugin FFI host
│   ├── vst3-host/       # L1: VST3 plugin FFI host
│   ├── au-host/         # L1: Audio Units FFI host
│   ├── model/           # L2: Session document representation
│   ├── mix/             # L3: Mix engine (realtime and offline)
│   ├── engine/          # L4: Command registry, undo, and editing ops
│   ├── playback/        # L4: Audio device I/O via cpal
│   ├── automation/      # L5: MCP server and TCP control channel client
│   └── ui-egui/         # L6: egui user interface layer
├── apps/
│   ├── soundcraft/      # Desktop application binary (eframe)
│   ├── soundcraft-cli/  # Command-line interface and test runner
│   └── soundcraft-web/  # WebAssembly browser frontend
└── xtask/               # Repository gate automation (`cargo xtask`)
```

Sources: [Cargo.toml:1-29], [AGENTS.md:37-47], [xtask/src/main.rs:1-39]

---

## Crate Layering and Dependency Enforcement (L0–L6)

SoundCraft enforces a strict unidirectional dependency hierarchy from L0 (standalone foundation) up to L6 (user interface) and application binaries [AGENTS.md:37-50]. Repository gates implemented in `xtask` verify that no crate depends upward or violates layer boundaries [xtask/src/main.rs:41-81].

```mermaid
graph TD
    sub0["L0: soundcraft-time, soundcraft-audio-io, soundcraft-midi, soundcraft-video"]
    sub1["L1: soundcraft-dsp, soundcraft-clap-host, soundcraft-vst3-host, soundcraft-au-host"]
    sub2["L2: soundcraft-model"]
    sub3["L3: soundcraft-mix"]
    sub4["L4: soundcraft-engine, soundcraft-playback"]
    sub5["L5: soundcraft-automation"]
    sub6["L6: soundcraft-ui-egui"]
    apps["Applications: soundcraft, soundcraft-cli, soundcraft-web"]

    sub0 --> sub1
    sub1 --> sub2
    sub2 --> sub3
    sub3 --> sub4
    sub4 --> sub5
    sub5 --> sub6
    sub6 --> apps
```
*Diagram 1: Crate Layering Flow from L0 Foundation to Applications.*

Sources: [AGENTS.md:37-50], [xtask/src/main.rs:20-81], [docs/architecture.md:15-26]

### Code Entity Mapping to System Architecture

To bridge conceptual layers with concrete entities, the following mapping links functional domains to their primary modules and execution targets:

```mermaid
graph LR
    subgraph "Natural Language Space"
        Timebase["Tempo/Grid Maps"]
        SessionDoc["Session Document"]
        MixPath["Mix Routing & DSP"]
        CommandExec["Command & Undo"]
        UI["User Interface"]
    end

    subgraph "Code Entity Space"
        TimeMod["soundcraft-time (crates/time)"]
        ModelMod["soundcraft_model::Session (crates/model)"]
        MixMod["soundcraft_mix::MixEngine (crates/mix)"]
        EngineMod["soundcraft_engine::Engine::execute (crates/engine)"]
        UIMod["soundcraft_ui_egui::SoundApp (crates/ui-egui)"]
    end

    Timebase --> TimeMod
    SessionDoc --> ModelMod
    MixPath --> MixMod
    CommandExec --> EngineMod
    UI --> UIMod
```
*Diagram 2: Bridging Architectural Concepts to Core Code Entities.*

Sources: [AGENTS.md:37-46], [docs/architecture.md:27-63]

---

## Child Pages Overview

For complete implementation and operational guidelines, consult the child pages linked below:

- **Getting Started and Build**: Covers building and running the desktop application, CLI utilities, and WASM web targets; outlines cargo profiles, environment variables, and compilation flags. For details, see [Getting Started and Build](#1.1).
- **Architecture and Layering Rules**: Details the L0–L6 layering specifications, zero-panic runtime policies, strict clippy lints, and clean-room implementation constraints. For details, see [Architecture and Layering Rules](#1.2).
- **Roadmap and Parity Tracking**: Explains menu breadth metrics, feature parity tracking, and generated reporting workflows like `cargo xtask parity`. For details, see [Roadmap and Parity Tracking](#1.3).

Sources: [README.md:10-28], [AGENTS.md:21-55], [ROADMAP.md:1-12]

---

# Page: Getting Started and Build

# Getting Started and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [apps/soundcraft-web/Cargo.toml](apps/soundcraft-web/Cargo.toml)
- [apps/soundcraft-web/Trunk.toml](apps/soundcraft-web/Trunk.toml)
- [apps/soundcraft-web/src/main.rs](apps/soundcraft-web/src/main.rs)
- [apps/soundcraft-web/src/web.rs](apps/soundcraft-web/src/web.rs)
- [apps/soundcraft/src/main.rs](apps/soundcraft/src/main.rs)
- [apps/soundcraft/src/native_menu.rs](apps/soundcraft/src/native_menu.rs)

</details>



## Purpose and Scope
This section covers the compilation, workspace configuration, dependency management, execution flags, environment variables, and build pipelines for SoundCraft across its desktop, CLI, and web targets. It documents the workspace structure defined in `Cargo.toml` [Cargo.toml:1-70](), the desktop application entry point and event loop in `apps/soundcraft/src/main.rs` [apps/soundcraft/src/main.rs:1-173](), macOS native menu integration in `apps/soundcraft/src/native_menu.rs` [apps/soundcraft/src/native_menu.rs:1-126](), and the WASM browser target configuration via Trunk in `apps/soundcraft-web/Trunk.toml` [apps/soundcraft-web/Trunk.toml:1-10]() and `apps/soundcraft-web/src/web.rs` [apps/soundcraft-web/src/web.rs:1-70]().

---

## Workspace Layout and Cargo Profiles

SoundCraft is structured as a Cargo workspace using resolver version `"3"`, targeting Rust edition `2024` with a minimum supported rust version (MSRV) of `1.90` [Cargo.toml:1-10](). The workspace members include crates under `crates/*`, applications under `apps/*`, and build automation tasks under `xtask` [Cargo.toml:3]().

The workspace defines strict compiler lints, forbidding `unsafe_code` globally at the workspace level and configuring Clippy warnings for `dbg_macro` and `todo` [Cargo.toml:51-59]().

### Cargo Build Profiles

| Profile | Optimization Level (`opt-level`) | LTO | Codegen Units | Debug Info | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `dev` | `1` (dependencies: `2`) | Disabled | Default | Default | Optimized dependencies keep UI/DSP performance acceptable during local debugging [Cargo.toml:60-64](). |
| `release` | `3` | `thin` | `16` | `0` | Optimized for production distribution and real-time audio thread throughput [Cargo.toml:66-70](). |

```mermaid
graph TD
    sub5["Workspace Root Cargo.toml"] --> sub0["crates/* (soundcraft-time, soundcraft-engine, etc.)"]
    sub5 --> sub1["apps/soundcraft (Desktop App)"]
    sub5 --> sub2["apps/soundcraft-web (WASM Browser App)"]
    sub5 --> sub3["apps/soundcraft-cli (Headless / MCP)"]
    sub5 --> sub4["xtask (Build Automation)"]
    
    sub1 -.-> |"depends on"| sub0
    sub2 -.-> |"depends on"| sub0
    sub3 -.-> |"depends on"| sub0
```
*Figure 1: Workspace Dependency Topology from Code Entity Space.*

**Sources:** `Cargo.toml:1-71`

---

## Building and Running the Desktop Application

The desktop application (`soundcraft`) integrates `eframe`, `egui`, and `soundcraft-engine` [apps/soundcraft/src/main.rs:22-23](). 

### Desktop CLI Flags and Usage
The binary supports the following invocation pattern:
```bash
soundcraft [--demo] [--control <port>] [--no-audio] [session.scraft | audio files…]
```
* `--demo`: Initializes the session with the built-in synthetic demo project.
* `--control <port>` (or `SOUNDCRAFT_CONTROL_PORT` environment variable): Starts a localhost JSON-lines control server (`0` selects a random free port and logs it) [apps/soundcraft/src/main.rs:3-7]().
* `--no-audio`: Bypasses audio device initialization for headless testing or constrained environments.

### Environment Variables
* `RUST_LOG`: Controls logging verbosity written to standard error and `<settings dir>/logs/soundcraft.log` [apps/soundcraft/src/main.rs:9]().
* `SOUNDCRAFT_NO_PREFS`: When set, prevents reading or writing user preference files (`ui.json`) from the configuration directory [apps/soundcraft/src/main.rs:108-136]().
* `SOUNDCRAFT_CONTROL_PORT`: Alternative mechanism to specify the TCP JSON-lines control listener port [apps/soundcraft/src/main.rs:5]().

### Desktop Event Loop and Logic Flow
The application state wraps `SoundApp` inside an `eframe::App` implementation (`App`) [apps/soundcraft/src/main.rs:26](). The window logic processes audio-thread log flushes, macOS native menus, frame logic, dropped file ingestion, and viewport updates [apps/soundcraft/src/main.rs:28-65]().

```mermaid
graph TD
    A["main() [apps/soundcraft/src/main.rs:173]"] --> B["eframe::run_native()"]
    B --> C["App::logic() [apps/soundcraft/src/main.rs:29]"]
    C --> D["logger.report_audio_thread() [apps/soundcraft/src/main.rs:31]"]
    C --> E["NativeMenu::process() [apps/soundcraft/src/native_menu.rs:81]"]
    C --> F["SoundApp::logic() [crates/ui-egui]"]
    C --> G["open_path() [apps/soundcraft/src/main.rs:84]"]
    C --> H["eframe::ViewportCommand::Title"]
```
*Figure 2: Desktop App Main Event Loop Flow.*

**Sources:** `apps/soundcraft/src/main.rs:1-173`, `apps/soundcraft/src/native_menu.rs:1-127`

---

## macOS Native Menu Integration

On macOS targets (`target_os = "macos"`), SoundCraft mounts a native cocoa menu bar via the `muda` crate, keeping synchronized with the `egui` command architecture [apps/soundcraft/src/native_menu.rs:1-126]().

The `NativeMenu` struct builds the application menu and standard menu tree (`menus::tree()`), managing state checks and event channels on a background tick rate (`SYNC_EVERY = 250ms`) [apps/soundcraft/src/native_menu.rs:14-24]().

```mermaid
graph TD
NativeMenuNew["NativeMenu::new() [apps/soundcraft/src/native_menu.rs:28]"] --> MenuCreate["Menu::new()"]
MenuCreate --> AddItems["NativeMenu::add_item() [apps/soundcraft/src/native_menu.rs:72]"]
AddItems --> InitNSApp["menu.init_for_nsapp() [apps/soundcraft/src/native_menu.rs:50]"]
InitNSApp --> EventHandler["MenuEvent::set_event_handler() [apps/soundcraft/src/native_menu.rs:52]"]
```
*Figure 3: Native Menu Initialization Sequence on macOS.*

**Sources:** `apps/soundcraft/src/native_menu.rs:1-127`

---

## Web Build Pipeline (WASM & Trunk)

The browser target is packaged under `apps/soundcraft-web` and compiles to WebAssembly using `wasm32-unknown-unknown` [apps/soundcraft-web/Cargo.toml:1-26](). 

### Building and Serving the Web App
Building requires `trunk` [apps/soundcraft-web/src/main.rs:5]():
```bash
cd apps/soundcraft-web
trunk build --release
```
Artifacts are emitted to `dist/web` relative to the workspace root, as configured in `Trunk.toml` [apps/soundcraft-web/Trunk.toml:1-10](). During development, `trunk serve` spins up a local server on port `8771` [apps/soundcraft-web/Trunk.toml:8-10]().

### Browser Execution Flags (URL Query Parameters)
* `?webgl`: Forces the WebGL2 rendering backend instead of WebGPU in `eframe` [apps/soundcraft-web/src/web.rs:23-27]().
* `?empty`: Initializes an empty session instead of loading the default synthetic demo engine [apps/soundcraft-web/src/web.rs:36]().

```mermaid
graph TD
    Start["wasm_bindgen_futures::spawn_local() [apps/soundcraft-web/src/web.rs:13]"] --> QueryCheck["query() [apps/soundcraft-web/src/web.rs:52]"]
    QueryCheck --> WebRunner["eframe::WebRunner::start() [apps/soundcraft-web/src/web.rs:28]"]
    WebRunner --> InitEngine["Engine Initialization [apps/soundcraft-web/src/web.rs:36]"]
    InitEngine --> WebShell["WebShell(SoundApp) [apps/soundcraft-web/src/web.rs:39]"]
```
*Figure 4: Web Application Startup Sequence in the Browser.*

**Sources:** `apps/soundcraft-web/src/main.rs:1-30`, `apps/soundcraft-web/Trunk.toml:1-10`, `apps/soundcraft-web/Cargo.toml:1-27`, `apps/soundcraft-web/src/web.rs:1-71`

---

# Page: Architecture and Layering Rules

# Architecture and Layering Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/architecture.md](docs/architecture.md)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



## Purpose and Scope
This page details the architectural design, crate layering rules (L0–L6), automated dependency enforcement mechanisms, zero-panic safety policies, and clean-room development rules governing the SoundCraft codebase [AGENTS.md:21-48, xtask/src/main.rs:19-81, docs/architecture.md:1-25]. SoundCraft is structured as a strict Cargo workspace designed to ensure that domain logic, audio mixing, and engine command handling remain completely decoupled from user interface frameworks and platform-specific windowing code [docs/architecture.md:5-7].

---

## Crate Layering Hierarchy (L0–L6)

The SoundCraft workspace is organized into seven strict architectural layers (L0 through L6) plus standalone application binaries and workspace task runners [AGENTS.md:37-48, xtask/src/main.rs:19-40]. Each layer has explicit restrictions regarding what it is permitted to depend upon. Upward dependencies (e.g., L0 depending on L1) are strictly prohibited and blocked automatically [xtask/src/main.rs:66-71].

The layering structure is defined as follows:
- **L0 (`soundcraft-time`, `soundcraft-audio-io`, `soundcraft-midi`, `soundcraft-video`)**: Standalone format and utility crates with zero workspace dependencies [AGENTS.md:38, xtask/src/main.rs:21-24, xtask/src/main.rs:36].
- **L1 (`soundcraft-dsp`, `soundcraft-clap-host`, `soundcraft-vst3-host`, `soundcraft-au-host`)**: Digital signal processing libraries and isolated FFI plugin host crates [AGENTS.md:39, xtask/src/main.rs:25-28].
- **L2 (`soundcraft-model`)**: Core session document model, tracks, clips, and mixer definitions (`soundcraft_model::Session`) [AGENTS.md:40, docs/architecture.md:27-33].
- **L3 (`soundcraft-mix`)**: Shared real-time and offline mixing engine (`soundcraft_mix::MixEngine`) [AGENTS.md:41, docs/architecture.md:45-52].
- **L4 (`soundcraft-engine`, `soundcraft-playback`)**: Command registries, undo history, editing logic, and audio device streaming via `cpal` [AGENTS.md:42, docs/architecture.md:35-39, docs/architecture.md:51-58].
- **L5 (`soundcraft-automation`)**: Model Context Protocol (MCP) server and control-channel client integration [AGENTS.md:43, docs/architecture.md:70-74].
- **L6 (`soundcraft-ui-egui`)**: The user interface layer built on `egui` and `eframe` [AGENTS.md:44, docs/architecture.md:23].
- **Applications (`soundcraft`, `soundcraft-cli`, `soundcraft-web`)**: Desktop, CLI, and WebAssembly binary entry points [AGENTS.md:47, docs/architecture.md:24].

### Architecture Layering Map

```mermaid
graph TD
    subgraph "Natural Language Space: Applications"
        AppDesktop["SoundCraft Desktop app: soundcraft"]
        AppCLI["Headless CLI / MCP: soundcraft-cli"]
        AppWeb["Web Assembly app: soundcraft-web"]
    end

    subgraph "Code Entity Space: L6 UI Layer"
        L6UI["crates/soundcraft-ui-egui"]
    end

    subgraph "Code Entity Space: L5 Automation"
        L5Auto["crates/soundcraft-automation"]
    end

    subgraph "Code Entity Space: L4 Engine and Playback"
        L4Engine["crates/soundcraft-engine"]
        L4Playback["crates/soundcraft-playback"]
    end

    subgraph "Code Entity Space: L3 Mix Engine"
        L3Mix["crates/soundcraft-mix"]
    end

    subgraph "Code Entity Space: L2 Model"
        L2Model["crates/soundcraft-model"]
    end

    subgraph "Code Entity Space: L1 DSP and Hosts"
        L1Dsp["crates/soundcraft-dsp"]
        L1Clap["crates/soundcraft-clap-host"]
        L1Vst3["crates/soundcraft-vst3-host"]
        L1Au["crates/soundcraft-au-host"]
    end

    subgraph "Code Entity Space: L0 Standalone Primitives"
        L0Time["crates/soundcraft-time"]
        L0AudioIo["crates/soundcraft-audio-io"]
        L0Midi["crates/soundcraft-midi"]
        L0Video["crates/soundcraft-video"]
    end

    AppDesktop --> L6UI
    AppCLI --> L5Auto
    AppWeb --> L6UI
    L6UI --> L5Auto
    L6UI --> L4Engine
    L5Auto --> L4Engine
    L4Engine --> L3Mix
    L4Engine --> L2Model
    L4Playback --> L3Mix
    L3Mix --> L2Model
    L2Model --> L1Dsp
    L2Model --> L0Time
    L1Dsp --> L0AudioIo
    L1Clap --> L1Dsp
    L1Vst3 --> L1Dsp
    L1Au --> L1Dsp
```

Sources: `[AGENTS.md:37-48]`, `[xtask/src/main.rs:19-40]`, `[docs/architecture.md:15-25]`

---

## Dependency Enforcement via `cargo xtask layers`

Dependency isolation is automatically enforced by the repository test runner using `cargo xtask layers` [xtask/src/main.rs:41-81]. This command inspects the Cargo metadata JSON output for the workspace, verifying that workspace crates respect layer constraints [xtask/src/main.rs:42-44].

The enforcement logic validates three primary rules:
1. **No Upward Dependencies**: Crates in lower layers cannot depend on crates in higher layers (`dl > layer`) [xtask/src/main.rs:66-70].
2. **Standalone Purity**: Standalone L0 crates (`soundcraft-time`, `soundcraft-audio-io`, `soundcraft-midi`, `soundcraft-video`, `soundcraft-dsp`) cannot declare any workspace dependencies in their normal dependencies [xtask/src/main.rs:36-37, xtask/src/main.rs:62-65].
3. **UI Decoupling**: Non-UI crates (`layer < 6`) are strictly forbidden from depending on UI frameworks (`craft-ui`, `egui`, `eframe`, `winit`, `rfd`) in non-dev dependencies [xtask/src/main.rs:38, xtask/src/main.rs:58-61].

### Layer Enforcement Dataflow

```mermaid
graph TD
    CargoMeta["cargo metadata --format-version 1 --no-deps"] --> ParseJson["serde_json::from_slice(&out.stdout)"]
    ParseJson --> IterPkg["For each package in workspace"]
    IterPkg --> CheckExempt{"Is crate in EXEMPT list?"}
    CheckExempt -- Yes --> Skip["Continue"]
    CheckExempt -- No --> VerifyLayer["Look up crate short name in LAYERS const"]
    VerifyLayer --> InspectDeps["Inspect package dependencies"]
    
    InspectDeps --> CheckUi{"Depends on UI_CRATES and layer < 6?"}
    CheckUi -- Yes --> ReportProblem1["Push problem: depends on UI crate"]
    
    InspectDeps --> CheckStandalone{"Is STANDALONE and has workspace deps?"}
    CheckStandalone -- Yes --> ReportProblem2["Push problem: standalone crate has dep"]
    
    InspectDeps --> CheckUpward{"Depends on higher layer dl > layer?"}
    CheckUpward -- Yes --> ReportProblem3["Push problem: upward dependency violation"]
    
    ReportProblem1 --> FailCheck["Exit with Error"]
    ReportProblem2 --> FailCheck
    ReportProblem3 --> FailCheck
    CheckUi -- No --> CheckStandalone
    CheckStandalone -- No --> CheckUpward
    CheckUpward -- No --> Success["layers: ok"]
```

Sources: `[xtask/src/main.rs:41-81]`

---

## Zero-Panic Policy and Safety Standards

To ensure users never experience data loss during audio recording or mixing, SoundCraft enforces a strict zero-panic policy across all production crates [AGENTS.md:24-35]. 

### Clippy Lint Enforcement
Every production crate root enforces compiler and clippy lints to reject unsafe practices and unhandled error pathways:
```rust
#![deny(
    clippy::unwrap_used,
    clippy::expect_used,
    clippy::panic,
    clippy::unimplemented,
    clippy::todo,
    clippy::unreachable
)]
```
[AGENTS.md:33]

Furthermore, crate-wide unsafe code is forbidden (`unsafe_code = "forbid"`), with explicit, isolated exceptions made only for FFI integration plugins (`soundcraft-clap-host`, `soundcraft-vst3-host`, `soundcraft-au-host`) [AGENTS.md:26-30]. In those host crates, unsafe code is denied crate-wide except within designated `src/ffi.rs` modules, where every `unsafe` block must include an explicit `// SAFETY:` rationale comment and provide a safe `Result` API boundary [AGENTS.md:26-30].

### Audio Thread Safety Invariants
The real-time audio callback thread (`soundcraft_playback::mark_audio_thread`) operates under rigid performance rules [docs/architecture.md:64-68]:
- **No Blocking**: The audio callback must never block on mutexes, I/O, or system calls.
- **No Allocation**: Dynamic memory allocation or deallocation in steady-state rendering is prohibited.
- **No Panics**: The audio thread cannot panic; any unrecoverable error condition must be trapped or handled gracefully.

Log entries generated from the audio thread (such as stream errors or plugin processing failures) bypass immediate blocking writes by caching messages to be collected asynchronously by the UI thread logger [docs/architecture.md:64-68].

Sources: `[AGENTS.md:24-35]`, `[docs/architecture.md:64-68]`

---

## Clean-Room Implementation Rules

SoundCraft is developed under clean-room re-implementation standards to ensure legal robustness while targeting functional parity with Avid Pro Tools [AGENTS.md:12-23, ROADMAP.md:7-8].

- **Black-Box Observation**: Incumbent software may be observed via black-box testing, user interface interaction, and window-id screenshots stored exclusively under `plan/protools/screenshots/` [AGENTS.md:22].
- **Prohibited Sources**: Developers must never read, disassemble, or copy source code, binary resources, plug-ins, proprietary presets, or iconography from proprietary bundles like `/Applications/Pro Tools.app` [AGENTS.md:17, AGENTS.md:22].
- **Asset Attribution**: Every bundled image, icon, sound, or font must be original, public domain, or open-source, and must be explicitly recorded with a row in `ATTRIBUTION.md` [AGENTS.md:13-16]. Automated validation is enforced via `cargo xtask assets` [xtask/src/main.rs:86-113].

Sources: `[AGENTS.md:12-23]`, `[xtask/src/main.rs:86-113]`

---

# Page: Roadmap and Parity Tracking

# Roadmap and Parity Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/examples/parity_missing.rs](crates/ui-egui/examples/parity_missing.rs)
- [docs/file-format-parity.md](docs/file-format-parity.md)
- [docs/gaps.md](docs/gaps.md)
- [docs/hardware-parity.md](docs/hardware-parity.md)
- [docs/localization-parity.md](docs/localization-parity.md)
- [docs/parity-checklist.md](docs/parity-checklist.md)
- [docs/plugin-parity.md](docs/plugin-parity.md)
- [docs/roadmap.md](docs/roadmap.md)
- [docs/target-app-parity.md](docs/target-app-parity.md)
- [docs/ui-parity.md](docs/ui-parity.md)

</details>



## Purpose and Scope

This wiki page documents the feature and menu parity tracking architecture of SoundCraft. It explains how parity metrics are computed, how black-box menu trees are compared against the command registry, and how automated reports under `docs/*-parity.md` are generated and maintained. 

Parity tracking provides quantitative metrics on feature completeness relative to Avid Pro Tools Ultimate, structuring the engineering roadmap into concrete milestones, alpha/beta gates, and ranked gap inventories.

---

## Parity Report Generation and Architecture

Parity tracking relies on automated analysis tools embedded in the CLI and xtask infrastructure. The primary report, `docs/parity-checklist.md`, is generated by evaluating the command registry against a committed menu tree template (`crates/engine/catalog/menus.txt`) [docs/parity-checklist.md:5-6](). 

The evaluation process executes via the command-line interface command `soundcraft-cli parity --write docs/parity-checklist.md` or via the automation task runner (`cargo xtask parity`) [docs/parity-checklist.md:5](). Engine-level capabilities are verified via command registration, whereas UI-layer features (such as floating windows and AudioSuite leaves) are queried through the application control channel via `engine.parity` [docs/parity-checklist.md:7]().

```mermaid
graph TD
    A["cargo xtask parity"] --> B["soundcraft-cli parity"]
    B --> C["crates/engine/catalog/menus.txt"]
    B --> D["Command Registry"]
    E["crates/ui-egui/examples/parity_missing.rs"] --> F["soundcraft_ui_egui::menus::parity()"]
    F --> G["docs/parity-checklist.md"]
    D --> G
    C --> G
```
Sources: [docs/parity-checklist.md:3-8](), [crates/ui-egui/examples/parity_missing.rs:1-6]()

The example program `crates/ui-egui/examples/parity_missing.rs` invokes `soundcraft_ui_egui::menus::parity()` to serialize the current application-level parity summary and list missing menu items into JSON format [crates/ui-egui/examples/parity_missing.rs:1-6]().

---

## Dimension Metrics and Report Files

SoundCraft categorizes parity into several distinct tracking dimensions, each maintained as a dedicated markdown report inside the `docs/` directory. These reports establish measurable baselines for feature breadth, hardware support, file interchange, localization, and user interface fidelity.

```mermaid
graph TD
    A["docs/target-app-parity.md"] --> B["docs/gaps.md"]
    A --> C["docs/parity-checklist.md"]
    A --> D["docs/plugin-parity.md"]
    A --> E["docs/file-format-parity.md"]
    A --> F["docs/hardware-parity.md"]
    A --> G["docs/ui-parity.md"]
    A --> H["docs/localization-parity.md"]
    D --> I["crates/dsp/src/plugins"]
    E --> J["crates/audio-io"]
    F --> K["crates/playback"]
    G --> L["crates/ui-egui/src"]
```
Sources: [docs/target-app-parity.md:1-11](), [docs/plugin-parity.md:1-12](), [docs/file-format-parity.md:1-10](), [docs/hardware-parity.md:1-8](), [docs/ui-parity.md:1-9](), [docs/localization-parity.md:1-9]()

### Summary of Parity Dimensions

| Report File | Domain | Key Code Sources | Metrics Tracked |
| :--- | :--- | :--- | :--- |
| `docs/plugin-parity.md` | Built-in DSP & Third-Party Hosting | `crates/dsp/src/plugins` [docs/plugin-parity.md:12]() | Built-in processor breadth (~40%), CLAP/VST3/AU hosting capabilities |
| `docs/file-format-parity.md` | Sessions, Audio, MIDI, Video Formats | `crates/audio-io`, `crates/engine/src/cmd/file.rs` [docs/file-format-parity.md:5-9]() | WAV/BWF/FLAC support, `.scraft` persistence, missing AAF/OMF interchange |
| `docs/hardware-parity.md` | Audio Interfaces, MIDI, Control Surfaces | `crates/playback` (cpal) [docs/hardware-parity.md:6-7]() | Driver API integration, buffer size selection, device routing |
| `docs/ui-parity.md` | Interaction, Tools, Windows | `crates/ui-egui/src`, `crates/model/src/session.rs` [docs/ui-parity.md:5-8]() | Edit/Mix windows, editing tools (Trim, Selector, Grabber), shortcuts |
| `docs/localization-parity.md` | Multi-language UI support | Rust string literals in `crates/engine/src/cmd/*` [docs/localization-parity.md:5-8]() | Translation coverage across target languages (English vs. 8 localized sets) |

Sources: [docs/plugin-parity.md:1-30](), [docs/file-format-parity.md:1-50](), [docs/hardware-parity.md:1-30](), [docs/ui-parity.md:1-35](), [docs/localization-parity.md:1-20]()

---

## Roadmap, Gaps, and Alpha/Beta Gates

The forward-looking roadmap is governed by `docs/roadmap.md`, `docs/gaps.md`, and `docs/target-app-parity.md` [docs/roadmap.md:1-10](). Gaps are ranked numerically (`G-01` through `G-22`) based on how severely they block professional workflows [docs/gaps.md:1-15]().

### The Alpha Gate

SoundCraft enforces a strict core-workflow gate defined in `docs/roadmap.md` [docs/roadmap.md:18-23](). If any core workflow fails end-to-end evaluation on the primary platform (macOS), the system classification remains **pre-alpha** [docs/roadmap.md:20-23]().

```mermaid
graph TD
    A["Core Workflows Check"] --> B{{"All Core Workflows Pass?"}}
    B -- "No" --> C["Status: Pre-Alpha (docs/roadmap.md)"]
    B -- "Yes" --> D["Status: Alpha / Beta Milestones"]
    C --> E["G-01: Audio Device/Buffer Selection"]
    C --> F["G-02: MIDI Device Input/Output"]
    C --> G["G-03: Session Interchange (AAF/OMF)"]
```
Sources: [docs/roadmap.md:18-34](), [docs/gaps.md:18-20]()

### Effort Calibration and Milestones

Effort metrics are calculated in Opus 5.5 agent-hours, calibrated against historical pull request throughput (approx. 200–300 tested lines per agent-hour) [docs/target-app-parity.md:22-36](). Milestones `M0` through `M17` segment development from foundational domain architecture through hardware integration, synchronization, localization, and immersive delivery [docs/roadmap.md:40-56]().

Sources: [docs/roadmap.md:36-56](), [docs/target-app-parity.md:20-43]()

---

# Page: Core Domain Model and Time

# Core Domain Model and Time

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/model/src/lib.rs](crates/model/src/lib.rs)
- [crates/model/src/mixer.rs](crates/model/src/mixer.rs)
- [crates/model/src/session.rs](crates/model/src/session.rs)

</details>



This section provides a high-level overview of the core domain model and timebase infrastructure in SoundCraft. The core domain represents the DAW session state as pure, serializable data, while the timebase manages musical and absolute time coordinates (`crates/model`, `crates/time`). 

For deep technical details on specific subsystems, refer to the child pages:
- [Session Document Model](#2.1) — Session, tracks, clips, sources, markers, automation, IDs, and serialization in `soundcraft-model`.
- [Timebase, MIDI and Audio I/O Primitives](#2.2) — `soundcraft-time` tempo/meter maps, MIDI SMF handling, and audio decoding/encoding formats.

---

## 2.1. Session Document Model

The session document model (`soundcraft-model`) defines the complete, pure-data representation of a SoundCraft project. A [`Session`] structure [crates/model/src/session.rs:1]() contains track lists, playlists of clips, mixer routing, automation lanes, markers, and edit window state settings [`EditState`] [crates/model/src/session.rs:152-207] without depending on any real-time audio threads or UI state.

Audio sample data is decoupled from the document tree via a [`SourcePool`] containing shared buffers behind reference-counted pointers (`Arc`), making cloning the session cheap for undo/redo operations [crates/model/src/lib.rs:3-5]. Mixer routing configurations [`Mixer`], channel channel formats [`ChannelFormat`], and strip states (`INSERT_SLOTS`, `SEND_SLOTS`) are strictly structured to mirror professional DAW mixing consoles [crates/model/src/mixer.rs:1-42].

For full implementation details, see [Session Document Model](#2.1).

**Sources:**
- `crates/model/src/lib.rs:1-30`
- `crates/model/src/session.rs:1-208`
- `crates/model/src/mixer.rs:1-42`

---

## 2.2. Timebase, MIDI and Audio I/O Primitives

SoundCraft relies on precise temporal mapping to synchronize audio playback, MIDI events, automation points, and timeline rendering. The timebase layer handles conversions between musical time (bars, beats, ticks) and absolute time (samples, seconds, SMPTE frame rates) via [`TempoMap`] and grid quantization values [crates/model/src/lib.rs:29].

Alongside time calculations, supporting crates manage Standard MIDI Files (SMF) parsing and audio stream container decoding/encoding. These primitives ensure consistent time representations across the audio rendering engine, editor canvas, and external control surfaces.

For full implementation details, see [Timebase, MIDI and Audio I/O Primitives](#2.2).

**Sources:**
- `crates/model/src/lib.rs:1-30`

---

## 2.3. Core Domain Entity Relationships

The following diagram bridges the natural language concepts of a project session to the concrete Rust structs and code entities defined across `soundcraft-model` and `soundcraft-time`.

```mermaid
classDiagram
    class Session {
        +Vec[TrackId] tracks
        +Mixer mixer
        +SourcePool source_pool
        +TempoMap tempo_map
        +EditState edit_state
    }

    class Track {
        +TrackId id
        +TrackKind kind
        +Playlist playlist
    }

    class Playlist {
        +Vec[ClipId] clips
    }

    class Clip {
        +ClipId id
        +ClipContent content
        +Range range
    }

    class SourcePool {
        +BTreeMap[SourceId, Source] sources
    }

    class Mixer {
        +BTreeMap[BusId, Bus] buses
        +BTreeMap[TrackId, InsertSlot] inserts
    }

    Session --> Track : "tracks"
    Session --> SourcePool : "source_pool"
    Session --> Mixer : "mixer"
    Track --> Playlist : "playlist"
    Playlist --> Clip : "clips"
    SourcePool --> SourceId : "references"
```
*Figure 2.1: High-level structural containment of the `Session` entity in `soundcraft-model`.*

**Sources:**
- `crates/model/src/lib.rs:1-30`
- `crates/model/src/session.rs:1-208`

---

# Page: Session Document Model

# Session Document Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/model/src/b64.rs](crates/model/src/b64.rs)
- [crates/model/src/mixer.rs](crates/model/src/mixer.rs)
- [crates/model/src/session.rs](crates/model/src/session.rs)
- [crates/model/src/source.rs](crates/model/src/source.rs)
- [crates/model/src/track.rs](crates/model/src/track.rs)

</details>



## Purpose and Scope

The `soundcraft-model` crate defines the core document model for SoundCraft sessions. It represents the entire session document state (`Session`), including tracks, playlists, clips, audio/video sources, mixer configurations, automation lanes, edit states, and session-wide settings. This model is designed for zero-panic robustness, serialization via `serde` to the native `.scraft` session format [crates/model/src/session.rs:10](), and clean separation from engine execution and UI rendering.

Sources: [crates/model/src/session.rs:1-12]()

---

## Session and Edit State Architecture

The top-level session document encapsulates the timeline, track hierarchy, routing buses, media pools, markers, and editor workspace state. The workspace state is managed via `EditState` [crates/model/src/session.rs:152-207](), which tracks the active edit tool (`Tool`) [crates/model/src/session.rs:68-120](), edit mode (`EditMode`) [crates/model/src/session.rs:31-66](), grid values, timeline selections, playhead position, and arbitrary session-scoped view flags and numeric parameters.

```mermaid
graph TD
    Session["Session"] --> EditState["EditState"]
    Session --> Tracks["Vec<Track>"]
    Session --> Buses["Vec<Bus>"]
    Session --> SourcePool["SourcePool"]
    EditState --> Tool["Tool"]
    EditState --> EditMode["EditMode"]
    EditState --> ZoomState["ZoomState"]
    Tracks --> Playlist["Playlist"]
    Playlist --> Clip["Clip"]

    sub5["Code Entities"]
    style sub5 fill:none,stroke:none
```

Sources: [crates/model/src/session.rs:1-208]()

---

## Tracks, Playlists, and Mixer Integration

Tracks in SoundCraft support multiple categories (`TrackKind`) ranging from standard audio and instrument tracks to auxiliary inputs, VCA masters, routing folders, and video tracks [crates/model/src/track.rs:6-20](). Each track that holds timeline content manages an active `Playlist`, which contains an ordered collection of non-overlapping clips [crates/model/src/track.rs:158-164]().

Track audio routing and signal processing are governed by `Mixer`, which provides insert slots, send slots, panning, fader gain, and mute/solo states [crates/model/src/mixer.rs:1-8]() across various channel formats (`ChannelFormat`) from Mono up to high-order Ambisonics and Dolby Atmos layouts [crates/model/src/mixer.rs:10-42]().

```mermaid
graph TD
    Track["Track"] --> TrackKind["TrackKind"]
    Track --> ChannelFormat["ChannelFormat"]
    Track --> Playlist["Playlist"]
    Track --> Mixer["Mixer"]
    Mixer --> Inserts["INSERT_SLOTS (10)"]
    Mixer --> Sends["SEND_SLOTS (10)"]
    Playlist --> Clip["Clip"]

    sub6["Code Entities"]
    style sub6 fill:none,stroke:none
```

Sources: [crates/model/src/mixer.rs:1-42](), [crates/model/src/track.rs:6-212]()

---

## Sources and Media Management

Audio files and referenced video assets are managed separately from timeline clips. Audio media is indexed in the `SourcePool` via `SourceId`, linking metadata (sample rate, channel count, BWF timestamps) to decoded audio buffers and waveform peak overviews (`SourceAudio`) [crates/model/src/source.rs:9-107](). Video tracks reference external media files through `VideoSource` entries without duplicating raw frame data in the session file [crates/model/src/source.rs:30-56]().

Sources: [crates/model/src/source.rs:1-107]()

---

## Serialization, Identifiers, and Base64 Blob Handling

Session persistence relies on `serde`-derived JSON serialization to `.scraft` files. Opaque plugin states and binary configuration chunks are encoded using standard RFC 4648 base64 (`crates/model/src/b64.rs`), with strict validation rules rejecting malformed padding, invalid characters, whitespace, and payloads exceeding `MAX_DECODED_BYTES` (64 MiB) to guard against hostile input [crates/model/src/b64.rs:1-58]().

Sources: [crates/model/src/b64.rs:1-58]()

---

# Page: Timebase, MIDI and Audio I/O Primitives

# Timebase, MIDI and Audio I/O Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/audio-io/src/lib.rs](crates/audio-io/src/lib.rs)
- [crates/audio-io/src/wav.rs](crates/audio-io/src/wav.rs)
- [crates/audio-io/tests/encode_format.rs](crates/audio-io/tests/encode_format.rs)
- [crates/audio-io/tests/roundtrip.rs](crates/audio-io/tests/roundtrip.rs)
- [crates/automation/tests/agent_tasks.rs](crates/automation/tests/agent_tasks.rs)
- [crates/dsp/src/pan.rs](crates/dsp/src/pan.rs)
- [crates/engine/src/cmd/file.rs](crates/engine/src/cmd/file.rs)
- [crates/engine/src/io.rs](crates/engine/src/io.rs)

</details>



## Purpose and Scope
This section details the low-level data structures and processing primitives for time management (`soundcraft-time`), MIDI event handling (`soundcraft-midi`), and audio file ingestion/rendering (`soundcraft-audio-io`). These components provide the foundational numerical and format-handling infrastructure used by `soundcraft-model` and `soundcraft-engine`.

---

## 1. Timebase and Tempo/Meter Maps (`soundcraft-time`)
The timebase domain manages conversions between physical sample positions (`Samples`), absolute time (`seconds`), and musical grid positions (bars, beats, ticks). 

- `SampleRate`: Represents the audio sampling frequency in Hz (e.g., 44,100, 48,000, 96,000) [crates/engine/src/cmd/file.rs:7]().
- `Samples`: A 64-bit integer type representing discrete audio frame offsets from session start [crates/engine/src/io.rs:7]().
- `Range`: Encapsulates a span of time or frames with a start and end `Samples` coordinate [crates/engine/src/io.rs:7]().

```mermaid
graph TD
    subcode["soundcraft-time Domain"]
    A["Samples (u64)"] -->|Tempo Map| B["Musical Time (Bars/Beats)"]
    A -->|SampleRate| C["Absolute Time (Seconds)"]
    
    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Diagram 1: Timebase Transformation Flow*

**Sources:** `[crates/engine/src/cmd/file.rs:7]`, `[crates/engine/src/io.rs:7]`

---

## 2. MIDI and Standard MIDI File Handling (`soundcraft-midi`)
The MIDI subsystem handles Standard MIDI Files (SMF) format 0 and format 1 parsing, event serialization, and synchronization with the tempo map.

- **Import/Export Integration**: MIDI files are ingested via byte streams, translating tempo events and note messages into engine command structures [crates/engine/src/file.rs:59-65]().
- **Event Representation**: Handles note-on/off, control change (CC), pitch bend, and system exclusive messages mapped to clip event pools.

```mermaid
graph TD
    CodeSpace["Code Entity Space: file.rs & io.rs"]
    A["std::fs::read(path)"_] -->|Bytes| B["import_midi_bytes(e, bytes, at, tempo_map)"_]
    B -->|SMF Parser| C["soundcraft-midi Events"]
    C -->|Session Mut| D["Clip Event Pool"]

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Diagram 2: MIDI Ingestion Data Flow to Code Entities*

**Sources:** `[crates/engine/src/cmd/file.rs:59-65]`

---

## 3. Audio I/O Decoding and Encoding Formats (`soundcraft-audio-io`)
The `soundcraft-audio-io` crate handles zero-filesystem-access decoding and encoding of audio files, making it fully compatible with WebAssembly (`wasm32`) targets [crates/audio-io/src/lib.rs:3]().

### Key Data Structures and Functions
- `FileFormat`: Enum designating container types such as `Wav`, `Aiff`, `Flac`, `Mp3`, `Ogg`, `Aac`, `Alac`, `Caf`, and `Other` [crates/audio-io/src/lib.rs:45-56]().
- `SampleFormat`: Defines stored sample types like `Int16`, `Int24`, `Int32`, `Float32`, `Float64`, and `Compressed` [crates/audio-io/src/lib.rs:59-69]().
- `BwfInfo`: Broadcast Wave (`bext`) metadata containing description, originator, time reference sample counts, and origination timestamps [crates/audio-io/src/lib.rs:71-83]().
- `AudioBuffer`: Interleaved or multi-channel sample container carrying sample rates and frame counts [crates/audio-io/src/buffer.rs]().
- `detect_format`: Identifies container formats using magic bytes or extension hints [crates/audio-io/src/lib.rs:195-198]().
- `decode` / `encode`: Core routines for converting raw byte arrays to/from `AudioBuffer` instances [crates/audio-io/src/lib.rs:5-10]().

```mermaid
graph TD
    CodeSpace["Code Entity Space: audio-io & engine/io.rs"]
    A["Raw File Bytes"] -->|detect_format()| B["FileFormat (Wav/Flac/Aiff)"]
    B -->|decode()| C["AudioBuffer & AudioInfo"]
    C -->|add_source()| D["Session Source Pool"]
    D -->|import_audio_bytes()| E["Track Playlist Placement"]

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Diagram 3: Audio Ingestion and Source Registry Architecture*

**Sources:** `[crates/audio-io/src/lib.rs:1-122]`, `[crates/engine/src/io.rs:15-66]`

---

# Page: Engine and Command System

# Engine and Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dsp/src/lib.rs](crates/dsp/src/lib.rs)
- [crates/dsp/src/pitch_detect.rs](crates/dsp/src/pitch_detect.rs)
- [crates/engine/src/cmd/audio_midi.rs](crates/engine/src/cmd/audio_midi.rs)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/demo.rs](crates/engine/src/demo.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/tests/session_transport.rs](crates/engine/tests/session_transport.rs)

</details>



The `soundcraft-engine` crate (`crates/engine/src/lib.rs`) provides the core application logic, command execution engine, undo/redo history management, session document state via copy-on-write semantics, and transport coordination for SoundCraft `[crates/engine/src/lib.rs:1-5]()`. Every user-visible action, menu item, keyboard shortcut, CLI command, JSON control channel request, and Model Context Protocol (MCP) task is routed through a uniform command registry [`crates/engine/src/lib.rs:3-5]()`.

```mermaid
title "Command Dispatch and Session Ownership Architecture"

graph TD
    UI["ui-egui"] -->|dispatch| Engine["Engine (crates/engine/src/lib.rs)"]
    CLI["soundcraft-cli"] -->|dispatch| Engine
    MCP["soundcraft-automation"] -->|dispatch| Engine
    
    Engine -->|looks up| Catalog["command_specs() (crates/engine/src/cmd/mod.rs)"]
    Catalog -->|returns| Spec["CommandSpec (crates/engine/src/cmd/mod.rs)"]
    Spec -->|runs handler| Handler["Run fn(&mut Engine, &Value)"]
    Handler -->|mutates COW doc| Session["Arc<Session> (crates/engine/src/lib.rs)"]
    Handler -->|pushes undo| History["HistoryEntry (crates/engine/src/lib.rs)"]

    subpair1["Engine struct"] -.->|owns| Session
    subpair2["CommandSpec struct"] -.->|defines| Spec
```
Sources: `crates/engine/src/lib.rs:98-118`, `crates/engine/src/cmd/mod.rs:41-95`, `crates/engine/src/cmd/mod.rs:97-129`

---

## 3.1. Command Catalog and Dispatch

The engine relies on a comprehensive catalog of commands defined across dedicated submodules in `crates/engine/src/cmd/` [crates/engine/src/cmd/mod.rs:1-36]. Each command is registered via [`CommandSpec`](crates/engine/src/cmd/mod.rs:41-54), specifying its unique identifier, human-readable label, menu path, keyboard shortcut, parameter schema description, enablement predicate (`Enabled`), execution handler (`Run`), and journaling/undo behavior `[crates/engine/src/cmd/mod.rs:42-54]()`.

Commands are aggregated into a global static array using `OnceLock` in [`command_specs`](crates/engine/src/cmd/mod.rs:97-129). This allows external control surfaces and the UI to inspect all available actions, query parameter schemas, and verify enablement rules dynamically without hardcoding menu structures `[crates/engine/src/cmd/mod.rs:68-81]()`.

For full details on registration macros, parameter validation utilities (`f64_or`, `str_param`, `track_param`), and introspection APIs, see [Command Catalog and Dispatch](#3.1).

```mermaid
title "Command Definition and Lookup Flow"

graph LR
    SubMod["Submodules (e.g. edit.rs, track.rs)"] -->|returns Vec<CommandSpec>| Specs["command_specs() (crates/engine/src/cmd/mod.rs)"]
    Specs -->|OnceLock cache| GlobalCatalog["Static Command Registry"]
    GlobalCatalog -->|find_command(id)| CmdSpec["CommandSpec (crates/engine/src/cmd/mod.rs)"]
    CmdSpec -->|enabled(Engine)| EnableCheck["Result<(), String>"]
    CmdSpec -->|run(Engine, Value)| RunExec["Result<Value, EngineError>"]
```
Sources: `crates/engine/src/cmd/mod.rs:1-36`, `crates/engine/src/cmd/mod.rs:41-81`, `crates/engine/src/cmd/mod.rs:97-133`

Sources: `crates/engine/src/cmd/mod.rs:1-133`, `crates/engine/src/lib.rs:1-5`

---

## 3.2. Editing Commands

Editing operations encompass track creation/deletion, clip manipulation (split, trim, move, copy, paste), mixing adjustments (volume, pan, mutes, solos, plugin inserts), instrument configuration, and MIDI/event editing `[crates/engine/src/cmd/mod.rs:9-35]()`. 

The engine implements copy-on-write (`Arc<Session>`) snapshotting [crates/engine/src/lib.rs:5], making undo and redo operations extremely lightweight `[crates/engine/src/lib.rs:180-215]()`. When a command executes, the previous session document state is pushed to the `undo` history stack (`HistoryEntry`) along with an undo label `[crates/engine/src/lib.rs:92-118]()`. Selection states, clipboard buffers (`Clipboard`), and undo coalescing keys (`merge_key`) are managed atomically during command execution `[crates/engine/src/lib.rs:78-118]()`.

For details on specific command categories, selection semantics, and undo grouping behavior, see [Editing Commands](#3.2).

Sources: `crates/engine/src/lib.rs:1-118`, `crates/engine/src/lib.rs:180-215`, `crates/engine/src/cmd/mod.rs:9-35`

---

## 3.3. Session File I/O, Import and Bounce

Session documents are persisted via `.scraft` files. The engine handles session serialization and deserialization, media asset importing, stem/mix bouncing, consolidation of fragmented audio clips, track committing (rendering virtual instruments and heavy plugin chains to audio), and live recording capture plumbing `[crates/engine/src/lib.rs:110]`.

The transport state and audio routing graphs are synchronized with file operations, ensuring that opening or replacing a session cleanly resets transport queues via `TransportRequest::ResetSession` without leaking stale playback state [crates/engine/src/lib.rs:53-68, crates/engine/tests/session_transport.rs:7-18].

For complete documentation on file formats, bounce options, and media asset management, see [Session File I/O, Import and Bounce](#3.3).

Sources: `crates/engine/src/lib.rs:53-171`, `crates/engine/tests/session_transport.rs:6-30`

---

## 3.4. Engine Testing and Robustness

To maintain a zero-crash policy, the engine and its command handlers undergo rigorous automated testing. This includes property-based testing for random edit sequences, fuzzing with hostile or out-of-range parameters and malformed session files, health-check commands (`health.rs`), and strict panic-free annotations (`#![deny(clippy::panic, clippy::unwrap_used)]`) `[crates/engine/src/lib.rs:6]()`.

Test suites verify that unexpected parameter values, division by zero, or missing tracks result in structured `EngineError` responses rather than panics or undefined behavior `[crates/engine/src/lib.rs:33-51, crates/engine/tests/session_transport.rs:21-30]` (e.g., failed session creation preserving existing transport state `[crates/engine/tests/session_transport.rs:20-30]()`).

For details on test harnesses, property test strategies, and health validation commands, see [Engine Testing and Robustness](#3.4).

Sources: `crates/engine/src/lib.rs:1-51`, `crates/engine/tests/session_transport.rs:20-30`

---

# Page: Command Catalog and Dispatch

# Command Catalog and Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contributors/people.toml](contributors/people.toml)
- [crates/dsp/src/lib.rs](crates/dsp/src/lib.rs)
- [crates/dsp/src/pitch_detect.rs](crates/dsp/src/pitch_detect.rs)
- [crates/engine/src/catalog.rs](crates/engine/src/catalog.rs)
- [crates/engine/src/catalog_more.rs](crates/engine/src/catalog_more.rs)
- [crates/engine/src/clip_group_file.rs](crates/engine/src/clip_group_file.rs)
- [crates/engine/src/cmd/audio_midi.rs](crates/engine/src/cmd/audio_midi.rs)
- [crates/engine/src/cmd/edit.rs](crates/engine/src/cmd/edit.rs)
- [crates/engine/src/cmd/edit_more.rs](crates/engine/src/cmd/edit_more.rs)
- [crates/engine/src/cmd/event_more.rs](crates/engine/src/cmd/event_more.rs)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/demo.rs](crates/engine/src/demo.rs)
- [crates/engine/src/inspect.rs](crates/engine/src/inspect.rs)
- [crates/engine/src/score.rs](crates/engine/src/score.rs)
- [docs/mcp.md](docs/mcp.md)

</details>



## Purpose and Scope
This page details the command registry, catalog structure, and dispatch architecture of `soundcraft-engine`. It covers `CommandSpec` definitions, modular subcommand registration across menu domains (`crates/engine/src/cmd/mod.rs`), feature parity mapping (`crates/engine/src/catalog.rs`), parameter parsing utilities, and the JSON inspection API (`crates/engine/src/inspect.rs`) utilized by the Model Context Protocol (MCP) and UI layers.

---

## 1. Command Specification Structure (`CommandSpec`)
The core unit of engine functionality is the `CommandSpec` struct defined in `crates/engine/src/cmd/mod.rs:42-54`. Each command encapsulates metadata, enablement logic, a execution handler (`Run`), and undo/journaling flags.

```rust
pub struct CommandSpec {
    pub id: &'static str,
    pub label: &'static str,
    pub menu: &'static [&'static str],
    pub shortcut: Option<&'static str>,
    pub params: &'static str,
    pub enabled: Enabled,
    pub run: Run,
    pub journal: bool,
    pub undoable: bool,
}
```[crates/engine/src/cmd/mod.rs:42-54]

Commands are instantiated using the `cmd!` macro [crates/engine/src/cmd/mod.rs:85-95], which supports standard, `query`, and `noundo` variants. The serializable counterpart `CommandInfo` [crates/engine/src/cmd/mod.rs:58-66] is exposed to clients via discovery APIs.

Sources: `[crates/engine/src/cmd/mod.rs:37-81]()`

---

## 2. Catalog Registration and Modular Submodules
Commands are organized into submodules under `crates/engine/src/cmd/` (e.g., `edit.rs`, `mix.rs`, `transport.rs`, `file.rs`), each exposing a `specs() -> Vec<CommandSpec>` function [crates/engine/src/cmd/mod.rs:9-36]. The global registry aggregates these vectors using a thread-safe `OnceLock` inside `command_specs()` [crates/engine/src/cmd/mod.rs:97-129].

Feature parity with standard DAW workflows is tracked via `crates/engine/src/catalog.rs`, which matches menu strings defined in `MENUS` against registered commands or explicit overrides in `ALIASES` [crates/engine/src/catalog.rs:11-66].

```mermaid
graph TD
    subgraph Natural Language Space
        N1["Menu: File > Open > Session..."]
        N2["Menu: Edit > Undo"]
        N3["Menu: Edit > Cut"]
    end

    subgraph Code Entity Space
        C1["crates/engine/src/catalog.rs::ALIASES"] -->|maps to| C2["session.open"]
        C3["crates/engine/src/cmd/edit.rs::specs()"] -->|registers| C4["edit.undo"]
        C5["crates/engine/src/cmd/edit.rs::specs()"] -->|registers| C6["edit.cut"]
    end

    N1 -.->|Aliased| C2
    N2 -.->|Matched via label/menu| C4
    N3 -.->|Matched via label/menu| C6

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Bridging Natural Language Menu Items to Engine `CommandSpec` Entities.*

Sources: `[crates/engine/src/cmd/mod.rs:97-129]`, `[crates/engine/src/catalog.rs:11-80]()`

---

## 3. Parameter Schemas and Enablement Guards
Before a command executes, its `enabled` callback (`type Enabled = fn(&Engine) -> Result<(), String>`) determines availability [crates/engine/src/cmd/mod.rs:38-39]. Common guards include:
- `always`: Unconditionally enabled [crates/engine/src/cmd/mod.rs:137-139].
- `has_tracks`: Requires at least one track in the session [crates/engine/src/cmd/mod.rs:141-143].
- `has_selection`: Requires selected tracks or clips [crates/engine/src/cmd/mod.rs:145-148].
- `can_undo` / `can_redo`: Checks state of the command history stack [crates/engine/src/cmd/mod.rs:159-165].

Parameter extraction helpers safely parse JSON `serde_json::Value` arguments into primitive types with fallbacks or structured errors via `bad()`:
- `f64_or`, `f32_or`, `i64_or`, `bool_or`, `str_param` [crates/engine/src/cmd/mod.rs:177-195]
- `track_param`: Resolves tracks by numeric identifier or string name [crates/engine/src/cmd/mod.rs:198-201]

Sources: `[crates/engine/src/cmd/mod.rs:135-201]()`

---

## 4. Execution, Dispatch, and MCP Bridge
Execution is driven by the `Run` function pointer type (`fn(&mut Engine, &Value) -> Result<Value>`) [crates/engine/src/cmd/mod.rs:37]. When executed through MCP tools or internal UI dispatch:
1. The command identifier is looked up using `find_command(id)` [crates/engine/src/cmd/mod.rs:131-133].
2. The `enabled` guard is evaluated; if it fails, an error is returned.
3. The command modifies session state. If `undoable` is true and `journal` permits, state changes are pushed to the undo stack.
4. Results are returned as a JSON `serde_json::Value`.

```mermaid
graph TD
    subgraph Natural Language Space / MCP Client
        M1["Tool: list_commands"]
        M2["Tool: execute (id, params)"]
        M3["Tool: batch"]
    end

    subgraph Code Entity Space
        E1["crates/engine/src/cmd/mod.rs::find_command"] --> E2["CommandSpec.enabled"]
        E2 -->|Ok| E3["CommandSpec.run(&mut Engine, &Value)"]
        E3 --> E4["soundcraft_model::Session mutations"]
        E3 --> E5["crates/engine/src/inspect.rs"]
    end

    M1 -.->|queries registry| E1
    M2 -.->|dispatches command| E1
    M3 -.->|sequential execution| E2

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: MCP Tool Requests Flowing to Engine Command Dispatch and Mutation.*

Sources: `[docs/mcp.md:19-32]`, `[crates/engine/src/cmd/mod.rs:37-133]()`

---

## 5. Inspection API
To allow AI agents and automated testing frameworks to verify execution outcomes without relying on UI screenshots, `crates/engine/src/inspect.rs` provides comprehensive JSON snapshot generators.

Key inspection routines include:
- `inspect::session(e: &Engine, full: bool)`: Returns a detailed view of session metadata, sample rate, tempo maps, track configurations (volume, pan, routing, plugins, automation points), markers, and edit selection [crates/engine/src/inspect.rs:73-92].
- `inspect::track(e: &Engine, t: TrackId)`: Returns full properties and clip lists for a specific track [crates/engine/src/inspect.rs:94-96].
- `inspect::clip(e: &Engine, id: ClipId)`: Returns audio/MIDI/video clip attributes, fade boundaries, and note sequences [crates/engine/src/inspect.rs:98-107].
- `inspect::session_text(e: &Engine)`: Formats a plain-text session report equivalent to Pro Tools' *Export Session Info as Text* [crates/engine/src/inspect.rs:109-148].

Sources: `[crates/engine/src/inspect.rs:1-148]()`

---

# Page: Editing Commands

# Editing Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/clip.rs](crates/engine/src/cmd/clip.rs)
- [crates/engine/src/cmd/clip_more.rs](crates/engine/src/cmd/clip_more.rs)
- [crates/engine/src/cmd/instrument.rs](crates/engine/src/cmd/instrument.rs)
- [crates/engine/src/cmd/mix.rs](crates/engine/src/cmd/mix.rs)
- [crates/engine/src/cmd/track_more.rs](crates/engine/src/cmd/track_more.rs)
- [crates/engine/src/edit.rs](crates/engine/src/edit.rs)
- [crates/ui-egui/src/palette.rs](crates/ui-egui/src/palette.rs)
- [crates/ui-egui/src/shortcuts.rs](crates/ui-egui/src/shortcuts.rs)
- [crates/ui-egui/tests/clip_gain_fader.rs](crates/ui-egui/tests/clip_gain_fader.rs)
- [crates/ui-egui/tests/shortcuts.rs](crates/ui-egui/tests/shortcuts.rs)

</details>



## Purpose and Scope
This page details the command execution infrastructure, selection semantics, undo handling, and specific command categories within the `soundcraft-engine` crate and its user interface bindings in `soundcraft-ui-egui`. It covers the implementation of edit operations, playlist manipulation algorithms, clip modifications, track management, mixing controls, instrument assignments, and event/automation commands.

---

## 1. Command Dispatch and Execution Architecture
Commands in SoundCraft originate from user interactions, menu selections, keyboard shortcuts, or the command palette. These actions translate into JSON payloads and are dispatched to the engine via `SoundApp::run` or `Engine::execute`.

Keyboard shortcuts are parsed and matched against command registry specifications in `crates/ui-egui/src/shortcuts.rs` [crates/ui-egui/src/shortcuts.rs:9-86](). The command palette (`crates/ui-egui/src/palette.rs`) provides fuzzy subsequence matching to filter across all engine and UI command specs [crates/ui-egui/src/palette.rs:33-60]().

### Diagram: Command Dispatch Flow
```mermaid
graph TD
    UserEvent["User Input / Shortcut"] --> ShortcutHandle["soundcraft_ui_egui::shortcuts::handle"]
    UserEvent --> PaletteShow["soundcraft_ui_egui::palette::show"]
    ShortcutHandle --> FindCommand["soundcraft_engine::command_specs()"]
    PaletteShow --> RunID["SoundApp::run() / invoke_menu()"]
    FindCommand --> RunID
    RunID --> EngineExecute["soundcraft_engine::Engine::execute()"]
    EngineExecute --> CmdModule["crates/engine/src/cmd/..."]
    CmdModule --> SessionModel["soundcraft_model::Session"]
```
*Sources: `crates/ui-egui/src/shortcuts.rs:57-86](), `crates/ui-egui/src/palette.rs:61-120]()`

---

## 2. Selection and Undo Semantics
Most editing commands operate implicitly or explicitly on the active selection state stored within `Session` (`Session::edit`), such as `selected_clips`, `selected_tracks`, and edit cursor markers [crates/engine/src/cmd/clip.rs:9-104](). 

- **Undo/Redo**: Mutating operations recorded through `Engine` maintain an undo stack. For instance, testing of clip gain fader dragging and shortcut adjustments confirm that changes can be rolled back via `"edit.undo"` [crates/ui-egui/tests/clip_gain_fader.rs:51-53](), [crates/ui-egui/tests/shortcuts.rs:11-26]().
- **Parameter Extraction**: Helper functions inside `crates/engine/src/cmd/` extract parameters like `clip_ids_param`, `tracks_required`, and `position_param` from incoming JSON payload values to validate session state before executing mutations [crates/engine/src/cmd/clip.rs:24-38]().

---

## 3. Catalog of Editing Domains

### 3.1 Edit and Time Operations
Playlist editing algorithms reside in `crates/engine/src/edit.rs`, separated from the command dispatch layer. They enforce rules where clips on a playlist are sorted and non-overlapping, except during exact crossfades [crates/engine/src/edit.rs:1-8]().

Key spatial editing functions include:
- `split_clip()`: Splits a audio or MIDI clip at a given absolute sample position (`Samples`), updating note and controller boundaries for MIDI streams [crates/engine/src/edit.rs:28-53]().
- `clear_range()`: Removes material within a `Range`, optionally rippling later clips left when shuffle mode is active [crates/engine/src/edit.rs:106-134]().
- `paste()`: Inserts a series of clips at a target sample index, handling overlap resolution or shuffle displacement [crates/engine/src/edit.rs:160-181]().

### Diagram: Playlist Editing Dataflow
```mermaid
graph TD
    CallClear["edit::clear_range"] --> SeparateStart["edit::separate_at (start)"]
    SeparateStart --> SeparateEnd["edit::separate_at (end)"]
    SeparateEnd --> RetainClips["Filter Playlist Clips"]
    RetainClips --> ShuffleCheck{Shuffle Mode?}
    ShuffleCheck -->|Yes| RippleLeft["Shift Subsequent Clips Left"]
    ShuffleCheck -->|No| SortPl["Playlist::sort()"]
    RippleLeft --> SortPl
```
*Sources: `crates/engine/src/edit.rs:106-134]()`

### 3.2 Clip Commands
Clip-level modifications are defined in `crates/engine/src/cmd/clip.rs` and `crates/engine/src/cmd/clip_more.rs`. They include lock flags, grouping, ratings, and gain processing:
- `clip.edit_lock` and `clip.time_lock`: Toggle mutability flags on selected clips [crates/engine/src/cmd/clip.rs:9-20]().
- `clip.group` and `clip.ungroup`: Associates multiple clips under a shared group ID (`Session::alloc`) [crates/engine/src/cmd/clip.rs:34-57]().
- `clip.gain`: Adjusts static gain in dB or applies gain automation envelopes [crates/engine/src/cmd/clip.rs:70-93]().
- `clip.unloop`: Unrolls or flattens chained loop repetitions [crates/engine/src/cmd/clip_more.rs:133-173]().

### 3.3 Track and Instrument Commands
Advanced track operations and routing transforms are handled in `crates/engine/src/cmd/track_more.rs` and `crates/engine/src/cmd/instrument.rs`.
- `mix.instrument`: Assigns a software instrument plugin (built-in, CLAP, VST3, or AU) to an `Instrument` track, populating default parameter maps [crates/engine/src/cmd/instrument.rs:11-40]().
- `track.convert_aux_to_folder`: Transforms auxiliary inputs into routing folders [crates/engine/src/cmd/track_more.rs:43-51]().
- `track.coalesce_trim` / `track.coalesce_vca`: Folds temporary trim and VCA automation layers into primary volume automation paths [crates/engine/src/cmd/track_more.rs:135-151]().

### 3.4 Mix and Automation Commands
Mixer strips, inserts, sends, and automation parameters are governed by `crates/engine/src/cmd/mix.rs`:
- `mix.volume` and `mix.pan`: Adjust track gain levels (-144dB to +12dB) and stereo/surround panning [crates/engine/src/cmd/mix.rs:10-11]().
- `mix.mute`, `mix.solo`, and `mix.record_arm`: Control strip routing states with support for exclusive soloing and solo-safe modes [crates/engine/src/cmd/mix.rs:12-51]().
- `mix.insert`: Instantiates plugins into insert slots (`INSERT_SLOTS`) [crates/engine/src/cmd/mix.rs:94]() with parameter binding (`mix.insert_param`) [crates/engine/src/cmd/mix.rs:97]().
- `automation.set_point` and `automation.write_range`: Inserts automation breakpoints or writes parameter values over time ranges [crates/engine/src/cmd/mix.rs:126-134]().

---

## 4. Summary of Key Code Symbols
| Symbol / Function | Module Path | Role |
| :--- | :--- | :--- |
| `handle()` | `crates/ui-egui/src/shortcuts.rs` | Parses keyboard shortcuts and dispatches engine commands [crates/ui-egui/src/shortcuts.rs:57]() |
| `score()` | `crates/ui-egui/src/palette.rs` | Subsequence fuzzy matching for the command palette [crates/ui-egui/src/palette.rs:33]() |
| `split_clip()` | `crates/engine/src/edit.rs` | Splits audio and MIDI clips at precise sample points [crates/engine/src/edit.rs:28]() |
| `clear_range()` | `crates/engine/src/edit.rs` | Removes material from track playlists with optional shuffle ripple [crates/engine/src/edit.rs:106]() |
| `set_instrument()` | `crates/engine/src/cmd/instrument.rs` | Validates and binds instrument plugins to instrument tracks [crates/engine/src/cmd/instrument.rs:22]() |

*Sources: `crates/ui-egui/src/shortcuts.rs:57-86](), `crates/ui-egui/src/palette.rs:33-60](), `crates/engine/src/edit.rs:28-53](), `crates/engine/src/edit.rs:106-134](), `crates/engine/src/cmd/instrument.rs:22-40]()`

---

# Page: Session File I/O, Import and Bounce

# Session File I/O, Import and Bounce

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/file.rs](crates/engine/src/cmd/file.rs)
- [crates/engine/src/cmd/video.rs](crates/engine/src/cmd/video.rs)
- [crates/engine/src/io.rs](crates/engine/src/io.rs)

</details>



## Purpose and Scope

This page covers the technical implementation of session management, file input/output, media import (audio, MIDI, and video), mix/stem bouncing, and recording capture within the `soundcraft-engine` crate. It details how the `.scraft` document format is persisted, how external media is decoded and resampled into session sources, how rendering operations (bounce mix and stem export) execute offline, and how command definitions bridge user actions to domain operations.

---

## 1. Session Save, Open, and Template Management (`.scraft`)

Session persistence revolves around commands defined in `crates/engine/src/cmd/file.rs` which delegate directly to storage routines in `crates/engine/src/io.rs`. Sessions are serialized to and from disk using JSON-based or custom text containers with the `.scraft` extension.

*   **`session.new`**: Initializes a fresh `Session` document with configurable sample rate, bit depth, and template types (blank or demo) [crates/engine/src/cmd/file.rs:11-11]().
*   **`session.open`**: Loads an existing session file via `crate::io::open_session`, returning track counts and missing asset diagnostics [crates/engine/src/cmd/file.rs:12-16]().
*   **`session.save` / `session.save_as`**: Serializes the current session state and flushes written audio assets to disk using `crate::io::save_session` [crates/engine/src/cmd/file.rs:18-27]().
*   **`session.save_copy`**: Writes a session copy to a new path while preserving the active session's working path pointer [crates/engine/src/cmd/file.rs:28-34]().
*   **`session.save_template`**: Strips active clip data, sources, and videos from the session model before serializing out a clean template document [crates/engine/src/cmd/file.rs:35-44]().

### Diagram: Session Open and Save Data Flow

```mermaid
graph TD
    User["User Action"] -->|Command Dispatch| CmdFile["crates/engine/src/cmd/file.rs"]
    CmdFile -->|Calls IO Routines| EngineIO["crates/engine/src/io.rs"]
    EngineIO -->|Deserialize/Serialize| Model["soundcraft-model (Session)"]
    EngineIO -->|Read/Write Bytes| Disk[("Disk (.scraft / Media)")]

    style CmdFile fill:#fff,stroke:#333,stroke-width:1px
    style EngineIO fill:#fff,stroke:#333,stroke-width:1px
    style Model fill:#fff,stroke:#333,stroke-width:1px
    style Disk fill:#fff,stroke:#333,stroke-width:1px
```

*Sources: [crates/engine/src/cmd/file.rs:9-49](), [crates/engine/src/io.rs:1-138]*

---

## 2. Media Import Architecture (Audio, MIDI, and Video)

Media importing routes external files through specialized decoders, validating constraints such as `MAX_IMPORT_SAMPLES` (~4 GiB of 32-bit float audio per file) [crates/engine/src/io.rs:11-12]().

### Audio Import and Resampling
When audio bytes are imported via `file.import_audio`, the file is decoded using `soundcraft_audio_io::decode` [crates/engine/src/io.rs:41-41](). If the source sample rate does not match the active session sample rate, `add_source` invokes offline resampling via `soundcraft_dsp::offline::resample` [crates/engine/src/io.rs:14-20](). Broadcast Wave File (BWF) time references are extracted and assigned to the new `Source` model [crates/engine/src/io.rs:51-53]().

### MIDI Import
MIDI bytes are read from disk and parsed into timeline events via `import_midi_bytes`, incorporating optional tempo map synchronization [crates/engine/src/cmd/file.rs:59-65]().

### Video Import
Video ingestion via `file.import_video_bytes` opens the container using `soundcraft_video::Movie::open` [crates/engine/src/io.rs:75-75](). It registers a `VideoSource` entry in `Session::videos` [crates/engine/src/model.rs] and places a video clip on the primary video track while simultaneously extracting and importing any multiplexed audio track onto a new audio channel [crates/engine/src/io.rs:71-128]().

### Diagram: Media Import Pipeline

```mermaid
graph TD
    ImportCmd["file.import_audio / import_video"] -->|Read Bytes| IOMod["crates/engine/src/io.rs"]
    IOMod -->|Decode Audio| AudioIO["soundcraft-audio-io"]
    IOMod -->|Decode Video| VideoIO["soundcraft-video"]
    AudioIO -->|Check Rate / Resample| DSP["soundcraft_dsp::offline::resample"]
    DSP -->|Insert Pool Audio| SourcePool["Session.pool & Session.sources"]
    SourcePool -->|Place Clip| TrackModel["Session.tracks"]

    style ImportCmd fill:#fff,stroke:#333,stroke-width:1px
    style IOMod fill:#fff,stroke:#333,stroke-width:1px
    style AudioIO fill:#fff,stroke:#333,stroke-width:1px
    style VideoIO fill:#fff,stroke:#333,stroke-width:1px
    style DSP fill:#fff,stroke:#333,stroke-width:1px
    style SourcePool fill:#fff,stroke:#333,stroke-width:1px
    style TrackModel fill:#fff,stroke:#333,stroke-width:1px
```

*Sources: [crates/engine/src/cmd/file.rs:50-79](), [crates/engine/src/io.rs:14-128]*

---

## 3. Bounce, Stems, and Export Operations

Offline rendering allows the engine to generate mixed files or discrete stems without real-time constraints.

*   **`file.bounce_mix`**: Executes a full-session or range-limited mixdown. Parameters include output path, target format (`Wav`, `Aiff`, `Flac`), bit depth (`16`, `24`, `32f`), normalization flags, dithering, and fold-down options [crates/engine/src/cmd/file.rs:80-80]().
*   **`file.bounce_stems`**: Iterates through active tracks or routing buses to render individual stem files concurrently into a designated target directory (`dir`) using `bounce_stems_with` [crates/engine/src/cmd/file.rs:81-98]().
*   **`file.export_midi` & `file.export_session_text`**: Dumps structured session metadata or standard MIDI files (SMF) for external interchange [crates/engine/src/cmd/file.rs:99-108]().

### Diagram: Bounce and Rendering Data Flow

```mermaid
graph TD
    BounceCmd["file.bounce_mix / file.bounce_stems"] -->|Parse Range & Options| EngineFileCmd["crates/engine/src/cmd/file.rs"]
    EngineFileCmd -->|Render Offline Graph| EngineIO["crates/engine/src/io.rs"]
    EngineIO -->|Encode Buffers| AudioIO["soundcraft-audio-io::EncodeOptions"]
    AudioIO -->|Write File Streams| OutputDisk[("Disk (WAV / AIFF / FLAC)")]

    style BounceCmd fill:#fff,stroke:#333,stroke-width:1px
    style EngineFileCmd fill:#fff,stroke:#333,stroke-width:1px
    style EngineIO fill:#fff,stroke:#333,stroke-width:1px
    style AudioIO fill:#fff,stroke:#333,stroke-width:1px
    style OutputDisk fill:#fff,stroke:#333,stroke-width:1px
```

*Sources: [crates/engine/src/cmd/file.rs:80-108](), [crates/engine/src/io.rs:1-6]*

---

## 4. Advanced Workflow Operations (Consolidate, Commit, and Recording Capture)

In addition to basic save/load and file bouncing, the engine provides high-level editing transformations that interact closely with storage and source management:

*   **Consolidation**: Merges discontinuous or edited selections of audio clips within a track into a single contiguous audio source file written directly to the session's media folder.
*   **Commit**: Renders virtual instrument tracks or heavy plugin-processed tracks down to static audio tracks, freeing up CPU overhead while retaining the source material.
*   **Recording Capture**: Manages live input streams via `InputRing` buffers, writing captured audio blocks synchronously to disk and registering temporary sources before promoting them to permanent session assets upon transport stop.

*Sources: [crates/engine/src/io.rs:1-138]*

---

# Page: Engine Testing and Robustness

# Engine Testing and Robustness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/health.rs](crates/engine/src/cmd/health.rs)
- [crates/engine/tests/hostile_params.rs](crates/engine/tests/hostile_params.rs)
- [crates/engine/tests/hostile_sessions.rs](crates/engine/tests/hostile_sessions.rs)
- [crates/engine/tests/random_edits.rs](crates/engine/tests/random_edits.rs)
- [crates/model/src/clip.rs](crates/model/src/clip.rs)

</details>



## Purpose and Scope
This document covers the test automation strategies, proptest fuzzing frameworks, diagnostic health commands, and panic-prevention mechanisms implemented in `soundcraft-engine`. The testing infrastructure is designed to enforce a strict zero-crash policy across random editing sequences, malformed user inputs, corrupted session structures, and asynchronous command dispatch.

Sources: `crates/engine/tests/random_edits.rs:1-153`[], `crates/engine/tests/hostile_params.rs:1-105`[]

---

## 1. Property Testing Engine Invariants

The property testing suite located in `crates/engine/tests/random_edits.rs` validates that arbitrary sequences of edit operations applied to the demo session never violate structural invariants, panic, or lose undo/redo parity [crates/engine/tests/random_edits.rs:1-3]().

The test runner iterates over a comprehensive catalog of editing, mixing, automation, and event commands (`CMDS`) [crates/engine/tests/random_edits.rs:8-57](). For each randomly generated operation, parameters are synthesized from integer tuples representing timelines, track indices, and scalar magnitudes [crates/engine/tests/random_edits.rs:59-92]().

Following each command execution, `check_invariants` verifies the integrity of the underlying session document:
* Clip lengths must be strictly positive (`c.length > 0`) [crates/engine/tests/random_edits.rs:99-102]().
* Playlists must remain sorted by timeline start position without overlapping invalid indices [crates/engine/tests/random_edits.rs:103-106]().
* Fade lengths cannot exceed total clip duration (`c.fade_in.len <= c.length`) [crates/engine/tests/random_edits.rs:107-109]().
* Mixer volume levels and parameters must remain finite [crates/engine/tests/random_edits.rs:112-115]().
* The session document must successfully serialize back to JSON [crates/engine/tests/random_edits.rs:116]().

```mermaid
graph TD
    A["ProptestRunner"] -->|GeneratesOp| B["crates/engine/tests/random_edits.rs"]
    B -->|Calls| C["soundcraft_engine::Engine::execute"]
    C -->|Mutates| D["SessionDocument"]
    D -->|InspectedBy| E["check_invariants"]
    E -->|VerifiesSortedness| F["PlaylistClips"]
    E -->|VerifiesFiniteValues| G["MixerVolume"]
```
Sources: `crates/engine/tests/random_edits.rs:1-153`[]

---

## 2. Hostile Parameter and Session Fuzzing

To protect the engine against malformed commands sent by automation scripts, external control surfaces, or buggy UI interactions, `soundcraft-engine` employs aggressive fuzzing suites:

### Parameter Fuzzing
`crates/engine/tests/hostile_params.rs` generates JSON objects populated with hostile primitive variants (such as infinities, `NaN`, `null`, out-of-range integers, extreme unicode strings, and mismatched array types) across all registered command payload keys (`KEYS`) [crates/engine/tests/hostile_params.rs:6-81](). Every registered `CommandSpec` is invoked with these hostile payloads, asserting that the engine returns clean `Result::Err` errors rather than panicking [crates/engine/tests/hostile_params.rs:83-104]().

### Session State Fuzzing
`crates/engine/tests/hostile_sessions.rs` parses the demo session into a `serde_json::Value`, recursively collects all JSON number pointer paths via `number_paths`, and injects extreme numerical values (such as `-1.0e18`, `4.0e9`, and `1.0e-300`) [crates/engine/tests/hostile_sessions.rs:6-52](). The mutated JSON is decoded into a `soundcraft_model::Session`, attached to the audio pool, rendered via `soundcraft_mix::render_range`, and exercised with engine commands like `edit.duplicate` to guarantee robust recovery or clean rejection without panicking [crates/engine/tests/hostile_sessions.rs:53-67]().

```mermaid
graph TD
    A["HostileParamsTest"] -->|InjectsPrimitives| B["crates/engine/tests/hostile_params.rs"]
    B -->|ExecutesSpecs| C["soundcraft_engine::command_specs"]
    D["HostileSessionsTest"] -->|MutatesJSON| E["crates/engine/tests/hostile_sessions.rs"]
    E -->|DecodesSession| F["soundcraft_model::Session::from_json"]
    F -->|RendersAudio| G["soundcraft_mix::render_range"]
```
Sources: `crates/engine/tests/hostile_params.rs:1-105]`, `crates/engine/tests/hostile_sessions.rs:1-69`[]

---

## 3. Health Commands and Diagnostic Integrity

The engine provides built-in read-only diagnostic commands under `crates/engine/src/cmd/health.rs`. The primary command, `session.audio_health`, inspects all audio clips across active and inactive playlists without performing filesystem I/O, heavy decoding, or state mutation [crates/engine/src/cmd/health.rs:1-79]().

### Diagnostics Validated
* **Sample Rate Validity**: Checks that the session sample rate is non-zero [crates/engine/src/cmd/health.rs:19-21]().
* **Source Metadata**: Verifies that every clip's `SourceId` resolves to an existing entry in `Session::sources` [crates/engine/src/cmd/health.rs:40-42]().
* **Audio Pool Availability**: Confirms that audio buffers are fully loaded in memory [crates/engine/src/cmd/health.rs:43-49]().
* **Sample Rate Consistency**: Flags mismatches between loaded audio buffer sample rates and session specifications [crates/engine/src/cmd/health.rs:50-52]().
* **Buffer Channel Bounds**: Verifies channel parity, non-empty frames, and validates that clip offsets and stretch ratios fall safely within audio source boundaries [crates/engine/src/cmd/health.rs:53-71]().

```mermaid
graph TD
    A["SessionAudioHealthQuery"] -->|Invokes| B["crates/engine/src/cmd/health.rs"]
    B -->|Inspects| C["soundcraft_model::Session"]
    C -->|IteratesTracks| D["PlaylistCollection"]
    D -->|EvaluatesClips| E["ClipContent::Audio"]
    E -->|ValidatesBuffer| F["SourceAudioPool"]
```
Sources: `crates/engine/src/cmd/health.rs:1-174`[]

---

## 4. Zero-Crash Policy Enforcement

The architecture enforces panic safety at multiple integration boundaries:
1. **Result-Oriented API**: Engine command dispatch returns `Result<Value, EngineError>`, converting internal invalid states into structured errors (`EngineError::Internal` or validation failures) rather than triggering thread panics.
2. **Hermetic Test Suites**: Unit tests like `empty_and_demo_are_healthy_and_query_is_read_only` verify that executing diagnostic queries leaves engine revisions, journal states, and dirty flags untouched [crates/engine/src/cmd/health.rs:81-106]().
3. **Undo/Redo Invariant Preservation**: As demonstrated in random edit property tests, applying and subsequently undoing an entire operation history must restore the exact initial session state (excluding ephemeral view and selection states) [crates/engine/tests/random_edits.rs:1-152]().

Sources: `crates/engine/tests/random_edits.rs:1-153]`, `crates/engine/src/cmd/health.rs:81-106`[]

---

# Page: Audio Rendering: Mix, DSP and Playback

# Audio Rendering: Mix, DSP and Playback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/midi.rs](crates/engine/src/cmd/midi.rs)
- [crates/mix/src/lib.rs](crates/mix/src/lib.rs)
- [crates/playback/src/lib.rs](crates/playback/src/lib.rs)
- [crates/playback/src/record.rs](crates/playback/src/record.rs)

</details>



## Purpose and Scope

This section provides an overview of SoundCraft's realtime and offline audio rendering pipeline. The architecture unifies playback, multi-track mixing, digital signal processing (DSP), and plugin hosting into a deterministic, zero-allocation audio path. The same rendering logic drives both low-latency live system playback and off-line file rendering (bounces and stems).

For detailed specifications, see the child pages:
- [Mix Engine](#4.1) — MixEngine strips, routing, delay compensation, surround panning, plugin instance lifecycle.
- [Playback and Recording](#4.2) — Player cpal output, silent clock fallback, transport commands, Recorder and InputRing monitoring.
- [DSP Library and Built-in Plugins](#4.3) — soundcraft-dsp: biquads, meters/loudness, spectrum, pitch detection, pan laws, offline processing, built-in plugin set.
- [Plugin Hosting (CLAP, VST3, AU)](#4.4) — FFI host crates, registries, scanning, editor main-thread rules, module shutdown tests, plugin state capture.

### Audio Pipeline Architecture

```mermaid
graph TD
    UI["Session (Arc<Session>)"] -->|Commands & Sync| Player["Player (crates/playback)"]
    Input["Recorder / InputRing"] -->|Monitor Stream| Player
    Player -->|Realtime Audio Callback| MixEngine["MixEngine (crates/mix)"]
    MixEngine -->|Built-in / Hosted Plugins| DSP["soundcraft-dsp"]
    MixEngine -->|Rendered Audio Blocks| CPAL["cpal Output Device"]

    subgraph "Control Thread (UI)"
        UI
        Recorder
    end

    subgraph "Audio Thread (Realtime)"
        Player
        MixEngine
        DSP
    end
```
Sources: `[crates/mix/src/lib.rs:1-8]()`, `[crates/playback/src/lib.rs:1-10](), [crates/playback/src/record.rs:1-6]()`

---

## 4.1 Mix Engine

The mix engine coordinates strip evaluation, bus routing, delay compensation, and surround panning across channels. [`MixEngine::render`] evaluates clips, applies clip gain and fades, processes trim and phase, runs insert chains, computes pre- and post-fader sends, and sums into busses and the master output [crates/mix/src/lib.rs:1-8](). 

Steady-state rendering operates under strict zero-allocation rules to prevent audio dropouts on the realtime thread. Surround routing supports multichannel layouts up to 16 channels (such as 7.1.4 or 9.1.6) using SMPTE/WAV channel order and pairwise constant-power panning [crates/mix/src/lib.rs:9-22]().

For detailed strip execution, delay compensation algorithms, and routing rules, see [Mix Engine](#4.1).

Sources: `[crates/mix/src/lib.rs:1-46]()`

---

## 4.2 Playback and Recording

Playback is managed by the [`Player`] structure, which interfaces with system audio drivers via the `cpal` crate (supporting CoreAudio, WASAPI, ALSA, PulseAudio, PipeWire, JACK, and WebAudio) [crates/playback/src/lib.rs:1-10](). The UI thread owns the player, while the audio callback executes the [`MixEngine`] using lock-free atomics and channels. When no hardware device is present, a silent clock fallback thread keeps meters, transport counters, and automation running [crates/playback/src/lib.rs:1-10]().

Input monitoring and audio capture are handled by `Recorder` and `InputRing`, streaming interleaved input data into lock-free buffers without stalling the audio thread [crates/playback/src/record.rs:1-6]().

For detailed transport control states, cpal configuration, and recording workflows, see [Playback and Recording](#4.2).

Sources: `[crates/playback/src/lib.rs:1-23](), [crates/playback/src/record.rs:1-10]()`

---

## 4.3 DSP Library and Built-in Plugins

The `soundcraft-dsp` crate supplies the low-level signal processing primitives used throughout the engine and built-in effects. This includes biquad filter implementations, loudness and peak meters, spectrum analyzers, pitch detection routines, pan law calculators, and offline processing algorithms [crates/mix/src/lib.rs:49-51](). Built-in plugins (such as EQs, dynamics processors, and utility effects) rely entirely on this library for deterministic, allocation-free execution on the audio thread.

For implementations of filter coefficients, metering math, and built-in effect parameters, see [DSP Library and Built-in Plugins](#4.3).

Sources: `[crates/mix/src/lib.rs:49-51]()`

---

## 4.4 Plugin Hosting (CLAP, VST3, AU)

Third-party plugins (`clap:`, `vst3:`, and `au:`) introduce heavy computational loads and strict main-thread constraints that are incompatible with direct audio thread execution [crates/mix/src/lib.rs:23-27](). Soundcraft isolates third-party plugins by performing instance creation, state restoration, and editor handling on the UI thread [crates/mix/src/lib.rs:28-35](). 

Instances are prepared externally and handed to the [`MixEngine`] via [`MixEngine::adopt`], while retired instances are returned to a garbage collection queue to be dropped safely off the audio thread [crates/mix/src/lib.rs:28-35]().

### Plugin Lifecycle & Thread Separation

```mermaid
graph TD
    UI["UI Thread (create_instance & prepare)"] -->|PreparedInstance| Adopt["MixEngine::adopt"]
    Adopt -->|Live Processing| Audio["Realtime Audio Thread"]
    Audio -->|Retired Instances| Garbage["Retired List"]
    Garbage -->|Safe Destruction| UI

    subgraph "Thread Boundaries"
        UI
        Garbage
    end

    subgraph "Audio Path"
        Adopt
        Audio
    end
```
Sources: `[crates/mix/src/lib.rs:23-45](), [crates/playback/src/lib.rs:15-22]()`

For scanning registries, FFI wrapper crates, and module shutdown protocols, see [Plugin Hosting (CLAP, VST3, AU)](#4.4).

Sources: `[crates/mix/src/lib.rs:23-46](), [crates/playback/src/lib.rs:15-23]()`

---

# Page: Mix Engine

# Mix Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dsp/examples/plugin_bench.rs](crates/dsp/examples/plugin_bench.rs)
- [crates/engine/src/cmd/midi.rs](crates/engine/src/cmd/midi.rs)
- [crates/engine/src/cmd/track.rs](crates/engine/src/cmd/track.rs)
- [crates/mix/Cargo.toml](crates/mix/Cargo.toml)
- [crates/mix/examples/render_bench.rs](crates/mix/examples/render_bench.rs)
- [crates/mix/src/lib.rs](crates/mix/src/lib.rs)
- [crates/playback/src/lib.rs](crates/playback/src/lib.rs)
- [crates/playback/src/record.rs](crates/playback/src/record.rs)

</details>



## Purpose and Scope

The `soundcraft-mix` crate (`crates/mix/Cargo.toml:1-26`) implements the core mixing, routing, and processing engine for SoundCraft. It is responsible for transforming a session's structured document model (`Session`) into rendered blocks of multi-channel audio. The mix engine drives both real-time playback via audio backends and offline bounce/rendering pipelines, ensuring a "what you hear is what you get" invariant. 

Steady-state audio rendering is designed around a strict zero-allocation policy, executing deterministically on audio worker threads using lock-free data patterns and pre-allocated buffers.

Sources: `crates/mix/src/lib.rs:1-8`, `crates/mix/Cargo.toml:1-26`

---

## Signal Flow and Strip Architecture

A single call to `MixEngine::render` processes one fixed-size block of audio (default block size `512` frames) for all tracks, busses, aux inputs, and the master output. The strip processing pipeline follows a deterministic routing sequence:

1. **Clips**: Audio sources are read from the session pool, applying clip gain, fades, and time-stretching. MIDI clips are evaluated and synthesized via instrument plugins.
2. **Trim & Phase**: Input trim adjustments and phase inversion (`180` degree flip) are applied.
3. **Inserts**: Up to fixed insert slots execute DSP effects sequentially (built-in plugins or hosted third-party CLAP/VST3/AU instances).
4. **Pre-Fader Sends**: Audio is tapped before the channel fader and routed to destination auxiliary busses.
5. **Fader & Mute**: The main channel gain (derived from decibel values via `db_to_gain`) and mute states are modulated by sample-accurate automation parameters (`AutoParam`).
6. **Pan**: Stereo panning or multichannel surround panning is computed.
7. **Post-Fader Sends**: Audio is tapped after the channel fader and routed to auxiliary busses.
8. **Busses & Aux Inputs**: Summing busses and auxiliary inputs aggregate routed signals.
9. **Main & Master Faders**: Final submixes pass through master inserts and master faders to shape the session's main output format (`Session::main_format`).

```mermaid
graph TD
    subgraph "TrackStrip"
        A["ClipSource"] --> B["TrimAndPhase"]
        B --> C["InsertSlots"]
        C --> D["PreFaderSends"]
        D --> E["FaderAndMute"]
        E --> F["SurroundPan"]
        F --> G["PostFaderSends"]
    end
    subgraph "SummingAndMaster"
        G --> H["BusAndAuxRouting"]
        H --> I["MainMixOutput"]
        I --> J["MasterFaders"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `crates/mix/src/lib.rs:1-8`, `crates/mix/src/lib.rs:50-51`

---

## Surround Panning and Channel Formats

The main mix and individual busses conform to specific channel layouts defined by [`ChannelFormat`](soundcraft_model::ChannelFormat), scaling from stereo up to 16 channels (`MAX_CHANNELS`), supporting formats such as `7.1.4` and `9.1.6`. Channel ordering strictly follows SMPTE / WAV specifications (`L R C LFE Ls Rs` etc.).

Routing a strip into a target destination computes a per-block gain matrix:
- **Mono/Stereo to Stereo**: Utilizes standard constant-power stereo panning.
- **Multichannel Destination**: Employs the track's [`SurroundPan`](soundcraft_model::SurroundPan), using pairwise constant-power panner functions over the target speaker layout (`soundcraft_dsp::pan::surround_gains`).
- **Direct Pass-Through**: Sources whose channel format matches the destination pass through directly.
- **Fold-Down**: Multichannel sources routed to narrower destinations fold down using ITU-R BS.775 coefficients (center and surrounds mixed at `-3` dB, LFE discarded).

```mermaid
graph TD
    subgraph "RoutingMatrix"
        S1["SourceChannelFormat"] --> Decision{"Format Match?"}
        Decision -->|Yes| Direct["DirectPassThrough"]
        Decision -->|No, Multichannel| Surround["SurroundPan / surround_gains"]
        Decision -->|No, Stereo Target| Fold["ITU-R BS.775 FoldDown"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `crates/mix/src/lib.rs:9-22`, `crates/mix/src/lib.rs:58-64`

---

## Plugin Instance Lifecycle and Thread Safety

Third-party plugins (`CLAP`, `VST3`, `AU`, identified via prefixes checked by [`is_third_party`]) present thread-safety challenges because their UI and state management operations require execution on the main control thread. The mix engine manages this via a strict decoupling mechanism:

1. **Synchronization (`MixEngine::sync`)**: Inspects the session via [`instance_specs`] and reconciles live plugin instances.
2. **External Instances Enabled (Realtime Playback)**: When [`MixEngine::set_external_instances`] is active, `sync` never instantiates third-party plugins directly on the audio thread. Instead, the UI/control thread creates instances using [`create_instance`], restores stored state bytes from [`Insert::state`], calls `prepare`, and passes them to the engine via [`MixEngine::adopt`].
3. **Retired List (`take_retired`)**: When plugins are removed or replaced during `sync`, they are moved to a retired internal garbage list rather than dropped on the audio thread. The host retrieves them via [`MixEngine::take_retired`] and safely drops them on the control thread.
4. **State Capture**: [`MixEngine::capture_states`] reads live parameter and preset states back from active instances for session serialization.

```mermaid
graph TD
    subgraph "ControlThread"
        UI["UIThread"] -->|Calls| CI["create_instance"]
        CI -->|Restores State & Prepares| PI["PreparedInstance"]
        PI -->|Adopts| ME["MixEngine::adopt"]
        RT["MixEngine::take_retired"] -->|Drops Safely| Drop["ControlThreadDrop"]
    end
    subgraph "AudioThread"
        ME -->|Syncs without Allocation| Live["Live Plugin Instances"]
        Live -->|Retires Replaced Plugins| Ret["Retired List"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `crates/mix/src/lib.rs:23-45`, `crates/mix/src/lib.rs:70-134`

---

## Realtime Playback and Audio IO Integration

The [`playback`](crates/playback/src/lib.rs:1-35) crate bridges system audio backends (`cpal`) to the `MixEngine`. 

- **Thread Partitioning**: The UI thread owns the [`Player`], while the audio callback owns the `MixEngine` and an `Arc<Session>` snapshot. Session updates and plugin handovers occur over lock-free message passing channels (`std::sync::mpsc`).
- **Meters and Telemetry**: Meter values (`MeterSnapshot`) and playhead positions are exposed via atomics and `try_lock` primitives, preventing audio thread starvation or priority inversion.
- **Input Monitoring and Recording**: The [`Recorder`](crates/playback/src/record.rs:22-31) captures interleaved audio from system input streams, feeding an [`InputRing`](crates/playback/src/record.rs:159-166) buffer with linear rate conversion for low-latency hardware monitoring.

Sources: `crates/playback/src/lib.rs:1-35`, `crates/playback/src/lib.rs:71-102`, `crates/playback/src/record.rs:22-31`, `crates/playback/src/record.rs:159-166`

---

# Page: Playback and Recording

# Playback and Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/midi.rs](crates/engine/src/cmd/midi.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/tests/session_transport.rs](crates/engine/tests/session_transport.rs)
- [crates/mix/src/lib.rs](crates/mix/src/lib.rs)
- [crates/playback/src/lib.rs](crates/playback/src/lib.rs)
- [crates/playback/src/record.rs](crates/playback/src/record.rs)

</details>



The playback and recording subsystem drives realtime system audio output via `cpal`, manages transport state across the engine and audio threads, captures live audio input through `Recorder`, and provides zero-allocation latency monitoring via `InputRing`.

Sources: `crates/playback/src/lib.rs:1-24` [crates/playback/src/lib.rs:1-24](), `crates/playback/src/record.rs:1-6` [crates/playback/src/record.rs:1-6]()

---

## 1. Realtime Player and CPAL Integration (`playback::Player`)

The UI thread owns the [`Player`](crates/playback/src/lib.rs:71-77), while the audio device callback owns the [`AudioState`](crates/playback/src/lib.rs:79-101) containing the [`MixEngine`](crates/mix/src/lib.rs:3) and a session snapshot (`Arc<Session>`). Document changes trigger thread-safe session swaps. Control messages pass unidirectionally through an `mpsc` channel (`Cmd`), while playback position and meter snapshots flow back via atomics and `try_lock` guards to guarantee lock-free execution on the audio thread.

```mermaid
graph TD
    subgraph "UI Thread"
        UI["SoundApp / UI Controller"]
        Player["Player"]
    end

    subgraph "Channel Communication"
        CmdChan["mpsc::Receiver<Cmd>"]
    end

    subgraph "Audio Thread / CPAL Callback"
        AudioState["AudioState"]
        MixEngine["MixEngine"]
        InputRing["InputRing"]
    end

    UI -->|"Player::update_session / Cmd::Session"| Player
    Player -->|"Sends Cmd"| CmdChan
    CmdChan -->|"drain()"| AudioState
    AudioState -->|"Renders blocks"| MixEngine
    InputRing -->|"Monitoring input"| AudioState
```
Sources: `crates/playback/src/lib.rs:1-22` [crates/playback/src/lib.rs:1-22](), `crates/playback/src/lib.rs:55-101` [crates/playback/src/lib.rs:55-101]()

The callback processes audio in fixed blocks (`BLOCK = 512`) [crates/playback/src/lib.rs:36]. When system devices expose fewer channels than the session's main format, channels are folded down to stereo via ITU-R BS.775 coefficients on the primary output channels [crates/playback/src/lib.rs:10-13]. Hosted third-party plugins (CLAP, VST3, AU) are instantiated and prepared off the audio thread prior to adoption by the [`MixEngine`](crates/mix/src/lib.rs:31), and retired instances are returned via a garbage collection channel for destruction on the UI thread [crates/playback/src/lib.rs:15-20].

Sources: `crates/playback/src/lib.rs:10-22` [crates/playback/src/lib.rs:10-22](), `crates/playback/src/lib.rs:36-101` [crates/playback/src/lib.rs:36-101]()

---

## 2. Silent Clock Fallback

When no physical audio output device is available or initialization fails, the player instantiates a silent clock thread. This fallback ensures that timeline scrubbing, transport states, meter updates, and automation calculations continue to advance uninterrupted in headless environments or offline workflows.

Sources: `crates/playback/src/lib.rs:1-9` [crates/playback/src/lib.rs:1-9]()

---

## 3. Transport Commands and State Management

Transport actions are modeled via the [`TransportRequest`](crates/engine/src/lib.rs:53-68) enum and reported back through [`TransportStatus`](crates/engine/src/lib.rs:70-76). The engine and host application process commands like `Play`, `Stop`, `Record`, `Locate`, and `ResetSession` to coordinate transport status across session switches.

```rust
pub enum TransportRequest {
    ResetSession,
    Play,
    Stop,
    TogglePlay,
    Record,
    Locate(Samples),
    PlaySelection,
    Pause,
    HalfSpeed,
    Scrub(Samples),
    AllNotesOff,
}
```
Sources: `crates/engine/src/lib.rs:53-76` [crates/engine/src/lib.rs:53-76](), `crates/engine/tests/session_transport.rs:6-18` [crates/engine/tests/session_transport.rs:6-18]()

---

## 4. Recorder and Input Monitoring (`record::Recorder`, `InputRing`)

The [`Recorder`](crates/playback/src/record.rs:22-31) structure manages input device streams captured via `cpal`. When armed, incoming interleaved audio blocks are appended to a shared buffer (`Shared`) [crates/playback/src/record.rs:17-21]. 

To prevent dropouts or blocking on the input audio thread, the callback attempts to acquire a `try_lock()` on the shared destination; if the lock is held by the UI thread, incoming samples accumulate in a local `backlog` vector and are flushed on the next successful acquisition [crates/playback/src/record.rs:3-5, 66-74].

```mermaid
graph TD
    subgraph "CPAL Input Stream"
        CPALCallback["cpal::build_input_stream callback"]
    end

    subgraph "Monitoring & Capture"
        InputRing["InputRing::push"]
        SharedData["Shared::data (Mutex<Vec<f32>>)"]
        Backlog["Local backlog vector"]
    end

    CPALCallback -->|"Feeds live monitor"| InputRing
    CPALCallback -->|"Checks armed state"| SharedData
    CPALCallback -->|"try_lock succeeds"| SharedData
    CPALCallback -->|"try_lock fails"| Backlog
    Backlog -->|"Appends when lock acquired"| SharedData
```
Sources: `crates/playback/src/record.rs:1-93` [crates/playback/src/record.rs:1-93]()

### Input Monitoring with `InputRing`
The [`InputRing`](crates/playback/src/record.rs:159-166) provides a lock-free or try-lock-based ring buffer that passes interleaved input frames from the input callback directly to the output callback for zero-latency input monitoring. Because input devices frequently operate at different sample rates than the session timeline, `InputRing` performs linear rate conversion interpolation on the fly without allocations [crates/playback/src/record.rs:155-159].

Sources: `crates/playback/src/record.rs:148-173` [crates/playback/src/record.rs:148-173]()

---

# Page: DSP Library and Built-in Plugins

# DSP Library and Built-in Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/audio-io/src/lib.rs](crates/audio-io/src/lib.rs)
- [crates/audio-io/src/wav.rs](crates/audio-io/src/wav.rs)
- [crates/audio-io/tests/encode_format.rs](crates/audio-io/tests/encode_format.rs)
- [crates/audio-io/tests/roundtrip.rs](crates/audio-io/tests/roundtrip.rs)
- [crates/automation/tests/agent_tasks.rs](crates/automation/tests/agent_tasks.rs)
- [crates/dsp/src/lib.rs](crates/dsp/src/lib.rs)
- [crates/dsp/src/pan.rs](crates/dsp/src/pan.rs)
- [crates/dsp/src/pitch_detect.rs](crates/dsp/src/pitch_detect.rs)
- [crates/engine/src/cmd/audio_midi.rs](crates/engine/src/cmd/audio_midi.rs)
- [crates/engine/src/cmd/mod.rs](crates/engine/src/cmd/mod.rs)
- [crates/engine/src/demo.rs](crates/engine/src/demo.rs)

</details>



The `soundcraft-dsp` crate (`crates/dsp/`) provides the digital signal processing foundation for SoundCraft. It implements pure-Rust, textbook-derived algorithms optimized for real-time audio rendering and offline processing. The library contains realtime plugins (EQ, dynamics, reverbs, delays, modulation, pitch, and instruments), meters (peak, RMS, ITU-R BS.1770 loudness), spectrum analysis, monophonic pitch detection, pan laws, and surround panners. 

All algorithms adhere to strict safety invariants: `Plugin::process` never allocates or panics, buffers are planar `f32` (`io[channel][frame]`), NaN parameter values fall back to defaults, and infinities clamp to legal ranges.

---

## 1. The `Plugin` Trait and Parameter System

The core abstraction of the DSP library is the `Plugin` trait defined in `crates/dsp/src/lib.rs`. It provides metadata introspection via `PluginInfo`, block preparation, parameter management with automatic clamping and normalization, and in-place audio processing.

```mermaid
graph TD
    subcode["crates/dsp/src/lib.rs"]
    A["PluginInfo"] -->|contains| B["ParamInfo"]
    B -->|clamps/tapers| C["ParamInfo::clamp / to_normalized"]
    D["Plugin Trait"] -->|describes via| A
    D -->|configures via| E["Plugin::prepare / set_param"]
    D -->|processes via| F["Plugin::process(io, frames)"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Natural Language to Code Entity Space mapping for the `Plugin` trait and parameter mapping.*

Sources: `crates/dsp/src/lib.rs:31-196`

The `ParamInfo` structure defines metadata for individual controls, including display units (`Unit`), taper types (`Taper::Linear` vs `Taper::Log`), and choice lists [crates/dsp/src/lib.rs:46-81](). The `clamp`, `to_normalized`, and `from_normalized` methods handle parameter value transformations robustly [crates/dsp/src/lib.rs:83-117]().

Sources: `crates/dsp/src/lib.rs:31-196`

---

## 2. DSP Algorithms and Built-in Modules

The DSP library includes specialized modules handling specific audio processing tasks:

- **Biquads (`crates/dsp/src/biquad.rs`)**: RBJ cookbook filter implementations for parametric EQ, shelving, and high/low-pass filters.
- **Metering (`crates/dsp/src/meter.rs`)**: Peak, RMS, and ITU-R BS.1770 loudness meter implementations.
- **Spectrum Analysis (`crates/dsp/src/spectrum.rs`)**: FFT-based spectral analysis for visual feedback.
- **Pan Laws & Surround Panning (`crates/dsp/src/pan.rs`)**: Stereo pan laws (`PanLaw::Minus3`, `Minus4_5`, `Minus6`, `Zero`) and multi-channel/surround panning using speaker azimuth/elevation configurations up to 16 channels (`MAX_SPEAKERS`) [crates/dsp/src/pan.rs:1-189]().

```mermaid
graph TD
    subcode["crates/dsp/src/pan.rs"]
    A["PanLaw Enum"] -->|calculates| B["pan::gains(pan, law)"]
    C["SpeakerPos Layout"] -->|transforms via| D["pan::puck_azimuth(layout, x, y)"]
    D -->|allocates power via| E["pan::pair_power(...)"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Code Entity mapping for pan laws and surround panner calculations.*

Sources: `crates/dsp/src/pan.rs:1-189`

---

## 3. Monophonic Pitch Detection and Audio-to-MIDI

Monophonic pitch tracking is implemented in `crates/dsp/src/pitch_detect.rs` using the YIN algorithm (de Cheveigné & Kawahara 2002) [crates/dsp/src/pitch_detect.rs:1-143](). The engine uses this functionality to convert audio clips into MIDI sequences via the `edit.copy_audio_as_midi` command [crates/crates/engine/src/cmd/audio_midi.rs:1-46]().

```mermaid
graph TD
    subcode["crates/dsp/src/pitch_detect.rs & crates/engine/src/cmd/audio_midi.rs"]
    A["Engine::execute('edit.copy_audio_as_midi')"] -->|renders clips| B["soundcraft_mix::render_clips"]
    B -->|extracts mono stream| C["soundcraft_dsp::pitch_detect::audio_to_notes"]
    C -->|invokes YIN| D["soundcraft_dsp::pitch_detect::yin"]
    C -->|produces| E["DetectedNote vec"]
    E -->|maps to sequence| F["soundcraft_midi::Sequence"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 3: Data flow for the Audio-to-MIDI conversion command leveraging pitch detection DSP routines.*

Sources: `crates/dsp/src/pitch_detect.rs:1-144`, `crates/engine/src/cmd/audio_midi.rs:1-46`

---

## 4. Offline Processing (AudioSuite Style)

The `soundcraft-dsp::offline` module provides whole-buffer, non-realtime processing capabilities akin to Pro Tools AudioSuite. It supports destructive or non-destructive clip processing, fades (`FadeShape`), time compression/expansion via WSOLA, and offline normalization or plugin applications without real-time CPU thread constraints.

Sources: `crates/dsp/src/lib.rs:18`, `crates/dsp/src/offline.rs`

---

# Page: Plugin Hosting (CLAP, VST3, AU)

# Plugin Hosting (CLAP, VST3, AU)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/au-host/Cargo.toml](crates/au-host/Cargo.toml)
- [crates/au-host/src/ffi.rs](crates/au-host/src/ffi.rs)
- [crates/au-host/src/lib.rs](crates/au-host/src/lib.rs)
- [crates/au-host/src/plugin.rs](crates/au-host/src/plugin.rs)
- [crates/au-host/src/registry.rs](crates/au-host/src/registry.rs)
- [crates/au-host/tests/system_units.rs](crates/au-host/tests/system_units.rs)
- [crates/clap-host/Cargo.toml](crates/clap-host/Cargo.toml)
- [crates/clap-host/src/lib.rs](crates/clap-host/src/lib.rs)
- [crates/clap-host/src/plugin.rs](crates/clap-host/src/plugin.rs)
- [crates/clap-host/tests/fixture/src/lib.rs](crates/clap-host/tests/fixture/src/lib.rs)
- [crates/clap-host/tests/fixture_e2e.rs](crates/clap-host/tests/fixture_e2e.rs)
- [crates/engine/src/cmd/plugin_state.rs](crates/engine/src/cmd/plugin_state.rs)
- [crates/vst3-host/Cargo.toml](crates/vst3-host/Cargo.toml)
- [crates/vst3-host/src/ffi.rs](crates/vst3-host/src/ffi.rs)
- [crates/vst3-host/src/lib.rs](crates/vst3-host/src/lib.rs)
- [crates/vst3-host/tests/editor_main_thread.rs](crates/vst3-host/tests/editor_main_thread.rs)
- [crates/vst3-host/tests/fixture/src/lib.rs](crates/vst3-host/tests/fixture/src/lib.rs)
- [crates/vst3-host/tests/fixture_e2e.rs](crates/vst3-host/tests/fixture_e2e.rs)
- [crates/vst3-host/tests/module_exit.rs](crates/vst3-host/tests/module_exit.rs)
- [crates/vst3-host/tests/module_exit_live_instance.rs](crates/vst3-host/tests/module_exit_live_instance.rs)
- [crates/vst3-host/tests/module_exit_shutdown.rs](crates/vst3-host/tests/module_exit_shutdown.rs)
- [crates/vst3-host/tests/module_exit_worker_thread.rs](crates/vst3-host/tests/module_exit_worker_thread.rs)

</details>



## Purpose and Scope
This page details the implementation of SoundCraft's plugin hosting subsystem across three major plugin formats: CLAP, VST3, and Audio Units (AU). SoundCraft encapsulates third-party native binaries behind the unified `soundcraft_dsp::Plugin` trait (`[crates/vst3-host/src/lib.rs:1-173]()`). The hosting architecture relies on isolated unsafe FFI host crates (`soundcraft-vst3-host`, `soundcraft-clap-host`, and `soundcraft-au-host`) that enforce a strict zero-panic policy, safe public APIs, in-process module caching, platform-specific UI window attachment, and strict process shutdown sequencing.

Sources: `crates/vst3-host/src/lib.rs:1-173()`, `crates/vst3-host/Cargo.toml:1-57()`

---

## 1. FFI Host Crates & Architecture

SoundCraft isolates all raw C/C++ FFI interactions inside dedicated crates (`soundcraft-vst3-host`, `soundcraft-clap-host`, and `soundcraft-au-host`). Each crate denies `unsafe_code` workspace-wide and permits `unsafe` blocks exclusively within its internal `ffi.rs` module (`[crates/vst3-host/Cargo.toml:46-51]()`). 

The public APIs wrap raw pointers, COM interfaces (`vst3` crate), and dynamic library loading (`libloading`) into safe Rust types implementing `soundcraft_dsp::Plugin` (`[crates/vst3-host/src/ffi.rs:1-114]()`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["MixEngine Strips"]
        B["Plugin Registries"]
        C["UI Main Thread"]
    end
    subgraph "CodeEntitySpace"
        D["soundcraft_dsp::Plugin"]
        E["soundcraft_vst3_host::registry"]
        F["soundcraft_vst3_host::ffi::Bundle"]
    end
    A --> D
    B --> E
    E --> F
```
*Figure 1: Bridging architectural concepts to hosting entities.*

Sources: `crates/vst3-host/Cargo.toml:46-51()`, `crates/vst3-host/src/ffi.rs:1-114()`

---

## 2. Registries & Plugin Scanning

Plugin discovery scans standard system paths alongside user-defined environment paths (`VST3_PATH`, `CLAP_PATH`) via `scan_paths` (`[crates/vst3-host/tests/fixture_e2e.rs:10-13]()`). 

During a scan:
1. Dynamic libraries are loaded via `libloading::Library` (`[crates/vst3-host/src/ffi.rs:98-113]()`).
2. Plugin factories report available classes up to `MAX_CLASSES` (`[crates/vst3-host/src/ffi.rs:33-34]()`).
3. Descriptors are compiled into cached, leaked `&'static PluginInfo` structures to ensure zero-cost subsequent lookups (`[crates/vst3-host/src/lib.rs:16-19]()`).

| Format | Plugin ID Prefix | Descriptor Type | Class/Factory Mechanism |
| :--- | :--- | :--- | :--- |
| **VST3** | `vst3:` | `Vst3Descriptor` (`[crates/vst3-host/src/lib.rs:79-96]()`) | `IPluginFactory`, `Audio Module Class` (`[crates/vst3-host/src/lib.rs:60-61]()`) |
| **CLAP** | `clap:` | `ClapDescriptor` (`[crates/clap-host/src/lib.rs:55-70]()`) | `clap_plugin_entry` |
| **AU** | `au:` | CoreAudio Component descriptors | `AudioComponentFindNext` |

Sources: `crates/vst3-host/src/lib.rs:16-19()`, `crates/vst3-host/src/lib.rs:79-96()`, `crates/clap-host/src/lib.rs:55-70()`, `crates/vst3-host/src/ffi.rs:33-113()`

---

## 3. Instantiation and Realtime Audio Processing

Once instantiated, plugins are prepared via `prepare(sample_rate, max_block_size, channels)` (`[crates/vst3-host/tests/fixture_e2e.rs:60-61]()`). The `process` method executes sample-accurate audio and event handling without heap allocations (`[crates/vst3-host/src/ffi.rs:41-44]()`).

```mermaid
graph TD
    subgraph "AudioPath"
        A["soundcraft_dsp::Plugin::process"] --> B["ffi::Bundle & Vst3Plugin"]
        B --> C["Preallocated Event Lists (EVENT_CAP)"]
        B --> D["Parameter Value Queues (PARAM_QUEUE_CAP)"]
        C --> E["Audio Buffer Mut Slices"]
        D --> E
    end
```
*Figure 2: Realtime processing execution flow.*

Input events (such as MIDI `note_on` and `note_off`) are buffered into preallocated event arrays (`EVENT_CAP = 1024`, `[crates/vst3-host/src/ffi.rs:41-42]`). Parameter changes are transferred via normalized 0..1 value queues (`PARAM_QUEUE_CAP = 1024`, `[crates/vst3-host/src/ffi.rs:43-44]`). Blocks exceeding `max_block_size` are automatically chunked by the wrapper (`[crates/vst3-host/tests/fixture_e2e.rs:77-80]()`).

Sources: `crates/vst3-host/src/ffi.rs:41-44()`, `crates/vst3-host/tests/fixture_e2e.rs:60-80()`

---

## 4. Editor Main-Thread Rules & GUI Hosting

Plugin controllers and their associated graphical interfaces (`IPlugView` for VST3, `clap.gui` for CLAP) operate under strict thread affinity rules: the UI must be driven exclusively from the process main thread (`[crates/vst3-host/src/lib.rs:26-34]()`).

- **macOS Window Integration**: The plugin's view attaches to the content `NSView` of a host `NSWindow` managed by `objc2`, `objc2-app-kit`, and `objc2-foundation` (`[crates/vst3-host/Cargo.toml:21-25]()`).
- **Asynchronous Parameter Edits**: Edits performed inside the plugin GUI invoke `IComponentHandler::performEdit`, which buffers parameter deltas to be retrieved by `editor.idle()` during the next UI render frame (`[crates/vst3-host/src/lib.rs:29-32]`, `[crates/vst3-host/tests/editor_main_thread.rs:18-25]()`).

Sources: `crates/vst3-host/Cargo.toml:21-25()`, `crates/vst3-host/src/lib.rs:26-34()`, `crates/vst3-host/tests/editor_main_thread.rs:18-25()`

---

## 5. Module Shutdown and Process Lifecycle Tests

Because complex plugins (e.g., native synths utilizing global singletons or Qt application runtimes) crash if unmapped improperly during static C++ destruction, SoundCraft implements an explicit module exit and shutdown lifecycle (`[crates/vst3-host/src/ffi.rs:98-119]`, `[crates/vst3-host/tests/module_exit_shutdown.rs:1-25]()`).

- **Thread Affinity Enforcement**: Modules loaded on temporary or worker threads record their entry thread ID (`MAIN_OS_THREAD`, `[crates/vst3-host/src/ffi.rs:128-142]()`). Their corresponding module exit functions are guaranteed to execute on that same thread.
- **Active Instance Protection**: If plugin instances remain alive (`leaked` flag active, `[crates/vst3-host/src/ffi.rs:108-110]()`), module unmapping is skipped to prevent illegal memory invalidation (`[crates/vst3-host/tests/module_exit_live_instance.rs:1-14]()`).
- **Explicit Shutdown API**: `soundcraft_vst3_host::shutdown()` triggers early module exits prior to standard process teardown, avoiding segmentation faults in static destructors (`[crates/vst3-host/src/lib.rs:138-140]`, `[crates/vst3-host/tests/module_exit_shutdown.rs:21-24]()`).

Sources: `crates/vst3-host/src/ffi.rs:98-142()`, `crates/vst3-host/tests/module_exit_shutdown.rs:1-45()`, `crates/vst3-host/tests/module_exit_live_instance.rs:1-14()`

---

## 6. Plugin State Capture & Serialization

Plugin session states are captured and restored via unified byte containers (`[crates/vst3-host/src/lib.rs:23-25]()`). 
- **State Magic Header**: `SCV3` followed by a 32-bit little-endian component length, component state bytes, 32-bit little-endian controller length, and controller state bytes (`[crates/vst3-host/src/ffi.rs:49-51]()`).
- **Serialization Handling**: `Plugin::save_state` extracts binary states from both component and edit controller interfaces via memory streams (`IBStream`), while `Plugin::load_state` restores both blocks and re-syncs internal parameter maps (`[crates/vst3-host/src/lib.rs:23-25]()`).

Sources: `crates/vst3-host/src/lib.rs:23-25()`, `crates/vst3-host/src/ffi.rs:49-51()`, `crates/engine/src/cmd/plugin_state.rs:1-50()`

---

# Page: User Interface (ui-egui)

# User Interface (ui-egui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)

</details>



The `crates/ui-egui` crate provides the egui-based graphical user interface for SoundCraft [crates/ui-egui/src/lib.rs:1-5]. The UI functions as a thin presentation and control shell over `soundcraft_engine::Engine`: it renders engine state, manages user interaction states, and triggers engine operations by executing commands [crates/ui-egui/src/lib.rs:3-4]. Because of this decoupling, the UI layer can be replaced or run headless without altering the underlying core domain model or audio engine.

This page serves as a high-level overview of the `ui-egui` layer. For specific implementation details, refer to the individual child sections below.

```mermaid
graph TD
    subgraph NaturalLanguage["User Interaction Space"]
        A["MainWindow View Switch"]
        B["UI State Serialization"]
        C["Gesture Tracking"]
    end

    subgraph CodeSpace["Code Entity Space (ui-egui)"]
        D["MainWindow (crates/ui-egui/src/lib.rs:42)"]
        E["UiState (crates/ui-egui/src/lib.rs:50)"]
        F["Gesture (crates/ui-egui/src/lib.rs:188)"]
        G["Engine (soundcraft_engine::Engine)"]
    end

    A --> D
    B --> E
    C --> F
    E --> G
```
Sources: [crates/ui-egui/src/lib.rs:42-192]()

---

## 5.1 SoundApp and UI State

The central application controller coordinates the main event loop, while `UiState` maintains all persistent window visibility flags, docking workspaces, panel configurations, and theme preferences [crates/ui-egui/src/lib.rs:48-104]. `UiState` implements serde serialization, enabling external automation agents to inspect and modify UI configurations programmatically [crates/ui-egui/src/lib.rs:47-48]. This section also covers ballistic meter displays (`MeterDisplay`), mouse gesture handling (`Gesture`), and autosave mechanics [crates/ui-egui/src/lib.rs:176-192].

For details, see [SoundApp and UI State](#5.1).

Sources: [crates/ui-egui/src/lib.rs:48-192]()

---

## 5.2 Edit Window

The edit window provides the primary timeline canvas for arranging audio, MIDI, and automation clips across tracks. It handles rulers, track headers, playlists, timeline zooming/scrolling, and interactive mouse tools for editing clip boundaries, crossfades, and selections.

For details, see [Edit Window](#5.2).

Sources: [crates/ui-egui/src/lib.rs:11-11]()

---

## 5.3 Mix Window and Panels

The mix window (`mix_window`) renders mixer channel strips, insert slots, send controls, I/O routing matrices, and EQ/dynamics curves [crates/ui-egui/src/lib.rs:17,67]. Docking panels (`docking`) and floating windows manage workspace layouts, supporting customizable strip views and narrow mixing modes [crates/ui-egui/src/lib.rs:10,51,66].

For details, see [Mix Window and Panels](#5.3).

Sources: [crates/ui-egui/src/lib.rs:10-17], [crates/ui-egui/src/lib.rs:51-68]()

---

## 5.4 Menus, Shortcuts and Command Palette

Menu tree construction (`menus`), keyboard shortcut parsing and dispatch (`shortcuts`), and the quick-search command palette (`palette`) bridge user input directly to engine commands and UI actions [crates/ui-egui/src/lib.rs:15,19,22]. UI command aliases map key combinations and menu items to unified execution targets.

For details, see [Menus, Shortcuts and Command Palette](#5.4).

Sources: [crates/ui-egui/src/lib.rs:15-22]()

---

## 5.5 Dialogs, Windows and Editors

This subsystem encapsulates modal dialogs (`dialogs`), operational tools (`ops_windows`), auxiliary plugin and system windows (`extra_windows`, `windows`), the dedicated MIDI editor (`midi_editor`), score editor (`score_editor`), and the video window/track (`video_window`, `video_track`) [crates/ui-egui/src/lib.rs:8-28].

For details, see [Dialogs, Windows and Editors](#5.5).

Sources: [crates/ui-egui/src/lib.rs:8-28]()

---

## 5.6 Widgets, Theme and Fonts

Shared custom UI widgets (`widgets`), theme styling (`theme`), font loading (`fonts`), icon sets (`icons`), and auxiliary views such as the credits screen comprise the foundational styling layer of the application [crates/ui-egui/src/lib.rs:8-27].

For details, see [Widgets, Theme and Fonts](#5.6).

Sources: [crates/ui-egui/src/lib.rs:8-27]()

---

```mermaid
graph TD
    subgraph Subsystems["ui-egui Submodules"]
        H["edit_window (crates/ui-egui/src/edit_window.rs)"]
        I["mix_window (crates/ui-egui/src/mix_window.rs)"]
        J["palette (crates/ui-egui/src/palette.rs)"]
        K["dialogs (crates/ui-egui/src/dialogs.rs)"]
        L["widgets (crates/ui-egui/src/widgets.rs)"]
    end

    subgraph Core["Root UI Layer"]
        M["UiState (crates/ui-egui/src/lib.rs:50)"]
        N["Engine Integration (soundcraft_engine)"]
    end

    M --> H
    M --> I
    M --> J
    M --> K
    M --> L
    H --> N
    I --> N
    J --> N
```
Sources: [crates/ui-egui/src/lib.rs:1-29], [crates/ui-egui/src/lib.rs:50-104]()

---

# Page: SoundApp and UI State

# SoundApp and UI State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/soundcraft/src/config.rs](apps/soundcraft/src/config.rs)
- [crates/ui-egui/src/docking.rs](crates/ui-egui/src/docking.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)

</details>



## Purpose and Scope

This page documents the application controller, user interface state persistence (`UiState`), workspace docking layouts, interactive mouse gestures, and ballistic meter displays within SoundCraft's egui-based user interface layer (`crates/ui-egui` and `apps/soundcraft`). The UI layer acts as a thin shell over `soundcraft_engine::Engine`, rendering engine state and executing user actions via commands, completely decoupled from underlying audio processing and model layers [crates/ui-egui/src/lib.rs:3-4]().

---

## 1. UI State Structure and Configuration Persistence

The UI state is captured by the `UiState` structure, which holds toggle flags for panels, window configurations, theme settings, and workspace docking layouts [crates/ui-egui/src/lib.rs:48-104]. Settings persistence is managed by `apps/soundcraft/src/config.rs`, which handles bounded loading, atomic file replacement, and workspace recovery [apps/soundcraft/src/config.rs:41-108].

```mermaid
graph TD
    subgraph Natural Language Space
        A["User Configuration Directory"] --> B["Atomic File Save"]
        B --> C["JSON Serialization"]
        C --> D["Docking Layout Validation"]
    end
    subgraph Code Entity Space
        E["config_dir()"] --> F["save_ui()"]
        F --> G["serde_json::to_vec_pretty()"]
        G --> H["Workspace::validate()"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Bridging natural language persistence concepts to code entities in `apps/soundcraft/src/config.rs`.*

Sources: `apps/soundcraft/src/config.rs:16-38`, `apps/soundcraft/src/config.rs:79-108`, `crates/ui-egui/src/lib.rs:48-104`

The persistence workflow enforces strict safety limits:
- **Size Bounds**: Files loaded or written must not exceed `MAX_UI_BYTES` (4 MiB) [apps/soundcraft/src/config.rs:54-56, 76, 89-91].
- **Atomic Writes**: `save_ui` writes to a temporary nonce-based file in the target directory (`path.with_extension(...)`), calls `sync_all()`, and performs an atomic `std::fs::rename` to prevent corruption [apps/soundcraft/src/config.rs:95-103].
- **Docking Recovery**: `read_ui` inspects and repairs unreadable or malformed docking workspaces independently, stripping invalid fields while preserving other user preferences [apps/soundcraft/src/config.rs:41-74].

Sources: `apps/soundcraft/src/config.rs:41-108`

---

## 2. Workspace Management and Docking

Panel arrangements and window layouts are managed by `docking::Workspace` [crates/ui-egui/src/docking.rs:73-77], utilizing underlying window docking primitives. 

The application defines specific panel identifiers through the `Panel` enum:
- `Panel::Canvas`: The protected document view (Edit/Mix canvas) [crates/ui-egui/src/docking.rs:12, 34, 60]
- `Panel::Tracks`: Tracks and Groups [crates/ui-egui/src/docking.rs:13, 35]
- `Panel::Clips`: Clip list [crates/ui-egui/src/docking.rs:14, 36]
- `Panel::Midi`: MIDI Editor [crates/ui-egui/src/docking.rs:15, 37]
- `Panel::Memory`: Memory Locations [crates/ui-egui/src/docking.rs:16, 38]
- `Panel::History`: Undo History [crates/ui-egui/src/docking.rs:17, 39]

```mermaid
graph TD
    WorkspaceStruct["Workspace"] --> LayoutField["layout: Layout<Panel>"]
    WorkspaceStruct --> HiddenField["hidden: Vec<(Panel, Location<Panel>)>"]
    LayoutField --> RootNode["root: Option<Node<Panel>>"]
    LayoutField --> FloatingNodes["floating: Vec<Floating>"]
    RootNode --> CanvasCheck["validate() ensures Canvas is present and pinned"]

    classDef default stroke:#000,fill:#fff;
```
*Structure of `docking::Workspace` validation and layout containment.*

Sources: `crates/ui-egui/src/docking.rs:71-146`

Workspace validation rules enforced by `Workspace::validate` and `Workspace::validate_mix` include:
- The document view (`Panel::Canvas`) cannot float, share a tab group, or be collapsed [crates/ui-egui/src/docking.rs:110-126].
- Hidden panels cannot restore over the document view [crates/ui-egui/src/docking.rs:135-137].
- Mix window docking layouts (`validate_mix`) reject edit-only panels such as `Panel::Clips` and `Panel::Midi` [crates/ui-egui/src/docking.rs:148-154].

Sources: `crates/ui-egui/src/docking.rs:104-170`

---

## 3. Gestures, Metering, and Interactive State

User interactions on the timeline canvas are modeled via discrete mouse gestures and ballistic meters.

```mermaid
graph TD
    subgraph Natural Language Space
        NL1["Mouse Drag Selection"] --> NC1["Gesture::Select"]
        NL2["Clip Relocation"] --> NC2["Gesture::MoveClips"]
        NL3["Audio Trim Start/End"] --> NC3["Gesture::TrimStart / TrimEnd"]
        NL4["Strip Level Monitoring"] --> NC4["MeterDisplay"]
    end
    subgraph Code Entity Space
        CE1["soundcraft_ui_egui::Gesture::Select"] --> CC1["TrackId, Samples, Vec<TrackId>"]
        CE2["soundcraft_ui_egui::Gesture::MoveClips"] --> CC2["Vec<ClipId>, Samples, delta, from/to TrackId"]
        CE3["soundcraft_ui_egui::Gesture::TrimStart"] --> CC3["ClipId, TrackId, Samples"]
        CE4["soundcraft_ui_egui::MeterDisplay"] --> CC4["level: [f32; 2], hold: [f32; 2], clip: bool"]
    end
    NL1 -.-> CE1
    NL2 -.-> CE2
    NL3 -.-> CE3
    NL4 -.-> CE4

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Interaction mapping from UI gesture actions to data structures in `crates/ui-egui/src/lib.rs`.*

Sources: `crates/ui-egui/src/lib.rs:177-192`

### Key Controller Primitives
- **`Gesture`**: Represents active timeline operations including `Select`, `MoveClips`, `TrimStart`, and `TrimEnd` [crates/ui-egui/src/lib.rs:188-191]. These structures track anchors, sample offsets (`soundcraft_time::Samples`), and target tracks (`soundcraft_model::TrackId`) during drag sequences.
- **`MeterDisplay`**: Maintains real-time ballistic metering state per channel strip, tracking stereo levels (`[f32; 2]`), peak holds, hold ages, clipping indicators (`clip: bool`), and gain reduction (`gr: f32`) [crates/ui-egui/src/lib.rs:177-184].
- **`Services`**: Provides injected host callbacks (such as native file dialog pickers for opening and saving) which remain absent during headless testing and WebAssembly builds [crates/ui-egui/src/lib.rs:160-165].

Sources: `crates/ui-egui/src/lib.rs:160-192`

---

# Page: Edit Window

# Edit Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/edit_window.rs](crates/ui-egui/src/edit_window.rs)
- [crates/ui-egui/src/panels.rs](crates/ui-egui/src/panels.rs)

</details>



The Edit Window serves as the primary timeline workspace in SoundCraft (`soundcraft-ui-egui`), providing a Pro Tools-style environment for viewing, arranging, and editing audio and MIDI tracks, clips, automation, and markers. It decouples UI rendering from the core engine using asynchronous command dispatch (`app.run`, `app.engine.execute`) while maintaining strict synchronization with the session model (`soundcraft-model`).

Sources: [crates/ui-egui/src/edit_window.rs:1-64](), [crates/ui-egui/src/panels.rs:1-17]()

---

## Layout Geometry and Constants

The layout of the Edit Window is structured around fixed header widths, track columns, and dynamic vertical sizing for playlists and automation lanes.

```
+-------------------------------------------------------------------------+
| Toolbar (toolbar::show)                                                 |
+-------------------------------------------------------------------------+
| Universe (Mini-map overview)                                            |
+------------------------------------+------------------------------------+
| Track Headers (HEADER_W + COLUMNS) | Timeline Canvas (Samples / Zoom)   |
| - IO, Inserts, Sends, Comments     | - Clips, Rulers, Playhead, Grid    |
+------------------------------------+------------------------------------+
| Lower Dock Tabs (MIDI / Undo)                                           |
+-------------------------------------------------------------------------+
| Status Bar (Session Info / Rates)                                       |
+-------------------------------------------------------------------------+
```
*Diagram 1: Structural layout of the Edit Window and its panel hierarchy.*

Sources: [crates/ui-egui/src/edit_window.rs:11-26](), [crates/ui-egui/src/edit_window.rs:64-73]()

Key dimensional constants defined in `crates/ui-egui/src/edit_window.rs`:
* `HEADER_W`: Base width for track name headers (`236.0` px) [crates/ui-egui/src/edit_window.rs:11]().
* `COLUMN_W`: Width per auxiliary track view column (`112.0` px) [crates/ui-egui/src/edit_window.rs:12]().
* `RULER_H`: Height of the time ruler (`17.0` px) [crates/ui-egui/src/edit_window.rs:26]().
* `LANE_H`: Height per sub-playlist lane (`46.0` px) [crates/ui-egui/src/edit_window.rs:57]().

The function `edit_columns(s: &Session)` inspects active view flags to determine which auxiliary columns (e.g., I/O, inserts, sends, comments) are visible, feeding into `header_width(s)` [crates/ui-egui/src/edit_window.rs:15-25]().

Sources: [crates/ui-egui/src/edit_window.rs:11-26]()

---

## Coordinate Mapping and `EditLayout`

To support hit-testing, UI inspection (`ui.inspect`), and precise gesture handling, the window stores geometry metrics in the `EditLayout` struct [crates/ui-egui/src/edit_window.rs:28-47]().

```
+---------------------------------------------------------------------------+
|                              EditLayout                                   |
|  - timeline: [f32; 4]                                                     |
|  - rows: Vec<(u64, [f32; 4])>                                               |
|  - scroll_y: f32                                                          |
|  - follow_hold: bool                                                      |
|  - last_scroll: Samples                                                   |
|  - last_follow_to: Option<Samples>                                        |
+---------------------------------------------------------------------------+
       |                                           |
       v                                           v
[x_of(s, tl, at)]                           [sample_at(s, tl, x)]
Samples -> Screen X Pixel                   Screen X Pixel -> Samples
```
*Diagram 2: Data flow between session timebase (`Samples`), pixel coordinates, and `EditLayout` state tracking.*

Sources: [crates/ui-egui/src/edit_window.rs:28-55]()

### Coordinate Conversion Functions
* `x_of(s: &Session, tl: Rect, at: Samples) -> f32`: Converts absolute session time in `Samples` to horizontal screen coordinates based on `s.edit.zoom.scroll` and `samples_per_px` [crates/ui-egui/src/edit_window.rs:49-51]().
* `sample_at(s: &Session, tl: Rect, x: f32) -> Samples`: Inverse mapping from screen pixel `x` back to session time [crates/ui-egui/src/edit_window.rs:53-55]().

### Follow-Hold Mechanism
`EditLayout` tracks `follow_hold` to manage auto-scrolling during playback. If a manual pan, scrollbar interaction, universe jump, or programmatic scroll occurs while playing, `follow_hold` becomes true, pausing playhead auto-scroll until the transport restarts or the playhead is manually brought back into view [crates/ui-egui/src/edit_window.rs:35-41]().

Sources: [crates/ui-egui/src/edit_window.rs:28-55]()

---

## Canvas, Rulers, and Track Management

Track heights and playlist expansions are evaluated dynamically. The `track_height` function computes vertical dimensions based on whether a track is displaying multiple playlists (`t.view == "playlists"`):

```rust
pub fn track_height(t: &Track) -> f32 {
    let alt = if t.view == "playlists" { t.playlists.len().saturating_sub(1) as f32 * LANE_H } else { 0.0 };
    t.height.points() + alt
}
```
Sources: [crates/ui-egui/src/edit_window.rs:57-62]()

### Universe Overview
The `universe` function renders a miniature overview of the entire session model above the timeline [crates/ui-egui/src/edit_window.rs:75-112](). It iterates over non-hidden tracks and clips, projecting their temporal span onto a compact horizontal bar [crates/ui-egui/src/edit_window.rs:79-94](). Dragging or clicking within the universe rectangle issues a `"view.scroll"` command to reposition the primary timeline viewport [crates/ui-egui/src/edit_window.rs:104-111]().

Sources: [crates/ui-egui/src/edit_window.rs:75-112]()

---

## Side Panels and Docked Controls

Side panels managed via `crates/ui-egui/src/panels.rs` handle tracks, grouping, and clip bin management.

### Tracks and Groups
* `tracks_and_groups`: Renders track visibility toggles, color strips, and selection indicators [crates/ui-egui/src/panels.rs:17-43]() alongside mixer group letters (`<ALL>` and custom groups A-Z) [crates/ui-egui/src/panels.rs:45-97](). Double-clicking or using context menus dispatches selection updates (`"edit.select"`) or group toggling (`"track.group_toggle"`) [crates/ui-egui/src/panels.rs:52-95]().

### Clip List Bin
* `clip_list`: Displays unassigned source audio files and active track clips with filtering support (`clip_filter`) [crates/ui-egui/src/panels.rs:100-123](). Source files can be dragged or placed onto new tracks via `"clip.place_source"` commands [crates/ui-egui/src/panels.rs:125-132]().

Sources: [crates/ui-egui/src/panels.rs:1-132]()

---

## Command Dispatch and Gestures

User interactions on the Edit Window timeline, rulers, and headers do not mutate the session model directly. Instead, UI widgets capture inputs (clicks, drags, context menus) and translate them into string-keyed command payloads routed through `app.run` or `app.engine.execute`:

| UI Action / Gesture | Target Entity / Function | Dispatched Command / API |
| :--- | :--- | :--- |
| Universe Click/Drag | `universe()` [crates/ui-egui/src/edit_window.rs:75]() | `"view.scroll"` [crates/ui-egui/src/edit_window.rs:110]() |
| Track Visibility Toggle | `tracks_and_groups()` [crates/ui-egui/src/panels.rs:17]() | `"track.hide"` [crates/ui-egui/src/panels.rs:35]() |
| Track Selection | `tracks_and_groups()` [crates/ui-egui/src/panels.rs:17]() | `"edit.select"` [crates/ui-egui/src/panels.rs:40]() |
| Group Toggle / Actions | `tracks_and_groups()` [crates/ui-egui/src/panels.rs:17]() | `"track.group_toggle"` [crates/ui-egui/src/panels.rs:75]() |
| Clip Source Placement | `clip_list()` [crates/ui-egui/src/panels.rs:100]() | `"clip.place_source"` [crates/ui-egui/src/panels.rs:130]() |
| Dock Tab Selection | `dock_tabs()` [crates/ui-egui/src/edit_window.rs:114]() | `"window.*"` (e.g., `window.midi_editor`) [crates/ui-egui/src/edit_window.rs:130]() |

Sources: [crates/ui-egui/src/edit_window.rs:75-134](), [crates/ui-egui/src/panels.rs:17-132]()

---

# Page: Mix Window and Panels

# Mix Window and Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/edit_window.rs](crates/ui-egui/src/edit_window.rs)
- [crates/ui-egui/src/mix_window.rs](crates/ui-egui/src/mix_window.rs)
- [crates/ui-egui/src/panels.rs](crates/ui-egui/src/panels.rs)
- [crates/ui-egui/tests/docking_workflows.rs](crates/ui-egui/tests/docking_workflows.rs)

</details>



This section covers the technical architecture of the Pro Tools-style Mix window and the associated docking panels in `soundcraft-ui-egui`. It details how channel strips are rendered, how inserts, sends, preamps, and panners integrate with the session model, and how the panel docking system handles layout persistence, floating windows, and drag-and-drop operations.

---

## 1. Mix Window Layout and Channel Strips

The Mix window provides a dedicated channel strip view for every visible track in the session, excluding video tracks [crates/ui-egui/src/mix_window.rs:23](). The layout is managed by `mix_window::show` which delegates to `mix_window::content` within a horizontal scrollable container [crates/ui-egui/src/mix_window.rs:18-37]().

Channel strips support two width modes determined by `mix_window::strip_width`: 64.0 pixels for narrow mode and 98.0 pixels for standard mode [crates/ui-egui/src/mix_window.rs:14-16](). Each strip evaluates track selection state against `Session::edit.selected_tracks` to apply styling themes [crates/ui-egui/src/mix_window.rs:102-103]().

The rendering loop queries real-time multichannel peak meters from `Player::meters()` via `MeterSnapshot`, active during playback or when input monitoring is enabled on any track [crates/ui-egui/src/mix_window.rs:24-29]().

```mermaid
graph TD
    subcode [SoundApp]
    engine [Engine]
    session [Session]
    player [Player]
    snapshot [MeterSnapshot]
    mixcontent [mix_window::content]
    strip [mix_window::strip]

    subcode -->|inspects| engine
    engine -->|gets| session
    player -->|supplies peaks| snapshot
    session -->|iterates tracks| mixcontent
    mixcontent -->|passes id and snap| strip
    snapshot -->|renders levels| strip

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 1: Data flow from the session engine and player meter snapshot through to the mix window strip renderer.*

Sources: `[crates/ui-egui/src/mix_window.rs:18-38]`, `[crates/ui-egui/src/mix_window.rs:95-104]()`

---

## 2. Inserts, Sends, Preamps, and Multichannel Panning

Within each channel strip (`mix_window::strip`), sections are conditionally drawn based on view configurations (`mix_views`) and track kinds (`TrackKind`) [crates/ui-egui/src/mix_window.rs:107-152]().

### Preamp and Trim Control
Audio, instrument, and MIDI tracks allocate a fixed-height preamp block displaying a trim `DragValue` ranging from -24.0 dB to +24.0 dB [crates/ui-egui/src/mix_window.rs:111-128](). Edits trigger batched undo actions via `Engine::execute_merged` with key `mix.trim` [crates/ui-egui/src/mix_window.rs:124]().

### Instrument and Insert Slots
Tracks evaluate their `mixer.inserts` vector to populate plugin slots or instrument mappings [crates/ui-egui/src/mix_window.rs:137-145](). Instrument tracks feature an dedicated instrument slot view renderer [crates/ui-egui/src/mix_window.rs:139]().

### Multichannel Meter Ballistics
Peak levels are processed through `mix_window::channel_levels`, which applies an egui memory-stored decay ballistics calculation using `stable_dt` and a fall rate of `-26.0 dB/s` [crates/ui-egui/src/mix_window.rs:65-79]().

```mermaid
graph TD
    InputPeaks["peaks: &[f32]"] --> Calculate["channel_levels"]
    Calculate --> Decay["Apply fall rate: 10^(-26 * dt / 20)"]
    Decay --> Storage["egui::Memory Temp Data"]
    Storage --> Render["Multichannel Meter Widget"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 2: Ballistic envelope calculation pipeline for multichannel meters.*

Sources: `[crates/ui-egui/src/mix_window.rs:65-80]`, `[crates/ui-egui/src/mix_window.rs:111-146]()`

---

## 3. Side Panels and Docking Layout Management

The application UI supports flexible side panels (Tracks, Groups, Clips) and floating windows managed by the docking subsystem [crates/ui-egui/src/panels.rs:1-3]().

### Tracks and Groups Panels
`panels::tracks_and_groups` renders session track visibility toggles, color blocks, selection highlights, and group associations [crates/ui-egui/src/panels.rs:17-98](). Track list items handle click selection via `edit.select` commands and visibility toggling via `track.hide` [crates/ui-egui/src/panels.rs:34-41](). Group elements support context menus for group membership selection, activation toggling (`track.group_toggle`), and deletion (`track.ungroup`) [crates/ui-egui/src/panels.rs:82-95]().

### Clips Panel
`panels::clip_list` indexes whole audio source files (`Session::sources`) and individual track clips, providing real-time string filtering (`clip_filter`) and context menus to place audio sources onto new tracks (`clip.place_source`) [crates/ui-egui/src/panels.rs:100-132]().

### Docking Workflows and Persistence
Tests in `crates/ui-egui/tests/docking_workflows.rs` verify panel drag-and-drop operations, floating window conversions, close/reopen behaviors, and layout serialization (`UiState`) [crates/ui-egui/tests/docking_workflows.rs:38-83](). Invalid docking requests return atomic errors, guaranteeing session state and panel configurations remain valid [crates/ui-egui/tests/docking_workflows.rs:86-105]().

```mermaid
graph TD
    SoundAppStruct[SoundApp] --> UiStateStruct[UiState]
    UiStateStruct --> DockingLayout[docking::DockState]
    DockingLayout --> DockTabs[Dock Tabs]
    DockingLayout --> FloatingWindows[Floating Windows]
    DockingLayout --> SidePanels[Tracks, Groups, Clips Panels]
    
    SoundAppStruct --> EngineStruct[Engine]
    EngineStruct --> SessionStruct[Session]
    SessionStruct --> TrackModels[Track / Clip Models]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 3: Architectural relationship between application UI state, docking layout managers, and session engine models.*

Sources: `[crates/ui-egui/src/panels.rs:17-132]`, `[crates/ui-egui/tests/docking_workflows.rs:37-83]()`

---

# Page: Menus, Shortcuts and Command Palette

# Menus, Shortcuts and Command Palette

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/clip.rs](crates/engine/src/cmd/clip.rs)
- [crates/engine/src/cmd/options.rs](crates/engine/src/cmd/options.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/palette.rs](crates/ui-egui/src/palette.rs)
- [crates/ui-egui/src/shortcuts.rs](crates/ui-egui/src/shortcuts.rs)
- [crates/ui-egui/src/toolbar.rs](crates/ui-egui/src/toolbar.rs)
- [crates/ui-egui/tests/clip_gain_fader.rs](crates/ui-egui/tests/clip_gain_fader.rs)
- [crates/ui-egui/tests/shortcuts.rs](crates/ui-egui/tests/shortcuts.rs)

</details>



The UI command infrastructure in `soundcraft-ui-egui` manages menu tree construction, UI command aliases, keyboard shortcut parsing and dispatch, and command palette search. It bridges human-facing interactions (menu selections, hotkeys, and type-ahead search queries) with the headless command registry in `soundcraft-engine`.

---

## 1. Menu Tree Construction and UI Command Aliases

The UI menu bar is populated using a combination of the engine's command catalog (`soundcraft_engine::command_specs()`) and the UI-specific command array defined in `crates/ui-egui/src/menus.rs:9-74`. Each entry maps a unique UI or engine command ID to a human-readable label, a Pro Tools-style menu path (e.g., `"Window > Mix"`), and an optional keyboard shortcut string.

To resolve menu bar actions back to executable commands, `ui_aliases()` and `mix_view_aliases()` construct mapping tables (`crates/ui-egui/src/menus.rs:77-112`). Dynamic sections like mix window views (`"View > Mix Window Views > Inserts A-E"`) are registered once using `std::sync::OnceLock` to prevent per-frame heap allocations [crates/ui-egui/src/menus.rs:86-112].

```mermaid
title "Menu Tree and Alias Resolution Flow"
graph TD
    A["UserClicksMenuBarItem"] --> B["crates/ui-egui/src/menus.rs"]
    B --> C["ui_aliases()"]
    C --> D["mix_view_aliases()"]
    C --> E["UI_COMMANDS"]
    E --> F["soundcraft_engine::command_specs()"]
    F --> G["SoundApp::run(id, json!({}))"]
    G --> H["EngineExecution"]
```
*Sources: [crates/ui-egui/src/menus.rs:9-112]()*

---

## 2. Keyboard Shortcut Parsing and Dispatch

Keyboard input handling is split between declarative shortcuts defined in command specifications and context-sensitive handlers. 

### Shortcut Parsing
The `shortcuts::parse()` function converts shortcut string representations (such as `"Cmd+Shift+X"`) into egui `Modifiers` and `Key` pairs (`crates/ui-egui/src/shortcuts.rs:9-42`). It evaluates modifier flags (`Cmd`, `Shift`, `Alt`, `Ctrl`) and maps key tokens to egui `Key` enums.

### Event Dispatch Loop
The main event handler `shortcuts::handle()` inspects unconsumed keyboard events when text input is inactive (`crates/ui-egui/src/shortcuts.rs:57-86`). It first checks fixed context-dependent keys via `fixed()` (`crates/ui-egui/src/shortcuts.rs:88-172`), and if unhandled, matches against engine command specs (`soundcraft_engine::command_specs()`) using platform-aware modifier comparison (`mods_match()`) [crates/ui-egui/src/shortcuts.rs:45-50, 76-85].

### Context-Dependent and Fixed Keys
The `fixed()` function intercepts specialized keys such as:
- **Transport controls:** `Space` for `transport.toggle` or `transport.half_speed`, and `Cmd+Space` for `transport.record` [crates/ui-egui/src/shortcuts.rs:92-100].
- **Edit modes:** `F1` through `F4` for Shuffle, Slip, Spot, and Grid modes [crates/ui-egui/src/shortcuts.rs:113-122].
- **Edit tools:** `F5` through `F10` for Zoom, Trim, Selector, Grabber, Scrubber, and Pencil tools [crates/ui-egui/src/shortcuts.rs:123-134].
- **Tab-to-transient:** `Tab` or `Alt+Tab` for navigating clip boundaries or audio transients [crates/ui-egui/src/shortcuts.rs:140-167].

*Sources: [crates/ui-egui/src/shortcuts.rs:9-172], [crates/ui-egui/tests/shortcuts.rs:1-26]*

---

## 3. Command Palette Search and Subsequence Matching

The command palette provides type-ahead search across all engine and UI commands (invoked via `Window > Search` or `Cmd+Ctrl+S`) [crates/ui-egui/src/palette.rs:1-31].

### Entry Collection and Scoring
`palette::entries()` aggregates items from both `soundcraft_engine::command_specs()` and `crate::menus::UI_COMMANDS` (`crates/ui-egui/src/palette.rs:20-31`). 
The `palette::score()` function computes a match score for user queries using a two-tier strategy (`crates/ui-egui/src/palette.rs:34-59`):
1. **Substring Match:** Returns a high score (`1000 - index`) if the query string is an exact substring of the target (`crates/ui-egui/src/palette.rs:40-42`).
2. **Subsequence Match:** Allows gapped character matching for rapid fuzzy searching, penalizing score based on total gaps (`crates/ui-egui/src/palette.rs:43-58`).

```mermaid
title "Command Palette Search & Invocation Flow"
graph TD
    A["UserTypeQuery: palette.query"] --> B["palette::entries()"]
    B --> C["palette::score(hay, needle)"]
    C --> D["SortAndTruncateHits: max 14"]
    D --> E["egui::Window::show()"]
    E -->|PressEnterOrClick| F["crate::menus::invoke_menu()"]
    F --> G["SoundApp::run(id, json!({}))"]
```
*Sources: [crates/ui-egui/src/palette.rs:1-120]*

---

## 4. UI Command Integration Architecture

The following diagram maps high-level user actions across menus, shortcuts, and the command palette to their respective code entities in `crates/ui-egui`.

```mermaid
title "Natural Language Space to Code Entity Space Mapping"
graph LR
    subgraph "NaturalLanguageSpace"
        NL1["Menu Click: Window > Mix"]
        NL2["Keyboard Shortcut: Cmd+Shift+P"]
        NL3["Palette Search: Bounce Mix"]
    end

    subgraph "CodeEntitySpace"
        CE1["crates/ui-egui/src/menus.rs::UI_COMMANDS"]
        CE2["crates/ui-egui/src/shortcuts.rs::handle()"]
        CE3["crates/ui-egui/src/palette.rs::score()"]
        CE4["SoundApp::run(id, params)"]
        CE5["soundcraft_engine::Engine"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    CE1 --> CE4
    CE2 --> CE4
    CE3 --> CE4
    CE4 --> CE5
```
*Sources: [crates/ui-egui/src/menus.rs:9-74], [crates/ui-egui/src/shortcuts.rs:57-86], [crates/ui-egui/src/palette.rs:20-60]*

---

# Page: Dialogs, Windows and Editors

# Dialogs, Windows and Editors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/event.rs](crates/engine/src/cmd/event.rs)
- [crates/ui-egui/src/dialogs.rs](crates/ui-egui/src/dialogs.rs)
- [crates/ui-egui/src/extra_windows.rs](crates/ui-egui/src/extra_windows.rs)
- [crates/ui-egui/src/midi_editor.rs](crates/ui-egui/src/midi_editor.rs)
- [crates/ui-egui/src/ops_windows.rs](crates/ui-egui/src/ops_windows.rs)
- [crates/ui-egui/src/score_editor.rs](crates/ui-egui/src/score_editor.rs)
- [crates/ui-egui/src/video_track.rs](crates/ui-egui/src/video_track.rs)
- [crates/ui-egui/src/video_window.rs](crates/ui-egui/src/video_window.rs)
- [crates/ui-egui/src/windows.rs](crates/ui-egui/src/windows.rs)
- [crates/ui-egui/tests/midi_panel.rs](crates/ui-egui/tests/midi_panel.rs)

</details>



This page details the implementation of modal dialogs, secondary floating windows, event-menu operations, the MIDI editor, the score editor, and the video subsystem (`crates/ui-egui` and related engine hooks). These UI modules provide focused workflows outside the primary Edit and Mix timelines, decoupling complex multi-parameter interactions and media rendering from the main application canvas.

---

## 1. Modal Dialogs and Command Parameter Collection

Modal dialogs in SoundCraft provide form-based parameter collection for engine commands that require more configuration than a simple shortcut can supply. The `Dialog` enum defines all supported modal configurations, ranging from new session creation to strip silence and score setup [crates/ui-egui/src/dialogs.rs:11-26]().

When a menu item or command triggers a modal workflow, `Dialogs::open_for_command` inspects the command identifier, queries default paths or current session attributes, and populates the active `Dialog` variant [crates/ui-egui/src/dialogs.rs:61-110](). Path-based commands are automatically detected via `takes_path` and `path_key` by inspecting the command's parameter schema [crates/ui-egui/src/dialogs.rs:112-129]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User Selects Menu Item / Shortcut"]
    end

    subgraph "Code Entity Space"
        CommandId["Command ID string (e.g. file.bounce_mix)"]
        OpenForCmd["crates/ui-egui/src/dialogs.rs: Dialogs::open_for_command()"]
        PathCheck["crates/ui-egui/src/dialogs.rs: takes_path() / path_key()"]
        DialogEnum["crates/ui-egui/src/dialogs.rs: enum Dialog"]
        EngineExec["crates/engine/src/lib.rs: Engine::execute()"]
    end

    UserAction --> CommandId
    CommandId --> OpenForCmd
    OpenForCmd --> PathCheck
    PathCheck --> DialogEnum
    DialogEnum -->|Submit Dialog| EngineExec

    style UserAction fill:#fff,stroke:#333,stroke-width:2px
    style CommandId fill:#fff,stroke:#333,stroke-width:2px
    style OpenForCmd fill:#fff,stroke:#333,stroke-width:2px
    style PathCheck fill:#fff,stroke:#333,stroke-width:2px
    style DialogEnum fill:#fff,stroke:#333,stroke-width:2px
    style EngineExec fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `crates/ui-egui/src/dialogs.rs:1-144`

---

## 2. Secondary Floating Windows and Diagnostics

Secondary windows are managed in `crates/ui-egui/src/windows.rs`, `crates/ui-egui/src/ops_windows.rs`, and `crates/ui-egui/src/extra_windows.rs`. They render non-modal auxiliary views toggled from the Window menu.

### Audio Health and System Monitors
* **Session Audio Health (`audio_health`)**: Executes `session.audio_health` to verify loaded audio clips against source bounds, reporting missing files, alternate takes, and bounds mismatches [crates/ui-egui/src/windows.rs:27-79]().
* **Automation Window (`automation`)**: Allows bulk control of track automation modes (`Off`, `Read`, `Touch`, `Latch`, `Write`, `Trim`) and parameter flags [crates/ui-egui/src/windows.rs:88-127]().
* **Disk and System Usage (`disk_usage`, `system_usage`)**: Computes uncompressed source memory footprints (32-bit float) and track-minute storage projections [crates/ui-egui/src/windows.rs:150-158]().

### Operations and Extra Windows
Event-menu operation forms (`beat_detective`, `tempo_ops`, `time_ops`, `midi_ops`, and `rtp`) maintain persistent state in `OpsState` to drive engine edits like tempo scaling curves, time insertions, and quantitative MIDI transformations [crates/ui-egui/src/ops_windows.rs:9-63]().

The Renderer window (`renderer`) displays real-time multichannel speaker positions and object track coordinates mapped from surround panner states and output meters [crates/ui-egui/src/extra_windows.rs:85-145]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        MenuWindow["Window Menu Selection"]
    end

    subgraph "Code Entity Space"
        WinMod["crates/ui-egui/src/windows.rs: show()"]
        OpsMod["crates/ui-egui/src/ops_windows.rs: show()"]
        ExtraMod["crates/ui-egui/src/extra_windows.rs: show()"]
        AudioHealthFn["crates/ui-egui/src/windows.rs: audio_health()"]
        RendererFn["crates/ui-egui/src/extra_windows.rs: renderer()"]
        EngineExec["crates/engine/src/lib.rs: Engine::execute()"]
    end

    MenuWindow --> WinMod
    MenuWindow --> OpsMod
    MenuWindow --> ExtraMod
    WinMod --> AudioHealthFn
    ExtraMod --> RendererFn
    AudioHealthFn --> EngineExec

    style MenuWindow fill:#fff,stroke:#333,stroke-width:2px
    style WinMod fill:#fff,stroke:#333,stroke-width:2px
    style OpsMod fill:#fff,stroke:#333,stroke-width:2px
    style ExtraMod fill:#fff,stroke:#333,stroke-width:2px
    style AudioHealthFn fill:#fff,stroke:#333,stroke-width:2px
    style RendererFn fill:#fff,stroke:#333,stroke-width:2px
    style EngineExec fill:#fff,stroke:#333,stroke-width:2px
```

Sources: 
- `crates/ui-egui/src/windows.rs:1-158`
- `crates/ui-egui/src/ops_windows.rs:1-124`
- `crates/ui-egui/src/extra_windows.rs:54-145`

---

## 3. MIDI Editor

The MIDI Editor is implemented in `crates/ui-egui/src/midi_editor.rs` as a piano roll paired with a velocity lane, docked beneath the Edit window canvas.

### Target Clip Resolution
`target_clip` resolves the active MIDI clip for editing using a deterministic priority:
1. The first selected MIDI clip in `session.edit.selected_clips` [crates/ui-egui/src/midi_editor.rs:37-43]().
2. A MIDI clip intersecting the insertion point on any selected MIDI track [crates/ui-egui/src/midi_editor.rs:44-50]().
3. The first available MIDI clip on any selected MIDI track [crates/ui-egui/src/midi_editor.rs:50]().

### Piano Roll Rendering and Interaction
* **Key and Row Layout**: Pitches range from 0 to 127, rendered with alternating row colors (`is_black` pitch checks) and a fixed key column width (`KEY_W = 48.0`) [crates/ui-egui/src/midi_editor.rs:10, 54-56, 149-155]().
* **Vertical Scaling and Scrolling**: Smooth scrolling updates `MidiEditorState::top_pitch` based on pointer delta events within the roll bounds [crates/ui-egui/src/midi_editor.rs:137-142]().
* **Toolbar Operations**: Header buttons invoke whole-clip MIDI commands such as Legato (`event.change_duration`), Velocity adjustments (`event.change_velocity`), and Quantization (`event.quantize`) [crates/ui-egui/src/midi_editor.rs:87-107]().

Sources: `crates/ui-egui/src/midi_editor.rs:1-156`

---

## 4. Score Editor

The Score Editor (`crates/ui-egui/src/score_editor.rs`) visualizes the target MIDI clip or track as notation on a grand staff.

### Grand Staff Architecture
* **Diatonic Mapping**: `diatonic` maps MIDI pitch integers to scale steps relative to middle C (`C4 = 60`), calculating octave offset, staff step, and accidental requirements [crates/ui-egui/src/score_editor.rs:16-34]().
* **Staff Elements**: Draws treble and bass clefs, ledger lines for pitches outside the standard five-line staves, and vertical bar lines synchronized with the session tempo and meter map [crates/ui-egui/src/score_editor.rs:60-94]().
* **Note Heads and Stems**: Notes are rendered as filled or hollow ellipses depending on duration (`TICKS_PER_QUARTER`), complete with accidental symbols (`♯`) and directional stems with fractional flags [crates/ui-egui/src/score_editor.rs:96-141]().

Sources: `crates/ui-egui/src/score_editor.rs:1-143`

---

## 5. Video Subsystem (Track, Window, and Universe)

The video subsystem (`crates/ui-egui/src/video_track.rs` and `crates/ui-egui/src/video_window.rs`) handles container demuxing, frame decoding, and timeline visualization.

### Decoding Backend and Threading Model
* **Native Thread Worker**: On native targets, `backend::Backend` spawns a background thread (`video-decode`) communicating via channels (`std::sync::mpsc`) [crates/ui-egui/src/video_track.rs:105-132](). Frame requests implement a latest-wins drop policy, while thumbnail jobs queue up to a fixed depth (`96`) [crates/ui-egui/src/video_track.rs:134-147]().
* **Wasm Fallback**: On WebAssembly targets without thread support, decoding executes inline on the UI thread under a per-frame budget [crates/ui-egui/src/video_track.rs:5-6]().

### Video Window and Universe Views
* **Video Window (`video_window.rs`)**: Renders the current video frame at the playhead, scaled to the movie's display aspect ratio. Supports optional timecode burn-in formatted from session sample rates, tempo maps, and timecode offsets [crates/ui-egui/src/video_window.rs:21-91]().
* **Video Universe (`universe`)**: Displays an overview strip of the entire video track across the timeline, dynamically fetching and caching thumbnail textures to represent video clips [crates/ui-egui/src/video_window.rs:102-147]().

Sources:
- `crates/ui-egui/src/video_track.rs:1-185`
- `crates/ui-egui/src/video_window.rs:1-147`

---

# Page: Widgets, Theme and Fonts

# Widgets, Theme and Fonts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/build.rs](crates/ui-egui/build.rs)
- [crates/ui-egui/examples/ui_shot.rs](crates/ui-egui/examples/ui_shot.rs)
- [crates/ui-egui/src/credits.rs](crates/ui-egui/src/credits.rs)
- [crates/ui-egui/src/fonts.rs](crates/ui-egui/src/fonts.rs)
- [crates/ui-egui/src/theme.rs](crates/ui-egui/src/theme.rs)
- [crates/ui-egui/src/widgets.rs](crates/ui-egui/src/widgets.rs)
- [crates/ui-egui/tests/shared_controls.rs](crates/ui-egui/tests/shared_controls.rs)
- [crates/ui-egui/tests/theme_docking.rs](crates/ui-egui/tests/theme_docking.rs)
- [docs/contributors.md](docs/contributors.md)

</details>



This page documents the styling, custom shared widgets, dynamic font loading, build-time credits generation, and offscreen screenshot automation utilities within the `crates/ui-egui` layer of SoundCraft.

---

## 1. Custom Studio Widgets

The studio UI relies on specialized custom controls rather than default `egui` widgets to match professional DAW aesthetics (Pro Tools-style layout). These widgets handle user interactions such as dragging, clicking, hover states, tooltip display, and visual feedback for parameters like panning, metering, and track arming.

Key shared widget functions provided in `crates/ui-egui/src/widgets.rs`:
- `icon_button`: Renders an icon-based toolbar button supporting selected states (`on`) and hover tooltips [crates/ui-egui/src/widgets.rs:24-32]().
- `text_toggle`: Implements square text toggles for mute (`M`), solo (`S`), input monitoring (`I`), etc [crates/ui-egui/src/widgets.rs:34-49]().
- `rec_toggle`: Renders the track record-enable toggle button featuring a red indicator dot [crates/ui-egui/src/widgets.rs:51-58]().
- `selector_box` / `selector_box_with_tooltip`: Dropdown-style selector elements with truncated label display and drop-down indicator arrows [crates/ui-egui/src/widgets.rs:60-87]().
- `pan_knob`: A rotary control supporting vertical drag adjustments for panning/send levels (`-1.0` to `1.0`) and double-click resets [crates/ui-egui/src/widgets.rs:89-121]().
- `meter`: Vertical peak meter rendering multi-zone indicators (green, yellow, red) based on linear amplitude and hold values [crates/ui-egui/src/widgets.rs:134-157]().

```mermaid
graph TD
    UI["ui-egui UI Layer"] --> W["widgets.rs Custom Primitives"]
    W --> IB["icon_button(...)"]
    W --> TT["text_toggle(...)"]
    W --> RT["rec_toggle(...)"]
    W --> PK["pan_knob(...)"]
    W --> M["meter(...)"]
    IB --> ICONS["icons::draw(...)"]
    PK --> STATE["Interactive Drag / Double-Click Reset"]
    
    sub: "Code Entity Space"
    class UI,W,IB,TT,RT,PK,M,ICONS,STATE code;
```
*Figure 1: Custom widget hierarchy mapping natural interface controls to `crates/ui-egui/src/widgets.rs` entities.*

Sources: `crates/ui-egui/src/widgets.rs`

---

## 2. Theming and Design Tokens

SoundCraft utilizes a custom design token architecture (`Tokens`) defined in `crates/ui-egui/src/theme.rs`. Colors and styling variables are chosen to provide a high-contrast dark studio environment by default, with optional support for light and system-driven appearance modes.

- `ThemeMode`: Manages user preference options (`System`, `Light`, `Dark`) serialized in UI configuration states [crates/ui-egui/src/theme.rs:17-24]().
- `Tokens`: A large struct holding explicit `Color32` values for window backgrounds, panel fills, borders, text, transport buttons, meter segments, and fader tracks [crates/ui-egui/src/theme.rs:51-159]().
- `Tokens::DARK`: Defines the primary dark studio palette [crates/ui-egui/src/theme.rs:162-]().

```mermaid
graph TD
    ThemeMode["ThemeMode enum (System, Light, Dark)"] --> Tokens["Tokens struct (Color32 palette)"]
    Tokens --> DarkTokens["Tokens::DARK palette"]
    Tokens --> LightTokens["Dynamic Light/System Tokens"]
    DarkTokens --> Canvas["egui::Context Painting"]
    LightTokens --> Canvas
    
    sub: "Code Entity Space"
    class ThemeMode,Tokens,DarkTokens,LightTokens,Canvas code;
```
*Figure 2: Theming flow mapping theme selection states to `theme.rs` token configurations.*

Sources: `crates/ui-egui/src/theme.rs`

---

## 3. Runtime Font Loading and Discovery

To ensure crisp typography across platforms without bundling proprietary system fonts, `crates/ui-egui/src/fonts.rs` dynamically searches the host operating system for standard UI font files at runtime.

- `REGULAR` and `BOLD` constant arrays specify candidate file paths for macOS (`HelveticaNeue.ttc`), Windows (`segoeui.ttf`), and Linux/FreeBSD (`DejaVuSans.ttf`, `LiberationSans-Regular.ttf`) [crates/ui-egui/src/fonts.rs:8-27]().
- `load_from_fontconfig`: On Linux and FreeBSD targets, `fc-match` is invoked to query the system sans-serif font path and face index dynamically [crates/ui-egui/src/fonts.rs:31-51]().
- `definitions()`: Injects system-regular and system-bold fonts into `FontDefinitions` and establishes a custom proportional bold font family [crates/ui-egui/src/fonts.rs:79-97]().
- `install()`: Applies the compiled font definitions directly to the `egui::Context` [crates/ui-egui/src/fonts.rs:99-101]().

Sources: `crates/ui-egui/src/fonts.rs`

---

## 4. Credits Screen and Baked Contributors

The About window credits screen displays project contributors and AI models that assisted in development. To avoid runtime disk or network I/O, contribution records are compiled directly into the binary at build time.

- `crates/ui-egui/build.rs`: Reads `contributors/contributors.json` and `contributors/people.toml` during cargo build, parsing contributor statistics, display names, and real names according to standard rules [crates/ui-egui/build.rs:15-27]().
- `OUT_DIR/credits.rs`: Generated Rust source file containing `CONTRIBUTORS` and `MODELS` static arrays [crates/ui-egui/src/credits.rs:36]().
- `crates/ui-egui/src/credits.rs`: Defines sorting keys (`SortKey`), name display modes (`NameMode`), and formatting utilities used by the UI panels [crates/ui-egui/src/credits.rs:39-108]().

Sources: `crates/ui-egui/src/credits.rs`, `crates/ui-egui/build.rs`, `docs/contributors.md`

---

## 5. Offscreen Snapshot Example and Testing

Visual regressions and documentation screenshots are generated offscreen without spawning interactive native windows using `ui_shot.rs` and `egui_kittest`.

- `crates/ui-egui/examples/ui_shot.rs`: Initializes an offscreen `SoundApp` instance wrapped in an `egui_kittest::Harness` with a configurable canvas size and pixel ratio [crates/ui-egui/examples/ui_shot.rs:48-59]().
- Supports script-driven JSONL control inputs (`ControlRequest`) to execute commands, modify theme states (`--system-theme`), and dump rendered PNG outputs [crates/ui-egui/examples/ui_shot.rs:79-124]().

Sources: `crates/ui-egui/examples/ui_shot.rs`, `crates/ui-egui/tests/shared_controls.rs`, `crates/ui-egui/tests/theme_docking.rs`

---

# Page: Applications and Automation Interfaces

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

# Page: Desktop App

# Desktop App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/soundcraft/src/control_server.rs](apps/soundcraft/src/control_server.rs)
- [apps/soundcraft/src/graphics.rs](apps/soundcraft/src/graphics.rs)
- [apps/soundcraft/src/logging.rs](apps/soundcraft/src/logging.rs)
- [apps/soundcraft/src/main.rs](apps/soundcraft/src/main.rs)
- [apps/soundcraft/src/native_menu.rs](apps/soundcraft/src/native_menu.rs)

</details>



The desktop application for SoundCraft serves as the primary native host wrapper around the core engine and UI crates (`soundcraft-engine`, `soundcraft-ui-egui`). Built on `eframe` and `egui`, it handles platform integration tasks including the application lifecycle, native macOS menus (`muda`), Windows graphics backend selection, user preference persistence, multi-sink logging with realtime audio thread safety, and file drag-and-drop import.

---

## 1. eframe Lifecycle and Application Controller

The desktop app entry point is defined in `apps/soundcraft/src/main.rs`. It declares the main `App` struct, which encapsulates `SoundApp`, an optional reference to the application logger, and platform-specific window accessories such as `NativeMenu` on macOS [apps/soundcraft/src/main.rs:26-27]().

The `App` struct implements the `eframe::App` trait, defining four fundamental lifecycle hooks:
- `logic`: Executes every frame. It reports audio-thread log messages (`logging::AppLogger::report_audio_thread`), processes macOS native menu events and synchronizes menu item states, handles dropped files, evaluates the quit flag, and updates the window title [apps/soundcraft/src/main.rs:28-65]().
- `raw_input_hook`: Intercepts raw input events before processing, forwarding them to `SoundApp::raw_input_hook` [apps/soundcraft/src/main.rs:66-68]().
- `ui`: Renders the egui interface by calling `SoundApp::ui` [apps/soundcraft/src/main.rs:69-71]().
- `on_exit`: Triggers application shutdown. It saves preferences (`save_prefs`), flushes remaining audio-thread logs, drops the audio player instance to release allocated plugin instances, and invokes `soundcraft_engine::shutdown_plugin_hosts()` [apps/soundcraft/src/main.rs:72-81]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AppLaunch"] --> B["FrameLogic"]
        B --> C["AudioLogFlush"]
        B --> D["NativeMenuSync"]
        B --> E["FileDropHandling"]
        F["ApplicationExit"] --> G["SavePreferences"]
        G --> H["ReleasePlayerAndPlugins"]
    end

    subgraph "CodeEntitySpace"
        A --> I["apps/soundcraft/src/main.rs:173-173"]
        B --> J["apps/soundcraft/src/main.rs:28-65"]
        C --> K["apps/soundcraft/src/logging.rs:21-30"]
        D --> L["apps/soundcraft/src/native_menu.rs:100-118"]
        E --> M["apps/soundcraft/src/main.rs:44-48"]
        F --> N["apps/soundcraft/src/main.rs:72-82"]
        G --> O["apps/soundcraft/src/main.rs:127-136"]
        H --> P["apps/soundcraft/src/main.rs:79-80"]
    end
```
Sources: `apps/soundcraft/src/main.rs:26-82`, `apps/soundcraft/src/native_menu.rs:100-118`, `apps/soundcraft/src/logging.rs:21-30`

---

## 2. Native macOS Menu Integration

On macOS targets, SoundCraft bypasses egui's default window decoration menu bars in favor of a native system menu bar driven by the `muda` crate, located at `apps/soundcraft/src/native_menu.rs`.

The `NativeMenu` struct manages menu entries, tracks registered commands, listens for menu click events via an internal channel receiver (`Receiver<MenuEvent>`), and throttles synchronization passes using a `SYNC_EVERY` duration interval of `250` milliseconds [apps/soundcraft/src/native_menu.rs:14-24]().

- **Initialization**: `NativeMenu::new` builds the top-level "SoundCraft" app menu (including About, Session Info, Audio Health, and services items) and then iterates over `menus::tree()` to construct the full menu hierarchy [apps/soundcraft/src/native_menu.rs:28-58]().
- **Event Processing**: `NativeMenu::process` drains queued menu events, checks item command bindings, and executes them either via `app.run` or `menus::invoke_menu` [apps/soundcraft/src/native_menu.rs:81-97]().
- **State Synchronization**: `NativeMenu::sync` walks registered menu entries to update enabled and checked flags according to the active session and UI state [apps/soundcraft/src/native_menu.rs:100-118]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AM["MenuInitialization"] --> BM["MenuEventChannel"]
        BM --> CM["ProcessMenuClick"]
        CM --> DM["SynchronizeItemState"]
    end

    subgraph "CodeEntitySpace"
        AM --> EM["apps/soundcraft/src/native_menu.rs:28-58"]
        BM --> FM["apps/soundcraft/src/native_menu.rs:30-30"]
        CM --> GM["apps/soundcraft/src/native_menu.rs:81-97"]
        DM --> HM["apps/soundcraft/src/native_menu.rs:100-118"]
    end
```
Sources: `apps/soundcraft/src/native_menu.rs:14-126`

---

## 3. Windows Graphics Backend Selection

To prevent hard crashes caused by buggy legacy OpenGL drivers (such as AMD's `atio6axx.dll`) during wgpu adapter initialization on Windows, the desktop app explicitly restricts backend initialization prior to rendering context creation [apps/soundcraft/src/graphics.rs:1-16]().

The `graphics::configure` function inspects `NativeOptions` and restricts `wgpu_options.wgpu_setup` to `Backends::DX12` unless an explicit override is provided via environment variables or configuration [apps/soundcraft/src/graphics.rs:7-16]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        GA["WindowsGraphicsSetup"] --> GB["CheckWgpuSetup"]
        GB --> GC["ForceDirectX12Backend"]
    end

    subgraph "CodeEntitySpace"
        GA --> GD["apps/soundcraft/src/graphics.rs:7-16"]
        GB --> GE["apps/soundcraft/src/graphics.rs:8-8"]
        GC --> GF["apps/soundcraft/src/graphics.rs:14-14"]
    end
```
Sources: `apps/soundcraft/src/graphics.rs:1-47`

---

## 4. Preferences, Configuration, and File Services

User settings (including UI window states and layout metrics) are serialized to JSON within the user preferences file (`ui.json`) located inside `config_dir()` [apps/soundcraft/src/main.rs:99-136]().

- **Preferences Control**: `load_prefs` and `save_prefs` check `prefs_enabled()`, which respects the `SOUNDCRAFT_NO_PREFS` environment variable (used during headless agent tests to avoid overwriting local user state) [apps/soundcraft/src/main.rs:108-136]().
- **File Dialog Services**: The `services()` function populates `Services` with callbacks utilizing `rfd::FileDialog` to prompt users for file paths during project openings, MIDI imports, and audio file loading [apps/soundcraft/src/main.rs:138-161](). Filter extensions are categorized by purpose (e.g., `.scraft` for sessions, `.mid`/`.midi`/`.smf` for MIDI, and standard codecs for audio) [apps/soundcraft/src/main.rs:142-149]().

Sources: `apps/soundcraft/src/main.rs:99-161`

---

## 5. Logging and Audio-Thread Log Routing

The desktop app implements a robust logging framework in `apps/soundcraft/src/logging.rs` designed to capture diagnostic output without violating realtime audio thread safety rules [apps/soundcraft/src/logging.rs:1-30]().

- **Multi-Sink Output**: Log records are mirrored to standard error and `<settings dir>/logs/soundcraft.log` [apps/soundcraft/src/main.rs:9-10](). Log rotation preserves historical output by shifting `soundcraft.log` to `soundcraft.1.log` and `soundcraft.2.log` on startup [apps/soundcraft/src/logging.rs:7-10]().
- **Realtime Safety**: Standard logging calls require lock acquisitions and file I/O, which must never occur on audio threads (`cpal` callback threads, DSP render worker threads). Marked audio threads bypass direct logging: the first dropped message is captured in a fixed lock-free buffer using `try_lossy` semantics, while subsequent occurrences increment an atomic counter [apps/soundcraft/src/logging.rs:21-30](). The UI thread flushes these buffered records every frame via `AppLogger::report_audio_thread` [apps/soundcraft/src/main.rs:31-33]().
- **Filtering**: Log filtering supports `env_logger`-style directives parsed by `Filter::parse`, defaulting to `warn,soundcraft*=info` [apps/soundcraft/src/logging.rs:52,70-88]().

Sources: `apps/soundcraft/src/main.rs:31-33`, `apps/soundcraft/src/logging.rs:1-139`

---

## 6. Drag-and-Drop and File Import

Files dragged and dropped onto the eframe window canvas are detected during the `logic` frame evaluation phase [apps/soundcraft/src/main.rs:44-48](). 

Path strings extracted from `ctx.input(|i| i.raw.dropped_files...)` are passed to `open_path`, which inspects file extensions to determine the correct dispatch action [apps/soundcraft/src/main.rs:44-48, 84-97]():
- Files ending in `.scraft` invoke `"session.open"` [apps/soundcraft/src/main.rs:86-87]().
- Files ending in `.mid`, `.midi`, or `.smf` invoke `"file.import_midi"` [apps/soundcraft/src/main.rs:88-89]().
- Audio files (WAV, FLAC, MP3, etc.) invoke `"file.import_audio"` positioned at the current edit selection cursor [apps/soundcraft/src/main.rs:90-93]().

Sources: `apps/soundcraft/src/main.rs:44-97`

---

# Page: CLI and Web App

# CLI and Web App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [apps/soundcraft-cli/src/main.rs](apps/soundcraft-cli/src/main.rs)
- [apps/soundcraft-web/Cargo.toml](apps/soundcraft-web/Cargo.toml)
- [apps/soundcraft-web/Trunk.toml](apps/soundcraft-web/Trunk.toml)
- [apps/soundcraft-web/index.html](apps/soundcraft-web/index.html)
- [apps/soundcraft-web/src/main.rs](apps/soundcraft-web/src/main.rs)
- [apps/soundcraft-web/src/web.rs](apps/soundcraft-web/src/web.rs)

</details>



## Purpose and Scope
This section details the headless execution interface provided by `soundcraft-cli` and the browser deployment target managed by `soundcraft-web`. `soundcraft-cli` enables headless session inspection, audio conversion, script execution, parity reporting, and MCP (Model Context Protocol) hosting without an egui window. `soundcraft-web` provides a WebAssembly (WASM) target utilizing `eframe` (WebGPU/WebGL2) and WebAudio via `cpal`, packaging the same core engine and UI for web browsers using Trunk.

---

## 1. `soundcraft-cli` Headless Architecture and Subcommands

The CLI entry point is defined in `apps/soundcraft-cli/src/main.rs` [apps/soundcraft-cli/src/main.rs:1-161](). It parses command-line arguments and maps them to headless operations or automation backends.

### Command Dispatch and Execution Flow
The main function (`main`) inspects arguments, executes the requested subcommand, and ensures proper cleanup of plugin hosts via `soundcraft_engine::shutdown_plugin_hosts()` [apps/soundcraft-cli/src/main.rs:51-87](). 

*   `info`: Inspects audio files or `.scraft` session files, calling `soundcraft_engine::io::open_session` or `soundcraft_audio_io::probe` [apps/soundcraft-cli/src/main.rs:89-112]().
*   `convert`: Decodes an input file, optionally resamples or normalizes via `soundcraft_dsp::offline`, and encodes to a target format [apps/soundcraft-cli/src/main.rs:114-149]().
*   `plugins`: Enumerates built-in DSP plugins using `soundcraft_dsp::plugins()` [apps/soundcraft-cli/src/main.rs:76-81]().
*   `run`, `script`, `app`, `mcp`, and `parity`: Interface with automation modules from `soundcraft_automation`.

To handle pipe closure gracefully without triggering a panic (enforced by `#![deny(clippy::panic)]`), the CLI uses a custom macro `outln!` [apps/soundcraft-cli/src/main.rs:23-29]().

```mermaid
title "CLI Subcommand Dispatch to Code Entities"
graph TD
  A["CommandLineArgs"] -->|"--help/-h"| B["help_text()"]
  A -->|"info"| C["info()"]
  A -->|"convert"| D["convert()"]
  A -->|"plugins"| E["soundcraft_dsp::plugins()"]
  A -->|"mcp"| F["soundcraft_automation::mcp::Server"]
  C -->|Session| G["soundcraft_engine::io::open_session"]
  C -->|Audio| H["soundcraft_audio_io::probe"]
  D -->|Decode| I["soundcraft_audio_io::decode"]
  D -->|Resample| J["soundcraft_dsp::offline::resample"]
  D -->|Normalize| K["soundcraft_dsp::offline::normalize"]
  D -->|Encode| L["soundcraft_audio_io::encode"]
  E -->|List| M["stdout"]
```
Sources: `apps/soundcraft-cli/src/main.rs:51-149`

---

## 2. `soundcraft-web` and WASM Target Setup

The web application target is structured around `apps/soundcraft-web/src/main.rs` [apps/soundcraft-web/src/main.rs:1-29]() and `apps/soundcraft-web/src/web.rs` [apps/soundcraft-web/src/web.rs:1-70](). It builds to WebAssembly via Trunk.

### Trunk Configuration and Build Pipeline
Trunk configures asset packaging and compilation in `apps/soundcraft-web/Trunk.toml` [apps/soundcraft-web/Trunk.toml:1-10](). The HTML shell (`apps/soundcraft-web/index.html`) manages the canvas mounting and WebAudio initialization [apps/soundcraft-web/index.html:1-41]().

Because browsers restrict audio contexts until a user gesture occurs, `index.html` injects an event listener script that wraps `AudioContext` and resumes any suspended contexts upon the first `pointerdown`, `mousedown`, `touchstart`, or `keydown` event [apps/soundcraft-web/index.html:18-38]().

### Browser Execution Shell
When compiled for `wasm32`, `main.rs` delegates to `web::start()` [apps/soundcraft-web/src/main.rs:18-25](). The function `web::start()` initializes `eframe::WebLogger`, extracts the `<canvas id="soundcraft_canvas">` element, inspects URL query flags (`?webgl` for WebGL2 fallback, `?empty` for a blank session), and starts `eframe::WebRunner` [apps/soundcraft-web/src/web.rs:11-50]().

The application state is wrapped in `WebShell`, which implements `eframe::App` and forwards lifecycle calls (`logic`, `raw_input_hook`, `ui`) to `SoundApp` [apps/soundcraft-web/src/web.rs:56-70]().

```mermaid
title "Web App Initialization and WASM Shell Architecture"
graph TD
  A["BrowserStart"] -->|Trunk| B["apps/soundcraft-web/index.html"]
  B -->|GestureEvent| C["AudioContextResume"]
  A -->|CargoWasm| D["apps/soundcraft-web/src/main.rs"]
  D -->|TargetWasm32| E["apps/soundcraft-web/src/web.rs"]
  E -->|WebLogger| F["eframe::WebLogger::init"]
  E -->|QueryCheck| G["query()"]
  G -->|?empty or Demo| H["soundcraft_engine::demo::demo_engine"]
  E -->|StartRunner| I["eframe::WebRunner"]
  I -->|RenderLoop| J["WebShell"]
  J -->|Forward| K["soundcraft_ui_egui::SoundApp"]
```
Sources: `apps/soundcraft-web/src/main.rs:1-30`, `apps/soundcraft-web/src/web.rs:11-70`, `apps/soundcraft-web/index.html:1-41`

---

# Page: Control Protocol and MCP

# Control Protocol and MCP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/soundcraft-cli/Cargo.toml](apps/soundcraft-cli/Cargo.toml)
- [contributors/people.toml](contributors/people.toml)
- [crates/automation/Cargo.toml](crates/automation/Cargo.toml)
- [crates/automation/src/lib.rs](crates/automation/src/lib.rs)
- [crates/automation/src/mcp.rs](crates/automation/src/mcp.rs)
- [crates/engine/src/inspect.rs](crates/engine/src/inspect.rs)
- [crates/ui-egui/Cargo.toml](crates/ui-egui/Cargo.toml)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/mcp.md](docs/mcp.md)

</details>



SoundCraft provides comprehensive external control mechanisms designed for test harnesses, shell scripts, and AI agents. Every menu item, button, mouse gesture, and keystroke maps directly to an engine command or synthetic UI input event. External control is exposed through a newline-delimited JSON TCP control channel in the desktop application and a Model Context Protocol (MCP) server (`soundcraft-automation`) communicating over stdio.

Sources: `docs/control-protocol.md:1-14()`, `docs/mcp.md:1-12()`, `crates/automation/src/lib.rs:1-8()`

---

## 1. Control Protocol Architecture & Wire Format

The desktop application can open a TCP control channel via the `--control <port>` command-line flag (`0` automatically selects an ephemeral port and prints `SOUNDCRAFT_CONTROL_PORT=…` to stderr). The wire format consists of newline-delimited JSON objects over TCP on `127.0.0.1`. Each request line contains a unique numeric `id`, a string `method`, and a `params` object. Each response line returns the corresponding `id`, an `ok` boolean flag, and either `result` or `error`.

```json
{"id": 1, "method": "engine.execute", "params": {"command": "track.new", "params": {"count": 2, "format": "Stereo"}}}
{"id": 1, "ok": true, "result": {"tracks": [12, 13]}}
```

When testing automation profiles, setting `SOUNDCRAFT_CONFIG_DIR` isolates user preferences, autosaves, presets, and logs to a specified directory. Automated test runs execute with `--no-audio` to disable the output player while permitting pre-armed input monitoring or recording fixtures.

Sources: `docs/control-protocol.md:9-37()`

### Diagram: Control Protocol Communication Flow

```mermaid
sequenceDiagram
    participant "External Client" as Client
    participant "SoundApp (TCP Server)" as App
    participant "Engine" as Engine

    Client->>App: "JSON-lines TCP Request ({id, method, params})"
    App->>Engine: "dispatch method / execute command"
    Engine-->>App: "Result or Error"
    App-->>Client: "JSON-lines TCP Response ({id, ok, result})"
```

Sources: `docs/control-protocol.md:27-37()`, `crates/automation/src/lib.rs:68-133()`

---

## 2. Backend Abstraction: Headless vs Remote

The `soundcraft-automation` crate defines a unified `Backend` trait that abstracts execution across headless in-process engine instances and remote TCP control sockets.

```rust
pub trait Backend {
    fn call(&mut self, method: &str, params: Value) -> Result<Value, String>;
    fn has_ui(&self) -> bool;
    fn describe(&self) -> String;
}
```

- **`Headless`**: Wraps an in-process `Engine` instance without a graphical UI or audio device. It handles engine commands, session inspection, and command listing directly. Calls to `ui.*` methods return an error indicating that a desktop app connection is required.
- **`Remote`**: Implements a TCP client connecting to a running desktop application's `--control` port, managing request serialization, timeouts, and automatic socket reconnection on broken pipes.

Sources: `crates/automation/src/lib.rs:18-133()`

### Diagram: Backend Trait Entity Mapping

```mermaid
classDiagram
    class Backend {
        <<trait>>
        +call(method: &str, params: Value) Result~Value, String~
        +has_ui() bool
        +describe() String
    }
    class Headless {
        +Engine engine
        +call(method: &str, params: Value) Result~Value, String~
        +has_ui() bool
        +describe() String
    }
    class Remote {
        +String addr
        +Option~TcpStream, BufReader~TcpStream~~ conn
        +u64 next_id
        +call(method: &str, params: Value) Result~Value, String~
        +has_ui() bool
        +describe() String
    }
    Backend <|-- Headless : implements
    Backend <|-- Remote : implements
    Headless --> Engine : owns
```

Sources: `crates/automation/src/lib.rs:18-133()`

---

## 3. Inspection and State Reflection (`ui.inspect` & `session.inspect`)

To allow scripts and AI agents to verify edits and state changes without relying solely on image rendering, SoundCraft provides detailed structural JSON views of the session and user interface.

- **`session.inspect`**: Formatted via `crates/engine/src/inspect.rs`, this function returns the complete session state, including session metadata, tempo and meter maps, tracks (with clips, sample offsets, gain values, automation points, inserts, and sends), busses, markers, groups, source pools (including `loaded` boolean status), edit selections, and transport status.
- **`ui.inspect`**: Reports active windows, panel docking states, front dialogs, window dimensions, playback position, active audio devices, and layout rectangles (`edit_layout`) for precise synthetic pointer clicking.

Sources: `docs/control-protocol.md:45-46()`, `crates/engine/src/inspect.rs:73-92()`

### Diagram: Session Inspection Data Flow

```mermaid
graph TD
    subcode ["Code Entity Space"]
    Engine["Engine struct"]
    Inspect["soundcraft_engine::inspect::session()"]
    Model["soundcraft_model (Track, Clip, Mixer)"]
    Json["serde_json::Value"]
    end

    subnlp ["Natural Language Space"]
    ClientReq["session.inspect API request"]
    AgentVerify["Agent verification of tracks/clips/mix"]
    end

    ClientReq --> Inspect
    Engine --> Inspect
    Inspect --> Model
    Inspect --> Json
    Json --> AgentVerify
```

Sources: `crates/engine/src/inspect.rs:73-92()`, `crates/automation/src/lib.rs:50-52()`

---

## 4. Model Context Protocol (MCP) Server

The `soundcraft-automation` crate includes an MCP server implementation (`soundcraft-automation::mcp::Server`) communicating via stdio using newline-delimited JSON-RPC 2.0. This exposes SoundCraft capabilities as structured MCP tools and resources to LLMs such as Claude.

The server registers a suite of tools defined in `tool_definitions()`:
- **`list_commands`**: Queries available commands, labels, menu paths, shortcuts, and parameter schemas.
- **`execute`**: Executes a single command by ID with JSON parameters.
- **`batch`**: Executes an ordered sequence of command calls with optional `keep_going` error-tolerance.
- **`inspect_session`**: Retrieves the complete session hierarchy.
- **`new_session`**, **`open_session`**, **`save_session`**: File operations and template initialization (`blank`, `demo`).
- **`import_audio`**: Imports audio files onto new or existing tracks.
- **`bounce_mix`**: Renders the session mix to disk and returns peak dBFS and integrated LUFS metrics.
- **`screenshot`**, **`ui_inspect`**, **`ui_set`**, **`menu_invoke`**, **`click`**, **`drag`**, **`key`**: GUI control tools restricted to desktop app connections (`APP_ONLY`).

Sources: `docs/mcp.md:1-44()`, `crates/automation/src/mcp.rs:1-99()`

### Diagram: MCP Server Tool Dispatch Architecture

```mermaid
graph TD
    subcode ["Code Entity Space"]
    Stdio["Stdio / JSON-RPC 2.0"]
    Server["soundcraft_automation::mcp::Server"]
    BackendTrait["soundcraft_automation::Backend"]
    end

    subnlp ["Natural Language Space"]
    LLM["AI Agent (Claude)"]
    ToolCall["MCP Tool Call (e.g. execute, inspect_session)"]
    end

    LLM --> Stdio
    Stdio --> Server
    Server --> ToolCall
    ToolCall --> BackendTrait
```

Sources: `crates/automation/src/lib.rs:18-24()`, `crates/automation/src/mcp.rs:16-123()`

---

# Page: Video Subsystem

# Video Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/video/Cargo.toml](crates/video/Cargo.toml)
- [crates/video/src/convert.rs](crates/video/src/convert.rs)

</details>



The `soundcraft-video` crate provides container demuxing (MP4/MOV), multi-format video decoding (H.264, ProRes, Motion JPEG), and high-performance color conversion to RGBA (`[crates/video/Cargo.toml:1-26]()`). It supplies the DAW timeline with synchronized video frames, thumbnails, and playback facilities necessary for post-production and film scoring workflows.

For detailed information on the decoding pipeline, see [H.264 Decoder](#7.1). For details on DAW tracks, UI windows, and synchronization, see [Video Integration in the DAW](#7.2).

---

## Architecture and Sub-Topics

The video subsystem is structured around container parsing, decoding raw bitstreams into planar Y'CbCr formats, and transforming those planes into packed RGBA buffers suitable for UI rendering via egui or image export. 

```mermaid
title "Video Subsystem Component Architecture"
graph TD
    Container["MP4 / MOV Container Demuxer"] -->|Encoded Bitstream| H264Dec["soundcraft-video H.264 Decoder (#7.1)"]
    H264Dec -->|Planar Y'CbCr| Convert["crates/video/src/convert.rs planar_to_rgba"]
    Convert -->|Packed RGBA| Scale["crates/video/src/convert.rs scale_rgba"]
    Scale -->|Scaled RGBA| DAW["Video Integration (#7.2) / UI Window"]
```
Sources: `crates/video/Cargo.toml:1-27`, `crates/video/src/convert.rs:1-171`

---

## Pixel Conversion and Color Spaces

The video subsystem includes a dedicated color conversion module (`[crates/video/src/convert.rs:1-55]`) that maps planar Y'CbCr frames into packed RGBA buffers (`[crates/video/src/convert.rs:59-87]()`). 

Key components of the conversion pipeline include:
- **Matrix Coefficients**: `Matrix` struct (`[crates/video/src/convert.rs:4-11]`) constructs conversion matrices supporting both BT.601 (SD) and BT.709 (HD) specifications, handling both limited range (`16..235`) and full range (`0..255`) encodings (`[crates/video/src/convert.rs:13-37]`).
- **Planar to RGBA**: `planar_to_rgba` (`[crates/video/src/convert.rs:59-87]`) processes subsampled chroma planes (such as 4:2:0 or 4:2:2 formats) and outputs a contiguous RGBA buffer.
- **Downscaling**: `scale_rgba` (`[crates/video/src/convert.rs:89-128]`) performs area-average downscaling or nearest-neighbor upscaling to generate low-resolution timeline thumbnails efficiently.

```mermaid
title "Pixel Conversion Data Flow"
graph LR
    YUV["Planar Y'CbCr Planes"] --> Conv["Matrix::rgb & planar_to_rgba"]
    Conv --> RGBA["Packed RGBA Buffer"]
    RGBA --> Down["scale_rgba Thumbnailer"]
    Down --> UI["egui Texture Canvas"]
```
Sources: `crates/video/src/convert.rs:1-171`

---

## Child Pages

- [H.264 Decoder](#7.1) — Bitstream parsing, CAVLC/CABAC entropy decoding, intra/inter prediction, deblocking, and DPB management.
- [Video Integration in the DAW](#7.2) — Video tracks, import/relink, playback sync, and the dedicated video window.

---

# Page: H.264 Decoder

# H.264 Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/video/src/bitstream.rs](crates/video/src/bitstream.rs)
- [crates/video/src/h264/cabac.rs](crates/video/src/h264/cabac.rs)
- [crates/video/src/h264/cavlc.rs](crates/video/src/h264/cavlc.rs)
- [crates/video/src/h264/deblock.rs](crates/video/src/h264/deblock.rs)
- [crates/video/src/h264/decoder.rs](crates/video/src/h264/decoder.rs)
- [crates/video/src/h264/dpb.rs](crates/video/src/h264/dpb.rs)
- [crates/video/src/h264/inter.rs](crates/video/src/h264/inter.rs)
- [crates/video/src/h264/intra.rs](crates/video/src/h264/intra.rs)

</details>



## Purpose and Scope
The H.264 decoder subsystem within `soundcraft-video` implements a standards-compliant, high-performance H.264/AVC baseline/main/high profile decoder written entirely in pure Rust. It handles raw byte stream parsing (Annex-B and length-prefixed NALs), bit-level decoding via Exp-Golomb codes, entropy decoding through both CAVLC and CABAC engines, spatial intra and temporal inter prediction, standard-compliant deblocking filtering, and complete Decoded Picture Buffer (DPB) management with reordering, reference marking, and bumping [crates/video/src/bitstream.rs:1-7](), [crates/video/src/h264/decoder.rs:1-8]().

---

## Bitstream Parsing and RBSP Handling
The raw video stream is broken down into Network Abstraction Layer (NAL) units using Annex-B byte stream splitters or length-prefixed formats. The `BitReader` struct provides an MSB-first bitstream reader with support for zero-padded peeking, bit skipping, byte alignment, and exponential-Golomb codes (`ue(v)` for unsigned and `se(v)` for signed codes) [crates/video/src/bitstream.rs:30-145]().

```mermaid
graph TD
    subgraph "Bitstream Utilities"
        A["BitReader::new"] --> B["BitReader::read_bits"]
        B --> C["BitReader::read_ue"]
        B --> D["BitReader::read_se"]
    end
    subgraph "NAL Processing"
        E["annexb_nals"] --> F["unescape_rbsp"]
        F --> G["Decoder::decode"]
    end
    C --> G
    D --> G

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram: Bitstream Parsing Flow to Decoder Architecture*

Sources: `crates/video/src/bitstream.rs:1-165()`, `crates/video/src/h264/decoder.rs:1-15()`

---

## Entropy Decoding: CAVLC and CABAC
The decoder supports two primary entropy decoding modes depending on the slice configuration:

### CAVLC (Context-Adaptive Variable-Length Coding)
Implemented in `crates/video/src/h264/cavlc.rs`, CAVLC parses residual blocks (`residual_block`) using prebuilt VLC tables (`VlcTable`) mapped via coefficient token classes (`nC`). It decodes `TotalCoeff`, `TrailingOnes`, level prefixes/suffixes, total zeros, and run-before values into transform coefficient arrays [crates/video/src/h264/cavlc.rs:1-180]().

### CABAC (Context-Adaptive Binary Arithmetic Coding)
Implemented in `crates/video/src/h264/cabac.rs`, the `Cabac` engine executes arithmetic decoding operations (9.3.1.2) using range table lookups (`RANGE_TAB_LPS`), context initializations (`init_contexts` based on `CABAC_INIT_MN`), decision decoding (`decode_decision`), and state transitions (`NEXT_STATE`) [crates/video/src/h264/cabac.rs:1-165]().

```mermaid
graph TD
    subgraph "Entropy Decoding Dispatch"
        H["SliceHeader::slice_type"] --> I{"is_cabac?"}
        I -->|Yes| J["Cabac::new"]
        I -->|No| K["residual_block"]
        J --> L["Cabac::decode_decision"]
        K --> M["VlcTable::decode"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram: Entropy Decoding Path Selection*

Sources: `crates/video/src/h264/cavlc.rs:1-180()`, `crates/video/src/h264/cabac.rs:1-165()`

---

## Prediction Engine: Intra and Inter

### Intra Prediction
Intra prediction supports Intra_4x4 (`pred4x4`), Intra_8x8 (`pred8x8`), and Intra_16x16 modes. Neighboring reference samples are loaded and checked for availability via `Avail`, feeding directional and DC prediction algorithms (`pred_nxn`) [crates/video/src/h264/intra.rs:1-195]().

### Inter Prediction
Inter prediction handles motion compensation and sub-sample interpolation (8.4.2.2). The luma interpolation path (`mc_luma` / `mc_luma_win`) utilizes 6-tap filters (`tap6`, `htap_row`, `vtap_row`) across quarter-sample fractional offsets to reconstruct reference blocks [crates/video/src/h264/inter.rs:1-182]().

```mermaid
graph TD
    subgraph "Prediction Subsystem"
        N["SliceDecoder::decode_mb"] --> O{"Macroblock Type"}
        O -->|Intra| P["pred4x4 / pred8x8"]
        O -->|Inter| Q["mc_luma_win"]
        P --> R["Planes"]
        Q --> R
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram: Macroblock Prediction Routing*

Sources: `crates/video/src/h264/intra.rs:1-195()`, `crates/video/src/h264/inter.rs:1-182()`

---

## Deblocking Filter
The deblocking filter (8.7) smooths blocking artifacts across macroblock and 4x4/8x8 block boundaries for progressive frames. Boundary strength (`bS`) is computed using motion vector differences and reference picture indices via `motion_bs` [crates/video/src/h264/deblock.rs:1-74](). Filtering is applied branch-free across vector lanes via `filter_lanes` to maximize vectorization efficiency [crates/video/src/h264/deblock.rs:148-183]().

Sources: `crates/video/src/h264/deblock.rs:1-183()`

---

## Decoded Picture Buffer (DPB) Management
The Decoded Picture Buffer (`Dpb`) manages reference frame marking (`RefMark`), reference list construction (`build_ref_lists`), sliding window memory management, frame number gap filling (`fill_frame_num_gap`), and output reordering / bumping (`bump`, `flush`) [crates/video/src/h264/dpb.rs:1-180]().

```mermaid
graph TD
    subgraph "DPB Lifecycle"
        S["Decoder::decode_picture"] --> T["Dpb::build_ref_lists"]
        T --> U["SliceDecoder::decode"]
        U --> V["Dpb::bump"]
        V --> W["Output"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram: DPB Reference and Output Pipeline*

Sources: `crates/video/src/h264/dpb.rs:1-180()`

---

## Top-Level Decoder Pipeline and Concurrency
The main `Decoder` struct coordinates SPS/PPS registry stores, NAL parsing, POC state tracking, and picture reordering [crates/video/src/h264/decoder.rs:80-101](). Using the `threads` feature, macroblock row decoding jobs are scheduled across a `rayon` thread pool (`Decoder::with_threads`), allowing concurrent multi-picture decoding with inter-row synchronization dependencies [crates/video/src/h264/decoder.rs:1-10], [crates/video/src/h264/decoder.rs:145-184]().

Sources: `crates/video/src/h264/decoder.rs:1-184()`

---

# Page: Video Integration in the DAW

# Video Integration in the DAW

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/cmd/video.rs](crates/engine/src/cmd/video.rs)
- [crates/ui-egui/src/video_track.rs](crates/ui-egui/src/video_track.rs)
- [crates/video/examples/test_movie.rs](crates/video/examples/test_movie.rs)

</details>



## Purpose and Scope

This page details the video integration architecture within SoundCraft, which provides picture-to-audio synchronization, video track management, container demuxing, and thumbnail generation for the timeline. 

SoundCraft separates session metadata management (handled by the engine and stored in `soundcraft-model`) from heavy video decoding and rendering (delegated entirely to the UI layer using `soundcraft-video`). Video audio is treated as picture reference only and remains silent in audio mixing paths.

---

## 1. Video Tracks and Engine Commands

The audio engine stores video references as `VideoSource` entries within the session document model while delegating all decoding responsibilities to the UI. The command catalog registers specific video commands in `crates/engine/src/cmd/video.rs`:

- `video.online`: Toggles the online/offline state of the video track and window via `video.offline` edit flags.
- `video.offset`: Shifts video clip positioning on timeline tracks relative to session timecode.
- `video.list`: Queries all loaded movies, checking file presence on disk (`is_file()`), codec parameters, frame rates, and associated track clip counts.

```rust
pub const OFFLINE_FLAG: &str = "video.offline";
```
*Cited from [crates/engine/src/cmd/video.rs:11-12]().*

```rust
pub fn specs() -> Vec<CommandSpec> {
    vec![
        cmd!(noundo "video.online", "Video Track Online", ["Options"], None, "{value?: bool} (toggles when omitted) — when offline the Video window and the Video track stop decoding pictures", always, |e, p| {
            let s = e.session_mut();
            let online = p.get("value").and_then(Value::as_bool).unwrap_or(s.edit.flag(OFFLINE_FLAG));
            s.edit.set_flag(OFFLINE_FLAG, !online);
            Ok(json!({"value": online}))
        }),
        // ...
    ]
}
```
*Cited from [crates/engine/src/cmd/video.rs:14-21]().*

### Diagram: Video Command Dispatch and Engine State

```mermaid
graph TD
    UserAction["User Action / UI Menu"] -->|Executes| CmdExec["Engine::execute"]
    CmdExec -->|Dispatches| VideoSpecs["video::specs()"]
    VideoSpecs -->|Modifies| SessionState["Session.edit flags & Session.videos"]
    SessionState -->|Offline Flag| OfflineCheck["OFFLINE_FLAG check"]
    
    subgraph EngineCrate [crates/engine/src/cmd/video.rs]
        VideoSpecs
        CmdExec
    end
    
    subgraph ModelCrate [soundcraft_model]
        SessionState
    end

    Sources: crates/engine/src/cmd/video.rs:14-45
```

---

## 2. UI Decoding and Worker Pipeline

Decoding and thumbnail generation run asynchronously on native targets using a dedicated worker thread, or synchronously on WebAssembly due to threading limitations. The UI implementation resides in `crates/ui-egui/src/video_track.rs`.

The `Worker` struct manages open movie handles (`Movie`), caching a limited number of instances before purging. The `Backend` struct handles inter-thread communication via channels (`std::sync::mpsc`), keeping frame request queues responsive by enforcing a "latest-wins" policy for playhead positions and discarding stale thumbnail requests when scrolling.

```rust
struct Worker {
    movies: HashMap<MovieKey, Result<Movie, String>>,
}

impl Worker {
    fn open(&mut self, key: MovieKey, path: &str, out: &mut Vec<Done>) -> Option<&mut Movie> {
        if !self.movies.contains_key(&key) {
            let m = open_movie(path);
            out.push(Done::Info(key, m.as_ref().map(|m| m.info().clone()).map_err(Clone::clone)));
            if self.movies.len() >= 8 {
                self.movies.clear();
            }
            self.movies.insert(key, m);
        }
        self.movies.get_mut(&key).and_then(|m| m.as_mut().ok())
    }
}
```
*Cited from [crates/ui-egui/src/video_track.rs:51-68]().*

```rust
pub struct Backend {
    shared: Arc<(Mutex<Queue>, Condvar)>,
    rx: Receiver<Done>,
}

impl Backend {
    pub fn new(ctx: egui::Context) -> Option<Backend> {
        let shared = Arc::new((Mutex::new(Queue::default()), Condvar::new()));
        let (tx, rx) = channel();
        let s2 = Arc::clone(&shared);
        std::thread::Builder::new().name("video-decode".into()).spawn(move || run(&s2, &tx, &ctx)).ok()?;
        Some(Backend { shared, rx })
    }
}
```
*Cited from [crates/ui-egui/src/video_track.rs:120-132]().*

### Diagram: Video Decoding Architecture

```mermaid
graph TD
    UIThread["egui UI Thread"] -->|Submit Job| BackendQueue["Backend::submit"]
    BackendQueue -->|Mutex & Condvar| CondvarNotify["Condvar::notify_one"]
    CondvarNotify -->|Awakens| DecodeThread["video-decode thread"]
    
    subgraph WorkerLoop [Worker Thread Execution]
        DecodeThread --> WorkerRun["Worker::run"]
        WorkerRun --> OpenMovie["Worker::open"]
        OpenMovie --> MovieDec["Movie::frame_at / thumbnail_at"]
    end
    
    MovieDec -->|Sends Done::Frame / Done::Thumb| RxChannel["Receiver<Done>"]
    RxChannel -->|Polls Results| UIThread
    
    subgraph UICrate [crates/ui-egui/src/video_track.rs]
        UIThread
        BackendQueue
        WorkerRun
    end

    Sources: crates/ui-egui/src/video_track.rs:51-90, crates/ui-egui/src/video_track.rs:120-164
```

---

## 3. Playback Synchronization and Media Management

Video tracks do not contribute audio to the master mix. As verified by engine tests, mixing or bouncing a session containing video tracks results in complete silence from the video clips themselves:

```rust
    #[test]
    fn video_clips_are_silent_in_the_mix() {
        let (mut e, t) = video_engine();
        assert!(matches!(e.session().track(t).unwrap().clips()[0].content, ClipContent::Video { .. }));
        e.session_mut().add_track(TrackKind::Master, ChannelFormat::Stereo, None);
        let dir = std::env::temp_dir().join(format!("sc-video-bounce-{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let out = dir.join("mix.wav");
        e.execute("file.bounce_mix", &json!({"path": out.to_string_lossy(), "start": 0, "end": 96_000, "dither": false})).unwrap();
        let (_, buf) = soundcraft_audio_io::decode(&std::fs::read(&out).unwrap(), Some("wav")).unwrap();
        assert!(buf.channels.iter().flatten().all(|x| *x == 0.0));
        let _ = std::fs::remove_dir_all(dir);
    }
```
*Cited from [crates/engine/src/cmd/video.rs:127-138]().*

Synthetic test movies can be generated for testing and verification using the `test_movie` example utility:

```rust
fn main() {
    let mut args = std::env::args().skip(1);
    let out = args.next().unwrap_or_else(|| "test_pattern.mp4".into());
    let secs = args.next().and_then(|s| s.parse().ok()).unwrap_or(4);
    match soundcraft_video::synth::test_pattern_mp4(secs).map(|b| std::fs::write(&out, b)) {
        Ok(Ok(())) => println!("wrote {out}"),
        Ok(Err(e)) => eprintln!("{out}: {e}"),
        Err(e) => eprintln!("{e}"),
    }
}
```
*Cited from [crates/video/examples/test_movie.rs:5-14]().*

Sources:
- `crates/engine/src/cmd/video.rs:127-138`
- `crates/video/examples/test_movie.rs:5-14`

---

# Page: Build Tooling, CI and Packaging

# Build Tooling, CI and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



The `soundcraft` repository relies on a robust build automation and release infrastructure centered around a custom workspace task runner (`cargo xtask`), automated continuous integration pipelines, and cross-platform packaging scripts. This page provides a high-level overview of how code quality gates, dependency layering rules, asset attributions, and distribution binaries are managed.

For detailed information, refer to the child pages:
- [cargo xtask Gates](#8.1)
- [CI Workflows and Releases](#8.2)
- [Packaging and Assets](#8.3)

---

## 8.1 cargo xtask Gates

All repository-level checks are orchestrated via `cargo xtask` [xtask/src/main.rs:1-180] which acts as a unified runner for formatting, linting, dependency boundary validation, asset tracking, WebAssembly compilation checks, and version management. The primary entry point `ci()` executes a strict sequence of validation steps to ensure repository health before any changes merge [xtask/src/main.rs:147-169].

```mermaid
graph TD
    sub5["Xtask Runner Entry"] --> sub6["fn main() xtask/src/main.rs:171-180"]
    sub6 --> sub7["fn ci() xtask/src/main.rs:147-169"]
    
    sub7 --> sub8["fn cargo fmt -- --check"]
    sub7 --> sub9["fn cargo clippy --workspace"]
    sub7 --> sub10["fn cargo test --workspace"]
    sub7 --> sub11["fn assets() xtask/src/main.rs:86-113"]
    sub7 --> sub12["fn layers() xtask/src/main.rs:41-81"]
    sub7 --> sub13["fn wasm() xtask/src/main.rs:134-145"]
```
*Figure 1: Xtask validation pipeline executing the `ci` subcommand.*

Sources: [xtask/src/main.rs:1-180], [ROADMAP.md:105-112]

---

## 8.2 CI Workflows and Releases

Continuous integration workflows validate the codebase across multiple operating systems and architectures. The CI pipelines invoke `cargo xtask ci` to enforce strict formatting, linting, tests, asset verification, layer boundaries, and WebAssembly compatibility [xtask/src/main.rs:147-169]. Release orchestration handles packaging binaries, generating checksums, and building deployment artifacts for desktop and web targets.

For details, see [CI Workflows and Releases](#8.2).

Sources: [ROADMAP.md:105-112], [xtask/src/main.rs:147-169]

---

## 8.3 Packaging and Assets

Packaging rules ensure that all binary distributions include the required icons, fonts, media files, and mandatory attribution disclosures. The `assets()` check scans git-tracked files against `ATTRIBUTION.md` to prevent uncredited binary assets from entering the distribution bundles [xtask/src/main.rs:86-113]. 

```mermaid
graph TD
    sub14["Git Tracked Files"] --> sub15["fn assets() xtask/src/main.rs:86-113"]
    sub15 --> sub16["Check Asset Extension ASSET_EXT xtask/src/main.rs:83-84"]
    sub16 --> sub17["Verify ATTRIBUTION.md Rows xtask/src/main.rs:101-102"]
    sub17 --> sub18{{"Asset Covered?"}}
    sub18 -- Yes --> sub19["Pass Validation"]
    sub18 -- No --> sub20["Error: Missing Attribution Row xtask/src/main.rs:111-112"]

    sub21["Crate Layering Registry LAYERS xtask/src/main.rs:20-35"] --> sub22["fn layers() xtask/src/main.rs:41-81"]
    sub22 --> sub23{{"Upward Dependency?"}}
    sub23 -- Yes --> sub24["Error: Layer Violation xtask/src/main.rs:70-70"]
    sub23 -- No --> sub25["Layering OK xtask/src/main.rs:75-76"]
```
*Figure 2: Asset attribution verification and crate layering checks.*

For details, see [Packaging and Assets](#8.3).

Sources: [xtask/src/main.rs:20-84], [xtask/src/main.rs:86-113]

---

# Page: cargo xtask Gates

# cargo xtask Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ATTRIBUTION.md](ATTRIBUTION.md)
- [ROADMAP.md](ROADMAP.md)
- [packaging/macos/package.sh](packaging/macos/package.sh)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



## Purpose and Scope

The `cargo xtask` workspace automation tool acts as the repository gatekeeper for SoundCraft. Defined in `xtask/src/main.rs` [xtask/src/main.rs:1-8](), it provides custom subcommands that enforce workspace layering rules, check asset licensing attributes, verify WebAssembly compilation targets, run automated checks, and generate parity reports. Developers and CI pipelines invoke these subcommands to maintain strict clean-room isolation, prevent circular dependencies or upward layer leakage, and ensure compliance across the pure-Rust codebase.

Sources: [xtask/src/main.rs:1-8]()

---

## The `ci` Subcommand

The `ci` gate runs a sequence of validation steps in order, aborting and reporting a failure on the first encountered error [xtask/src/main.rs:147-169](). 

The steps executed by `ci()` are:
1. `fmt`: Checks code formatting using `cargo fmt --all -- --check` [xtask/src/main.rs:149]().
2. `clippy`: Evaluates lint rules across all targets using `cargo clippy --workspace --all-targets -- -D warnings` [xtask/src/main.rs:150]().
3. `test`: Executes workspace unit and integration tests via `cargo test --workspace` [xtask/src/main.rs:151]().
4. `assets`: Verifies asset attribution via `assets()` [xtask/src/main.rs:86-113]().
5. `layers`: Enforces architectural crate layering via `layers()` [xtask/src/main.rs:41-81]().
6. `wasm`: Validates WebAssembly targets via `wasm()` [xtask/src/main.rs:119-145]().

```mermaid
Title: "Xtask CI Pipeline Execution Flow"

graph TD
    subgraph "xtask/src/main.rs"
    MainEntry["main()"] --> DispatchCI["ci()"]
    DispatchCI --> StepFmt["fmt: cargo fmt --all"]
    DispatchCI --> StepClippy["clippy: cargo clippy"]
    DispatchCI --> StepTest["test: cargo test"]
    DispatchCI --> StepAssets["assets: assets()"]
    DispatchCI --> StepLayers["layers: layers()"]
    DispatchCI --> StepWasm["wasm: wasm()"]
    end

    StepFmt -->|Success| StepClippy
    StepClippy -->|Success| StepTest
    StepTest -->|Success| StepAssets
    StepAssets -->|Success| StepLayers
    StepLayers -->|Success| StepWasm
    StepWasm -->|Success| SuccessOut["Ok(())"]
```
Sources: [xtask/src/main.rs:147-169]()

---

## The `layers` Subcommand and Crate Layering Rules

The `layers` gate enforces the L0-L6 architecture rules across all workspace crates [xtask/src/main.rs:41-81](). It parses workspace structure using `cargo metadata --format-version 1 --no-deps` [xtask/src/main.rs:42-44] and inspects dependency graphs against predefined constants:

- `LAYERS`: Maps crate names (sans `soundcraft-`) to layer indices `0` through `6` [xtask/src/main.rs:20-35].
  - Layer 0 (Primitives): `time`, `audio-io`, `midi`, `video` [xtask/src/main.rs:21-24].
  - Layer 1 (DSP & Hosts): `dsp`, `clap-host`, `vst3-host`, `au-host` [xtask/src/main.rs:25-28].
  - Layer 2 (Model): `model` [xtask/src/main.rs:29].
  - Layer 3 (Mix): `mix` [xtask/src/main.rs:30].
  - Layer 4 (Engine & Playback): `engine`, `playback` [xtask/src/main.rs:31-32].
  - Layer 5 (Automation): `automation` [xtask/src/main.rs:33].
  - Layer 6 (UI): `ui-egui` [xtask/src/main.rs:34].
- `STANDALONE`: Crates that must not contain any workspace dependencies (`time`, `audio-io`, `midi`, `video`, `dsp`) [xtask/src/main.rs:36-37].
- `UI_CRATES`: UI frameworks and GUI toolkits (`craft-ui`, `egui`, `eframe`, etc.) restricted from lower layers [xtask/src/main.rs:38].
- `EXEMPT`: Top-level binaries and packaging scripts (`soundcraft`, `soundcraft-cli`, `soundcraft-web`, `xtask`) [xtask/src/main.rs:39].

The check flags violations if:
- A non-UI lower layer (`layer < 6`) depends on any item in `UI_CRATES` outside of `dev-dependencies` [xtask/src/main.rs:59-61].
- A standalone crate depends on workspace dependencies [xtask/src/main.rs:63-65].
- A lower layer (`layer N`) depends upward on a higher layer (`layer M` where `M > N`) [xtask/src/main.rs:66-71].

```mermaid
Title: "Natural Language Space to Code Entity Space: Layers Validation"

graph LR
    subgraph "xtask/src/main.rs"
    Metadata["cargo metadata API"] --> ParsePackages["layers() package loop"]
    ParsePackages --> CheckStand["STANDALONE check"]
    ParsePackages --> CheckUI["UI_CRATES check"]
    ParsePackages --> CheckUpward["LAYERS upward dependency check"]
    CheckStand --> CollectProbs["problems vector"]
    CheckUI --> CollectProbs
    CheckUpward --> CollectProbs
    CollectProbs --> ReturnResult["Result<(), String>"]
    end
```
Sources: [xtask/src/main.rs:20-81]()

---

## The `assets` Subcommand and Attribution Rules

The `assets` subcommand (`assets()`) ensures that every multimedia, font, image, or audio asset tracked in the git repository is explicitly documented with author, source, and license information inside `ATTRIBUTION.md` [xtask/src/main.rs:83-113, ATTRIBUTION.md:1-4]().

Execution steps:
1. Queries git for tracked files via `git ls-files --cached --others --exclude-standard` [xtask/src/main.rs:87-91].
2. Filters files by extensions listed in `ASSET_EXT` (`png`, `jpg`, `svg`, `ico`, `icns`, `ttf`, `wav`, `mp3`, etc.) [xtask/src/main.rs:83-99].
3. Reads `ATTRIBUTION.md` and checks whether each asset path or its ancestor directory is covered by a documentation row [xtask/src/main.rs:93, 101-102].
4. Fails with a list of missing asset files if any tracked resource lacks attribution [xtask/src/main.rs:107-112].

Sources: [xtask/src/main.rs:83-113](), [ATTRIBUTION.md:1-47]()

---

## The `parity` Subcommand

The `parity` gate (`parity()`) executes the CLI parity report generator to keep documentation synchronized with implementation state [xtask/src/main.rs:115-117]():

```rust
fn parity() -> Result<(), String> {
    cargo(&["run", "-q", "-p", "soundcraft-cli", "--", "parity", "--write", "docs/parity-checklist.md"])
}
```

This updates `docs/parity-checklist.md` with current menu leaf counts and feature coverage metrics measured against the target application (Avid Pro Tools) [ROADMAP.md:1-19]().

Sources: [xtask/src/main.rs:115-117](), [ROADMAP.md:1-19]()

---

## The `wasm` Subcommand

The `wasm` subcommand (`wasm()`) validates WebAssembly compatibility by running cargo check against the target `wasm32-unknown-unknown` for core engine, model, and UI crates [xtask/src/main.rs:119-145]().

The targeted crates include:
- `soundcraft-time` [xtask/src/main.rs:121]()
- `soundcraft-audio-io` [xtask/src/main.rs:122]()
- `soundcraft-midi` [xtask/src/main.rs:123]()
- `soundcraft-video` [xtask/src/main.rs:124]()
- `soundcraft-dsp` [xtask/src/main.rs:125]()
- `soundcraft-model` [xtask/src/main.rs:126]()
- `soundcraft-mix` [xtask/src/main.rs:127]()
- `soundcraft-engine` [xtask/src/main.rs:128]()
- `soundcraft-playback` [xtask/src/main.rs:129]()
- `soundcraft-automation` [xtask/src/main.rs:130]()
- `soundcraft-ui-egui` [xtask/src/main.rs:131]()
- `soundcraft-web` (if present) [xtask/src/main.rs:140-143]()

Sources: [xtask/src/main.rs:119-145]()

---

## Versioning and Packaging Subcommands (`version` and `ico`)

In addition to validation gates, `xtask` handles administrative tasks via modular subcommands:
- `version`: Managed by `mod version;` [xtask/src/main.rs:4] and invoked via `version::run()` [xtask/src/main.rs:179] to propagate version bumps across workspace manifests and configuration files.
- `ico`: Managed by `mod ico;` [xtask/src/main.rs:3] and invoked via `ico::run()` [xtask/src/main.rs:180] to generate platform-specific icon assets (`.ico`, `.icns`) from vector sources for packaging scripts like `packaging/macos/package.sh` [packaging/macos/package.sh:1-158]().

Sources: [xtask/src/main.rs:3-5](), [xtask/src/main.rs:171-181](), [packaging/macos/package.sh:1-158]()

---

# Page: CI Workflows and Releases

# CI Workflows and Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/freebsd.yml](.github/workflows/freebsd.yml)
- [.github/workflows/packaging-lint.yml](.github/workflows/packaging-lint.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows-arm64.yml](.github/workflows/windows-arm64.yml)
- [apps/soundcraft/Cargo.toml](apps/soundcraft/Cargo.toml)
- [apps/soundcraft/build.rs](apps/soundcraft/build.rs)
- [assets/app-icon/README.md](assets/app-icon/README.md)
- [docs/releasing.md](docs/releasing.md)
- [packaging/linux/flatpak-bundle.sh](packaging/linux/flatpak-bundle.sh)
- [packaging/linux/flatpak/ai.storyteller.soundcraft.bundle.yml](packaging/linux/flatpak/ai.storyteller.soundcraft.bundle.yml)
- [packaging/linux/flatpak/ai.storyteller.soundcraft.yml](packaging/linux/flatpak/ai.storyteller.soundcraft.yml)
- [packaging/linux/package.sh](packaging/linux/package.sh)

</details>



This page documents SoundCraft's CI workflows (`release.yml`, `windows-arm64.yml`, `freebsd.yml`, `packaging-lint.yml`), packaging infrastructure, and the release playbook. SoundCraft implements a automated, multi-platform release pipeline that builds signed desktop binaries, command-line interfaces, flatpak bundles, and web packages upon pushing to the `release` branch [docs/releasing.md:3-8, .github/workflows/release.yml:1-20].

---

## 1. Release Pipeline Fundamentals and Security Model

The release workflow is triggered automatically on pushes to the `release` branch or via manual workflow dispatch with an optional version override [.github/workflows/release.yml:11-20]. To prevent race conditions during notarization and upload, concurrency is controlled by grouping on `release-${{ github.ref }}` with `cancel-in-progress: false` [.github/workflows/release.yml:24-27].

The pipeline enforces a strict security segregation:
- **Unprivileged Jobs**: The `version` and `linux` jobs do not declare an `environment: release`, meaning they do not receive signing secrets [.github/workflows/release.yml:40, 162]. They act as dry runs when dispatched on non-release branches [.github/workflows/release.yml:7-8].
- **Privileged Jobs**: The `macos` and `windows` jobs require the `release` environment, which holds sensitive credentials (Apple developer certificates, notarytool credentials, Windows Authenticode certificates, and Azure trusted signing secrets) [.github/workflows/release.yml:69, 110, 84-95, 140-148].
- **Graceful Degradation**: Missing secrets result in unsigned artifacts accompanied by a workflow warning rather than a hard build failure [.github/workflows/release.yml:6-8, docs/releasing.md:28-29].

Sources: [.github/workflows/release.yml:1-177](), [docs/releasing.md:1-42]()

---

## 2. Workflow Job Topology and Dependencies

The CI architecture is composed of distinct specialized workflows managed via GitHub Actions.

### Primary Release Workflow (`release.yml`)
The workflow begins with a `version` extraction job that validates version string semantics (e.g., `1.2.3` or `1.2.3-rc.1`) against semantic versioning regular expressions and publishes the parsed version and build date as job outputs [.github/workflows/release.yml:37-64]. Downstream build jobs (`macos`, `windows`, `linux`) consume these outputs [.github/workflows/release.yml:67, 108, 158].

### Specialized Workflows
- **Windows ARM64 (`windows-arm64.yml`)**: Cross-compiles the target `aarch64-pc-windows-msvc` on an x64 runner, packages an MSI via WiX, and subsequently executes the installer on a native `windows-11-arm` runner to verify binary machine headers (`0xAA64`) and smoke-test `soundcraft-cli.exe --version` [.github/workflows/windows-arm64.yml:34-95].
- **FreeBSD (`freebsd.yml`)**: Provisions a FreeBSD 14.3 virtual machine via `vmactions/freebsd-vm`, installs system dependencies (`alsa-lib`, `wayland`, `mesa-libs`, etc.), and executes `cargo build` and `cargo test` across the workspace [.github/workflows/freebsd.yml:26-51].

Title: "SoundCraft CI Job Dependency and Execution Topology"
```mermaid
graph TD
    subgraph "Release Pipeline (release.yml)"
        V["version job\n.github/workflows/release.yml:37"] --> M["macos job\n.github/workflows/release.yml:65"]
        V --> W["windows job\n.github/workflows/release.yml:106"]
        V --> L["linux job\n.github/workflows/release.yml:156"]
    end

    subgraph "Platform Validation Workflows"
        WA["package job\n.github/workflows/windows-arm64.yml:34"] --> IA["install job\n.github/workflows/windows-arm64.yml:61"]
        FB["freebsd job\n.github/workflows/freebsd.yml:26"]
    end

    classDef workflow fill:none,stroke:#000,stroke-width:2px;
    class V,M,W,L,WA,IA,FB workflow;
```
Sources: [.github/workflows/release.yml:37-177](), [.github/workflows/windows-arm64.yml:34-95](), [.github/workflows/freebsd.yml:26-50]()

---

## 3. Packaging Implementation and Artifact Generation

Packaging scripts translate compiled binaries into distribution-ready formats per platform.

### Linux Packaging (`packaging/linux/package.sh`)
The Linux build runs on `ubuntu-22.04` to guarantee compatibility with `glibc >= 2.35` [docs/releasing.md:159-160]. It stages an FHS-compliant directory tree (`usr/bin`, `usr/share/applications`, `usr/share/icons`, `usr/share/doc`) and produces `.tar.gz`, `.deb`, `.rpm`, and AppImage artifacts [packaging/linux/package.sh:61-145]. AppImages are bundled with update metadata (`gh-releases-zsync`) via `appimagetool` to support delta updates [packaging/linux/package.sh:129-138].

### Flatpak Bundling (`packaging/linux/flatpak-bundle.sh`)
To expedite packaging without compiling Rust inside sandbox containers, release tarballs are repackaged into single-file Flatpak bundles using `ai.storyteller.soundcraft.bundle.yml` [packaging/linux/flatpak-bundle.sh:1-14]. The companion manifest `ai.storyteller.soundcraft.yml` defines sandbox permissions (`--socket=wayland`, `--device=dri`, `--socket=pulseaudio`, `--filesystem=xdg-music`) necessary for UI rendering and ALSA-to-PulseAudio/PipeWire audio routing [packaging/linux/flatpak/ai.storyteller.soundcraft.yml:25-50].

### Windows Resource Embedding (`apps/soundcraft/build.rs`)
For Windows builds, `build.rs` utilizes `winresource` to compile `soundcraft.ico` and inject PE metadata (`ProductName`, `FileDescription`, `LegalCopyright`, `OriginalFilename`) into `soundcraft.exe` [apps/soundcraft/build.rs:1-30].

Title: "SoundCraft Packaging and Artifact Generation Data Flow"
```mermaid
graph LR
    subgraph "Compilation Sources"
        R["Cargo Workspace\nCargo.toml"] --> B["cargo build --release\npackaging/linux/package.sh:53"]
        I["App Icon & Assets\nassets/app-icon/soundcraft.ico"] --> WRes["winresource\napps/soundcraft/build.rs:15"]
    end

    subgraph "Packaging Scripts"
        B --> PS["packaging/linux/package.sh"]
        PS --> T["Tarball\n.tar.gz"]
        PS --> D["Debian/RPM\n.deb / .rpm"]
        PS --> AI["AppImage\n.AppImage"]
        
        AI --> FB["packaging/linux/flatpak-bundle.sh"]
        FB --> FP["Flatpak Bundle\n.flatpak"]
    end

    classDef process fill:none,stroke:#000,stroke-width:2px;
    class R,B,I,WRes,PS,FB process;
```
Sources: [packaging/linux/package.sh:49-145](), [packaging/linux/flatpak-bundle.sh:46-63](), [apps/soundcraft/build.rs:1-30](), [docs/releasing.md:83-102]()

---

## 4. Static Quality Gates and Packaging Lint (`packaging-lint.yml`)

The `.github/workflows/packaging-lint.yml` workflow enforces static correctness across metadata files and packaging scripts without invoking a Rust compilation cycle [.github/workflows/packaging-lint.yml:1-3]:
- **Action Lint**: Validates GitHub Actions workflow syntax using `actionlint` [.github/workflows/packaging-lint.yml:31-35].
- **ShellCheck**: Static analysis of all packaging shell scripts (`packaging/*.sh`, `packaging/*/*.sh`) [.github/workflows/packaging-lint.yml:36-37].
- **PowerShell Parsing**: Parses Windows PowerShell packaging scripts using `System.Management.Automation.Language.Parser` [.github/workflows/packaging-lint.yml:38-46].
- **XML & Desktop Validation**: Validates WiX installer manifests (`soundcraft.wxs`), macOS property lists, and Linux MIME/desktop entries via `xmllint` and `desktop-file-validate` [.github/workflows/packaging-lint.yml:47-54].
- **AppStream & Flatpak Verification**: Validates AppStream metadata files (`appstreamcli validate`) and asserts configuration parity between source and bundle Flatpak manifests [.github/workflows/packaging-lint.yml:55-67].

Sources: [.github/workflows/packaging-lint.yml:1-67]()

---

## 5. Release Playbook Execution

Releasing a new version of SoundCraft follows a strict operational sequence [docs/releasing.md:12-35]:

1. **Version Bump**: Update `[workspace.package] version` in the root `Cargo.toml` using `cargo xtask version set` [docs/releasing.md:14-21]. Commit `Cargo.toml` and `Cargo.lock` via pull request [docs/releasing.md:23].
2. **Branch Synchronization**: Merge `main` into the `release` branch and push [docs/releasing.md:24].
3. **Automated Compilation & Signing**: The workflow builds universal macOS binaries, Windows x86/x64/ARM64 installers, Linux packages, FreeBSD archives, and web assemblies [docs/releasing.md:43-58]. Privileged jobs sign and notarize macOS and Windows artifacts [docs/releasing.md:83-97].
4. **Draft Release Generation**: A GitHub Draft Release tagged with `v<version>` is automatically created or updated, containing all signed artifacts and `SHA256SUMS.txt` [docs/releasing.md:3-6, 25-27].
5. **Publishing**: Maintainers verify artifact integrity and publish the draft in the GitHub UI, which establishes the official release tag [docs/releasing.md:28-31].

Sources: [docs/releasing.md:1-42]()

---

# Page: Packaging and Assets

# Packaging and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/packaging-lint.yml](.github/workflows/packaging-lint.yml)
- [ATTRIBUTION.md](ATTRIBUTION.md)
- [docs/images/score.png](docs/images/score.png)
- [docs/images/surround.png](docs/images/surround.png)
- [docs/images/video.png](docs/images/video.png)
- [packaging/linux/flatpak-bundle.sh](packaging/linux/flatpak-bundle.sh)
- [packaging/linux/flatpak/ai.storyteller.soundcraft.bundle.yml](packaging/linux/flatpak/ai.storyteller.soundcraft.bundle.yml)
- [packaging/linux/flatpak/ai.storyteller.soundcraft.yml](packaging/linux/flatpak/ai.storyteller.soundcraft.yml)
- [packaging/macos/dmg/README.md](packaging/macos/dmg/README.md)
- [packaging/macos/dmg/background.svg](packaging/macos/dmg/background.svg)
- [packaging/macos/dmg/background.tiff](packaging/macos/dmg/background.tiff)
- [packaging/macos/dmg/dmg-layout.DS_Store](packaging/macos/dmg/dmg-layout.DS_Store)
- [packaging/macos/dmg/generate.py](packaging/macos/dmg/generate.py)
- [packaging/macos/package.sh](packaging/macos/package.sh)

</details>



## Purpose and Scope
This page documents the release packaging pipelines, distribution targets (Linux, Flatpak, macOS DMG, Windows, web), asset generation tooling, app icon management, and strict attribution requirements for the SoundCraft repository. It covers cross-platform distribution scripts, reproducible binary assembly, sandbox confinement policies, and the continuous integration quality gates that govern repository assets.

---

## 1. Cross-Platform Release Packaging Infrastructure

SoundCraft structures its release infrastructure around self-contained shell scripts and cross-platform build targets. The packaging scripts orchestrate release artifact generation for macOS, Linux tarballs, flatpak bundles, and Windows installers. 

For macOS release builds, `packaging/macos/package.sh` coordinates multi-architecture compilation (`aarch64-apple-darwin` and `x86_64-apple-darwin`), merges binaries via `lipo`, constructs application bundles (`SoundCraft.app`), applies hardened runtime code signatures, and submits archives for notarization [packaging/macos/package.sh:1-125]().

```mermaid
graph TD
    Root["RootWorkspace"] --> PackageScript["packaging/macos/package.sh"]
    PackageScript --> TargetA["aarch64-apple-darwin target"]
    PackageScript --> TargetB["x86_64-apple-darwin target"]
    TargetA --> LipoMerge["lipo -create universal binary"]
    TargetB --> LipoMerge
    LipoMerge --> AppBundle["SoundCraft.app bundle"]
    AppBundle --> SignStep["codesign & notarytool"]
    SignStep --> OutputDMG["soundcraft-version-macos-universal.dmg"]

    subgraph "Code Entity Space"
      PackageScript
      TargetA
      TargetB
      LipoMerge
      AppBundle
    end
  
    Sources: packaging/macos/package.sh
```

Sources: `packaging/macos/package.sh`

---

## 2. macOS DMG Packaging & Reproducible Layout

The macOS DMG presentation relies on a pre-rendered HiDPI TIFF background and a customized `DS_Store` configuration file to establish drag-to-Applications window styling [packaging/macos/dmg/README.md:1-14](). To eliminate machine-dependent environmental pollution (such as local paths, timestamps, or disk user IDs), SoundCraft uses a deterministic Python script, `packaging/macos/dmg/generate.py`, to build both assets [packaging/macos/dmg/generate.py:1-158]().

```mermaid
graph TD
    SVGSource["background.svg"] --> GenScript["packaging/macos/dmg/generate.py"]
    GenScript --> Resvg["resvg render 1x and 2x"]
    Resvg --> Quantize["Pillow Palette Quantization"]
    Quantize --> TIFFOut["background.tiff (deflate, sRGB)"]
    GenScript --> DSStoreAPI["ds_store & mac_alias libraries"]
    DSStoreAPI --> DSStoreOut["dmg-layout.DS_Store"]
    TIFFOut --> HDIUtil["hdiutil makehybrid"]
    DSStoreOut --> HDIUtil
    HDIUtil --> FinalDMG["soundcraft-macos-universal.dmg"]

    subgraph "Code Entity Space"
      GenScript
      TIFFOut
      DSStoreOut
      HDIUtil
    end

  Sources: packaging/macos/dmg/generate.py, packaging/macos/dmg/README.md
```

The generation script constructs an sRGB profile with a fixed creation date, packs 1x and 2x pages into a multi-page TIFF, and zeroes out libtiff odd-length strip padding bytes to guarantee byte-for-byte reproducibility across runs [packaging/macos/dmg/generate.py:54-99]().

Sources: `packaging/macos/dmg/generate.py`, `packaging/macos/dmg/README.md`, `packaging/macos/package.sh`

---

## 3. Linux and Flatpak Distribution

Linux distribution supports native tarballs and sandboxed Flatpak bundles. Flatpak packaging is divided into two distinct manifests:
1. `packaging/linux/flatpak/ai.storyteller.soundcraft.yml`: Used for Flathub submissions, compiling from source with vendored cargo sources [packaging/linux/flatpak/ai.storyteller.soundcraft.yml:1-95]().
2. `packaging/linux/flatpak/ai.storyteller.soundcraft.bundle.yml`: Used for release artifacts attached to GitHub releases, repackaging pre-built tarballs for instantaneous builds [packaging/linux/flatpak/ai.storyteller.soundcraft.bundle.yml:1-73]().

```
+-----------------------------------------------------------------------+
|                         Flatpak Sandbox                               |
|                                                                       |
|  +--------------------+   ALSA API    +----------------------------+  |
|  | SoundCraft Binary  | ------------> | runtime alsa-lib           |  |
|  +--------------------+               +----------------------------+  |
|                                                     |                 |
|                                           PulseAudio Plugin           |
|                                                     v                 |
|                                       +----------------------------+  |
|                                       | --socket=pulseaudio        |  |
|                                       +----------------------------+  |
+-----------------------------------------------------|-----------------+
                                                      v
                                        Host PipeWire / PulseServer
```

### Sandbox Permissions and Audio Routing
The Flatpak finish-args enforce strict security boundaries while enabling audio hardware integration and plugin host scanning [packaging/linux/flatpak/ai.storyteller.soundcraft.yml:25-50]():

| Permission Flag | Purpose |
|---|---|
| `--socket=wayland`, `--socket=fallback-x11` | Display server connection (Wayland primary, X11 fallback) [packaging/linux/flatpak/ai.storyteller.soundcraft.yml:27-28]() |
| `--share=ipc` | X11 shared memory (`MIT-SHM`) for window rendering performance [packaging/linux/flatpak/ai.storyteller.soundcraft.yml:30]() |
| `--device=dri` | Direct Rendering Infrastructure GPU access for `wgpu` (Vulkan/GL) [packaging/linux/flatpak/ai.storyteller.soundcraft.yml:32]() |
| `--socket=pulseaudio` | Routes ALSA playback through the runtime's plugin to PipeWire/PulseAudio [packaging/linux/flatpak/ai.storyteller.soundcraft.yml:33-38]() |
| `--filesystem=xdg-music` | Access to user music directory for sessions and imported audio files [packaging/linux/flatpak/ai.storyteller.soundcraft.yml:42]() |
| `--filesystem=~/.vst3:ro`, `--filesystem=~/.clap:ro` | Read-only access to user-installed VST3 and CLAP plugin directories [packaging/linux/flatpak/ai.storyteller.soundcraft.yml:47-48]() |

The helper script `packaging/linux/flatpak-bundle.sh` automates bundle construction, repository creation, and automated smoke-testing via `flatpak run` [packaging/linux/flatpak-bundle.sh:1-72]().

Sources: `packaging/linux/flatpak/ai.storyteller.soundcraft.yml`, `packaging/linux/flatpak/ai.storyteller.soundcraft.bundle.yml`, `packaging/linux/flatpak-bundle.sh`

---

## 4. Release Pipeline Quality Gates

SoundCraft enforces strict pre-flight static checks for packaging configurations and workflow declarations via `.github/workflows/packaging-lint.yml` [:.github/workflows/packaging-lint.yml:1-68](). 

```mermaid
graph TD
    CIEvent["Push / PR / Workflow Dispatch"] --> LintJob["packaging-lint.yml Job"]
    LintJob --> ActionLint["actionlint GitHub Workflows"]
    LintJob --> ShellCheck["shellcheck packaging/*.sh"]
    LintJob --> PowerShellParser["PowerShell AST Parse (Windows scripts)"]
    LintJob --> XMLLint["xmllint plist / wxs / metainfo"]
    LintJob --> AppStreamValidate["appstreamcli validate metadata"]
    LintJob --> PyYAMLCheck["Python YAML manifest parity validation"]

    subgraph "Code Entity Space"
      ActionLint
      ShellCheck
      PowerShellParser
      XMLLint
      AppStreamValidate
      PyYAMLCheck
    end

  Sources: .github/workflows/packaging-lint.yml
```

The lint job verifies:
- Workflow syntax validity via `actionlint` [:.github/workflows/packaging-lint.yml:33-35]().
- Shell script correctness via `shellcheck` [:.github/workflows/packaging-lint.yml:36-37]().
- Windows PowerShell packaging script AST validity [:.github/workflows/packaging-lint.yml:38-46]().
- XML structure compliance (`soundcraft.wxs`, Info.plist, AppStream metainfo) using `xmllint` and `appstreamcli` [:.github/workflows/packaging-lint.yml:48-56]().
- Manifest parity between source and bundle Flatpak manifests (`runtime`, `runtime-version`, `sdk`, `finish-args`, `add-extensions`) [:.github/workflows/packaging-lint.yml:57-67]().

Sources: `.github/workflows/packaging-lint.yml`

---

## 5. Assets, App Icons, and Attribution

SoundCraft maintains a zero-tolerance policy regarding proprietary assets (such as Pro Tools, Adobe, or Avid icons, samples, or code presets) [ATTRIBUTION.md:1-7](). 

### Asset Compliance Rules
- **UI Icons:** All UI control icons (transport, tracks, editing tools) are drawn procedurally in code within `crates/ui-egui/src/icons.rs` under `MIT OR Apache-2.0` terms [ATTRIBUTION.md:11-14](). No external PNG/SVG icon files are loaded for toolbar buttons.
- **App Icon:** The app icon (`assets/app-icon/`, depicting a singing nightingale) is original hand-placed vector artwork created by SoundCraft contributors [ATTRIBUTION.md:13-15](). It is exported to `.ico`, `.icns`, and multi-resolution PNGs (`hicolor/`) [ATTRIBUTION.md:40-46]().
- **Demo Audio:** Demo session audio and MIDI data are synthesized programmatically in `crates/engine/src/demo.rs` [ATTRIBUTION.md:18-20](). No commercial audio samples are bundled.
- **CI Enforcement:** `cargo xtask assets` validates every tracked asset file against the registry in `ATTRIBUTION.md`, failing builds if an untracked or uncredited asset is introduced [ATTRIBUTION.md:1-5]().

Sources: `ATTRIBUTION.md`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [crates/engine/src/cmd/file.rs](crates/engine/src/cmd/file.rs)
- [crates/engine/src/cmd/midi.rs](crates/engine/src/cmd/midi.rs)
- [crates/engine/src/io.rs](crates/engine/src/io.rs)
- [crates/mix/src/lib.rs](crates/mix/src/lib.rs)
- [crates/playback/src/lib.rs](crates/playback/src/lib.rs)
- [crates/playback/src/record.rs](crates/playback/src/record.rs)
- [crates/ui-egui/src/edit_window.rs](crates/ui-egui/src/edit_window.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/panels.rs](crates/ui-egui/src/panels.rs)

</details>



This wiki page defines SoundCraft-specific architectural components, domain entities, audio processing primitives, and workflow terms. Each entry provides technical context, data flow mechanics, and exact code pointers across the pure-Rust codebase.

## Architectural and Command Terms

SoundCraft organizes its capabilities around strict clean-room layering, centralized command registration, and standard serialization formats.

### Layers L0-L6
The SoundCraft codebase is structured into strict hierarchical dependency layers (L0 to L6) plus application entry points, enforced programmatically by `cargo xtask layers` [AGENTS.md:37-48]().
- **L0 (`soundcraft-time`, `soundcraft-audio-io`, `soundcraft-midi`)**: Primitives for temporal position, audio decoding/encoding, and Standard MIDI Files [AGENTS.md:40]().
- **L1 (`soundcraft-dsp`)**: Digital signal processing library including biquads, meters, spectra, pitch detection, and built-in plugins [AGENTS.md:41]().
- **L2 (`soundcraft-model`)**: The core session document model representing tracks, playlists, clips, mixer routing, and automation [AGENTS.md:42]().
- **L3 (`soundcraft-mix`)**: The audio mixing engine shared between realtime playback and offline rendering [AGENTS.md:43]().
- **L4 (`soundcraft-engine`, `soundcraft-playback`)**: Command execution registry, edit logic, session import/export, and cpal audio device management [AGENTS.md:44]().
- **L5 (`soundcraft-automation`)**: Model Context Protocol (MCP) server and control-channel communication [AGENTS.md:45]().
- **L6 (`soundcraft-ui-egui`)**: The user interface layer built with `egui` [AGENTS.md:46]().

Sources: [AGENTS.md:37-48]()

### Catalog and `CommandSpec`
Every user-facing action, menu item, keyboard shortcut, and programmatic instruction is modeled as a unified command registered in the engine catalog [AGENTS.md:51-52](). Commands are defined via `CommandSpec` structures holding identifiers, label strings, menu breadcrumbs, shortcut mappings, and parameter schemas [crates/ui-egui/src/menus.rs:8-74](). The UI layer maps menu strings to these command IDs through `ui_aliases()` [crates/ui-egui/src/menus.rs:76-83]().

Sources: [crates/ui-egui/src/menus.rs:1-83](), [AGENTS.md:51-52]()

### `.scraft` Session Format
The session file format (`.scraft`) serializes the entire session state model (`Session`) into JSON text format [crates/engine/src/cmd/file.rs:35-44](). It stores tracks, playlists, clip bounds, embedded MIDI sequences, routing maps, marker locations, and automation breakpoints.

Sources: [crates/engine/src/cmd/file.rs:35-44]()

### MCP and Control Channel
SoundCraft exposes a JSON-lines TCP control channel and an MCP server (`soundcraft-automation`) allowing external processes and AI agents to query state via `ui.inspect` and execute arbitrary engine commands [AGENTS.md:58-59]().

Sources: [AGENTS.md:58-59]()

### Parity
Parity refers to the systematic metric tracking SoundCraft's functional and menu completion relative to the target incumbent (Pro Tools). It is measured via automated reports generated by `cargo xtask parity`, which output assessments to `docs/parity-checklist.md` [AGENTS.md:54]().

Sources: [AGENTS.md:54]()

### Diagram: Natural Language to Code Entity Space (Command Architecture)
The following diagram maps high-level user interface actions and control requests directly to underlying Rust code structures and execution routines.

```mermaid
graph TD
    UserAction[""User Menu Click / Shortcut""] --> MenuMap[""crates/ui-egui/src/menus.rs : UI_COMMANDS""]
    ControlClient[""TCP Control Channel / MCP""] --> EngineExec[""crates/engine/src/Engine::execute""]
    MenuMap --> EngineExec
    EngineExec --> CommandRegistry[""crates/engine/src/cmd/* : specs()""]
    CommandRegistry --> SessionModel[""crates/model/src/lib.rs : Session""]
    CommandRegistry --> MixEngineState[""crates/mix/src/lib.rs : MixEngine""]
```
Sources: [crates/ui-egui/src/menus.rs:1-83](), [crates/engine/src/cmd/file.rs:1-108]()

---

## Session and Editing Terms

Terms governing time organization, clip arrangements, and view manipulations on the timeline canvas.

### Strip
A processing channel strip representing an audio, aux, instrument, master fader, or VCA track. Strips contain ordered slots for inserts, sends, pan matrices, and fader attenuation [crates/mix/src/lib.rs:1-6]().

Sources: [crates/mix/src/lib.rs:1-6]()

### Playlist
A container of audio or MIDI clips belonging to a track that supports alternative takes and comping lanes. In the Edit window, a track set to playlist view expands vertically to display multiple sub-lanes (`Lane H`) [crates/ui-egui/src/edit_window.rs:57-62]().

Sources: [crates/ui-egui/src/edit_window.rs:57-62]()

### Clip Gain
A pre-mixer per-clip volume adjustment represented as an editable breakpoint line across the face of an audio clip. It modifies sample amplitudes prior to track-level inserts and faders [crates/mix/src/lib.rs:1-6]().

Sources: [crates/mix/src/lib.rs:1-6]()

### Elastic Audio
Time-compression and pitch-shifting processing applied to audio clips to conform material to the session tempo map without altering pitch, or vice-versa.

Sources: [crates/engine/src/cmd/file.rs:1-108]()

### Consolidate
An edit operation that renders a selected range of clips across a track into a single contiguous audio file and replaces the selection with a single newly minted audio clip starting at sample zero of the new file.

Sources: [crates/engine/src/io.rs:1-10](), [crates/engine/src/cmd/file.rs:1-108]()

### Commit
An operation that renders a track's inserts (including virtual instruments) down into a new audio track, temporarily disabling or replacing the active plugin processing load to save CPU resources.

Sources: [crates/engine/src/io.rs:1-10]()

### Gesture
An active user interaction on the egui canvas (such as dragging a clip edge, drawing an automation node, or scrubbing the timeline) that generates provisional edits before committing them via the command registry.

Sources: [crates/ui-egui/src/edit_window.rs:28-47]()

### Universe
A miniature graphical overview displayed at the top of the Edit window showing the entire session duration and track distribution, allowing immediate navigation and viewport jumping via click-and-drag interactions [crates/ui-egui/src/edit_window.rs:75-112]().

Sources: [crates/ui-egui/src/edit_window.rs:75-112]()

---

## Audio Engine and Processing Terms

Terms governing real-time thread safety, plugin lifecycles, and audio input/output handling.

### PDC (Plugin Delay Compensation)
The mechanism within the mix engine that measures the internal sample processing latency of each plugin inserted on a strip and automatically delays parallel paths to keep all tracks phase-aligned at the master output.

Sources: [crates/mix/src/lib.rs:1-46]()

### Bounce / Stem
Offline or realtime rendering of a session or individual bus subsets to disk. `file.bounce_mix` renders down to a master mix file, while `file.bounce_stems` exports discrete multichannel files for every individual track or bus [crates/engine/src/cmd/file.rs:80-98]().

Sources: [crates/engine/src/cmd/file.rs:80-98]()

### AudioSuite
Non-realtime, destructive or file-based audio processing operations applied directly to selected clips in the clip list (e.g., applying EQ or compression directly to audio file data on disk) [crates/ui-egui/src/menus.rs:115-121]().

Sources: [crates/ui-egui/src/menus.rs:115-121]()

### `InputRing`
A lock-free or try-lock ring buffer (`InputRing`) passing interleaved raw audio frames from the low-priority input capture callback to the audio thread for real-time monitoring, compensating for sample-rate discrepancies using linear interpolation [crates/playback/src/record.rs:148-173]().

Sources: [crates/playback/src/record.rs:148-173]()

### Silent Clock
A fallback timing mechanism used by the playback player when no physical audio output device is available. It runs a synthetic clock thread so that transport playheads, meters, and automation continue functioning [crates/playback/src/lib.rs:1-9]().

Sources: [crates/playback/src/lib.rs:1-9]()

### Retired List
A safety mechanism in `MixEngine` where third-party plugin instances that are replaced or removed during document synchronization are transferred to a garbage list instead of being dropped on the audio thread [crates/mix/src/lib.rs:33-35](). The host UI thread retrieves them via `MixEngine::take_retired` and destroys them safely off the audio thread [crates/mix/src/lib.rs:33-35]().

Sources: [crates/mix/src/lib.rs:23-45]()

### Diagram: Natural Language to Code Entity Space (Audio & Plugin Flow)
This diagram maps audio processing terms and third-party plugin boundaries to their respective modules and methods.

```mermaid
graph TD
    UIThread[""UI Thread / Player""] -->|Sync Session| MixEngineModule[""crates/mix/src/lib.rs : MixEngine::sync""]
    MixEngineModule -->|Is Third Party| ThirdPartyCheck[""crates/mix/src/lib.rs : is_third_party""]
    ThirdPartyCheck -->|Create Off Audio Thread| PluginHost[""crates/clap-host / vst3-host / au-host""]
    PluginHost -->|Adopt Prepared Instance| MixEngineAdopt[""crates/mix/src/lib.rs : MixEngine::adopt""]
    MixEngineModule -->|Retire Removed Instance| RetiredList[""crates/mix/src/lib.rs : take_retired""]
    RetiredList -->|Safe Drop| UIThread
    InputDevice[""Hardware Input Device""] -->|Push Audio| InputRingStruct[""crates/playback/src/record.rs : InputRing""]
```
Sources: [crates/mix/src/lib.rs:23-45](), [crates/playback/src/record.rs:148-173]()