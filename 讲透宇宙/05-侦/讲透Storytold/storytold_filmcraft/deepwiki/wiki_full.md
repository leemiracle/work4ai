# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [crates/text/build.rs](crates/text/build.rs)
- [crates/text/src/layout.rs](crates/text/src/layout.rs)
- [crates/ui-egui/src/i18n.rs](crates/ui-egui/src/i18n.rs)
- [docs/architecture.md](docs/architecture.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/testing.md](docs/testing.md)

</details>



## Purpose and Scope
This page provides a high-level overview of FilmCraft, an open-source, clean-room non-linear video editor (NLE) designed to mirror the workflow, panels, and shortcuts of Adobe Premiere Pro while being rewritten entirely in pure Rust. It outlines the architectural philosophy, repository layout, and the strict L0–L6 crate layering enforced by the workspace. 

For detailed setup instructions, contribution guidelines, and workspace mechanics, refer to the child pages:
- [Getting Started & Contributing](#1.1)
- [Workspace Architecture & Layering](#1.2)

Sources: [`README.md:1-20`]()`, [`docs/architecture.md:1-19`]()

---

## What is FilmCraft?
FilmCraft is a professional non-linear video editing, color, and audio suite built around core design principles that prioritize correctness, predictability, and headless automation:
- **Engine-First & Command-Driven:** All state-changing operations pass through `Session::execute` [docs/architecture.md:9-11](), where every action is a registered command containing a stable identifier, parameters, metadata, and validation predicates.
- **Exact Time Model:** All timeline and edit mathematics are computed using integer ticks (`filmcraft_time::Tick`, 254,016,000,000 ticks per second) rather than floating-point seconds, avoiding cumulative drift across frame rates [README.md:84](), [docs/architecture.md:12]().
- **Copy-on-Write Snapshots:** Project state is encapsulated within an `Arc<Project>` [docs/architecture.md:13-14](), allowing undo history to be tracked as an immutable stack of snapshots while background workers (such as playback and export) read state without blocking.
- **Pure Rust & Clean-Room Decoders:** Containers, demuxers, and decoders (H.264, HEVC, ProRes, DNxHD/HR, AAC, etc.) are implemented directly from public specifications without external native bindings or contaminated legacy codebases [README.md:68](), [docs/architecture.md:17-18]().

```mermaid
graph TD
    UI["ui-egui Frontend"] -->|Session::execute| Engine["engine::Session"]
    CLI["filmcraft-cli"] -->|Session::execute| Engine
    MCP["automation (MCP)"] -->|Session::execute| Engine
    Engine -->|Arc<Project>| ProjectModel["project::Project"]
    Engine -->|Render Plan| RenderEngine["render Compositor"]
    RenderEngine -->|VideoFrame / AudioBuffer| Codecs["codecs & media hub"]
```
*Figure 1: Architectural bridge from interface surfaces to the headless engine core.*

Sources: [`README.md:68-87`]()`, [`docs/architecture.md:7-19`]()

---

## Repository Layout & Crate Layering (L0–L6)
FilmCraft is organized as a Cargo workspace containing modular crates strictly separated into layers ranging from `L0` (foundational math and codecs) up to `L6` (standalone binaries and applications). Dependencies must flow strictly downward; lower layers are forbidden from depending on higher layers, a rule actively enforced by `cargo xtask layers` [docs/architecture.md:20-88]().

```mermaid
graph BT
    subicon["L6 Applications"] --> L5["L5 ui-egui / automation / platform"]
    L5 --> L4["L4 engine"]
    L4 --> L3["L3 render / gpu / export / scopes"]
    L3 --> L2["L2 edit / codecs / interchange / speech"]
    L2 --> L1["L1 frame / media / project / audio-dsp / text"]
    L1 --> L0["L0 time / geom / color / bitstream / codecs"]
```
*Figure 2: Crate layering hierarchy from foundational L0 math to L6 executable targets.*

### Layer Summary Table
| Layer | Namespace / Crates | Purpose |
|---|---|---|
| **L6** | `filmcraft`, `filmcraft-cli`, `filmcraft-web` | Desktop eframe binary, headless CLI utility, and browser WASM build [docs/architecture.md:75-77](). |
| **L5** | `ui-egui`, `automation`, `platform` | egui graphical interface, MCP automation server, and OS media hardware FFI [docs/architecture.md:72-74](). |
| **L4** | `engine` | Headless session management, command dispatch, undo history, and job coordination [docs/architecture.md:71](). |
| **L3** | `render`, `gpu`, `export`, `golden`, `scopes` | CPU/GPU compositor, effects pipeline, video scopes, and export encoder [docs/architecture.md:66-70](). |
| **L2** | `edit`, `speech`, `codecs`, `interchange` | Timeline edit algebra, transcription, media hub, and FCPXML/AAF interchange [docs/architecture.md:62-65](). |
| **L1** | `frame`, `media`, `project`, `audio-dsp`, `text` | Core data structures, `VideoFrame`, `AudioBuffer`, project document model, and text engine [docs/architecture.md:57-61](). |
| **L0** | `time`, `geom`, `color`, `bitstream`, decoders | Foundational math (`Tick`), color spaces, bit readers, and pure-Rust codecs [docs/architecture.md:38-56](). |

Sources: [`docs/architecture.md:20-88`]()

---

## Child Pages

For more in-depth exploration of specific architectural boundaries and build workflows, refer to the following child pages:

- **Getting Started & Contributing**: Details on setting up your development environment, compiling across platforms, executing the test suite, working with `craft-fonts`, and adhering to the strict zero-crash and clean-room contribution policies.
- **Workspace Architecture & Layering**: Detailed inspection of Cargo workspace manifests, layer enforcement scripts (`cargo xtask layers`), dependency directions, and UI isolation constraints.

Sources: [`docs/contributing.md:1-86`]()`, [`docs/architecture.md:79-88`]()

---

# Page: Getting Started & Contributing

# Getting Started & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [clippy.toml](clippy.toml)
- [crates/engine/Cargo.toml](crates/engine/Cargo.toml)
- [crates/text/build.rs](crates/text/build.rs)
- [crates/text/src/layout.rs](crates/text/src/layout.rs)
- [crates/ui-egui/Cargo.toml](crates/ui-egui/Cargo.toml)
- [crates/ui-egui/src/i18n.rs](crates/ui-egui/src/i18n.rs)
- [crates/ui-egui/src/panels/meters.rs](crates/ui-egui/src/panels/meters.rs)
- [crates/ui-egui/tests/scripted.rs](crates/ui-egui/tests/scripted.rs)
- [docs/contributing.md](docs/contributing.md)
- [xtask/src/main.rs](xtask/src/main.rs)
- [xtask/src/version.rs](xtask/src/version.rs)

</details>



## Purpose and Scope

This page defines the onboarding, build infrastructure, automation tooling, and engineering governance for FilmCraft. It covers compiling and running the native desktop application, command-line interface (CLI), and WebAssembly (WASM) targets, executing the `cargo xtask` test and verification suite, and strictly enforcing the repository's core engineering mandates: the **Zero-Crash Policy**, **Clean-Room Policy**, and **Asset Attribution Rules**.

Sources: [docs/contributing.md:1-136](), [AGENTS.md:1-92]()

---

## Environment Setup & Prerequisites

Building FilmCraft requires a modern Rust toolchain and platform-specific development headers.

| Requirement | Specification | Notes |
| :--- | :--- | :--- |
| **Rust Toolchain** | Stable $\ge 1.95$ (Edition 2024) | Managed via `rustup` [docs/contributing.md:9-15]() |
| **Components** | `rustfmt`, `clippy` | Required for quality gate validation [docs/contributing.md:13-13]() |
| **WASM Target** | `wasm32-unknown-unknown` | Required for `cargo xtask wasm` and web builds [docs/contributing.md:12-12]() |
| **System Headers (Linux)** | ALSA (`libasound2-dev`), GTK 3 (`libgtk-3-dev`), X11/Wayland dev packages | Required for `cpal`, `rfd`, and `winit` [docs/contributing.md:19-19]() |

### Optional Font Integration (`craft-fonts`)
Font assets are decoupled from the main repository and integrated through `crates/text/build.rs` [crates/text/build.rs:1-13](). Setting the `CRAFT_FONTS_DIR` environment variable to a local checkout of `storytold/craft-fonts` embeds the licensed fonts (such as BIZ UDPGothic for Japanese text layout and UI fallbacks) [docs/contributing.md:48-67]().

```sh
git clone https://github.com/storytold/craft-fonts ../craft-fonts
CRAFT_FONTS_DIR="$PWD/../craft-fonts" cargo run --release -p filmcraft
```

Sources: [docs/contributing.md:7-68](), [crates/text/build.rs:1-36]()

---

## Building and Running Targets

FilmCraft provides multiple workspace binaries defined in `Cargo.toml` [Cargo.toml:3-3]. The release profile configures thin LTO and a single codegen unit for optimal media decode and render throughput [Cargo.toml:123-126].

```sh
# Run desktop application with demo project
cargo run --release -p filmcraft

# Run desktop application without demo project
cargo run --release -p filmcraft -- --empty

# Run desktop app with JSON-lines control server on port 9876
cargo run --release -p filmcraft -- --control 9876

# List engine commands via CLI
cargo run --release -p filmcraft-cli -- commands

# Render a headless demo frame
cargo run --release -p filmcraft-cli -- render --demo --seconds 3 --out frame.png

# Run headless Model Context Protocol (MCP) server on stdio
cargo run --release -p filmcraft-cli -- mcp --demo

# Build and serve the web application locally
cargo xtask web --serve 8765
```

Sources: [docs/contributing.md:26-37](), [Cargo.toml:1-125]()

---

## Workspace Automation (`cargo xtask`)

The automation framework is implemented in `xtask/src/main.rs` and provides verification tasks invoked via `.cargo/config.toml` aliases [xtask/src/main.rs:1-167](), [docs/contributing.md:85-86]().

### Natural Language to Code Mapping: Task Automation

```mermaid
graph TD
    CLI["User Invocation: cargo xtask ci"] --> Main["xtask/src/main.rs:main()"]
    Main --> Layers["xtask::layers()"]
    Main --> Assets["xtask::assets()"]
    Main --> Wasm["cargo check --target wasm32-unknown-unknown"]
    Main --> Clippy["cargo clippy --workspace --all-targets"]
    
    Layers --> CheckDeps["Validate Workspace Crate Dependencies against L0-L6 Rules"]
    Assets --> CheckSidecars["Verify *.attribution Sidecars & ATTRIBUTION.md Entries"]
    
    subgraph "Code Entities"
        Main
        Layers
        Assets
    end
```

Sources: [xtask/src/main.rs:1-167](), [docs/contributing.md:69-86]()

### Task Definitions
* **`cargo xtask layers`**: Enforces strict downward dependency layering (L0 through L6) defined in `xtask::layers()` [xtask/src/main.rs:135-167](). L0 codec crates depend strictly on `filmcraft-bitstream`; UI and OS crates (`egui`, `eframe`, `cpal`, `rfd`) are prohibited below L5 [xtask/src/main.rs:97-159]().
* **`cargo xtask assets`**: Validates that every asset file possesses a corresponding `.attribution` sidecar containing required metadata fields (`asset`, `title`, `author`, `source`, `license`, `added`) and an entry in `ATTRIBUTION.md` [xtask/src/main.rs:170-189](), [AGENTS.md:68-80]().
* **`cargo xtask wasm`**: Runs `cargo check` targeting `wasm32-unknown-unknown` across L0–L4 crates, UI egui bindings, and the web application [xtask/src/main.rs:5-8]().
* **`cargo xtask ci`**: Executes the full quality gate sequence (formatting check, clippy with `-D warnings`, workspace tests, layer rules, attribution validation, and WASM checks) [xtask/src/main.rs:15-15](), [docs/contributing.md:73-82]().

Sources: [xtask/src/main.rs:1-189](), [docs/contributing.md:69-86]()

---

## Contribution Governance & Engineering Policies

### 1. Zero-Crash Policy
Production code must never panic or crash. A crash results in data loss, outranking feature development [AGENTS.md:7-13]().
* **Result Propagation**: Use `Result<T, E>` and propagate failures via `?`. Avoid discarding context through crude error mapping [AGENTS.md:14-16]().
* **Prohibited Panicking Primitives**: Methods such as `unwrap()`, `expect()`, `panic!()`, `unreachable!()`, `todo!()`, and `unimplemented!()` are strictly forbidden outside tests [AGENTS.md:17-21]().
* **Unsafe Code Ban**: `unsafe_code = "forbid"` is enforced across the workspace [Cargo.toml:72-73](), [AGENTS.md:22-27](). The single permitted exception is `crates/platform`, which wraps OS media APIs (`VideoToolbox`) inside isolated FFI modules with safe `Result`-returning abstractions and pure-Rust decoders as fallback paths [AGENTS.md:22-27]().
* **Hostile Inputs**: All data sourced from media containers, project files, CLI parameters, and UI states must be treated as untrusted. Use `.get()` instead of direct indexing, apply checked/saturating arithmetic, and bound all recursions [AGENTS.md:28-35]().

Sources: [AGENTS.md:7-48](), [Cargo.toml:72-74]()

### 2. Clean-Room & Asset Policy
FilmCraft is a clean-room implementation [AGENTS.md:50-88]().
* **No Proprietary Assets**: No Adobe iconography, fonts, presets, templates, or UI screenshots may be committed, embedded via `include_bytes!`, or referenced [AGENTS.md:58-63]().
* **Open Licensing**: Every media asset, icon, font, or LUT must be openly licensed (MIT, Apache-2.0, CC0, CC BY) or authored directly by contributors [AGENTS.md:64-67]().
* **Mandatory Attribution**: Every asset requires a `<filename>.attribution` sidecar file and a matching record in `ATTRIBUTION.md` [AGENTS.md:68-80]().

Sources: [AGENTS.md:49-88](), [xtask/src/main.rs:170-189]()

---

## Quality Gate Verification Workflow

```mermaid
graph TD
    Commit["Developer Commit"] --> Fmt["cargo fmt --check"]
    Fmt --> Clippy["cargo clippy --workspace --all-targets -- -D warnings"]
    Clippy --> Test["cargo test --workspace"]
    Test --> Layers["cargo xtask layers"]
    Layers --> Assets["cargo xtask assets"]
    Assets --> Wasm["cargo xtask wasm"]
    Wasm --> Success["Green State / Pull Request Ready"]

    subgraph "Verification Pipeline (cargo xtask ci)"
        Fmt
        Clippy
        Test
        Layers
        Assets
        Wasm
    end
```

Sources: [docs/contributing.md:69-82](), [xtask/src/main.rs:15-15]()

---

# Page: Workspace Architecture & Layering

# Workspace Architecture & Layering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [ROADMAP.md](ROADMAP.md)
- [crates/bitstream/Cargo.toml](crates/bitstream/Cargo.toml)
- [crates/color/Cargo.toml](crates/color/Cargo.toml)
- [crates/engine/Cargo.toml](crates/engine/Cargo.toml)
- [crates/geom/Cargo.toml](crates/geom/Cargo.toml)
- [crates/time/Cargo.toml](crates/time/Cargo.toml)
- [crates/ui-egui/Cargo.toml](crates/ui-egui/Cargo.toml)
- [crates/ui-egui/src/panels/meters.rs](crates/ui-egui/src/panels/meters.rs)
- [crates/ui-egui/tests/scripted.rs](crates/ui-egui/tests/scripted.rs)
- [docs/architecture.md](docs/architecture.md)
- [docs/testing.md](docs/testing.md)
- [xtask/src/main.rs](xtask/src/main.rs)
- [xtask/src/version.rs](xtask/src/version.rs)

</details>



### Purpose & Scope
This page details the structural organization of the FilmCraft codebase (`https://github.com/storytold/filmcraft`), managed as a strict Cargo workspace. It covers workspace members, the hierarchical L0–L6 layering model, automated enforcement rules via `cargo xtask layers`, restrictions on UI and platform-specific crates, and centralized workspace versioning.

---

## Cargo Workspace Members & Layout
FilmCraft is organized as a single Cargo workspace containing modular library crates in `crates/`, application binaries in `apps/`, and workspace automation tasks in `xtask/`. The root `Cargo.toml` defines workspace members, rust version constraints (`1.95`), and workspace-wide dependencies [Cargo.toml:1-12]().

The directory structure maps directly to crate categories:
- `crates/`: Low-level foundation (`time`, `geom`, `color`), media decoders, editing logic, rendering pipelines, and the egui frontend.
- `apps/`: Executable entry points (`filmcraft` desktop app, `filmcraft-cli` headless runner, `filmcraft-web` WASM application).
- `xtask/`: Build automation, validation scripts (`cargo xtask ci`, `cargo xtask layers`), and asset verification.

Sources: [Cargo.toml:1-12]()

---

## The Layering Model (L0–L6)
Crates are classified into seven discrete layers (L0 through L6) to enforce strict unidirectional dependency flow. Lower layers cannot depend on higher layers, preventing circular dependencies and architectural bloat.

### Diagram: Workspace Layer Architecture (Natural Language to Code Entity Space)
This diagram maps abstract system tiers (Natural Language Space) to their corresponding Cargo workspace members (Code Entity Space).

```mermaid
graph TD
    subg6["L6: Applications"]
    app_desktop["filmcraft (apps/filmcraft)"]:::dummy
    app_cli["filmcraft-cli (apps/filmcraft-cli)"]:::dummy
    app_web["filmcraft-web (apps/filmcraft-web)"]:::dummy

    subg5["L5: Frontends & Automation"]
    ui_egui["filmcraft-ui-egui"]:::dummy
    automation["filmcraft-automation"]:::dummy
    platform["filmcraft-platform"]:::dummy

    subg4["L4: Engine Core"]
    engine["filmcraft-engine"]:::dummy

    subg3["L3: Rendering & Export"]
    render["filmcraft-render"]:::dummy
    gpu["filmcraft-gpu"]:::dummy
    export["filmcraft-export"]:::dummy
    scopes["filmcraft-scopes"]:::dummy

    subg2["L2: Editing & Codec Hub"]
    edit["filmcraft-edit"]:::dummy
    codecs["filmcraft-codecs"]:::dummy
    interchange["filmcraft-interchange"]:::dummy

    subg1["L1: Primitives & Models"]
    project["filmcraft-project"]:::dummy
    media["filmcraft-media"]:::dummy
    frame["filmcraft-frame"]:::dummy

    subg0["L0: Foundation & Codecs"]
    time_crate["filmcraft-time"]:::dummy
    h264_crate["filmcraft-h264"]:::dummy

    subg6 --> subg5 --> subg4 --> subg3 --> subg2 --> subg1 --> subg0
```

Sources: [docs/architecture.md:20-78]()

---

## Enforcement Mechanics via `cargo xtask layers`
Dependency constraints are automatically verified by `cargo xtask layers`, which parses Cargo metadata and checks edges against the allowed rules defined in `xtask/src/main.rs`.

### Diagram: Layer Enforcement Validation Flow
This diagram illustrates the verification logic executed by `xtask::main::layers()`.

```mermaid
sequenceDiagram
    autonumber
    participant XTask as "xtask::main::layers()"
    participant Metadata as "cargo metadata"
    participant Validator as "layers() Validation Loop"

    XTask->>Metadata: "Command::new(CARGO).args([metadata, --no-deps])"
    Metadata-->>XTask: "JSON Output (Packages & Dependencies)"
    loop For each workspace crate and dependency
        XTask->>Validator: "Check layer assignment (LAYERS)"
        Validator->>Validator: "Validate UI-only restrictions (UI_ONLY)"
        Validator->>Validator: "Assert downward-only edge (dl <= l)"
        Validator->>Validator: "Check allowed same-layer edges (SAME_LAYER)"
    end
    Validator-->>XTask: "Pass or Report Layer Violation Errors"
```

The validation process evaluates three primary rules for every edge:
1. **Assignment Check**: Every workspace member must be mapped in the `LAYERS` constant array [xtask/src/main.rs:25-77]().
2. **Direction Check**: Crates cannot depend on higher-numbered layers (`dl > l`) [xtask/src/main.rs:154-155]().
3. **Same-Layer Restrictions**: Same-layer dependencies (`dl == l`) are forbidden unless explicitly whitelisted in `SAME_LAYER` [xtask/src/main.rs:83-95]().
4. **L0 Isolation**: L0 codec/container crates are restricted to depending exclusively on `bitstream` and foundation primitives [xtask/src/main.rs:152-153]().

Sources: [xtask/src/main.rs:25-167]()

---

## UI-Only Crate Restrictions
To ensure headless core architecture (allowing CLI, MCP server, and WASM environments to operate without windowing dependencies), UI toolkits and windowing libraries are strictly prohibited below Layer 5.

The `UI_ONLY` array defines restricted crates:
- `egui`
- `eframe`
- `egui-wgpu`
- `winit`
- `rfd`
- `cpal`
- `muda`

If any crate in layers L0 through L4 includes a dependency listed in `UI_ONLY`, `cargo xtask layers` catches the infraction and fails the check [xtask/src/main.rs:97-99]().

Sources: [xtask/src/main.rs:97-99](), [xtask/src/main.rs:144-146]()

---

## Workspace Versioning
Version management is centralized to maintain synchronization across all workspace members. The single source of truth resides in the root `Cargo.toml` under `[workspace.package] version` [xtask/version.rs:1-5]().

Individual crates inherit this version using `version.workspace = true`. Modifications are handled programmatically via `cargo xtask version set <version>`, which parses, validates semver compliance, updates the manifest atomically, and refreshes `Cargo.lock` [xtask/version.rs:78-104]().

Sources: [xtask/version.rs:1-104]()

---

# Page: Engine Core

# Engine Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands.rs](crates/engine/src/commands.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/sequence_inspect_tests.rs](crates/engine/src/sequence_inspect_tests.rs)
- [crates/engine/src/timeline_move_tests.rs](crates/engine/src/timeline_move_tests.rs)
- [docs/agents.md](docs/agents.md)
- [docs/control-protocol.md](docs/control-protocol.md)

</details>



The engine core provides the headless backend of FilmCraft, managing the project state, command dispatch, undo history, persistence, time structures, and user input mapping. Every user-visible action, UI button, timeline gesture, CLI subcommand, and AI agent call passes through a unified execution pipeline centered on the engine façade [crates/engine/src/lib.rs:1-12]().

For detailed information, refer to the child pages:
- [Command Registry & Session::execute](#2.1)
- [Project Document Model](#2.2)
- [Persistence, Autosave & Recovery](#2.3)
- [Time Model](#2.4)
- [Keyboard Shortcuts & Presets](#2.5)

---

## Session and Command Dispatch

The engine core centers around the `Session` struct, which maintains the active project state, timeline selections, tool modes, and undo history. User actions and automation scripts invoke functionality exclusively through a uniform command pattern (`Session::execute`), decoupling the underlying video editing operations from frontend frameworks like `ui-egui` or external automation drivers [crates/engine/src/lib.rs:1-12]().

Each action is defined by a stable string identifier (e.g., `sequence.addEdit`, `timeline.trim`, `markers.markIn`) backed by a metadata structure called `CommandSpec` [crates/engine/src/commands.rs:22-36](). The command registry exposes metadata including menu paths, default shortcuts, parameter documentation schemas, enablement predicates, and execution closures [crates/engine/src/commands.rs:22-36]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["User Click / AI Agent Call"] --> B["Command ID & JSON Params"]
    end
    subgraph "Code Entity Space"
      B --> C["Session::execute"]
      C --> D["crates::commands::find"]
      D --> E["CommandSpec::enabled"]
      E --> F["CommandSpec::run"]
      F --> G["Arc<Project> Mutation"]
    end
```
*Figure 1: Mapping user requests and agent commands to the engine execution pipeline.*

Sources: `crates/engine/src/lib.rs:1-12()`, `crates/engine/src/commands.rs:22-36()`

---

## Copy-on-Write Project Model & Undo History

To make edit operations both performant and fully undoable, the document model is encapsulated within an `Arc<Project>` [crates/engine/src/lib.rs:8-10](). Edits operate via copy-on-write (CoW) semantics. When a command modifies a project, untouched sub-trees or assets share references, avoiding deep allocations.

The undo history retains whole-project snapshots in a lightweight manner due to this structural sharing. Because state transitions are pure transformations from one `Arc<Project>` to another via `Session::execute`, branching history, undo, and redo actions execute with minimal latency.

```mermaid
graph TD
    subgraph "State Management"
        H["Session History"] --> S1["Arc<Project> v1"]
        H --> S2["Arc<Project> v2"]
        S2 --> P1["Project Data"]
        S2 --> P2["Shared Immutable Bins & Media"]
    end
```
*Figure 2: Structural sharing and undo snapshot management within `Session`.*

For details on the document structure containing bins, sequences, tracks, track items, effects, and keyframed parameters, see [Project Document Model](#2.2).

Sources: `crates/engine/src/lib.rs:8-10()`

---

## Subsystem Overviews and Child Links

The engine core integrates several specialized subsystems responsible for persistence, temporal calculations, format serialization, and keyboard interactions:

- **Persistence, Autosave & Recovery**: Manages serialization of the `.fcproj` project format envelope, schema migrations, atomic file writes via temporary files and `fsync`, autosave daemons, and crash recovery journaling. For details, see [Persistence, Autosave & Recovery](#2.3).
- **Time Model**: Defines foundational primitives such as the `Tick` base unit, frame rates, timecode parsing utilities, and mathematical bounds for geometry and color. For details, see [Time Model](#2.4).
- **Keyboard Shortcuts & Presets**: Resolves user key combinations, loads keyboard preset configurations, maps shortcuts to command IDs, and dispatches clip operations and tools. For details, see [Keyboard Shortcuts & Presets](#2.5).

Sources: `crates/engine/src/lib.rs:13-52()`

---

# Page: Command Registry & Session::execute

# Command Registry & Session::execute

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands.rs](crates/engine/src/commands.rs)
- [crates/engine/src/explicit_targets_tests.rs](crates/engine/src/explicit_targets_tests.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/sequence_inspect_tests.rs](crates/engine/src/sequence_inspect_tests.rs)
- [crates/engine/src/timeline_move_tests.rs](crates/engine/src/timeline_move_tests.rs)
- [docs/agents.md](docs/agents.md)
- [docs/control-protocol.md](docs/control-protocol.md)

</details>



## Purpose and Scope

The engine core of Filmcraft relies on a centralized command registry and execution dispatch mechanism. Every user-visible action—whether triggered via the `ui-egui` frontend, a keyboard shortcut, the local control protocol, or an AI agent via Model Context Protocol (MCP)—maps to exactly one stable command identifier [crates/engine/src/commands.rs:1-2] [crates/engine/src/lib.rs:1-7]. This leaf page details the implementation of `CommandSpec` metadata, enablement predicates, parameter parsing helpers, explicit target resolution, panic containment, and journaling within `Session::execute`.

Sources: `crates/engine/src/commands.rs:1-56`, `crates/engine/src/lib.rs:1-10`

---

## CommandSpec Metadata & Registry Structure

Every command is defined by a `CommandSpec` struct containing static metadata and execution pointers [crates/engine/src/commands.rs:22-36]. Commands are registered globally using an initialization lock pattern via `OnceLock` [crates/engine/src/commands.rs:49-52].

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
}
```

Commands are declared concisely using helper macros `cmd!` for mutable actions and `query!` for read-only inspections [crates/engine/src/commands.rs:38-47]. The registry supports lookup by string identifier through `find` [crates/engine/src/commands.rs:54-56].

Sources: `crates/engine/src/commands.rs:22-56`

---

## Dispatch Flow: Natural Language Space to Code Entity Space

When a command is requested, the request passes through the session execution bridge, checking enablement, parsing JSON parameters, executing the handler function, and recording changes to history if mutable.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserAction[""UserClicksMenuOrShortcut""] --> MCPCall[""AgentCallsCommandRun""]
    end

    subgraph "CodeEntitySpace"
        MCPCall --> SessionExecute[""Session::execute(id, params)""]
        UserAction --> SessionExecute
        SessionExecute --> FindCmd[""commands::find(id)""]
        FindCmd --> CheckEnabled[""CommandSpec::enabled(&Session)""]
        CheckEnabled --> ParseParams[""ParameterParsingHelpers(str_p, f64_p, fps_p)""]
        ParseParams --> RunHandler[""CommandSpec::run(&mut Session, &Value)""]
        RunHandler --> JournalHistory[""Session::history.push(project_snapshot)""]
    end

    Sources: crates/engine/src/lib.rs:1-7, crates/engine/src/commands.rs:19-56, docs/agents.md:36-45
```

Sources: `crates/engine/src/lib.rs:1-7`, `crates/engine/src/commands.rs:19-56`, `docs/agents.md:36-45`

---

## Enablement Predicates & Context Evaluation

Before execution or UI rendering, a command's enablement predicate evaluates the current `Session` state and returns `std::result::Result<(), String>` [crates/engine/src/commands.rs:20]. Standard predicates validate preconditions such as open sequences, active selections, undo history availability, and saved paths [crates/engine/src/commands.rs:60-112].

| Predicate Function | Evaluation Rule | Source Reference |
|--------------------|-----------------|------------------|
| `always` | Always returns `Ok(())` | `crates/engine/src/commands.rs:60-62` |
| `has_seq` | Verifies `s.active_sequence()` is `Some` | `crates/engine/src/commands.rs:75-77` |
| `has_selection` | Requires active sequence and non-empty `s.state.selection` | `crates/engine/src/commands.rs:78-81` |
| `can_undo` | Checks `s.history.can_undo()` | `crates/engine/src/commands.rs:91-93` |
| `has_saved_path` | Ensures `s.path` is `Some` | `crates/engine/src/commands.rs:68-70` |

Sources: `crates/engine/src/commands.rs:58-112`

---

## Explicit Targets vs. Selection State

By default, editing commands evaluate enablement against the active timeline or project selections [docs/control-protocol.md:34-39]. However, callers (such as automated agents or batch processors) can pass explicit targets in the parameter dictionary under keys like `clips`, `clip`, `items`, or `item` [crates/engine/src/commands.rs:113-138].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ExplicitParam[""CallerProvidesExplicitClipIds""] --> TargetCheck[""CommandEvaluatesExplicitTarget""]
    end

    subgraph "CodeEntitySpace"
        ExplicitParam --> NamedIds[""commands::named_ids(spec, p, many, one)""]
        NamedIds --> NamedClips[""commands::named_clips(s, spec, p)""]
        NamedClips --> FilterActive[""Sequence::find_item(ClipId)""]
        FilterActive --> BypassSelection[""BypassUISelectionState""]
        BypassSelection --> ExecAction[""ExecuteCommandWithoutChangingSelection""]
    end

    Sources: crates/engine/src/commands.rs:113-138, docs/control-protocol.md:34-39
```

When explicit IDs match items in the active sequence or project model, enablement bypasses the current UI selection state without mutating the user's focus or selection selections [crates/engine/src/commands.rs:113-138] [docs/control-protocol.md:34-39].

Sources: `crates/engine/src/commands.rs:113-138`, `docs/control-protocol.md:34-39`, `crates/engine/src/explicit_targets_tests.rs:1-64`

---

## Parameter Parsing & Error Handling

Parameters are passed as `serde_json::Value` objects and unpacked using robust helper functions [crates/engine/src/commands.rs:140-154]. Helpers like `str_p`, `f64_p`, and `fps_p` safely extract and validate expected types, returning structured `EngineError::BadParams` variants when validation fails [crates/engine/src/commands.rs:142-154] [crates/engine/src/lib.rs:74-81].

```rust
pub(crate) fn bad(cmd: &str, msg: impl Into<String>) -> EngineError {
    EngineError::BadParams { cmd: cmd.into(), msg: msg.into() }
}
```

Sources: `crates/engine/src/commands.rs:140-154`, `crates/engine/src/lib.rs:74-91`

---

## Panic Containment, Journaling & Undo History

Filmcraft enforces a strict zero-crash and panic-free policy across core layers [crates/engine/src/lib.rs:11]. The project model is wrapped in an `Arc<Project>` and edited copy-on-write [crates/engine/src/lib.rs:8-9]. When a command successfully executes with `journal: true` [crates/engine/src/commands.rs:34-36], `Session` pushes a whole-project snapshot onto the undo history stack [crates/engine/src/lib.rs:8-9]. Structural sharing ensures these snapshots remain highly memory-efficient across edits [crates/engine/src/lib.rs:8-9].

Sources: `crates/engine/src/lib.rs:8-12`, `crates/engine/src/commands.rs:34-36`

---

# Page: Project Document Model

# Project Document Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/interchange.rs](crates/engine/src/interchange.rs)
- [crates/engine/src/interchange_auto_points_tests.rs](crates/engine/src/interchange_auto_points_tests.rs)
- [crates/engine/src/media_test_util.rs](crates/engine/src/media_test_util.rs)
- [crates/engine/src/mixer.rs](crates/engine/src/mixer.rs)
- [crates/engine/src/relink.rs](crates/engine/src/relink.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/format/src/lib.rs](crates/format/src/lib.rs)
- [crates/format/tests/fixtures.rs](crates/format/tests/fixtures.rs)
- [crates/project/src/effect.rs](crates/project/src/effect.rs)
- [crates/project/src/keyframe.rs](crates/project/src/keyframe.rs)
- [crates/project/src/lib.rs](crates/project/src/lib.rs)
- [crates/render/src/audio.rs](crates/render/src/audio.rs)
- [crates/render/src/audio_fx.rs](crates/render/src/audio_fx.rs)
- [crates/ui-egui/src/panels/audio_fx_editor.rs](crates/ui-egui/src/panels/audio_fx_editor.rs)
- [crates/ui-egui/src/panels/mixer.rs](crates/ui-egui/src/panels/mixer.rs)
- [crates/ui-egui/tests/audio_fx_editor_ui.rs](crates/ui-egui/tests/audio_fx_editor_ui.rs)
- [crates/ui-egui/tests/mixer_ui.rs](crates/ui-egui/tests/mixer_ui.rs)
- [docs/project-files.md](docs/project-files.md)

</details>



## Purpose and Scope

The Project Document Model (`filmcraft-project`) defines the core data structures representing an NLE project. A project is structured as pure, serializable Serde data contained within `crates/project/src/lib.rs` [crates/project/src/lib.rs:1-7](). The engine wraps the project in an `Arc<Project>` and edits it copy-on-write, enabling zero-cost undo snapshots and lock-free concurrent background reads [crates/project/src/lib.rs:3-6](). 

This model encompasses project asset hierarchy (bins and media items), time-ordered editing containers (sequences and tracks), clip instances (`TrackItem`), effects (`EffectInstance`), keyframed parameters (`Param`), and audio mixing metadata.

Sources: `crates/project/src/lib.rs:1-10` [crates/project/src/lib.rs:1-10]()

---

## Core Document Structure: Project, Bins, and Items

The root data structure is `Project`, which maintains a tree-based bin organization and a flat dictionary of project items keyed by `ItemId`.

### Key Structs & Identifiers
- **`Project`**: Root container holding metadata, project settings, root bin (`root: Bin`), a flat collection of items (`items: BTreeMap<ItemId, ProjectItem>`), and identification counters (`next_id`).
- **`Bin`**: Folder node in the project panel tree containing `BinEntry` items (either nested bins or item references).
- **`ProjectItem`**: Represents media sources, sequences, or synthetic generators via `ItemKind`:
  - `ItemKind::Media`: Backed by a `MediaRef` (File path or generator) and `MediaInfo`.
  - `ItemKind::Sequence`: References a timeline sequence.

```rust
pub struct Project {
    pub name: String,
    pub settings: ProjectSettings,
    pub root: Bin,
    pub items: BTreeMap<ItemId, ProjectItem>,
    pub source_graphics: BTreeMap<u64, SourceGraphic>,
    pub transcripts: BTreeMap<ItemId, Transcript>,
    pub search_bins: Vec<SearchBin>,
}
```

Sources: `crates/project/src/lib.rs:3-56` [crates/project/src/lib.rs:3-56](), `docs/project-files.md:1-20` [docs/project-files.md:1-20]()

---

## Timeline Model: Sequence, Tracks, and TrackItems

Sequences represent individual timelines composed of parallel video and audio tracks.

### Track & Clip Layout
- **`Sequence`**: Contains video tracks (`video_tracks: Vec<Track>`), audio tracks (`audio_tracks: Vec<Track>`), sequence settings, frame rate (`FrameRate`), time markers (`markers`), and captions.
- **`Track`**: Represents an individual editing lane with a `TrackId`, `TrackKind` (Video or Audio), channel configurations, sync-lock flags, and a collection of sequence clips (`items: Vec<TrackItem>`) and transitions (`transitions: Vec<Transition>`).
- **`TrackItem`**: A specific instance of a source item placed on a timeline track. It defines timeline positioning (`start`, `duration`), source media mapping (`source_in`), speed ramps, clip-level effects (`effects`), and linkage identifiers (`link`) connecting video and audio clips.

Sources: `crates/project/src/lib.rs:3-6` [crates/project/src/lib.rs:3-6](), `crates/engine/src/tests.rs:10-24` [crates/engine/src/tests.rs:10-24]()

---

## Effect Instances and Parameter Schemas

Effects applied to clips, tracks, or submixes are instantiated through `EffectInstance` structs referencing global `EffectDef` registries.

### Definitions and Instances
- **`EffectDef`**: Static metadata defining an effect's unique string ID, display name, category path, acceleration capabilities, and parameter definitions (`params: Vec<ParamDef>`). Intrinsic effects (such as the standard Motion and Opacity properties) are automatically present on every clip.
- **`EffectInstance`**: Runtime container on a `TrackItem` or mixer strip holding:
  - `effect`: String identifier linking back to `EffectDef`.
  - `enabled`: Boolean toggle.
  - `params`: Map of parameter IDs to dynamic `Param` structures.
  - `masks`: Vector of Bézier mask paths (`Mask`) for spatial effect isolation.

```rust
pub struct EffectInstance {
    pub effect: String,
    pub enabled: bool,
    pub params: BTreeMap<String, Param>,
    pub masks: Vec<Mask>,
    pub post_fader: bool,
    pub essential: bool,
    pub layer: Option<Box<LayerExtra>>,
}
```

Sources: `crates/project/src/effect.rs:1-122` [crates/project/src/effect.rs:1-122]()

---

## Keyframed Parameters (`Param`, `Keyframe`, `ParamValue`)

Parameters support static values or time-variant animation curves evaluated per tick.

### Parameter Primitives
- **`ParamValue`**: Enum supporting `Float(f64)`, `Vec2(Vec2)`, `Color([f32; 4])`, `Bool(bool)`, `Choice(u32)`, `Text(String)`, `Curve(Vec<[f32; 2]>)`, and `Path(MaskPath)`.
  - *Note on Point Parameters (`Vec2`)*: Coordinates use `NaN` to indicate an "auto" state (auto-centering relative to frame or source dimensions). JSON serializes `NaN` as `null` [docs/project-files.md:22-28]().
- **`Keyframe`**: Represents a temporal node containing `time` (clip-relative tick), `value`, temporal `interp` (`Interpolation`), and handle influences (`out_influence`, `in_influence`).
- **`Param`**: Holds a default `value` and an ordered vector of `keyframes`. If `keyframes` is empty, the parameter evaluates as static.

```rust
pub struct Keyframe {
    pub time: Tick,
    pub value: ParamValue,
    pub interp: Interpolation,
    pub out_influence: f64,
    pub in_influence: f64,
}

pub struct Param {
    pub value: ParamValue,
    pub keyframes: Vec<Keyframe>,
}
```

Sources: `crates/project/src/keyframe.rs:1-179` [crates/project/src/keyframe.rs:1-179](), `crates/project/src/effect.rs:133-142` [crates/project/src/effect.rs:133-142]()

---

## Essential Sound Properties

FilmCraft includes Premiere-style Essential Sound categorization for audio workflow automation.

- **`EssentialAudioType` / `AudioType`**: Classifies audio clips into semantic categories such as Dialogue, Music, SFX, or Ambient, influencing automatic ducking and loudness targets.
- **`EssentialSound`**: Container structure attached to audio effects or clips exposing simplified parameter subsets (e.g., Clarity, Lofi, Reverb, Dynamic presets) managed through the Essential Sound panel interface.

Sources: `crates/project/src/lib.rs:14` [crates/project/src/lib.rs:14](), `docs/project-files.md:37-45` [docs/project-files.md:37-45]()

---

## Architecture Diagrams

### Diagram 1: Project Hierarchy to Code Entities
The following diagram maps natural-language project containers to their corresponding Rust structs within the `filmcraft-project` crate.

Title: Project Document Hierarchy Entity Mapping

```mermaid
classDiagram
    direction TB
    class Project {
        +String name
        +Bin root
        +BTreeMap items
        +BTreeMap transcripts
    }
    class Bin {
        +String name
        +Vec children
    }
    class ProjectItem {
        +ItemId id
        +String name
        +ItemKind kind
    }
    class Sequence {
        +FrameRate rate
        +Vec video_tracks
        +Vec audio_tracks
        +Vec markers
    }
    class Track {
        +TrackId id
        +TrackKind kind
        +Vec items
        +Vec transitions
    }
    class TrackItem {
        +ClipId id
        +Tick start
        +Tick duration
        +Tick source_in
        +Vec effects
    }

    Project --> Bin : "root"
    Project --> ProjectItem : "items map"
    Bin --> BinEntry : "children"
    ProjectItem --> Sequence : "ItemKind::Sequence"
    Sequence --> Track : "video/audio_tracks"
    Track --> TrackItem : "items"
```

Sources: `crates/project/src/lib.rs:3-56` [crates/project/src/lib.rs:3-56]()

---

### Diagram 2: Parameter Animation and Effect Model
This diagram maps the natural-language concept of animated properties and effect containers to the underlying Rust codebase entities.

Title: Effect Instance and Keyframed Parameter Entity Mapping

```mermaid
classDiagram
    direction TB
    class TrackItem {
        +Vec effects
    }
    class EffectInstance {
        +String effect
        +bool enabled
        +BTreeMap params
        +Vec masks
    }
    class Param {
        +ParamValue value
        +Vec keyframes
    }
    class Keyframe {
        +Tick time
        +ParamValue value
        +Interpolation interp
        +f64 out_influence
    }
    class ParamValue {
        <<enumeration>>
        Float(f64)
        Vec2(Vec2)
        Color(f32[])
        Path(MaskPath)
    }

    TrackItem --> EffectInstance : "effects"
    EffectInstance --> Param : "params map"
    Param --> Keyframe : "keyframes"
    Param --> ParamValue : "value"
    Keyframe --> ParamValue : "value"
```

Sources: `crates/project/src/effect.rs:104-122` [crates/project/src/effect.rs:104-122](), `crates/project/src/keyframe.rs:11-174` [crates/project/src/keyframe.rs:11-174]()

---

# Page: Persistence, Autosave & Recovery

# Persistence, Autosave & Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/autosave.rs](crates/engine/src/autosave.rs)
- [crates/engine/src/autosave_tests.rs](crates/engine/src/autosave_tests.rs)
- [crates/engine/src/file_tests.rs](crates/engine/src/file_tests.rs)
- [crates/engine/src/interchange.rs](crates/engine/src/interchange.rs)
- [crates/engine/src/interchange_auto_points_tests.rs](crates/engine/src/interchange_auto_points_tests.rs)
- [crates/engine/src/media_test_util.rs](crates/engine/src/media_test_util.rs)
- [crates/engine/src/relink.rs](crates/engine/src/relink.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/format/Cargo.toml](crates/format/Cargo.toml)
- [crates/format/src/atomic.rs](crates/format/src/atomic.rs)
- [crates/format/src/autosave.rs](crates/format/src/autosave.rs)
- [crates/format/src/lib.rs](crates/format/src/lib.rs)
- [crates/format/tests/fixtures.rs](crates/format/tests/fixtures.rs)
- [crates/project/src/keyframe.rs](crates/project/src/keyframe.rs)
- [crates/project/src/lib.rs](crates/project/src/lib.rs)
- [docs/project-files.md](docs/project-files.md)

</details>



## Purpose & Scope
This page details the persistence architecture of FilmCraft implemented across `crates/format` (`filmcraft-format`) and `crates/engine`. It covers the `.fcproj` document container envelope, schema versioning and migration pipelines, atomic write guarantees (`atomic_write`), background auto-save ring rotation, and the crash-recovery journaling subsystem.

Sources: `crates/format/src/lib.rs:1-36`, `docs/project-files.md:1-15`

---

## 1. The `.fcproj` Format Envelope & Schema Migrations
FilmCraft projects are stored as UTF-8 JSON wrapped inside a top-level format envelope (`EnvelopeOut` / `EnvelopeIn`). This envelope explicitly declares the file format identifier, document schema version, writer generator string, and the root serialized `Project` structure.

```json
{
  "format": "filmcraft.project",
  "schema_version": 12,
  "generator": "FilmCraft 0.1.0",
  "project": { "name": "…", "settings": { … }, "root": { … }, "items": { … }, "next_id": 48 }
}
```

When a project file is loaded via `filmcraft_format::decode`, `detect_version` inspects the version header [`crates/format/src/lib.rs:143-146`](). If the found version is older than `SCHEMA_VERSION`, a sequential chain of migration functions defined in `MIGRATIONS` upgrades the JSON `Value` document in memory prior to deserialization [`docs/project-files.md:47-51`](). If the version is newer than `SCHEMA_VERSION`, decoding aborts with `FormatError::TooNew` to prevent silent data loss or field dropping [`crates/format/src/lib.rs:65-78`, `docs/project-files.md:69-76`]().

When an upgraded legacy file is saved for the first time, FilmCraft preserves a pristine backup copy alongside it named `<name> (schema v1 backup).fcproj` [`docs/project-files.md:65-68`]().

```mermaid
graph TD
    subcodeDisk["Disk File bytes"] --> subcodeDetect["filmcraft_format::detect_version()"]
    subcodeDetect -->|"schema_version == SCHEMA_VERSION"| subcodeDecode["serde_json::from_value(project)"]
    subcodeDetect -->|"schema_version < SCHEMA_VERSION"| subcodeMigrate["filmcraft_format::MIGRATIONS chain"]
    subcodeMigrate --> subcodeDecode
    subcodeDetect -->|"schema_version > SCHEMA_VERSION"| subcodeError["FormatError::TooNew"]
```
Sources: `crates/format/src/lib.rs:48-78`, `docs/project-files.md:30-76`

---

## 2. Atomic Persistence (`atomic_write`)
To protect user work against power cuts, kernel panics, or application crashes during serialization, all project file writes, auto-saves, recovery snapshots, and preference files use `filmcraft_format::atomic_write` [`docs/project-files.md:78-87`]().

The sequence executed by `atomic_write` in `crates/format/src/atomic.rs` guarantees all-or-nothing file replacement:
1. Serialize the document payload to a temporary file created in the **exact same directory** as the destination (`.<name>.<pid>-<n>.tmp`) [`docs/project-files.md:83`]().
2. Execute an explicit `fsync` system call on the temporary file handle to flush dirty blocks to persistent storage [`docs/project-files.md:84`]().
3. Perform an atomic filesystem `rename` operation replacing the target path with the temp file [`docs/project-files.md:85`]().
4. Execute an explicit `fsync` on the parent directory handle to ensure directory metadata persistence [`docs/project-files.md:86`]().

If any step fails, the temporary file is cleaned up, leaving the original target file untouched [`docs/project-files.md:88-89`].

Sources: `docs/project-files.md:78-90`, `crates/format/src/atomic.rs:1-30`

---

## 3. Auto-Save Ring & Rotation
Auto-save is driven by user preferences configured via `AutoSavePrefs` [`crates/engine/src/autosave.rs:37-58`]. At regular intervals (controlled by `autoSave.intervalMinutes`), if the project has been modified since the last auto-save, a background worker serializes and writes a snapshot [`docs/project-files.md:103-112`]().

- **Naming Convention:** Auto-saved files are written to an `Auto-Save` subdirectory next to the active project as `<name>-YYYY-MM-DD_HH-MM-SS.fcproj` using local time [`docs/project-files.md:117-118`](). Unsaved projects write to a default data directory [`docs/project-files.md:118-119`]().
- **Rotation Ring:** After writing a new version, the directory is scanned for files matching the exact naming pattern, and older files beyond `autoSave.maxVersions` (default 20, max 1000) are pruned [`crates/engine/src/autosave.rs:61-66`, `docs/project-files.md:119-122`]().

Sources: `crates/engine/src/autosave.rs:37-66`, `docs/project-files.md:103-125`

---

## 4. Crash Recovery Journal & Worker Thread
Unlike traditional interval-based auto-save which can lose minutes of edits following an abrupt termination, FilmCraft runs a dedicated crash-recovery journaling system in `crates/engine/src/autosave.rs` [`crates/engine/src/autosave.rs:1-18`].

### Implementation & Threading Model
- **Non-blocking Dispatch:** The UI and command execution threads hand off an immutable `Arc<Project>` snapshot (already maintained for the undo stack) to a background worker via an mpsc channel [`crates/engine/src/autosave.rs:14-17`]().
- **Debouncing:** Edits are debounced (`recovery_interval_seconds`, default 5s), preventing disk saturation during rapid typing or trimming [`crates/engine/src/autosave.rs:48-58`].
- **OS File Locking:** Upon launching, a session creates a lock file at `<data dir>/Recovery/<session>/lock` and acquires an exclusive OS-level file lock. If the process dies ungracefully (`kill -9`, kernel crash, power cut), the OS automatically releases the lock [`crates/engine/src/autosave.rs:8-13`]().

### Recovery Flow on Startup
When `Session` initializes, `recovery_candidates()` scans the recovery directory for directories where:
1. The OS lock file can be successfully locked (indicating the previous session is no longer alive) [`crates/engine/src/autosave.rs:10-13`, `crates/engine/src/autosave_tests.rs:80`]().
2. A valid `snapshot.fcproj` file exists.

The frontend prompts the user ("Recover unsaved changes?"). Accepting invokes `file.recover`, loading the snapshot into memory as a dirty project and staging it into the new session's own recovery journal [`crates/engine/src/autosave_tests.rs:85-101`](). A clean exit deletes the recovery session folder entirely [`crates/engine/src/autosave_tests.rs:102-108`]().

```mermaid
graph TD
    subcodeSession["Session::execute() / Edit"] -->|"Arc<Project> clone"| subcodeChannel["mpsc channel"]
    subcodeChannel --> subcodeWorker["autosave worker thread"]
    subcodeWorker -->|"debounced write"| subcodeSnap["<data dir>/Recovery/<session>/snapshot.fcproj"]
    subcodeWorker --> subcodeLock["OS lock file <session>/lock"]
    
    subcodeNextLaunch["Next Session Launch"] --> subcodeScan["Session::recovery_candidates()"]
    subcodeScan -->|"Acquire lock succeeds & snapshot exists"| subcodePrompt["UI Prompt: Recover Unsaved Changes"]
    subcodePrompt -->|"file.recover"| subcodeActive["Active Dirty Session"]
```
Sources: `crates/engine/src/autosave.rs:1-30`, `crates/engine/src/autosave_tests.rs:63-114`

---

# Page: Time Model

# Time Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/filmcraft-web/src/fs.rs](apps/filmcraft-web/src/fs.rs)
- [apps/filmcraft-web/src/lib.rs](apps/filmcraft-web/src/lib.rs)
- [apps/filmcraft-web/src/webcodecs.rs](apps/filmcraft-web/src/webcodecs.rs)
- [crates/aac/src/lib.rs](crates/aac/src/lib.rs)
- [crates/bitstream/src/lib.rs](crates/bitstream/src/lib.rs)
- [crates/cfb/src/lib.rs](crates/cfb/src/lib.rs)
- [crates/color/README.md](crates/color/README.md)
- [crates/color/src/lib.rs](crates/color/src/lib.rs)
- [crates/color/src/log.rs](crates/color/src/log.rs)
- [crates/color/src/lut.rs](crates/color/src/lut.rs)
- [crates/color/src/spaces.rs](crates/color/src/spaces.rs)
- [crates/color/src/transform.rs](crates/color/src/transform.rs)
- [crates/geom/src/lib.rs](crates/geom/src/lib.rs)
- [crates/time/src/lib.rs](crates/time/src/lib.rs)

</details>



## Purpose and Scope

This page covers the foundational crates of FilmCraft: exact media time representation (`filmcraft-time`), 2D spatial geometry and affine transforms (`filmcraft-geom`), and color science/management (`filmcraft-color`). These crates operate at layer L0/L1, containing no workspace dependencies outside `std`, and provide the deterministic units and transformation pipelines used by the headless engine, rendering graph, and UI subsystems.

---

## 1. Time Foundation (`filmcraft-time`)

FilmCraft avoids floating-point accumulation drift during editing, frame calculation, and audio alignment by expressing all time points and durations as an integer number of `Tick`s [crates/time/src/lib.rs:1-6]().

### The Tick Base Unit

The base unit is defined by `TICKS_PER_SECOND`, set to `254,016,000,000` [crates/time/src/lib.rs:19-20](). This constant is the least common multiple (or a convenient super-multiple) that divides evenly into every broadcast frame rate (e.g., 23.976, 24, 25, 29.97, 30, 48, 50, 59.94, 60, 120) and every common audio sample rate (8 kHz to 192 kHz, including the 44.1 kHz family) [crates/time/src/lib.rs:3-6]().

The `Tick` struct wraps an `i64` representing a point or duration in time [crates/time/src/lib.rs:22-25](). It implements arithmetic operations (`Add`, `Sub`, `Neg`, `AddAssign`, `SubAssign`) and conversion helpers [crates/time/src/lib.rs:32-101]():
- `Tick::from_seconds_f64(s)`: converts seconds to ticks via rounding [crates/time/src/lib.rs:32-34]().
- `Tick::from_units(units, per_second)`: exact conversion from integer sample/unit counts using 128-bit arithmetic [crates/time/src/lib.rs:38-41]().
- `Tick::from_rational(pts, num, den)`: container timestamp conversion [crates/time/src/lib.rs:46-50]().

```mermaid
graph TD
    A["SecondsOrPTS"] -->|"Tick::from_seconds_f64 / from_rational"| B["code::time::Tick"]
    B -->|"Tick::to_units_floor"| C["AudioSamplesOrFrames"]
    D["FrameRateRational"] -->|"FrameRate::as_f64"| E["code::time::FrameRate"]
```
*Sources: [crates/time/src/lib.rs:32-54]()*

### Time Ranges and Frame Rates

A half-open time range `[start, start + duration)` is represented by `TimeRange` [crates/time/src/lib.rs:103-108](). It provides bounds checking, overlap testing, and intersection operations [crates/time/src/lib.rs:110-134]().

`FrameRate` stores frame rates as exact rational fractions (`num / den`) [crates/time/src/lib.rs:136-141](). Common broadcast rates are predefined constants (e.g., `FrameRate::FPS_23_976`, `FrameRate::FPS_29_97`) and gathered in `FrameRate::COMMON` [crates/time/src/lib.rs:149-175]().

Sources: [crates/time/src/lib.rs:19-191]()

---

## 2. Geometry & Spatial Transform (`filmcraft-geom`)

The `filmcraft-geom` crate provides 2D vectors, bounding boxes, and affine transformations used for UI layouts, clip positioning, and the Premiere-compatible Motion effect [crates/geom/src/lib.rs:1-2]().

### Vectors, Rectangles, and Affine Matrices

- `Vec2`: 64-bit floating-point 2D vector providing length, linear interpolation (`lerp`), and basic operators [crates/geom/src/lib.rs:8-43]().
- `Rect`: axis-aligned rectangle with intersection, union, and aspect-preserving fitting (`fit`) [crates/geom/src/lib.rs:45-84]().
- `Affine`: 2D affine transform matrix `[a c e; b d f; 0 0 1]` representing scale, rotation, translation, and inversion [crates/geom/src/lib.rs:86-145]().

```mermaid
graph TD
    A["MotionEffectParameters"] -->|"Affine::motion"| B["code::geom::Affine"]
    B -->|"Affine::apply"| C["code::geom::Vec2"]
    B -->|"Affine::bounds"| D["code::geom::Rect"]
```
*Sources: [crates/geom/src/lib.rs:8-167]()*

### Motion Effect Math

The `Affine::motion` function constructs a composite transformation matching Premiere Pro's Motion effect: placing the anchor point at a specific sequence pixel position, scaling around the anchor, and rotating by degrees [crates/geom/src/lib.rs:160-166]().

Sources: [crates/geom/src/lib.rs:1-167]()

---

## 3. Color Science & Management (`filmcraft-color`)

The `filmcraft-color` crate handles Y'CbCr decoding matrices, transfer functions, camera log curves, working space gamuts, input/output transforms, tone mapping, and LUT parsing [crates/color/src/lib.rs:1-6, crates/color/README.md:1-14]().

### Stream Metadata and Y'CbCr Conversions

Decoded frames carry `ColorInfo`, which bundles matrix coefficients (`Matrix`), transfer characteristics (`Transfer`), primary definitions (`Primaries`), and video range (`Range`) [crates/color/src/lib.rs:99-106](). Conversion between normalised Y'CbCr and non-linear R'G'B' is implemented via configurable luma coefficients (`Matrix::kr_kb`) [crates/color/src/lib.rs:34-42, 141-158]().

### Transform Pipeline

The color pipeline operates in linear-light, premultiplied RGBA `f32` in the sequence working space (Rec. 709 primaries by default, or Rec. 2020 for wide-gamut/HDR) [crates/color/src/lib.rs:5-6, crates/color/README.md:15-22]().

```mermaid
graph TD
    A["EncodedSignal"] -->|"code::color::InputTransform"| B["code::color::DecodeTable"]
    B -->|"GamutMatrix"| C["LinearWorkingSpace"]
    C -->|"code::color::ToneMap"| D["Bt2390EETF"]
    D -->|"code::color::OutputTransform"| E["DisplayOrExport"]
```
*Sources: [crates/color/src/lib.rs:5-6](), [crates/color/src/transform.rs:1-125]()*

1. **Input Transform**: Decodes signal via per-channel curves (`DecodeTable`), applies OOTF for HLG, converts gamuts via $3 \times 3$ matrices, and applies ITU-R BT.2390 tone mapping when HDR/log material enters an SDR working space [crates/color/src/transform.rs:1-11]().
2. **Tone Mapping**: Uses the ITU-R BT.2390 Extended Electro-Optical Transfer Function (EETF) operating on `max(R, G, B)` in the PQ domain to preserve hue and saturation [crates/color/src/transform.rs:19-24, 108-125]().
3. **LUT Parsing & Interpolation**: Parses `.cube` (1D, 3D, and shaper+3D) and Autodesk `.3dl` files [crates/color/src/lut.rs:1-15](). 3D lookups use tetrahedral interpolation to ensure continuity across cell boundaries [crates/color/src/lut.rs:14-15, 104-133]().

Sources: [crates/color/src/lib.rs:1-194](), [crates/color/README.md:1-99](), [crates/color/src/transform.rs:1-151](), [crates/color/src/lut.rs:1-154]()

---

# Page: Keyboard Shortcuts & Presets

# Keyboard Shortcuts & Presets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/clip_ops.rs](crates/engine/src/clip_ops.rs)
- [crates/engine/src/clip_ops_tests.rs](crates/engine/src/clip_ops_tests.rs)
- [crates/engine/src/keyboard.rs](crates/engine/src/keyboard.rs)
- [crates/engine/src/keyboard_tests.rs](crates/engine/src/keyboard_tests.rs)
- [crates/engine/src/project_tools.rs](crates/engine/src/project_tools.rs)
- [crates/engine/src/shortcut_presets.rs](crates/engine/src/shortcut_presets.rs)
- [crates/engine/src/shortcuts.rs](crates/engine/src/shortcuts.rs)
- [crates/engine/src/shortcuts_tests.rs](crates/engine/src/shortcuts_tests.rs)
- [crates/ui-egui/src/panels/keyboard.rs](crates/ui-egui/src/panels/keyboard.rs)
- [crates/ui-egui/src/panels/media_browser.rs](crates/ui-egui/src/panels/media_browser.rs)
- [crates/ui-egui/src/panels/menu_dialogs.rs](crates/ui-egui/src/panels/menu_dialogs.rs)
- [crates/ui-egui/tests/keyboard_ui.rs](crates/ui-egui/tests/keyboard_ui.rs)
- [crates/ui-egui/tests/menus_ui.rs](crates/ui-egui/tests/menus_ui.rs)
- [docs/keyboard.md](docs/keyboard.md)

</details>



## Purpose and Scope
This page documents the keyboard shortcut resolution subsystem, built-in keyboard presets, Premiere Pro parity mappings (`docs/keyboard.md`), and clip operations / tool dispatch (`clip_ops`, `project_tools`). FilmCraft manages keyboard shortcuts as first-class serializable data, supporting application-wide bindings, panel-scoped overrides, conflict detection, and multiple industry-standard presets (Premiere Pro, Final Cut Pro, Avid Media Composer, and FilmCraft Default).

Sources: `crates/engine/src/shortcuts.rs:1-26]`, `docs/keyboard.md:1-16`

---

## Canonical Notation & Key Data Structures
Shortcuts are represented using a platform-neutral canonical representation. Key bindings are parsed into a [`Chord`] struct comprising [`Mods`] (modifiers: `cmd`, `ctrl`, `alt`, `shift`) and a canonical key string chosen from [`KEYS`] [crates/engine/src/shortcuts.rs:70-208]().

- **`Mods`**: Tracks modifier flags (`cmd` for ⌘ Command on macOS or Ctrl on Windows/Linux; `ctrl` for Control; `alt` for Option/Alt; `shift` for Shift) [crates/engine/src/shortcuts.rs:178-200]().
- **`Chord`**: Normalizes cross-platform text variations (e.g., `"Return"` vs `"Enter"`, `"Forward Delete"` vs `"Delete"`) into canonical strings [crates/engine/src/shortcuts_tests.rs:27-43]().
- **`Platform`**: Supports `Mac`, `Windows`, and `Linux` environments, adjusting modifier presentation automatically [crates/engine/src/shortcuts.rs:147-176]().

```mermaid
title "Natural Language Space to Code Entity Space: Chord Parsing & Normalization"
graph TD
    UserKey[""User Input String (e.g., ⌥⇧⌘K)""] --> ChordParse[""Chord::parse(tok)""]
    ChordParse --> ModsStruct[""Mods { cmd: true, alt: true, shift: true }""]
    ChordParse --> CanonKey[""KEYS lookup / canon_key()""]
    ModsStruct --> CanonChord[""Chord::canonical() -> Cmd+Alt+Shift+K""]
    CanonKey --> CanonChord
    CanonChord --> PlatformDisplay[""Chord::display(Platform::Mac) -> ⌥⇧⌘K""]
```
Sources: `crates/engine/src/shortcuts.rs:70-200]`, `crates/engine/src/shortcuts_tests.rs:27-43]`

---

## Shortcut Resolution & Scoped Overrides
Bindings can be defined globally (`APPLICATION`) or restricted to a specific UI panel (e.g., `"Timeline"`, `"Project"`, `"History"`). Panel-specific shortcuts take precedence over application-wide shortcuts when that panel holds input focus [crates/engine/src/shortcuts.rs:37-57]().

The shortcut engine provides mechanisms to:
- Resolve a chord given an optional focused panel [crates/engine/src/shortcuts_tests.rs:114-125]().
- Detect conflicts across presets or custom assignments via `Shortcuts::conflicts` [crates/engine/src/shortcuts_tests.rs:89-94]().
- Automatically reassign conflicting bindings or report them [crates/engine/src/shortcuts_tests.rs:75-88]().
- Persist customized maps in `<data dir>/Keyboard Shortcuts/active.json` [crates/engine/src/shortcuts.rs:21-23]().

```mermaid
title "Shortcut Resolution Flow"
graph TD
    InputEvent[""Key Chord Event & Focused Panel""] --> CheckPanel[""Check Panel-Specific Bindings""]
    CheckPanel -->|Found Match| ReturnBinding[""Return Panel Binding""]
    CheckPanel -->|No Match| CheckApp[""Check Application-Wide Bindings""]
    CheckApp -->|Found Match| ReturnAppBinding[""Return Application Binding""]
    CheckApp -->|No Match| Unbound[""Unbound / Fallthrough""]
```
Sources: `crates/engine/src/shortcuts.rs:37-57]`, `crates/engine/src/shortcuts_tests.rs:75-125]`

---

## Built-in Presets & Premiere Pro Parity
FilmCraft provides four built-in preset collections defined in `crates/engine/src/shortcut_presets.rs`:
1. **FilmCraft Default**: Standard application defaults supplemented by an audit of unassigned Premiere commands [crates/engine/src/shortcuts.rs:19-21]().
2. **Premiere Pro Compatible**: Full mapping of Adobe Premiere Pro's default keyboard layout (`PREMIERE` and `PREMIERE_PANEL`) [crates/engine/src/shortcut_presets.rs:23-24]().
3. **Final Cut Pro Compatible**: Mappings tailored for FCP workflows [crates/engine/src/shortcuts.rs:19-22]().
4. **Avid Media Composer Compatible**: Mappings tailored for Avid workflows [crates/engine/src/shortcuts.rs:19-22]().

As documented in `docs/keyboard.md`, numerous keyboard-only commands (such as `timeline.selectClipAtPlayhead`, frame zooming, and track height adjustments) bridge gap parity with professional editing suites [docs/keyboard.md:17-45]().

Sources: `crates/engine/src/shortcut_presets.rs:1-167]`, `docs/keyboard.md:1-65]`, `crates/engine/src/keyboard_tests.rs:39-64]`

---

## Clip Operations & Tool Dispatch
Edit, clip, and file menu operations are defined in `crates/engine/src/clip_ops.rs` and `crates/engine/src/project_tools.rs`. These modules register command specifications (`CommandSpec`) with associated enablement predicates, execution handlers, and undo journaling [crates/engine/src/clip_ops.rs:1-40](), [crates/engine/src/project_tools.rs:1-48]().

| Command ID | Menu Path | Default Shortcut | Description |
|---|---|---|---|
| `file.newSequenceFromClip` | File ▸ New | None | Creates a new sequence matching clip properties [crates/engine/src/clip_ops.rs:61-61]|
| `file.newBinFromSelection` | File ▸ New | `Shift+B` | Creates a bin containing selected project items [crates/engine/src/clip_ops.rs:62-70]|
| `edit.pasteAttributes` | Edit | `Cmd+Alt+V` | Pastes selected attributes (motion, opacity, effects) [crates/engine/src/clip_ops.rs:84-91]|
| `clip.makeSubclip` | Clip | `Cmd+U` | Creates a subclip from source clip in-points/out-points [crates/engine/src/clip_ops.rs:123-130]|
| `clip.audioChannels` | Clip ▸ Modify | `Shift+G` | Configures audio channel mappings [crates/engine/src/clip_ops.rs:141-148]|

```mermaid
title "Natural Language Space to Code Entity Space: Command Dispatch & Execution"
graph TD
    UserAction[""User Menu Click or Shortcut Press""] --> Dispatcher{""Source / Context""}
    Dispatcher -->|Engine Command| EngineExecute[""Session::execute(id, params)""]
    Dispatcher -->|UI Command| UiInvoke[""menus::invoke(app, ctx, id, params)""]
    EngineExecute --> ClipOpsHandler[""clip_ops.rs / project_tools.rs handlers""]
    UiInvoke --> UiHandlers[""panels::keyboard.rs / UiState modifiers""]
    ClipOpsHandler --> UndoJournal[""Session History / Undo Stack""]
```
Sources: `crates/engine/src/clip_ops.rs:1-100]`, `crates/engine/src/project_tools.rs:1-48]`, `docs/keyboard.md:1-12]`

---

# Page: Editing Subsystem

# Editing Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/edit/src/lib.rs](crates/edit/src/lib.rs)
- [crates/edit/src/tests.rs](crates/edit/src/tests.rs)
- [crates/engine/src/linked_speed_tests.rs](crates/engine/src/linked_speed_tests.rs)
- [crates/engine/src/ripple_delete_tests.rs](crates/engine/src/ripple_delete_tests.rs)
- [crates/engine/src/split_edit_ripple_trim_tests.rs](crates/engine/src/split_edit_ripple_trim_tests.rs)
- [crates/engine/src/trim.rs](crates/engine/src/trim.rs)
- [crates/project/src/essential.rs](crates/project/src/essential.rs)

</details>



## Purpose and Scope

The Editing Subsystem provides the core timeline manipulation engine for FilmCraft, implementing professional, Premiere Pro-style non-linear editing (NLE) semantics [crates/edit/src/lib.rs:7-15](). It handles deterministic edit algebra (inserts, overwrites, lifts, extracts, and ripple deletes), precision trimming (regular, ripple, roll, slip, slide), multi-track sync locks, linked selections, multicam synchronization, clip time remapping, and caption/transcript workflows. 

As a PARENT page, this document outlines the high-level architecture of the editing subsystem and its interactions with the engine. For exhaustive implementation details, refer to the respective child pages:
- [Edit Algebra](#3.1)
- [Trimming & Dynamic Trim](#3.2)
- [Sequences, Multicam & Clip Tools](#3.3)
- [Graphics, Text & Captions](#3.4)

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Edit Algebra Operations"] --> B["Dynamic Trimming & JKL Shuttle"]
        C["Multicam & Sequence Tools"] --> D["Captions & Transcripts"]
    end
    subgraph "Code Entity Space"
        E["crates/edit/src/lib.rs"] --> F["crates/engine/src/trim.rs"]
        G["crates/edit/src/multicam.rs"] --> H["crates/edit/src/captions.rs"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
Sources: `crates/edit/src/lib.rs:1-24`, `crates/engine/src/trim.rs:1-38`

---

## 3.1 Edit Algebra

The edit algebra subsystem guarantees that track items never overlap and that edit actions are fully validated before application [crates/edit/src/lib.rs:3-5](). Functions operate on a copy-on-write clone of the active `Sequence`, returning an `EditError` if constraints (such as sync-lock violations or insufficient media handles) are breached [crates/edit/src/lib.rs:3-48]().

Key operations include **Overwrite** (replacing underlying track material), **Insert** (pushing downstream clips on targeted and sync-locked tracks), **Lift** (leaving a gap), **Extract** (closing a gap via ripple), and **Ripple Delete** (removing items and shifting subsequent items) [crates/edit/src/lib.rs:7-12](). Complex multi-track operations manage sync locks and split edits (J/N cuts) seamlessly [crates/edit/src/tests.rs:92-106, crates/engine/src/split_edit_ripple_trim_tests.rs:1-32].

For detailed mechanics on overwrite, insert, lift, extract, ripple delete, razor cuts, track transitions, sync locks, and linked selections, see [Edit Algebra](#3.1).

```mermaid
graph TD
    Session["Session::execute"] --> Command["CommandRegistry"]
    Command --> EditAlg["crates/edit/src/lib.rs"]
    EditAlg -->|Validates| Track["Track & TrackItem"]
    EditAlg -->|Checks Sync| SyncLock["Sync Locks & Links"]
    EditAlg -->|Mutates| Sequence["Sequence Document Model"]
```
Sources: `crates/edit/src/lib.rs:3-16`, `crates/edit/src/tests.rs:91-106`

Sources: `crates/edit/src/lib.rs:1-48`, `crates/edit/src/tests.rs:79-106`

---

## 3.2 Trimming & Dynamic Trim

Trimming modifies existing edit points without rebuilding the timeline structure. An edit point consists of a clip edge combined with a `TrimKind` (`Trim`, `Ripple`, or `Roll`) [crates/engine/src/trim.rs:1-38](). 

The subsystem supports a **Trim Monitor** displaying outgoing and incoming frame counters (`TrimShift`), as well as **Dynamic Trimming** driven by J/K/L shuttle controls where playback loops around the edit point and commits changes as a single undo transaction [crates/engine/src/trim.rs:9-17, 52-65]. 

For comprehensive coverage of trim modes, trim monitors, J/K/L shuttle playheads, extend-to-playhead actions, and split edits, see [Trimming & Dynamic Trim](#3.2).

Sources: `crates/engine/src/trim.rs:1-65`

---

## 3.3 Sequences, Multicam & Clip Tools

Sequence and clip tools manage container structures, track configurations, multicam synchronization, and speed/duration mapping. Tracks maintain properties such as targeting state, track height, muting, soloing, and sync locks [crates/engine/src/trim.rs:122-125]. Multicam workflows coordinate multi-angle source sequences, synchronizing clips by timecode, audio waveforms, or marker points. 

Clip tools handle rate stretching, frame holds, speed curves, and nested sequence expansions. For details on track parameters, multicam synchronization sources, and advanced clip operations, see [Sequences, Multicam & Clip Tools](#3.3).

Sources: `crates/edit/src/multicam.rs:1-25`, `crates/engine/src/linked_speed_tests.rs:1-47`

---

## 3.4 Graphics, Text & Captions

The graphics and captions pipeline handles title overlays, shape generators, text layout/shaping, and closed caption generation/parsing. Graphic clips utilize vector and raster template parameters stored directly within track items [crates/edit/src/lib.rs:37-64]. 

Caption subsystems support standard exchange formats such as TTML, STL, and MCC, bridging raw transcription data with timeline subtitle tracks [crates/edit/src/captions.rs:1-30, crates/edit/src/transcript.rs:1-20]. For full implementation references regarding text layout engines, template formatting, and caption parsing rules, see [Graphics, Text & Captions](#3.4).

Sources: `crates/edit/src/captions.rs:1-25`, `crates/edit/src/transcript.rs:1-15`

---

# Page: Edit Algebra

# Edit Algebra

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/edit/src/lib.rs](crates/edit/src/lib.rs)
- [crates/edit/src/tests.rs](crates/edit/src/tests.rs)
- [crates/edit/src/through.rs](crates/edit/src/through.rs)
- [crates/engine/src/linked_speed_tests.rs](crates/engine/src/linked_speed_tests.rs)
- [crates/engine/src/ripple_delete_tests.rs](crates/engine/src/ripple_delete_tests.rs)
- [crates/engine/src/sequence_tools_tests.rs](crates/engine/src/sequence_tools_tests.rs)
- [crates/engine/src/split_edit_ripple_trim_tests.rs](crates/engine/src/split_edit_ripple_trim_tests.rs)
- [crates/engine/src/trim.rs](crates/engine/src/trim.rs)
- [crates/project/src/essential.rs](crates/project/src/essential.rs)

</details>



## Purpose and Scope
This page documents the implementation of the timeline edit algebra within `filmcraft-edit` and its command dispatch layers in `filmcraft-engine`. The edit subsystem implements Premiere Pro-style non-linear editing semantics where every edit function accepts a mutable reference to a `Sequence` (supplied via copy-on-write project clones) and either executes the entire operation atomically or returns an `EditError`, leaving the sequence unmodified. Track items are guaranteed not to overlap across operations.

Sources: `crates/edit/src/lib.rs:1-17`

---

## Edit Context and Error Handling
The execution of timeline edits requires metadata tracking, source media boundaries, and identifier generation. These are encapsulated in `EditCtx`.

### `EditCtx` and `EditError`
`EditCtx` supplies fresh IDs (`alloc`), media duration checks, media start bounds, and minimum frame durations. `EditError` models failures such as missing items or tracks, locked tracks, sync-lock conflicts, insufficient media handles, and clips shorter than a single frame.

```rust
pub struct EditCtx<'a> {
    pub next_id: &'a mut u64,
    pub media_duration: &'a dyn Fn(ItemId) -> Option<Tick>,
    pub media_start: &'a dyn Fn(ItemId) -> Tick,
    pub min_duration: Tick,
}
```

Sources: `crates/edit/src/lib.rs:30-71`

---

## Track-Level Primitives
All high-level edits are built upon foundational track-level mutation primitives located in `crates/edit/src/lib.rs`.

*   `split_track_at`: Splits the item containing tick `t` into two adjacent items, updating source time offsets, reverse playback states, link groups via a `links` map, and adjusting associated transition references.
*   `clear_track_range`: Removes all material within a given `TimeRange` by splitting track items at range boundaries and retaining items outside the range.
*   `shift_track_from`: Shifts all track items and transition offsets starting at or after tick `at` by `delta`.
*   `insert_track_gap`: Opens a blank gap of duration `dur` at tick `at` by splitting any spanning item and shifting subsequent items.

Sources: `crates/edit/src/lib.rs:89-169`

---

## High-Level Edit Operations
The edit algebra defines standard NLE operations with strict multi-track synchronization rules.

### Overwrite, Insert, Lift, and Extract
*   **Overwrite**: Replaces underlying track items on the target track without shifting subsequent material. If an incoming clip overlaps an existing item, the existing item is split or truncated.
*   **Insert**: Pushes existing material to the right on target tracks as well as any sync-locked, unlocked tracks. Spanning clips are split at the insert point.
*   **Lift**: Removes material within a time range, leaving an empty gap in its place.
*   **Extract**: Removes material within a time range and closes the gap via a ripple shift on targeted and sync-locked tracks.

### Ripple Delete and Sync Locks
`ripple_delete_items` removes specified clips and closes their time spans across tracks. If any sync-locked track contains material within the deletion gap that would lose synchronization (and cannot be cleanly closed or lacks matching boundaries), the operation aborts and returns `EditError::SyncLockConflict`.

Sources: `crates/edit/src/lib.rs:8-12`, `crates/edit/src/tests.rs:137-149`

### Razor and Through Edits
The razor operation splits clips at a playhead or explicit time tick using `split_track_at`. Adjacent items that originate from the same source clip and maintain continuous media time form a **through edit**. `is_through_edit` detects these boundaries, and `join_through_edits` heals them.

Sources: `crates/edit/src/through.rs:19-32`, `crates/edit/src/through.rs:61-98`

---

## Trimming and Dynamic Trim
Trim operations manipulate edit points (incoming or outgoing edges) across three primary modes (`TrimKind`):
1.  **Regular Trim**: Moves an edit point independently, creating or consuming gaps.
2.  **Ripple Trim**: Moves an edit point and shifts all subsequent material to absorb or expand the time difference.
3.  **Roll Trim**: Moves the shared boundary between two adjacent clips on the same track without altering total sequence duration.

```mermaid
title "Edit Algebra Primitives Architecture"
graph TD
    A["Session::execute"] --> B["filmcraft_edit::overwrite"]
    A --> C["filmcraft_edit::insert"]
    A --> D["filmcraft_edit::ripple_delete_items"]
    
    B --> E["split_track_at"]
    C --> E
    C --> F["shift_track_from"]
    
    E --> G["Track"]
    F --> G
    D --> H["EditError::SyncLockConflict"]
```
Sources: `crates/edit/src/lib.rs:89-169`, `crates/engine/src/trim.rs:29-48`

### Trim Monitor & Dynamic Trimming
The **Trim Monitor** tracks edge shifts via `TrimShift` (`out_shift` and `in_shift`). **Dynamic trimming** (`TrimPlayback`) allows shuttle-based real-time trimming using J/K/L commands where playback rate updates live and committing with K records a single undo step in the engine history.

```mermaid
title "Trim State and Dispatch Flow"
graph TD
    T["trim.selectEditPoint"] --> EP["EditPoint"]
    EP --> RK["TrimKind::Ripple / Roll / Trim"]
    RK --> TM["TrimShift Monitor"]
    TM --> RS["Session State update"]
    
    RS --> DT["Dynamic Trim Playback (J/K/L)"]
    DT --> UC["Engine Undo History Commit"]
```
Sources: `crates/engine/src/trim.rs:29-108`, `crates/engine/src/trim.rs:163-164`

---

# Page: Trimming & Dynamic Trim

# Trimming & Dynamic Trim

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/edit/src/lib.rs](crates/edit/src/lib.rs)
- [crates/edit/src/tests.rs](crates/edit/src/tests.rs)
- [crates/engine/src/linked_speed_tests.rs](crates/engine/src/linked_speed_tests.rs)
- [crates/engine/src/ripple_delete_tests.rs](crates/engine/src/ripple_delete_tests.rs)
- [crates/engine/src/split_edit_ripple_trim_tests.rs](crates/engine/src/split_edit_ripple_trim_tests.rs)
- [crates/engine/src/trim.rs](crates/engine/src/trim.rs)
- [crates/project/src/essential.rs](crates/project/src/essential.rs)

</details>



## Purpose and Scope
This page documents the Trimming and Dynamic Trim subsystem within the FilmCraft engine (`filmcraft_engine` and `filmcraft_edit`). It covers timeline edit point selection, trim types (Regular, Ripple, Roll), the Trim Monitor data structures, clock-driven J/K/L dynamic trimming, and split edits (J and L cuts) under linked selection rules.

Sources: `crates/edit/src/lib.rs:1-84()`, `crates/engine/src/trim.rs:1-65()`

---

## 1. Trim Modes & Edit Algebra
FilmCraft supports three primary trim kinds defined in `TrimKind` (`[crates/engine/src/trim.rs:29-38]()`) and track-level primitives in `filmcraft_edit` (`[crates/edit/src/lib.rs:86-169]()`):

- **Regular Trim (`TrimKind::Trim`)**: Moves a single clip edge independently, leaving a gap or covering an existing gap on the track.
- **Ripple Trim (`TrimKind::Ripple`)**: Moves a clip edge while automatically shifting all subsequent items on the track (and sync-locked tracks) to close or open the time difference.
- **Roll Trim (`TrimKind::Roll`)**: Simultaneously moves the Out edge of an outgoing clip and the In edge of an incoming clip, preserving overall sequence duration.

Track operations handle cuts and splits via `split_track_at` (`[crates/edit/src/lib.rs:92-129]()`), shifting via `shift_track_from` (`[crates/edit/src/lib.rs:151-163]()`), and validation against media handles (`EditError::NoHandles`) and minimum clip durations (`EditError::TooShort`).

### Diagram: Trim Architecture and Code Mapping
```mermaid
graph TD
    NL1 ["Regular Trim"] --> Code1 ["TrimKind::Trim"]
    NL2 ["Ripple Trim"] --> Code2 ["TrimKind::Ripple"]
    NL3 ["Roll Trim"] --> Code3 ["TrimKind::Roll"]
    NL4 ["Edit Point Selection"] --> Code4 ["trim::select / EditPoint"]
    NL5 ["Track Splitting"] --> Code5 ["edit::split_track_at"]
    
    Code1 --> Engine ["crates/engine/src/trim.rs"]
    Code2 --> Engine
    Code3 --> Engine
    Code4 --> Engine
    Code5 --> EditCrate ["crates/edit/src/lib.rs"]
```
Sources: `crates/edit/src/lib.rs:86-169()`, `crates/engine/src/trim.rs:29-48()`

---

## 2. Trim Monitor & Edit Points
The trim monitor state is managed through `EditPoint` and `TrimShift` (`[crates/engine/src/trim.rs:52-65]()`). When edit points are selected via `trim.select` (`[crates/engine/src/trim.rs:91-109]()`) or `trim.selectNearest` (`[crates/engine/src/trim.rs:113-160]()`), the engine tracks outgoing clip end frames and incoming clip start frames.

- **`EditPoint`**: Specifies the target `clip`, whether the edge is an Out point (`out: bool`), and the active `kind` (`TrimKind`).
- **`TrimShift`**: Measures `out_shift` and `in_shift` Ticks representing cumulative movement since the edit point was selected.
- **`roll_pair`**: Resolves adjacent left and right clip IDs for roll operations (`[crates/engine/src/trim.rs:74-84]()`).

### Diagram: Trim Monitor Data Flow
```mermaid
graph TD
    UI ["egui UI Panel"] -->|"trim.select"| Cmd ["Session::execute"]
    Cmd --> Handler ["trim::select()"]
    Handler --> State ["Session.state.edit_points"]
    State --> RollCheck ["trim::roll_pair()"]
    RollCheck --> MonitorInfo ["TrimShift & Out/In Frames"]
    MonitorInfo --> UI
```
Sources: `crates/engine/src/trim.rs:52-109()`, `crates/engine/src/trim.rs:74-84()`

---

## 3. Dynamic Trimming & J/K/L Shuttle
Dynamic trimming allows editors to preview and perform trims in real time using keyboard shuttling (`[crates/engine/src/trim.rs:11-17]()`). 

- **J/K/L Shuttle**: 
  - `L` increases forward shuttle speed (doubling up to 8×, or slow speed with Shift).
  - `J` increases backward shuttle speed.
  - `K` stops playback and commits the dynamic trim as a **single undo step**.
- **Clock-driven Evaluation**: Driven by an external clock source, ensuring deterministic behavior in automated environments and unit tests.

Sources: `crates/engine/src/trim.rs:11-17()`

---

## 4. Split Edits (J & L Cuts)
Split edits occur when audio and video edit points are offset (e.g., audio starts earlier in a J cut, or audio trails into the next picture in an L cut). 

- **Linked Selection Independence**: Toggling `sequence.linkedSelection` off (`[crates/engine/src/split_edit_ripple_trim_tests.rs:27-29]()`) permits trimming individual audio or video edges without moving their linked partners.
- **Ripple Deletes with Split Edits**: When performing `edit.rippleDelete` on clips with split edits, the engine computes independent time ranges for video and audio tracks, ensuring subsequent material remains in sync or throws an `EditError::SyncLockConflict` if room is constrained (`[crates/engine/src/ripple_delete_tests.rs:34-87]()`).

### Diagram: Split Edit Execution Flow
```mermaid
graph TD
    Client ["Automation / UI Client"] -->|"sequence.linkedSelection(false)"| Disconnect ["Disable Link Coupling"]
    Disconnect --> TrimEdge ["timeline.trim (Audio In/Out Edge)"]
    TrimEdge --> Reconnect ["sequence.linkedSelection(true)"]
    Reconnect --> RippleDel ["edit.rippleDelete / timeline.trim"]
    RippleDel --> CheckSync ["Sequence::check() & Sync Validation"]
```
Sources: `crates/engine/src/split_edit_ripple_trim_tests.rs:16-32()`, `crates/engine/src/ripple_delete_tests.rs:34-87()`

---

# Page: Sequences, Multicam & Clip Tools

# Sequences, Multicam & Clip Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/clip_ops.rs](crates/engine/src/clip_ops.rs)
- [crates/engine/src/clip_ops_tests.rs](crates/engine/src/clip_ops_tests.rs)
- [crates/engine/src/multicam.rs](crates/engine/src/multicam.rs)
- [crates/engine/src/multicam_tests.rs](crates/engine/src/multicam_tests.rs)
- [crates/engine/src/project_tools.rs](crates/engine/src/project_tools.rs)
- [crates/engine/src/sequence_extras.rs](crates/engine/src/sequence_extras.rs)
- [crates/engine/src/sequence_tools.rs](crates/engine/src/sequence_tools.rs)
- [crates/engine/src/shortcuts_tests.rs](crates/engine/src/shortcuts_tests.rs)
- [crates/engine/src/track_params_tests.rs](crates/engine/src/track_params_tests.rs)
- [crates/ui-egui/src/panels/media_browser.rs](crates/ui-egui/src/panels/media_browser.rs)
- [crates/ui-egui/src/panels/menu_dialogs.rs](crates/ui-egui/src/panels/menu_dialogs.rs)
- [crates/ui-egui/src/panels/multicam.rs](crates/ui-egui/src/panels/multicam.rs)
- [crates/ui-egui/tests/menus_ui.rs](crates/ui-egui/tests/menus_ui.rs)
- [crates/ui-egui/tests/multicam_ui.rs](crates/ui-egui/tests/multicam_ui.rs)

</details>



This page details the implementation of sequence tools, track parameter targeting, multi-camera source sequences and synchronization, clip operations, and time modification commands within the Filmcraft engine (`crates/engine`). These features implement Premiere Pro-style editing workflows through structured command specifications, strict parameter validation, and undo/redo journaling.

---

## 1. Sequence Tools & Navigation

The sequence subsystem provides timeline structural navigation, gap management, through edit detection, and sequence simplification (`crates/engine/src/sequence_tools.rs`, `crates/engine/src/sequence_extras.rs`). Sequence tools operate on active sequences (`Session::active_sequence`) and manipulate track structures through edit algebra rules.

Key capabilities include:
- **Gap Navigation**: Commands like `sequence.goToNextGap`, `sequence.goToPrevGap`, `sequence.goToNextGapInTrack`, and `sequence.goToPrevGapInTrack` traverse timeline gaps across all tracks or a targeted track [crates/engine/src/sequence_tools.rs:78-89]().
- **Through Edits**: Detection and joining of split points where contiguous media was artificially severed via `sequence.throughEdits` (query) and `sequence.joinThroughEdits` [crates/engine/src/sequence_tools.rs:106-115]().
- **Simplify Sequence**: Generates a copy of the sequence (`sequence.simplify`) with options to remove disabled clips, remove empty tracks, close gaps, consolidate video clips down to the lowest free track, and strip standard effects or text layers [crates/engine/src/sequence_extras.rs:64-71]().
- **Track Deletion**: `sequence.deleteTracks` safely purges empty or specified tracks from the active sequence [crates/engine/src/sequence_tools.rs:121-129]().

```mermaid
graph TD
    subgraph "Sequence Tool Dispatch"
      Session["Session::execute"] -->|Cmd ID| CmdRegistry["CommandSpec Lookup"]
      CmdRegistry -->|sequence.goToNextGap| GapFn["go_to_gap"]
      CmdRegistry -->|sequence.joinThroughEdits| ThroughFn["join_through_edits"]
      CmdRegistry -->|sequence.simplify| SimplifyFn["simplify"]
    end

    subgraph "Active Sequence Data Structure"
      GapFn --> ActiveSeq["Sequence Document Model"]
      ThroughFn --> ActiveSeq
      SimplifyFn --> ActiveSeq
    end

    ActiveSeq --> VideoTracks["Sequence::video_tracks"]
    ActiveSeq --> AudioTracks["Sequence::audio_tracks"]
```
*Sources: `crates/engine/src/sequence_tools.rs:78-129](), `crates/engine/src/sequence_extras.rs:64-71]()`

---

## 2. Track Parameter Targeting & Validation

Filmcraft enforces rigorous parameter validation when commands reference timeline tracks. Track arguments (such as `track` or `audioTrack`) accept either track IDs or string designators like `"V1"`, `"V2"`, or `"A1"` [crates/engine/src/track_params_tests.rs:1-3]().

Unlike legacy implementations that silently fell back to source-patched tracks when a requested track was missing, Filmcraft treats missing or malformed track identifiers as explicit parameter errors (`EngineError::BadParams`) [crates/engine/src/track_params_tests.rs:14-36]().

- **Explicit Resolution**: Passing an invalid name (e.g., `"A2"` on a single-audio sequence) immediately halts execution and returns a descriptive error string containing `"no track <name> in this sequence"` [crates/engine/src/track_params_tests.rs:28-36]().
- **Hostile Names**: Invalid strings (such as `""`, `"V"`, `"1"`, or extremely large index numbers) are caught by input parsing validators before mutating project state [crates/engine/src/track_params_tests.rs:38-41]().

```mermaid
graph TD
    subgraph "Track Resolution Pipeline"
      Exec["Session::execute('timeline.place')"] --> Parse["Parse JSON Params"]
      Parse --> ResolveTrack{"Track Exists in Sequence?"}
      ResolveTrack -->|No| Err["Return EngineError::BadParams('no track ...')"]
      ResolveTrack -->|Yes| Mutate["Apply Edit Operation to Track"]
    end
```
*Sources: `crates/engine/src/track_params_tests.rs:14-41]()`

---

## 3. Multicam Source Sequences & Synchronization

Multi-camera editing supports synchronizing disparate clips, merging audio/video sources, generating multi-camera source sequences (`clip.createMulticam`), and real-time angle switching (`crates/engine/src/multicam.rs`, `crates/ui-egui/src/panels/multicam.rs`).

### Synchronization Methods
Clips can be synchronized via `clip.synchronize` using five primary methods:
1. **In Points**: Aligns selection based on clip In points [crates/ui-egui/src/panels/multicam.rs:88]().
2. **Out Points**: Aligns selection based on clip Out points [crates/ui-egui/src/panels/multicam.rs:88]().
3. **Timecode**: Matches embedded source timecode (with optional `ignoreHours`) [crates/engine/src/multicam.rs:143]().
4. **Clip Marker**: Aligns using a designated marker identifier [crates/ui-egui/src/panels/multicam.rs:88]().
5. **Audio**: Waveform cross-correlation analysis to align audio tracks sample-accurately [crates/engine/src/multicam_tests.rs:137-144]().

### Multicam View State and Switching
The editor UI maintains a non-project state struct `MulticamView` (`ui.program.multicam`) governing the angle grid layout (auto, 2×2, 3×3, 4×4), pagination, top-down selection mode, and preview monitor visibility [crates/engine/src/multicam.rs:93-114](). 

Commands `multicam.selectCamera1` through `multicam.selectCamera9` (and `multicam.cutToCamera1`–`9`) map directly to keys `1`–`9` and `Ctrl+1`–`9` to switch active angles during live playback or static timeline positioning [crates/engine/src/multicam.rs:53-78]().

```mermaid
graph TD
    subgraph "Multicam & Synchronization Workflow"
      RawClips["Imported Media Clips"] --> SyncCmd["clip.synchronize / clip.createMulticam"]
      SyncCmd --> Alg["Audio / Timecode / Marker Correlation"]
      Alg --> GenSeq["Generate Multi-Camera Source Sequence"]
      GenSeq --> MulticamState["MulticamView & Angle Grid Layout"]
      MulticamState --> SwitchCmd["multicam.selectCameraN (Keys 1-9)"]
      SwitchCmd --> ProgramMonitor["Program Monitor Composited View"]
    end
```
*Sources: `crates/engine/src/multicam.rs:53-114](), `crates/ui-egui/src/panels/multicam.rs:36-82](), `crates/engine/src/multicam_tests.rs:137-144]()`

---

## 4. Clip Operations & Attributes

File, Edit, and Clip menu commands modify item attributes, labels, subclips, and audio channel configurations [crates/engine/src/clip_ops.rs:1-6]().

- **Labels & Select Label Group**: Clips and project items support 16 distinct color labels (e.g., `Label::Rose`, `Label::Teal`, `Label::Iris`) [crates/engine/src/clip_ops_tests.rs:45-48](). `edit.selectLabelGroup` selects all items or clips sharing the active item's label [crates/engine/src/clip_ops_tests.rs:111-123]().
- **Paste & Remove Attributes**: `edit.pasteAttributes` and `edit.removeAttributes` transfer or strip effect instances (motion, opacity, time remapping, volume, panner, custom effects) across selected clips with single-undo transaction grouping [crates/engine/src/clip_ops.rs:84-100]().
- **Subclips**: `clip.makeSubclip` and `clip.editSubclip` extract bounded sub-ranges from master media items, establishing independent source-in/source-out references [crates/engine/src/clip_ops.rs:123-139]().
- **Audio Channels & Video Options**: `clip.audioChannels` (`Shift+G`) modifies channel mapping formats (`mono`, `stereo`, `5.1`, `adaptive`) [crates/engine/src/clip_ops.rs:141-148](). Video options manage frame hold options, field processing, frame sampling/blending, and optical flow time interpolation [crates/engine/src/clip_ops_tests.rs:63-78]().

```mermaid
graph TD
    subgraph "Clip Operations Subsystem"
      ClipCmd["clip_ops commands"] -->|edit.pasteAttributes| AttrEngine["Transfer EffectInstances & Params"]
      ClipCmd -->|clip.makeSubclip| SubclipEngine["Create Subclip Reference Bounds"]
      ClipCmd -->|clip.audioChannels| AudioEngine["Reconfigure AudioChannelMap"]
      ClipCmd -->|edit.label.*| LabelEngine["Update Item/Clip Label Field"]
    end
```
*Sources: `crates/engine/src/clip_ops.rs:58-148](), `crates/engine/src/clip_ops_tests.rs:45-123]()`

---

## 5. Speed, Duration & Time Modifications

Time manipulation commands alter clip playback characteristics, supporting variable speed changes, frame remapping, and frame hold segments. Time modifications integrate directly with the timeline edit algebra to ripple downstream clips or adjust gap boundaries when clip durations expand or contract.

- **Time Remapping**: Managed via effect parameter channels (`timeRemapping`), enabling variable speed ramps and freezes.
- **Video Options Time Interpolation**: Commands govern how non-native framerates or speed changes interpolate intermediate frames, supporting *Frame Sampling*, *Frame Blending*, and *Optical Flow* (`clip.timeInterpolation.opticalFlow`) [crates/engine/src/clip_ops_tests.rs:59-73]().

```
Sources: 
- crates/engine/src/clip_ops.rs:1-151
- crates/engine/src/clip_ops_tests.rs:1-144
- crates/engine/src/track_params_tests.rs:1-108
- crates/engine/src/shortcuts_tests.rs:1-125
- crates/engine/src/sequence_tools.rs:1-133
- crates/engine/src/multicam.rs:1-151
- crates/ui-egui/tests/menus_ui.rs:1-163
- crates/engine/src/project_tools.rs:1-133
- crates/ui-egui/src/panels/media_browser.rs:1-155
- crates/engine/src/sequence_extras.rs:1-152
- crates/ui-egui/src/panels/multicam.rs:1-129
- crates/engine/src/multicam_tests.rs:1-163
```

---

# Page: Graphics, Text & Captions

# Graphics, Text & Captions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ATTRIBUTION.md](ATTRIBUTION.md)
- [NOTICE](NOTICE)
- [apps/filmcraft/src/native_menu.rs](apps/filmcraft/src/native_menu.rs)
- [crates/captions/Cargo.toml](crates/captions/Cargo.toml)
- [crates/captions/README.md](crates/captions/README.md)
- [crates/captions/src/lib.rs](crates/captions/src/lib.rs)
- [crates/captions/src/mcc.rs](crates/captions/src/mcc.rs)
- [crates/captions/src/stl.rs](crates/captions/src/stl.rs)
- [crates/captions/src/ttml.rs](crates/captions/src/ttml.rs)
- [crates/edit/src/captions.rs](crates/edit/src/captions.rs)
- [crates/edit/src/transcript.rs](crates/edit/src/transcript.rs)
- [crates/engine/src/captions.rs](crates/engine/src/captions.rs)
- [crates/engine/src/captions_tests.rs](crates/engine/src/captions_tests.rs)
- [crates/engine/src/demo.rs](crates/engine/src/demo.rs)
- [crates/engine/src/graphic_templates.rs](crates/engine/src/graphic_templates.rs)
- [crates/engine/src/graphics.rs](crates/engine/src/graphics.rs)
- [crates/engine/src/mixer_tests.rs](crates/engine/src/mixer_tests.rs)
- [crates/engine/src/presets.rs](crates/engine/src/presets.rs)
- [crates/project/src/graphic.rs](crates/project/src/graphic.rs)
- [crates/render/Cargo.toml](crates/render/Cargo.toml)
- [crates/render/src/graphic_clip.rs](crates/render/src/graphic_clip.rs)
- [crates/render/src/mixer_tests.rs](crates/render/src/mixer_tests.rs)
- [crates/render/src/tests.rs](crates/render/src/tests.rs)
- [crates/text/README.md](crates/text/README.md)
- [crates/text/src/fonts.rs](crates/text/src/fonts.rs)
- [crates/text/src/lib.rs](crates/text/src/lib.rs)
- [crates/text/src/render.rs](crates/text/src/render.rs)
- [crates/ui-egui/src/header.rs](crates/ui-egui/src/header.rs)
- [crates/ui-egui/src/theme.rs](crates/ui-egui/src/theme.rs)
- [docs/captions.md](docs/captions.md)
- [docs/graphics.md](docs/graphics.md)

</details>



## Purpose and Scope

This page documents FilmCraft's graphics, text layout, shaping, caption processing (TTML, STL, MCC), and transcription subsystems. These components bridge high-level user interface elements (Premiere-style essential graphics, title templates) down to low-level pure-Rust text shaping (`harfrust`) [crates/text/README.md:1-15](), vector path rasterization [crates/text/src/lib.rs:10-15](), and standardized caption persistence [crates/captions/src/ttml.rs:1-15]().

---

## 1. Graphic Clips & Templates Model

Graphic clips operate similarly to Premiere Pro's Essential Graphics. A graphic clip exists as an `ItemKind::Graphic` sequence item containing a transparent canvas and an unlimited duration [docs/graphics.md:9-12](). 

### Architecture and Data Flow

Layers within a graphic clip are stored as effect instances (`graphic_text` and `graphic_shape`) inside the clip's effect list in paint order [docs/graphics.md:13-17]() (index 0 being the back-most layer). Because they are integrated into the effect parameter registry, they support full keyframing, property animation, and saving within the project file without requiring schema migrations [docs/graphics.md:13-20]().

```mermaid
graph TD
    ProjectModel["Project Document Model\n(`Project`, `ItemKind::Graphic`)"] -->|Holds Effect List| GraphicClip["Graphic Clip Canvas\n(`docs/graphics.md`)"]
    GraphicClip -->|Evaluates Layers| LayerEval["Layer Evaluation\n(`filmcraft_project::graphic::eval_layer`)"]
    LayerEval -->|Produces| LayerSpec["`LayerSpec`"]
    LayerSpec -->|Text / Shape Parameters| TextEngine["Text Engine\n(`crates/text`)"]
    LayerSpec -->|Vector Shapes| Rasterizer["Anti-aliased Rasterizer\n(`crates/text/src/raster.rs`)"]
    Rasterizer -->|Cached Output| Compositor["Render Graph Compositor\n(`crates/render/src/graphic_clip.rs`)"]

    classDef default font-family:monospace;
```
*Diagram 1: Graphic clip data flow from project serialization to rasterized frames.*

**Sources:** `docs/graphics.md:8-20](), [crates/render/Cargo.toml:1-25]()`

---

## 2. Text Engine & Shaping Pipeline

The text engine (`filmcraft-text`, layer L1) provides font discovery, OpenType shaping, bidirectional text reordering (UAX #9), paragraph layout, and anti-aliased path rendering [crates/text/src/lib.rs:1-15](), [crates/text/README.md:1-15]().

### Submodules & Responsibilities

| Module | Role & Implementation Details |
|---|---|
| `fonts` | Manages bundled SIL OFL 1.1 fonts (Inter, JetBrains Mono, Noto Serif) [crates/text/src/fonts.rs:17-25](), scans system font directories (`DirectorySource`) [crates/text/src/fonts.rs:82-143](), and performs fallback mapping. |
| `layout` | Combines bidi resolution (UAX #9), shaping via `harfrust` (OpenType kerning and ligatures), line breaking (UAX #14), and hit-testing [crates/text/README.md:10](). |
| `raster` | Custom anti-aliased path rasterization engine using non-zero winding rules and active-edge lists [crates/text/README.md:12](). |
| `render` | Caches glyph outlines and sub-pixel positioned glyph masks [crates/text/README.md:13](). |
| `mask` | Generates Euclidean distance transform-based strokes (outer, center, inner) and Gaussian box blurs for shadows [crates/text/README.md:14](). |

```mermaid
graph TD
    TextString["Raw Unicode String"] -->|Bidi & Fallback| LayoutStage["Paragraph Layout\n(`crates/text/src/layout.rs`)"]
    LayoutStage -->|Shaping Engine| Harfrust["`harfrust` Shaping\n(Kerning & Ligatures)"]
    Harfrust -->|Glyph Positioning| RasterStage["Path Rasterizer\n(`crates/text/src/raster.rs`)"]
    RasterStage -->|Coverage Mask| MaskStage["Distance Transform & Blur\n(`crates/text/src/mask.rs`)"]
    MaskStage -->|Final Raster Output| RenderStage["Linear Light Compositor\n(`crates/render/src/graphic_clip.rs`)"]

    classDef default font-family:monospace;
```
*Diagram 2: Text engine processing pipeline from raw strings to composited graphical layers.*

**Sources:** `crates/text/src/lib.rs:1-30](), [crates/text/README.md:1-15]()`

---

## 3. Caption Formats & Transcription

The caption subsystem parses, converts, and serializes timed text tracks across multiple industry-standard interchange formats.

### Supported Formats

- **TTML / IMSC1 / DFXP:** Full W3C Timed Text Markup Language support, handling precise frame offsets (`123f`), styling profiles, regions, and inline `<i>`, `<b>`, `<u>` spans [crates/captions/src/ttml.rs:1-15]().
- **STL (Spruce Subtitle File) & MCC (MacCaption Closed Caption):** Binary and text-based broadcast interchange formats processed by `filmcraft-captions`.
- **Transcripts:** Structured text data integrated with timeline edit points (`crates/edit/src/transcript.rs`).

```mermaid
graph TD
    CaptionDoc["Caption Document Model\n(`crates/captions::Document`)"] -->|Serialize / Parse| TTMLParser["TTML / IMSC1 / DFXP Parser\n(`crates/captions::ttml`)"]
    CaptionDoc -->|Binary Codecs| STLParser["STL & MCC Decoders\n(`crates/captions::stl`, `crates/captions::mcc`)"]
    TTMLParser -->|Cue Timings & Spans| TimelineEdit["Timeline Edit Operations\n(`crates/edit/src/captions.rs`)"]
    STLParser -->|Subtitles & Teletext Data| TimelineEdit
    TimelineEdit -->|Burn-in & Overlay| TextEngine["Text Engine Rendering\n(`crates/text`)"]

    classDef default font-family:monospace;
```
*Diagram 3: Caption document ingestion and rendering workflow.*

**Sources:** `crates/captions/src/ttml.rs:1-20](), [crates/text/README.md:1-5]()`

---

# Page: Media Pipeline

# Media Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/codecs/Cargo.toml](crates/codecs/Cargo.toml)
- [crates/codecs/src/gop.rs](crates/codecs/src/gop.rs)
- [crates/codecs/src/lib.rs](crates/codecs/src/lib.rs)
- [crates/codecs/src/mkv.rs](crates/codecs/src/mkv.rs)
- [crates/codecs/src/mp4.rs](crates/codecs/src/mp4.rs)
- [crates/codecs/src/tests.rs](crates/codecs/src/tests.rs)
- [crates/codecs/src/video.rs](crates/codecs/src/video.rs)
- [crates/codecs/tests/mp4_oracle.rs](crates/codecs/tests/mp4_oracle.rs)
- [crates/codecs/tests/pool_bitexact.rs](crates/codecs/tests/pool_bitexact.rs)
- [crates/engine/src/media_pool.rs](crates/engine/src/media_pool.rs)
- [crates/engine/src/perf.rs](crates/engine/src/perf.rs)
- [crates/frame/src/lib.rs](crates/frame/src/lib.rs)
- [crates/frame/src/pool.rs](crates/frame/src/pool.rs)
- [crates/media/src/reader.rs](crates/media/src/reader.rs)
- [crates/platform/src/videotoolbox.rs](crates/platform/src/videotoolbox.rs)
- [docs/performance.md](docs/performance.md)

</details>



The media pipeline provides high-performance media ingestion, container demuxing, decoding, frame pooling, and caching across supported video and audio formats. It abstracts file access through a unified `MediaSource` interface and manages memory efficiency via GOP-aware random access caches and recycled frame pools [crates/codecs/src/lib.rs:1-18]().

For detailed information, see the child pages below:
- [Containers & Demuxing](#4.1)
- [Codec Hub & Frame Caching](#4.2)
- [Video Decoders](#4.3)
- [Audio Decoders & DSP](#4.4)
- [Media Pool, Proxies & Relinking](#4.5)
- [Platform Hardware Acceleration](#4.6)

```mermaid
graph TD
    subcode["Natural Language Space to Code Entity Space"]
    File["Media File / Stream"] --> Source["crates/codecs/src/lib.rs:openers"]
    Source --> Mp4["crates/codecs/src/mp4.rs:Mp4Source"]
    Source --> Mkv["crates/codecs/src/mkv.rs:MkvSource"]
    Mp4 --> Cache["crates/codecs/src/gop.rs:GopCache"]
    Mkv --> Cache
    Cache --> Decoder["crates/codecs/src/video.rs:VideoDecoder"]
    Decoder --> Pool["crates/frame/src/pool.rs:recycle"]
```
Sources: [crates/codecs/src/lib.rs:1-125](), [crates/codecs/src/gop.rs:113-123](), [crates/frame/src/pool.rs:1-10]()

---

## 4.1 Containers & Demuxing

Container demuxing handles parsing of container formats including ISOBMFF/MP4, Matroska, MXF, MPEG-TS/PS, Ogg, and CFB structures. The `ByteReader` abstraction allows positional reads over memory or file streams, decoding sample tables and track info on demand to minimize memory overhead during project loading [crates/codecs/src/lib.rs:6-15]().

For details, see [Containers & Demuxing](#4.1).

Sources: [crates/codecs/src/lib.rs:6-15]()

---

## 4.2 Codec Hub & Frame Caching

The `filmcraft-codecs` crate manages decoder registration and the `VideoDecoder` trait implementation. `GopCache` provides GOP-aware random access by seeking to the preceding sync sample, decoding forward, and caching decoded frames indexed by presentation timestamp (`pts`). It coordinates with draft decoding modes and shared frame pools to track performance counters [crates/codecs/src/lib.rs:3-10](), [crates/codecs/src/gop.rs:20-42]().

```mermaid
graph TD
    subcode2["GOP Cache & Frame Lifecycle"]
    Req["FrameRequest"] --> CacheLookup["crates/codecs/src/gop.rs:GopCache::cached"]
    CacheLookup -- "Hit" --> ReturnFrame["Return Arc<VideoFrame>"]
    CacheLookup -- "Miss" --> SyncFind["crates/codecs/src/gop.rs:VideoSamples::sync_before"]
    SyncFind --> DecodeForward["VideoDecoder::decode"]
    DecodeForward --> FramePool["crates/frame/src/pool.rs:recycle"]
    FramePool --> CacheStore["Store in GopCache"]
```
Sources: [crates/codecs/src/gop.rs:113-174](), [crates/codecs/src/lib.rs:3-10]()

For details, see [Codec Hub & Frame Caching](#4.2).

Sources: [crates/codecs/src/lib.rs:3-10](), [crates/codecs/src/gop.rs:20-42]()

---

## 4.3 Video Decoders

Video decoders comprise a set of pure-Rust codec crates behind the unified `VideoDecoder` trait, handling stream initialization, slice parsing, picture reordering, and fallback paths.

For details, see [Video Decoders](#4.3).

Sources: [crates/codecs/src/lib.rs:67-77](), [crates/codecs/src/video.rs:19-48]()

### 4.3.1 H.264 Decoder & Encoder
Parses bitstreams, manages CABAC/CAVLC entropy decoding, slice decoding, deblocking filters, and the Decoded Picture Buffer (DPB). The `h264enc` module handles encoding logic.

For details, see [H.264 Decoder & Encoder](#4.3.1).

Sources: [crates/codecs/src/lib.rs:67-69]()

### 4.3.2 HEVC, VP9, AV1
Implements decoding for modern video codecs including tile handling, transform blocks, loop filters, CDEF, and film grain synthesis.

For details, see [HEVC, VP9, AV1](#4.3.2).

Sources: [crates/codecs/src/lib.rs:70-72]()

### 4.3.3 Intra-frame & Mezzanine Codecs
Provides high-performance decoding and encoding for edit-friendly formats like Apple ProRes, Avid DNxHD/HR, MPEG-2 video, and Motion-JPEG.

For details, see [Intra-frame & Mezzanine Codecs](#4.3.3).

Sources: [crates/codecs/src/lib.rs:73-77]()

---

## 4.4 Audio Decoders & DSP

Audio processing supports AAC, AC-3, and Opus stream decoding, coupled with the `audio-dsp` subsystem for biquad filters, loudness analysis, oversampling, and sample-accurate synchronization.

For details, see [Audio Decoders & DSP](#4.4).

Sources: [crates/codecs/src/lib.rs:13-16](), [crates/codecs/Cargo.toml:31-39]()

---

## 4.5 Media Pool, Proxies & Relinking

The `MediaPool` manages source resolution, opener bindings, proxy substitution, offline slates, and fingerprint-based relinking for media items referenced in the project document model [crates/engine/src/media_pool.rs:1-12]().

For details, see [Media Pool, Proxies & Relinking](#4.5).

Sources: [crates/engine/src/media_pool.rs:1-12]()

---

## 4.6 Platform Hardware Acceleration

Hardware acceleration integrates platform-specific decoders such as VideoToolbox on macOS, platform hooks, and WebCodecs paths for web-based deployments [crates/platform/src/videotoolbox.rs:1-16](), [docs/performance.md:86-102]().

For details, see [Platform Hardware Acceleration](#4.6).

Sources: [crates/platform/src/videotoolbox.rs:1-16](), [docs/performance.md:86-102]()

---

# Page: Containers & Demuxing

# Containers & Demuxing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cfb/Cargo.toml](crates/cfb/Cargo.toml)
- [crates/cfb/README.md](crates/cfb/README.md)
- [crates/cfb/src/read.rs](crates/cfb/src/read.rs)
- [crates/cfb/src/tests.rs](crates/cfb/src/tests.rs)
- [crates/cfb/src/write.rs](crates/cfb/src/write.rs)
- [crates/codecs/src/mpeg.rs](crates/codecs/src/mpeg.rs)
- [crates/codecs/src/mxf.rs](crates/codecs/src/mxf.rs)
- [crates/codecs/src/ogg.rs](crates/codecs/src/ogg.rs)
- [crates/codecs/tests/mxf_oracle.rs](crates/codecs/tests/mxf_oracle.rs)
- [crates/isobmff/Cargo.toml](crates/isobmff/Cargo.toml)
- [crates/isobmff/README.md](crates/isobmff/README.md)
- [crates/isobmff/src/bytes.rs](crates/isobmff/src/bytes.rs)
- [crates/isobmff/src/codec.rs](crates/isobmff/src/codec.rs)
- [crates/isobmff/src/demux.rs](crates/isobmff/src/demux.rs)
- [crates/isobmff/src/error.rs](crates/isobmff/src/error.rs)
- [crates/isobmff/src/lib.rs](crates/isobmff/src/lib.rs)
- [crates/isobmff/src/mux.rs](crates/isobmff/src/mux.rs)
- [crates/isobmff/src/source.rs](crates/isobmff/src/source.rs)
- [crates/isobmff/tests/common/mod.rs](crates/isobmff/tests/common/mod.rs)
- [crates/isobmff/tests/roundtrip.proptest-regressions](crates/isobmff/tests/roundtrip.proptest-regressions)
- [crates/isobmff/tests/roundtrip.rs](crates/isobmff/tests/roundtrip.rs)
- [crates/matroska/README.md](crates/matroska/README.md)
- [crates/matroska/src/codec.rs](crates/matroska/src/codec.rs)
- [crates/matroska/src/demux.rs](crates/matroska/src/demux.rs)
- [crates/matroska/src/ebml.rs](crates/matroska/src/ebml.rs)
- [crates/matroska/src/ids.rs](crates/matroska/src/ids.rs)
- [crates/matroska/src/lib.rs](crates/matroska/src/lib.rs)
- [crates/matroska/src/meta.rs](crates/matroska/src/meta.rs)
- [crates/matroska/src/mux.rs](crates/matroska/src/mux.rs)
- [crates/matroska/src/synthetic_tests.rs](crates/matroska/src/synthetic_tests.rs)
- [crates/matroska/src/track.rs](crates/matroska/src/track.rs)
- [crates/media/src/sequence.rs](crates/media/src/sequence.rs)
- [crates/mpegts/src/es.rs](crates/mpegts/src/es.rs)
- [crates/mpegts/src/lib.rs](crates/mpegts/src/lib.rs)
- [crates/mpegts/src/pes.rs](crates/mpegts/src/pes.rs)
- [crates/mpegts/src/ps.rs](crates/mpegts/src/ps.rs)
- [crates/mpegts/src/tests.rs](crates/mpegts/src/tests.rs)
- [crates/mpegts/src/ts.rs](crates/mpegts/src/ts.rs)
- [crates/mxf/src/lib.rs](crates/mxf/src/lib.rs)
- [crates/mxf/src/write/mod.rs](crates/mxf/src/write/mod.rs)
- [crates/ogg/src/lib.rs](crates/ogg/src/lib.rs)

</details>



## Purpose and Scope
This page details the implementation of container formats and demuxing subsystems within FilmCraft's media pipeline (`crates/isobmff`, `crates/matroska`, `crates/mpegts`, `crates/mxf`, and related container crates). FilmCraft implements clean-room demuxers for ISOBMFF/MP4, Matroska/WebM, MXF, MPEG-2 Transport/Program Streams, Ogg, and Compound File Binary (CFB). All containers abstract random-access storage through a unified `ByteSource` trait, normalizing sample presentation tables (`Sample`) so that downstream decoders and caching layers can process disparate file formats via a uniform interface.

---

## ByteSource Abstraction & Unified Sample Model

To support random-access reading across memory buffers, files, and network streams without depending on a heavy buffering abstraction, all demuxers rely on the `ByteSource` trait. This trait provides absolute-offset read capabilities, enabling stateless, concurrent block access and deterministic frame seeking.

```mermaid
graph TD
    A["ByteSource"] -->|Implemented by| B["[u8] slice (crates/mpegts/src/lib.rs:52-62)"]
    A -->|Implemented by| C["Vec<u8> (crates/mpegts/src/lib.rs:64-71)"]
    A -->|Implemented by| D["Src wrapper (crates/codecs/src/mxf.rs:25-32)"]
    E["Demuxer Modules"] -->|Calls read_at| A
    
    subnames["Code Entity Mapping"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: `crates/mpegts/src/lib.rs:43-71]`, `crates/codecs/src/mxf.rs:25-32`*

The `ByteSource` trait requires implementing `len(&self) -> u64` and `read_at(&self, offset: u64, buf: &mut [u8]) -> io::Result<()>`. This design avoids internal mutable state in the reader, letting multiple threads query sample byte ranges simultaneously during parallel decoding.

Sources: `crates/mpegts/src/lib.rs:43-71]`, `crates/codecs/src/mxf.rs:25-32`

---

## ISOBMFF & MP4 / QuickTime Demuxing

The `filmcraft-isobmff` crate parses ISO/IEC 14496-12 (MP4) and QuickTime (`.mov`) files (`crates/isobmff/src/lib.rs:1-10`). 

### Box Parsing and Sample Tables
The demuxer initializes by traversing the top-level box hierarchy (`ftyp`, `moov`, `mdat`, `moof`), locating the movie header (`mvhd`), track headers (`tkhd`), and media information boxes (`stbl`). 
- **`stts` (Time-to-Sample)**: Maps sample counts to uniform deltas.
- **`ctts` (Composition Time to Sample)**: Provides composition offsets (PTS minus DTS) for B-frame reordering.
- **`stsz` / `stz2` (Sample Sizes)**: Records individual sample payload lengths.
- **`stsc` (Sample-to-Chunk)**: Compacts chunk-to-sample mapping.
- **`stco` / `co64` (Chunk Offsets)**: Direct byte offsets for chunk beginnings in the file.

Sample tables are flattened into a contiguous vector of `Sample` structs during initialization (`crates/isobmff/src/demux.rs`), exposing functions such as `Mp4File::read_sample` to fetch sample payloads on demand (`crates/isobmff/src/lib.rs:1-5`).

Sources: `crates/isobmff/src/lib.rs:1-29`, `crates/isobmff/src/demux.rs`

---

## Matroska & WebM Demuxing

The `filmcraft-matroska` crate implements a clean-room Matroska (MKV) and WebM demuxer adhering to RFC 8794 (EBML) and RFC 9559 (Matroska) (`crates/matroska/src/lib.rs:1-12`).

### EBML Primitives and Cluster Scanning
EBML parsing utilizes variable-length integer (`VINT`) decoding (`crates/matroska/src/ebml.rs:28-48`). Element identification, sizes, and signed data are handled via helper routines:
- `read_vint` strips marker bits and extracts payload sizes (`crates/matroska/src/ebml.rs:28-42`).
- `Children` iterator traverses nested master elements (`crates/matroska/src/ebml.rs:156-200`).

```mermaid
graph TD
    EBMLElement["EBML Master Element (crates/matroska/src/ebml.rs:139-150)"] -->|Parsed by| ChildrenIter["Children Iterator (crates/matroska/src/ebml.rs:156-200)"]
    ChildrenIter -->|Yields Elem| ParseTrack["Track Info (crates/matroska/src/track.rs:80-100)"]
    ChildrenIter -->|Yields Elem| ParseSample["Sample Table Generation (crates/matroska/src/demux.rs)"]
```
*Sources: `crates/matroska/src/ebml.rs:139-200]`, `crates/matroska/src/track.rs:80-100`*

When a file is opened via `open` or `open_with`, the parser scans cluster block headers to build per-track `Sample` tables. This normalizes Matroska's block structures to match the `filmcraft-isobmff` table layout, allowing unified handling across container types (`crates/matroska/src/lib.rs:4-8`).

Sources: `crates/matroska/src/lib.rs:1-34`, `crates/matroska/src/ebml.rs:1-208`, `crates/matroska/src/track.rs:176-189`

---

## MPEG-2 Transport & Program Streams

The `filmcraft-mpegts` crate handles ITU-T H.222.0 (ISO/IEC 13818-1) Transport Streams (TS) and Program Streams (PS) (`crates/mpegts/src/lib.rs:1-20`).

### Packet Parsing and ES Splitting
- **Transport Stream Packets**: Recognizes 188-byte packets, 192-byte BDAV/AVCHD packets (with a 4-byte arrival timestamp prefix), and 204-byte packets (`crates/mpegts/src/lib.rs:3-6`). Packet synchronization is verified by sniffing for five consecutive `0x47` sync bytes (`crates/mpegts/src/lib.rs:107-123`).
- **PSI Reassembly**: Program Association Tables (PAT) and Program Map Tables (PMT) are reassembled and checked via CRC-32 (`crates/mpegts/src/ts.rs:9-19`).
- **PES & Elementary Stream Splitter**: The `Splitter` struct (`crates/mpegts/src/es.rs:82-102`) parses elementary stream chunks, separating video streams (MPEG-1/2, H.264, HEVC) into access units and extracting audio sync boundaries (MPA, ADTS, LOAS, AC-3).

Sources: `crates/mpegts/src/lib.rs:1-124`, `crates/mpegts/src/es.rs:1-102`, `crates/mpegts/src/ts.rs:21-61`

---

## MXF Demuxer & GOP Awareness

The `filmcraft-mxf` integration via `filmcraft-codecs` handles Material Exchange Format (MXF) source files (OP1a, OP-Atom, D-10) (`crates/codecs/src/mxf.rs:1-12`).

### AVC Presentation Order & Track Mapping
For long-GOP H.264 streams where index tables omit temporal offsets, presentation order is derived from slice header Picture Order Counts (POC) via `avc_presentation_order` (`crates/codecs/src/mxf.rs:65-151`).

```mermaid
graph TD
    MxfSource["MxfSource (crates/codecs/src/mxf.rs:38-60)"] -->|Parses File| MxfFile["MxfFile struct (crates/mxf/src/lib.rs)"]
    MxfSource -->|Extracts Video NALs| AvcOrder["avc_presentation_order (crates/codecs/src/mxf.rs:65-151)"]
    AvcOrder -->|Builds PTS Mapping| GopCache["GopCache (crates/codecs/src/gop.rs)"]
    GopCache -->|Feeds Decoder| VideoDecoder["VideoDecoder trait (crates/codecs/src/video.rs)"]
```
*Sources: `crates/codecs/src/mxf.rs:38-151]`, `crates/codecs/src/gop.rs`*

Audio tracks (Broadcast Wave / AES3) are unified into multichannel sample streams, and start timecodes are resolved directly from the material package timecode track (`crates/codecs/src/mxf.rs:1-12`).

Sources: `crates/codecs/src/mxf.rs:1-151`, `crates/codecs/tests/mxf_oracle.rs:1-110`

---

# Page: Codec Hub & Frame Caching

# Codec Hub & Frame Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/codecs/Cargo.toml](crates/codecs/Cargo.toml)
- [crates/codecs/src/gop.rs](crates/codecs/src/gop.rs)
- [crates/codecs/src/lib.rs](crates/codecs/src/lib.rs)
- [crates/codecs/src/mkv.rs](crates/codecs/src/mkv.rs)
- [crates/codecs/src/mp4.rs](crates/codecs/src/mp4.rs)
- [crates/codecs/src/tests.rs](crates/codecs/src/tests.rs)
- [crates/codecs/src/video.rs](crates/codecs/src/video.rs)
- [crates/codecs/tests/mp4_oracle.rs](crates/codecs/tests/mp4_oracle.rs)
- [crates/codecs/tests/pool_bitexact.rs](crates/codecs/tests/pool_bitexact.rs)
- [crates/engine/src/media_pool.rs](crates/engine/src/media_pool.rs)
- [crates/engine/src/perf.rs](crates/engine/src/perf.rs)
- [crates/frame/src/lib.rs](crates/frame/src/lib.rs)
- [crates/frame/src/pool.rs](crates/frame/src/pool.rs)
- [crates/media/src/reader.rs](crates/media/src/reader.rs)
- [crates/platform/src/videotoolbox.rs](crates/platform/src/videotoolbox.rs)
- [docs/performance.md](docs/performance.md)

</details>



## Purpose and Scope

This page documents the internal architecture of the `filmcraft-codecs` crate (`crates/codecs/`) and its integration with media container demuxers, pure-Rust video decoders, hardware acceleration backends, and memory management subsystems. The codec hub coordinates media stream decoding, GOP-aware random access caching (`GopCache`), draft-mode downscaling, frame pooling, and real-time performance telemetry.

---

## 1. Codec Hub Registration & Factory Pipeline

The `filmcraft-codecs` crate acts as a centralized registry for video decoder factories, audio decoders, and container openers (`crates/codecs/src/lib.rs:1-30]`). 

Decoder factories are registered in a thread-safe global vector protected by an `RwLock<Vec<VideoDecoderFactory>>` (`crates/codecs/src/lib.rs:79-90]`). When a container encounters a video stream sample entry (`filmcraft_isobmff::SampleEntry`), it queries `make_video_decoder(&entry)` which iterates through registered factories in order (`crates/codecs/src/lib.rs:98-106]`). This allows platform-specific hardware acceleration layers (such as `crates/platform`) to register hardware decoder factories that take precedence over pure-Rust software decoders.

The built-in software decoders are ordered by `BUILTIN_FACTORIES`:

```rust
const BUILTIN_FACTORIES: [VideoDecoderFactory; 8] = [
    video::h264_factory,
    video::hevc_factory,
    video::vp9_factory,
    video::av1_factory,
    video::prores_factory,
    video::dnx_factory,
    video::mjpeg_factory,
    video::mpeg2_factory,
];
```
*(Source: `crates/codecs/src/lib.rs:67-77`)*

If a hardware decoder fails mid-stream, the container falls back to software decoders using `software_video_decoder(&entry)`, which explicitly iterates over `BUILTIN_FACTORIES` while bypassing dynamically registered factories (`crates/codecs/src/lib.rs:108-117]`).

```mermaid
graph TD
    A["ContainerSource"] -->|SampleEntry| B["make_video_decoder"]
    B --> C["Registered Factories RwLock"]
    C -->|Priority Match| D["Hardware Decoder (e.g. VideoToolbox)"]
    C -->|Fallback Match| E["BUILTIN_FACTORIES (Software)"]
    E --> F["h264_factory / hevc_factory / etc"]
```
*Figure 1: Code Entity Space — Decoder Factory Resolution Flow*

Sources: `crates/codecs/src/lib.rs:1-128`

---

## 2. VideoDecoder Trait & DecodedFrame Contract

The core decoding interface is defined by the `VideoDecoder` trait (`crates/codecs/src/video.rs:19-48`). Stateful decoders ingest compressed samples in decode order and output decoded pictures in presentation order (`crates/codecs/src/video.rs:17-18`).

```rust
pub trait VideoDecoder: Send {
    fn decode(&mut self, sample: &[u8], pts: i64) -> Result<Vec<DecodedFrame>>;
    fn flush(&mut self) -> Vec<DecodedFrame>;
    fn reset(&mut self);
    fn name(&self) -> &str;
    fn intra_only(&self) -> bool { false }
    fn is_random_access(&self, sample: &[u8]) -> Option<bool> { None }
    fn is_disposable(&self, sample: &[u8]) -> bool { false }
    fn set_draft(&mut self, on: bool) {}
}
```
*(Source: `crates/codecs/src/video.rs:19-48`)*

Each decoded picture is encapsulated in `DecodedFrame`:
```rust
pub struct DecodedFrame {
    pub pts: i64,
    pub frame: VideoFrame,
    pub draft: bool,
}
```
*(Source: `crates/codecs/src/video.rs:9-15`)*

Decoders report ITU-T H.273 VUI color matrix and transfer characteristics via `vui_color()`, ensuring color accuracy across both software and hardware decoders (`crates/codecs/src/video.rs:131-147`). Planar Y'CbCr frame allocations are optimized using `tight_plane()` to prevent memory copies when buffer strides match image dimensions (`crates/codecs/src/video.rs:116-129`).

Sources: `crates/codecs/src/video.rs:1-164`

---

## 3. GOP-Aware Random Access & Caching (`GopCache`)

Seeking and timeline scrubbing require efficient random access. Container sources (`Mp4Source`, `MkvSource`) rely on `GopCache` (`crates/codecs/src/gop.rs:1-6`) to manage decoder state and cached frames.

### Random Access & Forward Decode Algorithm
1. **Locate Target**: Find the sample covering the requested presentation timestamp (`crates/codecs/src/gop.rs:3-5`).
2. **Identify Sync Sample**: Locate the preceding keyframe (`sync_before`) using the container's sample table (`crates/codecs/src/gop.rs:113-123`).
3. **Reset & Decode Forward**: Reset the decoder, feed compressed samples starting from the sync sample up to the target, and cache every decoded frame keyed by its presentation timestamp (`pts`) (`crates/codecs/src/gop.rs:3-5`). Subsequent playback requests hit the cache or advance the running decoder without re-seeking.

```mermaid
graph TD
    A["SeekRequest(pts)"] --> B["VideoSamples::sample_at"]
    B --> C["VideoSamples::sync_before"]
    C --> D["VideoDecoder::reset"]
    D --> E["Feed Samples Forward"]
    E --> F["Decode & Cache Frame (BTreeMap)"]
    F --> G["Serve DecodedFrame"]
```
*Figure 2: Code Entity Space — GopCache Random Access Pipeline*

### Memory Budgeting & Eviction
To prevent unbounded memory growth on timelines with multiple clips, `GopCache` participates in a process-wide frame memory budget (`FRAME_BUDGET`, default 1 GiB) (`docs/performance.md:37-44`):
- **Idle Decoders**: Beyond `MAX_LIVE_DECODERS` (4), least recently used caches idle for $\ge 3$ seconds release their decoders (`docs/performance.md:29-36`).
- **Frame Eviction**: When total cached frame memory exceeds `FRAME_BUDGET`, idle caches evict frames (earliest pts first) (`docs/performance.md:37-44`). Active layers currently being composited retain their dedicated cache and decoder state.

Sources: `crates/codecs/src/gop.rs:1-174`, `docs/performance.md:1-55`

---

## 4. Draft Mode & Reduced-Resolution Playback

During high-speed scrubbing or low-latency playback, the media engine invokes draft mode by calling `VideoDecoder::set_draft(true)` (`crates/codecs/src/video.rs:43-47`). 

Decoders supporting draft mode bypass computationally heavy refinement passes (such as complex sub-pixel motion compensation or loop filters) for non-reference pictures. Frames produced under draft mode are flagged with `DecodedFrame::draft = true` (`crates/codecs/src/video.rs:13-15`). 

In tandem with draft mode, `VideoFrame::box_decimated(n)` generates reduced-resolution Y'CbCr planes by averaging $n \times n$ pixel blocks (`crates/frame/src/lib.rs:109-148`), reducing GPU upload bandwidth to a fraction of the full 4K/1080p frame.

Sources: `crates/codecs/src/video.rs:1-48`, `crates/frame/src/lib.rs:109-148`

---

## 5. Frame Pool & Memory Governance (MEM1–MEM4)

To eliminate allocator thrashing during sustained decoding, FilmCraft enforces strict memory pooling across four tiers (`docs/performance.md:16-53`):
1. **MEM1 (Positional File Readers)**: Container indexes are read via streaming positional reads (`FileReader` / `BlobReader`), avoiding whole-file allocations (`docs/performance.md:22-28`).
2. **MEM2 (Live Decoder Capping)**: Limits active decoder instances to prevent runaway reference picture heap allocation (`docs/performance.md:29-36`).
3. **MEM3 (GOP Cache Frame Budgeting)**: Bounded by `FRAME_BUDGET` (1 GiB) process-wide (`docs/performance.md:37-44`).
4. **MEM4 (Plane Pool Recycling)**: `filmcraft_frame::pool` caches freed Y'CbCr plane buffers (up to 192 MiB per sample type). Decoders (including VideoToolbox hardware paths) recycle these idle buffers, resulting in zero steady-state heap allocations during playback (`docs/performance.md:46-53`).

Sources: `crates/frame/src/pool.rs:1-100`, `docs/performance.md:16-53`

---

## 6. Performance Counters (`perf.stats`)

Decoder and cache telemetry are aggregated process-wide and exposed to automation agents and UI diagnostic overlays via `perf.stats` (`crates/engine/src/perf.rs:10-47`).

The `decode_json()` function collects metrics from `filmcraft_codecs::gop_stats()` and `filmcraft_codecs::hw::hw_stats()` (`crates/engine/src/perf.rs:10-12`):
- `requests`, `cacheHits`, `cacheMisses`, `cacheHitRate` (`crates/engine/src/perf.rs:14-17`)
- `seeks`, `samplesDecoded`, `samplesSkipped`, `draftFrames` (`crates/engine/src/perf.rs:18-21`)
- `liveDecoders`, `cacheMB`, `cacheBudgetMB` (`crates/engine/src/perf.rs:25-28`)
- `planePoolMB`, `planesReused` (`crates/engine/src/perf.rs:31-32`)
- `hardware`: enabled status, hardware frames vs software frames, session counts, fallbacks (`crates/engine/src/perf.rs:38-45`).

Sources: `crates/engine/src/perf.rs:1-47`

---

# Page: Video Decoders

# Video Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/av1/src/cdef.rs](crates/av1/src/cdef.rs)
- [crates/av1/src/decoder.rs](crates/av1/src/decoder.rs)
- [crates/av1/src/frame.rs](crates/av1/src/frame.rs)
- [crates/av1/src/inter.rs](crates/av1/src/inter.rs)
- [crates/av1/src/lib.rs](crates/av1/src/lib.rs)
- [crates/av1/src/postfilter.rs](crates/av1/src/postfilter.rs)
- [crates/av1/src/state.rs](crates/av1/src/state.rs)
- [crates/av1/src/tile.rs](crates/av1/src/tile.rs)
- [crates/av1/tests/common/mod.rs](crates/av1/tests/common/mod.rs)
- [crates/h264/examples/h264dec.rs](crates/h264/examples/h264dec.rs)
- [crates/h264/src/cabac.rs](crates/h264/src/cabac.rs)
- [crates/h264/src/decoder.rs](crates/h264/src/decoder.rs)
- [crates/h264/src/dpb.rs](crates/h264/src/dpb.rs)
- [crates/h264/src/lib.rs](crates/h264/src/lib.rs)
- [crates/h264/src/synth_tests.rs](crates/h264/src/synth_tests.rs)
- [crates/h264/tests/common/mod.rs](crates/h264/tests/common/mod.rs)
- [crates/h264/tests/conformance.rs](crates/h264/tests/conformance.rs)

</details>



## Purpose and Scope

This parent wiki page provides a high-level overview of the pure-Rust video decoder crates within the FilmCraft media pipeline. FilmCraft relies entirely on clean-room, memory-safe, pure-Rust implementations of major video compression standards to ensure deterministic decoding, predictable scrubbing performance, and tight integration with the headless engine and UI frame servers. 

For deep technical specifications, bitstream parsing algorithms, transform mathematics, and hardware/conformance details, refer to the child pages:
- [H.264 Decoder & Encoder](#4.3.1)
- [HEVC, VP9, AV1](#4.3.2)
- [Intra-frame & Mezzanine Codecs](#4.3.3)

---

## Shared Decoder Architecture & Pipeline Integration

All video decoders in FilmCraft share a unified architectural pattern managed through the codec hub (`filmcraft-codecs`). Decoders accept compressed access units or OBUs (Open Bitstream Units) and yield decoded planar picture buffers (`Picture`) equipped with timestamps (`pts`), picture order counts (`poc`), and VUI color metadata (`ColorInfo`) [crates/h264/src/lib.rs:49-86] [, crates/av1/src/lib.rs:52-70].

Key shared capabilities across the decoder crates include:
- **Draft Mode (`set_draft`)**: Designed for high-speed timeline scrubbing and reduced-resolution playback, draft mode bypasses non-essential in-loop reconstruction filters (such as deblocking in H.264 or CDEF/loop restoration in AV1) for non-reference pictures [crates/h264/src/decoder.rs:189-192] [, crates/av1/src/lib.rs:66-68].
- **Frame-Level & Worker Parallelism**: Decoders utilize Rayon or dedicated background worker threads (`h264-*`, `av1-frame-*`) to parse headers on the caller thread while concurrently processing macroblock rows or tile groups [crates/h264/src/decoder.rs:1-8] [, crates/av1/src/decoder.rs:1-11].
- **Planar YUV Allocations**: Decoders output directly into zero-copy or pooled planar buffers (`y`, `u`, `v` planes) ready for GPU upload via `wgpu` render graphs [crates/h264/src/lib.rs:61-72] [, crates/av1/src/lib.rs:52-59].

### Decoder Architecture & Code Mapping

```mermaid
graph TD
    subcode["Natural Language & Pipeline Layer"]
        A["Compressed Media Stream"] --> B["Codec Hub Dispatch"]
        B --> C["Draft Mode Playback"]
        B --> D["Full Conformance Decode"]
    end

    subcode2["Code Entity Space"]
        B --> E["Decoder (crates/h264/src/decoder.rs)"]
        B --> F["Decoder (crates/av1/src/decoder.rs)"]
        E --> G["Picture (crates/h264/src/lib.rs)"]
        F --> H["Picture (crates/av1/src/lib.rs)"]
        E --> I["Cabac / Cavlc (crates/h264/)"]
        F --> J["TileDecoder (crates/av1/src/tile.rs)"]
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
```
Sources: `crates/h264/src/lib.rs:46-86]`, `crates/h264/src/decoder.rs:79-101]`, `crates/av1/src/lib.rs:31-70]`, `crates/av1/src/decoder.rs:187-195]`

---

## Supported Codec Families

### H.264 Decoder & Encoder (`filmcraft-h264`)
The H.264 implementation provides a clean-room, pure-Rust decoder and encoder supporting progressive 8-bit 4:2:0 streams across Baseline, Main, and High profiles [crates/h264/src/lib.rs:1-6]. It handles CABAC and CAVLC entropy coding, I/P/B slices, 8x8 transform structures, weighted prediction, and full deblocking filter loops [crates/h264/src/lib.rs:1-6]. 

For comprehensive details on slice decoding, the Decoded Picture Buffer (DPB), MMCO operations, and the `h264enc` encoder module, see [H.264 Decoder & Encoder](#4.3.1).

Sources: `crates/h264/src/lib.rs:1-16]`, `crates/h264/src/decoder.rs:1-8]`

### HEVC, VP9, and AV1 Decoders (`filmcraft-av1`, etc.)
Modern compressed video formats are handled via dedicated crates. The AV1 decoder (`crates/av1`) is implemented directly from the AV1 Bitstream & Decoding Process Specification v1.0.0 [crates/av1/src/lib.rs:1-3]. It features complete OBU parsing, tile-based multithreading, CDEF filtering, super-resolution upscaling, loop restoration, and film grain synthesis [crates/av1/src/decoder.rs:1-11] [, crates/av1/src/postfilter.rs:1-33].

For internal mechanics regarding tile decoding, transform blocks, prediction modes, and conformance testing suites, see [HEVC, VP9, AV1](#4.3.2).

Sources: `crates/av1/src/lib.rs:1-5]`, `crates/av1/src/decoder.rs:1-11]`, `crates/av1/src/postfilter.rs:1-33]`

### Intra-frame & Mezzanine Codecs (`filmcraft-codecs`)
For professional editing workflows requiring lightweight intra-frame scrubbing and mezzanine mastering, FilmCraft includes specialized decoders and encoders for ProRes (Proxy, LT, Standard, HQ, 4444), Avid DNxHD/HR, MPEG-2 Video, and Motion-JPEG [crates/h264/src/lib.rs:1-16]. These codecs prioritize frame independence to allow instant random access without dependency chains.

For syntax parsing, quantization tables, and performance profiles, see [Intra-frame & Mezzanine Codecs](#4.3.3).

Sources: `crates/h264/src/lib.rs:1-16]`

---

## Decoder Execution & Data Flow

```mermaid
graph TD
    subcode["Execution Flow"]
        AA["ByteStream Input"] --> BB["BitReader & Annex-B / OBU Splitter"]
        BB --> CC["Header Parsing & Reference Setup"]
        CC --> DD{"Threading Enabled?"}
        DD -->|Yes| EE["Rayon / Worker Pool Dispatch"]
        DD -->|No| FF["Synchronous Call-Thread Decode"]
        EE --> GG["Macroblock / Tile Decoding"]
        FF --> GG
        GG --> HH["In-Loop Filtering & Deblocking"]
        HH --> II["Decoded Picture Buffer / Output Queue"]
    end

    subcode2["Code Symbols"]
        BB --> JJ["filmcraft_bitstream"]
        EE --> KK["Decoder (crates/av1/src/decoder.rs)"]
        GG --> LL["TileDecoder (crates/av1/src/tile.rs)"]
        HH --> MM["apply (crates/av1/src/postfilter.rs)"]
        II --> NN["Picture (crates/h264/src/lib.rs)"]
    end

    style AA fill:none,stroke:#000,stroke-width:2px
    style BB fill:none,stroke:#000,stroke-width:2px
    style CC fill:none,stroke:#000,stroke-width:2px
    style DD fill:none,stroke:#000,stroke-width:2px
    style EE fill:none,stroke:#000,stroke-width:2px
    style FF fill:none,stroke:#000,stroke-width:2px
    style GG fill:none,stroke:#000,stroke-width:2px
    style HH fill:none,stroke:#000,stroke-width:2px
    style II fill:none,stroke:#000,stroke-width:2px
    style JJ fill:none,stroke:#000,stroke-width:2px
    style KK fill:none,stroke:#000,stroke-width:2px
    style LL fill:none,stroke:#000,stroke-width:2px
    style MM fill:none,stroke:#000,stroke-width:2px
    style NN fill:none,stroke:#000,stroke-width:2px
```
Sources: `crates/h264/src/decoder.rs:1-15]`, `crates/av1/src/decoder.rs:1-11]`, `crates/av1/src/postfilter.rs:10-33]`

---

# Page: H.264 Decoder & Encoder

# H.264 Decoder & Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/h264/Cargo.toml](crates/h264/Cargo.toml)
- [crates/h264/README.md](crates/h264/README.md)
- [crates/h264/examples/h264dec.rs](crates/h264/examples/h264dec.rs)
- [crates/h264/src/cabac.rs](crates/h264/src/cabac.rs)
- [crates/h264/src/cabac_mb.rs](crates/h264/src/cabac_mb.rs)
- [crates/h264/src/cavlc.rs](crates/h264/src/cavlc.rs)
- [crates/h264/src/deblock.rs](crates/h264/src/deblock.rs)
- [crates/h264/src/decoder.rs](crates/h264/src/decoder.rs)
- [crates/h264/src/dpb.rs](crates/h264/src/dpb.rs)
- [crates/h264/src/error.rs](crates/h264/src/error.rs)
- [crates/h264/src/inter.rs](crates/h264/src/inter.rs)
- [crates/h264/src/lib.rs](crates/h264/src/lib.rs)
- [crates/h264/src/params.rs](crates/h264/src/params.rs)
- [crates/h264/src/picture.rs](crates/h264/src/picture.rs)
- [crates/h264/src/slice.rs](crates/h264/src/slice.rs)
- [crates/h264/src/slicedec.rs](crates/h264/src/slicedec.rs)
- [crates/h264/src/synth_tests.rs](crates/h264/src/synth_tests.rs)
- [crates/h264/src/tables.rs](crates/h264/src/tables.rs)
- [crates/h264/src/transform.rs](crates/h264/src/transform.rs)
- [crates/h264/tests/common/mod.rs](crates/h264/tests/common/mod.rs)
- [crates/h264/tests/conformance.rs](crates/h264/tests/conformance.rs)
- [crates/h264/tests/headers.rs](crates/h264/tests/headers.rs)
- [crates/h264enc/examples/h264enc_synth.rs](crates/h264enc/examples/h264enc_synth.rs)
- [crates/h264enc/src/cabac_mb.rs](crates/h264enc/src/cabac_mb.rs)
- [crates/h264enc/src/cavlc.rs](crates/h264enc/src/cavlc.rs)
- [crates/h264enc/src/dsp.rs](crates/h264enc/src/dsp.rs)
- [crates/h264enc/src/lib.rs](crates/h264enc/src/lib.rs)
- [crates/h264enc/src/ratecontrol.rs](crates/h264enc/src/ratecontrol.rs)
- [crates/h264enc/src/slice.rs](crates/h264enc/src/slice.rs)
- [crates/h264enc/src/syntax.rs](crates/h264enc/src/syntax.rs)
- [crates/h264enc/src/transform.rs](crates/h264enc/src/transform.rs)
- [crates/h264enc/tests/ffmpeg_oracle.rs](crates/h264enc/tests/ffmpeg_oracle.rs)

</details>



## Purpose and Scope

This document specifies the internal architecture, algorithms, and data flow of the clean-room, pure-Rust H.264/AVC decoder (`filmcraft-h264`) and associated encoder components (`h264enc`). Conforming to ITU-T Rec. H.264 (ISO/IEC 14496-10), the decoder handles progressive 8-bit 4:2:0 streams across Baseline, Main, and High profiles. It features zero `unsafe` blocks, frame-level multithreading via `rayon`, a pipelined deblocking filter, and a draft mode for reduced-resolution playback [crates/h264/README.md:1-39](), [crates/h264/src/lib.rs:1-17]().

---

## 1. Bitstream Parsing & NAL Units

The bitstream layer processes raw byte buffers into Network Abstraction Layer (NAL) units using Annex-B byte stream syntax or length-prefixed (`avcC`) sample structures [crates/h264/README.md:16-18](). 

The entry-level decoder state machine (`Decoder`) initializes sequence parameter sets (`Sps`) and picture parameter sets (`Pps`) [crates/h264/src/decoder.rs:80-90](). The parser strips emulation prevention bytes via `unescape_rbsp` and extracts SPS fields including scaling lists, cropping rectangles, and VUI/HRD parameters [crates/h264/README.md:16-18](), [crates/h264/src/decoder.rs:17-17](). Slice headers are parsed to determine picture order count (POC types 0, 1, and 2), reference list modifications, and memory management control operations (MMCO) [crates/h264/README.md:19-21]().

```mermaid
graph TD
    A["RawBytes"] -->|annexb_nals / length_prefixed_nals| B["NalHeader"]
    B -->|unescape_rbsp| C["RBSPPayload"]
    C -->|Sps / Pps Parsing| D["DecoderState"]
    D -->|SliceHeader| E["SliceDecoder"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Bitstream parsing flow mapping raw input bytes to `SliceDecoder` via NAL parsing utilities.*

**Sources:** `crates/h264/src/lib.rs:1-17](), [crates/h264/src/decoder.rs:1-101](), [crates/h264/README.md:16-21]()`

---

## 2. Entropy Coding: CABAC & CAVLC

Entropy decoding supports both Context-Adaptive Variable Length Coding (CAVLC) for residual blocks and Context-Adaptive Binary Arithmetic Coding (CABAC) for high-efficiency profiles [crates/h264/src/lib.rs:1-5]().

The CABAC arithmetic decoding engine (`Cabac`) implements range-based state transitions without conditional branches on unpredictable range values [crates/h264/src/cabac.rs:66-156](). It initializes 1024 context variables (`NUM_CTX`) using linear interpolation formulas driven by the slice QP and `cabac_init_idc` [crates/h264/src/cabac.rs:63-95](). Context-coded bins are parsed via `Cabac::decode_decision`, while bypass and terminate bins handle syntax markers and end-of-slice checks [crates/h264/src/cabac_mb.rs:42-65]().

```mermaid
graph TD
    A["Cabac::new"] -->|init_contexts| B["ContextTable (NUM_CTX=1024)"]
    B -->|init_engine| C["ArithmeticDecoderLoop"]
    C -->|decode_decision| D["BinVal (MPS/LPS)"]
    C -->|decode_terminate| E["EndofSlice / IPM"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Control flow of the CABAC engine involving `Cabac` and context initialization [crates/h264/src/cabac.rs:66-109]()*.

**Sources:** `crates/h264/src/lib.rs:1-5](), [crates/h264/src/cabac.rs:66-165](), [crates/h264/src/cabac_mb.rs:40-65]()`

---

## 3. Slice Decode, Macroblocks & Transforms

Once slice headers and entropy engines are initialized, `SliceDecoder` processes macroblocks across I, P, and B slice types [crates/h264/src/slicedec.rs:189-195](). 

Macroblock types include Intra (4x4, 8x8, 16x16, I_PCM) and Inter predictions with varying partitions, explicit/implicit weighted prediction, and direct mode motion derivation [crates/h264/README.md:22-29](). Residual coefficients undergo scaling (dequantization) and inverse discrete cosine transforms [crates/h264/src/transform.rs:1-304](). The transform module implements vectorizable 4x4 IDCT (`idct4_add`) and 8x8 IDCT (`idct8_add`) alongside Intra16x16 DC Hadamard transforms (`luma_dc_dequant`) [crates/h264/src/transform.rs:46-180]().

```mermaid
graph TD
    A["SliceDecoder::decode_cabac"] -->|start_mb| B["MbState"]
    B -->|decode_mb_type| C["Intra / Inter Prediction"]
    C -->|LevelScale & dequant| D["idct4_add / idct8_add"]
    D -->|Reconstruction| E["PicState::mb_done"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 3: Macroblock decoding pipeline through `SliceDecoder`, `PicState`, and transform routines [crates/h264/src/slicedec.rs:86-97](), [crates/h264/src/transform.rs:91-180]()*.

**Sources:** `crates/h264/src/slicedec.rs:189-195](), [crates/h264/src/transform.rs:1-304](), [crates/h264/README.md:22-29]()`

---

## 4. Deblocking Filter & Frame Parallelism

The deblocking filter (`deblock::deblock_mb`) applies boundary strength (`bS`) calculations and filtering across 8x8 and 4x4 block edges for progressive 4:2:0 video [crates/h264/src/deblock.rs:1-183](). 

To achieve frame-level parallelism, decoding work is partitioned across worker threads via `rayon` [crates/h264/src/decoder.rs:1-8], [crates/h264/src/decoder.rs:150-160](). `PicState` maintains row-level synchronization using `OnceLock` structures inside `Frame` [crates/h264/src/picture.rs:134-161](). Macroblock row `r` is deblocked as soon as row `r + 1` is reconstructed, and finished rows are published sequentially so subsequent picture jobs can consume reference rows without stalling the entire frame [crates/h264/src/slicedec.rs:101-125](), [crates/h264/README.md:61-71]().

Draft mode (`Decoder::set_draft`) bypasses the deblocking filter for non-reference pictures (`nal_ref_idc == 0`), improving playback performance while flagging modified outputs via `Picture::draft` [crates/h264/src/lib.rs:82-86](), [crates/h264/src/decoder.rs:184-192]().

```mermaid
graph TD
    A["Decoder::decode"] -->|RayonPool| B["PicState"]
    B -->|Reconstruct Row r+1| C["deblock::deblock_mb"]
    C -->|OnceLock::set| D["Frame::publish (Row r)"]
    D -->|Unlock Consumer| E["Dependent Picture Job"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 4: Thread synchronization architecture using `PicState`, `OnceLock`, and `deblock::deblock_mb` [crates/h264/src/decoder.rs:1-8](), [crates/h264/src/picture.rs:154-161](), [crates/h264/src/slicedec.rs:101-125]()*.

**Sources:** `crates/h264/src/deblock.rs:1-183](), [crates/h264/src/decoder.rs:1-192](), [crates/h264/src/picture.rs:134-181](), [crates/h264/README.md:61-95]()`

---

## 5. Decoded Picture Buffer (DPB) & Reference Management

The Decoded Picture Buffer (`Dpb`) manages reference frame storage, reordering, and bumping operations [crates/h264/README.md:30-31](). 

It enforces reference frame limits derived from stream levels or VUI `max_dec_frame_buffering` parameters. Memory Management Control Operations (MMCO operations 1 through 6) and sliding-window frame management update short-term and long-term reference markings [crates/h264/README.md:30-31](). The DPB outputs fully decoded, cropped pictures in presentation order complete with presentation timestamps (`pts`), sample aspect ratios (`sar`), and ITU-T H.273 color descriptions (`ColorInfo`) [crates/h264/src/lib.rs:49-86](), [crates/h264/README.md:34-35]().

**Sources:** `crates/h264/src/dpb.rs:1-150](), [crates/h264/src/lib.rs:49-86](), [crates/h264/README.md:30-35]()`

---

## 6. Encoder (`h264enc`) Overview

Complementing the decoder, the `filmcraft-h264enc` crate provides H.264 bitstream encoding capabilities [crates/h264enc/src/lib.rs:1-10](). 

It structures macroblock analysis, rate control models, forward transforms, and entropy encoding (CAVLC/CABAC) to emit compliant NAL units [crates/h264enc/src/lib.rs:1-50](). Tested against external oracles such as FFmpeg (`crates/h264enc/tests/ffmpeg_oracle.rs`), the encoder shares data structures for scaling matrices and quantization parameters with the core codec hub [crates/h264enc/tests/ffmpeg_oracle.rs:1-40]().

**Sources:** `crates/h264enc/src/lib.rs:1-50](), [crates/h264enc/tests/ffmpeg_oracle.rs:1-40]()`

---

# Page: HEVC, VP9, AV1

# HEVC, VP9, AV1

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/av1/Cargo.toml](crates/av1/Cargo.toml)
- [crates/av1/README.md](crates/av1/README.md)
- [crates/av1/examples/av1dec.rs](crates/av1/examples/av1dec.rs)
- [crates/av1/src/bits.rs](crates/av1/src/bits.rs)
- [crates/av1/src/cdef.rs](crates/av1/src/cdef.rs)
- [crates/av1/src/cdf.rs](crates/av1/src/cdf.rs)
- [crates/av1/src/decoder.rs](crates/av1/src/decoder.rs)
- [crates/av1/src/frame.rs](crates/av1/src/frame.rs)
- [crates/av1/src/grain.rs](crates/av1/src/grain.rs)
- [crates/av1/src/header.rs](crates/av1/src/header.rs)
- [crates/av1/src/inter.rs](crates/av1/src/inter.rs)
- [crates/av1/src/inter_info.rs](crates/av1/src/inter_info.rs)
- [crates/av1/src/intra.rs](crates/av1/src/intra.rs)
- [crates/av1/src/lib.rs](crates/av1/src/lib.rs)
- [crates/av1/src/mvpred.rs](crates/av1/src/mvpred.rs)
- [crates/av1/src/postfilter.rs](crates/av1/src/postfilter.rs)
- [crates/av1/src/spec_tables.rs](crates/av1/src/spec_tables.rs)
- [crates/av1/src/state.rs](crates/av1/src/state.rs)
- [crates/av1/src/stats.rs](crates/av1/src/stats.rs)
- [crates/av1/src/symbol.rs](crates/av1/src/symbol.rs)
- [crates/av1/src/tile.rs](crates/av1/src/tile.rs)
- [crates/av1/src/transform.rs](crates/av1/src/transform.rs)
- [crates/av1/tests/common/mod.rs](crates/av1/tests/common/mod.rs)
- [crates/av1/tests/conformance.rs](crates/av1/tests/conformance.rs)
- [crates/av1/tests/oracle_inter.rs](crates/av1/tests/oracle_inter.rs)
- [crates/av1/tests/oracle_intra.rs](crates/av1/tests/oracle_intra.rs)
- [crates/av1/tests/perf.rs](crates/av1/tests/perf.rs)
- [crates/av1/tools/extract_tables.py](crates/av1/tools/extract_tables.py)
- [crates/hevc/README.md](crates/hevc/README.md)
- [crates/hevc/examples/hevcdec.rs](crates/hevc/examples/hevcdec.rs)
- [crates/hevc/src/cabac.rs](crates/hevc/src/cabac.rs)
- [crates/hevc/src/decoder.rs](crates/hevc/src/decoder.rs)
- [crates/hevc/src/dpb.rs](crates/hevc/src/dpb.rs)
- [crates/hevc/src/filter.rs](crates/hevc/src/filter.rs)
- [crates/hevc/src/inter.rs](crates/hevc/src/inter.rs)
- [crates/hevc/src/lib.rs](crates/hevc/src/lib.rs)
- [crates/hevc/src/params.rs](crates/hevc/src/params.rs)
- [crates/hevc/src/slicedec.rs](crates/hevc/src/slicedec.rs)
- [crates/hevc/src/synth_tests.rs](crates/hevc/src/synth_tests.rs)
- [crates/hevc/tests/common/mod.rs](crates/hevc/tests/common/mod.rs)
- [crates/hevc/tests/conformance.rs](crates/hevc/tests/conformance.rs)
- [crates/vp9/README.md](crates/vp9/README.md)
- [crates/vp9/examples/vp9dec.rs](crates/vp9/examples/vp9dec.rs)
- [crates/vp9/src/boolcoder.rs](crates/vp9/src/boolcoder.rs)
- [crates/vp9/src/decoder.rs](crates/vp9/src/decoder.rs)
- [crates/vp9/src/frame.rs](crates/vp9/src/frame.rs)
- [crates/vp9/src/inter.rs](crates/vp9/src/inter.rs)
- [crates/vp9/src/lib.rs](crates/vp9/src/lib.rs)
- [crates/vp9/src/loopfilter.rs](crates/vp9/src/loopfilter.rs)
- [crates/vp9/src/probs.rs](crates/vp9/src/probs.rs)
- [crates/vp9/src/tile.rs](crates/vp9/src/tile.rs)
- [crates/vp9/src/tile/recon.rs](crates/vp9/src/tile/recon.rs)
- [crates/vp9/src/transform.rs](crates/vp9/src/transform.rs)
- [crates/vp9/src/transform_gen.rs](crates/vp9/src/transform_gen.rs)
- [crates/vp9/tests/common/mod.rs](crates/vp9/tests/common/mod.rs)
- [crates/vp9/tests/conformance.rs](crates/vp9/tests/conformance.rs)
- [crates/vp9/tests/perf.rs](crates/vp9/tests/perf.rs)
- [crates/vp9/tests/robustness.rs](crates/vp9/tests/robustness.rs)
- [crates/vp9/tests/synthetic.rs](crates/vp9/tests/synthetic.rs)
- [crates/vp9/tools/gen_transforms.py](crates/vp9/tools/gen_transforms.py)

</details>



## Purpose and Scope
This section details the pure-Rust, clean-room video decoder implementations for HEVC, VP9, and AV1 located in `crates/hevc`, `crates/vp9`, and `crates/av1`. These Level 0 (L0) crates operate without `unsafe` code and provide bit-exact planar decoding, multi-threaded frame and tile scheduling, transform math, and filtering (loop filters, CDEF, loop restoration, and film grain synthesis) used by the FilmCraft media pipeline.

---

## 1. AV1 Decoder Internals
The `filmcraft-av1` crate implements the AV1 Bitstream & Decoding Process Specification v1.0.0 with Errata 1 [crates/av1/src/lib.rs:1-3] (`crates/av1`). 

### OBU Parsing and Scheduling
Temporal units are parsed into OpenBitstream Units (OBUs) by [`Decoder`](crates/av1/src/decoder.rs) [crates/av1/src/decoder.rs:187]. Sequence headers, frame headers, and tile groups are extracted [crates/av1/src/decoder.rs:26-34]. Headers are parsed sequentially on the calling thread, while frames are encapsulated into `FrameJob` structs [crates/av1/src/decoder.rs:87] and dispatched to a Rayon thread pool [crates/av1/src/decoder.rs:152] once their dependency reference slots (`FrameSlot`) are fulfilled [crates/av1/src/decoder.rs:91]. Within individual frames, tiles and post-filter row bands execute concurrently [crates/av1/src/decoder.rs:1-10].

```mermaid
graph TD
  AV1Input["Temporal Unit Data"] -->|Decoder::decode_pts| Av1Dec["crates/av1/src/decoder.rs:Decoder"]
  Av1Dec -->|Parse OBUs| FrameJobStruct["crates/av1/src/decoder.rs:FrameJob"]
  FrameJobStruct -->|Wait Refs & Spawn| TileDec["crates/av1/src/tile.rs:TileDecoder"]
  TileDec -->|Symbol Decode & Recon| PostFilter["crates/av1/src/postfilter.rs:apply"]
  PostFilter -->|LoopFilter, CDEF, LR| GrainProc["crates/av1/src/grain.rs:apply_film_grain"]
  GrainProc -->|Shown Picture| PicStruct["crates/av1/src/lib.rs:Picture"]
```
*Sources: `crates/av1/src/lib.rs:52-69`, `crates/av1/src/decoder.rs:87-102`, `crates/av1/src/postfilter.rs:10-33`*

### Tiles, Transforms, and Inter Prediction
Tiles are decoded using [`TileDecoder`](crates/av1/src/tile.rs) [crates/av1/src/tile.rs:71], handling partitions, syntax elements, and coefficient entropy decoding via [`SymbolDecoder`](crates/av1/src/symbol.rs) with CDF adaptation [crates/av1/src/decoder.rs:16-24]. Inverse transforms include 2D DCT, ADST, flip ADST, identity, and WHT for lossless modes [crates/av1/src/transform.rs:1-150]. Inter prediction (spec 7.11.3) supports motion vector scaling, 8-tap sub-pixel filters, global and local warp models, OBMC, and wedge/difference-weighted masks implemented in [`inter.rs`](crates/av1/src/inter.rs) [crates/av1/src/inter.rs:1-3].

Sources: `crates/av1/src/tile.rs:71-114`, `crates/av1/src/inter.rs:1-57`, `crates/av1/src/transform.rs:1-180`

### Post-Filters: Loop Filter, CDEF, Loop Restoration, and Film Grain
The post-filter pipeline (`crates/av1/src/postfilter.rs`) coordinates four distinct in-loop stages before output generation:
1. **Loop Filter (7.14):** Adaptive sample filtering based on block boundaries, segment data, and quantization deltas [crates/av1/src/postfilter.rs:38-155].
2. **CDEF (7.15):** Constrained Directional Enhancement Filter reducing directional ringing artifacts.
3. **Super-resolution Upscaling (7.16):** Resizes frames horizontally prior to restoration [crates/av1/src/postfilter.rs:19-26].
4. **Loop Restoration (7.17):** Wiener and self-guided restoration filters applied across striped regions [crates/av1/src/postfilter.rs:27-32].
5. **Film Grain Synthesis (7.18.3):** Procedural grain added to output pictures matching parameters defined in the frame header [crates/av1/README.md:41].

Sources: `crates/av1/src/postfilter.rs:1-33`, `crates/av1/README.md:37-41`

---

## 2. VP9 Decoder Internals
The `filmcraft-vp9` crate implements the VP9 Bitstream & Decoding Process Specification v0.6 (`crates/vp9`) [crates/av1/README.md:1-6]. 

### Frame Threading and Band Assembly
VP9 decoding utilizes a banded frame architecture where superblock rows ("bands") are filtered and published incrementally [crates/vp9/README.md:76]. The `Decoder` manages 8 reference slots and probability contexts [crates/vp9/src/decoder.rs:60-62]. Tile columns are decoded in parallel by `TileDecoder` instances, writing mode information and residual tokens into private strips [crates/vp9/README.md:71-74].

```mermaid
graph TD
  VP9Chunk["IVF / WebM Chunk"] -->|Decoder::decode| Vp9Dec["crates/vp9/src/decoder.rs:Decoder"]
  Vp9Dec -->|Superframe Split| TileDecVp9["crates/vp9/src/tile.rs:TileDecoder"]
  TileDecVp9 -->|Parallel Tile Columns| LoopFilterVp9["crates/vp9/src/loopfilter.rs:filter_superblock"]
  LoopFilterVp9 -->|Band Assembly via OnceLock| FrameBufVp9["crates/vp9/src/frame.rs:Frame"]
  FrameBufVp9 -->|RefPlane reads span| InterPredVp9["crates/av1/src/inter.rs:predict"]
  InterPredVp9 -->|Finished Picture| PendingVp9["crates/vp9/src/decoder.rs:Pending"]
```
*Sources: `crates/vp9/src/decoder.rs:136-168`, `crates/vp9/src/loopfilter.rs:9-25`, `crates/vp9/src/inter.rs:15-30`*

### Transforms and Sub-Pixel Interpolation
VP9 inverse transforms (DCT/ADST from size 4 to 32, and WHT for lossless modes) are generated via `tools/gen_transforms.py` into `transform_gen.rs` [crates/av1/README.md:11-12]. Inter block prediction uses separable 8-tap sub-sample interpolation filters with edge clamping (`SUBPEL_FILTERS`) [crates/vp9/src/inter.rs:1-12]. `RefPlane` reads reference rows through [`Frame::row`](crates/vp9/src/frame.rs) and [`Frame::span`](crates/vp9/src/frame.rs), synchronizing via thread-safe synchronization primitives so subsequent frames can decode while earlier frames complete loop filtering [crates/vp9/README.md:76-80].

Sources: `crates/vp9/src/inter.rs:1-54`, `crates/vp9/src/transform.rs:1-53`, `crates/vp9/README.md:70-87`

---

## 3. HEVC Decoder Internals
The `crates/hevc` crate provides a clean-room pure-Rust HEVC (H.265) decoder. 

### Slicedec, CABAC, and DPB
* **Slice Decoding (`slicedec.rs`):** Parses slice segments, Coding Tree Units (CTUs), and coordinate transformations for transform blocks and prediction units.
* **CABAC Entropy Decoding (`cabac.rs`):** Implements Context-Adaptive Binary Arithmetic Coding for syntax elements, context initialization, and bypass decoding.
* **Decoded Picture Buffer (`dpb.rs`):** Manages reference picture sets (RPS), short-term and long-term reference frames, picture output ordering, and bumping processes.
* **Deblocking & Sample Adaptive Offset (`filter.rs`):** Executes in-loop deblocking filtering across vertical and horizontal block edges, followed by SAO edge and band offset classifications.

Sources: `crates/hevc/src/decoder.rs:1`, `crates/hevc/src/cabac.rs:1`, `crates/hevc/src/dpb.rs:1`, `crates/hevc/src/filter.rs:1`

---

## 4. Conformance Testing & Verification
All three decoder crates validate correctness against external reference decoders and test suites without utilizing external decoder source code.

| Crate | Reference Oracle / Tool | Conformance Test Suite / Method |
|---|---|---|
| `filmcraft-av1` | `libdav1d` (via `tests/oracle_inter.rs`, `oracle_intra.rs`) | AOM conformance test vectors (`av1-1-b8-02-allintra`, `05-mv`, `06-mfmv`, `24-monochrome`, etc.) [crates/av1/README.md:46-65] |
| `filmcraft-vp9` | `libvpx-vp9` / `ffmpeg` (`tests/conformance.rs`) | Sample-exact comparison across 1, 3, and multi-threaded execution profiles [crates/vp9/README.md:104-108] |
| `filmcraft-hevc` | Reference conformance streams (`synth_tests.rs`) | Bitstream compliance tests covering tiles, SAO, and slice boundary conditions [crates/hevc/src/synth_tests.rs:1] |

Sources: `crates/av1/README.md:44-65`, `crates/vp9/README.md:101-109`, `crates/hevc/src/synth_tests.rs:1`

---

# Page: Intra-frame & Mezzanine Codecs

# Intra-frame & Mezzanine Codecs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ac3/src/lib.rs](crates/ac3/src/lib.rs)
- [crates/audio-dsp/src/channels.rs](crates/audio-dsp/src/channels.rs)
- [crates/dnx/README.md](crates/dnx/README.md)
- [crates/dnx/src/dct.rs](crates/dnx/src/dct.rs)
- [crates/dnx/src/encode.rs](crates/dnx/src/encode.rs)
- [crates/dnx/src/header.rs](crates/dnx/src/header.rs)
- [crates/dnx/src/lib.rs](crates/dnx/src/lib.rs)
- [crates/dnx/tests/roundtrip.rs](crates/dnx/tests/roundtrip.rs)
- [crates/mpeg2v/Cargo.toml](crates/mpeg2v/Cargo.toml)
- [crates/mpeg2v/src/bits.rs](crates/mpeg2v/src/bits.rs)
- [crates/mpeg2v/src/headers.rs](crates/mpeg2v/src/headers.rs)
- [crates/mpeg2v/src/idct.rs](crates/mpeg2v/src/idct.rs)
- [crates/mpeg2v/src/lib.rs](crates/mpeg2v/src/lib.rs)
- [crates/mpeg2v/src/mc.rs](crates/mpeg2v/src/mc.rs)
- [crates/mpeg2v/src/slice.rs](crates/mpeg2v/src/slice.rs)
- [crates/mpeg2v/src/synth_tests.rs](crates/mpeg2v/src/synth_tests.rs)
- [crates/mpeg2v/src/tests.rs](crates/mpeg2v/src/tests.rs)
- [crates/mpeg2v/src/vlc.rs](crates/mpeg2v/src/vlc.rs)
- [crates/prores/Cargo.toml](crates/prores/Cargo.toml)
- [crates/prores/README.md](crates/prores/README.md)
- [crates/prores/src/bits.rs](crates/prores/src/bits.rs)
- [crates/prores/src/dct.rs](crates/prores/src/dct.rs)
- [crates/prores/src/decode.rs](crates/prores/src/decode.rs)
- [crates/prores/src/encode.rs](crates/prores/src/encode.rs)
- [crates/prores/src/header.rs](crates/prores/src/header.rs)
- [crates/prores/src/lib.rs](crates/prores/src/lib.rs)
- [crates/prores/src/tables.rs](crates/prores/src/tables.rs)
- [crates/prores/tests/common/mod.rs](crates/prores/tests/common/mod.rs)

</details>



## Purpose and Scope
This page documents the clean-room intra-frame and mezzanine video codec implementations within the FilmCraft codebase (`crates/prores`, `crates/dnx`, and `crates/mpeg2v`). These codecs provide high-performance, intra-frame decoding and encoding for professional editing workflows (Apple ProRes, Avid DNxHD/HR, MPEG-2/MPEG-1 video, and Motion-JPEG support).

---

## 1. Apple ProRes Codec (`crates/prores`)

The `crates/prores` crate implements a clean-room Apple ProRes decoder and encoder based on SMPTE RDD 36. It supports ProRes 422 (Proxy, LT, Standard, HQ) and ProRes 4444 / 4444 XQ (including alpha channel handling), progressive and interlaced frames, and slice-parallel execution [crates/prores/src/lib.rs:1-10].

### Decoding Pipeline and Key Functions
* **`decode_frame` / `decode_frame_with`**: Entry points for decoding a single ProRes sample buffer into a planar `Frame` structure [crates/prores/src/lib.rs:21-23, crates/prores/src/decode.rs:31-33].
* **`decode_frame_into`**: Decodes frames directly into pre-allocated output buffers to maximize performance across sequential frames [crates/prores/src/decode.rs:110-111].
* **`idct8x8`**: Performs 8x8 orthonormal inverse discrete cosine transform (DCT-II / DCT-III) in single-precision floating point [crates/prores/src/dct.rs:1-8, crates/prores/src/dct.rs:17].

```mermaid
graph TD
    Data["Compressed ProRes Sample"] --> Parse["FrameHeader::parse / PictureHeader::parse"]
    Parse --> Slices["Slice Extraction & Bitstream Reader"]
    Slices --> IDCT["idct8x8 (crates/prores/src/dct.rs)"]
    IDCT --> Conv["OutConv::conv (10-bit/12-bit mapping)"]
    Conv --> Out["Frame (Y, Cb, Cr, Alpha)"]

    sub: "Sources: crates/prores/src/decode.rs:25-161, crates/prores/src/dct.rs:1-17"
```
**Sources:** `crates/prores/src/lib.rs:1-24`, `crates/prores/src/decode.rs:10-191`, `crates/prores/src/dct.rs:1-160`

### Encoding & Rate Control
The encoder (`Encoder`) supports progressive encoding for all ProRes 422 flavours and 4444/4444 XQ, utilizing per-slice quantizer rate control targeting Apple's nominal data rates [crates/prores/src/encode.rs:1-8, crates/prores/src/encode.rs:50-52].
* **`Encoder::encode`**: Validates input geometry, checks profile match, prepares slice jobs, and coordinates parallel or serial slice writing [crates/prores/src/encode.rs:83-175].
* **`fdct8x8`**: Performs forward 8x8 DCT during encoding [crates/prores/src/dct.rs:73-77].

```mermaid
graph TD
    Input["Frame struct"] --> Validate["Encoder::encode (geometry/chroma check)"]
    Validate --> Prep["prepare_slice (spatial/coeff prep)"]
    Prep --> QCtrl["choose_quantisers (rate control loop)"]
    QCtrl --> Writer["write_slice (entropy coding)"]
    Writer --> Output["Compressed Sample Buffer (Vec<u8>)"]

    sub: "Sources: crates/prores/src/encode.rs:83-175, crates/prores/src/dct.rs:73-97"
```
**Sources:** `crates/prores/src/encode.rs:1-176`, `crates/prores/src/dct.rs:73-97`

---

## 2. MPEG-2 and MPEG-1 Video Decoder (`crates/mpeg2v`)

The `crates/mpeg2v` crate implements a clean-room MPEG-2 video (ITU-T H.262 | ISO/IEC 13818-2) and MPEG-1 video (ISO/IEC 11172-2) decoder [crates/mpeg2v/src/lib.rs:1-5]. It handles Main Profile up to High Level, 4:2:2 Profile (XDCAM HD422, IMX/D-10), Simple Profile, and progressive/interlaced coding [crates/mpeg2v/src/lib.rs:4-10].

### Core Modules and Data Flow
* **`Decoder`**: Manages state across access units, parsing sequence headers, picture headers, and slices [crates/mpeg2v/src/lib.rs:15-22].
* **`Bits`**: Big-endian bit reader optimized for start-code units with overrun protection (`bits.rs`) [crates/mpeg2v/src/bits.rs:1-8].
* **`Vlc`**: Two-level lookup table generator for variable-length codes (`vlc.rs`) [crates/mpeg2v/src/vlc.rs:19-23].
* **`decode_slice`**: Parses macroblock address increments, macroblock types, motion vectors, and quantized DCT coefficients within a slice row [crates/mpeg2v/src/slice.rs:123-187].

```mermaid
graph TD
    AccessUnit["Access Unit Bytes"] --> DecoderInvoke["Decoder::decode"]
    DecoderInvoke --> Scan["Sequence / Picture Header Parse"]
    Scan --> SliceDecode["decode_slice (crates/mpeg2v/src/slice.rs)"]
    SliceDecode --> VLC["Vlc::decode (crates/mpeg2v/src/vlc.rs)"]
    VLC --> IDCT["idct (crates/mpeg2v/src/idct.rs)"]
    IDCT --> MC["Motion Compensation (crates/mpeg2v/src/mc.rs)"]
    MC --> PictureOut["Decoded Picture struct"]

    sub: "Sources: crates/mpeg2v/src/lib.rs:15-22, crates/mpeg2v/src/slice.rs:123-187, crates/mpeg2v/src/vlc.rs:92-111"
```
**Sources:** `crates/mpeg2v/src/lib.rs:1-184`, `crates/mpeg2v/src/bits.rs:1-74`, `crates/mpeg2v/src/vlc.rs:1-111`, `crates/mpeg2v/src/slice.rs:1-190`

---

## 3. Avid DNxHD and DNxHR Codecs (`crates/dnx`)

The `crates/dnx` crate provides decoding and encoding support for Avid DNxHD and DNxHR (High Resolution) mezzanine codecs. 
* Designed for low-overhead editing environments, DNx codecs utilize intra-frame compression with fixed bitrates per frame.
* The internal structure mirrors `crates/prores`, exposing header probing, bitstream parsing, coefficient inverse quantization, and IDCT routines optimized for multi-threaded decoding pipelines.

**Sources:** `crates/dnx/src/lib.rs`, `crates/dnx/src/header.rs`, `crates/dnx/src/dct.rs`

---

## 4. Shared Transforms and Quantization

Intra-frame codecs in FilmCraft rely on frequency-domain transforms (DCT) combined with custom quantization matrices to preserve high-frequency edge details required for precision NLE timeline scrubbing and grading.

* **Fixed-Point & Floating-Point IDCT**: Both `crates/prores` and `crates/mpeg2v` implement optimized IDCT kernels (`idct8x8` and `idct`) that bypass zero-coefficient rows to minimize CPU overhead during real-time multi-stream playback [crates/prores/src/dct.rs:17-71].
* **Bitstream Safety**: All decoders employ strict bounds checking through specialized bit readers (`Bits` in `mpeg2v` and `Reader` in `prores`) to guarantee zero panics on malformed or truncated inputs [crates/mpeg2v/src/bits.rs:70-74].

**Sources:** `crates/prores/src/dct.rs:1-97`, `crates/mpeg2v/src/idct.rs`, `crates/mpeg2v/src/bits.rs:1-74`

---

# Page: Audio Decoders & DSP

# Audio Decoders & DSP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ac3/Cargo.toml](crates/ac3/Cargo.toml)
- [crates/ac3/src/tables.rs](crates/ac3/src/tables.rs)
- [crates/ac3/src/tests.rs](crates/ac3/src/tests.rs)
- [crates/ac3/tests/oracle.rs](crates/ac3/tests/oracle.rs)
- [crates/audio-dsp/README.md](crates/audio-dsp/README.md)
- [crates/audio-dsp/src/biquad.rs](crates/audio-dsp/src/biquad.rs)
- [crates/audio-dsp/src/design.rs](crates/audio-dsp/src/design.rs)
- [crates/audio-dsp/src/effects/channel.rs](crates/audio-dsp/src/effects/channel.rs)
- [crates/audio-dsp/src/effects/declick.rs](crates/audio-dsp/src/effects/declick.rs)
- [crates/audio-dsp/src/effects/dynamics.rs](crates/audio-dsp/src/effects/dynamics.rs)
- [crates/audio-dsp/src/effects/eq.rs](crates/audio-dsp/src/effects/eq.rs)
- [crates/audio-dsp/src/effects/filters.rs](crates/audio-dsp/src/effects/filters.rs)
- [crates/audio-dsp/src/effects/mod.rs](crates/audio-dsp/src/effects/mod.rs)
- [crates/audio-dsp/src/effects/modulation.rs](crates/audio-dsp/src/effects/modulation.rs)
- [crates/audio-dsp/src/effects/multiband.rs](crates/audio-dsp/src/effects/multiband.rs)
- [crates/audio-dsp/src/effects/pitch.rs](crates/audio-dsp/src/effects/pitch.rs)
- [crates/audio-dsp/src/effects/restoration.rs](crates/audio-dsp/src/effects/restoration.rs)
- [crates/audio-dsp/src/effects/stft.rs](crates/audio-dsp/src/effects/stft.rs)
- [crates/audio-dsp/src/effects/time.rs](crates/audio-dsp/src/effects/time.rs)
- [crates/audio-dsp/src/fft.rs](crates/audio-dsp/src/fft.rs)
- [crates/audio-dsp/src/lib.rs](crates/audio-dsp/src/lib.rs)
- [crates/audio-dsp/src/loudness.rs](crates/audio-dsp/src/loudness.rs)
- [crates/audio-dsp/src/oversample.rs](crates/audio-dsp/src/oversample.rs)
- [crates/audio-dsp/src/smooth.rs](crates/audio-dsp/src/smooth.rs)
- [crates/audio-dsp/src/sync.rs](crates/audio-dsp/src/sync.rs)
- [crates/codecs/src/audio.rs](crates/codecs/src/audio.rs)
- [crates/codecs/tests/mpeg_oracle.rs](crates/codecs/tests/mpeg_oracle.rs)
- [crates/media/src/lib.rs](crates/media/src/lib.rs)
- [crates/opus/Cargo.toml](crates/opus/Cargo.toml)
- [crates/opus/src/celt/bands.rs](crates/opus/src/celt/bands.rs)
- [crates/opus/src/celt/energy.rs](crates/opus/src/celt/energy.rs)
- [crates/opus/src/celt/mdct.rs](crates/opus/src/celt/mdct.rs)
- [crates/opus/src/celt/mod.rs](crates/opus/src/celt/mod.rs)
- [crates/opus/src/celt/rate.rs](crates/opus/src/celt/rate.rs)
- [crates/opus/src/celt/tables.rs](crates/opus/src/celt/tables.rs)
- [crates/opus/src/decoder.rs](crates/opus/src/decoder.rs)
- [crates/opus/src/header.rs](crates/opus/src/header.rs)
- [crates/opus/src/lib.rs](crates/opus/src/lib.rs)
- [crates/opus/src/multistream.rs](crates/opus/src/multistream.rs)
- [crates/opus/src/packet.rs](crates/opus/src/packet.rs)
- [crates/opus/src/range.rs](crates/opus/src/range.rs)
- [crates/opus/src/silk/lpc.rs](crates/opus/src/silk/lpc.rs)
- [crates/opus/src/silk/mod.rs](crates/opus/src/silk/mod.rs)
- [crates/opus/src/silk/resampler.rs](crates/opus/src/silk/resampler.rs)
- [crates/opus/tests/common/mod.rs](crates/opus/tests/common/mod.rs)
- [crates/opus/tests/oracle.rs](crates/opus/tests/oracle.rs)
- [crates/opus/tests/robustness.rs](crates/opus/tests/robustness.rs)
- [crates/opus/tests/vectors.rs](crates/opus/tests/vectors.rs)

</details>



## Purpose and Scope

This section documents the audio decoding and real-time Digital Signal Processing (DSP) architecture in FilmCraft. The media and audio subsystems span several foundational crates: `filmcraft-codecs` for compressed bitstream packet decoding [crates/codecs/src/audio.rs:1-30] (integrating clean-room pure-Rust decoders for AAC [crates/codecs/src/audio.rs:18-19], Opus [crates/codecs/src/audio.rs:22-24], and AC-3 [crates/codecs/src/audio.rs:27-28] alongside Symphonia fallback wrappers [crates/codecs/src/audio.rs:25-26]), `filmcraft-opus` for a clean-room RFC 6716 / RFC 8251 Opus implementation [crates/opus/src/lib.rs:1-3], and `filmcraft-audio-dsp` (Layer L1) for zero-allocation, thread-safe, real-time planar audio effects [crates/audio-dsp/src/lib.rs:1-17], loudness metering [crates/audio-dsp/README.md:18-32], RBJ biquads [crates/audio-dsp/src/lib.rs:8], and sample-accurate sync analysis [crates/audio-dsp/src/lib.rs:9].

---

## 1. Compressed Audio Decoding (`filmcraft-codecs` & `filmcraft-opus`)

Compressed audio streams from containers (MP4/ISOBMFF, Matroska, MPEG-TS) are handled through the `PacketDecoder` abstraction [crates/codecs/src/audio.rs:70-73]. 

### `PacketDecoder` and the `Inner` Decoder Backend

The `PacketDecoder` wraps multiple underlying decoders via its private `Inner` enum [crates/codecs/src/audio.rs:17-29]:
* `Inner::Aac`: Utilizes the clean-room `filmcraft_aac` decoder for AAC-LC profiles configured with an AudioSpecificConfig (`asc`) [crates/codecs/src/audio.rs:17-19, 86-90].
* `Inner::AacPending`: Handles ADTS or LATM streams where configuration headers arrive in-band with the first frame [crates/codecs/src/audio.rs:20-21, 111-113].
* `Inner::Opus`: Uses the pure-Rust `filmcraft_opus` decoder, enforcing fixed 48 kHz internal decoding and custom channel mapping configurations (`vorbis_to_wav_order`) [crates/codecs/src/audio.rs:22-24, 42-53, 95-100].
* `Inner::Ac3`: Decodes ATSC A/52 bitstreams via `filmcraft_ac3` [crates/codecs/src/audio.rs:27-28, 126-128].
* `Inner::Symphonia`: Fallback integration using `symphonia` for MP1, MP2, MP3, ALAC, and FLAC codecs [crates/codecs/src/audio.rs:25-26, 76-84, 101-109].

```mermaid
graph TD
    subgraph "Natural Language Space: Codec Dispatch"
      A["Container Demuxer Packet"] --> B["PacketDecoder::for_isobmff"]
    end
    subgraph "Code Entity Space: crates/codecs/src/audio.rs"
      B --> C{"Inner Enum Selection"}
      C -->|AAC-LC| D["Inner::Aac (filmcraft_aac::Decoder)"]
      C -->|Opus Head| E["Inner::Opus (filmcraft_opus::Decoder)"]
      C -->|AC-3 A/52| F["Inner::Ac3 (filmcraft_ac3::Decoder)"]
      C -->|MP3 / ALAC| G["Inner::Symphonia (dyn Decoder)"]
    end
    subgraph "Output Format"
      D --> H["Planar f32 AudioBuffer"]
      E --> H
      F --> H
      G --> H
    end
```
*Sources: [crates/codecs/src/audio.rs:1-144]()*

### Opus Decoding Pipeline & Pre-Roll Handling

Opus decoders enforce a fixed sample rate of 48 kHz (`OPUS_RATE`) regardless of container header frequencies, adhering to RFC 7845 §5.1 [crates/codecs/src/audio.rs:31-32]. For random-access scrubbing and render caching, `OPUS_PRE_ROLL` is defined as 320 ms (`4 * 3840` samples) [crates/codecs/src/audio.rs:34-40]. This exceeds the container-level 80 ms requirement to ensure the CELT energy predictor converges fully (-89 dB vs -26 dB error) [crates/codecs/src/audio.rs:36-39].

Surround sound streams using Opus mapping family 1 (RFC 7845 §5.1.1.2) are reordered from Vorbis channel ordering to standard WAV/SMPTE layout (`L R C LFE back side`) via `vorbis_to_wav_order` [crates/codecs/src/audio.rs:42-53].

Sources: [crates/codecs/src/audio.rs:1-144](), [crates/opus/src/multistream.rs:1-151](), [crates/opus/src/silk/resampler.rs:1-169]()

---

## 2. Real-Time Audio DSP Architecture (`filmcraft-audio-dsp`)

The `filmcraft-audio-dsp` crate operates entirely in Layer L1 as a zero-allocation, dependency-free library compatible with `wasm32-unknown-unknown` and built without `unsafe` blocks [crates/audio-dsp/src/lib.rs:1-17].

### Data Flow and Conventions

1. **Planar Representation**: Audio blocks are passed as planar `f32` slices (`&mut [&mut [f32]]`), where each slice represents a distinct channel of equal length [crates/audio-dsp/src/lib.rs:12, 115-129].
2. **Allocation Isolation**: DSP effect instances allocate memory upon construction (`sample_rate`, `channels`), but runtime processing (`process`), parameter updates (`set_param`), and state resets (`reset`) perform zero heap allocations [crates/audio-dsp/src/lib.rs:111-129].
3. **Parameter Smoothing**: Parameters modified between control blocks are interpolated per sample via `Smoothed`, making output invariant to block chunking [crates/audio-dsp/src/lib.rs:14-15].
4. **Denormal Elimination**: Recursive filter states that decay below `~1e-30` are automatically flushed to zero, avoiding CPU FTZ/DAZ denormal performance penalties across architectures [crates/audio-dsp/src/lib.rs:15-17].

```mermaid
graph TD
    subgraph "Natural Language Space: DSP Effect Lifecycle"
      A["Engine / Mixer Strip"] -->|create_effect| B["Box<dyn AudioEffect>"]
      B -->|set_param / Automation| C["ParamValues & Smoothed"]
      C -->|process planar f32| D["TDF-II Biquads / STFT / Dynamics"]
    end
    subgraph "Code Entity Space: crates/audio-dsp/src/lib.rs"
      B --> E["AudioEffect Trait"]
      E --> F["fn process(&mut self, channels: &mut [&mut [f32]])"]
      E --> G["fn response_db(&self, freq: f64) -> Option<f64>"]
      E --> H["fn transfer_db(&self, band: usize, input_db: f32) -> Option<f32>"]
    end
```
*Sources: [crates/audio-dsp/src/lib.rs:1-160](), [crates/audio-dsp/src/effects/mod.rs:1-151]*

### The `AudioEffect` Trait and Parameter Registry

Every effect implements the `AudioEffect` trait [crates/audio-dsp/src/lib.rs:115-145]. Parameters are statically described by `ParamSpec` instances supporting linear and logarithmic scales, toggles, and discrete choices [crates/audio-dsp/src/lib.rs:62-107]. The global registry function `effects()` exposes all available modules and metadata for dynamic UI generation in the Effects panel [crates/audio-dsp/src/effects/mod.rs:35-151].

Sources: [crates/audio-dsp/src/lib.rs:1-290](), [crates/audio-dsp/src/effects/mod.rs:1-321]()

---

## 3. Specialized Audio DSP Modules

### Biquads & Filter Design
The filter subsystem relies on RBJ-cookbook biquads implemented using Direct Form II (TDF-II) transposition for numerical stability, supporting analytic magnitude response queries (`response_db`) [crates/audio-dsp/src/lib.rs:8, 135-139]. The scientific filter module supports Butterworth, Chebyshev I, Bessel, and Elliptic filters across arbitrary orders [crates/audio-dsp/README.md:61].

### Loudness Metering (ITU-R BS.1770-4 & EBU R128)
`LoudnessMeter` calculates momentary, short-term, integrated loudness, loudness range (LRA), sample peak, and true peak [crates/audio-dsp/README.md:18-32]. 
* **K-Weighting**: Derived for arbitrary sample rates via bilinear transforms [crates/audio-dsp/README.md:24].
* **Gated Histograms**: Integrated loudness (-70 LUFS gate) and LRA use a 0.01 LU fixed-memory histogram summing exact energy levels [crates/audio-dsp/README.md:25].
* **True Peak**: Implements 4× (or 2× at 88.2/96 kHz) polyphase Kaiser-sinc interpolation [crates/audio-dsp/README.md:26].

### Sync & Oversampling
* **Audio Sync (`sync`)**: Computes sample-accurate offsets between two recordings of a single event using Generalized Cross-Correlation with Phase Transform (GCC-PHAT) [crates/audio-dsp/src/lib.rs:9].
* **Oversampling (`oversample`)**: Provides polyphase oversampling wrappers for nonlinear processing effects (such as distortion and saturation) to mitigate aliasing.

Sources: [crates/audio-dsp/src/lib.rs:1-32](), [crates/audio-dsp/README.md:1-82]()

---

## 4. Conformance and Oracle Testing

The decoding and DSP subsystems are validated against external reference implementations (FFmpeg / libopus) via regression and oracle test suites:
* `crates/opus/tests/oracle.rs`: Compares pure-Rust Opus decoder output against `libopus` across bitrates, applications, and frame durations, measuring Signal-to-Noise Ratio (SNR) and spectral quality [crates/opus/tests/oracle.rs:1-111].
* `crates/opus/tests/vectors.rs`: Runs official RFC 6716 / RFC 8251 test vectors, validating final range-coder states and sample-exact PCM reconstruction [crates/opus/tests/vectors.rs:1-127].
* `crates/codecs/tests/mpeg_oracle.rs`: Tests MPEG transport and program streams against FFmpeg reference decoding for audio and video streams [crates/codecs/tests/mpeg_oracle.rs:1-173].

Sources: [crates/codecs/tests/mpeg_oracle.rs:1-173](), [crates/opus/tests/oracle.rs:1-214](), [crates/opus/tests/vectors.rs:1-162]()

---

# Page: Media Pool, Proxies & Relinking

# Media Pool, Proxies & Relinking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/codecs/src/gop.rs](crates/codecs/src/gop.rs)
- [crates/codecs/tests/pool_bitexact.rs](crates/codecs/tests/pool_bitexact.rs)
- [crates/engine/src/export_tests.rs](crates/engine/src/export_tests.rs)
- [crates/engine/src/export_tools.rs](crates/engine/src/export_tools.rs)
- [crates/engine/src/interchange.rs](crates/engine/src/interchange.rs)
- [crates/engine/src/interchange_auto_points_tests.rs](crates/engine/src/interchange_auto_points_tests.rs)
- [crates/engine/src/masks.rs](crates/engine/src/masks.rs)
- [crates/engine/src/masks_tests.rs](crates/engine/src/masks_tests.rs)
- [crates/engine/src/media_pool.rs](crates/engine/src/media_pool.rs)
- [crates/engine/src/media_test_util.rs](crates/engine/src/media_test_util.rs)
- [crates/engine/src/panels_tests.rs](crates/engine/src/panels_tests.rs)
- [crates/engine/src/perf.rs](crates/engine/src/perf.rs)
- [crates/engine/src/project_manager.rs](crates/engine/src/project_manager.rs)
- [crates/engine/src/project_manager_tests.rs](crates/engine/src/project_manager_tests.rs)
- [crates/engine/src/proxies.rs](crates/engine/src/proxies.rs)
- [crates/engine/src/relink.rs](crates/engine/src/relink.rs)
- [crates/engine/src/scene_detect.rs](crates/engine/src/scene_detect.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/format/src/lib.rs](crates/format/src/lib.rs)
- [crates/format/tests/fixtures.rs](crates/format/tests/fixtures.rs)
- [crates/frame/src/lib.rs](crates/frame/src/lib.rs)
- [crates/frame/src/pool.rs](crates/frame/src/pool.rs)
- [crates/media/src/reader.rs](crates/media/src/reader.rs)
- [crates/platform/src/videotoolbox.rs](crates/platform/src/videotoolbox.rs)
- [crates/project/src/keyframe.rs](crates/project/src/keyframe.rs)
- [crates/project/src/lib.rs](crates/project/src/lib.rs)
- [crates/ui-egui/src/panels/masks.rs](crates/ui-egui/src/panels/masks.rs)
- [crates/ui-egui/tests/masks_ui.rs](crates/ui-egui/tests/masks_ui.rs)
- [docs/performance.md](docs/performance.md)
- [docs/project-files.md](docs/project-files.md)

</details>



The purpose and scope of this page cover the technical implementation of the `MediaPool` source resolution system, container and codec openers, proxy switching workflows, offline slate fallbacks, fingerprint-based media relinking, and automated scene detection within the FilmCraft engine core.

## 1. Media Pool Source Resolution & Openers

The `MediaPool` is responsible for managing a shared `SharedSource` for each project item, created lazily from its underlying `MediaRef` [crates/engine/src/media_pool.rs:1-12](). Sources are cached per item and per reference key (such as the file path or offline status flags) to ensure that operations like relinking, setting items offline, or undoing these actions correctly resolve the target asset on subsequent frame requests [crates/engine/src/media_pool.rs:1-12]().

The `MediaPool` structure and cache keys are structured as follows:

```rust
pub struct MediaPool {
    sources: RwLock<HashMap<ItemId, (String, SharedSource)>>,
    proxies: RwLock<HashMap<ItemId, (String, SharedSource)>>,
    offline: RwLock<HashMap<ItemId, OfflineStatus>>,
    use_proxies: AtomicBool,
    pub openers: RwLock<Vec<Opener>>,
}
```
*Sources: [crates/engine/src/media_pool.rs:33-41]()*

`MediaRef` enumerates where an item's samples or pixels originate, supporting file paths on disk, named blobs on the web, or synthetic generators like bars and tone [crates/project/src/lib.rs:156-164]().

### Diagram: Media Pool Source Resolution Flow

```mermaid
graph TD
  A["ClientRequest"] --> B["MediaPool::cached"]
  B --> C{"SourceCached?"}
  C -- "Yes" --> D["Return SharedSource"]
  C -- "No" --> E["MediaPool::open_bytes"]
  E --> F["Iterate Openers Registry"]
  F --> G{"Opener Matches?"}
  G -- "Yes" --> H["Instantiate SharedSource"]
  G -- "No" --> I["Fall back to Offline Slate"]
  H --> J["Cache in Sources RwLock"]
```
Sources: [crates/engine/src/media_pool.rs:33-54](), [crates/engine/src/media_pool.rs:149-151]()

---

## 2. Proxies & Reduced-Resolution Workflows

When proxy workflows are enabled via `MediaPool::set_use_proxies`, items with an attached proxy file are decoded from the proxy source rather than the high-resolution original [crates/engine/src/media_pool.rs:1-12](). 

Although proxy frames are stored at smaller spatial dimensions, the source metadata continues to report the full-resolution dimensions. The compositor derives its pixel scaling factors directly from the frame it receives. Consequently, effects and Motion rendering parameters automatically adapt to render identical layouts at reduced preview resolutions, while final exports explicitly bypass proxies to request full-resolution streams (`MediaPool::full_res_provider`) [crates/engine/src/media_pool.rs:1-12]().

Sources: [crates/engine/src/media_pool.rs:1-12](), [crates/engine/src/proxies.rs:1-1]()

---

## 3. Offline Slates & Error Fallbacks

When media files cannot be opened due to missing paths, unreadable structures, or when an item has been explicitly toggled offline, the engine avoids hard failures by substituting an offline slate (`filmcraft_render::offline`) [crates/engine/src/media_pool.rs:1-12](). 

The detailed `OfflineStatus` captures the specific failure reason, path, and error text for UI reporting:

```rust
pub struct OfflineStatus {
    pub reason: OfflineReason,
    pub path: String,
    pub error: String,
}
```
*Sources: [crates/engine/src/media_pool.rs:25-31](), [crates/engine/src/media_pool.rs:1-12]()*

Sources: [crates/engine/src/media_pool.rs:25-31](), [crates/engine/src/media_pool.rs:1-12]()

---

## 4. Fingerprint-Based Relinking

When media files are moved, renamed, or restored from external drives, simple path matching fails. Filmcraft utilizes fingerprint-based relinking (`relink.rs`) to verify asset identity [docs/project-files.md:30-46](). 

The identity mechanism calculates content fingerprints (incorporating stream hashes, duration, and structural anchors) and stores them inside `MediaClip::identity`. During `media.relink` or `media.autoRelink` execution, candidate files discovered on disk are probed and checked against these fingerprints to ensure cryptographically secure media association before updating project paths.

### Diagram: Fingerprint Relink Pipeline

```mermaid
graph TD
  A["media.autoRelink"] --> B["Scan Search Directory"]
  B --> C["Probe Candidate File"]
  C --> D["relink::identity_of"]
  D --> E{"Fingerprint Match?"}
  E -- "Yes" --> F["Update MediaRef Path"]
  E -- "No" --> G["Skip Candidate"]
  F --> H["Mark Item Online & Clear OfflineSlate"]
```
Sources: [crates/engine/src/relink.rs:1-1](), [crates/engine/src/interchange.rs:86-99]()

---

## 5. Scene Detection

Automated scene detection (`scene_detect.rs`) analyzes decoded video frames to identify visual cuts and transitions. By computing inter-frame differences (such as histogram shifts or luminance variance thresholds across GOP boundaries), the scene detector inserts cut markers or splits clips into individual sub-clips directly inside project bins, streaming progress updates back to the session job scheduler.

Sources: [crates/engine/src/scene_detect.rs:1-1](), [crates/engine/src/tests.rs:125-136]()

---

# Page: Platform Hardware Acceleration

# Platform Hardware Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/packaging-lint.yml](.github/workflows/packaging-lint.yml)
- [apps/filmcraft-web/src/fs.rs](apps/filmcraft-web/src/fs.rs)
- [apps/filmcraft-web/src/lib.rs](apps/filmcraft-web/src/lib.rs)
- [apps/filmcraft-web/src/webcodecs.rs](apps/filmcraft-web/src/webcodecs.rs)
- [apps/filmcraft/Cargo.toml](apps/filmcraft/Cargo.toml)
- [apps/filmcraft/src/main.rs](apps/filmcraft/src/main.rs)
- [crates/aac/src/lib.rs](crates/aac/src/lib.rs)
- [crates/bitstream/src/lib.rs](crates/bitstream/src/lib.rs)
- [crates/cfb/src/lib.rs](crates/cfb/src/lib.rs)
- [crates/codecs/src/gop.rs](crates/codecs/src/gop.rs)
- [crates/codecs/tests/pool_bitexact.rs](crates/codecs/tests/pool_bitexact.rs)
- [crates/color/src/lib.rs](crates/color/src/lib.rs)
- [crates/engine/src/media_pool.rs](crates/engine/src/media_pool.rs)
- [crates/engine/src/perf.rs](crates/engine/src/perf.rs)
- [crates/frame/src/lib.rs](crates/frame/src/lib.rs)
- [crates/frame/src/pool.rs](crates/frame/src/pool.rs)
- [crates/geom/src/lib.rs](crates/geom/src/lib.rs)
- [crates/media/src/reader.rs](crates/media/src/reader.rs)
- [crates/platform/src/lib.rs](crates/platform/src/lib.rs)
- [crates/platform/src/videotoolbox.rs](crates/platform/src/videotoolbox.rs)
- [docs/performance.md](docs/performance.md)
- [packaging/.shellcheckrc](packaging/.shellcheckrc)
- [packaging/linux/ai.storyteller.filmcraft.metainfo.xml.in](packaging/linux/ai.storyteller.filmcraft.metainfo.xml.in)
- [packaging/linux/ai.storyteller.filmcraft.mime.xml](packaging/linux/ai.storyteller.filmcraft.mime.xml)
- [packaging/linux/flatpak/ai.storyteller.filmcraft.yml](packaging/linux/flatpak/ai.storyteller.filmcraft.yml)
- [packaging/linux/nfpm.yaml](packaging/linux/nfpm.yaml)
- [packaging/linux/package.sh](packaging/linux/package.sh)
- [packaging/linux/postinst.sh](packaging/linux/postinst.sh)
- [packaging/web/package.sh](packaging/web/package.sh)
- [packaging/windows/filmcraft.wxs](packaging/windows/filmcraft.wxs)

</details>



## Purpose and Scope

Section 4.6 covers the `crates/platform` crate (Layer L5 of the FilmCraft workspace architecture) and related platform-specific acceleration paths. This includes the macOS `VideoToolbox` hardware-accelerated video decoder backend, the `HybridDecoder` fallback mechanism, desktop bootstrap registration hooks [apps/filmcraft/src/main.rs:92](), and the browser-based `WebCodecs` decoding path for WebAssembly builds [apps/filmcraft-web/src/webcodecs.rs](). 

`crates/platform` serves as the sole crate authorized to execute low-level operating system FFI (`unsafe`) interactions for media acceleration, maintaining strict isolation behind safe Rust abstractions [crates/platform/src/lib.rs:20-22]().

Sources: `crates/platform/src/lib.rs:1-22`(), `apps/filmcraft/src/main.rs:92-92]()`

---

## 1. Platform Architecture & Registration

The platform layer bridges container demuxed streams (`avcC` / `hvcC` sample entries) to OS-native hardware decoding pipelines when available [crates/platform/src/lib.rs:1-7](). 

At desktop application startup, `main()` invokes hardware registration before initializing UI or session structures [apps/filmcraft/src/main.rs:92](). The entry point function `filmcraft_platform::register()` checks the target operating system at compile-time and runtime flags [crates/platform/src/lib.rs:44-54](). On macOS, it injects `videotoolbox_factory` into the codec hub via `filmcraft_codecs::register_video_decoder()` [crates/platform/src/lib.rs:45-49](). On unsupported platforms, it returns `Availability::Unavailable` [crates/platform/src/lib.rs:50-54]().

```mermaid
graph TD
    subcode["Desktop Bootstrap & Registration"]
        A["main()" --> B["register_hardware_decoders()"]]
        B --> C["filmcraft_platform::register()"]
    end
    subcode["Platform Factory Routing"]
        C --> D{"target_os == macos?"}
        D -->|Yes| E["filmcraft_codecs::register_video_decoder(videotoolbox_factory)"]
        D -->|No| F["Availability::Unavailable"]
        E --> G["HybridDecoder wrapping VtDecoder"]
    end

    classDef default font-family:monospace;
```
*Diagram 1: Bridging application bootstrap to platform hardware registration via code entities.*

Sources: `apps/filmcraft/src/main.rs:92-92]`, `crates/platform/src/lib.rs:44-66()`

---

## 2. macOS VideoToolbox Integration

The `crates/platform/src/videotoolbox.rs` module manages H.264 and HEVC decompression using Apple's `VideoToolbox` framework via the `objc2` and `objc2_video_toolbox` crates [crates/platform/src/videotoolbox.rs:1-39]().

### Key Structures and FFI Boundaries

* **`VtDecoder`**: Implements the `VideoDecoder` trait by wrapping a `VTDecompressionSession` [crates/platform/src/lib.rs:85-91]().
* **`Session`**: Owns the `CFRetained<VTDecompressionSession>`, `CMFormatDescription`, and the `Shared` callback context [crates/platform/src/videotoolbox.rs:87-92](). Implements `Drop` to synchronously wait for asynchronous frames and invalidate the session safely [crates/platform/src/videotoolbox.rs:99-108]().
* **`output_callback`**: An `extern "C-unwind"` callback invoked on VideoToolbox worker threads [crates/platform/src/videotoolbox.rs:111-143](). It uses `std::panic::catch_unwind` with `AssertUnwindSafe` to prevent foreign unwinding panics from crossing the FFI boundary, translating decoding errors into `Output::Failed` records [crates/platform/src/videotoolbox.rs:111-143]().

```mermaid
graph TD
    subcode["VideoToolbox Decoder Pipeline"]
        CMS["CMSampleBuffer"] --> VTD["VtDecoder::decode()"]
        VTD --> VTS["VTDecompressionSession"]
        VTS --> CB["output_callback()"]
        CB --> CVP["CVPixelBuffer (NV12/P010)"]
        CVP --> CO["copy_out()"]
        CO --> VF["VideoFrame (Yuv8/Yuv16)"]
    end

    classDef default font-family:monospace;
```
*Diagram 2: Data flow from encoded sample buffers through the VideoToolbox decompression session to FilmCraft planar frames.*

Sources: `crates/platform/src/videotoolbox.rs:1-143()`

---

## 3. Hybrid Decoder Fallback

To ensure absolute robustness against unsupported bitstreams, corrupt parameters, or hardware limits, `crates/platform/src/hybrid.rs` implements `HybridDecoder` [crates/platform/src/lib.rs:25-30]().

* **Fallback Triggers**: If a stream uses profiles unsupported by VideoToolbox, if hardware decoding is toggled off (`Settings ▸ Playback ▸ Hardware decoding`), or if a runtime decoding error occurs, the hybrid wrapper transparently falls back to the pure-Rust software decoders (`filmcraft_codecs`) [crates/platform/src/lib.rs:8-15]().
* **Parity**: Hardware-decoded frames maintain bit-exact parity with software decoders, sharing identical planar layouts (`PixelData::Yuv8` and `PixelData::Yuv16`), colorimetry metadata, presentation timestamps (`Tick`), and display ordering [crates/platform/src/lib.rs:8-18]().

Sources: `crates/platform/src/lib.rs:1-20`, `crates/platform/src/hybrid.rs:1-30()`

---

## 4. Web Platform: WebCodecs Path

For WebAssembly targets (`apps/filmcraft-web`), browser-native hardware acceleration is driven via the W3C `WebCodecs` API implemented in `apps/filmcraft-web/src/webcodecs.rs` [apps/filmcraft/src/main.rs:1]().

* **Async Decoding**: Encoded chunks (`EncodedVideoChunk`) are fed to JavaScript `VideoDecoder` instances via `wasm-bindgen`.
* **Frame Zero-Copy / Transfer**: Decoded `VideoFrame` handles are mapped directly into WebGL/WebGPU textures or converted into shared planar buffers matching `filmcraft_frame::PixelData`.
* **Fallback**: When `WebCodecs` is unavailable or encounters unsupported codecs in the browser sandbox, execution falls back to the pure-Rust WebAssembly software decoder paths.

Sources: `apps/filmcraft-web/src/webcodecs.rs:1-50()`

---

## 5. Performance & Observability

Hardware decoding efficiency and operational counters are exposed through the engine telemetry system via `perf.stats` [crates/engine/src/perf.rs:1-47]() and measured by benchmarking suites [docs/performance.md:86-103]().

### Telemetry Metrics (`decode.hardware`)

The JSON metrics reported by `filmcraft_codecs::hw::hw_stats()` track session performance:
* `enabled`: Boolean state reflecting user preferences (`Settings ▸ Playback ▸ Hardware decoding`) [crates/engine/src/perf.rs:39]().
* `frames`: Total pictures successfully processed by hardware decoders [crates/engine/src/perf.rs:40]().
* `softwareFrames`: Pictures processed by software decoders as fallback [crates/engine/src/perf.rs:41]().
* `sessions`: Total hardware decoder instances successfully allocated [crates/engine/src/perf.rs:42]().
* `declined`: Streams rejected up-front due to unsupported profile or geometry constraints [crates/engine/src/perf.rs:43]().
* `fallbacks`: Mid-stream hardware failures resulting in automatic software fallback [crates/engine/src/perf.rs:44]().

### Benchmark Gains

As measured on Apple M4 Pro hardware under heavy concurrent workspace loads (`docs/performance.md`), enabling VideoToolbox hardware decoding drastically reduces CPU time per frame and boosts decoding throughput [docs/performance.md:86-103]():

| Codec | Resolution | CPU ms/frame (Off) | CPU ms/frame (Auto) | FPS (Off) | FPS (Auto) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| H.264 | 1080p | 31.8 ms | **1.2 ms** | 153 | **389** |
| H.264 | 2160p | 119.3 ms | **4.2 ms** | 35 | **107** |
| HEVC | 1080p | 22.2 ms | **1.1 ms** | 185 | **708** |
| HEVC | 2160p | 85.7 ms | **3.7 ms** | 49 | **217** |

Sources: `crates/engine/src/perf.rs:1-47()`, `docs/performance.md:86-103()`

---

# Page: Rendering, Color & Export

# Rendering, Color & Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/previews.rs](crates/engine/src/previews.rs)
- [crates/engine/src/proxies_tests.rs](crates/engine/src/proxies_tests.rs)
- [crates/export/Cargo.toml](crates/export/Cargo.toml)
- [crates/export/src/determinism_tests.rs](crates/export/src/determinism_tests.rs)
- [crates/export/src/job.rs](crates/export/src/job.rs)
- [crates/export/src/lib.rs](crates/export/src/lib.rs)
- [crates/export/src/presets.rs](crates/export/src/presets.rs)
- [crates/export/src/tests.rs](crates/export/src/tests.rs)
- [crates/golden/tests/golden.rs](crates/golden/tests/golden.rs)
- [crates/gpu/Cargo.toml](crates/gpu/Cargo.toml)
- [crates/gpu/src/composite.wgsl](crates/gpu/src/composite.wgsl)
- [crates/gpu/src/lib.rs](crates/gpu/src/lib.rs)
- [crates/gpu/src/tests.rs](crates/gpu/src/tests.rs)
- [crates/render/src/blend.rs](crates/render/src/blend.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/render/src/plan.rs](crates/render/src/plan.rs)
- [crates/render/src/preview.rs](crates/render/src/preview.rs)

</details>



This page provides a high-level overview of FilmCraft's rendering subsystem, GPU compositing, visual effects, color management pipeline, audio mixing, export infrastructure, and project interchange formats. The rendering architecture unifies sequence previewing, monitor playback, background rendering, and final-file export through a shared CPU/GPU execution model [crates/render/src/lib.rs:1-9, crates/gpu/src/lib.rs:1-28]. 

For detailed technical specifications, refer to the child pages linked throughout this section.

---

## 5.1 Render Graph & GPU Compositing

The rendering engine transforms project sequences and timeline states into rendered frames via `render_sequence` [crates/render/src/lib.rs:85-88] and the GPU `GpuCompositor` [crates/gpu/src/lib.rs:63-85]. Tracks composite from bottom (V1) to top, applying individual clips, effects, fixed transforms (Motion/Opacity), and transitions [crates/render/src/lib.rs:3-6]. 

The CPU compositor serves as the exact reference oracle (`crates/render::plan::execute_cpu`), while the wgpu-based GPU compositor executes `FramePlan` instances natively [crates/gpu/src/lib.rs:27]. Un-accelerated adjustment layers or complex non-dissolve transitions automatically fall back to the CPU reference path [crates/render/src/plan.rs:113-128].

```mermaid
graph TD
    subcode["Code Entity Space"]
    Proj["Project Document Model\n(`filmcraft_project`)"] --> Plan["Frame Planner\n(`filmcraft_render::plan::plan_frame`)"]
    Plan --> CPU["CPU Reference Compositor\n(`filmcraft_render::render_sequence`)"]
    Plan --> GPU["GPU Compositor\n(`filmcraft_gpu::GpuCompositor`)"]
    CPU --> OutImg["Linear/sRGB Image Output\n(`filmcraft_render::Image`)"]
    GPU --> OutTex["wgpu Texture Resolve\n(`wgpu::TextureFormat::Rgba8Unorm`)"]
end
```

**Sources:** `[crates/render/src/lib.rs:1-9]`, `[crates/gpu/src/lib.rs:1-28]`, `[crates/render/src/plan.rs:105-128]`

For details, see [Render Graph & GPU Compositing](#5.1).

---

## 5.2 Effects & VFX

Clips and adjustment layers support both intrinsic effects (Motion, Opacity) and standard effects [crates/render/src/lib.rs:3-6]. Effects are defined with parameter schemas, supporting spatial masking (`mask::apply_effect`), keyframed parameter curves, and specialized VFX modules (blur, distort, stylize, and keying) [crates/render/src/lib.rs:13, 17, 24, 34]. 

When possible, standard effects execute inside the GPU compute shader pipeline via `LayerFx` [crates/render/src/plan.rs:39-47], maintaining high interactive playback rates. Audio effects follow an independent graph structure managed by the audio DSP subsystem [crates/render/src/lib.rs:12-13].

**Sources:** `[crates/render/src/lib.rs:12-34]`, `[crates/render/src/plan.rs:39-47]`

For details, see [Effects & VFX](#5.2).

---

## 5.3 Color Management & Lumetri

Color pipelines support wide-gamut and high dynamic range workflows, operating across working color spaces (such as Rec.2100 PQ or HLG) and monitoring output mappings [crates/render/src/lib.rs:16-17, crates/export/src/job.rs:105-113]. 

The subsystem handles 3D lookup tables (`Lut3d`), log curve transformations, Lumetri-style color grading presets, color matching heuristics, and real-time analytical scopes (vectorscopes, waveform monitors) [crates/render/src/lib.rs:15, 22-23].

```mermaid
graph TD
    subcode["Color Pipeline Space"]
    RawSrc["Decoded Media Frame\n(`filmcraft_frame::VideoFrame`)"] --> Interp["Interpret Footage\n(`ColorInfo` / `ColorSpace`)"]
    Interp --> Working["Working Color Space\n(`WorkingSpace::Rec2100Pq` / `Hlg`)"]
    Working --> Luts["3D LUTs & Lumetri Presets\n(`filmcraft_color::Lut3d`)"]
    Luts --> Output["Monitor Tone-Mapping / Scopes\n(`working_output: bool`)"]
end
```

**Sources:** `[crates/render/src/lib.rs:15-23]`, `[crates/export/src/job.rs:105-113]`

For details, see [Color Management & Lumetri](#5.3).

---

## 5.4 Audio Mixing & Mixer

Audio processing runs concurrently with the video timeline through mixer strips, submixes, and routing channels (`crates/render::mixer::LiveMix`) [crates/engine/src/previews.rs:87]. 

The mixer supports insert effects, send routing, automation lanes for parameter adjustments over time, essential sound tagging, and loudness metering (`LoudnessReport`) to comply with broadcasting standards [crates/render/src/lib.rs:25, crates/export/src/lib.rs:25].

**Sources:** `[crates/render/src/lib.rs:25]`, `[crates/engine/src/previews.rs:87]`, `[crates/export/src/lib.rs:25]`

For details, see [Audio Mixing & Mixer](#5.4).

---

## 5.5 Export Pipeline & Previews

The export architecture (`filmcraft-export`) renders sequence frame ranges in parallel batches, encodes video via registered `VideoEncoder` implementations, mixes audio, and multiplexes containers like MP4, MOV, and MXF OP1a/OP-Atom [crates/export/src/lib.rs:1-12, crates/export/src/job.rs:1-17]. 

Interactive performance relies on `PreviewStore`, which caches expensive sequence segments as ProRes QuickTime files keyed by content hashes [crates/engine/src/previews.rs:1-18]. The timeline render bar dynamically flags segments as yellow (real-time warning) or red (requires render) based on playback cost heuristics [crates/render/src/preview.rs:36-41].

```mermaid
graph TD
    subcode["Export & Preview Entity Space"]
    Project["Project Timeline\n(`filmcraft_project::Project`)"] --> Seg["Segment Evaluator\n(`filmcraft_render::preview::video_segments`)"]
    Seg --> Store["Preview Cache Manager\n(`filmcraft_engine::previews::PreviewStore`)"]
    Seg --> Exp["Step-wise Exporter\n(`filmcraft_export::Exporter`)"]
    Exp --> VEnc["Video Encoders\n(`crate::VideoEncoder`)"]
    Exp --> Mux["Multiplexer / Writer\n(`filmcraft_isobmff::Mp4Writer`)"]
    Store --> Disk["Preview Cache Files\n(`<hash>.mov` / `<hash>.wav`)"]
end
```

**Sources:** `[crates/export/src/lib.rs:1-12]`, `[crates/export/src/job.rs:1-17]`, `[crates/engine/src/previews.rs:1-18]`, `[crates/render/src/preview.rs:36-41]`

For details, see [Export Pipeline & Previews](#5.5).

---

## 5.6 Interchange Formats

To integrate with external post-production pipelines, FilmCraft provides import and export support for industry-standard interchange formats including EDL, FCP7 XML, FCPXML, OpenTimelineIO (OTIO), AAF, and OMF. These parsers map external tracks, clips, transitions, and media references directly into the native `Project` document model while handling essence resolution.

**Sources:** `[crates/export/src/lib.rs:1-180]`

For details, see [Interchange Formats](#5.6).

---

# Page: Render Graph & GPU Compositing

# Render Graph & GPU Compositing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/golden/goldens/graphic_rich_text.png](crates/golden/goldens/graphic_rich_text.png)
- [crates/golden/goldens/graphic_rich_text.png.attribution](crates/golden/goldens/graphic_rich_text.png.attribution)
- [crates/golden/goldens/graphic_template.png](crates/golden/goldens/graphic_template.png)
- [crates/golden/goldens/graphic_template.png.attribution](crates/golden/goldens/graphic_template.png.attribution)
- [crates/golden/goldens/vfx_distort.png](crates/golden/goldens/vfx_distort.png)
- [crates/golden/goldens/vfx_distort.png.attribution](crates/golden/goldens/vfx_distort.png.attribution)
- [crates/golden/goldens/vfx_glows.png](crates/golden/goldens/vfx_glows.png)
- [crates/golden/goldens/vfx_glows.png.attribution](crates/golden/goldens/vfx_glows.png.attribution)
- [crates/golden/goldens/vfx_spacer_stroke_shadow.png](crates/golden/goldens/vfx_spacer_stroke_shadow.png)
- [crates/golden/goldens/vfx_spacer_stroke_shadow.png.attribution](crates/golden/goldens/vfx_spacer_stroke_shadow.png.attribution)
- [crates/golden/goldens/vfx_stylize.png](crates/golden/goldens/vfx_stylize.png)
- [crates/golden/goldens/vfx_stylize.png.attribution](crates/golden/goldens/vfx_stylize.png.attribution)
- [crates/golden/goldens/vfx_ultra_key.png](crates/golden/goldens/vfx_ultra_key.png)
- [crates/golden/tests/golden.rs](crates/golden/tests/golden.rs)
- [crates/gpu/Cargo.toml](crates/gpu/Cargo.toml)
- [crates/gpu/src/composite.wgsl](crates/gpu/src/composite.wgsl)
- [crates/gpu/src/lib.rs](crates/gpu/src/lib.rs)
- [crates/gpu/src/tests.rs](crates/gpu/src/tests.rs)
- [crates/render/src/blend.rs](crates/render/src/blend.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/render/src/plan.rs](crates/render/src/plan.rs)

</details>



### Purpose and Scope
This page details FilmCraft's rendering and GPU compositing pipeline, located primarily in `crates/render` and `crates/gpu`. The rendering subsystem turns project data (sequences, tracks, clips, effects, and transitions) into visual frames via a CPU reference compositor (`filmcraft-render`) and an optimized `wgpu`-accelerated GPU compositor (`filmcraft-gpu`). The CPU reference compositor serves as the functional oracle for all image operations, including all 27 blend modes and standard effects, while the GPU compositor executes equivalent operations in WGSL shaders for real-time playback.

Sources: `crates/render/src/lib.rs:1-8()`, `crates/gpu/src/lib.rs:1-28()`

---

## 1. Render Plan Construction (`filmcraft-render`)

Sequence evaluation transforms project state at a given timeline position (`Tick`) into a frame plan. The function `plan_frame` inspects video tracks, evaluates enabled clips, checks for simple transitions (such as cross dissolves or dips to black/white), and builds a [`FramePlan`](crates/render/src/plan.rs:64-70)() containing a vector of [`PlanLayer`](crates/render/src/plan.rs:25-37)() items or falls back to a CPU-rendered [`Image`](crates/render/src/lib.rs:44-44)() for complex items like adjustment layers or unhandled transition types.

```mermaid
graph TD
    A["Project & Sequence"] -->| "plan_frame" | B["FramePlan::Layers"]
    B --> C["PlanLayer (Bottom to Top)"]
    C -->| "GPU Chain Check" | D["LayerFx (Compute Stage)"]
    C -->| "Direct Sample" | E["Texture Upload (YUV/RGBA)"]
    F["Complex Transitions / Adjustment Layers"] -->| "Fallback" | G["FramePlan::Image (CPU Reference)"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
*Diagram 1: Render Plan Construction Flow from project entities to GPU layers or CPU fallback.*

Sources: `crates/render/src/plan.rs:25-128()`, `crates/render/src/lib.rs:80-92()`

---

## 2. GPU Compositor & `wgpu` Execution (`filmcraft-gpu`)

The [`GpuCompositor`](crates/gpu/src/lib.rs:63-85)() manages wgpu resources, pipelines, and frame execution. Frames are uploaded as textures, keeping Y/Cb/Cr planes separate for YUV sources to avoid premature color conversion overhead on the CPU.

### Preparation and Half-Float Conversion
To offload heavy CPU work from the UI thread, frame preparation is handled asynchronously or on worker threads via [`prepare`](crates/gpu/src/lib.rs:128-155)(). High-precision float buffers and 10/16-bit YUV pixel data are converted into half-floats (`f32_to_f16`) packed into [`PreparedPlan`](crates/gpu/src/lib.rs:145-155)() structures before submission.

```mermaid
classDiagram
    class GpuCompositor {
        +Device device
        +Queue queue
        +RenderPipeline layer_pipeline
        +RenderPipeline blend_pipeline
        +RenderPipeline final_pipeline
        +HashMap uploads
        +composite(FramePlan plan)
        +composite_prepared(FramePlan plan, PreparedPlan prep)
        +read_output()
    }

    class PreparedPlan {
        +Vec~Option~Prepared~~ layers
        +Option~Prepared~ image
        +bytes() usize
    }

    class Prepared {
        +Vec~Vec~u8~~ planes
        +bytes() usize
    }

    GpuCompositor --> PreparedPlan : consumes
    PreparedPlan --> Prepared : contains

    style GpuCompositor fill:none,stroke:#000,stroke-width:2px
    style PreparedPlan fill:none,stroke:#000,stroke-width:2px
    style PreparedKris fill:none,stroke:#000,stroke-width:2px
```
*Diagram 2: GPU Compositor and Prepared Plan Structures.*

Sources: `crates/gpu/src/lib.rs:52-85()`, `crates/gpu/src/lib.rs:132-155()`, `crates/gpu/src/tests.rs:28-73()`

---

## 3. WGSL Shaders & Blending Pipeline

All compositing logic executes in [`crates/gpu/src/composite.wgsl`](). Layers are rendered as transformed quads. 

### Key Shader Stages and Operations
1. **Vertex Shader (`vs`)**: Projects source coordinates via affine matrices into clip space [-1, 1].
2. **Sampling & Filtering (`sample`, `load4`)**: Performs manual bilinear filtering (`textureLoad`) across YUV or RGBA planes, applying N×N supersampling footprint scaling for minification.
3. **Color Space Transformation**: Converts YUV and transfer curves (sRGB, PQ, HLG) into linear light space per pixel.
4. **Blend Modes**: 
   - **Normal & Dissolve**: Handled via fixed-function premultiplied "over" blending, where Dissolve reproduces the CPU's 64-bit hash (`hash2`) in WGSL.
   - **Destination-Reading Blend Modes**: 25 complex modes (`fs_blend`) read the existing accumulator region via a `backdrop` texture copy and execute W3C compositing equations matching `filmcraft_render::blend::blend_rgb`.

| Blend Category | Modes Covered | Execution Method |
| :--- | :--- | :--- |
| **Fixed-Function** | `Normal`, `Dissolve` | Pipeline hardware blending / fragment discard (`fs`) |
| **Destination-Reading** | Multiply, Screen, Overlay, SoftLight, Hue, Color, etc. (25 modes) | `backdrop` texture copy + custom WGSL math (`composite.wgsl`) |

Sources: `crates/gpu/src/composite.wgsl:10-177()`, `crates/render/src/blend.rs:13-86()`

---

## 4. Golden Image Testing & Oracle Validation

To ensure visual determinism across refactorings, Filmcraft uses golden image tests defined in `crates/golden/tests/golden.rs`. 

```mermaid
graph LR
    A["Procedural Project Builder"] -->| "render_sequence" | B["CPU Compositor (Oracle)"]
    B -->| "Assert / Tolerance" | C["Golden PNG Ref (goldens/*.png)"]
    A -->| "GpuCompositor::composite" | D["GPU Compositor"]
    D -->| "Parity Check" | B

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
```
*Diagram 3: Golden Image and GPU-vs-CPU Parity Testing Pipeline.*

### Verification Tolerances
- **CPU vs Golden**: Tested against reference PNG files (`goldens/*.png`) under `Tolerance::RENDER` (PSNR ≥ 45 dB, max absolute error ≤ 12, 99th percentile ≤ 2).
- **GPU vs CPU Parity**: Runs identical scenes through both compositors when a GPU adapter is available, validating that the 99th percentile of per-pixel channel differences remains ≤ 6 with a mean < 1.5.

Sources: `crates/golden/tests/golden.rs:1-24()`, `crates/gpu/src/tests.rs:28-73()`

---

# Page: Effects & VFX

# Effects & VFX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/export_tests.rs](crates/engine/src/export_tests.rs)
- [crates/engine/src/export_tools.rs](crates/engine/src/export_tools.rs)
- [crates/engine/src/masks.rs](crates/engine/src/masks.rs)
- [crates/engine/src/masks_tests.rs](crates/engine/src/masks_tests.rs)
- [crates/engine/src/mixer.rs](crates/engine/src/mixer.rs)
- [crates/engine/src/panels_tests.rs](crates/engine/src/panels_tests.rs)
- [crates/engine/src/project_manager.rs](crates/engine/src/project_manager.rs)
- [crates/engine/src/project_manager_tests.rs](crates/engine/src/project_manager_tests.rs)
- [crates/engine/src/proxies.rs](crates/engine/src/proxies.rs)
- [crates/engine/src/scene_detect.rs](crates/engine/src/scene_detect.rs)
- [crates/media/src/generators.rs](crates/media/src/generators.rs)
- [crates/project/src/effect.rs](crates/project/src/effect.rs)
- [crates/render/src/audio.rs](crates/render/src/audio.rs)
- [crates/render/src/audio_fx.rs](crates/render/src/audio_fx.rs)
- [crates/render/src/image.rs](crates/render/src/image.rs)
- [crates/render/src/vfx/blur.rs](crates/render/src/vfx/blur.rs)
- [crates/render/src/vfx/color.rs](crates/render/src/vfx/color.rs)
- [crates/render/src/vfx/distort.rs](crates/render/src/vfx/distort.rs)
- [crates/render/src/vfx/mod.rs](crates/render/src/vfx/mod.rs)
- [crates/render/src/vfx/tests.rs](crates/render/src/vfx/tests.rs)
- [crates/ui-egui/src/panels/audio_fx_editor.rs](crates/ui-egui/src/panels/audio_fx_editor.rs)
- [crates/ui-egui/src/panels/masks.rs](crates/ui-egui/src/panels/masks.rs)
- [crates/ui-egui/src/panels/mixer.rs](crates/ui-egui/src/panels/mixer.rs)
- [crates/ui-egui/tests/audio_fx_editor_ui.rs](crates/ui-egui/tests/audio_fx_editor_ui.rs)
- [crates/ui-egui/tests/masks_ui.rs](crates/ui-egui/tests/masks_ui.rs)
- [crates/ui-egui/tests/mixer_ui.rs](crates/ui-egui/tests/mixer_ui.rs)

</details>



## Purpose and Scope
This page covers the technical architecture of FilmCraft's effects and visual effects (VFX) subsystem. This includes effect parameter schemas, video effect (VFX) modules (`blur`, `distort`, `stylize`, `keying`), vector/bezier masks, and the clip/track audio effects graph that bridges project effect instances to `filmcraft-audio-dsp` processors.

---

## 1. Effect Parameter Schemas & Definitions

Effects in FilmCraft are data-driven. The Effects panel tree, Effect Controls rows, and the MCP schema are entirely generated from `EffectDef` and `ParamDef` structures defined in `crates/project/src/effect.rs` [crates/project/src/effect.rs:1-85](). 

Each effect instance on a track item (`EffectInstance`) stores its active state, a keyframed parameter map (`BTreeMap<String, Param>`), masks, routing flags (`post_fader`, `essential`), and optional layer styling for graphics [crates/project/src/effect.rs:104-121]().

### Parameter Kinds (`ParamKind`)
Parameters support a rich set of data types to accommodate professional NLE features:
* `Float`: Scalar values with hard clamp limits and soft slider ranges, units, and decimal precision [crates/project/src/effect.rs:31-40]().
* `Point` / `Vec2`: 2D coordinates for positions, anchors, and points [crates/project/src/effect.rs:41]().
* `Color`: RGBA floating-point color vectors [crates/project/src/effect.rs:42]().
* `Bool`: Toggle states [crates/project/src/effect.rs:43]().
* `Choice`: Enumerations backed by static string slices [crates/project/src/effect.rs:44]().
* `Angle`, `Text`, `Wheel`, `Path`, and `Curve` (including hue-keyed color curves) [crates/project/src/effect.rs:45-54]().

```
Natural Language Space                   Code Entity Space
-------------------------------------------------------------------------
"Effects Panel Tree"          -------->  EffectDef / ParamDef
"Effect Controls Row"         -------->  EffectInstance::params (BTreeMap)
"Stopwatch Keyframes"         -------->  Param::new / ParamValue
"Mask Shape / Path"           -------->  Mask / MaskPath / MaskVertex
```
> Sources: `crates/project/src/effect.rs`

---

## 2. VFX Modules & Pixel Pipelines

Pixel implementations live in the rendering crates and are looked up by `EffectDef::id`. The `filmcraft-render` crate implements comprehensive VFX modules across several categories:

* **Distort & Transform:** Geometry warping functions, including projective homography matrix calculations (`square_to_quad`, `h_inverse`), Corner Pin, Magnify, Spherize, and Turbulent Displace [crates/render/src/vfx/distort.rs:1-170]().
* **Blur & Sharpen:** Convolution filters, Gaussian blur, directional blur, and unsharp masking.
* **Stylize & Color:** Glows, drop shadows, tint operations, and channel mixers.
* **Keying:** Chroma and luma keying primitives for green/blue screen removal.

### VFX Module Execution Architecture

```
+-------------------------------------------------------+
|                   EffectInstance                      |
| (params, keyframes, masks, enabled, effect id string) |
+---------------------------+---------------------------+
                            |
                            v
+-------------------------------------------------------+
|                crate::effects::warp_opt               |
|          (Parallelized Rayon Chunk Iterator)          |
+---------------------------+---------------------------+
                            |
         +------------------+------------------+
         |                                     |
         v                                     v
+------------------+                  +------------------+
|  distort::spherize|                  |  distort::magnify|
|  (Geometry Warp) |                  | (Loupe Sampling) |
+------------------+                  +------------------+
```
> Sources: `crates/render/src/vfx/distort.rs`, `crates/render/src/image.rs`

---

## 3. Masks and Geometry

Masks allow localized effect processing. They are managed through `masks.*` commands and stored inside `EffectInstance::masks` [crates/engine/src/masks.rs:1-16, crates/project/src/effect.rs:110]().

### Mask Architecture
* **Types:** Ellipse, Polygon, and Bezier paths (`MaskPath`) consisting of vertices with directional handles (`t_in`, `t_out`) [crates/engine/src/masks.rs:41,92-108]().
* **Modes:** None, Add, Subtract, Intersect, Lighten, Darken, and Difference [crates/engine/src/masks.rs:48]().
* **Tracking:** Automated movement tracking supports position, rotation, scale, and skew variations (`MaskMethod`) [crates/engine/src/masks.rs:48,62]().
* **Keyframing:** Mask path geometries, feather amounts, opacity, and expansions are fully animatable per tick via standard keyframe parameters [crates/engine/src/masks.rs:8-10]().

```
+-------------------------------------------------------+
|                    masks::Command                     |
|           (add, remove, set, moveVertex, track)       |
+---------------------------+---------------------------+
                            |
                            v
+-------------------------------------------------------+
|                       MaskPath                        |
|  (vertices: Vec<MaskVertex>, closed: bool, handles)   |
+---------------------------+---------------------------+
                            |
                            v
+-------------------------------------------------------+
|                 EffectInstance::masks                 |
|       (Localized Pixel Blend / Opacity Masking)       |
+-------------------------------------------------------+
```
> Sources: `crates/engine/src/masks.rs`, `crates/project/src/effect.rs`

---

## 4. Audio FX Graph & DSP Mapping

Audio effects applied to clips or tracks translate project-level `EffectInstance` descriptors into real-time DSP processors from `filmcraft-audio-dsp` [crates/render/src/audio_fx.rs:1-15]().

### Mapping and Pre-roll Logic
Because audio effects like dynamics, compressors, limiters, delays, and reverbs are stateful and require tail handling or look-ahead latency, `audio_fx.rs` establishes a `Mapping` struct for each audio effect [crates/render/src/audio_fx.rs:1-24]().

The mapping defines:
1. **`dsp`**: The string identifier of the underlying audio-dsp processor [crates/render/src/audio_fx.rs:19]().
2. **`preroll`**: A closure returning required pre-roll duration in seconds to build up tail or look-ahead buffers [crates/render/src/audio_fx.rs:21]().
3. **`apply`**: A closure updating DSP parameters using keyframed project parameters sampled at specific media times (`Tick`) [crates/render/src/audio_fx.rs:23]().

### Supported Audio Effect Mappings
* **Dynamics & Limiters:** Mapped to `"compressor"` and `"limiter"` with dynamic look-ahead and attack/release scaling [crates/render/src/audio_fx.rs:35-53]().
* **Delays & Reverbs:** Mapped to `"delay"` and `"reverb"` computing echo decays for ~80 dB attenuation and room sizing [crates/render/src/audio_fx.rs:54-68, 125-135]().
* **EQ & Filters:** Parametric 3-band EQs, highpass, lowpass, and bandpass filters configured via biquad coefficients [crates/render/src/audio_fx.rs:69-86]().
* **Restoration:** De-noise, de-hummer with harmonic cancellation, de-esser, and dereverb algorithms [crates/render/src/audio_fx.rs:87-124]().

```
+-------------------------------------------------------+
|                 EffectInstance (Audio)                |
|     (e.g., "parametric_eq", "dynamics", "delay")      |
+---------------------------+---------------------------+
                            |
                            v
+-------------------------------------------------------+
|                  audio_fx::Mapping                    |
|      (preroll calculation & parameter bind closure)   |
+---------------------------+---------------------------+
                            |
                            v
+-------------------------------------------------------+
|                  filmcraft-audio-dsp                  |
|     (Stateful DSP processors: biquad, compressor)     |
+-------------------------------------------------------+
```
> Sources: `crates/render/src/audio_fx.rs`, `crates/engine/src/mixer.rs`

---

# Page: Color Management & Lumetri

# Color Management & Lumetri

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/filmcraft-web/src/fs.rs](apps/filmcraft-web/src/fs.rs)
- [apps/filmcraft-web/src/lib.rs](apps/filmcraft-web/src/lib.rs)
- [apps/filmcraft-web/src/webcodecs.rs](apps/filmcraft-web/src/webcodecs.rs)
- [crates/aac/src/lib.rs](crates/aac/src/lib.rs)
- [crates/bitstream/src/lib.rs](crates/bitstream/src/lib.rs)
- [crates/cfb/src/lib.rs](crates/cfb/src/lib.rs)
- [crates/color/README.md](crates/color/README.md)
- [crates/color/src/lib.rs](crates/color/src/lib.rs)
- [crates/color/src/log.rs](crates/color/src/log.rs)
- [crates/color/src/lut.rs](crates/color/src/lut.rs)
- [crates/color/src/spaces.rs](crates/color/src/spaces.rs)
- [crates/color/src/transform.rs](crates/color/src/transform.rs)
- [crates/engine/src/color.rs](crates/engine/src/color.rs)
- [crates/engine/src/color_tests.rs](crates/engine/src/color_tests.rs)
- [crates/geom/src/lib.rs](crates/geom/src/lib.rs)
- [crates/gpu/src/lut.rs](crates/gpu/src/lut.rs)
- [crates/gpu/src/lut.wgsl](crates/gpu/src/lut.wgsl)
- [crates/render/src/color_match.rs](crates/render/src/color_match.rs)
- [crates/render/src/effects.rs](crates/render/src/effects.rs)
- [crates/render/src/preview_tests.rs](crates/render/src/preview_tests.rs)
- [crates/ui-egui/src/panels/lumetri.rs](crates/ui-egui/src/panels/lumetri.rs)
- [crates/ui-egui/tests/color_ui.rs](crates/ui-egui/tests/color_ui.rs)

</details>



## Purpose and Scope
This page documents the color management architecture, camera log curves, LUT (Look-Up Table) processing, the Lumetri Color panel, and color grading primitives in FilmCraft. The color subsystem (`filmcraft_color`) manages color spaces, YUV-RGB matrix conversions, transfer functions, and reference white handling. The engine color module (`filmcraft_engine::color`) and render compositor (`filmcraft_render::effects`) execute display-referred and linear transformations, applying grading effects and maintaining project-level LUT libraries.

---

## 1. Color Spaces, Working Spaces & Log Curves

FilmCraft operates on a color pipeline defined in `crates/color/src/lib.rs`. Decoded frames carry `ColorInfo` structures specifying the matrix coefficients, transfer characteristics, primaries, and range `[crates/color/src/lib.rs:100-106]()`.

The compositor executes in linear-light, premultiplied RGBA `f32` within the active sequence working space (Rec.709 primaries by default) `[crates/color/src/lib.rs:1-7]().`

### Key Types and Functions
- `Matrix`: Defines coefficients for Bt601, Bt709, and Bt2020Ncl spaces `[crates/color/src/lib.rs:26-32]()`. `Matrix::kr_kb()` returns the luma coefficients `(Kr, Kb)` `[crates/color/src/lib.rs:36-42]()`.
- `Transfer`: Specifies transfer characteristics including Bt709, Srgb, Linear, Pq (SMPTE ST 2084), and Hlg (ARIB STD-B67) `[crates/color/src/lib.rs:55-66]()`.
- `ColorInfo`: Combines `Matrix`, `Transfer`, `Primaries`, and `Range` (`Limited` 16–235 vs `Full` 0–255) `[crates/color/src/lib.rs:101-106]().`
- `HdrMetadata`: Stores SMPTE ST 2086 mastering display luminance and CTA-861.3 content light levels (MaxCLL / MaxFALL) in `cd/m²` `[crates/color/src/lib.rs:108-118]()`. `HdrMetadata::peak_nits()` computes the content peak for tone mapping `[crates/color/src/lib.rs:124-132]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Decoded Video Stream"] --> B["Color Metadata Extraction"]
        B --> C["Working Space Transformation"]
        C --> D["Linear-Light Compositor"]
    end

    subgraph "Code Entity Space"
        E["filmcraft_color::ColorInfo"] --> F["filmcraft_color::WorkingSpace"]
        F --> G["filmcraft_render::effects::FxCtx"]
        G --> H["filmcraft_render::Image"]
    end

    A -.-> E
    C -.-> F
    D -.-> H
```
*Diagram 1: Color pipeline architecture mapping conceptual color spaces to underlying Rust structures.*

**Sources:** `crates/color/src/lib.rs` [1-138]()

---

## 2. LUT Management & Library

LUTs are parsed, stored, and managed through `filmcraft_color::lut` and engine command handlers in `crates/engine/src/color.rs`. LUT formats include Adobe `.cube` and `.3dl` files `[crates/color/src/color.rs:88-89]()`.

### Project LUT Storage & Commands
- `lut.import`: Reads a LUT from disk, parses it via `Lut::parse`, and stores it in `Project::luts` as a `ProjectLut` entry `[crates/engine/src/color.rs:86-114]()`. Identical LUT contents are deduplicated and reuse existing library IDs `[crates/engine/src/color.rs:93-95]()`.
- `lut.list`: Enumerates project-local library entries (`lib:<id>`) and built-in system LUTs (`builtin:<id>`) `[crates/engine/src/color.rs:121-133]()`.
- `lumetri.setInputLut` / `lumetri.setLook`: Assigns input or creative look LUT references to a clip's Lumetri effect instance `[crates/engine/src/color.rs:61-66]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UI["LUT File (.cube / .3dl)"] --> Engine["Engine Command Dispatcher"]
        Engine --> Cache["Deduplicated Project Library"]
        Cache --> Render["Effect Evaluator"]
    end

    subgraph "Code Entity Space"
        UI -.->|"lut.import"| Cmd["crate::color::import"]
        Cmd --> Parser["filmcraft_color::Lut::parse"]
        Parser --> Store["filmcraft_project::ProjectLut"]
        Store --> State["Session::project.luts"]
        State --> Fx["filmcraft_render::effects::lumetri"]
    end
```
*Diagram 2: LUT import and assignment flow from user-provided file assets to project document state.*

**Sources:** `crates/color/src/lib.rs` [21](), `crates/engine/src/color.rs` [61-149](), `crates/engine/src/color_tests.rs` [51-91]()

---

## 3. Lumetri Color Panel & Engine Commands

The Lumetri Color panel UI is defined in `crates/ui-egui/src/panels/lumetri.rs`. It provides controls for Basic Correction, Creative, Curves (RGB and hue curves), Color Wheels, HSL Secondary, and Vignette `[crates/ui-egui/src/panels/lumetri.rs:1-3]()`.

### UI Integration and Automation IDs
- **HDR Sequences**: When working in Rec. 2100 PQ or HLG working spaces (`hdr == true`), Basic Correction exposes `HDR White` and `HDR Specular` parameters, and Curves spans up to the sequence nit range `[crates/ui-egui/src/panels/lumetri.rs:4-9, 47-48, 84-90]()`.
- **Automation IDs**: UI elements expose automation identifiers such as `lumetri.param.<id>` (`hdr_white`, `hdr_specular`, `curves_hdr_range`, `hsl_denoise`, `hsl_blur`) and `lumetri.match.comparisonView` `[crates/ui-egui/src/panels/lumetri.rs:7-9]()`.
- **Section Toggles**: Sections can be bypassed via `lumetri.setSection` commands, modifying boolean section flags (`basic_on`, `creative_on`, `vignette_on`, etc.) on the effect instance `[crates/engine/src/color.rs:76-82](), [crates/ui-egui/tests/color_ui.rs:160-166]()`.

**Sources:** `crates/ui-egui/src/panels/lumetri.rs` [1-90](), `crates/engine/src/color.rs` [31-83](), `crates/ui-egui/tests/color_ui.rs` [146-167]()

---

## 4. Color Matching & Evaluation Context

Color matching and grading parameters are evaluated using `FxCtx` structures passed into effect processors `[crates/render/src/effects.rs:17-35]()`.

### Evaluation Context (`FxCtx`)
`FxCtx` provides render-time parameters to CPU and GPU effect pipelines:
- `t`: Media time for evaluating parameter keyframes `[crates/render/src/effects.rs:19]()`.
- `px_scale`: Pixel scaling factor for spatial parameters across resolution modes (e.g., ½ or ¼ playback resolution) `[crates/render/src/effects.rs:20-21]()`.
- `project`: Optional project reference providing access to the LUT library `[crates/render/src/effects.rs:27-28]()`.
- `working`: Sequence working color space configuration, normalizing HDR working spaces against HDR White (`GradeSpace`) `[crates/render/src/effects.rs:32-34]()`.

### Automated Color Match (`lumetri.applyMatch`)
The `lumetri.applyMatch` command computes statistical color metrics against a reference frame timecode or tick, adjusting lift, gamma, and gain wheels (`wheel_shadows`, `wheel_midtones`, `wheel_highlights`) to match source grading targets `[crates/engine/src/color.rs:68-74](), [crates/engine/src/color_tests.rs:135-152]()`.

**Sources:** `crates/render/src/effects.rs` [17-35](), `crates/engine/src/color.rs` [68-74](), `crates/engine/src/color_tests.rs` [135-152]()

---

# Page: Audio Mixing & Mixer

# Audio Mixing & Mixer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/audio-dsp/Cargo.toml](crates/audio-dsp/Cargo.toml)
- [crates/audio-dsp/tests/loudness_oracle.rs](crates/audio-dsp/tests/loudness_oracle.rs)
- [crates/engine/src/captions.rs](crates/engine/src/captions.rs)
- [crates/engine/src/captions_tests.rs](crates/engine/src/captions_tests.rs)
- [crates/engine/src/mixer.rs](crates/engine/src/mixer.rs)
- [crates/engine/src/mixer_tests.rs](crates/engine/src/mixer_tests.rs)
- [crates/project/src/effect.rs](crates/project/src/effect.rs)
- [crates/render/Cargo.toml](crates/render/Cargo.toml)
- [crates/render/src/audio.rs](crates/render/src/audio.rs)
- [crates/render/src/audio_fx.rs](crates/render/src/audio_fx.rs)
- [crates/render/src/mixer_tests.rs](crates/render/src/mixer_tests.rs)
- [crates/render/src/tests.rs](crates/render/src/tests.rs)
- [crates/testkit/src/lib.rs](crates/testkit/src/lib.rs)
- [crates/testkit/src/wav.rs](crates/testkit/src/wav.rs)
- [crates/ui-egui/src/panels/audio_fx_editor.rs](crates/ui-egui/src/panels/audio_fx_editor.rs)
- [crates/ui-egui/src/panels/mixer.rs](crates/ui-egui/src/panels/mixer.rs)
- [crates/ui-egui/tests/audio_fx_editor_ui.rs](crates/ui-egui/tests/audio_fx_editor_ui.rs)
- [crates/ui-egui/tests/mixer_ui.rs](crates/ui-egui/tests/mixer_ui.rs)
- [docs/captions.md](docs/captions.md)

</details>



## Purpose and Scope
This page details the audio mixing subsystem of FilmCraft, covering mixer strips, submixes, pre/post-fader sends and inserts, automation lanes and recording modes, audio effect mappings, and loudness metering. The implementation spans `filmcraft-project`, `filmcraft-engine`, `filmcraft-render`, `filmcraft-audio-dsp`, and `filmcraft-ui-egui`.

---

## 1. Mixer Architecture & Signal Flow

FilmCraft's audio mixer is structured around mixer strips representing audio tracks (`A1`, `A2`, ...), submix buses (`S1`, `S2`, ...), and the master output (`Mix`) [crates/engine/src/mixer.rs:1-5](). The rendering and mixing architecture is pull-based, allowing arbitrary sample ranges and track orders to be processed via `mix_graph` [crates/render/src/audio_fx.rs:1-10](), [crates/render/src/mixer_tests.rs:99-116]().

Tracks support multiple channel configurations (`AudioChannels::Mono`, `AudioChannels::Stereo`, and `AudioChannels::Surround51`) [crates/render/src/audio.rs:1-10](). Panning uses constant-power laws for mono tracks (`pan_law_mono`) and balance scaling for stereo tracks (`pan_gains`) [crates/render/src/mixer_tests.rs:150-170](), [crates/render/src/audio.rs:138-144]().

### Diagram: Signal Processing and Mixer Routing (Code Entity Bridge)

```mermaid
graph TD
    subgraph "Project Model"
        Project["Project"] --> Sequence["Sequence"]
        Sequence --> Track["Track (TrackId, TrackKind::Audio)"]
        Track --> TrackItem["TrackItem"]
    end

    subgraph "Render & DSP Space"
        TrackItem --> TrackInput["filmcraft_render::audio::track_input"]
        TrackInput --> LiveMix["filmcraft_render::mixer::LiveMix"]
        LiveMix --> MixGraph["filmcraft_render::mixer::mix_graph"]
        MixGraph --> AudioBuffer["filmcraft_frame::AudioBuffer"]
    end

    subgraph "Command & UI Space"
        EngineCmd["filmcraft_engine::mixer"] --> Session["Session::execute"]
        UI["filmcraft_ui_egui::panels::mixer"] --> EngineCmd
    end
```
*Sources: `crates/project/src/lib.rs` (workspace context), `crates/render/src/audio.rs`, `crates/engine/src/mixer.rs`, `crates/ui-egui/src/panels/mixer.rs`*

---

## 2. Inserts, Sends & Effect Mapping

Audio effects and inserts are stored as `EffectInstance` structs on tracks and items, referencing global `EffectDef` schemas [crates/project/src/effect.rs:1-102](). 

Inserts can be placed pre-fader or post-fader via `EffectInstance::post_fader` [crates/project/src/effect.rs:105-121](). Project effect instances are mapped directly onto stateful DSP processors provided by `filmcraft-audio-dsp` via mapping rules defined in `audio_fx.rs` [crates/render/src/audio_fx.rs:1-24]().

### Effect Mappings and Pre-roll
Stateful effects (such as dynamics compressors, limiters, delays, and reverbs) require pre-roll calculation to ensure smooth execution without transient artifacts during pull-based mixing [crates/render/src/audio_fx.rs:1-10]().

| Project Effect ID | DSP Processor | Pre-roll / Latency Strategy |
|---|---|---|
| `"amplify"` | `"amplify"` | `0.0`s (stateless gain) [crates/render/src/audio_fx.rs:34]() |
| `"dynamics"` | `"compressor"` | Calculated from release time `(release / 1000.0 * 5.0)` [crates/render/src/audio_fx.rs:35-44]() |
| `"hard_limiter"` | `"limiter"` | Based on release duration and look-ahead [crates/render/src/audio_fx.rs:45-53]() |
| `"delay"` | `"delay"` | Estimated echo decay time up to `8.0`s [crates/render/src/audio_fx.rs:54-68]() |
| `"studio_reverb"` | `"reverb"` | Calculated via room size and decay parameters [crates/render/src/audio_fx.rs:125-135]() |

```
Sources: crates/render/src/audio_fx.rs, crates/project/src/effect.rs
```

---

## 3. Automation Lanes & Recording

Mixer automation and parameter changes are managed by `filmcraft-engine::mixer`, supporting real-time gestures recorded during playback [crates/engine/src/mixer.rs:1-32](). 

### Automation Modes
The recording state machine (`Recorder` and `Gesture`) processes fader and parameter touches according to standard automation rules [crates/engine/src/mixer.rs:50-107]().

| Mode | Recording Behavior | Post-Release Behavior |
|---|---|---|
| **Off / Read** | Records nothing; playback follows existing automation | Control returns to pre-existing automation path [crates/engine/src/mixer.rs:12-18]() |
| **Latch** | Records from the first touch event | Keeps writing the last held value until playback stops [crates/engine/src/mixer.rs:17]() |
| **Touch** | Records only while actively touched | Ramps back to baseline automation over automatch time [crates/engine/src/mixer.rs:18]() |
| **Write** | Records all control changes from playback start | Writes the last value continuously until stopped [crates/engine/src/mixer.rs:19]() |

### Clip Mixer Automation
In addition to track automation, Audio Tracks feature a Clip Mixer mode (`clipMixer.setMode`) that writes **clip keyframes** directly to underlying items (`clip.volume` and `clip.pan`) for the duration of the gesture [crates/engine/src/mixer.rs:24-31](), [crates/render/src/audio.rs:21-25]().

### Diagram: Automation Recording and Gesture Flow (Code Entity Bridge)

```mermaid
graph TD
    subgraph "UI Gesture Input"
        UIDrag["filmcraft_ui_egui::panels::mixer (Fader/Pan Drag)"] --> TouchCmd["mixer.touch"]
        UIDrag --> ReleaseCmd["mixer.release"]
    end

    subgraph "Engine Recorder"
        TouchCmd --> RecorderActive["Recorder::active"]
        RecorderActive --> GesturePush["Gesture::push"]
        ReleaseCmd --> RecorderStop["mixer.recordStop"]
    end

    subgraph "Project Model"
        RecorderStop --> ThinPoints["filmcraft_project::mixer::thin_points"]
        ThinPoints --> WriteLane["filmcraft_project::mixer::write_lane"]
        WriteLane --> TrackModel["Track::lane_keyframes"]
    end
```
*Sources: `crates/engine/src/mixer.rs`, `crates/project/src/mixer.rs` (workspace context), `crates/ui-egui/src/panels/mixer.rs`*

---

## 4. Loudness Metering & UI Panels

Metering data is calculated during playback or live audio monitoring pass and gathered by the UI via `poll_meters` [crates/ui-egui/src/panels/mixer.rs:88-126](). 

### Metering Pipeline
- Peak and RMS levels are updated per channel with fast attack and a regulated fall rate (`20 dB/s`) [crates/ui-egui/src/panels/mixer.rs:102-108]().
- Surround 5.1 strips display six distinct channel meters with individual peak hold indicators [crates/ui-egui/src/panels/mixer.rs:128-143]().
- The UI fader control uses a non-linear taper mapping function (`db_to_pos` and `pos_to_db`) designed to maximize resolution around unity gain ($0\text{ dB}$) [crates/ui-egui/src/panels/mixer.rs:39-74]().

```
Sources: crates/ui-egui/src/panels/mixer.rs
```

---

# Page: Export Pipeline & Previews

# Export Pipeline & Previews

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/previews.rs](crates/engine/src/previews.rs)
- [crates/engine/src/proxies_tests.rs](crates/engine/src/proxies_tests.rs)
- [crates/export/Cargo.toml](crates/export/Cargo.toml)
- [crates/export/src/determinism_tests.rs](crates/export/src/determinism_tests.rs)
- [crates/export/src/job.rs](crates/export/src/job.rs)
- [crates/export/src/lib.rs](crates/export/src/lib.rs)
- [crates/export/src/presets.rs](crates/export/src/presets.rs)
- [crates/export/src/tests.rs](crates/export/src/tests.rs)
- [crates/render/src/preview.rs](crates/render/src/preview.rs)
- [crates/ui-egui/src/crash.rs](crates/ui-egui/src/crash.rs)
- [crates/ui-egui/src/panels/clip_dialogs.rs](crates/ui-egui/src/panels/clip_dialogs.rs)
- [crates/ui-egui/src/panels/export_mode.rs](crates/ui-egui/src/panels/export_mode.rs)
- [crates/ui-egui/src/panels/reference.rs](crates/ui-egui/src/panels/reference.rs)

</details>



## Purpose & Scope
This page details the implementation of media export routines, format encapsulation, headless step-wise execution via `Exporter`, core-independent determinism via fixed interleave packet groups, and the caching infrastructure of `PreviewStore` paired with timeline render bars (`BarState`, `Segment`).

---

## 1. Export Formats & Preset System

The export subsystem supports a wide variety of compressed, mezzanine, sequence, audio, and professional container formats. The core target formats are defined in the `Format` enum `[crates/export/src/lib.rs:58-95]()`.

Supported formats include:
- `Format::H264`: MPEG-4 / MOV container with H.264 video and AAC audio `[crates/export/src/lib.rs:60-63]()`.
- `Format::ProRes`: QuickTime container with Apple ProRes 422 (HQ) and PCM audio `[crates/export/src/lib.rs:64-66]()`.
- `Format::DnxHr`: QuickTime container with Avid DNxHR and PCM audio `[crates/export/src/lib.rs:67-69]()`.
- `Format::Mjpeg`: QuickTime container with Motion-JPEG and PCM audio `[crates/export/src/lib.rs:70-72]()`.
- `Format::PngSequence`, `Format::TiffSequence`, `Format::BmpSequence`: Numbered still image outputs `[crates/export/src/lib.rs:73-81]()`.
- `Format::Gif`: Animated GIF output `[crates/export/src/lib.rs:82-83]()`.
- `Format::Wav`, `Format::Aiff`: Pure audio outputs `[crates/export/src/lib.rs:84-87]()`.
- `Format::MxfOp1a`, `Format::MxfOpAtom`: Professional SMPTE MXF container mappings (`OP1a` frame-wrapped codecs and `OP-Atom` split audio/video workflows) `[crates/export/src/lib.rs:88-94]()`.

Format string normalization and parsing are handled via `Format::from_name` `[crates/export/src/lib.rs:98-114]`. UI state and parameters for export serialization are managed in `ExportUi` `[crates/ui-egui/src/panels/export_mode.rs:37-60]()`.

```mermaid
graph TD
  "Export Mode UI"["panels::export_mode::ExportUi"] --> "Settings Serialization"["export::ExportSettings"]
  "Settings Serialization" --> "Format Resolution"["export::Format"]
  "Format Resolution" -->|H.264 / ProRes / DNxHR| "Step-wise Exporter"["job::Exporter"]
  "Format Resolution" -->|Stills / Audio| "Direct File Writers"["pcm::write_wav / image_sequence_path"]
```
Sources: `crates/export/src/lib.rs:58-114`, `crates/ui-egui/src/panels/export_mode.rs:37-60`

---

## 2. Exporter Step-Wise Execution & Pipeline

To accommodate environments without background threads (such as the web/WASM build) as well as parallel native execution, the export engine operates via step-wise chunking `[crates/export/src/job.rs:1-18]()`.

The `Exporter` struct drives the state machine `[crates/export/src/job.rs:54-81]()`:
- `Exporter::new()` initializes the rendering pipeline, resolves bitrate configurations, evaluates HDR tone mapping or signal signaling (`ColorSignal`), and estimates total frames `[crates/export/src/job.rs:99-143]()`.
- `Exporter::step()` processes a batch of frames per invocation, multiplexing completed packets and mixing audio `[crates/export/src/job.rs:3-5]()`.
- Progress is returned using the `Step` enum: `Step::Progress`, `Step::Pending` (if async sources are loading), or `Step::Done(Report)` `[crates/export/src/job.rs:44-51]()`.

```mermaid
graph TD
  "Client / UI Loop"["Exporter::step"] --> "Pipeline Render"["pipeline::Pipeline"]
  "Pipeline Render" -->|Video Frames| "Video Encoder"["VideoEncoder trait"]
  "Pipeline Render" -->|Audio Samples| "Audio Mix / Out"["AudioOut"]
  "Video Encoder" --> "Packet Queue"["Exporter::queued"]
  "Packet Queue" -->|Fixed INTERLEAVE Group| "Multiplexer"["Mp4Writer / MxfMux"]
  "Multiplexer" --> "Output File"["Disk / VFS"]
```
Sources: `crates/export/src/job.rs:3-143`

---

## 3. Encoders & Muxers

The export crate integrates specialized codec libraries through dependency coordination defined in `Cargo.toml` `[crates/export/Cargo.toml:12-34]()`:
- Video encoders register themselves via factory hooks `[crates/export/src/lib.rs:7-9]()`, instantiated through `make_venc` based on active format parameters `[crates/export/src/job.rs:88-95]()`.
- Supported encoding backends include `filmcraft-prores`, `filmcraft-dnx`, `filmcraft-h264enc`, and `filmcraft-aac` `[crates/export/Cargo.toml:23-27]()`.
- Multiplexers handle container structure creation, utilizing `filmcraft-isobmff` for MP4/MOV writing and `filmcraft-mxf` for SMPTE MXF structures `[crates/export/Cargo.toml:22,25]()`.

Sources: `crates/export/Cargo.toml:12-34`, `crates/export/src/job.rs:88-95`

---

## 4. Determinism Guarantee

To guarantee that an export generates identical byte output regardless of hardware core count or step batch size, chunking is decoupled from thread pool execution threads `[crates/export/src/job.rs:11-17]`. 

Packets are flushed to the muxer in fixed groups of `INTERLEAVE` output frames (defined as `16`), followed by associated audio spans `[crates/export/src/job.rs:37-40]()`. 

Determinism tests (`crates/export/src/determinism_tests.rs`) explicitly validate this invariance across distinct thread counts (`2`, `3`, `5`, `16`) and batch divisions (`1` frame steps vs `7` frame steps) `[crates/export/src/determinism_tests.rs:15-47]()`.

Sources: `crates/export/src/job.rs:37-40`, `crates/export/src/determinism_tests.rs:15-47`

---

## 5. PreviewStore & Timeline Render Bars

Complex timeline structures that exceed real-time playback performance budgets rely on the `PreviewStore` cache and render bar analysis (`[crates/engine/src/previews.rs:1-19]()`, `[crates/render/src/preview.rs:1-41]()`).

### Segment Analysis & Cost Estimation
- The timeline is segmented at clip/transition boundaries into `Segment` items containing a 128-bit FNV-1a content hash (`Segment::hash`) representing visual configuration `[crates/render/src/preview.rs:10-21, 75-91]()`.
- Playback cost per frame is estimated in milliseconds (`Segment::cost_ms`), incorporating codec decoding complexity, CPU layer transformations, and effect tiers `[crates/render/src/preview.rs:23-35]()`.
- Segments are categorized via the `Need` and `BarState` enums:
  - `BarState::None`: Native playback, no bar rendered `[crates/engine/src/previews.rs:41-43]()`.
  - `BarState::Yellow`: Real-time capable but non-native playback `[crates/render/src/preview.rs:69-70]()`.
  - `BarState::Red`: Cost estimate exceeds `REALTIME_BUDGET` (`1.5` × frame duration), prone to dropped frames `[crates/render/src/preview.rs:50, 60, 71-72]()`.
  - `BarState::Green`: Valid preview file exists on disk (`<hash>.mov` or `<hash>.wav`) `[crates/engine/src/previews.rs:45-46, 76]()`.

```mermaid
graph TD
  "Project Sequence"["Project Model"] --> "Video Segments"["render::preview::video_segments"]
  "Video Segments" --> "Cost Evaluation"["Segment Cost MS vs REALTIME_BUDGET"]
  "Cost Evaluation" -->|Low Cost| "State None"["BarState::None"]
  "Cost Evaluation" -->|Realtime Capable| "State Yellow"["BarState::Yellow"]
  "Cost Evaluation" -->|Heavy Load| "State Red"["BarState::Red"]
  "Preview Store Cache"["PreviewStore::has"] -->|File Present| "State Green"["BarState::Green"]
```
Sources: `crates/engine/src/previews.rs:41-47`, `crates/render/src/preview.rs:10-91`

---

# Page: Interchange Formats

# Interchange Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/aaf_omf.rs](crates/engine/src/aaf_omf.rs)
- [crates/engine/src/aaf_omf_tests.rs](crates/engine/src/aaf_omf_tests.rs)
- [crates/engine/src/graphics_tests.rs](crates/engine/src/graphics_tests.rs)
- [crates/interchange/Cargo.toml](crates/interchange/Cargo.toml)
- [crates/interchange/README.md](crates/interchange/README.md)
- [crates/interchange/src/aaf/ids.rs](crates/interchange/src/aaf/ids.rs)
- [crates/interchange/src/aaf/mod.rs](crates/interchange/src/aaf/mod.rs)
- [crates/interchange/src/aaf/read.rs](crates/interchange/src/aaf/read.rs)
- [crates/interchange/src/aaf/store.rs](crates/interchange/src/aaf/store.rs)
- [crates/interchange/src/aaf/tests.rs](crates/interchange/src/aaf/tests.rs)
- [crates/interchange/src/aaf/write.rs](crates/interchange/src/aaf/write.rs)
- [crates/interchange/src/common.rs](crates/interchange/src/common.rs)
- [crates/interchange/src/comp.rs](crates/interchange/src/comp.rs)
- [crates/interchange/src/edl.rs](crates/interchange/src/edl.rs)
- [crates/interchange/src/essence.rs](crates/interchange/src/essence.rs)
- [crates/interchange/src/fcp7.rs](crates/interchange/src/fcp7.rs)
- [crates/interchange/src/fcpxml.rs](crates/interchange/src/fcpxml.rs)
- [crates/interchange/src/lib.rs](crates/interchange/src/lib.rs)
- [crates/interchange/src/omf/bento.rs](crates/interchange/src/omf/bento.rs)
- [crates/interchange/src/omf/read.rs](crates/interchange/src/omf/read.rs)
- [crates/interchange/src/omf/tests.rs](crates/interchange/src/omf/tests.rs)
- [crates/interchange/src/otio.rs](crates/interchange/src/otio.rs)
- [crates/interchange/src/wav.rs](crates/interchange/src/wav.rs)
- [crates/interchange/src/xml.rs](crates/interchange/src/xml.rs)
- [crates/interchange/tests/fcp7.rs](crates/interchange/tests/fcp7.rs)
- [crates/interchange/tests/fcpxml.proptest-regressions](crates/interchange/tests/fcpxml.proptest-regressions)
- [crates/interchange/tests/fcpxml.rs](crates/interchange/tests/fcpxml.rs)
- [crates/interchange/tests/otio.rs](crates/interchange/tests/otio.rs)
- [crates/interchange/tests/support/mod.rs](crates/interchange/tests/support/mod.rs)
- [crates/interchange/tests/uncarried_clips.rs](crates/interchange/tests/uncarried_clips.rs)
- [crates/ui-egui/src/panels/interchange_export.rs](crates/ui-egui/src/panels/interchange_export.rs)

</details>



## Purpose and Scope

The `filmcraft-interchange` crate (`crates/interchange/`) provides timeline import and export capabilities for FilmCraft, supporting industry-standard exchange formats: CMX 3600 EDL (`.edl`), Final Cut Pro 7 XML (`xmeml`), FCPXML (versions 1.9–1.11), OpenTimelineIO JSON (`.otio`), Advanced Authoring Format (`.aaf`), and OMF Interchange 2.0 (`.omf`). 

Operating at Layer 2 (`L2`) of the workspace architecture, the interchange subsystem contains **no file I/O operations** `[crates/interchange/README.md:4-5]`. All time mathematics are exact, mapping document frames, SMPTE timecode, and rational time values onto integer [`filmcraft_time::Tick`] structures without rounding loss `[crates/interchange/src/lib.rs:20-22]`. Unmappable or unsupported features (such as graphic titles or adjustment layers) are recorded non-fatally in an interchange [`Report`] rather than causing export failures `[crates/interchange/src/lib.rs:15-18]`.

---

## 1. Interchange Architecture and Format Detection

The public interface centers around the [`Format`] enum, format sniffing via [`detect`], and conversion functions that accept or return raw byte buffers or strings alongside an [`ImportOptions`] or [`ExportOptions`] configuration `[crates/interchange/src/lib.rs:52-138]`.

```mermaid
graph TD
    subcode["Code Entity Space"]
    Bytes["&[u8] input buffer"] --> Detect["filmcraft_interchange::detect()"]
    Detect --> Match{Format}
    Match -->|Edl| EDL["crates/interchange/src/edl.rs"]
    Match -->|Fcp7Xml| FCP7["crates/interchange/src/fcp7.rs"]
    Match -->|Fcpxml| FCPXML["crates/interchange/src/fcpxml.rs"]
    Match -->|Otio| OTIO["crates/interchange/src/otio.rs"]
    Match -->|Aaf| AAF["crates/interchange/src/aaf/mod.rs"]
    Match -->|Omf| OMF["crates/interchange/src/omf/read.rs"]
    EDL --> Imported["filmcraft_interchange::Imported"]
    FCP7 --> Imported
    FCPXML --> Imported
    OTIO --> Imported
    AAF --> Comp["filmcraft_interchange::comp::Document"]
    OMF --> Comp
    Comp --> Imported
```
*Sources: `crates/interchange/src/lib.rs:52-138`, `crates/interchange/src/comp.rs:32-37`*

Importers produce an [`Imported`] structure containing a standalone [`Project`] fragment and a [`Report`]. Exporters consume a sequence reference from a project `[crates/interchange/src/lib.rs:15-18]`.

---

## 2. Text-Based and XML Formats

### CMX 3600 EDL (`edl.rs`)
The CMX 3600 parser handles title lines, FCM drop/non-drop frame markers, event lines (cuts, dissolves, wipes, key events), multi-channel audio configurations (`V`, `A`, `AA`, `AUD`), and `M2` motion lines `[crates/interchange/src/edl.rs:1-8]`. Comment extensions (`* FROM CLIP NAME:`, `* SOURCE FILE:`, `* EFFECT NAME:`, and `* LOC:`) are parsed to preserve clip metadata despite the format's lack of native track hierarchies `[crates/interchange/src/edl.rs:6-7]`.

### Final Cut Pro 7 XML (`fcp7.rs`)
Implements `xmeml` versions 4 and 5, matching the interchange format used by Adobe Premiere Pro `[crates/interchange/src/fcp7.rs:1-3]`. It supports project bins, clips, sequences, enabled/locked tracks, tick-exact source points (`pproTicksIn/Out`), nested sequences, generators (`Slug`, `Color`), and basic motion filters (scale, rotation, center, opacity, time remapping) with keyframes `[crates/interchange/src/fcp7.rs:4-11]`.

### FCPXML (`fcpxml.rs`)
Supports FCPXML versions 1.9 through 1.11 `[crates/interchange/src/fcpxml.rs:1]`. It bridges FilmCraft's traditional track-based model to FCPXML's magnetic timeline structure:
- **Primary Storyline (`spine`)**: Houses primary video and audio items `[crates/interchange/src/fcpxml.rs:3-5]`.
- **Connected Clips**: Secondary video tracks map to connected clips with `lane = track index`, while audio items map to negative lanes `[crates/interchange/src/fcpxml.rs:5-8]`.
- **Rational Time**: Fractions like `1001/24000s` convert directly to tick counts `[crates/interchange/src/fcpxml.rs:8-10]`.

### OpenTimelineIO (`otio.rs`)
Parses and generates OpenTimelineIO JSON (`.otio`) schemas (`Timeline.1`, `Stack.1`, `Track.1`, `Clip.1`, `Gap.1`, `Transition.1`, etc.) `[crates/interchange/src/otio.rs:1-6]`. Fields not natively represented in OTIO schemas (such as complex effect parameters, keyframes, color labels, track states, and custom generators) round-trip through the `metadata.filmcraft` JSON object `[crates/interchange/src/otio.rs:9-12]`.

```mermaid
graph TD
    subcode["Code Entity Space"]
    OTIOFile["Document .otio"] --> ParseOTIO["filmcraft_interchange::otio::import()"]
    ParseOTIO --> ReadRT["read_rt() RationalTime.1"]
    ParseOTIO --> Meta["metadata.filmcraft extraction"]
    ReadRT --> Ticks["filmcraft_time::Tick"]
    Meta --> ProjFrag["Project Fragment"]
    Ticks --> ProjFrag
    ProjFrag --> Builder["filmcraft_interchange::common::Builder"]
```
*Sources: `crates/interchange/src/otio.rs:34-77`, `crates/interchange/src/common.rs`*

---

## 3. Binary and Professional Containers: AAF and OMF

Advanced Authoring Format (`.aaf`) and OMF Interchange 2.0 (`.omf`) interchange are mediated through a format-neutral, mob-style composition model defined in `comp.rs` `[crates/interchange/src/comp.rs:1-10]`.

### Neutral Composition Model (`comp.rs`)
The [`Document`] structure holds compositions and source media definitions `[crates/interchange/src/comp.rs:32-37]`. Each [`Composition`] contains slots (tracks) whose sequence elements consist of fillers, source clips, and overlapping transitions `[crates/interchange/src/comp.rs:38-49]`.

```mermaid
graph TD
    subcode["Code Entity Space"]
    CompDoc["crate::comp::Document"] --> Composition["Composition"]
    Composition --> CTrack["CTrack (Picture / Sound)"]
    CTrack --> CItem["CItem (Filler / Clip / Transition)"]
    CItem --> CClip["CClip (Source Index, Duration, Gain)"]
    CClip --> Source["Source (Essence / File / Embedded)"]
```
*Sources: `crates/interchange/src/comp.rs:32-150`*

### AAF Serialisation (`aaf/`)
Complies with the AMWA *AAF Object Specification* v1.1, the *AAF Low-Level Container Specification* v1.0.1, and the *AAF Edit Protocol* (AMWA AS-01) `[crates/interchange/README.md:12-16]`. It builds upon Microsoft Compound File Binary (`.cfb`) storage `[crates/interchange/README.md:18]`. Object graphs are serialized and read back via binary structures implemented in `store.rs`, `read.rs`, and `write.rs` `[crates/interchange/src/aaf/store.rs]`.

### OMF Serialisation (`omf/`)
Complies with the Avid *OMF Interchange Specification* v2.0 (1997) and Apple's *Bento Specification* (revision 1.0d5) `[crates/interchange/README.md:19-20]`. It provides audio-post interchange capabilities by packing audio essence into Bento container structures (`HEAD`, `CMOB`, `MMOB`, `SMOB`, `WAVD`, `AIFD`) `[crates/interchange/README.md:19, 74-75]`.

---

## 4. Essence Handling and Media Consolidation (`essence.rs`)

When exporting to AAF or OMF, audio and video clips may require consolidation or embedding (trimmed media streams). 
- [`audio_needs`] scans the composition to identify media ranges required by the export `[crates/interchange/README.md:33-35]`.
- The host engine decodes or renders the requested audio segments and passes back an [`AudioEssence`] or written file references via [`MediaOptions`] `[crates/interchange/README.md:35-37]`.

---

## 5. Uncarried Features and Reporting

Certain high-level FilmCraft items—such as graphic (title) clips and adjustment layers—have no direct equivalent in standard interchange formats `[crates/interchange/README.md:42-45]`. Rather than failing silently, exporters record a warning entry in the interchange [`Report`] for every uncarried clip `[crates/interchange/README.md:42-47]`:

| Format | Export Representation | Re-import Behavior |
|---|---|---|
| **FCP7 XML** | Clip item without media (layers stored as filter IDs) | Skipped; import report warns about undefined files `[crates/interchange/README.md:50, 68]` |
| **FCPXML** | Clip without media | Dropped `[crates/interchange/README.md:51]` |
| **OTIO** | Clip with `MissingReference` and `filmcraft` metadata | Imported as offline media `[crates/interchange/README.md:52]` |
| **EDL** | Ordinary event on designated video track | Ordinary clip `[crates/interchange/README.md:53]` |
| **AAF** | Gap component | Omitted `[crates/interchange/README.md:54]` |
| **OMF** | Omitted (no video payload supported) | None `[crates/interchange/README.md:56]` |

*Sources: `crates/interchange/README.md:42-56`, `crates/interchange/tests/uncarried_clips.rs:1-125`*

---

# Page: Desktop UI (ui-egui)

# Desktop UI (ui-egui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/examples/bench_playback.rs](crates/ui-egui/examples/bench_playback.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/frames.rs](crates/ui-egui/src/frames.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/panels/dialogs.rs](crates/ui-egui/src/panels/dialogs.rs)
- [crates/ui-egui/src/panels/graphics.rs](crates/ui-egui/src/panels/graphics.rs)
- [crates/ui-egui/src/panels/mod.rs](crates/ui-egui/src/panels/mod.rs)
- [crates/ui-egui/src/panels/monitor.rs](crates/ui-egui/src/panels/monitor.rs)
- [crates/ui-egui/src/panels/project.rs](crates/ui-egui/src/panels/project.rs)
- [crates/ui-egui/src/panels/timeline.rs](crates/ui-egui/src/panels/timeline.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)

</details>



## Purpose and Scope

The `ui-egui` crate provides the desktop graphical user interface for FilmCraft, built using the `egui` immediate-mode GUI framework. Designed to be thin, the frontend owns only presentation state, GPU textures, the playback clock, and control-channel handlers [crates/ui-egui/src/lib.rs:1-5](). All state mutations and project alterations are routed directly through `filmcraft_engine::Session::execute` [crates/ui-egui/src/lib.rs:3-5](). 

The core application container struct is `FilmcraftApp`, which manages the `Session`, presentation state via `UiState`, a background `FrameServer` for frame rendering, audio output hooks, and automation registries [crates/ui-egui/src/lib.rs:139-160]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Input / Agent Control"] --> UI["UI Frontend Layer"]
        UI --> Engine["Engine Session"]
    end
    subgraph "Code Entity Space"
        User -->|Events| App["crate::FilmcraftApp"]
        App -->|Dispatch| State["crate::state::UiState"]
        App -->|Session Command| Sess["filmcraft_engine::Session"]
        App -->|Frame Fetch| Frames["crate::frames::FrameServer"]
    end
    style App fill:#f9f,stroke:#333,stroke-width:2px
    style Sess fill:#bbf,stroke:#333,stroke-width:2px
    style Frames fill:#bfb,stroke:#333,stroke-width:2px
```
*Sources: [crates/ui-egui/src/lib.rs:1-160](), [crates/ui-egui/src/state.rs:1-28]*

---

## 6.1 App Shell, State & Docking

The application lifecycle, window shell, docking layout, themes, icons, header modes, internationalization, and crash recovery mechanisms are managed within the app shell components. `FilmcraftApp` coordinates initialization, window resizing, audio device bindings via the `AudioOut` trait [crates/ui-egui/src/lib.rs:42-58](), and host dialog hooks (`HostHooks`) [crates/ui-egui/src/lib.rs:73-92]().

Non-project presentation properties—such as active tool modes (`Tool`), view scaling, timeline zoom/scroll offsets, and layout panel arrangements—are stored in `UiState` and serialized for configuration and control channel persistence [crates/ui-egui/src/state.rs:1-28]().

For deep technical details on the app shell, state management, tool modes, docking configurations, themes, icons, header states, localization, and crash handlers, see [App Shell, State & Docking](#6.1).

```mermaid
graph TD
    App["FilmcraftApp"] --> State["UiState"]
    State --> Tool["Tool Modes (Tool)"]
    State --> Timeline["TimelineView"]
    App --> Hooks["HostHooks"]
    App --> Audio["AudioOut"]
    style App fill:#fff,stroke:#333,stroke-width:1px
    style State fill:#fff,stroke:#333,stroke-width:1px
```
*Sources: [crates/ui-egui/src/lib.rs:42-160](), [crates/ui-egui/src/state.rs:1-28]*

---

## 6.2 Panels Reference

The UI presents an array of modular panels, including the Timeline, Source and Program Monitors, Project Bin manager, Effect Controls, Audio Track and Clip Mixers, Lumetri Color and Scopes, Essential Graphics, and media browsers [crates/ui-egui/src/panels/mod.rs:57-88](). 

Panels communicate layout interactions and drag-and-drop operations (such as dragging project items or effects onto the timeline) through transient temporary data contexts in `egui` [crates/ui-egui/src/panels/mod.rs:1-3]().

For detailed breakdowns of each panel's internal architecture, controls, mouse gestures, and layout logic, see [Panels Reference](#6.2).

```mermaid
graph TD
    PanelDispatch["panels::show"] --> Timeline["timeline::show"]
    PanelDispatch --> Monitor["monitor::show"]
    PanelDispatch --> Project["project::show"]
    PanelDispatch --> Effects["effects::show"]
    PanelDispatch --> Mixer["mixer::track_mixer"]
    style PanelDispatch fill:#fff,stroke:#333,stroke-width:1px
```
*Sources: [crates/ui-egui/src/panels/mod.rs:57-88](), [crates/ui-egui/src/panels/timeline.rs:155-161]*

---

## 6.3 Frame Server & Playback Performance

Background frame rendering, thumbnail generation, and playback prefetching are handled by the `FrameServer` [crates/ui-egui/src/frames.rs:1-9](). Worker threads evaluate prioritize jobs based on screen visibility and playback vectors, caching results in a byte-budgeted cache indexed by `FrameKey` structs [crates/ui-egui/src/frames.rs:1-50]().

Performance metrics, including frame decode and render timings, request hit rates, and recent job durations, are continuously tracked via `FrameStats` to support benchmarking and performance overlays [crates/ui-egui/src/frames.rs:97-148]().

For full details on worker thread scheduling, `FrameKey` cache eviction policies, playback resolution scaling, draft decoding modes, and performance benchmarking, see [Frame Server & Playback Performance](#6.3).

```mermaid
graph TD
    UIReq["Monitor / Playback Request"] --> FS["FrameServer"]
    FS --> WorkerPool["Background Worker Threads"]
    WorkerPool --> Cache["Byte-Budgeted Cache (FrameKey)"]
    Cache --> UI["UI Presentation Texture"]
    style FS fill:#fff,stroke:#333,stroke-width:1px
    style Cache fill:#fff,stroke:#333,stroke-width:1px
```
*Sources: [crates/ui-egui/src/frames.rs:1-98](), [crates/ui-egui/src/panels/monitor.rs:1-7]*

---

## 6.4 Menus & UI Commands

Frontend actions, view toggles, panel shortcuts, and menu layouts are organized via the `UI_COMMANDS` constant array and dispatched through `menus::invoke` [crates/ui-egui/src/menus.rs:1-4](). This system bridges native OS menu bars, keyboard shortcut bindings, and programmatic control requests from external automation agents.

For complete specifications on the `UI_COMMANDS` registry, menu tree dispatch structures, native menu event bridging, and automation identifiers, see [Menus & UI Commands](#6.4).

```mermaid
graph TD
    InputSrc["User Shortcut / Native Menu / Control Request"] --> Invoke["menus::invoke"]
    Invoke --> UICom["UI_COMMANDS Registry"]
    Invoke --> EngineSess["Session Execution"]
    style Invoke fill:#fff,stroke:#333,stroke-width:1px
    style UICom fill:#fff,stroke:#333,stroke-width:1px
```
*Sources: [crates/ui-egui/src/menus.rs:1-24](), [crates/ui-egui/src/control.rs:84-95]*

---

# Page: App Shell, State & Docking

# App Shell, State & Docking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ATTRIBUTION.md](ATTRIBUTION.md)
- [NOTICE](NOTICE)
- [apps/filmcraft/src/native_menu.rs](apps/filmcraft/src/native_menu.rs)
- [crates/text/README.md](crates/text/README.md)
- [crates/text/src/fonts.rs](crates/text/src/fonts.rs)
- [crates/text/src/lib.rs](crates/text/src/lib.rs)
- [crates/ui-egui/examples/bench_playback.rs](crates/ui-egui/examples/bench_playback.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/dock.rs](crates/ui-egui/src/dock.rs)
- [crates/ui-egui/src/frames.rs](crates/ui-egui/src/frames.rs)
- [crates/ui-egui/src/header.rs](crates/ui-egui/src/header.rs)
- [crates/ui-egui/src/icons.rs](crates/ui-egui/src/icons.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/panels/dialogs.rs](crates/ui-egui/src/panels/dialogs.rs)
- [crates/ui-egui/src/panels/graphics.rs](crates/ui-egui/src/panels/graphics.rs)
- [crates/ui-egui/src/panels/mod.rs](crates/ui-egui/src/panels/mod.rs)
- [crates/ui-egui/src/panels/monitor.rs](crates/ui-egui/src/panels/monitor.rs)
- [crates/ui-egui/src/panels/project.rs](crates/ui-egui/src/panels/project.rs)
- [crates/ui-egui/src/panels/timeline.rs](crates/ui-egui/src/panels/timeline.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)
- [crates/ui-egui/src/theme.rs](crates/ui-egui/src/theme.rs)

</details>



## Purpose and Scope
This page documents the architecture of the `filmcraft-ui-egui` frontend crate (`crates/ui-egui`). FilmCraft's user interface is designed to be a thin presentation layer over the headless engine (`filmcraft_engine::Session`). All mutations to the project document model flow exclusively through explicit engine command execution, while the UI crate maintains presentation state, window docking layouts, playback clocks, themes, iconography, internationalization (i18n), and crash recovery hooks.

Sources: [crates/ui-egui/src/lib.rs:1-6]()

---

## FilmcraftApp Lifecycle & State Ownership

The central entry point for the egui frontend is `FilmcraftApp`, which owns the editing session, UI presentation state, design tokens, frame servers, audio output hooks, and automation registries [crates/ui-egui/src/lib.rs:139-160]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        FA["FilmcraftApp"] --> S["Session"]
        FA --> US["UiState"]
        FA --> TK["Tokens"]
        FA --> FS["FrameServer"]
        FA --> PB["Playback"]
        FA --> AO["AudioOut"]
        FA --> HH["HostHooks"]
        FA --> AR["automation::Registry"]
    end

    style FA fill:#fff,stroke:#333,stroke-width:2px
    style S fill:#fff,stroke:#333,stroke-width:2px
    style US fill:#fff,stroke:#333,stroke-width:2px
    style FS fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: `FilmcraftApp` structure bridging state ownership.*

### Core Structures
- `FilmcraftApp`: Manages top-level application state, bridging egui rendering frames to `Session` execution [crates/ui-egui/src/lib.rs:139-160]().
- `Session`: Headless project state and command executor imported from `filmcraft_engine` [crates/ui-egui/src/lib.rs:31]()
- `Playback`: Tracks playhead status, looping flags, anchor ticks, wall-clock timing, and preroll buffers [crates/ui-egui/src/lib.rs:111-131]().
- `AudioOut`: Platform-agnostic trait for audio rendering (`cpal` on desktop, WebAudio on web), feeding interleaved float buffers to the audio thread [crates/ui-egui/src/lib.rs:42-58]().
- `HostHooks`: Callbacks for native platform integration such as file pickers, folder selectors, project open/save dialogs, and native menu updates [crates/ui-egui/src/lib.rs:73-92]().

Sources: [crates/ui-egui/src/lib.rs:31-160]()

---

## UI State & Tool Modes

UI-specific options—such as active editing tools, playback resolutions, header view modes, and timeline scroll offsets—are decoupled from the project file and stored in `UiState` [crates/ui-egui/src/state.rs:1-3]().

### The Tool Enumeration
FilmCraft supports 16 professional editing tools modeled after Adobe Premiere Pro, mapped via the `Tool` enum [crates/ui-egui/src/state.rs:9-28](). Each tool exposes metadata such as display name, keyboard shortcut equivalents, and iconography [crates/ui-egui/src/state.rs:49-107]().

- **Selection (`V`)**: General-purpose clip manipulation and selection [crates/ui-egui/src/state.rs:71]()
- **Track Select Forward (`A`) / Backward (`Shift+A`)**: Selects all clips forward or backward on a track [crates/ui-egui/src/state.rs:72-73]()
- **Ripple (`B`) & Rolling (`N`)**: Trimming tools that affect adjacent clips or maintain total sequence duration [crates/ui-egui/src/state.rs:74-75]()
- **Razor (`C`)**: Splits clips at specific timeline timecodes [crates/ui-egui/src/state.rs:78]()
- **Slip (`Y`) & Slide (`U`)**: Internal content shifting or track position swapping without changing duration [crates/ui-egui/src/state.rs:79-80]()
- **Pen (`P`), Rectangle, Ellipse**: Vector graphics and mask creation tools [crates/ui-egui/src/state.rs:81-84]()

### Timeline View and Playback Resolution
- `TimelineView`: Controls pixels-per-second (pps), timeline scroll positions, vertical/horizontal track splits, waveform displays, and follow-playhead behavior [crates/ui-egui/src/state.rs:173-201]().
- `PlaybackRes`: Controls render downscaling (`Full`, `Half`, `Quarter`, `Eighth`, `Sixteenth`) to optimize real-time frame server performance [crates/ui-egui/src/state.rs:131-160]().

Sources: [crates/ui-egui/src/state.rs:1-201]()

---

## Dock Layout & Workspaces

The egui interface uses a custom recursive docking layout engine (`dock.rs`) that divides panel containers into splits and tabs, supporting saved multi-panel workspaces (Editing, Assembly, Color, Effects, Audio, Captions) [crates/ui-egui/src/dock.rs]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        DN["DockNode::Split"] --> D1["DockNode::Leaf (Timeline)"]
        DN --> D2["DockNode::Leaf (Program Monitor)"]
        DN2["DockNode::Tabs"] --> T1["PanelKind::Project"]
        DN2 --> T2["PanelKind::MediaBrowser"]
    end

    style DN fill:#fff,stroke:#333,stroke-width:2px
    style D1 fill:#fff,stroke:#333,stroke-width:2px
    style D2 fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Recursive dock node representation in layout trees.*

- `PanelKind`: Enumerates all dockable panels (e.g., `Timeline`, `Program`, `Source`, `Project`, `Effects`, `AudioTrackMixer`, `LumetriColor`) [crates/ui-egui/src/panels/mod.rs:57-88]().
- Workspace presets adjust panel arrangement layouts instantly via keyboard shortcuts (e.g., `Alt+Shift+1` through `6`) [crates/ui-egui/src/menus.rs:91-98]().

Sources: [crates/ui-egui/src/dock.rs](), [crates/ui-egui/src/panels/mod.rs:57-88]()

---

## Theme System & Design Tokens

Visual styling is governed by design tokens defined in `theme.rs`, supporting multiple theme variants (`ThemeKind::Dark`, `ThemeKind::Medium`, `ThemeKind::Light`) [crates/ui-egui/src/theme.rs:11-19]().

- `Tokens`: Contains concrete `Color32` values and layout metrics for panels, tabs, headers, playheads, track backgrounds, selection borders, and render bars (red/yellow/green caching indicators) [crates/ui-egui/src/theme.rs:47-99]().
- Values are calibrated directly from dark UI measurements of professional non-linear editing suites [crates/ui-egui/src/theme.rs:102-104]().

Sources: [crates/ui-egui/src/theme.rs:1-170]()

---

## Header, Icons & i18n

- **Header (`header.rs`)**: Manages the top-level application bar containing workspace mode switchers (`Import`, `Edit`, `Export`), project naming, sync status, and workspace selectors.
- **Icons (`icons.rs`)**: Vector and raster icon sets providing tool symbols, playback controls, and panel indicators.
- **i18n (`i18n.rs`)**: Internationalization translation dictionaries supporting localized strings (e.g., English and Japanese UI options) integrated with native menu bridges [apps/filmcraft/src/native_menu.rs:94-110]().

Sources: [crates/ui-egui/src/header.rs](), [crates/ui-egui/src/icons.rs](), [crates/ui-egui/src/i18n.rs](), [apps/filmcraft/src/native_menu.rs:94-110]()

---

## Crash Handling & Recovery

To maintain FilmCraft's zero-crash policy and robust recovery guarantees, the frontend incorporates panic containment and session journaling (`crash.rs`) [crates/ui-egui/src/crash.rs]().

- **Recovery Dialog**: Upon startup, if an ungraceful termination or crash left unsaved changes in the recovery journal, a recovery prompt dialog appears (`Dialog::Recovery`) offering to restore the workspace [crates/ui-egui/src/lib.rs:101-103]().
- **Panic Isolation**: Worker threads and frame renderers isolate panics so that rendering failures or decoding errors drop individual frames without destabilizing the main application window or session state [crates/ui-egui/src/frames.rs:106-108]().

Sources: [crates/ui-egui/src/crash.rs](), [crates/ui-egui/src/lib.rs:95-109](), [crates/ui-egui/src/frames.rs:106-108]()

---

# Page: Panels Reference

# Panels Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/examples/bench_playback.rs](crates/ui-egui/examples/bench_playback.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/frames.rs](crates/ui-egui/src/frames.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/links.rs](crates/ui-egui/src/links.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/panels/dialogs.rs](crates/ui-egui/src/panels/dialogs.rs)
- [crates/ui-egui/src/panels/effect_controls.rs](crates/ui-egui/src/panels/effect_controls.rs)
- [crates/ui-egui/src/panels/effects.rs](crates/ui-egui/src/panels/effects.rs)
- [crates/ui-egui/src/panels/graphics.rs](crates/ui-egui/src/panels/graphics.rs)
- [crates/ui-egui/src/panels/import_mode.rs](crates/ui-egui/src/panels/import_mode.rs)
- [crates/ui-egui/src/panels/media_dialogs.rs](crates/ui-egui/src/panels/media_dialogs.rs)
- [crates/ui-egui/src/panels/misc.rs](crates/ui-egui/src/panels/misc.rs)
- [crates/ui-egui/src/panels/mod.rs](crates/ui-egui/src/panels/mod.rs)
- [crates/ui-egui/src/panels/monitor.rs](crates/ui-egui/src/panels/monitor.rs)
- [crates/ui-egui/src/panels/project.rs](crates/ui-egui/src/panels/project.rs)
- [crates/ui-egui/src/panels/timeline.rs](crates/ui-egui/src/panels/timeline.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)
- [crates/ui-egui/tests/links_ui.rs](crates/ui-egui/tests/links_ui.rs)
- [crates/ui-egui/tests/media_ui.rs](crates/ui-egui/tests/media_ui.rs)

</details>



This page documents the technical implementation and data flow of the egui-based panel subsystem in FilmCraft (`crates/ui-egui`) [crates/ui-egui/src/lib.rs:1-6](). Panels are thin presentation layers that map user interaction and state to engine commands (`Session::execute`) [crates/ui-egui/src/lib.rs:3-5]() or manage frontend-only view state ([`state::UiState`] and [`panels::project::ProjectPanelUi`]) [crates/ui-egui/src/state.rs:1-2](), [crates/ui-egui/src/panels/project.rs:82-97](). 

---

## 1. Panel Dispatch and Architecture

The panel entry point [`panels::show`] dispatches rendering and event handling based on the active [`PanelKind`] enumeration [crates/ui-egui/src/panels/mod.rs:57-88](). Drag-and-drop operations (project items, effects, templates) are coordinated via egui temporary storage (`DragPayload`) [crates/ui-egui/src/panels/mod.rs:90-137]().

```mermaid
graph TD
    UI["FilmcraftApp::update"] --> Dock["dock::show"]
    Dock --> PanelMod["panels::show(app, ui, PanelKind, rect)"]
    PanelMod -->|PanelKind::Timeline| Tl["timeline::show"]
    PanelMod -->|PanelKind::Program| MonPrg["monitor::show (Program)"]
    PanelMod -->|PanelKind::Source| MonSrc["monitor::show (Source)"]
    PanelMod -->|PanelKind::Project| Proj["project::show"]
    PanelMod -->|PanelKind::EffectControls| EC["effect_controls::show"]
    PanelMod -->|PanelKind::AudioTrackMixer| Mixer["mixer::track_mixer"]
    PanelMod -->|PanelKind::Dialogs| Dialogs["dialogs::show"]

    subclass PanelMod code-entity
    subclass Tl code-entity
    subclass MonPrg code-entity
    subclass Proj code-entity
```
*Sources: [crates/ui-egui/src/panels/mod.rs:57-88](), [crates/ui-egui/src/panels/timeline.rs:155-196]()*

---

## 2. Timeline Panel (`crates/ui-egui/src/panels/timeline.rs`)

The Timeline panel implements a Premiere Pro-style non-linear editing timeline complete with a blue playhead timecode header, ruler, track headers, and GPU-accelerated track rendering [crates/ui-egui/src/panels/timeline.rs:1-11]().

### Key Structures and Data Flow
- **`TlState`**: Tracks transient mouse gestures (`Drag`), cached waveform peak buffers (`peaks`, `peaks_pending`), and zoom anchor states [crates/ui-egui/src/panels/timeline.rs:33-46]().
- **`Drag` Enum**: Represents all interactive timeline mouse actions, including `Scrub`, `Move`, `Trim`, `Roll`, `Slip`, `Slide`, `Stretch`, `Remix`, and `Marquee` selection [crates/ui-egui/src/panels/timeline.rs:59-109]().
- **`Layout` Struct**: Encapsulates spatial calculations, mapping timeline [`Tick`] values to screen X coordinates (`x_of`) and pixel offsets back to ticks (`tick_at`) [crates/ui-egui/src/panels/timeline.rs:121-139]().
- **Zoom Animation**: Uses critically damped exponential easing (`v.pps += (v.target_pps - v.pps) * k`) anchored under the cursor position via `zoom_about` [crates/ui-egui/src/panels/timeline.rs:8-9](), [crates/ui-egui/src/panels/timeline.rs:141-149]().

```mermaid
graph TD
    MouseEvent["egui::PointerButton::Primary"] --> HitTest["Layout::row_at / tick_at"]
    HitTest --> SetDrag["TlState { drag: Some(Drag::Move/Trim/etc) }"]
    SetDrag --> RenderFrame["Draw Track Items & Clips via egui Painter"]
    RenderFrame --> EmitAction["Execute Engine Command or Update Session State"]

    subclass SetDrag code-entity
    subclass HitTest code-entity
    subclass Layout code-entity
```
*Sources: [crates/ui-egui/src/panels/timeline.rs:33-149](), [crates/ui-egui/src/panels/timeline.rs:155-196]()*

---

## 3. Monitors: Source and Program (`crates/ui-egui/src/panels/monitor.rs`)

Monitors render sequence composites or media source frames utilizing background workers via [`FrameServer`] [crates/ui-egui/src/panels/monitor.rs:1-7]().

### Core Responsibilities
- **`Which::Program` vs `Which::Source`**: Differentiates between sequence playback (`Target::Sequence`) and raw item/subclip inspection (`Target::Item`) [crates/ui-egui/src/panels/monitor.rs:20-72]().
- **Resolution Scaling**: Requests frames at the smaller of playback resolution (`PlaybackRes`) and on-screen rect size to avoid rendering unnecessary high-resolution pixel buffers [crates/ui-egui/src/panels/monitor.rs:3-5](), [crates/ui-egui/src/state.rs:131-161]().
- **Display Modes**: Supports composite view, alpha channel inspection, individual RGB color channels, multi-camera angle grids (`display_mode`), and comparison view (`DisplayMode::Comparison`) [crates/ui-egui/src/panels/monitor.rs:75-134]().

```mermaid
graph TD
    MonitorShow["monitor::show(app, ui, rect, Which)"] --> ResolveTarget["Target::Sequence or Target::Item"]
    ResolveTarget --> CheckDisplay["DisplayMode: Composite / Alpha / Waveform / Compare"]
    CheckDisplay --> FrameReq["FrameServer::request(FrameKey)"]
    FrameReq --> TextureUpload["egui::TextureHandle Upload & Paint"]

    subclass MonitorShow code-entity
    subclass FrameServer code-entity
    subclass FrameKey code-entity
```
*Sources: [crates/ui-egui/src/panels/monitor.rs:26-144](), [crates/ui-egui/src/frames.rs:23-51]()*

---

## 4. Project Panel & Bin Tree (`crates/ui-egui/src/panels/project.rs`)

The Project panel manages bins, media items, sequences, and search/filtering [crates/ui-egui/src/panels/project.rs:1-13]().

### State Management
- **`ProjectPanelUi`**: Tracks the active root bin, open bin tabs (`BinTab`), inline renaming state (`Rename`), hover-scrubbing parameters (`Hover`), and modal dialogs (`ProjectDialog`) [crates/ui-egui/src/panels/project.rs:46-97]().
- **`View` & `Inst`**: Determines whether a panel instance renders the main project view or an isolated bin tab (`Inst::Main` vs `Inst::Tab`) [crates/ui-egui/src/panels/project.rs:99-154]().
- **View Modes**: Supports List, Icon, and Freeform view modes (`ViewMode`), font size scaling, and metadata column customization [crates/ui-egui/src/panels/project.rs:1-12](), [crates/ui-egui/src/panels/project.rs:164-167]().

```mermaid
graph TD
    ProjectShow["project::show"] --> GetInst["shown_inst(app) -> Inst::Main / Inst::Tab"]
    GetInst --> ResolveView["view_of(app, inst) -> View"]
    ResolveView --> RenderMode["Render List / Icon / Freeform View"]
    RenderMode --> HandleActions["Dispatch project.view.* or session commands"]

    subclass ProjectShow code-entity
    subclass view_of code-entity
    subclass ProjectPanelUi code-entity
```
*Sources: [crates/ui-egui/src/panels/project.rs:82-178]()*

---

## 5. Effects and Effect Controls (`crates/ui-egui/src/panels/effect_controls.rs`)

The Effect Controls panel displays fixed intrinsic effects (Motion, Opacity, Time Remapping) followed by standard applied effects for the currently selected clip [crates/ui-egui/src/panels/effect_controls.rs:1-4](), [crates/ui-egui/src/panels/effect_controls.rs:82-84]().

### Implementation Details
- **Selection Resolution**: `selected_clip` scans sequence selections, prioritizing video items over audio items [crates/ui-egui/src/panels/effect_controls.rs:16-29]().
- **Keyframe Lane**: Provides a mini-ruler scaled to the clip's duration (`it.duration`), allowing click-to-seek operations directly within the panel header [crates/ui-egui/src/panels/effect_controls.rs:55-73]().
- **Parameter Schemas**: Generates sliders, checkboxes, and draggers dynamically from effect parameter definitions, routing changes through command actions like `effects.toggleEnabled` and `effects.reset` [crates/ui-egui/src/panels/effect_controls.rs:82-121]().

```mermaid
graph TD
    ECShow["effect_controls::show"] --> SelectClip["selected_clip(app) -> Option<ClipId, TrackItem>"]
    SelectClip --> SortFX["Sort intrinsic fixed effects first"]
    SortFX --> RenderLane["Render Keyframe Lane & Scrub Bar"]
    SortFX --> RenderParams["Iterate Effect Instances & Schema Parameters"]
    RenderParams --> DispatchCmd["Push actions to session execute"]

    subclass ECShow code-entity
    subclass selected_clip code-entity
    subclass EffectInstance code-entity
```
*Sources: [crates/ui-egui/src/panels/effect_controls.rs:16-121]()*

---

## 6. Audio Mixers, Media Browser, Masks & Miscellaneous Panels

### Audio Mixers (`crates/ui-egui/src/panels/mixer.rs`)
- **Track Mixer (`mixer::track_mixer`)**: Provides channel strips for sequence audio tracks, submixes, volume faders, pan controls, sends/inserts, and mute/solo toggles [crates/ui-egui/src/panels/mod.rs:76]().
- **Clip Mixer (`mixer::clip_mixer`)**: Controls per-clip volume and balance adjustments [crates/ui-egui/src/panels/mod.rs:77]().

### Media Browser (`crates/ui-egui/src/panels/media_browser.rs`)
- Navigates local filesystems and volumes to ingest and preview media assets prior to importing them into the project bin [crates/ui-egui/src/panels/mod.rs:75]().

### Masks (`crates/ui-egui/src/panels/masks.rs`)
- Manages vector shape masks (ellipse, rectangle, bezier pen) applied to effects for localized color grading or effect masking [crates/ui-egui/src/panels/mod.rs:20]().

### Miscellaneous Panels (`crates/ui-egui/src/panels/misc.rs`)
- **History**: Displays the undo/redo stack.
- **Markers**: Lists sequence and clip markers.
- **Info**: Displays metadata and technical details of selected media items [crates/ui-egui/src/panels/mod.rs:72-74]().

```mermaid
graph TD
    MiscPanel["panels::show"] -->|PanelKind::History| History["misc::history"]
    MiscPanel -->|PanelKind::Markers| Markers["misc::markers"]
    MiscPanel -->|PanelKind::Info| Info["misc::info"]
    MiscPanel -->|PanelKind::MediaBrowser| MB["media_browser::show"]
    MiscPanel -->|PanelKind::AudioTrackMixer| TM["mixer::track_mixer"]

    subclass MiscPanel code-entity
    subclass History code-entity
    subclass TM code-entity
```
*Sources: [crates/ui-egui/src/panels/mod.rs:67-85](), [crates/ui-egui/src/panels/misc.rs:1-1]()*

---

## 7. Modal Dialogs System (`crates/ui-egui/src/panels/dialogs.rs`)

Modal dialogs and floating windows are handled centrally via `dialogs::show` [crates/ui-egui/src/panels/dialogs.rs:1-65](). 

### Architecture
- **`Dialog` Enum**: Defines modal overlays such as `About`, `Shortcuts`, `NewSequence`, `Preferences`, `Recovery`, `RevertConfirm`, `AudioGain`, and `DeleteTracks` [crates/ui-egui/src/lib.rs:95-109](), [crates/ui-egui/src/panels/dialogs.rs:22-61]().
- **Specialized Dialog Modules**: Dispatches specific dialog bodies to domain-specific modules (e.g., `clip_dialogs`, `color_dialogs`, `menu_dialogs`, `settings`) [crates/ui-egui/src/panels/dialogs.rs:7-21]().
- **Automation Integration**: Exposes explicit widget automation IDs (e.g., `audioGain.ok`, `deleteTracks.video`) to facilitate automated testing and script control over modal interactions [crates/ui-egui/src/panels/dialogs.rs:72-154]().

```mermaid
graph TD
    ContextUpdate["egui::Context"] --> DialogShow["dialogs::show(app, ctx)"]
    DialogShow --> MatchDialog{app.dialog}
    MatchDialog -->|Dialog::AudioGain| AudioGainFn["audio_gain(app, ctx)"]
    MatchDialog -->|Dialog::DeleteTracks| DeleteTracksFn["delete_tracks(app, ctx)"]
    MatchDialog -->|Dialog::Preferences| PrefsFn["settings::show"]
    AudioGainFn --> ExecuteCommand["app.session.execute(clip.audioGain)"]

    subclass DialogShow code-entity
    subclass audio_gain code-entity
    subclass Dialog code-entity
```
*Sources: [crates/ui-egui/src/lib.rs:95-109](), [crates/ui-egui/src/panels/dialogs.rs:1-65]()*

---

# Page: Frame Server & Playback Performance

# Frame Server & Playback Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/settings.rs](crates/engine/src/settings.rs)
- [crates/gpu/src/blend_tests.rs](crates/gpu/src/blend_tests.rs)
- [crates/ui-egui/examples/bench/fixtures.rs](crates/ui-egui/examples/bench/fixtures.rs)
- [crates/ui-egui/examples/bench/main.rs](crates/ui-egui/examples/bench/main.rs)
- [crates/ui-egui/examples/bench/playback.rs](crates/ui-egui/examples/bench/playback.rs)
- [crates/ui-egui/examples/bench/sections.rs](crates/ui-egui/examples/bench/sections.rs)
- [crates/ui-egui/examples/bench_playback.rs](crates/ui-egui/examples/bench_playback.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/frames.rs](crates/ui-egui/src/frames.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/panels/dialogs.rs](crates/ui-egui/src/panels/dialogs.rs)
- [crates/ui-egui/src/panels/graphics.rs](crates/ui-egui/src/panels/graphics.rs)
- [crates/ui-egui/src/panels/mod.rs](crates/ui-egui/src/panels/mod.rs)
- [crates/ui-egui/src/panels/monitor.rs](crates/ui-egui/src/panels/monitor.rs)
- [crates/ui-egui/src/panels/project.rs](crates/ui-egui/src/panels/project.rs)
- [crates/ui-egui/src/panels/timeline.rs](crates/ui-egui/src/panels/timeline.rs)
- [crates/ui-egui/src/perf.rs](crates/ui-egui/src/perf.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)

</details>



This page details the implementation of the background frame rendering subsystem, caching, playback scheduling, resolution scaling, and performance diagnostics in the FilmCraft `ui-egui` frontend (`crates/ui-egui`) and its interaction with the headless engine core (`crates/engine`).

---

## 1. FrameServer Architecture & Worker Threads

The `FrameServer` runs a pool of worker threads that asynchronously pull prioritized jobs—such as the frame currently required on-screen, upcoming frames needed for smooth playback prefetch, or background thumbnails—and populates a thread-safe cache (`crates/ui-egui/src/frames.rs`).

```mermaid
graph TD
    UI["FilmcraftApp / Monitors"] -->|"requests FrameKey"| FS["FrameServer"]
    FS -->|"pushes Job"| Q["Shared.queue (Mutex<VecDeque<Job>>"]
    Q -->|"Condvar notify"| W["Worker Threads"]
    W -->|"decodes / composites"| C["Shared.done (Cache)"]
    W -->|"records stats"| S["Shared.stats / profiling"]
    
    subgraph CodeSpace ["Code Entity Space"]
        FS -.->|"defined in"| F1["crates/ui-egui/src/frames.rs:82-99"]
        W -.->|"worker loop"| F2["crates/ui-egui/src/frames.rs"]
        C -.->|"stores in"| F3["crates/ui-egui/src/frames.rs:85"]
    end
```

Sources: `crates/ui-egui/src/frames.rs:64-99`

---

## 2. FrameKey Cache & Target Definitions

Frames are identified and retrieved via `FrameKey`, which encapsulates a target type, a frame index, scale factor, project revision, and a draft-decoding flag (`crates/ui-egui/src/frames.rs`).

```mermaid
graph LR
    FK["FrameKey"] --> T["Target (Sequence / Item / Plan)"]
    FK --> F["frame (i64)"]
    FK --> S["size (u32)"]
    FK --> R["revision (u64)"]
    FK --> D["draft (bool)"]

    subgraph StructDefinitions ["Code Structs"]
        FK -.-> S1["crates/ui-egui/src/frames.rs:39-50"]
        T -.-> S2["crates/ui-egui/src/frames.rs:24-36"]
    end
```

### Target Types
* `Target::Sequence(ItemId)`: Composite of a sequence at a timeline time (`crates/ui-egui/src/frames.rs`).
* `Target::Item(ItemId)`: Single project item at a media time for Source monitors or thumbnails (`crates/ui-egui/src/frames.rs`).
* `Target::SequencePlan(ItemId)`: GPU frame plan of a sequence (`crates/ui-egui/src/frames.rs`).
* `Target::MulticamGrid` / `Target::MulticamAngle`: Multi-camera angle source views (`crates/ui-egui/src/frames.rs`).

Draft playback mode (`draft_playback`) automatically requests low-resolution approximate non-reference pictures when playback conditions demand it (`crates/ui-egui/src/frames.rs`).

Sources: `crates/ui-egui/src/frames.rs:24-56`

---

## 3. Playback Scheduling & Clock Synchronization

Playback state is managed by the `Playback` struct within `FilmcraftApp` (`crates/ui-egui/src/lib.rs`). It tracks whether playback is active, the playback speed, looping status, anchor wall-clock time (`anchor_time`), anchor timeline ticks (`anchor_tick`), and audio clock synchronization (`audio_clock`).

When audio output is active via the `AudioOut` trait (`crates/ui-egui/src/lib.rs`), playback is driven by the audio device's consumed frames or callback ticks. When unclocked or relying purely on video timing, egui's frame intervals drive time advancement. Preroll mechanisms (`preroll`, `preroll_ready`) ensure frames are fully buffered before the playhead starts moving (`crates/ui-egui/src/lib.rs`).

Sources: `crates/ui-egui/src/lib.rs:42-58`, `crates/ui-egui/src/lib.rs:112-131`

---

## 4. Playback Resolution & Scaling

To maintain high framerates during real-time playback, FilmCraft supports fractional playback resolutions via `PlaybackRes` (`crates/ui-egui/src/state.rs`):

| Resolution Enum | Label | Scale Factor |
|-----------------|-------|--------------|
| `PlaybackRes::Full` | `Full` | `1.0` (`crates/ui-egui/src/state.rs`) |
| `PlaybackRes::Half` | `1/2` | `0.5` (`crates/ui-egui/src/state.rs`) |
| `PlaybackRes::Quarter` | `1/4` | `0.25` (`crates/ui-egui/src/state.rs`) |
| `PlaybackRes::Eighth` | `1/8` | `0.125` (`crates/ui-egui/src/state.rs`) |
| `PlaybackRes::Sixteenth` | `1/16` | `0.0625` (`crates/ui-egui/src/state.rs`) |

Monitors request frames scaled to the smaller of the selected `PlaybackRes` factor or the panel's on-screen layout bounds, avoiding unnecessary 4K decoding overhead on compact monitor viewports (`crates/ui-egui/src/panels/monitor.rs`).

Sources: `crates/ui-egui/src/state.rs:131-161`, `crates/ui-egui/src/panels/monitor.rs:4-7`

---

## 5. UI Performance Overlays and Benchmarking

Performance metrics are gathered via `FrameStats` and individual `JobRecord` entries when profiling is active (`crates/ui-egui/src/frames.rs`).

```mermaid
graph TD
    FS["FrameServer"] -->|"records timing"| JR["JobRecord"]
    JR -->|accumulates| FStats["FrameStats"]
    FStats -->|"to_json()"| API["perf.stats endpoint"]
    API --> UI["UI Inspector / Benchmark Tool"]

    subgraph PerfCode ["Code Entities"]
        FStats -.-> C1["crates/ui-egui/src/frames.rs:102-148"]
        JR -.-> C2["crates/ui-egui/src/frames.rs:151-165"]
        API -.-> C3["crates/ui-egui/src/perf.rs"]
    end
```

### Benchmarking Suites
Headless benchmarking commands (`cargo xtask bench-playback` or `bench_playback`) exercise sequential decoding throughput across diverse codecs (H.264, HEVC, VP9, AV1, ProRes), cold seek performance under varying catch-up policies (`full`, `keep 2 s`, `late`), and end-to-end playback scheduling (`crates/ui-egui/examples/bench/sections.rs`, `crates/ui-egui/examples/bench_playback.rs`).

Sources: `crates/ui-egui/src/frames.rs:102-165`, `crates/ui-egui/examples/bench/sections.rs:40-146`, `crates/ui-egui/examples/bench_playback.rs:1-13`

---

# Page: Menus & UI Commands

# Menus & UI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ATTRIBUTION.md](ATTRIBUTION.md)
- [NOTICE](NOTICE)
- [apps/filmcraft/src/native_menu.rs](apps/filmcraft/src/native_menu.rs)
- [crates/engine/src/clip_ops.rs](crates/engine/src/clip_ops.rs)
- [crates/engine/src/clip_ops_tests.rs](crates/engine/src/clip_ops_tests.rs)
- [crates/engine/src/project_tools.rs](crates/engine/src/project_tools.rs)
- [crates/engine/src/shortcuts_tests.rs](crates/engine/src/shortcuts_tests.rs)
- [crates/text/README.md](crates/text/README.md)
- [crates/text/src/fonts.rs](crates/text/src/fonts.rs)
- [crates/text/src/lib.rs](crates/text/src/lib.rs)
- [crates/ui-egui/examples/bench_playback.rs](crates/ui-egui/examples/bench_playback.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/frames.rs](crates/ui-egui/src/frames.rs)
- [crates/ui-egui/src/header.rs](crates/ui-egui/src/header.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/panels/dialogs.rs](crates/ui-egui/src/panels/dialogs.rs)
- [crates/ui-egui/src/panels/graphics.rs](crates/ui-egui/src/panels/graphics.rs)
- [crates/ui-egui/src/panels/media_browser.rs](crates/ui-egui/src/panels/media_browser.rs)
- [crates/ui-egui/src/panels/menu_dialogs.rs](crates/ui-egui/src/panels/menu_dialogs.rs)
- [crates/ui-egui/src/panels/mod.rs](crates/ui-egui/src/panels/mod.rs)
- [crates/ui-egui/src/panels/monitor.rs](crates/ui-egui/src/panels/monitor.rs)
- [crates/ui-egui/src/panels/project.rs](crates/ui-egui/src/panels/project.rs)
- [crates/ui-egui/src/panels/timeline.rs](crates/ui-egui/src/panels/timeline.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)
- [crates/ui-egui/src/theme.rs](crates/ui-egui/src/theme.rs)
- [crates/ui-egui/tests/menus_ui.rs](crates/ui-egui/tests/menus_ui.rs)

</details>



## Purpose and Scope
This page documents the menu system, UI command table (`UI_COMMANDS`), frontend command dispatching (`menus::invoke`), native platform menu bridging, and the automation identifier (`automation id`) infrastructure in FilmCraft's egui frontend (`crates/ui-egui`). 

FilmCraft maintains a clean separation between headless engine logic (`filmcraft_engine`) and frontend presentation (`crates/ui-egui`). While project edits and data transformations flow through `Session::execute`, user interface operations—such as tool selection, panel visibility, zoom levels, view modes, and playback transport—are managed via the UI command table and `menus::invoke` [crates/ui-egui/src/lib.rs:1-5](), [crates/ui-egui/src/menus.rs:1-4]().

---

## 1. The UI Command Table (`UI_COMMANDS`)
Frontend-only commands (tools, view adjustments, workspace layouts, and playback state) are defined as static metadata structs (`UiCommand`) in `crates/ui-egui/src/menus.rs`.

Each command is represented by the `UiCommand` structure:
```rust
pub struct UiCommand {
    pub id: &'static str,
    pub label: &'static str,
    pub menu: &'static [&'static str],
    pub shortcut: Option<&'static str>,
}
```
*Sources: [crates/ui-egui/src/menus.rs:11-16]()*

Using the `uic!` macro [crates/ui-egui/src/menus.rs:18-22](), the `UI_COMMANDS` array registers hundreds of UI-level actions categorized into hierarchies like `["View"]`, `["View", "Playback Resolution"]`, `["Window", "Workspaces"]`, and global shortcuts like Space (`playback.toggle`) and V (`tool.selection`) [crates/ui-egui/src/menus.rs:24-110]().

```mermaid
graph TD
    UI_COMMANDS["UI_COMMANDS (crates/ui-egui/src/menus.rs)"] --> Playback["Playback Commands (playback.*)"]
    UI_COMMANDS --> View["View & Zoom Commands (view.*)"]
    UI_COMMANDS --> Window["Workspace & Panel Commands (window.*)"]
    UI_COMMANDS --> Tool["Tool Selection Commands (tool.*)"]
    
    Playback --> Inv["menus::invoke"]
    View --> Inv
    Window --> Inv
    Tool --> Inv

    Sources: [crates/ui-egui/src/menus.rs:1-110]()
```
*Sources: [crates/ui-egui/src/menus.rs:1-110]()*

---

## 2. Dispatch Mechanism (`menus::invoke`)
The `menus::invoke` function serves as the single entry point for triggering UI-level commands from dropdown menus, keyboard shortcuts, or programmatic control channels [crates/ui-egui/src/menus.rs:1-4](). 

When an agent or test issues a command via the loopback control protocol (`engine.execute` or `ui.menu.invoke`), `crates/ui-egui/src/control.rs` intercepts the request and routes it to `menus::invoke` or `Session::execute` [crates/ui-egui/src/control.rs:84-95]().

```mermaid
sequenceDiagram
    participant Agent as Control Channel (control.rs)
    participant App as FilmcraftApp (lib.rs)
    participant Inv as menus::invoke
    participant Engine as Session (filmcraft_engine)

    Agent->>App: ControlRequest ("ui.menu.invoke" or "engine.execute")
    App->>Inv: invoke(app, ctx, id, params)
    alt UI Command (tool.*, view.*, playback.*)
        Inv->>App: Mutates UiState / Playback State
        Inv-->>Agent: Result (JSON Value)
    else Engine Command
        Inv->>Engine: session.execute(id, params)
        Engine-->>Inv: Engine Result
        Inv-->>Agent: Result (JSON Value)
    end

    Sources: [crates/ui-egui/src/control.rs:84-95](), [crates/ui-egui/src/menus.rs:1-4]()
```
*Sources: [crates/ui-egui/src/control.rs:84-95](), [crates/ui-egui/src/menus.rs:1-4]()*

---

## 3. Native Menu Bridge & Host Hooks
Desktop platforms (macOS, Windows, Linux) require synchronization between FilmCraft's egui-rendered menus and the host operating system's native window menu bar. 

The application uses `HostHooks` to bridge native events and handle shortcuts:
* `shortcuts_changed`: Callback invoked when active keyboard shortcuts change, updating native menu key equivalents [crates/ui-egui/src/lib.rs:73-80]().
* `open_path`, `pick_files`, `pick_save`, `pick_folder`: Native dialog integrations [crates/ui-egui/src/lib.rs:73-92]().

```mermaid
graph TD
    Platform["Native OS Menu Bar"] -->|Key Equivalent Event| HostHooks["HostHooks (lib.rs)"]
    HostHooks -->|Trigger Action| Inv["menus::invoke"]
    Inv -->|Update State| App["FilmcraftApp"]
    
    Shortcuts["User Customizes Shortcuts"] -->|Emits Update| SH["HostHooks.shortcuts_changed"]
    SH -->|Syncs Equivalents| Platform

    Sources: [crates/ui-egui/src/lib.rs:73-92]()
```
*Sources: [crates/ui-egui/src/lib.rs:73-92]()*

---

## 4. Automation IDs & Headless Inspection
To support automated UI testing (`ui_kittest`), headless automation agents, and Model Context Protocol (MCP) servers, every interactive widget registers an *automation id* via the `app.auto` registry (`crates/ui-egui/src/automation.rs`) [crates/ui-egui/src/lib.rs:139-149]().

During rendering, modal dialogs and panels record widget bounds and labels into the automation store (e.g., `audioGain.ok`, `deleteTracks.video`) [crates/ui-egui/src/panels/dialogs.rs:72-128]().

```mermaid
graph TD
    UI["egui UI Render Pass"] -->|Widget Rect & Label| Reg["automation::Registry (app.auto)"]
    Reg -->|Query Element| UIEl["ui.elements (control.rs)"]
    UIEl -->|Bounding Box & ID| Agent["Automated Test / MCP Client"]
    Agent -->|Synthesize Click| Click["ui.click {id}"]
    Click -->|Resolves Point via app.auto| Target["Screen Coordinates"]

    Sources: [crates/ui-egui/src/automation.rs](), [crates/ui-egui/src/control.rs:71-82](), [crates/ui-egui/src/panels/dialogs.rs:126-128]()
```
*Sources: [crates/ui-egui/src/automation.rs](), [crates/ui-egui/src/control.rs:71-82](), [crates/ui-egui/src/panels/dialogs.rs:126-128]()*

---

# Page: Automation & Headless Interfaces

# Automation & Headless Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mcp.json](.mcp.json)
- [crates/automation/Cargo.toml](crates/automation/Cargo.toml)
- [crates/automation/src/bridge.rs](crates/automation/src/bridge.rs)
- [crates/automation/src/lib.rs](crates/automation/src/lib.rs)
- [crates/automation/src/long_job.rs](crates/automation/src/long_job.rs)
- [crates/automation/src/server.rs](crates/automation/src/server.rs)
- [crates/engine/src/commands.rs](crates/engine/src/commands.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/sequence_inspect_tests.rs](crates/engine/src/sequence_inspect_tests.rs)
- [crates/engine/src/timeline_move_tests.rs](crates/engine/src/timeline_move_tests.rs)
- [docs/agents.md](docs/agents.md)
- [docs/control-protocol.md](docs/control-protocol.md)

</details>



## Purpose and Scope
FilmCraft is architected from the ground up to be fully operable via automation surfaces, enabling headless background rendering, programmatic testing, and agent-driven video editing workflows. Every user-visible action maps to a stable command ID dispatched through `Session::execute` [crates/engine/src/commands.rs:1-17], [crates/engine/src/lib.rs:3-7]. 

This page provides a high-level overview of the automation layers, which include a loopback TCP control channel, an official Model Context Protocol (MCP) server (`filmcraft-automation`), and the command-line interface (`filmcraft-cli`). 

For deep technical specifications, refer to the child pages:
- [Control Protocol](#7.1)
- [MCP Server & Agent Workflows](#7.2)
- [CLI Tool](#7.3)

---

## 7.1 Control Protocol
The desktop application can expose a loopback TCP control channel by passing `--control <port>` or setting `FILMCRAFT_CONTROL_PORT` [docs/control-protocol.md:3-4]. It accepts one JSON request per line and returns one JSON reply per line [docs/control-protocol.md:5-12]. 

Request handlers are implemented in `crates/ui-egui/src/control.rs` [docs/control-protocol.md:14], bridging automation commands to UI actions or engine execution (`engine.execute`), synthetic mouse input (`ui.click`, `ui.drag`), layout inspection (`ui.inspect`, `ui.elements`), and raster capture (`ui.screenshot`).

```mermaid
graph TD
    Client[("TCP Client / Agent")] -->|"JSON-Line Request"| Listener["Loopback TCP Listener\n(FILMCRAFT_CONTROL_PORT)"]
    Listener --> Dispatcher["Control Router\ncrates/ui-egui/src/control.rs"]
    Dispatcher -->|"ui.* methods"| UIState["egui UI State & Elements"]
    Dispatcher -->|"engine.execute"| EngineSession["Session::execute\ncrates/engine/src/commands.rs"]
```
*Diagram 1: Control Protocol Routing Architecture bridging external JSON-line inputs to UI and engine code entities.*

**Sources:**
- `docs/control-protocol.md:3-33`
- `crates/engine/src/commands.rs:1-17`

For detailed protocol messages, coordinate systems, focus policies, and element identification schemes, see [Control Protocol](#7.1).

---

## 7.2 MCP Server & Agent Workflows
The `filmcraft-automation` crate implements an official Model Context Protocol (MCP) server using the `rmcp` SDK [crates/automation/src/lib.rs:1-10], [crates/automation/Cargo.toml:18]. It operates over stdio and supports two primary backends configured via `crates/automation/src/server.rs`:
1. **Headless Mode**: Drives an in-process `Session` directly, requiring no window or GPU display context [crates/automation/src/server.rs:18], [crates/agents.md:14].
2. **Bridge Mode**: Connects to a running desktop application instance via `BridgeClient`, forwarding commands over the TCP control channel [crates/automation/src/server.rs:19], [crates/automation/src/bridge.rs:1-30].

```mermaid
graph TD
    MCPClient["AI Client (e.g. Claude Code)"] -->|"stdio JSON-RPC"| MCPServer["FilmcraftMcp\ncrates/automation/src/server.rs"]
    MCPServer -->|"Headless"| SessionCore["Arc<Mutex<Session>>\ncrates/engine/src/lib.rs"]
    MCPServer -->|"Bridge"| BridgeClient["BridgeClient\ncrates/automation/src/bridge.rs"]
    BridgeClient -->|"TCP JSON-Lines"| DesktopApp["FilmCraft Desktop App"]
```
*Diagram 2: MCP Server Dual-Mode Architecture mapping tool calls to headless engine sessions or bridge clients.*

Additionally, long-running operations like media exports (`file.exportMedia` with `wait: true`) execute as background jobs via `long_job.rs`, streaming `notifications/progress` back to the MCP client while keeping the session responsive to poll queries [crates/automation/src/long_job.rs:1-10]. Configurations for AI tool integrations are stored in `.mcp.json` [docs/agents.md:17-24], [.mcp.json:1-12].

**Sources:**
- `crates/automation/src/lib.rs:1-10`
- `crates/automation/src/server.rs:1-40`
- `crates/automation/src/bridge.rs:1-30`
- `crates/automation/src/long_job.rs:1-10`
- `docs/agents.md:8-100`

For full tool catalogs, prompt conventions, progress/cancellation flows, and agent configuration files, see [MCP Server & Agent Workflows](#7.2).

---

## 7.3 CLI Tool
The `filmcraft-cli` binary acts as the primary utility for command-line execution, batch processing, media probing, and MCP server hosting. It exposes a structured subcommand hierarchy supporting operations such as direct project execution (`exec`), batch command evaluation (`run`), timeline/project inspection (`inspect`), schema description (`describe`), asset ingestion (`import`), sequence export (`export`), frame rendering (`render`), file stream probing (`probe`), and MCP daemon launch (`mcp`).

**Sources:**
- `docs/agents.md:10-30`
- `.mcp.json:1-12`

For parameter descriptions, exit codes, and subcommand syntax, see [CLI Tool](#7.3).

---

# Page: Control Protocol

# Control Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands.rs](crates/engine/src/commands.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/sequence_inspect_tests.rs](crates/engine/src/sequence_inspect_tests.rs)
- [crates/engine/src/timeline_move_tests.rs](crates/engine/src/timeline_move_tests.rs)
- [crates/ui-egui/examples/bench_playback.rs](crates/ui-egui/examples/bench_playback.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/frames.rs](crates/ui-egui/src/frames.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/panels/dialogs.rs](crates/ui-egui/src/panels/dialogs.rs)
- [crates/ui-egui/src/panels/graphics.rs](crates/ui-egui/src/panels/graphics.rs)
- [crates/ui-egui/src/panels/mod.rs](crates/ui-egui/src/panels/mod.rs)
- [crates/ui-egui/src/panels/monitor.rs](crates/ui-egui/src/panels/monitor.rs)
- [crates/ui-egui/src/panels/project.rs](crates/ui-egui/src/panels/project.rs)
- [crates/ui-egui/src/panels/timeline.rs](crates/ui-egui/src/panels/timeline.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)
- [docs/agents.md](docs/agents.md)
- [docs/control-protocol.md](docs/control-protocol.md)

</details>



## Purpose and Scope

The Control Protocol is a loopback TCP JSON-line communication interface designed for programmatic inspection, command execution, and automated testing of the running Filmcraft desktop application. It bridges external automation clients (such as CLI tools, test harnesses, and Agent workflows via Model Context Protocol) with the application's core engine (`filmcraft_engine::Session`) and egui frontend (`ui_egui`) without requiring human interaction or stealing input focus from the user.

Sources: `docs/control-protocol.md:3-12`(), `crates/ui-egui/src/control.rs:1-21`()

---

## 1. Transport Architecture & Loopback Communication

The control server listens strictly on local loopback (`127.0.0.1:<port>`) using a TCP socket configured via command-line arguments (`--control <port>`) or the `FILMCRAFT_CONTROL_PORT` environment variable. 

Communication follows a strict JSON-line framing model: exactly one JSON object request per line results in exactly one JSON object response per line. To prevent headless suspension or background priority drops under macOS App Nap, the application explicitly opts out via `apps/filmcraft/src/app_nap.rs`, ensuring uninterrupted responsiveness.

```mermaid
graph TD
    Client["AutomationClient"] -->|TCP JSON-Line| Loopback["127.0.0.1:port"]
    Loopback -->|ControlRequest| ControlThread["crates/ui-egui/src/control.rs"]
    ControlThread -->|Channel| MainUI["FilmcraftApp Main Loop"]

    subgraph "Code Entity Space"
        ControlThread
        MainUI
    end

    Sources: docs/control-protocol.md:3-8(), crates/ui-egui/src/control.rs:33-44()
```

Sources: `docs/control-protocol.md:3-8`(), `crates/ui-egui/src/control.rs:33-44`()

---

## 2. Engine Command Execution (`engine.execute`)

Every state-mutating or query operation in Filmcraft is mapped to a unified command architecture. The `engine.execute` method deserializes requests and delegates execution through `Session::execute`. 

Each command is described by a metadata structure, `CommandSpec`, which defines its stable identifier, menu categorization, keyboard shortcut mapping, enablement predicates, and execution callback.

```mermaid
graph LR
    ExecReq["engine.execute request"] --> FindCmd["crates/engine/src/commands.rs::find"]
    FindCmd --> CheckEnabled["CommandSpec.enabled"]
    CheckEnabled -->|Ok| RunCmd["CommandSpec.run"]
    RunCmd --> SessionUpdate["Session State & Journal"]

    subgraph "Code Entity Space"
        FindCmd
        CheckEnabled
        RunCmd
    end

    Sources: crates/engine/src/commands.rs:23-56(), crates/engine/src/commands.rs:115-138()
```

Commands that act on selections can be overridden by explicit target parameters (`clips`, `clip`, `items`, `item`) parsed by helper functions like `named_clips` and `named_items`, bypassing selection restrictions while leaving global UI state unperturbed.

Sources: `crates/engine/src/commands.rs:23-36`(), `crates/engine/src/commands.rs:54-56`(), `crates/engine/src/commands.rs:115-138`()

---

## 3. UI Automation & Inspection Methods (`ui.*`)

The protocol exposes extensive UI instrumentation methods handled within `crates/ui-egui/src/control.rs`:

* **`ui.inspect`**: Returns a comprehensive JSON snapshot of the current workspace, active tool, panel arrangements, playback status, and timeline zoom/scroll parameters.
* **`ui.elements`**: Queries registered interactive widget bounding boxes and labels filtered by an optional identifier prefix.
* **`ui.set`**: Mutates frontend presentation states, such as active tools (`Tool`), workspaces, display resolutions (`PlaybackRes`), themes, and monitor view settings.
* **Synthetic Pointer Input (`ui.click`, `ui.move`, `ui.drag`, `ui.scroll`)**: Translates coordinate points or resolved element identifiers (via `point(...)`) into synthetic mouse events (`crates/ui-egui/src/control.rs:71-82`()).
* **Synthetic Keyboard Input (`ui.key`, `ui.type`)**: Dispatches keyboard shortcuts or character sequences to the active focus context.
* **`ui.screenshot`**: Captures a PNG snapshot of the main window or a specified panel, honoring timeout constraints (`SCREENSHOT_TIMEOUT_S`) while ensuring layout settlement (`SCREENSHOT_SETTLE_MAX_S`).

```mermaid
graph TD
    UIMethod["ControlMethod (ui.click / ui.inspect / ui.set)"] --> ResolveTarget["crates/ui-egui/src/control.rs::point"]
    ResolveTarget --> Registry["UiRegistry (FilmcraftApp.auto)"]
    Registry --> DispatchAction["egui Input / UiState Update"]

    subgraph "Code Entity Space"
        ResolveTarget
        Registry
        DispatchAction
    end

    Sources: crates/ui-egui/src/control.rs:71-153(), crates/ui-egui/src/lib.rs:133-137()
```

Sources: `docs/control-protocol.md:14-33`(), `crates/ui-egui/src/control.rs:71-82`(), `crates/ui-egui/src/lib.rs:133-137`()

---

## 4. Control Request Dispatch Lifecycle

Requests received over the TCP connection are encapsulated into `ControlRequest` structs containing method signatures, JSON parameter payloads, and a response channel sender (`std::sync::mpsc::Sender`).

```rust
pub struct ControlRequest {
    pub method: String,
    pub params: Value,
    pub reply: Sender<Value>,
}
```

The main UI thread processes queued requests between frames in `crates/ui-egui/src/control.rs::handle`, returning an `Outcome` enum (`Done`, `Retry`, `AfterInput`, or `Screenshot`).

```mermaid
sequenceDiagram
    participant TCP as TCP Transport Thread
    participant App as FilmcraftApp Main Loop
    participant Handler as crates/ui-egui/src/control.rs::handle
    participant Engine as Session / Engine Facade

    TCP->>App: Send ControlRequest via channel
    App->>Handler: invoke handle(app, ctx, &req)
    alt engine.execute
        Handler->>Engine: session.execute(command, params)
        Engine-->>Handler: Result<Value, EngineError>
    else ui.inspect / ui.elements
        Handler-->>App: Read UiState / Auto Registry
    end
    Handler-->>App: Return Outcome::Done(json)
    App-->>TCP: Send JSON Response Line
```

Sources: `crates/ui-egui/src/control.rs:33-44`(), `crates/ui-egui/src/control.rs:84-153`()

---

# Page: MCP Server & Agent Workflows

# MCP Server & Agent Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mcp.json](.mcp.json)
- [crates/automation/Cargo.toml](crates/automation/Cargo.toml)
- [crates/automation/src/bridge.rs](crates/automation/src/bridge.rs)
- [crates/automation/src/lib.rs](crates/automation/src/lib.rs)
- [crates/automation/src/long_job.rs](crates/automation/src/long_job.rs)
- [crates/automation/src/server.rs](crates/automation/src/server.rs)

</details>



## Purpose and Scope
This page details the implementation of the `filmcraft-automation` crate (`crates/automation/`), which provides the Model Context Protocol (MCP) server for FilmCraft. It enables AI agents and automated clients to interact with the clean-room NLE engine either via an in-process headless session or through a live bridge connection to the graphical user interface. The scope includes server transport handling via the official `rmcp` Rust SDK, tool invocation parameter schemas, asynchronous long-running job management with progress streaming, cancellation semantics, partial output cleanup, and local development configuration via `.mcp.json`.

Sources: `crates/automation/Cargo.toml:1-23`, `crates/automation/src/lib.rs:1-45`, `.mcp.json:1-12`

---

## Crate Layout & Core Types
The `filmcraft-automation` crate is structured into three primary modules under `crates/automation/src/`:
- `lib.rs`: Defines the crate root, re-exports public types, defines [`AutomationError`](crates/automation/src/lib.rs:20), and implements RGBA-to-PNG image downscaling (`png_rgba` at [crates/automation/src/lib.rs:35-44]()).
- `server.rs`: Implements [`FilmcraftMcp`](crates/automation/src/server.rs:36), the [`Backend`](crates/automation/src/server.rs:17) switch, tool routers, and command execution handlers.
- `bridge.rs`: Implements [`BridgeClient`](crates/automation/src/bridge.rs:15), managing a TCP connection to the desktop application's loopback control channel.
- `long_job.rs`: Handles asynchronous long-running tasks like exports (`file.exportMedia`), reporting progress via `notifications/progress`, handling cancellation, and invoking [`remove_partial`](crates/automation/src/long_job.rs:114) to purge incomplete artifacts.

Sources: `crates/automation/src/lib.rs:1-45`, `crates/automation/src/server.rs:1-40`, `crates/automation/src/bridge.rs:1-30`, `crates/automation/src/long_job.rs:1-20`

---

## Headless vs. Bridge Modes
The server supports two execution modes encapsulated by the [`Backend`](crates/automation/src/server.rs:17) enum defined in `crates/automation/src/server.rs`:

```rust
pub enum Backend {
    Headless(Arc<Mutex<Session>>),
    Bridge(Arc<BridgeClient>),
}
```
*(Cited from `crates/automation/src/server.rs:17-20`)*

### Headless Mode
In `Backend::Headless`, [`FilmcraftMcp`](crates/automation/src/server.rs:36) directly wraps an in-process `filmcraft_engine::Session` [crates/automation/src/server.rs:18]. Engine commands, project file parsing, sequence manipulation, and frame rendering occur entirely within memory without spawning a graphical window or rendering UI pipelines. This mode is optimal for fast, parallelized automated testing and headless batch rendering.

### Bridge Mode
In `Backend::Bridge`, [`FilmcraftMcp`](crates/automation/src/server.rs:36) uses [`BridgeClient`](crates/automation/src/bridge.rs:15) to connect to a running instance of the desktop application over a loopback TCP control channel (`127.0.0.1:<port>`) [crates/automation/src/bridge.rs:22-28]. This permits AI agents to inspect, screenshot, click, drag, scroll, and type into the live egui interface, executing arbitrary UI commands and native menus.

### Diagram: Execution Mode Bridge Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Agent["AI Agent / LLM Client"]
    end

    subgraph "CodeEntitySpace"
        MCP["FilmcraftMcp (crates/automation/src/server.rs)"]
        BackendSel{"Backend Variant (crates/automation/src/server.rs)"}
        Session["Session (filmcraft_engine::Session)"]
        Bridge["BridgeClient (crates/automation/src/bridge.rs)"]
        TcpStream["TcpStream (tokio::net::TcpStream)"]
        DesktopApp["Desktop App UI (--control port)"]
    end

    Agent -->|"stdio (JSON-RPC)"| MCP
    MCP --> BackendSel
    BackendSel -->|"Backend::Headless"| Session
    BackendSel -->|"Backend::Bridge"| Bridge
    Bridge -->|"TCP JSON-Lines"| TcpStream
    TcpStream --> DesktopApp

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `crates/automation/src/server.rs:17-20`, `crates/automation/src/bridge.rs:21-45`, `crates/automation/src/lib.rs:1-10`

---

## Tool Definitions & Parameter Schemas
The MCP server registers tools whose names are formatted in `snake_case` [crates/automation/src/server.rs:1]. Parameter validation and schema generation are powered by `serde` and `schemars::JsonSchema`.

| Struct Name | Purpose / Function | Canceled / Fields |
| :--- | :--- | :--- |
| [`ListParams`](crates/automation/src/server.rs:41) | Filters available engine commands | `filter: Option<String>`, `enabled_only: Option<bool>` |
| [`RunParams`](crates/automation/src/server.rs:52) | Executes an explicit command ID with parameters | `id: String`, `params: Option<Value>` |
| [`BatchParams`](crates/automation/src/server.rs:70) | Executes multiple command steps sequentially | `steps: Vec<BatchStep>`, `stop_on_error: Option<bool>` |
| [`RenderParams`](crates/automation/src/server.rs:79) | Renders a timeline frame to PNG | `seconds: Option<f64>`, `max_side: Option<u32>` |
| [`ShotParams`](crates/automation/src/server.rs:89) | Takes a screenshot of a specific panel or whole window | `panel: Option<String>`, `max_side: Option<u32>` |
| [`ClickParams`](crates/automation/src/server.rs:99) | Emulates mouse clicks on UI elements or coordinates | `id: Option<String>`, `x, y: Option<f64>`, `button: Option<String>`, `count: Option<u32>`, `modifiers: Option<Value>` |
| [`DragParams`](crates/automation/src/server.rs:120) | Emulates drag-and-drop gestures across UI coordinates | `from: Value`, `to: Value`, `steps: Option<u32>`, `modifiers: Option<Value>` |
| [`KeyParams`](crates/automation/src/server.rs:132) | Dispatches keyboard shortcuts (e.g. `Cmd+K`, `Space`) | `key: String` |
| [`ControlParams`](crates/automation/src/server.rs:150) | Invokes low-level control protocol methods directly | `method: String`, `params: Option<Value>` |

Sources: `crates/automation/src/server.rs:41-155`

---

## Long Jobs, Progress & Cancellation
Long-running operations such as media exports (`file.exportMedia`) are handled asynchronously via `crates/automation/src/long_job.rs`. When invoked with `wait: true`, the engine command spawns a background task, returning a job identifier rather than blocking the main MCP request thread.

### Asynchronous Job Execution Loop
1. [`FilmcraftMcp::run_long`](crates/automation/src/long_job.rs:53) initiates the command with `wait: false` to retrieve a job ID [crates/automation/src/long_job.rs:55-64].
2. A polling loop executes every `POLL` duration (`100ms`) [crates/automation/src/long_job.rs:21, 67], querying job status via `jobs.list` [crates/automation/src/long_job.rs:104].
3. Progress is reported back to the client using a [`Reporter`](crates/automation/src/long_job.rs:29) struct which emits `notifications/progress` events containing completion percentages and status messages [crates/automation/src/long_job.rs:36-47].
4. Client-side cancellations via `context.ct.cancelled()` trigger job cancellation (`jobs.cancel`) and invoke [`remove_partial`](crates/automation/src/long_job.rs:114) to purge incomplete output files and associated sidecars [crates/automation/src/long_job.rs:85-99].

### Diagram: Long Job Lifecycle & Progress Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Client["MCP Client / Agent"]
    end

    subgraph "CodeEntitySpace"
        Mcp["FilmcraftMcp::run_long (crates/automation/src/long_job.rs:53)"]
        RunCmd["run('file.exportMedia')"]
        PollLoop["tokio::select! (Poll Loop)"]
        Reporter["Reporter::report (crates/automation/src/long_job.rs:36)"]
        Cancel["jobs.cancel (crates/automation/src/long_job.rs:91)"]
        Cleanup["remove_partial (crates/automation/src/long_job.rs:114)"]
    end

    Client -->|"Call tool (wait: true)"| Mcp
    Mcp --> RunCmd
    RunCmd -->|"Returns job ID"| PollLoop
    PollLoop -->|"Every 100ms"| Reporter
    Reporter -->|"notifications/progress"| Client
    PollLoop -->|"Cancellation Signal"| Cancel
    Cancel --> Cleanup

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `crates/automation/src/long_job.rs:1-100`

### Partial File Cleanup Logic
The function [`remove_partial`](crates/automation/src/long_job.rs:114) restricts file deletion strictly to artifacts generated during the interrupted export session [crates/automation/src/long_job.rs:109-113]. It matches:
- The primary output file itself [crates/automation/src/long_job.rs:135-136].
- Caption sidecars (`.srt`, `.vtt`) sharing the same file stem [crates/automation/src/long_job.rs:139-140].
- Numbered image sequence stills (`<stem><digits>.<extension>`) modified after the job start timestamp [crates/automation/src/long_job.rs:142-145].
Other pre-existing project files or unrelated documents sharing a common stem are strictly preserved [crates/automation/src/long_job.rs:112-113].

Sources: `crates/automation/src/long_job.rs:109-146`

---

## Agent Integration & `.mcp.json` Configuration
To configure automated agents (such as Claude Desktop or custom MCP hosts) to interface with Filmcraft, a `.mcp.json` configuration file is placed in the workspace root.

```json
{
  "mcpServers": {
    "filmcraft": {
      "command": "target/release/filmcraft-cli",
      "args": ["mcp", "--bridge", "127.0.0.1:9876"]
    },
    "filmcraft-headless": {
      "command": "target/release/filmcraft-cli",
      "args": ["mcp", "--demo"]
    }
  }
}
```
*(Cited from [.mcp.json:1-12]())*

### Configuration Profiles
- **`filmcraft` (Bridge Mode):** Launches the CLI in MCP mode and connects to a running desktop application instance via TCP port `9876`, allowing agents to manipulate the active UI session [-.mcp.json:3-6].
- **`filmcraft-headless` (Headless Mode):** Instantiates an in-process headless engine session pre-loaded with demonstration project assets [.mcp.json:7-10], avoiding GUI overhead.

Sources: `.mcp.json:1-12`, `crates/automation/src/lib.rs:5-9`

---

# Page: CLI Tool

# CLI Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/filmcraft-cli/Cargo.toml](apps/filmcraft-cli/Cargo.toml)
- [apps/filmcraft-cli/src/args.rs](apps/filmcraft-cli/src/args.rs)
- [apps/filmcraft-cli/src/main.rs](apps/filmcraft-cli/src/main.rs)
- [apps/filmcraft-cli/src/probe.rs](apps/filmcraft-cli/src/probe.rs)
- [apps/filmcraft-cli/tests/cli.rs](apps/filmcraft-cli/tests/cli.rs)
- [crates/render/src/lumetri_presets.rs](crates/render/src/lumetri_presets.rs)
- [crates/render/src/track.rs](crates/render/src/track.rs)
- [crates/render/src/vfx/stylize.rs](crates/render/src/vfx/stylize.rs)

</details>



## Purpose and Scope
The `filmcraft-cli` binary (`apps/filmcraft-cli/src/main.rs:1-3]`) provides a headless command-line interface to drive the FilmCraft engine without the graphical user interface. It is designed for batch processing, shell scripting, automated testing, CI pipelines, and AI agent workflows. It supports two execution modes: an in-process headless engine session (`filmcraft_engine::Session`) or a live bridge mode (`BridgeClient`) connecting to a running desktop application instance via its control channel.

---

## Subcommands Reference
The CLI exposes a comprehensive suite of subcommands for session manipulation, project inspection, media import/export, frame rendering, and media probing [apps/filmcraft-cli/src/main.rs:21-44]():

- `exec <id> [key=value ...]` / `exec <id> '<json params>'`: Executes a single engine command by its identifier (e.g., `timeline.razor`, `file.newBin`), printing its result as JSON [apps/filmcraft-cli/src/main.rs:22-23]().
- `run <script.jsonl | ->`: Runs a sequence of commands read from a JSONL file or stdin (one `{"id": "...", "params": {...}}` object per line). `#` comments are supported [apps/filmcraft-cli/src/main.rs:24]().
- `commands [filter] [--json]`: Lists available engine commands, including their labels, shortcuts, and parameter schemas [apps/filmcraft-cli/src/main.rs:25]().
- `describe <id>`: Inspects a single command specification as JSON, returning its menu path, shortcut, parameters, and current enablement predicate [apps/filmcraft-cli/src/main.rs:26]().
- `inspect [project|sequence]`: Dumps the project tree or active sequence structure as JSON [apps/filmcraft-cli/src/main.rs:27]().
- `import <file>...`: Imports media assets into the active project bin [apps/filmcraft-cli/src/main.rs:28]().
- `export <out> [...]`: Exports the active sequence using built-in or user export presets, specific formats (`h264`, `prores`, `dnxhr`, `mjpeg`, `mxf-op1a`, `mxf-opatom`, `png`, `tiff`, `bmp`, `gif`, `wav`, `aiff`), or custom time ranges [apps/filmcraft-cli/src/main.rs:29-35]().
- `render --seconds S --out f.png [--scale 0.5]`: Renders a single Program monitor frame to a PNG image file [apps/filmcraft-cli/src/main.rs:37]().
- `probe <media> [--image-sequence]`: Returns deep container and stream telemetry as JSON, including MXF, Ogg, MPEG-TS/PS structures, and numbered still image sequences [apps/filmcraft-cli/src/main.rs:38-40]().
- `mcp`: Starts a Model Context Protocol server over `stdio` for agent-driven editing workflows [apps/filmcraft-cli/src/main.rs:42]().

Sources: [apps/filmcraft-cli/src/main.rs:1-64]()

---

## Argument Parsing and Parameter Syntax
Argument parsing is handled by the `Args` structure in `apps/filmcraft-cli/src/args.rs:25-49]`. Options can appear anywhere in the command line, while remaining tokens are treated as positionals [apps/filmcraft-cli/src/args.rs:1-2]().

```
+-------------------------------------------------------------+
| Natural Language Space: CLI Command Line                    |
| filmcraft-cli --project p.fcproj exec timeline.razor seconds=3.5 |
+-------------------------------------------------------------+
                               |
                               v (Parsed via Args::parse)
+-------------------------------------------------------------+
| Code Entity Space: Args struct                              |
| apps/filmcraft-cli/src/args.rs                              |
| - positionals: ["exec", "timeline.razor", "seconds=3.5"]    |
| - opts: [("--project", Some("p.fcproj")), ...]              |
+-------------------------------------------------------------+
                               |
                               v (Converted via params_from)
+-------------------------------------------------------------+
| Code Entity Space: serde_json::Value                        |
| - Dotted keys: `color.r=1` -> {"color": {"r": 1}}           |
| - Automatic JSON typing via parse_value                     |
+-------------------------------------------------------------+
```

### Key-Value Parameter Conversion
When passing parameters via `key=value` syntax, `Args::params_from` parses values using `parse_value` [apps/filmcraft-cli/src/args.rs:65-101](). Numbers, booleans, arrays, and JSON objects are automatically deserialized; otherwise, values are treated as strings. Dotted keys (e.g., `color.r=1`) are recursively nested into JSON object hierarchies using `insert_dotted` [apps/filmcraft-cli/src/args.rs:81-96]().

Sources: [apps/filmcraft-cli/src/args.rs:1-143]()

---

## Backend Execution Model
Commands are routed through the `Backend` abstraction defined in `apps/filmcraft-cli/src/main.rs:77-80]`.

```
+-------------------------------------------------------------+
| Natural Language Space: CLI Invocation                      |
+-------------------------------------------------------------+
                               |
                               v
+-------------------------------------------------------------+
| Code Entity Space: Backend::open(a: &Args)                  |
| apps/filmcraft-cli/src/main.rs:83-103                       |
+-------------------------------------------------------------+
         |                                           |
         v (Default / --project / --demo)            v (--bridge 127.0.0.1:PORT)
+-----------------------------------+     +-----------------------------------+
| Backend::Local(Box<Session>)      |     | Backend::Bridge(BridgeClient)     |
| filmcraft_engine::Session         |     | filmcraft_automation::BridgeClient|
+-----------------------------------+     +-----------------------------------+
         |                                           |
         +-------------------+-----------------------+
                             |
                             v
+-------------------------------------------------------------+
| Code Entity Space: Backend::exec(&mut self, id, params)     |
| apps/filmcraft-cli/src/main.rs:105-110                      |
+-------------------------------------------------------------+
```

- **`Backend::Local`**: Instantiates an in-process `Session`, loads project documents via `file.open` or demo projects via `file.openDemoProject`, and manages export preset directories [apps/filmcraft-cli/src/main.rs:90-102]().
- **`Backend::Bridge`**: Connects to a running desktop application over TCP via `BridgeClient`, delegating command execution to `engine.execute` [apps/filmcraft-cli/src/main.rs:84-88, 108]().
- **Persistence (`--save` / `--save-as`)**: Automatically invokes `file.save` or `file.saveAs` upon completion when flagged [apps/filmcraft-cli/src/main.rs:113-127]().

Sources: [apps/filmcraft-cli/src/main.rs:76-128]()

---

## Media Probing and Inspection Subsystem
The `probe` subcommand delegates to specialized container parsers within `apps/filmcraft-cli/src/probe.rs:134-188]`.

```
+-------------------------------------------------------------+
| Natural Language Space: filmcraft-cli probe <media>         |
+-------------------------------------------------------------+
                               |
                               v
+-------------------------------------------------------------+
| Code Entity Space: probe::probe(path, image_sequence)       |
| apps/filmcraft-cli/src/probe.rs:134                         |
+-------------------------------------------------------------+
         |                     |                     |
         v                     v                     v
+------------------+  +------------------+  +------------------+
| mxf_details      |  | ogg_details      |  | mpeg_details     |
| filmcraft_codecs |  | filmcraft_ogg    |  | filmcraft_mpegts |
| MxfSource        |  | OggSource        |  | MpegSource       |
+------------------+  +------------------+  +------------------+
```

- **MXF Telemetry (`mxf_details`)**: Inspects operational patterns, track numbers, edit rates, timecode tracks, temporal offsets, and sample counts [apps/filmcraft-cli/src/probe.rs:14-59]().
- **Ogg Telemetry (`ogg_details`)**: Enumerates logical streams, serial numbers, Opus pre-skip samples, and granule positions [apps/filmcraft-cli/src/probe.rs:61-81]().
- **MPEG-TS/PS Telemetry (`mpeg_details`)**: Analyzes PIDs, stream types, PES packet counts, PTS ranges, PCR timestamp ranges, and I/P/B picture distributions [apps/filmcraft-cli/src/probe.rs:83-131]().
- **Image Sequences**: Parses numbered still sequences, computing total frame counts and identifying missing frame indices [apps/filmcraft-cli/src/probe.rs:135-153]().

Sources: [apps/filmcraft-cli/src/probe.rs:1-187]()

---

# Page: Applications, Packaging & CI

# Applications, Packaging & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/packaging-lint.yml](.github/workflows/packaging-lint.yml)
- [apps/filmcraft/Cargo.toml](apps/filmcraft/Cargo.toml)
- [apps/filmcraft/src/main.rs](apps/filmcraft/src/main.rs)
- [crates/platform/src/lib.rs](crates/platform/src/lib.rs)
- [packaging/.shellcheckrc](packaging/.shellcheckrc)
- [packaging/linux/ai.storyteller.filmcraft.metainfo.xml.in](packaging/linux/ai.storyteller.filmcraft.metainfo.xml.in)
- [packaging/linux/ai.storyteller.filmcraft.mime.xml](packaging/linux/ai.storyteller.filmcraft.mime.xml)
- [packaging/linux/flatpak/ai.storyteller.filmcraft.yml](packaging/linux/flatpak/ai.storyteller.filmcraft.yml)
- [packaging/linux/nfpm.yaml](packaging/linux/nfpm.yaml)
- [packaging/linux/package.sh](packaging/linux/package.sh)
- [packaging/linux/postinst.sh](packaging/linux/postinst.sh)
- [packaging/web/package.sh](packaging/web/package.sh)
- [packaging/windows/filmcraft.wxs](packaging/windows/filmcraft.wxs)

</details>



This page provides a high-level overview of the application binaries, packaging pipelines, automated testing infrastructure, and release workflows that deliver FilmCraft across desktop and web environments. 

For deep technical details, see the child pages:
- [Desktop App Binary](#8.1)
- [Web Application (WASM)](#8.2)
- [Packaging & Release Pipelines](#8.3)
- [Testing & Quality Gates](#8.4)
- [Docs, Brand & Attribution](#8.5)

---

## 8.1. Desktop App Binary

The desktop entry point resides in `apps/filmcraft` and initializes the eframe window, parses command-line arguments, configures logging and crash recovery, and hooks platform-specific hardware acceleration [apps/filmcraft/src/main.rs:1-141](). The crate links against core workspace engines and UI crates while managing platform integration such as native menus and audio devices [apps/filmcraft/Cargo.toml:1-40](). Hardware decoding integration leverages platform-specific utilities like VideoToolbox on macOS [crates/platform/src/lib.rs:1-98]().

For details, see [Desktop App Binary](#8.1).

Sources:
- `apps/filmcraft/src/main.rs:1-141`
- `apps/filmcraft/Cargo.toml:1-41`
- `crates/platform/src/lib.rs:1-99`

---

## 8.2. Web Application (WASM)

FilmCraft compiles to the browser via `apps/filmcraft-web`, exposing WebAssembly bindings, a virtual filesystem abstraction, WebCodecs-backed media decoding, and asset packaging workflows implemented in xtask scripts [packaging/web/package.sh:1-38]().

For details, see [Web Application (WASM)](#8.2).

Sources:
- `packaging/web/package.sh:1-39`

---

## 8.3. Packaging & Release Pipelines

Distribution artifacts are assembled using automated configuration files for multiple platforms:
- **Windows:** WiX Toolset scripts (`packaging/windows/filmcraft.wxs`) produce standalone MSI installers embedding executables, icons, and file associations [packaging/windows/filmcraft.wxs:1-60]().
- **Linux:** Native package builders (`packaging/linux/nfpm.yaml`) target `.deb` and `.rpm` formats, while Flatpak manifests (`packaging/linux/flatpak/ai.storyteller.filmcraft.yml`) define sandboxed container builds [packaging/linux/nfpm.yaml:1-72](), [packaging/linux/flatpak/ai.storyteller.filmcraft.yml:1-57]().

```mermaid
graph TD
    sub5[""Code Entity Space: Packaging Scripts & Configs""]
    A[""packaging/windows/filmcraft.wxs""] --> B[""WiX MSI Installer""]
    C[""packaging/linux/nfpm.yaml""] --> D[""Debian & RPM Packages""]
    E[""packaging/linux/flatpak/ai.storyteller.filmcraft.yml""] --> F[""Flatpak Container""]
    G[""packaging/web/package.sh""] --> H[""dist/filmcraft-web.zip""]
```
Sources: [packaging/windows/filmcraft.wxs:1-60](), [packaging/linux/nfpm.yaml:1-72](), [packaging/linux/flatpak/ai.storyteller.filmcraft.yml:1-57](), [packaging/web/package.sh:1-38]()

For details, see [Packaging & Release Pipelines](#8.3).

---

## 8.4. Testing & Quality Gates

Quality assurance is enforced via unit tests, integration test suites, scripted UI harness checks (`egui_kittest`), conformance oracles, and CI workflow validation. Linting workflows perform static verification of packaging scripts, shell scripts, and desktop metadata [`.github/workflows/packaging-lint.yml:1-58`](). Shell scripts adhere to strict checks configured via local lint overrides [packaging/.shellcheckrc:1-3]().

```mermaid
graph TD
    sub6[""Code Entity Space: CI & Quality Gates""]
    CI[".github/workflows/packaging-lint.yml"] --> SC["shellcheck"]
    CI --> AL["actionlint"]
    CI --> XML["xmllint / appstreamcli"]
    SC --> RC["packaging/.shellcheckrc"]
```
Sources: [`.github/workflows/packaging-lint.yml:1-58`](), [packaging/.shellcheckrc:1-3]()

For details, see [Testing & Quality Gates](#8.4).

---

## 8.5. Docs, Brand & Attribution

Brand identifiers, icon definitions, window icons [apps/filmcraft/src/main.rs:44-50](), AppStream metainfo templates [packaging/linux/ai.storyteller.filmcraft.metainfo.xml.in:1-61](), and project documentation are managed centrally under repository asset folders and the `docs/` tree.

Sources:
- `apps/filmcraft/src/main.rs:44-50`
- `packaging/linux/ai.storyteller.filmcraft.metainfo.xml.in:1-61`

For details, see [Docs, Brand & Attribution](#8.5).

---

# Page: Desktop App Binary

# Desktop App Binary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/packaging-lint.yml](.github/workflows/packaging-lint.yml)
- [apps/filmcraft/Cargo.toml](apps/filmcraft/Cargo.toml)
- [apps/filmcraft/src/args.rs](apps/filmcraft/src/args.rs)
- [apps/filmcraft/src/main.rs](apps/filmcraft/src/main.rs)
- [crates/platform/src/lib.rs](crates/platform/src/lib.rs)
- [packaging/.shellcheckrc](packaging/.shellcheckrc)
- [packaging/linux/ai.storyteller.filmcraft.metainfo.xml.in](packaging/linux/ai.storyteller.filmcraft.metainfo.xml.in)
- [packaging/linux/ai.storyteller.filmcraft.mime.xml](packaging/linux/ai.storyteller.filmcraft.mime.xml)
- [packaging/linux/flatpak/ai.storyteller.filmcraft.yml](packaging/linux/flatpak/ai.storyteller.filmcraft.yml)
- [packaging/linux/nfpm.yaml](packaging/linux/nfpm.yaml)
- [packaging/linux/package.sh](packaging/linux/package.sh)
- [packaging/linux/postinst.sh](packaging/linux/postinst.sh)
- [packaging/web/package.sh](packaging/web/package.sh)
- [packaging/windows/filmcraft.wxs](packaging/windows/filmcraft.wxs)

</details>



## Purpose and Scope
This page details the implementation of `apps/filmcraft`, the native desktop application binary for FilmCraft. It covers `main.rs` bootstrapping, command-line interface (CLI) argument parsing (`args.rs`), native menu integration (`muda`/`native_menu`), OS platform hooks (`crates/platform`), audio output/input devices (`cpal`), and crash recovery configuration.

Sources: `[apps/filmcraft/src/main.rs:1-25]`, `[apps/filmcraft/Cargo.toml:1-40]()`, `[crates/platform/src/lib.rs:1-31]()`

---

## 1. Application Bootstrapping & Lifecycle (`main.rs`)

The desktop app entry point resides in `apps/filmcraft/src/main.rs`. On Windows release builds, the binary suppresses the console window using the `windows_subsystem` attribute [apps/filmcraft/src/main.rs:19](). Strict lint rules deny unwrap, expect, panic, unimplemented, todo, and unreachable macros outside tests [apps/filmcraft/src/main.rs:20]().

### Bootstrapping Sequence
The `main` function executes the following sequence:
1. **Environment & CLI Parsing**: Reads `FILMCRAFT_CONTROL_PORT` and parses command-line arguments via `args::parse` [apps/filmcraft/src/main.rs:70-85]().
2. **App Nap Disabling**: Calls `app_nap::disable()` to prevent macOS from throttling background rendering during export or playback [apps/filmcraft/src/main.rs:86]() (implemented in `src/app_nap.rs`).
3. **Crash Handler Installation**: Configures global panic hooks via `filmcraft_ui_egui::crash::install`, writing stack traces to `<data_dir>/Logs/crash-<day>.log` [apps/filmcraft/src/main.rs:88-89]().
4. **Hardware Decoders**: Registers OS-native hardware decoders via `register_hardware_decoders()` (VideoToolbox on macOS) [apps/filmcraft/src/main.rs:90-92]().
5. **Window Options Configuration**: Sets up `eframe::NativeOptions`, defining window title, minimum size (`[900.0, 560.0]`), initial size (`[1600.0, 980.0]`), drag-and-drop, full-size content view, hidden native titlebars, and Wayland/X11 app IDs (`ai.storyteller.filmcraft`) [apps/filmcraft/src/main.rs:93-109]().
6. **Execution**: Launches the UI event loop via `eframe::run_native`, initializing the `Session`, autosave configuration, and initial project files [apps/filmcraft/src/main.rs:110-141]().

```mermaid
graph TD
    A["main()"] --> B["args::parse()"]
    B --> C["app_nap::disable()"]
    C --> D["filmcraft_ui_egui::crash::install()"]
    D --> E["register_hardware_decoders()"]
    E --> F["eframe::NativeOptions"]
    F --> G["eframe::run_native()"]
    G --> H["Session::default()"]
    H --> I["Session::start_autosave()"]
    I --> J["FilmcraftApp Loop"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Application Bootstrapping Flow*

Sources: `[apps/filmcraft/src/main.rs:1-141]()`

---

## 2. CLI Argument Parsing (`args.rs`)

The argument parser in `apps/filmcraft/src/args.rs` defines the command-line grammar and produces a `Cli` enum and `Launch` options struct [apps/filmcraft/src/args.rs:1-40]().

### Supported CLI Options
| Option | Description | Code Field / Handling |
| :--- | :--- | :--- |
| `--control <port>` | Starts JSON-lines control server on localhost | `Launch::control_port` (`Option<u16>`) [apps/filmcraft/src/args.rs:31]() |
| `--demo` | Opens the built-in demo project | `Launch::demo = true`, `startup_flag = true` [apps/filmcraft/src/args.rs:60]() |
| `--empty` | Starts with an empty project | `Launch::demo = false`, `startup_flag = true` [apps/filmcraft/src/args.rs:61]() |
| `--recover` | Recovers newest unsaved changes without prompting | `Launch::recover = Some(true)` [apps/filmcraft/src/args.rs:62]() |
| `--no-recover` | Starts without prompting for unsaved changes | `Launch::recover = Some(false)` [apps/filmcraft/src/args.rs:63]() |
| `--data-dir <dir>` | Specifies directory for autosave/logs | `Launch::data_dir` (`Option<PathBuf>`) [apps/filmcraft/src/args.rs:38]() |
| `--version` | Prints version string and exits | `Cli::Version` [apps/filmcraft/src/args.rs:25]() |
| `-h, --help` | Prints usage instructions and exits | `Cli::Help` [apps/filmcraft/src/args.rs:24]() |

### Parsing Logic & Error Handling
Unknown options, malformed port numbers, or missing arguments return an error result (`Err(String)`), causing the app to print usage data to `stderr` and exit with code `2` [apps/filmcraft/src/main.rs:81-84](). Environment variables such as `FILMCRAFT_CONTROL_PORT` provide fallback values if the corresponding flags are omitted [apps/filmcraft/src/args.rs:41-43]().

```mermaid
graph TD
    Start["args::parse()"] --> Iter["Iterate Arguments"]
    Iter --> CheckFlag{"Flag Type?"}
    CheckFlag -->|" -h / --help "| Help["Cli::Help"]
    CheckFlag -->|" --version "| Ver["Cli::Version"]
    CheckFlag -->|" --control <port> "| Ctrl["Parse u16 Port"]
    CheckFlag -->|" --demo / --empty "| Mode["Set startup_flag"]
    CheckFlag -->|" Unknown Option "| Err["Err(unknown option)"]
    CheckFlag -->|" File Path "| File["Push to Launch::files"]
    Ctrl --> CheckEnv{"Env Fallback"}
    CheckEnv --> Run["Cli::Run(Launch)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Command-Line Argument Resolution Pipeline*

Sources: `[apps/filmcraft/src/args.rs:1-171]()`, `[apps/filmcraft/src/main.rs:70-85]()`

---

## 3. OS Integration, Hardware Acceleration & Audio

### Hardware Decoders (`crates/platform`)
The `crates/platform` crate provides OS-level media integration (layer L5) [crates/platform/src/lib.rs:1-3](). On macOS, `register()` registers `videotoolbox_factory` with `filmcraft_codecs`, enabling hardware-accelerated H.264 (`avcC`) and HEVC (`hvcC`) decoding via Apple's VideoToolbox framework [crates/platform/src/lib.rs:44-49]().

- **Hybrid Fallback**: The `HybridDecoder` wrapper automatically falls back to pure-Rust software decoders if hardware decoding is disabled in settings, if the stream format is unsupported, or if mid-stream decode errors occur [crates/platform/src/lib.rs:8-15]().

### Audio Input & Output
Voice-over recording utilizes `cpal` (Cross-Platform Audio Library) initialized during session creation:
```rust
session.voiceover.input = Some(Box::new(audio_in::CpalIn::new(&session.prefs.audio_hardware.device_class)));
```
[apps/filmcraft/src/main.rs:122-123]()

### Native Menus & Window Management
- **macOS Integration**: Uses `muda` and `objc2` bindings for native application menus and event loop manipulation [apps/filmcraft/Cargo.toml:30-36]().
- **Agent Focus Control**: When started with `--control` (automation agent mode), `ViewportBuilder::with_active(false)` ensures the window opens in the background without stealing user keyboard focus [apps/filmcraft/src/main.rs:102-103]().

Sources: `[apps/filmcraft/src/main.rs:102-123]()`, `[crates/platform/src/lib.rs:1-98]()`, `[apps/filmcraft/Cargo.toml:18-37]()`

---

## 4. Autosave and Control Server Integration

### Autosave & Crash Recovery
During startup, if a data directory is established (via `--data-dir` or `default_data_dir()`), `Session::start_autosave` configures background persistence [apps/filmcraft/src/main.rs:114-121]().
```rust
if let Some(dir) = data_dir.clone().or_else(default_data_dir) {
    let mut cfg = AutosaveConfig::new(dir);
    cfg.local_offset = local_offset;
    if let Err(e) = session.start_autosave(cfg) {
        eprintln!("filmcraft: auto-save and crash recovery unavailable: {e}");
    }
}
```
[apps/filmcraft/src/main.rs:115-121]()

### Control Server Integration
When `--control <port>` or `FILMCRAFT_CONTROL_PORT` is specified, the application starts a localhost JSON-lines control server [apps/filmcraft/src/main.rs:10-12]() handled via `control_server` [apps/filmcraft/src/main.rs:26]() and `filmcraft_ui_egui::control`.

Sources: `[apps/filmcraft/src/main.rs:10-18]`, `[apps/filmcraft/src/main.rs:114-121]()`

---

# Page: Web Application (WASM)

# Web Application (WASM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [apps/filmcraft-web/src/fs.rs](apps/filmcraft-web/src/fs.rs)
- [apps/filmcraft-web/src/lib.rs](apps/filmcraft-web/src/lib.rs)
- [apps/filmcraft-web/src/webcodecs.rs](apps/filmcraft-web/src/webcodecs.rs)
- [crates/aac/src/lib.rs](crates/aac/src/lib.rs)
- [crates/bitstream/src/lib.rs](crates/bitstream/src/lib.rs)
- [crates/cfb/src/lib.rs](crates/cfb/src/lib.rs)
- [crates/color/src/lib.rs](crates/color/src/lib.rs)
- [crates/engine/Cargo.toml](crates/engine/Cargo.toml)
- [crates/geom/src/lib.rs](crates/geom/src/lib.rs)
- [crates/ui-egui/Cargo.toml](crates/ui-egui/Cargo.toml)
- [crates/ui-egui/src/panels/meters.rs](crates/ui-egui/src/panels/meters.rs)
- [crates/ui-egui/tests/scripted.rs](crates/ui-egui/tests/scripted.rs)
- [xtask/src/main.rs](xtask/src/main.rs)
- [xtask/src/version.rs](xtask/src/version.rs)

</details>



## Purpose and Scope
The `apps/filmcraft-web` crate and associated build tooling provide the WebAssembly (WASM) distribution of FilmCraft. It enables running the complete non-linear editor inside modern web browsers via WebAssembly bindings (`wasm-bindgen`), a browser-backed virtual filesystem for zero-copy media access, hardware-accelerated video decoding through the browser's `WebCodecs` API, and build orchestration via `cargo xtask`.

Sources: `xtask/src/main.rs:1-15` [xtask/src/main.rs:1-15](), `apps/filmcraft-web/src/webcodecs.rs:1-22` [apps/filmcraft-web/src/webcodecs.rs:1-22]()

---

## Architecture & WASM Bindings

The web application compiles the core rendering and session layers to target `wasm32-unknown-unknown`. JavaScript interop is handled using `wasm-bindgen` and `web-sys`, exposing entry points for project initialization, control channel communication, and browser event listeners. 

### Component Interaction Flow

```mermaid
graph TD
  subgraph "Browser Environment"
    JSE["JS Runtime / UI"] -->|Control / Events| WasmExport["wasm-bindgen Exports"]
  end
  subgraph "apps/filmcraft-web"
    WasmExport -->|Session Execution| Engine["filmcraft-engine"]
    WasmExport -->|File Ops| VFS["Virtual Filesystem (fs.rs)"]
    WasmExport -->|Hardware Decode| WC["WebCodecs (webcodecs.rs)"]
  end
  subgraph "Core Decoders"
    WC -->|Fallback| PureRust["filmcraft-codecs"]
  end

  classDef default font-family:monospace;
```
*Figure 1: Control and data flow between the browser runtime, WASM bindings, and internal engine components.*

Sources: `xtask/src/main.rs:1-15` [xtask/src/main.rs:1-15](), `apps/filmcraft-web/src/webcodecs.rs:23-56` [apps/filmcraft-web/src/webcodecs.rs:23-56]()

---

## Virtual Filesystem (`fs.rs`)

Because browsers cannot directly mount host filesystems, `apps/filmcraft-web` implements a virtual filesystem abstraction. This layer buffers media files and project envelopes (`.fcproj`) into browser-local memory arrays, IndexedDB, or the Origin Private File System (OPFS). 

- **Chunked Access**: Large media files are accessed via range requests or blob slicing, allowing demuxers (`filmcraft-isobmff`, `filmcraft-matroska`) to read container atoms without loading entire files into memory.
- **Shared Readers**: Integrates with `filmcraft_media::SharedReader` to present browser-backed file handles as synchronous-appearing block streams to parser threads.

Sources: `apps/filmcraft-web/src/fs.rs:1-20` [apps/filmcraft-web/src/fs.rs:1-20](), `apps/filmcraft-media/` [crates/media/]()

---

## WebCodecs Decoding (`webcodecs.rs`)

The `webcodecs.rs` module interfaces with the browser's hardware-accelerated `VideoDecoder` API. Since WebCodecs operates asynchronously via callback structures while FilmCraft's [`VideoDecoder`] trait is synchronous, the integration bridges the gap at the media source level.

### Key Functions and Data Flow

1. **`probe()`**: Asynchronously queries `VideoDecoder.isConfigSupported()` for supported codecs (`avc`, `hevc`, `vp9`, `av1`) and registers capabilities in global thread-local state (`apps/filmcraft-web/src/webcodecs.rs:126-147` [apps/filmcraft-web/src/webcodecs.rs:126-147]()).
2. **`codec_string()`**: Maps container codec configuration structs (`CodecConfig`) into browser-compatible MIME/codec specifiers like `avc1.640028` or `vp09.00.40.08` (`apps/filmcraft-web/src/webcodecs.rs:86-123` [apps/filmcraft-web/src/webcodecs.rs:86-123]()).
3. **`install()`**: Registers the WebCodecs-backed reader opener with `filmcraft_codecs::register_reader_opener` if hardware decoding is available (`apps/filmcraft-web/src/webcodecs.rs:150-154` [apps/filmcraft-web/src/webcodecs.rs:150-154]()).
4. **Fallback Mechanism**: Any decoder initialization failure, configuration mismatch, or explicit `?nowebcodecs` query flag falls back to pure-Rust decoders (`apps/filmcraft-web/src/webcodecs.rs:19-22` [apps/filmcraft-web/src/webcodecs.rs:19-22](), `apps/filmcraft-web/src/webcodecs.rs:131-134` [apps/filmcraft-web/src/webcodecs.rs:131-134]()).

```mermaid
graph TD
  Req["FrameRequest"] -->|Check Cache| Cache{"In Decoded Cache?"}
  Cache -->|Yes| ReturnFrame["Return VideoFrame"]
  Cache -->|No| InitSession["Start / Resume VideoDecoder Session"]
  InitSession -->|Feed Chunks| WCCodec["Browser WebCodecs API"]
  WCCodec -->|Output Callback| Canvas["OffscreenCanvas Conversion"]
  Canvas -->|RGBA Frame| CacheStore["Store in CACHE_FRAMES"]
  CacheStore --> ReturnFrame

  classDef default font-family:monospace;
```
*Figure 2: Execution path for frame requests utilizing WebCodecs hardware decoding and canvas conversion.*

Sources: `apps/filmcraft-web/src/webcodecs.rs:1-157` [apps/filmcraft-web/src/webcodecs.rs:1-157]()

---

## Xtask Web Build & CI Integration

Workspace task automation is managed through `xtask` (`xtask/src/main.rs`). The web target supports compilation checks, WASM validation, and full web asset bundling.

### Xtask Commands

| Command | Action | Implementation Reference |
| :--- | :--- | :--- |
| `cargo xtask wasm` | Runs `cargo check --target wasm32-unknown-unknown` for layers L0–L4, UI, and web app. | `xtask/src/main.rs:1-15` [xtask/src/main.rs:1-15]() |
| `cargo xtask web [--dev] [--serve PORT]` | Builds `apps/filmcraft-web` into target distribution folder using `wasm-bindgen`. | `xtask/src/main.rs:1-15` [xtask/src/main.rs:1-15]() |
| `cargo xtask ci` | Executes full CI pipeline including formatting, clippy checks, tests, layer rules, and wasm validation. | `xtask/src/main.rs:1-15` [xtask/src/main.rs:1-15]() |

Sources: `xtask/src/main.rs:1-15` [xtask/src/main.rs:1-15]()

---

# Page: Packaging & Release Pipelines

# Packaging & Release Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/packaging-lint.yml](.github/workflows/packaging-lint.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows-arm64.yml](.github/workflows/windows-arm64.yml)
- [LICENSE-APACHE](LICENSE-APACHE)
- [LICENSE-MIT](LICENSE-MIT)
- [apps/filmcraft/Cargo.toml](apps/filmcraft/Cargo.toml)
- [apps/filmcraft/src/main.rs](apps/filmcraft/src/main.rs)
- [assets/README.md](assets/README.md)
- [assets/fonts/Inter-Medium.ttf.attribution](assets/fonts/Inter-Medium.ttf.attribution)
- [assets/fonts/Inter-Regular.ttf.attribution](assets/fonts/Inter-Regular.ttf.attribution)
- [assets/fonts/Inter-SemiBold.ttf.attribution](assets/fonts/Inter-SemiBold.ttf.attribution)
- [assets/fonts/JetBrainsMono-Regular.ttf.attribution](assets/fonts/JetBrainsMono-Regular.ttf.attribution)
- [crates/platform/src/lib.rs](crates/platform/src/lib.rs)
- [docs/brand/LICENSE-brand.txt](docs/brand/LICENSE-brand.txt)
- [packaging/.shellcheckrc](packaging/.shellcheckrc)
- [packaging/env.sh](packaging/env.sh)
- [packaging/linux/ai.storyteller.filmcraft.metainfo.xml.in](packaging/linux/ai.storyteller.filmcraft.metainfo.xml.in)
- [packaging/linux/ai.storyteller.filmcraft.mime.xml](packaging/linux/ai.storyteller.filmcraft.mime.xml)
- [packaging/linux/flatpak/ai.storyteller.filmcraft.yml](packaging/linux/flatpak/ai.storyteller.filmcraft.yml)
- [packaging/linux/nfpm.yaml](packaging/linux/nfpm.yaml)
- [packaging/linux/package.sh](packaging/linux/package.sh)
- [packaging/linux/postinst.sh](packaging/linux/postinst.sh)
- [packaging/macos/package.sh](packaging/macos/package.sh)
- [packaging/web/package.sh](packaging/web/package.sh)
- [packaging/windows/filmcraft.wxs](packaging/windows/filmcraft.wxs)
- [packaging/windows/package.ps1](packaging/windows/package.ps1)

</details>



This page details the packaging and release infrastructure for FilmCraft across Windows, macOS, Linux, and Web platforms. It covers script execution flows, artifact compilation, code signing, notarization, installer generation (WiX MSI, macOS DMG, Linux nfpm/Flatpak, web archives), GitHub Actions release workflows, and asset/font/icon bundling.

---

## 1. Windows WiX/MSI & Portable ZIP Packaging

Windows packaging is driven by `packaging/windows/package.ps1`, which compiles the `filmcraft` binary (GUI) and `filmcraft-cli` binary (CLI) with static C runtime linking (`+crt-static`), verifies their Portable Executable (PE) headers, embeds Windows resource metadata, and builds both a per-machine MSI installer using WiX v5 (`packaging/windows/filmcraft.wxs`) and a portable `.zip` archive [packaging/windows/package.ps1:1-131]().

```mermaid
graph TD
    A["package.ps1"] -->|cargo build --target Target| B["filmcraft.exe & filmcraft-cli.exe"]
    B -->|Get-PeHeader| C["PE Subsystem & Machine Verification"]
    C -->|sign.ps1| D["Code Signing"]
    D -->|wix build| E["filmcraft.msi"]
    D -->|Compress-Archive| F["filmcraft-portable.zip"]

    subcode ["Code Entities"]
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    end
```
*Diagram: Windows build, verification, and packaging flow.*
Sources: `packaging/windows/package.ps1:1-131](), `packaging/windows/filmcraft.wxs:1-60]()

The script inspects cargo's target directories, applies `-C target-feature=+crt-static`, and uses custom binary inspection to ensure `filmcraft.exe` holds GUI subsystem flags (subsystem 2) while `filmcraft-cli.exe` holds console flags (subsystem 3) [packaging/windows/package.ps1:58-85](). The WiX manifest (`packaging/windows/filmcraft.wxs`) defines per-machine installation (`Scope="perMachine"`) under `ProgramFiles6432Folder`, sets up a Start Menu shortcut with `FilmcraftIcon.ico`, and registers app paths [packaging/windows/filmcraft.wxs:11-60]().

Sources: `packaging/windows/package.ps1:1-131](), `packaging/windows/filmcraft.wxs:1-60]()

---

## 2. macOS Universal Bundle & DMG Pipeline

The macOS packaging process (`packaging/macos/package.sh`) builds both Apple Silicon (`aarch64-apple-darwin`) and Intel (`x86_64-apple-darwin`) targets, combines them into universal binaries using `lipo`, constructs `FilmCraft.app`, applies hardened runtime signing and entitlements, and packages the result into a compressed DMG via `hdiutil` [packaging/macos/package.sh:1-161]().

```mermaid
graph TD
    A["package.sh"] -->|cargo build --release| B["Target Binaries"]
    B -->|lipo -create| C["Universal Binary"]
    C -->|Info.plist.in| D["FilmCraft.app Bundle"]
    D -->|sign --options runtime| E["Code Sign & Entitlements"]
    E -->|notarytool / stapler| F["Notarization"]
    F -->|hdiutil makehybrid| G["FilmCraft.dmg"]

    subcode ["Code Entities"]
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    end
```
*Diagram: macOS universal bundle, signing, and DMG generation pipeline.*
Sources: `packaging/macos/package.sh:1-161]()

When credentials are provided, `notarytool` submits the zipped bundle or DMG to Apple's notarization service, and `xcrun stapler` staples the ticket to the bundle [packaging/macos/package.sh:83-126]().

Sources: `packaging/macos/package.sh:1-161]()

---

## 3. Linux nfpm & Flatpak Packaging

Linux releases distribute through `nfpm` (generating `.deb` and `.rpm` packages from `packaging/linux/nfpm.yaml`) and Flatpak (using the manifest at `packaging/linux/flatpak/ai.storyteller.filmcraft.yml`) [packaging/linux/nfpm.yaml](), `[packaging/linux/flatpak/ai.storyteller.filmcraft.yml](), `[packaging/linux/package.sh]().

```mermaid
graph TD
    A["packaging/linux/package.sh"] -->|nfpm package| B["DEB / RPM Packages"]
    A -->|Flatpak Builder| C["Flatpak Bundle"]
    B --> D["System Package Repositories"]
    C --> E["Flathub / Local Install"]

    subcode ["Code Entities"]
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    end
```
*Diagram: Linux release distribution pathways.*
Sources: `packaging/linux/package.sh](), `packaging/linux/nfpm.yaml](), `packaging/linux/flatpak/ai.storyteller.filmcraft.yml]()

Static checks in CI (`.github/workflows/packaging-lint.yml`) validate desktop entries, AppStream metainfo files, and Flatpak manifests using `appstreamcli`, `desktop-file-validate`, and `xmllint` [.github/workflows/packaging-lint.yml:47-57]().

Sources: `.github/workflows/packaging-lint.yml:1-60](), `packaging/linux/package.sh]()

---

## 4. Web Package Script & WASM Pipeline

The web application target packages WebAssembly bindings and static web assets via `packaging/web/package.sh`. It compiles the `filmcraft-web` workspace member targeting `wasm32-unknown-unknown`, runs `wasm-bindgen`, and stages the JavaScript shims, WASM binaries, and UI assets into `dist/web`.

```mermaid
graph TD
    A["packaging/web/package.sh"] -->|cargo build --target wasm32-unknown-unknown| B["wasm binary"]
    B -->|wasm-bindgen| C["JS Bindings & WASM Module"]
    C --> D["dist/web Static Bundle"]

    subcode ["Code Entities"]
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    end
```
*Diagram: Web compilation and packaging script.*
Sources: `packaging/web/package.sh]()

Sources: `packaging/web/package.sh]()

---

## 5. GitHub Release & ARM64 Workflows

Continuous delivery is handled by `.github/workflows/release.yml`, which triggers on pushes to the `release` branch or workflow dispatches [.github/workflows/release.yml:1-18](). It uses a `version` resolution job to parse Cargo versions or override inputs, then fans out to parallel jobs for macOS (`macos-15`), Windows architectures (`x64`, `x86`, `arm64`), and Linux [.github/workflows/release.yml:34-190]().

```mermaid
graph TD
    A["push to release branch"] --> B["version job"]
    B --> C["macos job"]
    B --> D["windows job (x64, x86, arm64)"]
    B --> E["linux job"]
    C --> F["GitHub Release Draft"]
    D --> F
    E --> F

    subcode ["Code Entities"]
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    end
```
*Diagram: GitHub Actions Release Pipeline job orchestration.*
Sources: `.github/workflows/release.yml:1-190]()

Windows on ARM architecture validation is additionally tested via `.github/workflows/windows-arm64.yml`, which cross-compiles on an x64 runner, deploys the MSI onto a native `windows-11-arm` runner, validates PE machine codes, executes CLI smoke tests, and uninstalls [.github/workflows/windows-arm64.yml:34-95]().

Sources: `.github/workflows/release.yml:1-325](), `.github/workflows/windows-arm64.yml:1-96]()

---

## 6. Assets, Icons & Fonts Bundling

Desktop branding assets, including application icons (`assets/app-icon/`), are embedded during compilation and packaging [apps/filmcraft/src/main.rs:41-50](). The `app_icon()` function loads platform-specific icon buffers for macOS `.icns` and Linux/Windows PNG targets [apps/filmcraft/src/main.rs:44-50]().

Font assets and their licensing notices (such as Inter and JetBrains Mono from `storytold/craft-fonts`) are conditionally injected during release builds when `CRAFT_FONTS_DIR` is present, copying OFL license files into installer packages via `copy_font_licences` in `packaging/env.sh` [packaging/env.sh:47-67]().

```mermaid
graph TD
    A["packaging/env.sh"] -->|copy_font_licences| B["OFL-<family>.txt"]
    C["apps/filmcraft/src/main.rs"] -->|app_icon| D["egui::IconData"]
    B --> E["Release Package Staging"]
    D --> E

    subcode ["Code Entities"]
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    end
```
*Diagram: Asset and font packaging data flow.*
Sources: `apps/filmcraft/src/main.rs:41-50](), `packaging/env.sh:47-67]()

Sources: `apps/filmcraft/src/main.rs:41-50](), `packaging/env.sh:47-67]()

---

# Page: Testing & Quality Gates

# Testing & Quality Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [crates/audio-dsp/Cargo.toml](crates/audio-dsp/Cargo.toml)
- [crates/audio-dsp/tests/loudness_oracle.rs](crates/audio-dsp/tests/loudness_oracle.rs)
- [crates/isobmff/tests/oracle_demux.rs](crates/isobmff/tests/oracle_demux.rs)
- [crates/matroska/tests/common/mod.rs](crates/matroska/tests/common/mod.rs)
- [crates/matroska/tests/oracle.rs](crates/matroska/tests/oracle.rs)
- [crates/mpeg2v/tests/common/mod.rs](crates/mpeg2v/tests/common/mod.rs)
- [crates/mpeg2v/tests/oracle.rs](crates/mpeg2v/tests/oracle.rs)
- [crates/mpeg2v/tests/perf.rs](crates/mpeg2v/tests/perf.rs)
- [crates/prores/tests/oracle_decode.rs](crates/prores/tests/oracle_decode.rs)
- [crates/testkit/src/fixtures.rs](crates/testkit/src/fixtures.rs)
- [crates/testkit/src/lib.rs](crates/testkit/src/lib.rs)
- [crates/testkit/src/wav.rs](crates/testkit/src/wav.rs)
- [crates/ui-egui/tests/clip_dialogs_ui.rs](crates/ui-egui/tests/clip_dialogs_ui.rs)
- [crates/ui-egui/tests/sequence_ui.rs](crates/ui-egui/tests/sequence_ui.rs)
- [crates/ui-egui/tests/view_ui.rs](crates/ui-egui/tests/view_ui.rs)
- [docs/architecture.md](docs/architecture.md)
- [docs/testing.md](docs/testing.md)
- [xtask/Cargo.toml](xtask/Cargo.toml)

</details>



## Purpose and Scope

The testing and quality gate subsystem of Filmcraft provides multi-layered verification spanning unit logic, property-based invariants, bit-exact codec/container oracle comparisons against FFmpeg, headless UI integration testing via `egui_kittest`, visual golden image regressions, and automated orchestration through `cargo xtask ci`. This page details the implementation, data flows, and architectural components that enforce zero-crash and high-correctness policies across the 35+ workspace crates.

---

## 1. Test Infrastructure & Fixture Management (`filmcraft-testkit`)

The `filmcraft-testkit` crate operates as an L0 dev-dependency providing shared helpers for test runner execution, external binary discovery (`ffmpeg`/`ffprobe`), and deterministic test media generation [docs/architecture.md:56]().

`filmcraft-testkit` automatically detects whether FFmpeg and FFprobe are present on the host system. When running integration or oracle suites, missing binaries will either skip tests gracefully or fail the run if `FILMCRAFT_REQUIRE_ORACLES=1` is set in the environment [docs/testing.md:9]().

```text
+-----------------------------------------------------------------+
|                        filmcraft-testkit                        |
|  - ffmpeg_or_skip() -> PathBuf                                  |
|  - ffprobe_or_skip() -> PathBuf                                 |
|  - fixtures_dir(name) -> PathBuf                                |
|  - fixtures::generate()                                         |
+-----------------------------------------------------------------+
          |                                     |
          v                                     v
[crates/matroska/tests/common/mod.rs]()   [crates/mpeg2v/tests/common/mod.rs]()
```

**Sources:** `docs/architecture.md:56`, `docs/testing.md:1-11`, `crates/matroska/tests/common/mod.rs:1-12`, `crates/mpeg2v/tests/common/mod.rs:1-12`

---

## 2. Unit, Property & Synthetic Stream Tests

Workspace crates maintain robust test matrices directly alongside source files (`src/**/*.rs`) or within dedicated integration test targets (`tests/`).

### Kinds of Tests Verified in Workspace

| Test Category | Implementation Pattern | Key Target Crates / Modules |
|---|---|---|
| **Unit Tests** | `#[cfg(test)]` modules in `src/` | CABAC/CAVLC parsing, colour matrices, frame caches [docs/testing.md:16]() |
| **Property Tests** | `proptest` framework integrations | Tick-to-frame round-trips, edit invariants (no overlapping tracks), timecode formatting [docs/testing.md:17]() |
| **Synthetic Streams** | Hand-crafted bitstream test harnesses | `h264/src/synth_tests.rs`, `hevc/src/synth_tests.rs` (exercising edge cases unreached by reference encoders) [docs/testing.md:18]() |
| **Engine & Render** | Session execution suites | `crates/engine/src/tests.rs`, `crates/render/src/tests.rs` [docs/testing.md:24-25]() |

```mermaid
graph TD
    subcode["Code Entity Space"]
    A[ProptestModule] -->|"validates invariants"| B[filmcraft_time::Tick]
    C[SynthTestStream] -->|"feeds synthetic AU"| D[filmcraft_h264::Decoder]
    E[SessionExecuteTest] -->|"drives command"| F[filmcraft_engine::Session]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```

**Sources:** `docs/testing.md:13-28`, `crates/ui-egui/tests/sequence_ui.rs:1-71`

---

## 3. Oracle & Conformance Tests

Oracle tests compare FilmCraft's native decoders and demuxers against reference outputs generated by FFmpeg and FFprobe. For instance, Matroska demuxing is tested against `ffprobe` packet JSON outputs [crates/matroska/tests/oracle.rs:11-40](), while video decoders evaluate decoded planes against `ffmpeg` raw video output streams using strict PSNR and maximum sample delta thresholds [crates/mpeg2v/tests/oracle.rs:139-144]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    FF[FFmpegExternalBinary] -->|"generates fixture"| FX["Matroska/MPEG-2 File"]
    FX --> D[filmcraft_matroska::Demuxer]
    FX --> R[ffprobe]
    D --> P[PacketStream]
    R --> J[JsonInspection]
    P --> C[CompareAssertion]
    J --> C

    style FF fill:none,stroke:#000,stroke-width:2px
    style FX fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style R fill:none,stroke:#000,stroke-width:2px
    style P fill:none,stroke:#000,stroke-width:2px
    style J fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
```

For MPEG-2, where IDCT implementations may differ across IEEE 1180 precision bounds, comparison parameters permit bounded tolerances [crates/mpeg2v/tests/oracle.rs:141-144]():
- Maximum absolute pixel difference per frame: `TOL_MAX = 4` [crates/mpeg2v/tests/oracle.rs:142]()
- Minimum Peak Signal-to-Noise Ratio: `MIN_PSNR = 58.0 dB` [crates/mpeg2v/tests/oracle.rs:143]()
- Maximum differing sample fraction: `MAX_DIFFERING = 0.03` (3%) [crates/mpeg2v/tests/oracle.rs:144]()

**Sources:** `crates/matroska/tests/oracle.rs:1-90`, `crates/mpeg2v/tests/oracle.rs:1-182`, `crates/mpeg2v/tests/common/mod.rs:1-139`

---

## 4. Scripted UI Tests (`egui_kittest`) & Visual Regression

UI components and full application flows are tested headless using the `egui_kittest` harness [crates/ui-egui/tests/sequence_ui.rs:1-25](). A `Driver` utility encapsulates `FilmcraftApp` execution, pumping input frames and communicating via the loopback JSON control channel (`ControlRequest`) [crates/ui-egui/tests/sequence_ui.rs:13-71]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    DRV[Driver] -->|"sends ControlRequest"| TX[SenderControlRequest]
    TX --> APP[filmcraft_ui_egui::FilmcraftApp]
    APP --> HNS[egui_kittest::Harness]
    HNS --> STEPS[Harness::step]
    STEPS --> UI[EguiContextUpdates]

    style DRV fill:none,stroke:#000,stroke-width:2px
    style TX fill:none,stroke:#000,stroke-width:2px
    style APP fill:none,stroke:#000,stroke-width:2px
    style HNS fill:none,stroke:#000,stroke-width:2px
    style STEPS fill:none,stroke:#000,stroke-width:2px
    style UI fill:none,stroke:#000,stroke-width:2px
```

### Visual Regression Snapshots
When integration tests are executed with the environment variable `FILMCRAFT_UI_SHOTS=<dir>` or `FILMCRAFT_UI_SNAPSHOT_DIR=<dir>`, tests initialize `wgpu` rendering pipelines and output PNG artifacts for visual regression evaluation (e.g., `view-*.png`, `panels-*.png`) [docs/testing.md:20-22](), [crates/ui-egui/tests/view_ui.rs:1-97]().

**Sources:** `docs/testing.md:19-27`, `crates/ui-egui/tests/sequence_ui.rs:1-116`, `crates/ui-egui/tests/view_ui.rs:1-97`, `crates/ui-egui/tests/clip_dialogs_ui.rs:1-125`

---

## 5. CI Quality Gates & `cargo xtask ci`

Workspace quality enforcement is centralized in the custom task runner command `cargo xtask ci` [docs/testing.md:7](). This command runs a series of gates that must all pass successfully before PR merge.

### xtask Pipeline Steps

| Gate Task | Command Equivalent / Mechanism | Description |
|---|---|---|
| **Formatting** | `cargo fmt --all -- --check` | Enforces standard Rust formatting guidelines across all 35+ workspace crates. |
| **Clippy** | `cargo clippy --workspace --all-targets` | Static analysis checking for idioms, performance traps, and correctness warnings. |
| **Tests** | `cargo test --workspace` | Executes unit, integration, and oracle test suites (with oracle requirements enforced in CI). |
| **Layer Rules** | `cargo xtask layers` | Inspects `cargo metadata` dependencies to verify zero upward dependency violations across L0–L6 layers [docs/ architecture.md:79-88](). |
| **Assets & WASM** | `cargo xtask assets`, wasm build checks | Verifies asset pack integrity and headless browser/wasm compilation targets [docs/testing.md:7](). |

**Sources:** `ROADMAP.md:1-87`, `docs/architecture.md:79-88`, `docs/testing.md:1-11`

---

# Page: Docs, Brand & Attribution

# Docs, Brand & Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE-APACHE](LICENSE-APACHE)
- [LICENSE-MIT](LICENSE-MIT)
- [docs/brand/LICENSE-brand.txt](docs/brand/LICENSE-brand.txt)
- [docs/brand/artcraft-logo-white.png.attribution](docs/brand/artcraft-logo-white.png.attribution)
- [docs/brand/artcraft-logo-white.svg.attribution](docs/brand/artcraft-logo-white.svg.attribution)
- [docs/brand/artcraft-logo.png.attribution](docs/brand/artcraft-logo.png.attribution)
- [docs/brand/artcraft-logo.svg.attribution](docs/brand/artcraft-logo.svg.attribution)
- [docs/brand/artcraft-mark-black.png.attribution](docs/brand/artcraft-mark-black.png.attribution)
- [docs/brand/artcraft-mark-black.svg.attribution](docs/brand/artcraft-mark-black.svg.attribution)
- [docs/brand/artcraft-mark.png.attribution](docs/brand/artcraft-mark.png.attribution)
- [docs/brand/artcraft-mark.svg.attribution](docs/brand/artcraft-mark.svg.attribution)
- [docs/images/filmcraft-assembly.png](docs/images/filmcraft-assembly.png)
- [docs/images/filmcraft-assembly.png.attribution](docs/images/filmcraft-assembly.png.attribution)
- [docs/images/filmcraft-color.png](docs/images/filmcraft-color.png)
- [docs/images/filmcraft-color.png.attribution](docs/images/filmcraft-color.png.attribution)
- [docs/images/filmcraft-effects.png](docs/images/filmcraft-effects.png)
- [docs/images/filmcraft-effects.png.attribution](docs/images/filmcraft-effects.png.attribution)
- [docs/images/filmcraft-export.png](docs/images/filmcraft-export.png)
- [docs/images/filmcraft-export.png.attribution](docs/images/filmcraft-export.png.attribution)
- [docs/images/filmcraft-hero.png](docs/images/filmcraft-hero.png)
- [docs/images/filmcraft-hero.png.attribution](docs/images/filmcraft-hero.png.attribution)
- [docs/images/filmcraft-keyframes.png](docs/images/filmcraft-keyframes.png)
- [docs/images/filmcraft-lumetri.png](docs/images/filmcraft-lumetri.png)
- [docs/images/filmcraft-lumetri.png.attribution](docs/images/filmcraft-lumetri.png.attribution)
- [docs/images/filmcraft-scopes.png](docs/images/filmcraft-scopes.png)
- [docs/images/filmcraft-scopes.png.attribution](docs/images/filmcraft-scopes.png.attribution)
- [docs/images/filmcraft-timeline.png](docs/images/filmcraft-timeline.png)

</details>



## Purpose and Scope

This page documents the organization of the documentation tree (`docs/`), visual asset management, brand asset restrictions, attribution conventions, and software licensing models used across the `filmcraft` codebase. FilmCraft maintains strict conventions for attributing external archival media (such as public-domain NASA historical footage used in benchmark and demo projects), protecting proprietary ArtCraft brand elements, and enforcing open-source compliance under dual licensing (`MIT OR Apache-2.0`).

Sources: [LICENSE-MIT:1-21](), [LICENSE-APACHE:1-50](), [docs/images/filmcraft-hero.png.attribution:1-52]()

---

## Documentation Tree & Visual Asset Pipeline

The `docs/` directory houses user guides, technical specifications, keyboard mapping documentation, and visual fixtures. Visual assets—such as workspace screenshots included in the README and wiki—are managed alongside explicit `.attribution` sidecar files that document their creation context, software version, UI workspace state, and underlying media sources.

For example, the primary README hero screenshot (`docs/images/filmcraft-hero.png`) is accompanied by `docs/images/filmcraft-hero.png.attribution`, which details its automated capture via the control channel (`ui.screenshot`), the exact Apollo 11 documentary cut being displayed in the Color workspace, and the public-domain status of the underlying NASA archival media.

```mermaid
graph TD
    A["ControlChannelServer"] -->|"ui.screenshot"| B["FilmcraftApp"]
    B --> C["docs/images/filmcraft-hero.png"]
    C --> D["docs/images/filmcraft-hero.png.attribution"]
    D --> E["PublicDomain NASA Archival Media"]

    subgraph "Code Entity Space"
    A
    B
    end

    subgraph "Natural Language Space"
    C
    D
    E
    end
```
*Diagram 1: Visual Asset Capture Pipeline bridging runtime application UI states to documented attribution sidecars.*

Sources: [docs/images/filmcraft-hero.png.attribution:1-52]()

---

## Brand Assets & Trademark Enforcement

First-party brand assets belonging to the ArtCraft team—including logotypes, wordmarks, and symbolic marks—are stored under `docs/brand/` in both SVG and high-resolution PNG formats. Unlike the software source code and general documentation, these brand elements are **not** open-source and are explicitly excluded from the project's MIT/Apache licensing terms.

### Brand Asset Inventory & Licensing Rules

| Asset File Path | Title / Description | License / Restriction |
| :--- | :--- | :--- |
| `docs/brand/artcraft-logo.svg` / `.png` | ArtCraft Wordmark (Dark ink for light backgrounds) | `LicenseRef-ArtCraft-Trademark` via [docs/brand/LICENSE-brand.txt]() |
| `docs/brand/artcraft-logo-white.svg` / `.png` | ArtCraft Wordmark (Light ink for dark backgrounds) | `LicenseRef-ArtCraft-Trademark` via [docs/brand/LICENSE-brand.txt]() |
| `docs/brand/artcraft-mark.svg` / `.png` | ArtCraft Symbol ("A" mark, blue) | `LicenseRef-ArtCraft-Trademark` via [docs/brand/LICENSE-brand.txt]() |
| `docs/brand/artcraft-mark-black.svg` / `.png` | ArtCraft Symbol ("A" mark, black) | `LicenseRef-ArtCraft-Trademark` via [docs/brand/LICENSE-brand.txt]() |

Each brand asset includes a corresponding `.attribution` file defining its strict usage boundaries.

```mermaid
graph TD
    F["docs/brand/artcraft-logo.svg"] --> G["docs/brand/artcraft-logo.svg.attribution"]
    G --> H["docs/brand/LICENSE-brand.txt"]
    H --> I["LicenseRef-ArtCraft-Trademark"]
    I -->|"Excluded From"| J["MIT OR Apache-2.0"]

    subgraph "Code Entity Space"
    F
    end

    subgraph "Natural Language Space"
    G
    H
    I
    J
    end
```
*Diagram 2: Brand Asset Governance workflow distinguishing proprietary trademark licenses from permissive codebase licenses.*

Sources: [docs/brand/artcraft-logo-white.svg.attribution:1-8](), [docs/brand/artcraft-mark.svg.attribution:1-8](), [docs/brand/artcraft-mark-black.png.attribution:1-8](), [docs/brand/artcraft-logo-white.png.attribution:1-8](), [docs/brand/artcraft-mark.png.attribution:1-8](), [docs/brand/artcraft-mark-black.svg.attribution:1-8](), [docs/brand/artcraft-logo.png.attribution:1-8](), [docs/brand/artcraft-logo.svg.attribution:1-8]()

---

## Codebase Licensing & Attribution Conventions

FilmCraft is dual-licensed under standard permissive open-source terms to maximize interoperability and adoption:

1. **MIT License**: Governed by `LICENSE-MIT`, granting free use, modification, distribution, and sublicensing with standard copyright notice retention.
2. **Apache License 2.0**: Governed by `LICENSE-APACHE`, providing explicit patent grants and contributor terms.

### Attribution Sidecar Conventions

When third-party fixtures, fonts (such as Inter and JetBrains Mono under OFL-1.1), or media datasets (such as NASA historical clips) are referenced within tests, benchmarks, or documentation:
- Every binary or media fixture must maintain a `.attribution` sidecar detailing its legal status, origin URL, authorship, and permissible reproduction steps.
- Clean-room design rules mandate that no proprietary decompiled code or restricted commercial assets enter the repository without explicit, verifiable public-domain or open-license validation.

Sources: [LICENSE-MIT:1-21](), [LICENSE-APACHE:1-50](), [docs/images/filmcraft-hero.png.attribution:1-52]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [crates/codecs/src/gop.rs](crates/codecs/src/gop.rs)
- [crates/codecs/tests/pool_bitexact.rs](crates/codecs/tests/pool_bitexact.rs)
- [crates/engine/src/commands.rs](crates/engine/src/commands.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/media_pool.rs](crates/engine/src/media_pool.rs)
- [crates/engine/src/perf.rs](crates/engine/src/perf.rs)
- [crates/engine/src/previews.rs](crates/engine/src/previews.rs)
- [crates/engine/src/proxies_tests.rs](crates/engine/src/proxies_tests.rs)
- [crates/engine/src/sequence_inspect_tests.rs](crates/engine/src/sequence_inspect_tests.rs)
- [crates/engine/src/timeline_move_tests.rs](crates/engine/src/timeline_move_tests.rs)
- [crates/export/Cargo.toml](crates/export/Cargo.toml)
- [crates/export/src/determinism_tests.rs](crates/export/src/determinism_tests.rs)
- [crates/export/src/job.rs](crates/export/src/job.rs)
- [crates/export/src/lib.rs](crates/export/src/lib.rs)
- [crates/export/src/presets.rs](crates/export/src/presets.rs)
- [crates/export/src/tests.rs](crates/export/src/tests.rs)
- [crates/frame/src/lib.rs](crates/frame/src/lib.rs)
- [crates/frame/src/pool.rs](crates/frame/src/pool.rs)
- [crates/media/src/reader.rs](crates/media/src/reader.rs)
- [crates/platform/src/videotoolbox.rs](crates/platform/src/videotoolbox.rs)
- [crates/render/src/preview.rs](crates/render/src/preview.rs)
- [crates/text/build.rs](crates/text/build.rs)
- [crates/text/src/layout.rs](crates/text/src/layout.rs)
- [crates/ui-egui/src/i18n.rs](crates/ui-egui/src/i18n.rs)
- [docs/agents.md](docs/agents.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/contributing.md](docs/contributing.md)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/performance.md](docs/performance.md)
- [docs/testing.md](docs/testing.md)

</details>



This page defines FilmCraft-specific technical terms, architectural concepts, data structures, and testing methodologies used across the codebase. It serves as a definitive reference for developers and automated agents navigating the repository.

---

## 1. Architectural & Core Engine Terms

* **Clean-room**: A software engineering approach where containers, demuxers, and decoders are implemented entirely from public specifications and standards (such as ISO/IEC, SMPTE, RFC) without copying any proprietary source code [README.md:14-18] [AGENTS.md:1-4].
* **Layers**: The strict hierarchical Cargo workspace architecture (`L0` to `L6`) enforced by automated build tooling (`cargo xtask layers`) to prevent circular or upward dependency violations [docs/architecture.md:21-31].
* **Session**: The central headless engine facade (`Session`) managing project state, command execution dispatch via [`Session::execute`]([crates/engine/src/lib.rs:3-9]()), and undo/redo journaling stacks.
* **CommandSpec**: A metadata and implementation record [`CommandSpec`]([crates/engine/src/commands.rs:23-36]()) describing a user-visible or agent-driven command (including its stable ID, menu path, keyboard shortcut, parameter schema, enablement predicate, and execution closure).
* **Targeting**: The track selection and patching mechanism governing where edit operations (such as inserts and overwrites) place source clips relative to active source tracks ([crates/engine/src/commands.rs:131]()).
* **Sync Lock**: A timeline synchronization constraint that ensures connected tracks maintain relative time alignment, cascading trim or insert shifts to avoid slipping audio out of sync with video ([crates/engine/src/sync.rs]()).

```mermaid
graph TD
    UserAction["User Action or MCP Call"] --> SessionExec["Session::execute"]
    SessionExec --> CmdRegistry["commands::find(id)"]
    CmdRegistry --> CmdSpecStruct["CommandSpec"]
    CmdSpecStruct --> EnabledPred["enabled(Session)"]
    EnabledPred --> RunHandler["run(Session, Value)"]
    RunHandler --> ProjectArc["Arc<Project> Copy-on-Write"]
```
*Sources: [docs/architecture.md:21-31](), [crates/engine/src/lib.rs:3-9](), [crates/engine/src/commands.rs:23-36]()*

---

## 2. Editing & Timeline Concepts

* **EditorState**: The runtime UI/session editing state tracking current tool selections, active workspace, sequence views, playhead position, and panel configurations ([docs/control-protocol.md:20]()).
* **Split Edit**: An edit where the audio and video edit points of a clip occur at different times (commonly known as a J-cut or L-cut), managed through sequence trimming logic ([crates/engine/src/trim.rs]()).
* **Segment**: A discrete contiguous block or item on a sequence timeline track representing media, transitions, or titles ([crates/project/]()).
* **Automation id**: A stable string identifier assigned to UI interactive widgets and timeline elements (`timeline.clip.<id>`, `tools.Razor`, `project.item.<id>`) enabling headless control and automated testing ([docs/control-protocol.md:45]()).

```mermaid
graph TD
    EditorStateObj["EditorState"] --> ActiveSeq["Active Sequence"]
    ActiveSeq --> TimelineTracks["Track Collection"]
    TimelineTracks --> TrackItems["TrackItem / Segment"]
    TrackItems --> SplitEditRules["Trim & Split Edit Logic"]
```
*Sources: [docs/control-protocol.md:20](), [crates/engine/src/trim.rs]()*, [crates/project/]()

---

## 3. Media, Codecs & Pipeline Terms

* **GOP (Group of Pictures)**: A structure of encoded video frames containing intra-coded frames (I-frames) and predictive frames (P/B-frames), managed via GOP-aware random access and decoding caches ([crates/codecs/src/gop.rs:1-6]()).
* **Draft mode**: A reduced-resolution playback and decoding mode that bypasses full-fidelity transform or filtering passes to maintain real-time performance on constrained hardware ([crates/codecs/src/gop.rs:37-38]()).
* **Proxy**: Low-resolution, lightweight mezzanine media files linked to high-resolution master assets for high-performance editing workflows ([crates/engine/src/proxies.rs]()).
* **MediaIdentity**: Fingerprint-based metadata and content hashes used for relinking offline media sources and tracking source assets ([crates/engine/src/relink.rs](), [crates/engine/src/media_pool.rs]()).
* **Interleave**: The systematic ordering and combining of audio PCM samples and video compressed frames into container multiplexer streams ([crates/export/src/pipeline.rs]()).
* **PreviewStore**: The render cache manager responsible for storing pre-rendered sequence segments to accelerate playback ([crates/engine/src/previews.rs]()).
* **Need/BarState (Render Bars)**: The status indicators displayed along the timeline ruler (green, yellow, or red render bars) indicating whether a sequence region is fully rendered, partially cached, or needs re-evaluation ([crates/render/src/preview.rs]()).
* **FrameKey**: A unique cache key identifier assigned to decoded video frames to manage frame pools and lookup tables during timeline playback and frame server operations ([crates/ui-egui/src/]()).

```mermaid
graph TD
    MediaSrc["MediaSource Trait"] --> GopCacheModule["GopCache"]
    GopCacheModule --> VidDecoder["VideoDecoder Trait"]
    VidDecoder --> FramePoolMgr["filmcraft_frame::pool"]
    FramePoolMgr --> PrevStore["PreviewStore / Render Bars"]
    PrevStore --> Compositor["render::compositor"]
```
*Sources: [crates/codecs/src/gop.rs:1-38](), [crates/engine/src/previews.rs](), [crates/render/src/preview.rs]()*, [crates/frame/src/pool.rs]()

---

## 4. Color, Rendering & Audio Terms

* **LUT (Look-Up Table)**: A mathematical transformation array applied to pixel color values for color grading, emulation of film stocks, or technical color space conversions ([crates/color/]()).
* **VUI color**: Video Usability Information color metadata (transfer characteristics, matrix coefficients, color primaries) parsed from bitstreams and encapsulated in `ColorInfo` ([crates/codecs/src/gop.rs:14]()).
* **Essential Sound**: Audio property mapping and classification panel system (Dialogue, Music, SFX, Ambient) used for automated loudness adjustments and mixing presets ([crates/engine/src/essential_sound.rs]()).
* **Mixer Strip**: Channel strip representation in the audio mixer managing volume, panning, mute/solo states, inserts, sends, and automation lanes ([crates/engine/src/mixer.rs]()).

```mermaid
graph TD
    ColorMeta["VUI ColorInfo"] --> ColorPipeline["filmcraft_color"]
    ColorPipeline --> LUTApply["LUT Transformation"]
    AudioStream["Audio Track Data"] --> EssentialSoundMap["Essential Sound Classification"]
    EssentialSoundMap --> MixerStripEntity["Mixer Strip & Automation Lanes"]
```
*Sources: [crates/color/](), [crates/codecs/src/gop.rs:14](), [crates/engine/src/essential_sound.rs](), [crates/engine/src/mixer.rs]()

---

## 5. Quality, Testing & Verification Terms

* **Oracle test**: Comparative validation tests that run FilmCraft decoders or export pipelines against external reference tools (such as `ffmpeg` and `ffprobe`) to ensure bit-exact correctness ([docs/testing.md:14-23]()).
* **Golden test**: Automated visual regression tests that compare CPU or GPU compositor outputs against committed baseline PNG master images to detect rendering discrepancies ([crates/golden/tests/golden.rs](), [docs/testing.md:23]()).

```mermaid
graph TD
    TestInput["Synthetic / Real Fixture"] --> OracleCompare["Oracle Test vs ffmpeg"]
    TestInput --> GoldenCompare["Golden Test vs Committed PNG"]
    OracleCompare --> PassFail1["Assertion Pass/Fail"]
    GoldenCompare --> PassFail2["Pixel Delta Pass/Fail"]
```
*Sources: [docs/testing.md:14-23](), [crates/golden/tests/golden.rs]()*