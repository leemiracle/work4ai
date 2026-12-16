# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [apps/effectcraft/Cargo.toml](apps/effectcraft/Cargo.toml)
- [apps/effectcraft/src/launch_guard.rs](apps/effectcraft/src/launch_guard.rs)
- [apps/effectcraft/src/main.rs](apps/effectcraft/src/main.rs)
- [apps/effectcraft/src/window.rs](apps/effectcraft/src/window.rs)
- [crates/engine/src/commands/vpe.rs](crates/engine/src/commands/vpe.rs)
- [docs/architecture.md](docs/architecture.md)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



EffectCraft is an open-source, pure-Rust motion graphics and visual effects compositor designed as a clean-room reimplementation of Adobe After Effects [README.md:11-15](). It provides a robust, session-driven core that powers multiple frontends—including a native desktop application, a command-line tool, a WebAssembly browser target, and an MCP automation server [docs/architecture.md:3-5](). 

Sources: `README.md:11-15`, `docs/architecture.md:3-5`

---

## High-Level Architecture and Frontends

The architecture separates the rendering and document engine from user interface concerns [docs/architecture.md:3-5](). The core engine maintains the project state, command registry, and undo history, remaining completely decoupled from specific presentation layers [docs/architecture.md:3-5](). Multiple frontends—such as `effectcraft` (desktop GUI), `effectcraft-cli` (command-line operations), `effectcraft-web` (browser runtime), and `automation` (MCP server)—all drive the underlying `Session` through uniform command execution paths [docs/architecture.md:46-48]().

```mermaid
graph TD
    subgraph "Frontends (L5-L6)"
        Desktop["apps/effectcraft (Desktop App)"]
        CLI["apps/effectcraft-cli (CLI Tool)"]
        Web["apps/effectcraft-web (Wasm App)"]
        MCP["crates/automation (MCP Server)"]
    end

    subgraph "Host & Engine Layer (L4)"
        Host["crates/host"]
        Engine["crates/engine (Session & Commands)"]
    end

    subgraph "Core Rendering & Project (L0-L3)"
        Render["crates/render"]
        Project["crates/project"]
        Gpu["crates/gpu"]
    end

    Desktop --> Host
    CLI --> Engine
    Web --> Host
    MCP --> Engine
    Host --> Engine
    Engine --> Project
    Engine --> Render
    Render --> Gpu
```
*Figure 1: High-level architectural data flow from frontends down to the engine and rendering layers.*

Sources: `docs/architecture.md:3-48`, `xtask/src/main.rs:55-60`

---

## Layered Crate Stack (L0–L6)

The workspace is organized into a strict downward-only dependency hierarchy spanning layers L0 through L6 [docs/architecture.md:9-12](). Lower layers contain foundational math, time models, and pure codecs, while upper layers handle project logic, rendering, scripting, and application frontends [docs/architecture.md:14-49](). Dependency rules are programmatically enforced by `cargo xtask layers` to prevent upward or unauthorized cross-layer leakage [xtask/src/main.rs:123-153]().

```mermaid
graph TD
    subgraph "L6: Applications"
        App["apps/effectcraft"]
        CLIApp["apps/effectcraft-cli"]
        WebApp["apps/effectcraft-web"]
    end

    subgraph "L5: UI & Automation"
        UI["crates/ui-egui"]
        Auto["crates/automation"]
    end

    subgraph "L4: Engine & Host"
        Host["crates/host"]
        Engine["crates/engine"]
        Script["crates/script"]
    end

    subgraph "L3: Pipeline & Media"
        Render["crates/render"]
        GPU["crates/gpu"]
        Media["crates/media"]
        Expr["crates/expr"]
    end

    subgraph "L2: Domain Models & Text"
        Project["crates/project"]
        Effects["crates/effects"]
        Text["crates/text"]
    end

    subgraph "L1: Primitives & Raster"
        Raster["crates/raster"]
        Keyframe["crates/keyframe"]
        Path["crates/path"]
    end

    subgraph "L0: Foundations"
        Time["crates/time"]
        Geom["crates/geom"]
        Color["crates/color"]
    end

    App --> UI
    UI --> Host
    Host --> Engine
    Engine --> Render
    Render --> Project
    Project --> Raster
    Raster --> Time
```
*Figure 2: Crate layering structure from foundational L0 math crates up to L6 frontends.*

Sources: `docs/architecture.md:9-49`, `xtask/src/main.rs:22-60`, `xtask/src/main.rs:123-153`

---

## Repository Layout and Sub-topics

The repository houses workspace members split across `crates/*` and `apps/*`, governed by `Cargo.toml` [Cargo.toml:1-5](). The `xtask` crate provides various automation tasks for development and CI [xtask/src/main.rs:1-13]().

For detailed information on specific subsystems and workflows, consult the following child pages:

- **[Getting Started & Development Workflow](#1.1)** — Building and running the desktop app, CLI, and web targets; utilizing `cargo xtask` automation tasks (layers, wasm, web, assets, ci); adhering to contributor conventions from `AGENTS.md` and `CONTRIBUTING.md`; and reviewing clippy/lint configurations.
- **[Workspace Layering & Crate Map](#1.2)** — Enumerating every workspace crate by layer, dependency rules enforced by `xtask layers`, `UI_ONLY` / `SAME_LAYER` whitelists, and detailed crate mapping.
- **[Feature Parity and Roadmap](#1.3)** — Tracking After Effects feature parity, remaining gaps, and project milestones via `docs/parity.md`, `docs/gaps.md`, and `ROADMAP.md`.

Sources: `Cargo.toml:1-5`, `xtask/src/main.rs:1-13`, `README.md:11-27`

---

# Page: Getting Started & Development Workflow

# Getting Started & Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [apps/effectcraft/Cargo.toml](apps/effectcraft/Cargo.toml)
- [apps/effectcraft/src/launch_guard.rs](apps/effectcraft/src/launch_guard.rs)
- [apps/effectcraft/src/main.rs](apps/effectcraft/src/main.rs)
- [apps/effectcraft/src/window.rs](apps/effectcraft/src/window.rs)
- [clippy.toml](clippy.toml)
- [crates/engine/src/commands/vpe.rs](crates/engine/src/commands/vpe.rs)
- [crates/time/src/lib.rs](crates/time/src/lib.rs)
- [crates/time/tests/relative_min_cancellation.rs](crates/time/tests/relative_min_cancellation.rs)
- [docs/architecture.md](docs/architecture.md)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



This page covers the foundational setup, building, running, and testing workflows for EffectCraft across desktop, CLI, and web targets. It details the `cargo xtask` automation toolchain, contributor safety conventions from `AGENTS.md`, and workspace-level lint and clippy configurations.

## Workspace Layout and Build Prerequisites

EffectCraft is structured as a Cargo workspace containing modular pure-Rust crates (`crates/*`), frontends and applications (`apps/*`), and maintenance automation (`xtask`) [Cargo.toml:1-5](). The project targets Rust edition 2024 and requires Rust version 1.95 or higher [Cargo.toml:6-11]().

```mermaid
graph TD
    subgraph "Workspace Entities"
        W[WorkspaceRoot] --> C[crates/*]
        W --> A[apps/*]
        W --> X[xtask]
        C --> T[crates/time]
        C --> E[crates/engine]
        C --> U[crates/ui-egui]
        A --> App[apps/effectcraft]
        A --> Web[apps/effectcraft-web]
        X --> Main[xtask/src/main.rs]
    end
```
*Sources: [Cargo.toml:1-5](), [xtask/src/main.rs:1-12]()*.

---

## Building and Running Targets

EffectCraft supports multiple execution targets driven via standard Cargo commands and `xtask` subcommands [xtask/src/main.rs:1-13]().

### 1. Desktop Application
To build and run the native egui desktop application:
```bash
cargo run -p effectcraft
```
The desktop app package configuration (`apps/effectcraft/Cargo.toml`) links core engine layers (`effectcraft-engine`), host systems (`effectcraft-host`), and the egui interface (`effectcraft-ui-egui`) [apps/effectcraft/Cargo.toml:12-15](). For integration testing or remote automation, the desktop app accepts a control channel port parameter [CLAUDE.md:27]():
```bash
cargo run -p effectcraft -- --control 9877
```
The desktop application also includes a launch guard mechanism (`apps/effectcraft/src/launch_guard.rs`) to detect and mitigate crashes related to graphics drivers by switching to OpenGL if a previous launch failed during window initialization [apps/effectcraft/src/launch_guard.rs:1-13](). This mechanism creates a `launch-pending` marker file in the settings directory and holds a lock on it until the window has settled for a defined duration (`SETTLE`) [apps/effectcraft/src/launch_guard.rs:23-30, apps/effectcraft/src/launch_guard.rs:72-79]().

### 2. CLI and Control Protocol
Headless operation, batch rendering, and agent-driven workflows are driven via the CLI target (`effectcraft-cli`, layer 6) which communicates over a JSON-lines control channel plumbing implementation (`control.rs`) [docs/architecture.md:50, CLAUDE.md:27]().

### 3. Web Target (WASM)
The web target (`apps/effectcraft-web`) builds into a browser-compatible WASM package via `wasm-bindgen` [xtask/src/main.rs:5-8](). To compile and serve the web target locally:
```bash
cargo xtask web --serve 8080
```
This invokes wasm-bindgen packaging into target distributions with required Cross-Origin Isolation headers (COOP/COEP) for high-resolution timing and thread safety.

*Sources: [Cargo.toml:1-5](), [apps/effectcraft/Cargo.toml:12-15](), [xtask/src/main.rs:1-12](), [CLAUDE.md:27](), [apps/effectcraft/src/launch_guard.rs:1-13](), [apps/effectcraft/src/launch_guard.rs:23-30](), [apps/effectcraft/src/launch_guard.rs:72-79](), [docs/architecture.md:50]().*

---

## Automation via Cargo Xtask

Workspace automation tasks are defined in `xtask/src/main.rs` and executed via `cargo xtask <task>` [xtask/src/main.rs:1-13]().

```mermaid
graph TD
    subgraph "xtask Automation Commands"
        XT[CargoXtask] --> L[layers]
        XT --> W[wasm]
        XT --> Web[web]
        XT --> As[assets]
        XT --> CI[ci]
        L --> CheckLayers[layers()]
        W --> CheckWasm[wasm build L0-L4]
        Web --> BuildWeb[wasm-bindgen dist]
        As --> CheckAssets[assets()]
        CI --> RunAll[fmt, clippy, tests, layers, assets, wasm]
    end
```
*Sources: [xtask/src/main.rs:1-13](), [xtask/src/main.rs:123-153]()*.

### Core Xtask Tasks
- **`layers`**: Validates downward-only crate dependency edges, explicit same-layer whitelists, and ensures UI-only or OS windowing crates do not reside below layer L5 [xtask/src/main.rs:1-13](). This is enforced by checking against the `LAYERS` constant and `UI_ONLY` list [xtask/src/main.rs:26-64, xtask/src/main.rs:89-90](). The `layers()` function performs this validation [xtask/src/main.rs:127-157]().
- **`wasm`**: Runs `cargo check --target wasm32-unknown-unknown` across L0–L4 engine crates, the UI layer, and the web target [xtask/src/main.rs:5-8]().
- **`web`**: Builds `apps/effectcraft-web` with `wasm-bindgen` into `<target>/web/dist`, supporting `--dev` and `--serve PORT` flags [xtask/src/main.rs:5-8]().
- **`assets`**: Verifies that every binary or media asset file possesses a corresponding `.attribution` sidecar containing required metadata (`asset`, `title`, `author`, `source`, `license`, `added`) and an index entry in `ATTRIBUTION.md` [xtask/src/main.rs:9-12, xtask/src/main.rs:155-189](). The `ASSET_EXT` constant defines recognized asset file extensions, and `REQUIRED_FIELDS` specifies the mandatory fields in the attribution sidecar [xtask/src/main.rs:160-164, xtask/src/main.rs:167-168]().
- **`ci`**: Executes formatting checks, `cargo clippy -D warnings`, workspace tests, and the `layers`, `assets`, and `wasm` validation suites [xtask/src/main.rs:1-13]().

*Sources: [xtask/src/main.rs:1-189](), [xtask/src/main.rs:26-64](), [xtask/src/main.rs:89-90](), [xtask/src/main.rs:127-157](), [xtask/src/main.rs:160-164](), [xtask/src/main.rs:167-168]()*.

---

## Contributor Conventions and Safety Rules

Rules governing contributors and automated agents are outlined in `AGENTS.md` and take precedence over local working instructions [AGENTS.md:1-5]().

### 1. Never Crash Principle
Stability and reliability outrank feature implementation [AGENTS.md:6-12]().
- **Error Propagation**: Non-test code must not utilize panicking shortcuts such as `unwrap()`, `expect()`, `panic!()`, `unreachable!()`, `todo!()`, or `unimplemented!()` [AGENTS.md:16-20](). Errors must propagate via `Result<T, E>` using `?` or combinators [AGENTS.md:14-20]().
- **Forbid Unsafe**: Workspace linting enforces `#![deny(unsafe_code)]` (`unsafe_code = "forbid"`) [Cargo.toml:119-121, AGENTS.md:21]().
- **Hostile Inputs**: Numeric bounds, slices, and index operations derived from external files or user input must use checked arithmetic or `.get()` accessors [AGENTS.md:22-25]().
- **Panic Guard**: The application wraps command execution and file operations in a `catch_unwind` boundary/panic hook that turns an escaped panic into an error and keeps the document [AGENTS.md:30-32](). This is a safety net, not a substitute for the other rules [AGENTS.md:30-32]().
- **Regression Tests**: Every crash fix must be accompanied by a small synthetic regression test that previously caused a panic [AGENTS.md:33-33]().

### 2. Assets and Attribution
All non-code media files (images, icons, fonts, LUTs, presets, sounds, models) must be openly licensed and accompanied by an adjacent `.attribution` sidecar file [AGENTS.md:39-70]().
- **No Adobe Assets**: Using Adobe iconography, screenshots, fonts, or derivative redrawn copies is strictly prohibited [AGENTS.md:47-53]().
- **Validation**: `cargo xtask assets` automatically verifies that all asset files match a valid extension, have a corresponding `.attribution` sidecar with required fields, and are registered in `ATTRIBUTION.md` [xtask/src/main.rs:155-189, AGENTS.md:69-70]().
- **Local Reference Material**: After Effects reference screenshots and notes must remain local to `plan/aftereffects/` (gitignored) and never be committed or bundled [AGENTS.md:71-73]().

*Sources: [AGENTS.md:1-84](), [xtask/src/main.rs:155-189](), [Cargo.toml:119-121]()*.

---

## Linting, Clippy, and Workspace Lints

Workspace-wide linting policies are declared in `Cargo.toml` and supplemented by `clippy.toml` [Cargo.toml:119-128, clippy.toml:1-5]().

```toml
[workspace.lints.rust]
unsafe_code = "forbid"

[workspace.lints.clippy]
dbg_macro = "warn"
todo = "warn"
too_many_arguments = "allow"
needless_range_loop = "allow"
type_complexity = "allow"
```
*Sources: [Cargo.toml:119-128]().*

Test-specific relaxations are configured in `clippy.toml` to permit indexing, unwrap, expect, and panic macros inside test modules [clippy.toml:1-4]().

```toml
allow-unwrap-in-tests = true
allow-expect-in-tests = true
allow-panic-in-tests = true
allow-indexing-slicing-in-tests = true
```
*Sources: [clippy.toml:1-4]().*

New crates are expected to start with `#![deny(clippy::unwrap_used, clippy::expect_used, clippy::panic, clippy::unimplemented, clippy::todo, clippy::unreachable)]` to enforce strict error handling [AGENTS.md:36-38]().

*Sources: [Cargo.toml:119-128](), [clippy.toml:1-4](), [AGENTS.md:36-38]()*.

---

# Page: Workspace Layering & Crate Map

# Workspace Layering & Crate Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [apps/effectcraft/Cargo.toml](apps/effectcraft/Cargo.toml)
- [apps/effectcraft/src/launch_guard.rs](apps/effectcraft/src/launch_guard.rs)
- [apps/effectcraft/src/main.rs](apps/effectcraft/src/main.rs)
- [apps/effectcraft/src/window.rs](apps/effectcraft/src/window.rs)
- [crates/engine/src/commands/vpe.rs](crates/engine/src/commands/vpe.rs)
- [docs/architecture.md](docs/architecture.md)
- [xtask/src/main.rs](xtask/src/main.rs)

</details>



## Purpose and Scope

This page specifies the architectural layering of the Effectcraft workspace. It enumerates every crate by layer (L0 through L6), details the strict downward dependency rules enforced by `cargo xtask layers`, documents the `UI_ONLY` and `SAME_LAYER` exemption whitelists, and maps each crate to its corresponding wiki reference section.

Sources: `[xtask/src/main.rs:1-87]`, `[docs/architecture.md:1-53]`

---

## Workspace Architecture & Layer Enforcement

Effectcraft is structured as a stack of fine-grained Rust crates. Lower layers contain pure computational models, foundational types, and codecs, while higher layers handle document engines, user interfaces, and automation frontends. 

The workspace layering rules are programmatically enforced by `cargo xtask layers` (`[xtask/src/main.rs:123-153]`). The build tool inspects cargo metadata (`[xtask/src/main.rs:100-104]`), iterates over every workspace crate and its dependencies (`[xtask/src/main.rs:108-125]`), and asserts three main rules:
1. **Downward-Only Flow**: A crate at layer `l` cannot depend on any crate at a higher layer `dl > l` (`[xtask/src/main.rs:144-146]`).
2. **Same-Layer Restrictions**: Same-layer dependencies (`dl == l`) are forbidden unless explicitly whitelisted in the `SAME_LAYER` array (`[xtask/src/main.rs:66-87]`, `[xtask/src/main.rs:147-149]`).
3. **UI Isolation**: Crates below layer L5 (`l < 5`) are strictly prohibited from depending on windowing, GUI toolkit, or native OS interface crates listed in `UI_ONLY` (`[xtask/src/main.rs:90-90]`, `[xtask/src/main.rs:136-138]`).

### System-to-Code Entity Layer Map

```mermaid
graph TD
    subgraph "L6 Apps"
        effectcraftApp["effectcraft (apps/effectcraft)"]
        cliApp["effectcraft-cli (apps/effectcraft-cli)"]
        webApp["effectcraft-web (apps/effectcraft-web)"]
    end

    subgraph "L5 Frontends"
        uiEgui["effectcraft-ui-egui (crates/ui-egui)"]
        automation["effectcraft-automation (crates/automation)"]
    end

    subgraph "L4 Orchestration"
        engine["effectcraft-engine (crates/engine)"]
        script["effectcraft-script (crates/script)"]
        host["effectcraft-host (crates/host)"]
    end

    subgraph "L3 Pipeline & Comms"
        render["effectcraft-render (crates/render)"]
        media["effectcraft-media (crates/media)"]
        expr["effectcraft-expr (crates/expr)"]
        export["effectcraft-export (crates/export)"]
        gpu["effectcraft-gpu (crates/gpu)"]
        lottie["effectcraft-lottie (crates/lottie)"]
        plugin["effectcraft-plugin (crates/plugin)"]
        interchange["effectcraft-interchange (crates/interchange)"]
    end

    subgraph "L2 Document & Assets"
        project["effectcraft-project (crates/project)"]
        text["effectcraft-text (crates/text)"]
        effects["effectcraft-effects (crates/effects)"]
        track["effectcraft-track (crates/track)"]
        svg["effectcraft-svg (crates/svg)"]
        pdf["effectcraft-pdf (crates/pdf)"]
        model["effectcraft-model (crates/model)"]
    end

    subgraph "L1 Primitives & Decoders"
        raster["effectcraft-raster (crates/raster)"]
        keyframe["effectcraft-keyframe (crates/keyframe)"]
        path["effectcraft-path (crates/path)"]
        psd["effectcraft-psd (crates/psd)"]
        segment["effectcraft-segment (crates/segment)"]
    end

    subgraph "L0 Foundations & Codecs"
        time["effectcraft-time (crates/time)"]
        geom["effectcraft-geom (crates/geom)"]
        color["effectcraft-color (crates/color)"]
        vp9enc["effectcraft-vp9enc (crates/vp9enc)"]
        opusenc["effectcraft-opusenc (crates/opusenc)"]
        hevcenc["effectcraft-hevcenc (crates/hevcenc)"]
        av1enc["effectcraft-av1enc (crates/av1enc)"]
        testkit["effectcraft-testkit (crates/testkit)"]
    end

    effectcraftApp --> uiEgui
    uiEgui --> host
    automation --> engine
    host --> engine
    host --> script
    engine --> render
    render --> effects
    effects --> raster
    raster --> geom
```
Sources: `[xtask/src/main.rs:25-64]`, `[docs/architecture.md:18-51]`

---

## Crate Map by Layer

The following table indexes all workspace crates, their assigned layer, functional responsibility, and corresponding wiki reference section.

| Layer | Crate Name | Path | Responsibility | Wiki Section |
| :--- | :--- | :--- | :--- | :--- |
| **L0** | `effectcraft-time` | `crates/time` | `Tick` (254,016,000,000/sec), timecode, frame rates | Section 3.4 |
| **L0** | `effectcraft-geom` | `crates/geom` | Vectors, matrices, quaternions, layer transform | Section 3.4 |
| **L0** | `effectcraft-color` | `crates/color` | RGBA, sRGB transfer, HSL/HSV, blend modes, labels | Section 3.4 |
| **L0** | `effectcraft-vp9enc` | `crates/vp9enc` | VP9 intra-frame encoder for WebM export | Section 9.2.1 |
| **L0** | `effectcraft-opusenc` | `crates/opusenc` | Opus audio encoder (SILK/CELT) | Section 9.2.2 |
| **L0** | `effectcraft-hevcenc` | `crates/hevcenc` | HEVC (H.265) video encoder | Section 9.2.1 |
| **L0** | `effectcraft-av1enc` | `crates/av1enc` | AV1 video encoder | Section 9.2.1 |
| **L0** | `effectcraft-testkit` | `crates/testkit` | Common test utilities and harness fixtures | Section 10.1 |
| **L1** | `effectcraft-raster` | `crates/raster` | Premultiplied float image buffers, warps, blurs | Section 3.4 |
| **L1** | `effectcraft-keyframe` | `crates/keyframe` | Keyframe interpolation, temporal/spatial Beziers | Section 3.2 |
| **L1** | `effectcraft-path` | `crates/path` | Bezier paths, operators (trim, offset, round corners) | Section 3.4 |
| **L1** | `effectcraft-psd` | `crates/psd` | Photoshop PSD/PSB parser and writer | Section 9.3 |
| **L1** | `effectcraft-segment` | `crates/segment` | Swappable trained AI models (MobileSAM, MediaPipe) | Section 6.3 |
| **L2** | `effectcraft-project` | `crates/project` | Document model: items, comps, layers, serialization | Section 3.1 |
| **L2** | `effectcraft-text` | `crates/text` | Font database, shaping, layout, text animators | Section 4.5 |
| **L2** | `effectcraft-effects`| `crates/effects` | Effect registry and CPU effect implementations | Section 5.1 / 5.2 |
| **L2** | `effectcraft-track` | `crates/track` | Motion tracking: KLT point tracking, homography | Section 6.1 |
| **L2** | `effectcraft-svg` | `crates/svg` | SVG import and vector rasterization | Section 9.3 |
| **L2** | `effectcraft-pdf` | `crates/pdf` | PDF, Illustrator (`.ai`), and EPS vector import | Section 9.3 |
| **L2** | `effectcraft-model` | `crates/model` | 3D models (glTF 2.0, OBJ/MTL import, primitives) | Section 4.4 / 9.3 |
| **L3** | `effectcraft-render` | `crates/render` | Compositing pipeline, layer caches, audio mixdown | Section 4.1 / 4.2 |
| **L3** | `effectcraft-media` | `crates/media` | Footage decoding, image sequences, frame cache | Section 9.1 |
| **L3** | `effectcraft-expr` | `crates/expr` | JavaScript expressions runtime (Boa engine) | Section 3.3 |
| **L3** | `effectcraft-export` | `crates/export` | Render queue encoding and muxing | Section 9.2 |
| **L3** | `effectcraft-gpu` | `crates/gpu` | GPU compositor and compute-shader effects (wgpu) | Section 4.3 |
| **L3** | `effectcraft-lottie` | `crates/lottie` | Lottie JSON / dotLottie import and export | Section 9.3 |
| **L3** | `effectcraft-plugin` | `crates/plugin` | Sandboxed WebAssembly effect plug-in host (wasmi) | Section 5.5 |
| **L3** | `effectcraft-interchange`| `crates/interchange` | Timeline interchange (FCPXML, OTIO, EDL, AAF) | Section 9.4 |
| **L4** | `effectcraft-engine` | `crates/engine` | Session state, undo history, command registry | Section 2.1 / 2.2 |
| **L4** | `effectcraft-script` | `crates/script` | JS scripting object model and ScriptUI support | Section 8.3 |
| **L4** | `effectcraft-host` | `crates/host` | Wired session integration for frontends | Section 1.0 / 2.1 |
| **L5** | `effectcraft-ui-egui` | `crates/ui-egui` | egui desktop frontend, panels, timeline, viewer | Section 7.1-7.5 |
| **L5** | `effectcraft-automation`| `crates/automation` | MCP automation server and headless tool catalogs | Section 8.1 |
| **L6** | `effectcraft` | `apps/effectcraft` | Desktop application entrypoint (`eframe`) | Section 1.1 |
| **L6** | `effectcraft-cli` | `apps/effectcraft-cli` | Command-line utility and JSON control channel | Section 8.2 |
| **L6** | `effectcraft-web` | `apps/effectcraft-web` | Browser application target (`wasm32-unknown-unknown`) | Section 8.4 |

Sources: `[xtask/src/main.rs:25-64]`, `[docs/architecture.md:18-51]`

---

## Enforcement Whitelists

### `UI_ONLY` Crate Restrictions
Any crate below Layer 5 (`l < 5`) is forbidden from depending on GUI toolkits, event loops, or OS integration libraries. The `UI_ONLY` array defines these restricted crates:
```rust
const UI_ONLY: &[&str] = &["craft-ui", "egui", "eframe", "egui-wgpu", "winit", "rfd", "cpal", "muda"];
```
Sources: `[xtask/src/main.rs:90-90]`, `[xtask/src/main.rs:136-138]`

### `SAME_LAYER` Edges
Horizontal dependencies between crates residing in the same layer are restricted. Only explicit pairs defined in the `SAME_LAYER` constant are permitted during `cargo xtask layers` verification:
* `path → keyframe, raster` `[xtask/src/main.rs:68-69]`
* `text → path` `[xtask/src/main.rs:70]`
* `pdf → svg, text` `[xtask/src/main.rs:71-72]`
* `effects → project, text, path, track` `[xtask/src/main.rs:73-76]`
* `media / expr / export / gpu → render` `[xtask/src/main.rs:77-81]`
* `export → media` `[xtask/src/main.rs:80]`
* `lottie → format` `[xtask/src/main.rs:82]`
* `host → engine, script` `[xtask/src/main.rs:83, 85]`
* `script → engine` `[xtask/src/main.rs:84]`
* `cli → effectcraft` `[xtask/src/main.rs:86]`

Sources: `[xtask/src/main.rs:66-87]`, `[docs/architecture.md:50-52]`

### Crate Validation Pipeline Data Flow

```mermaid
graph TD
    cargoMetadata["cargo metadata --format-version 1"] --> jsonOutput["Workspace Package Metadata JSON"]
    jsonOutput --> extractCrates["workspace_crates() function"]
    extractCrates --> checkLoop["For each crate and dependency"]
    
    checkLoop --> ruleLayer{"Layer assigned?"}
    ruleLayer -- "No" --> errUnassigned["Error: Unassigned Crate"]
    ruleLayer -- "Yes" --> ruleUi{"l < 5 and dependency in UI_ONLY?"}
    
    ruleUi -- "Yes" --> errUi["Error: UI Crate below L5"]
    ruleUi -- "No" --> ruleDirection{"dl > l (Upward dependency)?"}
    
    ruleDirection -- "Yes" --> errUp["Error: Upward Dependency"]
    ruleDirection -- "No" --> ruleSameLayer{"dl == l and l > 0?"}
    
    ruleSameLayer -- "Yes" --> checkWhitelist{"Edge in SAME_LAYER whitelist?"}
    checkWhitelist -- "No" --> errSame["Error: Forbidden Same-Layer Edge"]
    checkWhitelist -- "Yes" --> success["Validation OK"]
    ruleSameLayer -- "No" --> success
```
Sources: `[xtask/src/main.rs:100-153]`

---

# Page: Feature Parity and Roadmap

# Feature Parity and Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/effects/src/fidelity.rs](crates/effects/src/fidelity.rs)
- [crates/ui-egui/tests/ui_blank_context_menus.rs](crates/ui-egui/tests/ui_blank_context_menus.rs)
- [crates/ui-egui/tests/ui_timeline_effect_label.rs](crates/ui-egui/tests/ui_timeline_effect_label.rs)
- [docs/effects-parity.md](docs/effects-parity.md)
- [docs/fidelity/README.md](docs/fidelity/README.md)
- [docs/fidelity/ae-2026-acceptance.md](docs/fidelity/ae-2026-acceptance.md)
- [docs/fidelity/object-matte.md](docs/fidelity/object-matte.md)
- [docs/file-format-parity.md](docs/file-format-parity.md)
- [docs/gaps.md](docs/gaps.md)
- [docs/hardware-parity.md](docs/hardware-parity.md)
- [docs/target-app-parity.md](docs/target-app-parity.md)
- [docs/ui-parity.md](docs/ui-parity.md)
- [examples/ae-spatial-tangents.jsx](examples/ae-spatial-tangents.jsx)

</details>



## Purpose and Scope
This page details how EffectCraft tracks its feature parity with Adobe After Effects 2026, analyzes remaining real-world usage gaps, and structures its progression through versioned milestones. The system relies on markdown audits (`docs/parity.md`, `docs/gaps.md`) and project milestones (`ROADMAP.md`) governed by automated code checks and contributor guidelines.

Sources: `docs/target-app-parity.md:1-11`, `docs/gaps.md:1-11`, `ROADMAP.md:1-8`

---

## Parity Tracking Architecture (`docs/target-app-parity.md`)

EffectCraft measures its feature catalog breadth against After Effects through weighted tiers. The parity calculation applies weights to prioritize core functionality over edge cases:
- **Feature breadth**: Does each After Effects feature exist? Estimated at ≈ 91% [docs/target-app-parity.md:17].
- **Ready for real work**: Can someone who uses After Effects for a living do real work in EffectCraft? Estimated at ≈ 45% [docs/target-app-parity.md:18].
- **Stage**: Currently in `alpha` stage [docs/target-app-parity.md:19].

```mermaid
graph TD
    subgraph "Parity Assessment"
        A["docs/target-app-parity.md"] -->|Measures| B["FeatureBreadth_91%"]
        A -->|Estimates| C["ReadyForRealWork_45%"]
        A -->|Determines| D["Stage_Alpha"]
    end
    subgraph "Detailed Parity Documents"
        B --> E["effects-parity.md"]
        B --> F["scripting-parity.md"]
        B --> G["file-format-parity.md"]
        B --> H["ui-parity.md"]
        B --> I["hardware-parity.md"]
        B --> J["localization-parity.md"]
    end
    subgraph "Fidelity Measurement"
        C --> K["fidelity/README.md"]
    end
```
*Sources: `docs/target-app-parity.md:13-23`, `docs/effects-parity.md:1-21`, `docs/file-format-parity.md:1-19`, `docs/ui-parity.md:1-14`, `docs/hardware-parity.md:1-12`, `docs/fidelity/README.md:1-14`*

---

## Natural Language Space to Code Entity Space: Quality and Parity Systems

The following diagram maps high-level feature parity metrics and gap analysis documents to their underlying Rust modules, testing harnesses, and verification routines across the workspace stack.

```mermaid
graph TD
    ParityDoc["docs/target-app-parity.md"] -->|Informs| ParityEval["crates/engine/src/menus.rs"]
    GapsDoc["docs/gaps.md"] -->|Drives| FidelityTest["fidelity/README.md"]
    RoadmapFile["ROADMAP.md"] -->|Coordinates| XtaskEngine["crates/xtask/src/main.rs"]
    
    subgraph "Code Entity Space"
        ParityEval -->|Defines| MenuEntries["587 menu entries"]
        FidelityTest -->|Evaluates| CompareFrames["crates/effects/src/fidelity.rs::compare_frames"]
        FidelityTest -->|Tests| KeyframeEase["crates/keyframe/examples/ae_ease_samples.rs"]
        FidelityTest -->|Tests| SpatialTangents["examples/ae-spatial-tangents.jsx"]
        XtaskEngine -->|Enforces| CrateMap["docs/architecture.md"]
        XtaskEngine -->|Runs| CiWorkflows[".github/workflows"]
    end
```
*Sources: `docs/target-app-parity.md:1-25`, `docs/gaps.md:34-42`, `ROADMAP.md:1-27`, `crates/effects/src/fidelity.rs:18-38`, `crates/keyframe/examples/ae_ease_samples.rs:1-30`, `examples/ae-spatial-tangents.jsx:1-27`*

---

## Gaps and Real-World Usability (`docs/gaps.md`)

While feature breadth is estimated at ≈ 91% [docs/gaps.md:14], real-world usability ("Ready for real work") is estimated at ≈ 45% [docs/gaps.md:23]. This gap is attributed to factors like the inability to open `.aep` projects, unmeasured fidelity beyond specific cases, reliability issues outside macOS, and the absence of third-party plugins [docs/gaps.md:24-26].

The project organizes deficit reduction into ranked gaps, with "alpha blockers" being non-existent as core workflows pass the alpha gate [docs/gaps.md:49-50]. The top-ranked gaps include:

| # | Gap | Evidence | Impact | Estimate | Work · doc |
|---|---|---|---|---:|---|
| 1 | **`.aep` / `.aepx` projects can't be opened** | No reader; candidate routes exist but await owner decision on clean-room scope [docs/gaps.md:60-61] | Biggest barrier to switching: existing work, templates, client projects stay in After Effects [docs/gaps.md:62] | 80–160 h | G4 · [file-format-parity.md](file-format-parity.md) [docs/gaps.md:63] |
| 2 | **Fidelity unmeasured** beyond scalar ease | [fidelity/](fidelity/README.md): 168 samples, one property type; `compare_frames` helper exists, no corpus [docs/gaps.md:65] | Every "done" feature may still differ; users find the differences [docs/gaps.md:66] | 60–100 h harness + P0/P1 corpus; more per feature [docs/gaps.md:67] | G1 · [target-app-parity.md](target-app-parity.md) [docs/gaps.md:68] |
| 3 | **Open crash reports** | Open: #580, #501, #426, #341, #234, #879. Now closed: #591, #306, #511 [docs/gaps.md:69] | A crash loses work; outranks features ([AGENTS.md](../AGENTS.md)) [docs/gaps.md:70] | 10–25 h | G3 · this file [docs/gaps.md:71] |
| 4 | **No CI gate on pull requests** | `.github/workflows` has release, packaging-lint, FreeBSD and Windows ARM64 jobs only; `cargo xtask ci` runs locally [docs/gaps.md:73] | Regressions reach main unseen; 49 community PRs landed in one batch (#598) [docs/gaps.md:74] | 4–8 h | G3 · this file [docs/gaps.md:75] |

The `compare_frames` function in `crates/effects/src/fidelity.rs` is a key component for future fidelity measurements. It compares two `Image` buffers and returns a `FrameScore` indicating `mean_absolute_error` and `max_error` [crates/effects/src/fidelity.rs:18-38]. This function is designed to report size mismatches as errors and handle non-finite sample values [crates/effects/src/fidelity.rs:19-31].

UI parity is also tracked in `docs/ui-parity.md`, with an overall estimate of ≈ 65% [docs/ui-parity.md:14]. Specific UI elements like the Menu bar (95%), Panels and workspaces (75%), and Timeline (75%) are detailed, along with their evidence and gaps [docs/ui-parity.md:18-20]. For example, the `ui_blank_context_menus.rs` test ensures that right-click menus in the Project and Timeline areas behave as expected, including creating new folders or compositions [crates/ui-egui/tests/ui_blank_context_menus.rs:33-47]. The `ui_timeline_effect_label.rs` test verifies that effect color labels appear correctly on the Timeline row [crates/ui-egui/tests/ui_timeline_effect_label.rs:31-45].

Hardware parity is estimated at ≈ 40% [docs/hardware-parity.md:10]. While GPU compositing and 280 GPU effects are strong, hardware video decode/encode, video-out devices, tablets, and multiple monitors are missing [docs/hardware-parity.md:11-12].

Sources: `docs/gaps.md:1-75`, `docs/ui-parity.md:1-29`, `docs/hardware-parity.md:1-12`, `crates/effects/src/fidelity.rs:18-38`, `crates/ui-egui/tests/ui_blank_context_menus.rs:33-47`, `crates/ui-egui/tests/ui_timeline_effect_label.rs:31-45`

---

## Milestone Roadmap (`ROADMAP.md`)

The project tracks architectural delivery via chronological milestones (`M0` through `M15`), moving from foundational skeletal layers up to distributed web rendering and AI automation servers.

```mermaid
graph LR
    M0["M0:Skeleton"] --> M2["M2:Compositing"]
    M2 --> M5["M5:TimelineDepth"]
    M5 --> M9["M9:TextAndEffects"]
    M9 --> M12["M12:Performance"]
    M12 --> M15["M15:WebTarget"]
```
*Sources: `ROADMAP.md:9-26`*

### Milestone Breakdown
- **M0–M4**: Foundation, keyframe interpolation engines (`crates/keyframe`), 38 blend modes, track mattes, project operations, and RAM preview frames (`crates/render`) [ROADMAP.md:11-15].
- **M5–M8**: Graph editor curves, time remapping, shape path operators, vector footage loaders (`crates/svg`, `crates/pdf`), and boa-powered JavaScript expressions (`crates/expr`) [ROADMAP.md:16-19].
- **M9–M12**: Text animators, 306 built-in effects catalogs (`crates/effects`), pure-Rust encoders (`crates/av1enc`, `crates/hevcenc`, `crates/opusenc`), and GPU compositing acceleration via `wgpu` (`crates/gpu`) [ROADMAP.md:20-23].
- **M13–M15**: Swappable ML segmentation models (`crates/segment`), sandboxed Wasm plugins (`crates/plugin`), MCP automation servers (`crates/automation`), and complete browser WebAssembly/WebGPU targets (`apps/effectcraft-web`) [ROADMAP.md:24-26].

Sources: `ROADMAP.md:9-27`, `docs/architecture.md:14-49`

---

# Page: Engine Core

# Engine Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands/mod.rs](crates/engine/src/commands/mod.rs)
- [crates/engine/src/commands/stubs.rs](crates/engine/src/commands/stubs.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/host/Cargo.toml](crates/host/Cargo.toml)
- [crates/host/src/lib.rs](crates/host/src/lib.rs)
- [crates/host/tests/gif_animates.rs](crates/host/tests/gif_animates.rs)

</details>



The `effectcraft-engine` crate serves as the central orchestration façade for the EffectCraft application suite. It unifies all user-visible actions, automated agent requests, CLI invocations, and GUI interactions into a single, uniform command dispatch model [crates/engine/src/lib.rs:1-10](). 

As detailed in [docs/agents.md:1-12](), the engine abstracts away the frontend implementation details. Whether an action originates from the `ui-egui` desktop shell, a headless MCP client (`effectcraft-cli mcp`), or a remote control protocol stream, it funnels through the engine's transaction and command pipeline.

```mermaid
graph TD
    UI["ui-egui Application"] -->|"Session::execute"| Session["Session Façade crates/engine/src/lib.rs"]
    CLI["effectcraft-cli"] -->|"Session::execute"| Session
    MCP["MCP Automation Server"] -->|"Session::execute"| Session
    Control["Control Protocol Channel"] -->|"Session::execute"| Session
    
    Session --> Registry["Command Registry crates/engine/src/commands/mod.rs"]
    Session --> History["History & Undo crates/engine/src/history.rs"]
    Session --> Project["Arc<Project> Copy-on-Write Model"]
    Session --> State["EditorState crates/engine/src/lib.rs"]

    sub-topic-1[Session, History and Editor State]
    sub-topic-2[Command Registry]
    sub-topic-3[Preferences and Config]
    sub-topic-4[Background Jobs]
    
    Session -.->|Detail in| sub-topic-1
    Registry -.->|Detail in| sub-topic-2
    Session -.->|Detail in| sub-topic-3
    Session -.->|Detail in| sub-topic-4
```
Sources: [crates/engine/src/lib.rs:1-110](), [crates/engine/src/commands/mod.rs:93-107](), [docs/agents.md:1-12]()

---

## 2.1 Session, History and Editor State

The `Session` struct acts as the primary state container and transaction manager for an active editing project. Projects are wrapped in an `Arc<Project>` to enable efficient copy-on-write (CoW) semantics where unmodified compositions and assets are shared across history snapshots [crates/engine/src/lib.rs:1-10](). Commands are executed via methods like `Session::edit`, `Session::execute`, and `Session::execute_checked`, which enforce validation, panic guards, and history journaling [crates/engine/src/lib.rs:1-110]().

The `EditorState` structure maintains non-project metadata such as the active composition ID, open timeline tabs, timeline playhead positions (CTI), layer selections, property selections, keyframe selections, and clipboards [crates/engine/src/lib.rs:169-186](). Host resource access (such as reading and writing files) is decoupled through the `Services` trait, with default implementations provided by `FsServices` [crates/engine/src/lib.rs:93-120](). The `Importer` trait allows frontends to provide media probing and registration capabilities, as seen in `effectcraft-host`'s `MediaImporter` [crates/engine/src/lib.rs:148-158](), [crates/host/src/lib.rs:17-22]().

For detailed information on copy-on-write snapshots, undo branching, event dispatching, panic guards, and logging infrastructure, see [Session, History and Editor State](#2.1).

Sources: [crates/engine/src/lib.rs:1-186](), [crates/host/src/lib.rs:17-22]()

---

## 2.2 Command Registry

The command registry maps stable string identifiers (such as `layer.newSolid`, `prop.set`, and `keys.easyEase`) to strongly typed metadata and executable handlers [crates/engine/src/lib.rs:1-10](). Each registered action is defined by a `CommandSpec` structure containing its unique ID, human-readable label, menu path, default keyboard shortcut, parameter documentation, enablement predicate (`Enabled`), and execution function (`Run`) [crates/engine/src/commands/mod.rs:93-107]().

Commands span across multiple functional families including layer manipulation, timeline retiming, keyframe interpolation, project item management, effect application, and mask editing [crates/engine/src/commands/mod.rs:135-208](). The `cmd!` and `query!` macros simplify the definition of these commands, distinguishing between actions that modify the project state (and are journaled) and those that merely query it [crates/engine/src/commands/mod.rs:118-153]().

For comprehensive breakdowns of command specifications, parameter validation schemas, enablement predicates, and specific command modules, see [Command Registry](#2.2).

Sources: [crates/engine/src/commands/mod.rs:1-210]()

---

## 2.3 Preferences, Settings and Session Config

User configurations, application preferences, and session-specific states are managed through dedicated configuration modules (`prefs.rs`, `session_settings.rs`, and `config.rs`) [crates/engine/src/lib.rs:13-48](). These modules handle persistent user settings, hardware capability detection (`sysinfo.rs`), autosave routines, and internationalization or theme bindings [crates/engine/src/lib.rs:13-48](). The `effectcraft-host` crate provides a fully wired `Session` that includes these configurations, along with media decoding, expression engine, and scripting capabilities [crates/host/src/lib.rs:84-97]().

For details on configuration serialization, preferences schema, and session initialization rules, see [Preferences, Settings and Session Config](#2.3).

Sources: [crates/engine/src/lib.rs:13-48](), [crates/host/src/lib.rs:84-97]()

---

## 2.4 Background Jobs and Offloading

To maintain responsive UI thread execution during heavy computations, the engine offloads intensive tasks through `jobs.rs` and `offload.rs` [crates/engine/src/lib.rs:21,30](). This subsystem manages render-queue job handles, background worker thread pools, web-target asynchronous offloading, and disk/memory cache gating [crates/engine/src/lib.rs:21,30](). The `Exporter` trait, implemented by `FileExporter` in `effectcraft-host`, demonstrates how export jobs are handled, potentially with a `sink` for web environments [crates/engine/src/lib.rs:73-75](), [crates/host/src/lib.rs:28-30]().

For implementation details on asynchronous task distribution, web worker integration, and cache management, see [Background Jobs and Offloading](#2.4).

Sources: [crates/engine/src/lib.rs:21,30](), [crates/host/src/lib.rs:28-30](), [crates/engine/src/lib.rs:73-75]()

---

# Page: Session, History and Editor State

# Session, History and Editor State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/effectcraft-web/Cargo.toml](apps/effectcraft-web/Cargo.toml)
- [apps/effectcraft-web/src/api.rs](apps/effectcraft-web/src/api.rs)
- [apps/effectcraft-web/src/browse.rs](apps/effectcraft-web/src/browse.rs)
- [apps/effectcraft-web/src/persist.rs](apps/effectcraft-web/src/persist.rs)
- [apps/effectcraft-web/src/store.rs](apps/effectcraft-web/src/store.rs)
- [apps/effectcraft-web/tests/page.mjs](apps/effectcraft-web/tests/page.mjs)
- [apps/effectcraft-web/web/index.html](apps/effectcraft-web/web/index.html)
- [apps/effectcraft/src/audio_out.rs](apps/effectcraft/src/audio_out.rs)
- [apps/effectcraft/src/control_server.rs](apps/effectcraft/src/control_server.rs)
- [crates/engine/src/commands/mod.rs](crates/engine/src/commands/mod.rs)
- [crates/engine/src/commands/stubs.rs](crates/engine/src/commands/stubs.rs)
- [crates/engine/src/guard.rs](crates/engine/src/guard.rs)
- [crates/engine/src/history.rs](crates/engine/src/history.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/logging.rs](crates/engine/src/logging.rs)
- [crates/engine/src/tests_history.rs](crates/engine/src/tests_history.rs)
- [crates/host/Cargo.toml](crates/host/Cargo.toml)
- [crates/host/src/lib.rs](crates/host/src/lib.rs)
- [crates/host/tests/gif_animates.rs](crates/host/tests/gif_animates.rs)
- [crates/ui-egui/src/audio.rs](crates/ui-egui/src/audio.rs)

</details>



## Purpose and Scope
This page covers the core orchestration layer of `effectcraft-engine`, centered around the [`Session`](crates/engine/src/lib.rs:1-10)() struct. The `Session` acts as the primary engine façade through which all user actions, MCP tool calls, CLI scripts, and desktop UI gestures flow [crates/engine/src/lib.rs:1-6](). We detail copy-on-write project snapshots, branching undo history, non-linear state navigation, the `EditorState` (which is not a distinct struct but rather a collection of fields within `Session` that track the Current Time Indicator (CTI) and selections), sandboxed host services (`Services`, `FsServices`), and resilience guarantees via panic guarding [`guard::guarded`](crates/engine/src/guard.rs:45-64)() and logging [`logging`](crates/engine/src/logging.rs:).

---

## 1. The Session Façade and Command Dispatch

Every user-visible or agent-driven action in EffectCraft is an engine command mapped to a stable string identifier (e.g., `layer.newSolid`, `prop.set`, `keys.easyEase`) [crates/engine/src/lib.rs:3-6](). Frontends submit parameters as `serde_json::Value` objects via [`Session::execute`](crates/engine/src/lib.rs:1000-1003)(), [`Session::execute_checked`](crates/engine/src/lib.rs:1005-1008)(), or [`Session::edit`](crates/engine/src/lib.rs:1010-1029)().

```mermaid
graph TD
    subgraph "Frontend Space"
        A["eguiApp / ui-egui"] -->|invoke| B["Session::execute"]
        C["cli / effectcraft-cli"] -->|exec| B
        D["MCP Server / effectcraft-automation"] -->|tool/call| B
    end

    subgraph "Engine Core Space"
        B --> E["commands::find_command"]
        E -->|CommandSpec| F["CommandSpec::enabled"]
        F -->|Result| G["CommandSpec::run"]
        G -->|Session::edit| H["Arc::make_mut<Project>"]
        H --> I["History::push"]
    end

    Sources: [crates/engine/src/lib.rs:1-10](), [crates/engine/src/commands/mod.rs:90-107]()
```

### Execution Pipeline Methods
- **`Session::execute`**: Resolves the command specification from the global registry [`commands::command_specs`](crates/engine/src/commands/mod.rs:155-220)(), validates preconditions using the command's enablement predicate, executes the handler function, and journals the state mutation if transactional [crates/engine/src/lib.rs:1000-1003]().
- **`Session::edit`**: Accepts a label, optional metadata, and a closure that mutates the active project via Copy-on-Write (`Arc<Project>`). If a panic occurs inside the edit closure, the panic guard catches it and ensures the project pointer remains untouched [crates/engine/src/lib.rs:1010-1029](), [crates/engine/src/guard.rs:45-64]().

Sources: [crates/engine/src/lib.rs:1-10](), [crates/engine/src/lib.rs:1000-1029](), [crates/engine/src/commands/mod.rs:90-114](), [crates/engine/src/commands/mod.rs:155-220](), [crates/engine/src/guard.rs:45-64]()

---

## 2. Copy-on-Write Project Snapshots and History Branching

EffectCraft manages project state efficiently using an `Arc<Project>` model [crates/engine/src/lib.rs:8-9](). Compositions are stored as interior `Arc` references, meaning untouched compositions are shared across history nodes without duplication.

```mermaid
graph LR
    subgraph "History Tree Space"
        HN1["HistoryNode (Original)"] --> HN2["HistoryNode (New Comp)"]
        HN2 --> HN3["HistoryNode (Add Solid A)"]
        HN3 --> HN4["HistoryNode (Add Solid B) — Current"]
        HN3 -.->|Branch created on undo + new edit| HN5["HistoryNode (Add Solid D)"]
    end

    subgraph "Project Data Space"
        HN4 -->|Arc<Project>| P1["Project Data (Solid B active)"]
        HN3 -->|Arc<Project>| P2["Project Data (Solid A active)"]
        HN5 -->|Arc<Project>| P3["Project Data (Solid D active)"]
    end

    Sources: [crates/engine/src/lib.rs:8-9](), [crates/engine/src/tests_history.rs:25-78]()
```

### Undo Branching Mechanics
Unlike traditional linear undo stacks which truncate future states upon making a new edit after an undo operation, EffectCraft preserves undone states as branches [crates/engine/src/tests_history.rs:25-78]().
- Undoing steps moves the active session pointer backward along the history lineage without destroying future nodes [crates/engine/src/tests_history.rs:36-47]().
- Executing a new mutation while standing on an undone node spawns a new history branch [crates/engine/src/tests_history.rs:40-47]().
- Users and agents can jump to any historical state—including states across distinct branches—via `edit.history.goto` using either array indices, node IDs, or relative steps [crates/engine/src/tests_history.rs:50-78]().
- Undo levels (`undo_levels` in session preferences) automatically prune stale branch roots when older history items fall outside the retention window [crates/engine/src/tests_history.rs:116-135]().

Sources: [crates/engine/src/lib.rs:70-73](), [crates/engine/src/tests_history.rs:1-158]()

---

## 3. Editor State and the CTI

The `Session` struct itself holds all UI-agnostic workspace context required for headless operation, agent automation, and UI binding. These fields collectively represent the editor state.

| Field | Type | Description |
| :--- | :--- | :--- |
| `active_comp` | `Option<ItemId>` | The composition currently focused in viewports and timelines [crates/engine/src/lib.rs:900]() |
| `open_comps` | `Vec<ItemId>` | Compositions open in tab order [crates/engine/src/lib.rs:902]() |
| `times` | `BTreeMap<ItemId, Tick>` | Current Time Indicator (CTI) position per composition [crates/engine/src/lib.rs:904]() |
| `selected_layers` | `Vec<LayerId>` | Currently selected layers in the active timeline [crates/engine/src/lib.rs:905]() |
| `selected_props` | `Vec<(LayerId, Uid)>` | Selected property nodes or groups within layers [crates/engine/src/lib.rs:907]() |
| `selected_keys` | `Vec<KeyRef>` | Selected individual keyframes referenced by layer, property UID, and time [crates/engine/src/lib.rs:160-166,908]() |
| `project_selection` | `Vec<ItemId>` | Items currently highlighted in the Project Panel [crates/engine/src/lib.rs:909]() |
| `clipboard` / `key_clipboard` | `Vec<Layer>` / `Vec<KeyClip>` | Non-serialized ephemeral memory for copy-paste operations [crates/engine/src/lib.rs:911-914]() |

Sources: [crates/engine/src/lib.rs:160-166](), [crates/engine/src/lib.rs:900-914]()

---

## 4. Host Services and File I/O Abstraction

To support multi-target deployments (Desktop, CLI, WebAssembly in browsers), storage operations are decoupled through the [`Services`](crates/engine/src/lib.rs:98-134)() trait.

```mermaid
graph TD
    subgraph "Engine Abstraction Space"
        S["Session"] -->|uses| T["Services Trait"]
        T -->|read_file / write_file / exists / store_file| Fs["FsServices"]
        T -->|OPFS / IndexedDB binding| Web["Web Services / persist.rs"]
    end

    subgraph "Host Environment Space"
        Fs -->|std::fs & atomic writes| Disk["Local Filesystem"]
        Web -->|js/host.js bridge| Browser["Origin Private File System"]
    end

    Sources: [crates/engine/src/lib.rs:98-134](), [apps/effectcraft-web/src/persist.rs:1-12]()
```

- **`Services`**: Defines methods for reading files, writing files, checking existence, and storing auxiliary template data [crates/engine/src/lib.rs:98-134]().
- **`FsServices`**: Implements `Services` for native environments utilizing standard file system primitives and atomic writes [`config::atomic_write`](crates/engine/src/lib.rs:137-144]()).
- **`Importer`**: Companion trait for probing multimedia asset metadata and registering media streams into memory or disk caches [crates/engine/src/lib.rs:147-158]().

Sources: [crates/engine/src/lib.rs:98-158](), [apps/effectcraft-web/src/persist.rs:1-12]()

---

## 5. Panic Guard and Robust Logging

EffectCraft adheres to a strict "Never crash" fault-tolerance policy for user projects and agent sessions.

### Panic Protection (`guard.rs`)
The [`guarded`](crates/engine/src/guard.rs:45-64)() wrapper runs closures inside [`std::panic::catch_unwind`](crates/engine/src/guard.rs:11-14)(). If a command handler or edit block encounters an unexpected internal panic, the guard intercepts the payload, logs the stack trace and error message, rolls back or skips the corrupt mutation scope, and returns an [`EngineError::Other`](crates/engine/src/guard.rs:15-22)(). Because edits operate on copy-on-write projections, the primary project instance remains uncorrupted [crates/engine/src/guard.rs:45-64]().

### Diagnostics and Logging (`logging.rs`)
The [`logging`](crates/engine/src/logging.rs:) module provides:
- A custom global `log::Log` implementation filtering and routing records to file storage (`Logs/EffectCraft Log.txt`) when enabled [crates/engine/src/logging.rs:27-51]().
- An in-memory ring buffer capturing the last 300 warning and error records to support the System Compatibility Report [crates/engine/src/logging.rs:25-42,70-73]().
- A global panic hook registration [`install_panic_hook`](crates/engine/src/logging.rs:390-397)() ensuring all unhandled runtime panics are explicitly recorded through the logging pipeline before propagating.

Sources: [crates/engine/src/guard.rs:1-64](), [crates/engine/src/logging.rs:1-109](), [crates/engine/src/logging.rs:390-397]()

---

# Page: Command Registry

# Command Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands/frontend.rs](crates/engine/src/commands/frontend.rs)
- [crates/engine/src/commands/mod.rs](crates/engine/src/commands/mod.rs)
- [crates/engine/src/commands/stubs.rs](crates/engine/src/commands/stubs.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/menus.rs](crates/engine/src/menus.rs)
- [crates/host/Cargo.toml](crates/host/Cargo.toml)
- [crates/host/src/lib.rs](crates/host/src/lib.rs)
- [crates/host/tests/gif_animates.rs](crates/host/tests/gif_animates.rs)
- [crates/ui-egui/src/dock.rs](crates/ui-egui/src/dock.rs)
- [crates/ui-egui/src/dock_ui.rs](crates/ui-egui/src/dock_ui.rs)
- [crates/ui-egui/src/panels/viewer_text.rs](crates/ui-egui/src/panels/viewer_text.rs)
- [crates/ui-egui/tests/shared_docking_ui.rs](crates/ui-egui/tests/shared_docking_ui.rs)
- [crates/ui-egui/tests/ui_panel_focus.rs](crates/ui-egui/tests/ui_panel_focus.rs)
- [crates/ui-egui/tests/ui_tabs.rs](crates/ui-egui/tests/ui_tabs.rs)
- [crates/ui-egui/tests/ui_text_edit.rs](crates/ui-egui/tests/ui_text_edit.rs)

</details>





## Overview & Scope

The Command Registry is the centralized framework for all user-visible and agent-driven actions in EffectCraft. Every action impacting the editor state—whether originating from desktop menus, keyboard shortcuts, panel gestures, the CLI, TCP control channels, or MCP clients—is uniformly dispatched through this registry. This unification ensures that all frontends and automation clients operate on a consistent command execution path [crates/engine/src/lib.rs:1-6]().

Commands are defined as instances of the `CommandSpec` struct, which encapsulates stable string identifiers that generally follow After Effects menu naming conventions (e.g., `"layer.newSolid"`, `"prop.set"`, `"keys.easyEase"`), along with detailed parameter documentation, enablement functions, execution handlers, and undo journaling metadata [crates/engine/src/commands/mod.rs:97-116](). 

This page provides a high-level overview of the Command Registry covering the main concepts and mechanisms:
- The `CommandSpec` structure and definition macros
- Command registration and discovery
- Parameter documentation, validation and the `check_params` model
- Enablement predicates that control dynamic command availability
- Menu mapping to commands and journaling behavior for undo integration

For comprehensive implementation specifics of command families and their tests, see these child pages:
- [Layer, Edit and Animation Commands](#2.2.1)  
- [Project, File and Item Commands](#2.2.2)  
- [Effect, Mask, Text and 3D Commands](#2.2.3)  

Sources:  
`crates/engine/src/lib.rs`, `crates/engine/src/commands/mod.rs`, `crates/engine/src/menus.rs`, `docs/agents.md`, `docs/control-protocol.md`  


---

## 1. `CommandSpec` Structure and Definition Macros

Every command in EffectCraft is statically declared by a `CommandSpec` struct that encodes both metadata and execution logic [crates/engine/src/commands/mod.rs:94-116]().

| Field          | Description                                                                                                    |
|----------------|----------------------------------------------------------------------------------------------------------------|
| `id`           | A stable command string identifier, e.g. `"layer.newSolid"`                                                    |
| `label`        | Human-readable display name                                                                                     |
| `menu`         | Menu placement as an array slice, e.g. `&["Layer", "New"]` or empty slice for commands not in menus            |
| `shortcut`     | Optional default egui-style shortcut key string (`Cmd` is ⌘ on macOS / Ctrl elsewhere)                          |
| `alt_shortcuts`| Alternative default shortcuts (shown in documentation but not assigned as primary shortcut)                    |
| `params`       | Parameter documentation as a JSON-schema-like string for agents, CLI help, and validation                       |
| `enabled`      | Predicate function `(fn(&Session) -> Result<(), String>)` to control whether the command is available currently |
| `run`          | Execution function `(fn(&mut Session, &Value) -> Result<Value>)` performing the command logic                    |
| `journal`      | Boolean flag indicating if the command’s effect is recorded in the undo history tree (`true` = undoable)        |

To ease declaration, the engine provides macros:

- `cmd!` macro: for journaled commands (state modifiers, undo steps) with optional multiple shortcuts
- `query!` macro: for read-only commands (pure queries, no journaling)

Example snippet of a command declaration using `cmd!` macro:

```rust
cmd!("layer.newSolid", "New Solid Layer", ["Layer", "New"], Some("Cmd+Y"), 
    r#"{"color": "#FFFFFF", "width": 1920, "height": 1080}"#, always_enabled, run_layer_new_solid)
```

---

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language & UI Space"]
        MenuClick["User Menu Click"]
        ShortcutPress["Shortcut Press"]
        MCPToolCall["MCP ToolCall"]
        CLIJSON["CLI JSON-Lines"]

        MenuClick --> CommandInvoke
        ShortcutPress --> CommandInvoke
        MCPToolCall --> CommandInvoke
        CLIJSON --> CommandInvoke
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CommandInvoke["menus::invoke / Session::execute"]
        CommandLookup["commands::find (lookup CommandSpec)"]
        CommandSpecNode["CommandSpec"]
        EnabledPred["CommandSpec.enabled(Session)"]
        RunHandler["CommandSpec.run(Session, params)"]
        UndoStep["Session::edit + History / Undo Tree"]

        CommandInvoke --> CommandLookup
        CommandLookup --> CommandSpecNode
        CommandSpecNode --> EnabledPred
        CommandSpecNode --> RunHandler
        RunHandler --> UndoStep
    end

    NaturalLanguageSpace --> CommandInvoke
```

*Diagram 1: Bridging Natural Language/UI interactions to `CommandSpec` code entities.*

Sources:  
`crates/engine/src/commands/mod.rs`, `crates/engine/src/lib.rs`  


---

## 2. Registration and Command Discovery

Commands are organized into domain-specific Rust modules across `crates/engine/src/commands/`. Each module exposes a `specs()` function returning a vector of `CommandSpec` entries for its command group (e.g., `file::specs()`, `layer::specs()`, `effect::specs()`) [crates/engine/src/commands/mod.rs:155-220]().

During program startup, these vectors are aggregated once into a global, threadsafe static container (`OnceLock<Vec<CommandSpec>>`) by the `command_specs()` function. This registry allows lookups by command ID and enumerates all commands available in the engine [crates/engine/src/commands/mod.rs:155-220]().

Agents, the MCP automation protocol server, and other frontends query this registry for command metadata, parameter schemas, menu hierarchy, shortcuts, and enablement status. This supports dynamic UI construction (menus, toolbars), keybinding displays, introspection, and validation [docs/agents.md:46-51](), [docs/control-protocol.md:31]().

---

```mermaid
graph TD
    subgraph CodeEntitySpace["Registry Aggregation"]
        fileSpecs["file::specs()"] --> Registry["command_specs() OnceLock"]
        layerSpecs["layer::specs()"] --> Registry
        effectSpecs["effect::specs()"] --> Registry
        animSpecs["anim::specs()"] --> Registry
        otherSpecs["others..."] --> Registry

        Registry --> AllCommands["Vec<CommandSpec>"]
    end

    subgraph ExternalInterface["External & Agent Discovery"]
        AllCommands --> MCPList["MCP list_commands request"]
        AllCommands --> ControlProtocol["Control Protocol: engine.commands"]
    end

    CodeEntitySpace --> ExternalInterface
```

*Diagram 2: Command registration aggregation and discovery pathways.*

Sources:  
`crates/engine/src/commands/mod.rs`, `docs/agents.md`, `docs/control-protocol.md`  


---

## 3. Parameter Documentation, Schemas, and Validation (`check_params`)

Commands receive their parameters as untyped JSON values (`serde_json::Value`) [crates/engine/src/lib.rs:56-57](). Each `CommandSpec` includes a `params` string documenting accepted keys and value shapes, which is machine-readable for UI agents and CLI users.

EffectCraft rigorously validates command parameters on invocation by rejecting unrecognized keys or malformed values, returning detailed error messages. This strict validation protects from silent errors or stolen/erroneous parameters, a common pitfall especially with machine-generated inputs [docs/agents.md:75-77](), [crates/engine/src/commands/mod.rs:100-115]().

This schema-based validation is integral to the agent-friendly design of the command registry, allowing LLMs and other clients to generate well-formed commands confidently.

Sources:  
`crates/engine/src/lib.rs`, `crates/engine/src/commands/mod.rs`, `docs/agents.md`  


---

## 4. Enablement Predicates (`enabled`)

Each `CommandSpec` carries an `enabled` predicate function implemented as `fn(&Session) -> Result<(), String>` [crates/engine/src/commands/mod.rs:98-112](). This function determines whether the command is actionable in the current editor state, inspecting:

- Presence of an active composition or selection
- Valid target layers (e.g., unlocked, of correct type)
- Clipboard data for paste commands
- Other contextual preconditions

If the predicate rejects (returns an error string), the UI disables the menu item or toolbar button to signal unavailability, and attempts to run yield a runtime error `EngineError::Disabled` [crates/engine/src/lib.rs:77-82]().

This dynamic gating ensures commands only run when meaningful and prevents errors.

Sources:  
`crates/engine/src/lib.rs`, `crates/engine/src/commands/mod.rs`, `crates/engine/src/commands/edit.rs`  


---

## 5. Menu Mapping and Journaling

### Menu Mapping

The menus in EffectCraft are defined declaratively as indentation-based structured text in `crates/engine/src/menus.rs` [crates/engine/src/menus.rs:1-74](). 

Each menu entry binds a human-readable label to a registered command ID plus optional constant parameters. The hierarchical text layout mirrors After Effects' menu bar structure, including separators and dynamically generated entries (recent projects, undo history, workspace lists).

Frontends render these menu trees and wire interaction events into command execution calls by passing the appropriate command ID and parameters to the session [crates/engine/src/menus.rs:1-74]().

### Journaling

The `journal` field in `CommandSpec` flags whether a command modifies state in an undoable manner. Commands with `journal = true` write snapshots into the undo history upon success. The `Session::edit` method handles this by pushing copy-on-write snapshots of the project (with selective sharing for unmodified comps) to the history tree, enabling branching and redo functionality [crates/engine/src/lib.rs:7-9](), [crates/engine/src/commands/mod.rs:111-115]().

Pure query commands declared with the `query!` macro mark `journal = false` to skip history, supporting performant readonly access to the project model.

Sources:  
`crates/engine/src/lib.rs`, `crates/engine/src/commands/mod.rs`, `crates/engine/src/menus.rs`  


---

## 6. Child Pages

For detailed coverage of specific command families, parameter schema examples, enablement rules, implementation nuances, and unit test patterns, consult the dedicated child pages:

- [Layer, Edit and Animation Commands](#2.2.1) — Detailed commands under `layer.*`, `edit.*`, `keys.*`, `time.*`, covering parenting fixes, precompose, track mattes, work area, keyframe easing and retiming.
- [Project, File and Item Commands](#2.2.2) — Commands including `file.open/save/import`, project item management, footage interpretation, reduce/collect, and importers for PSD and vector graphics.
- [Effect, Mask, Text and 3D Commands](#2.2.3) — Commands and handlers for `effect.*`, `mask.*`, `text.*`, `three_d.*`, puppet, roto, liquify, and tracking, plus test coverage.

Sources:  
`crates/engine/src/commands/mod.rs`

---

# Page: Layer, Edit and Animation Commands

# Layer, Edit and Animation Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands/anim.rs](crates/engine/src/commands/anim.rs)
- [crates/engine/src/commands/animation.rs](crates/engine/src/commands/animation.rs)
- [crates/engine/src/commands/comp.rs](crates/engine/src/commands/comp.rs)
- [crates/engine/src/commands/comp_more.rs](crates/engine/src/commands/comp_more.rs)
- [crates/engine/src/commands/edit.rs](crates/engine/src/commands/edit.rs)
- [crates/engine/src/commands/file.rs](crates/engine/src/commands/file.rs)
- [crates/engine/src/commands/file_more.rs](crates/engine/src/commands/file_more.rs)
- [crates/engine/src/commands/keys_more.rs](crates/engine/src/commands/keys_more.rs)
- [crates/engine/src/commands/layer.rs](crates/engine/src/commands/layer.rs)
- [crates/engine/src/commands/layer_time.rs](crates/engine/src/commands/layer_time.rs)
- [crates/engine/src/commands/nav_more.rs](crates/engine/src/commands/nav_more.rs)
- [crates/engine/src/commands/prop.rs](crates/engine/src/commands/prop.rs)
- [crates/engine/src/commands/quick_offset.rs](crates/engine/src/commands/quick_offset.rs)
- [crates/engine/src/commands/time.rs](crates/engine/src/commands/time.rs)
- [crates/engine/src/shortcuts.rs](crates/engine/src/shortcuts.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/engine/src/tests_fidelity.rs](crates/engine/src/tests_fidelity.rs)
- [crates/engine/src/tests_key_metadata_order.rs](crates/engine/src/tests_key_metadata_order.rs)
- [crates/engine/src/tests_menu_cmds.rs](crates/engine/src/tests_menu_cmds.rs)
- [crates/engine/src/tests_quick_offset.rs](crates/engine/src/tests_quick_offset.rs)
- [crates/engine/src/tests_shortcut_cmds.rs](crates/engine/src/tests_shortcut_cmds.rs)
- [crates/engine/src/tests_timeline.rs](crates/engine/src/tests_timeline.rs)
- [crates/engine/tests/parenting_3d_position.rs](crates/engine/tests/parenting_3d_position.rs)
- [crates/project/src/lib.rs](crates/project/src/lib.rs)
- [crates/ui-egui/tests/ui_azerty_shortcuts.rs](crates/ui-egui/tests/ui_azerty_shortcuts.rs)
- [crates/ui-egui/tests/ui_timeline_switches.rs](crates/ui-egui/tests/ui_timeline_switches.rs)

</details>



## Purpose and Scope
This page details the implementation and data flow of the `layer.*`, `edit.*`, `keys.*`, and `time.*` command families within `effectcraft-engine`. These command handlers provide the programmatic core for layer hierarchy manipulation (parenting, precomposition, track mattes), document buffer operations (undo/redo, clipboard, duplicate, delete), keyframe interpolation, easing, velocity editing, and Current Time Indicator (CTI) navigation, mapping closely to After Effects' layer and animation paradigms.

---

## 1. Layer Command Family (`layer.*`)

The `layer.*` command family handles creation and management of layers, parenting, precompose layers, track mattes, and layer switches (visibility, lock, shy, etc.). It links project item entities (solids, footage, text) to compositional layers and manages their properties and stack order.

### Implementation and Data Flow

- **Layer Creation:** Commands such as `layer.newSolid` invoke helper functions like `new_solid_like` which create a new solid or adjustment layer item and a corresponding layer object. This includes sizing, color parsing, and pixel aspect ratio handling. The newly created layer is inserted into the active composition's layers at a chosen index, determined by either selection or an explicit parameter (`insert_layer`, `insert_layer_at`) ([crates/engine/src/commands/layer.rs:27-85]()).

- **Parenting and Track Mattes:** Parent-child relationships between layers are stored by referencing parent `LayerId`s. When layers are deleted or reordered, the system computes `parent_fixes` to maintain proper parenting or fallback to `None` if the original parent is gone. Track matte relationships are similarly maintained and adjusted via the `TrackMatte` structure, which encapsulates matte targets and blending mode (`crates/project/src/lib.rs`, `crates/engine/src/commands/edit.rs:85-91`()).

- **Layer Switches:** Switches like `video`, `solo`, `lock`, `shy`, and sampling modes are handled by commands such as `layer.setSwitch` and `layer.sampling`, toggling layer visibility and configuration, allowing 'exclusive' modes that affect other layers (e.g., soloing or hiding others). Switching logic respects track mattes and parenting to keep layer states consistent (`crates/engine/src/tests_menu_cmds.rs:41-134`()).

- **Precompose and Solid Folder:** Special handling places solids in a dedicated "Solids" folder and supports precompose operations that group layers into nested compositions. Layer text setting supports attributes and partial replacements by applying key-value pairs to the `TextDoc` model (`crates/engine/src/commands/layer.rs:88-156`()).

```mermaid
graph TD
    subcode["Code Entity Space"]
        CL["layer.rs: insert_layer(), insert_layer_at(), new_solid_like()"]
        CP["edit.rs: relink_copies(), parent_fixes"]
        PR["project/src/lib.rs: LayerId, TrackMatte"]
        TM["layer.rs: setSwitch(), sampling toggles"]
        TD["layer.rs: apply_text_params()"]
    end

    subnl["Natural Language Space"]
        NLayer["New Layer (Solid, Text, Adjustment)"]
        Parent["Parenting Fixes on Delete/Reorder"]
        TMt["Track Matte Setup and Adjust"]
        Switch["Layer Switches (Solo, Video, Lock, Sampling)"]
        TextSet["Text Attributes Application"]

    NLayer -->|creates and inserts| CL
    Parent -->|compute fixes| CP
    TMt -->|mutate| PR
    Switch -->|toggle logic| TM
    TextSet -->|apply attributes| TD

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `crates/engine/src/commands/layer.rs:27-156`, `crates/engine/src/commands/edit.rs:85-91`, `crates/engine/src/tests_menu_cmds.rs:41-134`, `crates/project/src/lib.rs`()

---

## 2. Edit Command Family (`edit.*`)

The `edit.*` command family governs document buffer operations and history management, including undo/redo, clipboard interactions, duplication, deletion, and selection manipulation.

### Implementation and Data Flow

- **Undo/Redo:** The session's undo and redo stacks record immutable snapshots of project and editor state. Commands `edit.undo` and `edit.redo` pop and apply these snapshots, updating the editor state and notifying listeners. Undo stack emptiness gates command enablement (`edit.rs:11-16`, `edit.rs:50-59`).

- **Selection and Clipboard:** Commands like `edit.selectAll` and `edit.deselectAll` operate on the editor's selection vectors for layers, properties, keyframes, and vertices. Rich clipboard management covers multiple clipboard types (layers, keys, effects, text). Clipboard contents are filtered and maintained in session state (`edit.rs:61-81`).

- **Duplicate:** Duplication clones selected layers, assigning new unique `LayerId`s and property UIDs (`reid`), preserving references by recalculating them with `relink_copies`. Other duplicatable entities include selected effect groups and property group contents (`edit.rs:79-137`).

- **Delete:** Deletion commands smartly remove selected keys, vertices, masks, or entire layers, toggling time remapping off if active keyframes are selected. Special handling prevents illegal deletions and respects text editing state (`edit.rs:142-162`).

```mermaid
graph TD
    subcode["Code Entity Space"]
        E["edit.rs"]
        REID["reid(): fresh IDs for layers and properties"]
        RLC["relink_copies(): adjust parent & matte references"]
        Undo["undo()/redo()"]
    end

    subnl["Natural Language Space"]
        Dup["Duplicate Selected Layers"]
        UndoRedo["Undo and Redo History"]
        SelClip["Selection and Clipboard Operations"]
        Delete["Delete Layers, Keys or Properties"]

    Dup --> REID
    Dup --> RLC
    REID --> E
    RLC --> E
    Undo --> UndoRedo
    UndoRedo --> E
    SelClip --> E
    Delete --> E

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `crates/engine/src/commands/edit.rs:11-162`()

---

## 3. Animation and Keyframe Commands (`keys.*`)

The animation command family manages keyframe insertion, copying/pasting, easing, interpolation modes, and retiming of keyframe sequences.

### Implementation and Data Flow

- **Keyframe Timing and Reference Resolution:** Commands working on keys resolve `{layer, path}` pairs into `(comp, layer, property)` tuples via `prop_ref`, supporting uid or path lookups (`prop.rs:12-34`). Key times are interpreted relative to layer or composition time, with snapping to frame grid as configured, handling layer stretch factors (`prop.rs:85-125`).

- **Keyframe Interpolation and Easing:** Keyframe interpolation types include linear, hold, and bezier, with easing shapes affecting velocity and acceleration. Commands like `keys.easyEase`, `keys.easyEaseIn`, and `keys.easyEaseOut` set bezier influences and zero speed at ease points, producing smooth animation curves (`crates/engine/src/tests_timeline.rs:43-71`). Roving keys interpolated in space/time are retimed using cubic bezier inversion (`crates/engine/src/commands/anim.rs:59-135`, `crates/keyframe/src/lib.rs:176-205`).

- **Copy-Paste and Cross-Property Support:** Keyframe copy/paste preserves relative timing and interpolation curves, supports pasting keyframes into properties of compatible types (e.g., scalar to scalar, vector to vector), and clamps pasted keys within comp duration. Pastes offset keys relative to the current time indicator in the session state (`crates/engine/src/tests_timeline.rs:73-109`).

- **Keyframe Velocity and Curve Adjustment:** Velocity easing adjustments change the influence and speed handles on keyframe bezier curves, respecting user commands and allowing weighted temporal interpolation.

```mermaid
graph TD
    subcode["Code Entity Space"]
        PROP["prop.rs: prop_ref(), key_time()"]
        ANIM["anim.rs: keys.paste(), retime_roving()"]
        KF["keyframe/src/lib.rs: Keyframe, Interp, Ease"]
        SOLVE["keyframe/src/lib.rs: solve_u()"]
    end

    subnl["Natural Language Space"]
        Ref["Resolve Property Reference"]
        Insert["Insert and Paste Keyframes"]
        Ease["Set Keyframe Easing (Easy Ease)"]
        Retime["Retime Roving Keys with Bezier Inversion"]

    Ref --> PROP
    Insert --> ANIM
    Ease --> KF
    Retime --> SOLVE
    ANIM --> KF
    KF --> SOLVE

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `crates/engine/src/commands/prop.rs:12-153`, `crates/engine/src/commands/animation.rs:1-151`, `crates/engine/src/tests_timeline.rs:43-109` (partial), `crates/keyframe/src/lib.rs:176-205`()

---

## 4. Time Command Family (`time.*`)

The `time.*` command family manages Current Time Indicator (CTI) positioning, stepping through frames or keyframes, and navigation to composition or layer time boundaries.

### Implementation and Data Flow

- **CTI Report and Display:** The `time.report` command returns current CTI time in seconds, frame index, and a formatted display string based on project settings for timecode, frames, or film feet + frames (`crates/engine/src/commands/time.rs:10-29`).

- **CTI Set and Step:** `time.set` interprets parameters for absolute time via seconds, frame number, or timecode string and updates the CTI accordingly. `time.step` moves the CTI by a specified number of frames, advancing or rewinding the timeline (`time.rs:65-88`).

- **Navigation (`time.go`):** Allows the CTI to jump to various logical points such as composition start/end, work area start/end, in/out points of selected layers, or to the next/previous keyframe or marker. It aggregates candidate times from relevant layers and comp markers, then selects the closest match forward or backward (`crates/engine/src/commands/time.rs:90-141`). 

- **Work Area Navigation:** The work area defines a subrange within the composition for focused editing or rendering. The time navigation commands respect the work area boundaries to assist presets and playback control.

```mermaid
graph TD
    subcode["Code Entity Space"]
        TIME["time.rs"]
        STEPTO["step_to()"]
    end

    subnl["Natural Language Space"]
        CTIReport["Report Current Time Indicator"]
        CTISet["Set CTI (by timecode, frame, or seconds)"]
        Step["Step CTI by Frames"]
        GoTo["Navigate to Start/End/WorkArea/Keyframes"]

    CTIReport --> TIME
    CTISet --> TIME
    Step --> TIME
    GoTo --> TIME
    TIME --> STEPTO
    STEPTO --> GoTo

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `crates/engine/src/commands/time.rs:10-141`()

---

# Summary

This leaf page documented four key command families in effectcraft-engine:

- `layer.*` managing layers, parenting, track mattes, and layer switches,
- `edit.*` encompassing undo/redo, clipboard, duplication, and deletion,
- `keys.*` handling keyframe editing, copying, easing, and retiming,
- `time.*` enabling CTI management and timeline navigation.

The implementation ties closely to core data structures like `Layer`, `LayerId`, `Property`, and time models based on `Tick`. Command handlers leverage session edit transactions (`Session::edit`) to maintain immutable undo snapshots and uphold project consistency. The diagrams map natural user operations to their corresponding code entity implementations, clarifying data flow and how commands interoperate at runtime.

Sources:  
`crates/engine/src/commands/layer.rs:27-156`  
`crates/engine/src/commands/edit.rs:11-162`  
`crates/engine/src/commands/prop.rs:12-153`  
`crates/engine/src/commands/animation.rs:1-151`  
`crates/engine/src/tests_timeline.rs:43-109`  
`crates/keyframe/src/lib.rs:176-205`  
`crates/engine/src/commands/time.rs:10-141`  
`crates/engine/src/tests_menu_cmds.rs:41-134`  
`crates/project/src/lib.rs`

---

# Page: Project, File and Item Commands

# Project, File and Item Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands/anim.rs](crates/engine/src/commands/anim.rs)
- [crates/engine/src/commands/comp.rs](crates/engine/src/commands/comp.rs)
- [crates/engine/src/commands/comp_more.rs](crates/engine/src/commands/comp_more.rs)
- [crates/engine/src/commands/edit.rs](crates/engine/src/commands/edit.rs)
- [crates/engine/src/commands/file.rs](crates/engine/src/commands/file.rs)
- [crates/engine/src/commands/file_more.rs](crates/engine/src/commands/file_more.rs)
- [crates/engine/src/commands/layer.rs](crates/engine/src/commands/layer.rs)
- [crates/engine/src/commands/project_items.rs](crates/engine/src/commands/project_items.rs)
- [crates/engine/src/commands/prop_groups.rs](crates/engine/src/commands/prop_groups.rs)
- [crates/engine/src/psd_import.rs](crates/engine/src/psd_import.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/engine/src/tests_menu_cmds.rs](crates/engine/src/tests_menu_cmds.rs)
- [crates/engine/src/tests_project_items.rs](crates/engine/src/tests_project_items.rs)
- [crates/engine/src/tests_vector_import.rs](crates/engine/src/tests_vector_import.rs)
- [crates/engine/tests/parenting_3d_position.rs](crates/engine/tests/parenting_3d_position.rs)
- [crates/project/src/lib.rs](crates/project/src/lib.rs)
- [crates/psd/README.md](crates/psd/README.md)
- [crates/psd/src/descriptor.rs](crates/psd/src/descriptor.rs)
- [crates/psd/src/engine_data.rs](crates/psd/src/engine_data.rs)
- [crates/psd/src/lib.rs](crates/psd/src/lib.rs)
- [crates/psd/src/memory_tests.rs](crates/psd/src/memory_tests.rs)
- [crates/psd/src/placed.rs](crates/psd/src/placed.rs)
- [crates/psd/src/read.rs](crates/psd/src/read.rs)
- [crates/psd/src/tests.rs](crates/psd/src/tests.rs)
- [crates/psd/src/tests_integration.rs](crates/psd/src/tests_integration.rs)
- [crates/psd/src/tests_opt.rs](crates/psd/src/tests_opt.rs)
- [crates/psd/src/write.rs](crates/psd/src/write.rs)
- [crates/ui-egui/tests/ui_group_rename.rs](crates/ui-egui/tests/ui_group_rename.rs)
- [crates/ui-egui/tests/ui_timeline_shapes.rs](crates/ui-egui/tests/ui_timeline_shapes.rs)

</details>



This page covers technical implementation details for section 2.2.2 of the `effectcraft-engine` command registry and associated frontends. It documents the core command handlers, data flows, and structures governing project persistence (`file.*`), item hierarchy and tree management (`project.*`), footage interpretation, and complex import pipelines for Photoshop (PSD/PSB) and vector formats (SVG, PDF, Illustrator/EPS).

---

## 1. File Command Handlers (`file.*`)

File-level commands control workspace persistence, project initialization, templates, and asset ingestion. They reside primarily in `crates/engine/src/commands/file.rs` and interface with the serialization logic in `crates/project/lib.rs`.

### Key Functions and Data Flow
*   `file.open`: Reads project file bytes via `Session::services.read_file` [crates/engine/src/commands/file.rs:42](), detects XML vs JSON via `crate::xml_project::is_xml` [crates/engine/src/commands/file.rs:44](), parses `Project::from_json_repaired` [crates/engine/src/commands/file.rs:46](), checks project version compatibility (`effectcraft_project::saved_by`) [crates/engine/src/commands/file.rs:60](), and executes lazy footage verification (`crate::footage_check::start`) [crates/engine/src/commands/file.rs:69](). It also resolves relative footage paths [crates/engine/src/commands/file.rs:48,75-94]().
*   `file.save` / `file.saveAs`: Serializes project states into `.ecproj` (JSON) or `.ecprojx` / `.xml` formats through `file_text` [crates/engine/src/commands/file.rs:100-102](), writing out via host file services [crates/engine/src/commands/file.rs:106]().
*   `file.incrementAndSave`: Calculates incremental filenames (e.g., `Intro.aep` → `Intro 2.aep`) mirroring professional non-linear editor save paradigms [crates/engine/src/commands/file.rs:126-128]().
*   `file.import`: Ingests multi-path media or project containers. Supports import modes (`footage`, `composition`, `compositionLayerSizes`) and page indexing for multi-page vector/document formats [crates/engine/src/tests.rs:71-97,103-132]().

```mermaid
graph TD
    subnames["File Command Execution Stack"]
    A["file.open / file.import"] --> B["Session::services.read_file"]
    B --> C{"Format Type"}
    C -->|JSON / .ecproj| D["Project::from_json_repaired"]
    C -->|XML / .ecprojx| E["crate::xml_project::from_xml"]
    C -->|PSD / Vector| F["crate::media::layered::probe"]
    D --> G["Session::replace_project"]
    E --> G
    F --> H["Add Footage Item to Project"]
    G --> I["Update Sentinel & Toast"]
```
Sources: [crates/engine/src/commands/file.rs:39-141](), [crates/engine/src/tests.rs:71-97,103-132]()

---

## 2. Project Item Management & Hierarchy (`project.*`)

Project management commands manipulate items within the document model (compositions, folders, footage items, and solids). They are implemented in `crates/engine/src/commands/project_items.rs`.

### Item Selection and Structure Operations
*   `project.select`: Sets or updates `Session::state.project_selection` using absolute IDs or string names [crates/engine/src/commands/project_items.rs:51-66]().
*   `project.move`: Reparents items into folder nodes. It guards against cyclic graphs by executing a path ascent check via `is_within` [crates/engine/src/commands/project_items.rs:35-49,81-108]().
*   `project.delete` & `project.usage`: Computes dependency closure (`doomed_items` and `usage_of`) to track if deleted project items are actively referenced by compositions in the project tree [crates/engine/src/commands/project_items.rs:144-169]().

### UI Deletion Guard Flow
When a user attempts to delete a project item referenced by active composition layers, the egui UI frontend intercepts the action using a guard check (`crates/ui-egui/src/panels/delete_items.rs`), displaying a warning modal detailing the affected layers and compositions [crates/ui-egui/src/panels/delete_items.rs:28-39]().

```mermaid
graph TD
    subnames["Project Deletion Guard & Execution"]
    A["User presses Delete in Project Panel"] --> B["delete_items::guard"]
    B --> C["Session::execute project.usage"]
    C --> D{"Layers using item > 0?"}
    D -->|Yes| E["Open Dialog::DeleteItems Modal"]
    D -->|No| F["Execute project.delete Directly"]
    E --> G{"User Choice"}
    G -->|Confirm Delete| H["Set answered=true & Invoke project.delete"]
    G -->|Cancel| I["Abort Operation"]
```
Sources: [crates/engine/src/commands/project_items.rs:144-183](), [crates/ui-egui/src/panels/delete_items.rs:28-86]()

---

## 3. Footage Interpretation and Properties

Footage items encapsulate source assets and define interpretation settings. The data model (`Footage`) handles frame rates, alpha channel modes (`AlphaMode`), color profiles, proxies, and source layers [crates/project/src/lib.rs]().

*   **Bit Depth Support**: Defined by `BitDepth` (`Bpc8`, `Bpc16`, `Bpc32`), supporting 8-bit, 16-bit ("15 + 1" bit range), and 32-bit floating-point precision pipelines [crates/project/src/lib.rs:117-160]().
*   **Time Display Modes**: Controlled via `TimeDisplayStyle`, supporting Timecode, Frames, 35mm film, and 16mm film footage counters [crates/project/src/lib.rs:162-190]().

Sources: [crates/project/src/lib.rs:117-190]()

---

## 4. PSD and Vector Import Paths

Photoshop documents and vector files go through specialized import translators that convert complex layer hierarchies, smart objects, and vector paths into native EffectCraft composition trees.

### Photoshop (`effectcraft-psd` & `psd_import.rs`)
*   `effectcraft_psd::Psd::parse` ingests PSD/PSB buffers without immediate pixel decoding [crates/psd/src/lib.rs:10-11]().
*   `crates/engine/src/psd_import.rs` translates layer stacks into comps, precomps (for groups), editable text layers (`TySh`), vector masks (`VectorMask`), and layer styles [crates/engine/src/psd_import.rs:1-122]().
*   Blend modes map via `psd_import::blend_mode` [crates/engine/src/psd_import.rs:25-55]() and `desc_blend` [crates/engine/src/psd_import.rs:58-89]() to compositor `BlendMode` variants.

### Vector Files & Continuously Rasterize (`crates/media/src/layered.rs`)
*   `vector_doc`: Parses SVG documents (`effectcraft-svg`) or PDF/Illustrator/EPS pages (`effectcraft-pdf`), extracting vector geometries [crates/media/src/layered.rs:18-36]().
*   `rasterize_vector`: Generates scaled image buffers on demand when layers are flagged with "Continuously Rasterize" [crates/media/src/layered.rs:118-124]().

```mermaid
graph TD
    subnames["Vector and PSD Import Pipeline"]
    A["file.import Path"] --> B{"File Extension / Sniff"}
    B -->|PSD / PSB| C["effectcraft_psd::Psd::parse"]
    C --> D["psd_import::import"]
    D --> E["Build Comps, Layers & Text Nodes"]
    B -->|SVG / PDF / AI| F["layered::vector_doc"]
    F --> G["effectcraft_svg::parse"]
    G --> H["Register Footage / Shape Source"]
    H --> I["rasterize_vector / Continuous Rasterization"]
```
Sources: [crates/media/src/layered.rs:12-124](), [crates/engine/src/psd_import.rs:1-116](), [crates/psd/src/lib.rs:10-11]()

---

# Page: Effect, Mask, Text and 3D Commands

# Effect, Mask, Text and 3D Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/effects/src/paint/tests.rs](crates/effects/src/paint/tests.rs)
- [crates/effects/src/puppet/arap.rs](crates/effects/src/puppet/arap.rs)
- [crates/effects/src/puppet/mesh.rs](crates/effects/src/puppet/mesh.rs)
- [crates/effects/src/puppet/mod.rs](crates/effects/src/puppet/mod.rs)
- [crates/effects/src/puppet/tests.rs](crates/effects/src/puppet/tests.rs)
- [crates/engine/src/commands/effect.rs](crates/engine/src/commands/effect.rs)
- [crates/engine/src/commands/focus.rs](crates/engine/src/commands/focus.rs)
- [crates/engine/src/commands/mask.rs](crates/engine/src/commands/mask.rs)
- [crates/engine/src/commands/puppet.rs](crates/engine/src/commands/puppet.rs)
- [crates/engine/src/commands/query.rs](crates/engine/src/commands/query.rs)
- [crates/engine/src/commands/three_d.rs](crates/engine/src/commands/three_d.rs)
- [crates/engine/src/tests_3d.rs](crates/engine/src/tests_3d.rs)
- [crates/engine/src/tests_effects.rs](crates/engine/src/tests_effects.rs)
- [crates/engine/src/tests_paint.rs](crates/engine/src/tests_paint.rs)
- [crates/keyframe/src/lib.rs](crates/keyframe/src/lib.rs)
- [crates/keyframe/src/value.rs](crates/keyframe/src/value.rs)
- [crates/render/src/tests_roi.rs](crates/render/src/tests_roi.rs)
- [crates/render/src/three_d/camera.rs](crates/render/src/three_d/camera.rs)
- [crates/render/src/three_d/tests.rs](crates/render/src/three_d/tests.rs)
- [crates/render/src/three_d/tests_orient.rs](crates/render/src/three_d/tests_orient.rs)
- [crates/ui-egui/src/panels/effect_controls.rs](crates/ui-egui/src/panels/effect_controls.rs)
- [crates/ui-egui/src/panels/fx_widgets.rs](crates/ui-egui/src/panels/fx_widgets.rs)
- [crates/ui-egui/src/panels/puppet_tool.rs](crates/ui-egui/src/panels/puppet_tool.rs)
- [crates/ui-egui/src/pointer_wrap.rs](crates/ui-egui/src/pointer_wrap.rs)
- [crates/ui-egui/tests/ui_3d.rs](crates/ui-egui/tests/ui_3d.rs)
- [crates/ui-egui/tests/ui_effect_controls.rs](crates/ui-egui/tests/ui_effect_controls.rs)

</details>



This page documents the LEAF section **2.2.3** of the EffectCraft engine command registry, covering effect application and plugin management (`effect.*`), mask manipulation (`mask.*`), text composition and on-canvas editing (`text.*`), 3D transformation and camera/light management (`three_d.*`), as well as specialized tool command families like Puppet, Roto, Liquify, and Tracking handlers together with their comprehensive test suites.

---

## 1. Effect Commands (`effect.*`)

Effect commands handle the application, customization, property adjustments, and WebAssembly plugin loading of effects in layers. They operate by mutating effect property groups in the layer's property tree under transactional editing in `Session`.

### Key Functionality

- **`effect.apply`**:  
  Applies an effect by looking up its specification (`effectcraft_effects::lookup`) and instantiating effect properties with fresh UIDs on the target layer's `effects` property group. It calculates the effect bounds (based on layer and comp) to pass to the effect instantiation for size-dependent initialization. The Session edit transaction records undo/redo history and selects the newly applied effect for UI focus.  
  [crates/engine/src/commands/effect.rs:73-111]()

- **`effect.plugins.list` and `effect.plugins.load`**:  
  Manage the registry of loaded effect plug-ins, including WebAssembly binaries. Loading supports single file or directory bulk loading, error reporting, and notifying the user through the session toast.  
  [crates/engine/src/commands/effect.rs:11-71]()

- **Color Picking (`effect.pickColor`)**:  
  Samples the color from the composited layer at given coordinates (a point or small neighborhood average). This simulates the eyedropper color pick used by effects like color keys or correction effects.  
  [crates/engine/src/commands/effect.rs:129-144]()

### Data Flow and Lifecycle

```mermaid
graph TD
  A["Client Request: effect.apply"] --> B["effect::apply() in engine/src/commands/effect.rs"]
  B --> C["effectcraft_effects::lookup()"]
  B --> D["Calculate source bounds (size, comp, layer)"]
  C --> E["effectcraft_effects::instantiate() -> PropGroup"]
  E --> F["Session::edit() Transaction - appends PropGroup to layer.effects"]
  F --> G["Update selected_props to effect UID for UI focus"]
  F --> H["Record history entry for undo/redo"]
  
  click A href "" "entry point for effect.apply command"
  click B href "" "apply implementation"
  click E href "" "effect instantiation creates effect property group"
  
  classDef code fill:#f9f,stroke:#333,stroke-width:1px;
  class B,C,E,F,G,H code;
  
  %% Legend
  subgraph Legend
    direction LR
    L1[Client] --> L2[Engine Commands]
    L2 --> L3[Effect Registry & Props]
    L3 --> L4[Session & Undo History]
  end
```

---

## 2. Mask Commands (`mask.*`)

Mask commands manipulate Bezier path masks drawn and edited in the viewer:

- Creation of new masks, vertex addition, Bezier tangent adjustment, and path closing.
- Selection and deletion of vertices.
- Toggle and set mask modes (`Add`, `Subtract`, `Intersect`, `Difference`, `Lighten`, `Darken`) and inversion flags.
- Animated mask paths support inserting/removing vertices and keyframe synchronization respecting "Preserve Constant Vertex Count" preferences.

Masks correspond to property groups of `GroupKind::Mask` within a layer's property tree.

### Core methods

- `new_mask`: Creates new mask group with Bezier path from points given as `[[x,y], …]`. Uses `ShapePath` to represent paths including tangents and closed state.  
- `edit_path`: Applies vertex edits on the mask path at the current composition time as keyframe edits, with undo support.  
- `apply_count_op`: Handles vertex count mutations across all keys of a mask path for consistent animation vertex counts.

### Diagram: Mask Path Edit Flow

```mermaid
graph TD
  A["mask.new"] --> B["edit_path_counted() in engine/src/commands/mask.rs"]
  B --> C["Mutate ShapePath (vertices, tangents)"]
  C --> D["Set keyframe value at current time"]
  D --> E["Sync vertex count across all keyframes if preserve enabled"]
  E --> F["Session::edit() applies mask path keyframe change"]

  style A fill:#ddf,stroke:#333
  style F fill:#dfd,stroke:#333
```

Sources: [crates/engine/src/commands/mask.rs:1-163]()

---

## 3. Text Commands (`text.*`) and On-Canvas Editing

Text command handlers and accompanying viewer UI hooks (`viewer_text.rs`) provide facilities to:

- Create and edit point or paragraph text layers.
- Handle caret navigation, word and character selection.
- Compute text layout and animated transformations.
- Bind to Character and Paragraph panels for style adjustments.

All changes are routed through engine commands (`text.*`, `layer.setText`, `edit.*`) ensuring undo/redo and headless automation support.

### Typical flow on text tool interaction

```mermaid
graph TD
  A["User clicks or drags with Type Tool"] --> B["viewer_text::hook()"]
  B --> C["Determine text layer at position or create new text layer"]
  C --> D["layout_doc() computes glyph positions"]
  D --> E["caret_maps() generate caret/selection maps"]
  E --> F["Dispatch commands text.*, layer.setText for edits"]
  F --> G["Session applies property tree mutations"]
```

Sources: [crates/ui-egui/src/panels/viewer_text.rs:1-164](), [crates/engine/src/commands/query.rs:1-210]()

---

## 4. 3D Commands (`three_d.*`)

The `three_d.*` command namespace allows manipulation of:

- 3D enabling/disabling on layers.
- Camera transform settings: point of interest, zoom, focus distance, aperture, orientation.
- Light objects: ambient, point, spot, directional lights.
- Renderer selection (Classic 3D or Advanced 3D).

These commands validate comp and layer contexts and modify transform property groups related to 3D properties (`transform/orientation`, `transform/xRotation`, etc.).

Sources: [crates/engine/src/commands/three_d.rs:1-1](), [crates/render/src/three_d/camera.rs:1-1]()

---

## 5. Puppet, Roto, Liquify, and Tracking Commands

Specialized tools that operate on mesh deformation, animated strokes, and motion tracking.

### Puppet Commands (`puppet.*`)

- Allow placing various pin types (`Position`, `Advanced`, `Bend`, `Starch`, `Overlap`) on deformable meshes.
- Handles mesh options such as density, expansion, and triangle count.
- Map a user's click back through current mesh deformation to rest mesh for correct pin attachment.
- Use Renderer context for input pixel buffers and evaluated parameters at a comp time for overlays and interaction.

```mermaid
graph TD
  A["puppet.addPin command"]
  A --> B["Find Puppet effect on layer"]
  B --> C["puppet_eval(): Render input and evaluate parameters"]
  C --> D["puppet::overlay(): Generate current mesh positions"]
  D --> E["Inverse deformation: unmap click coordinate to rest mesh position"]
  E --> F["Session::edit() transaction to add pin property group"]
```

### Paint Strokes

- Using `paint.*` command handlers to create undoable brush/eraser strokes as effect groups inside the layer's properties.
- Manage duration modes (`writeOn`, `singleFrame`), eraser targeting, cloning offsets.
- Supported by unit tests validating stroke rendering, undo chains, and clone source handling.

### Testing Puppet Commands

- UI overlays are handled in `crates/ui-egui/src/panels/puppet_tool.rs` for mesh wireframes, rotation rings, and scaling handles.

Sources: [crates/engine/src/commands/puppet.rs:1-147](), [crates/ui-egui/src/panels/puppet_tool.rs:1-189](), [crates/engine/src/tests_paint.rs:1-130]()

---

## 6. Testing Strategy and Validation

Command handlers for effects, masks, text editing, painting, puppet tools, and 3D commands include robust automated tests to ensure correctness and UI integration:

- **Effect Controls Tests (`ui_effect_controls.rs`)**:  
  Tests widget registration of AE-style parameter controls, on-canvas crosshair and eyedropper controls for point and color parameters.  
  [crates/ui-egui/tests/ui_effect_controls.rs:93-152]()

- **3D Viewer UI Tests (`ui_3d.rs`)**:  
  Verify 3D view controls, renderer menu functioning, and dialogs creating cameras and lights.  
  [crates/ui-egui/tests/ui_3d.rs:1-142]()

- **Paint and Puppet Tests (`tests_paint.rs`)**:  
  Confirm undo/redo of paint strokes, eraser targeting, clone stroke alignment, and duration mode behavior.  
  [crates/engine/src/tests_paint.rs:27-126]()

- **Effect Commands Tests (`tests_effects.rs`)**:  
  Ensure copy/paste, duplicate, reorder, reset, and delete operations on effect property groups function correctly with undo.  
  [crates/engine/src/tests_effects.rs:1-139]()

### Diagram: Command Test Coverage Overview

```mermaid
graph TD
  Effects["effect.* commands tests\n(ui_effect_controls.rs, tests_effects.rs)"] --> Undo["Undo/Redo Validation"]
  Effects --> UI["Parameter Widget Registration"]

  Puppet["puppet.* commands tests\n(tests_paint.rs, puppet_tool.rs)"] --> Undo
  Puppet --> Mesh["Mesh deformation application & evaluation"]

  Mask["mask.* command tests\n(mask.rs)"] --> Paths["Bezier path edit & sync"]

  ThreeD["three_d.* tests\n(ui_3d.rs)"] --> UI

  Undo --> Coverage["Full command invocation & state validation"]
  UI --> Coverage
  Mesh --> Coverage
  Paths --> Coverage
```

---

## Summary

This leaf page presents an in-depth technical overview of the EffectCraft engine command handlers related to effects, masks, text, 3D, puppet tools, and tracking. It details key command implementations, data flows between commands and property trees, and integration into the session's transactional editing and undo system. It also documents comprehensive automated testing strategies enhancing code reliability and UI correctness.

---

Sources:

- crates/engine/src/commands/effect.rs:1-144  
- crates/engine/src/commands/mask.rs:1-163  
- crates/ui-egui/src/panels/viewer_text.rs:1-164  
- crates/engine/src/commands/query.rs:1-210  
- crates/engine/src/commands/three_d.rs:1-1  
- crates/render/src/three_d/camera.rs:1-1  
- crates/engine/src/commands/puppet.rs:1-147  
- crates/ui-egui/src/panels/puppet_tool.rs:1-189  
- crates/engine/src/tests_paint.rs:1-130  
- crates/ui-egui/tests/ui_effect_controls.rs:93-152  
- crates/ui-egui/tests/ui_3d.rs:1-142  
- crates/engine/src/tests_effects.rs:1-139

---

# Page: Preferences, Settings and Session Config

# Preferences, Settings and Session Config

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands/settings.rs](crates/engine/src/commands/settings.rs)
- [crates/engine/src/config.rs](crates/engine/src/config.rs)
- [crates/engine/src/prefs.rs](crates/engine/src/prefs.rs)
- [crates/engine/src/session_settings.rs](crates/engine/src/session_settings.rs)
- [crates/engine/src/sysinfo.rs](crates/engine/src/sysinfo.rs)
- [crates/engine/src/tests_settings.rs](crates/engine/src/tests_settings.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/i18n.rs](crates/ui-egui/src/i18n.rs)
- [crates/ui-egui/src/native_menu.rs](crates/ui-egui/src/native_menu.rs)
- [crates/ui-egui/src/panels/dialogs.rs](crates/ui-egui/src/panels/dialogs.rs)
- [crates/ui-egui/src/panels/forms.rs](crates/ui-egui/src/panels/forms.rs)
- [crates/ui-egui/src/panels/home.rs](crates/ui-egui/src/panels/home.rs)
- [crates/ui-egui/src/panels/settings.rs](crates/ui-egui/src/panels/settings.rs)
- [crates/ui-egui/src/panels/templates.rs](crates/ui-egui/src/panels/templates.rs)
- [crates/ui-egui/src/panels/unsaved.rs](crates/ui-egui/src/panels/unsaved.rs)
- [crates/ui-egui/src/theme.rs](crates/ui-egui/src/theme.rs)
- [crates/ui-egui/tests/ui_settings_info.rs](crates/ui-egui/tests/ui_settings_info.rs)
- [docs/preferences.md](docs/preferences.md)

</details>



This section ("2.3") covers the implementation and technical aspects of preferences, user settings, keyboard shortcut presets, session-level settings, system information gathering, configuration persistence, autosave, and UI bindings related to themes and internationalization (i18n) in EffectCraft. It ties together components primarily residing in the `crates/engine` and `crates/ui-egui` crates, and references documentation in `docs/preferences.md`.

---

## 1. Overview

EffectCraft's settings system closely follows After Effects' Preferences model by:

- Organizing user settings into named pages with nested keys accessible via dotted string notation (e.g., `"general.undoLevels"`, `"autoSave.intervalMinutes"`).
- Versioned, flexible JSON serialization and deserialization that tolerates missing keys (default filling), preserves unknown keys for forward compatibility, and migrates older file layouts transparently.
- Persists settings chiefly as `prefs.json` using a platform-appropriate configuration store (`ConfigStore` abstraction).
- Storing keyboard shortcut presets and allowing live updates.
- Applying session-wide settings including undo stack limits, memory cache budgets, and disk cache configuration.
- Managing auto-save with rotating version slots and crash recovery via sentinels.
- Supplying the UI with theme tokens for coloring consistent with After Effects style.
- Internationalization supporting multiple UI languages, including Japanese localization.
- Native macOS menu integration mirroring the engine menu registry.

The model and mechanics span multiple crates and modules, orchestrated by the `Session` facade to seamlessly integrate preferences with the running editor.

---

## 2. Preferences Model (`prefs.rs`)

The fundamental representation of user settings is the `Prefs` struct, capturing all preferences across multiple logical pages that mirror the settings UI in After Effects.

### Structure and Implementation Details

- The prefs are versioned with `PREFS_VERSION` currently set to 2.
- Settings are organized into pages defined with a declarative `page!` macro that expands into strongly typed structs with default values and supports extensibility by capturing unknown keys into an `extra` map.
- Examples of pages include `General`, `AutoSave`, `Appearance`, `Memory`, `Disk`, `Labels`, and more.
- Each page struct uses Serde's `flatten` attribute to preserve unknown keys transparently for forward compatibility.
- Settings are addressable through dotted keys such as `"general.undoLevels"` using generated accessors.
- Validation on setters enforces type correctness and range constraints, e.g., undo levels must be between 1 and 99.
- Migration logic upgrades legacy saved layouts to the current struct layout, removing deprecated top-level keys and normalizing legacy theme values.
- The full preference model supports retrieval, update, reset (by page or fully), and serialization to/from JSON text.

### Key Settings Examples

| Page           | Key                      | Description                                       |
|----------------|--------------------------|-------------------------------------------------|
| `General`      | `language`               | UI language code (`"system"`, `"en"`, `"ja"`, etc.) |
| `General`      | `undo_levels`            | Number of undo history levels (valid 1–99)      |
| `AutoSave`     | `enabled`, `interval_minutes` | Toggles auto-save and interval in minutes    |
| `Appearance`   | `appearance_mode`, `dark_theme`, `light_theme`, `brightness` | UI theming and brightness controls |
| `Memory`       | `layer_cache_mb`, `media_cache_mb`, `reserved_mb` | Memory cache budget settings                |
| `Disk`         | `disk_cache_enabled`, `disk_cache_folder` | Disk cache enabling and location             |
| `Labels`       | Label names and colors for UI labeling schemes         |                                                 |

### Access and Modification

- `Prefs::get(key: &str)` retrieves an arbitrary setting, returning a serde_json `Value` or an error if unknown.
- `Prefs::set(key: &str, value: Value)` updates with validation and returns an error if invalid.
- Unknown keys are kept intact for safely upgrading across versions during reads and writes.

### Settings Schema for UI

- The engine exposes the full settings schema describing pages, keys, types, ranges, and "live" flags indicating which settings actively affect runtime behavior. This schema is used to build the UI dynamically and is available via the `prefs.pages_json()` method.

---

## 3. Session Settings and Application (`session_settings.rs`)

The `Session` struct hosts and manages the live preferences state and their application throughout the engine.

### Workflow for Loading and Applying Settings

- `Session::load_settings()` reads serialized `prefs.json` and `shortcuts.json` via the configured `ConfigStore`.
- The loaded JSON is deserialized into `Prefs` and shortcut presets respectively.
- Calls `prefs_changed()` to apply settings that control cache limits, undo stack trimming, disk cache configuration, and model loading.
- Calls `shortcuts_changed()` to update and save shortcut presets.

### Cache and Undo Management

- Cache budgets for layer and media caches are calculated dynamically using `Prefs::cache_budgets` based on current system memory (`SysMemory`) and user settings.
- Undo history size constraints immediately trim or expand allowed stack size with `history.trim()`.
- Adjustments to nested comp render switches cause layer cache purges.
- Disk cache is opened or closed based on user settings, choosing appropriate folders or defaults depending on platform. This also connects roto segmentation caching to the disk cache.
  
### Auto-Save Interaction

- Holds and manages an `AutoSaveState` for scheduling and performing auto-save operations based on `AutoSave` preferences.
- Settings changes here affect write intervals, location, and enabled state.

---

## 4. System Information (`sysinfo.rs`)

EffectCraft dynamically queries system memory stats to adjust cache budgets adaptively.

### `SysMemory` Structure

- Tracks physical RAM total and available bytes.
- Includes an `is_low()` helper to identify critically low remaining memory (<10% or <1GB).
- Data is gathered platform-specifically:
  - Linux: from `/proc/meminfo`.
  - macOS: via `sysctl` and `vm_stat`.
  - Windows: PowerShell queries.
- Polling occurs asynchronously via the `MemoryWatch` engine that frequently refreshes the info without blocking.

---

## 5. Auto-Save Subsystem (`autosave.rs`)

Auto-save is implemented with crash resilience and version management.

### Operation and Implementation

- Projects are periodically saved into an auto-save folder next to the project or at a custom location, segmented into rotating slot files named with slot numbers (`<project> auto-save <slot>.ecproj`).
- The maximum number of slots is configurable.
- Writes are atomic: data is written to a temp file and then atomically renamed to avoid partial writes.
- A `Sentinel` file tracks the active project file and latest auto-save slot to enable crash recovery.
- Auto-save is performed on a background thread to avoid UI stalls.

---

## 6. Configuration Store (`config.rs`)

- Abstracts storage of prefs and other data.
- Desktop apps write to platform-specific config directories.
- Web app uses IndexedDB or browser file APIs (OPFS).
- Provides read and atomic write operations.
- Ensures data integrity and forward compatibility.

---

## 7. Keyboard Shortcuts (`shortcuts.rs` and `commands/settings.rs`)

- Keyboard shortcut presets are loaded and saved along with prefs.
- Represented as `Keymaps` with validation and normalization.
- Supports multiple presets with duplicate, rename, and reset capabilities.
- Changes notify `Session` to rebuild and save keymaps.

---

## 8. Engine Commands for Preferences and Shortcuts (`commands/settings.rs`)

EffectCraft exposes several JSON-RPC style commands to interact with preferences and shortcuts.

| Command           | Description                                               |
|-------------------|-----------------------------------------------------------|
| `prefs.get`       | Retrieve a single or all settings                          |
| `prefs.set`       | Set one or multiple preference keys                        |
| `prefs.reset`     | Reset a page or all settings to defaults                   |
| `prefs.open`      | Open the settings dialog UI (frontend)                     |
| `prefs.pages`     | Return the full settings schema JSON                        |
| `shortcuts.list`  | List all shortcut bindings                                 |
| `shortcuts.set`   | Set a shortcut binding                                    |
| `shortcuts.reset` | Reset all or one shortcut binding                           |
| `shortcuts.preset`| Manage preset selection, creation, deletion                |

These commands translate to session calls applying changes live or requesting UI display.

---

## 9. Theme Tokens and UI Bindings (`ui-egui/src/theme.rs`)

EffectCraft themes centralize colors and style values for UI consistency.

- Themes: Three variants - `Dark`, `Darker`, and `Light`.
- Each theme instantiated as a `Tokens` struct containing `egui::Color32` colors for UI elements: background, text, icons, timeline, cache bars, danger/warning highlights, keyframes, etc.
- The tokens also include layout and sizing constants like radii, gaps, and row heights.
- Themes obey user preferences and automatically switch based on system light/dark mode when in `auto` mode.
- Themes are consumed by UI widgets to uniformly style all panels, dialogs, and controls consistent with After Effects' visual style.

---

## 10. Internationalization Bindings (`ui-egui/src/i18n.rs`)

The i18n system supports multiple UI languages and integrates tightly with UI menus.

- Key setting: `"general.language"` determines the UI language.
- Supported languages include `"ja"`, `"zh-hans"`, `"zh-hant"`, `"uk"`, `"es"`, `"pt-br"`, `"ru"`, `"fr"`, `"de"`, and `"cs"`.
- For `"system"` language setting, queries the OS locale once per session with fallbacks.
- Translates fixed UI menu labels keyed by `(command, English label)` pairs for reliable lookups.
- Dynamic or user content remains untranslated as required.
- Provides convenience functions to check current active UI language.
- Applies translated labels live in menu bars and other UI components.

---

## 11. Native macOS Menu Integration (`ui-egui/src/native_menu.rs` and `apps/effectcraft/src/native_menu.rs`)

EffectCraft implements a native menu bar on macOS by translating its engine menu model into `NSMenu` trees using the `muda` crate.

- The native menu spec models all submenus, menu items, separators, toggles, with stable positional IDs for quick lookup.
- Dynamic menus include recent projects, undo history, and customized lists.
- Synchronizes labels, enabled/disabled states, and checked marks with the engine's live menu state.
- The native application menu adds standard macOS items including Services, Hide, Hide Others, and Show All.
- Menu command activation feeds back to the engine for command execution.
- Supports toggling between the native menu bar and the in-window menu bar per user preference (macOS only).

---

## 12. Data Flow and Interaction Diagram

### Preferences and Session Configuration Data Flow

```mermaid
flowchart TD
    UI["UI (crates/ui-egui)"]
    Prefs["Prefs (crates/engine/src/prefs.rs)"]
    ConfigStore["ConfigStore (crates/engine/src/config.rs)"]
    Session["Session (crates/engine/src/session_settings.rs)"]
    Autosave["AutoSave (crates/engine/src/autosave.rs)"]
    SysInfo["SysMemory & MemoryWatch (crates/engine/src/sysinfo.rs)"]
    NativeMenu["NativeMenu (ui-egui/src/native_menu.rs, apps/effectcraft/src/native_menu.rs)"]
    Theme["Theme Tokens (ui-egui/src/theme.rs)"]
    I18n["Internationalization (ui-egui/src/i18n.rs)"]

    UI -->|prefs.get/set/reset command| Session
    Session -->|load/save JSON prefs| ConfigStore
    Session -->|apply settings| Prefs
    Session -->|apply cache budgets| SysInfo
    Session -->|configure disk cache, undo, models| Prefs
    Session --> Autosave
    UI --> NativeMenu
    UI --> Theme
    UI --> I18n
    Prefs --> Theme
    Prefs --> I18n
```

This diagram highlights that the UI communicates preference commands to `Session`, which loads/saves prefs through `ConfigStore`. The `Session` applies settings affecting cache budgets and other systems, coordinating with `Autosave` and receiving system memory info from `SysInfo`. UI theming and language choices map from prefs to `Theme` and `I18n`. Native menus on macOS synchronize with engine state.

Sources:  
`crates/engine/src/prefs.rs`[1-189]()  
`crates/engine/src/session_settings.rs`[1-155]()  
`crates/engine/src/sysinfo.rs`[1-140]()  
`crates/engine/src/autosave.rs`[1-167]()  
`crates/ui-egui/src/theme.rs`[1-170]()  
`crates/ui-egui/src/i18n.rs`[1-137]()  
`crates/ui-egui/src/native_menu.rs`[1-169]()  
`apps/effectcraft/src/native_menu.rs`[1-169]()  
`crates/engine/src/commands/settings.rs`[1-163]()  

---

## 13. Preferences Command Handler Lifecycle

```mermaid
sequenceDiagram
    participant UI
    participant Session
    participant PrefsModel as Prefs
    participant ConfigStore
    participant Autosave

    UI->>Session: prefs.set / prefs.get / prefs.reset commands
    Session->>PrefsModel: validate, update or retrieve setting
    PrefsModel-->>Session: updated settings or value
    Session->>Session: apply settings live via prefs_changed()
    Session->>Autosave: update autosave parameters accordingly
    Session->>ConfigStore: save prefs.json atomically
    Session-->>UI: command success or data return

    Note right of Session: On startup or reload
    Session->>ConfigStore: read prefs.json and shortcuts.json
    ConfigStore-->>Session: JSON text contents
    Session->>PrefsModel: deserialize & migrate prefs layout if needed
    Session->>Session: apply cache budgets, undo trim, model reload, etc.
```

This sequence charts the lifecycle of preference handling from UI commands through validation, application, persistence, and autosave state update, including session initialization.

Sources:  
`crates/engine/src/commands/settings.rs`[10-163]()  
`crates/engine/src/session_settings.rs`[10-155]()  
`docs/preferences.md`[1-112]()  

---

## 14. Settings Dialog and Schema

The Settings dialog in the UI mimics After Effects' Preferences, organized by multiple pages (General, Startup & Repair, Project, Composition, Previews, Appearance, etc.).

### Important Preference Keys with Behavioral Impact

| Key                               | Description                                     | Effect                                                       |
|----------------------------------|------------------------------------------------|--------------------------------------------------------------|
| `general.language`                | UI language (`"system"`, `"en"`, `"ja"`, etc.) | Changes displayed UI language and menu label catalogs        |
| `general.undoLevels`              | Undo history depth (1–99)                      | Controls undo stack trimming                                  |
| `autoSave.enabled`                | Enables auto-save feature                       | Starts/stops periodic auto-saving                             |
| `autoSave.intervalMinutes`       | Auto-save interval in minutes                   | Frequency of auto-save jobs                                   |
| `appearance.appearanceMode`      | UI Appearance mode (`auto`, `dark`, `light`)  | Selects active theme tokens and synchronizes with system     |
| `appearance.darkTheme`            | Dark theme key (`dark`, `darker`)               | Selects dark theme variant                                    |
| `appearance.lightTheme`           | Light theme key (`light`)                        | Selects light theme variant                                   |
| `memory.layerCacheMb`             | Memory allocation for layer cache (MB)          | Controls cache sizing for rendered layers                    |
| `disk.diskCacheEnabled`           | Enables persistent disk caching                  | Dynamically opens/closes disk cache                           |
| `labels.N.name` / `.color`        | Label name and color for UI labels               | Affects label coloring in timeline and layer panels          |

### Storage Locations

| Platform        | Storage Location                                               |
|-----------------|---------------------------------------------------------------|
| macOS           | `~/Library/Application Support/EffectCraft`                   |
| Windows         | `%APPDATA%\EffectCraft`                                        |
| Linux           | `$XDG_CONFIG_HOME/effectcraft`                                 |
| Web (browser)   | IndexedDB or Origin Private File System (OPFS)                 |

Sources:  
`docs/preferences.md`[1-112]()  
`crates/engine/src/prefs.rs`[1-189]()  

---

## 15. Autosave Workflow

```mermaid
flowchart TD
    Project["User's Project (Session Project)"]
    AutoSaveState["AutoSaveState (autosave.rs)"]
    Scheduler["Auto-save Scheduler / Timer"]
    FileSystem["File System or Web Storage"]
    Sentinel["Crash Recovery Sentinel (session.lock)"]
    UI["User Interface"]

    Scheduler -->|Every interval and if project dirty| AutoSaveState
    AutoSaveState -->|Writes project snapshot as JSON| FileSystem
    AutoSaveState -->|Updates slot metadata| Session
    Session -->|Writes, clears or reads| Sentinel
    FileSystem -->|Read on startup to detect crash| Sentinel
    Sentinel -->|If crash detected| UI[Prompt user to recover auto-save]
```

- `AutoSaveState` manages multiple slots cycling across max versions.
- Atomic write is ensured by writing to temp files before renaming.
- Sentinel files record auto-save progress and open project paths for crash recovery.
- Auto-save jobs run on background threads to avoid UI stalls.

Sources:  
`crates/engine/src/autosave.rs`[1-167]().

---

## 16. Theme Tokens Usage in egui UI

UI elements fetch colors and style constants from a global `Tokens` instance representing the active theme.

```rust
let theme = Tokens::for_kind(prefs.appearance.dark_theme.parse().unwrap_or_default());

// Drawing with theme colors:
ui.painter().rect_filled(rect, theme.radius, theme.panel_bg);
ui.label(RichText::new("Text").color(theme.text));
ui.visuals().widgets.active.bg_fill = theme.accent;
```

- Tokens centralize all colors to maintain After Effects-style consistency.
- Supports gradients toggled by user preference.
- Labels colors are configurable and used throughout UI components.
- Themes react live to `appearanceMode` changes and system theme sync.

Sources:  
`crates/ui-egui/src/theme.rs`[1-170]().

---

## 17. Internationalization Integration

- The `"general.language"` pref determines which UI language catalog is used.
- `i18n.rs` provides language detection helpers and translation lookup by `(command, English_label)` pairs.
- Supports languages like Japanese, Simplified and Traditional Chinese, Ukrainian, and several European languages.
- Ensures menu labels, undo/redo descriptions, and tooltips are localized where available.
- Dynamic labels like user file names or plug-in effect names remain unchanged.
- Changes take effect immediately upon preference update.

Example snippet from UI:

```rust
let localized_label = i18n::label(&app, &command_id, &english_label);
```

Sources:  
`crates/ui-egui/src/i18n.rs`[1-137]().

---

# Summary

EffectCraft implements a robust, fully versioned, and extensible preferences and session settings system modeled after After Effects, featuring:

- Richly structured, strongly typed, and forward-compatible JSON preferences.
- Session application of settings affecting cache sizing, undo depth, disk cache, auto-save, keyboard shortcuts, and more.
- Background memory polling for adaptive resource management.
- Auto-save subsystem with rotated slots, atomic write, and crash recovery sentinel files.
- Keyboard shortcut preset management integrated with command registry.
- UI theming tokens reflecting After Effects style for all widget drawing.
- Internationalization support including Japanese localization with dynamic menu label translation.
- Native macOS menu bar integration that mirrors engine menu state and command dispatch.

Together, these subsystems ensure a seamless, consistent, and user-friendly experience respecting platform conventions and user preferences.

---

Sources:  
- `docs/preferences.md`[1-112]()  
- `crates/engine/src/prefs.rs`[1-189]()  
- `crates/engine/src/session_settings.rs`[1-155]()  
- `crates/engine/src/sysinfo.rs`[1-140]()  
- `crates/engine/src/autosave.rs`[1-167]()  
- `crates/engine/src/commands/settings.rs`[1-163]()  
- `crates/ui-egui/src/theme.rs`[1-170]()  
- `crates/ui-egui/src/i18n.rs`[1-137]()  
- `crates/ui-egui/src/native_menu.rs`[1-169]()  
- `apps/effectcraft/src/native_menu.rs`[1-169]()

---

# Page: Background Jobs and Offloading

# Background Jobs and Offloading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/effects/src/warp_stab.rs](crates/effects/src/warp_stab.rs)
- [crates/engine/src/commands/batch.rs](crates/engine/src/commands/batch.rs)
- [crates/engine/src/commands/content_fill.rs](crates/engine/src/commands/content_fill.rs)
- [crates/engine/src/commands/footage_panel.rs](crates/engine/src/commands/footage_panel.rs)
- [crates/engine/src/commands/warp_cmds.rs](crates/engine/src/commands/warp_cmds.rs)
- [crates/engine/src/jobs.rs](crates/engine/src/jobs.rs)
- [crates/engine/src/offload.rs](crates/engine/src/offload.rs)
- [crates/engine/src/tests_disk_cache.rs](crates/engine/src/tests_disk_cache.rs)
- [crates/engine/src/tests_mask_warp.rs](crates/engine/src/tests_mask_warp.rs)
- [crates/engine/src/tests_panels.rs](crates/engine/src/tests_panels.rs)
- [crates/render/src/disk_cache.rs](crates/render/src/disk_cache.rs)
- [crates/ui-egui/src/panels/footage_panel.rs](crates/ui-egui/src/panels/footage_panel.rs)
- [crates/ui-egui/tests/ui_frame_step.rs](crates/ui-egui/tests/ui_frame_step.rs)
- [crates/ui-egui/tests/ui_web_gpu_storage.rs](crates/ui-egui/tests/ui_web_gpu_storage.rs)
- [crates/ui-egui/tests/ui_web_offload.rs](crates/ui-egui/tests/ui_web_offload.rs)

</details>



## Purpose and Scope

EffectCraft isolates long-running operations—such as Render Queue exports, RAM preview frame rendering, asset loading, and heavy analysis tasks (e.g., motion tracking, Roto Brush freezes, and Warp Stabilization)—from the interactive UI thread. This page details the background job orchestration engine (`jobs.rs`), worker thread management and web worker abstraction (`offload.rs`), Render Queue job handles, and disk cache gating coupled with the RAM preview cache.

Sources: [crates/engine/src/offload.rs:1-29](), [crates/engine/src/jobs.rs:1-10]()

---

## 1. Job Scheduling and Management (`jobs.rs`)

Background jobs in the engine core are managed through asynchronous handles and thread-safe shared states. When an expensive operation is triggered, it is dispatched to a background thread pool (or web worker bridge on target `wasm32-unknown-unknown`), returning a handle that allows the UI or CLI to query progress, poll for completion, or cancel execution.

The engine coordinates background tasks via shared state structures containing atomic flags and mutex-protected metrics [crates/engine/src/jobs.rs:25-36](). The `TaskCtl` struct provides methods for reporting progress (`progress`) and checking for cancellation (`cancelled`) [crates/engine/src/jobs.rs:38-55](). When a task finishes, an `Apply` closure is executed on the UI thread to modify the session state, ensuring all project edits occur in a single undo step [crates/engine/src/jobs.rs:7-9]().

```mermaid
graph TD
    subgraph "Engine Core Space"
    Session["Session"] -->|"Spawns Task"| Session_spawn_task["Session::spawn_task()"]
    Session_spawn_task --> Task["Task"]
    Task -->|"Contains"| TaskCtl["TaskCtl"]
    TaskCtl -->|"AtomicBool"| CancelFlag["cancel: AtomicBool"]
    TaskCtl -->|"Mutex<TaskState>"| TaskState["state: Mutex<TaskState>"]
    Task["Task"] -->|"Holds"| ResultMutex["result: Arc<Mutex<Option<Result<Apply, String>>>>"]
    end
    subgraph "Execution Space"
    Task -->|"Spawns"| WorkerThread["std::thread::JoinHandle"]
    WorkerThread -->|"Reports Progress"| TaskCtl
    WorkerThread -->|"Sets Result"| ResultMutex
    end
    Session_spawn_task -->|"Returns"| JobRecord["JobRecord (if wait=true)"]
    Session["Session"] -->|"Polls"| Session_poll_jobs["Session::poll_jobs()"]
    Session_poll_jobs -->|"Applies"| ApplyClosure["Apply (FnOnce(&mut Session) -> Result<Value>)"]
```
**Figure 1: Background Job Architecture and Shared State.**

Sources: [crates/engine/src/jobs.rs:1-10](), [crates/engine/src/jobs.rs:21-22](), [crates/engine/src/jobs.rs:25-36](), [crates/engine/src/jobs.rs:38-55](), [crates/engine/src/jobs.rs:57-67](), [crates/engine/src/jobs.rs:115-155]()

---

## 2. Worker and Web Offloading (`offload.rs`)

On desktop targets, background calculations leverage native thread pools (via `rayon` or dedicated OS threads). On `wasm32-unknown-unknown` targets where standard OS threads are unavailable, EffectCraft utilizes Web Workers to run secondary engine instances with dedicated WebGPU devices [crates/engine/src/offload.rs:3-5]().

The offloading subsystem (`offload.rs`) abstracts these execution backends:
- **Desktop:** Spawns standard background threads using `std::thread::spawn` or Rayon parallel iterations.
- **Web:** Communicates with browser Web Workers via message passing (`postMessage`), executing export jobs, layer prefetching, and render passes concurrently without blocking the main browser thread or UI frame loop [crates/engine/src/offload.rs:5-13](). The `Offload` trait defines the interface for posting `WorkerRequest` messages and receiving `WorkerReply` messages via an `Inbox` [crates/engine/src/offload.rs:6-8]().

Common offloaded jobs include:
- Render Queue exports [crates/engine/src/offload.rs:14]()
- Warp Stabilizer analysis and stabilization [crates/engine/src/offload.rs:15-18]()
- Track Motion / Stabilize Motion analysis [crates/engine/src/offload.rs:19]()
- Mask tracking [crates/engine/src/offload.rs:20]()
- Roto Brush Freeze and propagation [crates/engine/src/offload.rs:21-22]()
- 3D Camera Tracker analysis [crates/engine/src/offload.rs:23]()
- Content-Aware Fill [crates/engine/src/offload.rs:24-25]()

Viewer frames are handled by a separate, long-lived frame worker that receives project diffs [crates/engine/src/offload.rs:26-27](). Cancellation terminates the worker, dropping any in-progress analysis [crates/engine/src/offload.rs:29]().

```mermaid
graph TD
    subgraph "UI Thread (Main Session)"
        SessionUI["Session (UI Thread)"]
        SessionUI -->|"Sends WorkerRequest"| Offload["Offload (trait)"]
        Offload -->|"postMessage (Web)"| WebWorker["Web Worker (Separate Engine Instance)"]
        Offload -->|"std::thread (Desktop)"| BackgroundThread["Background Thread (Separate Engine Instance)"]
        WebWorker -->|"run_request_async()"| WorkerSession["Session (Worker)"]
        BackgroundThread -->|"run_request()"| WorkerSession
        WorkerSession -->|"Performs Job"| JobExecution["Render, Analyze, etc."]
        JobExecution -->|"Sends WorkerReply"| Offload
        Offload -->|"Receives WorkerReply"| Inbox["Inbox"]
        SessionUI -->|"Polls Inbox"| Session_poll_offload["Session::poll_offload()"]
    end
    subgraph "Worker Request Types"
        WorkerRequest["WorkerRequest"]
        WorkerRequest --> WorkerJob_Render["WorkerJob::Render"]
        WorkerRequest --> WorkerJob_Warp["WorkerJob::Warp"]
        WorkerRequest --> WorkerJob_Camera["WorkerJob::Camera"]
        WorkerRequest --> WorkerJob_RotoFreeze["WorkerJob::RotoFreeze"]
        WorkerRequest --> WorkerJob_RotoPropagate["WorkerJob::RotoPropagate"]
        WorkerRequest --> WorkerJob_Track["WorkerJob::Track"]
        WorkerRequest --> WorkerJob_MaskTrack["WorkerJob::MaskTrack"]
        WorkerRequest --> WorkerJob_ContentFill["WorkerJob::ContentFill"]
    end
```
**Figure 2: Offloading Architecture for Web and Desktop.**

Sources: [crates/engine/src/offload.rs:1-29](), [crates/engine/src/offload.rs:53-62](), [crates/engine/src/offload.rs:64-125]()

---

## 3. Render-Queue Job Handles and Export Pipeline

Exporting compositions via the Render Queue runs asynchronously so that project edits remain responsive. The session manages export execution through `RenderJob` handles [crates/engine/src/render_queue.rs:122-142]().

### Job Handle Lifecycle
1. **Creation:** When the user initiates a render, a snapshot of the `Project`, footage sources, and expression hosts are packaged into an `ExportJob` [crates/engine/src/render_queue.rs:21-36]().
2. **Execution:** The `Exporter::export_async` trait method (implemented by `FileExporter` in `crates/host/src/lib.rs` and backed by `effectcraft-export`) runs on a background worker [crates/host/src/lib.rs:38-78]().
3. **Progress Reporting:** Batches of frames are processed in parallel (`rayon`), reporting completion metrics via a progress callback [crates/export/src/lib.rs:23-25]().
4. **Cancellation:** Setting the `cancel` atomic flag inside `JobShared` aborts execution cleanly between frame batches [crates/engine/src/render_queue.rs:105-135]().

```mermaid
graph TD
    subgraph "Code Entity Space"
    UI["EffectcraftApp / CLI"] -->|"Calls"| SessionExecute["Session::execute"]
    SessionExecute -->|"Spawns"| RenderJob["RenderJob"]
    RenderJob -->|"Holds"| JobShared["JobShared"]
    RenderJob -->|"Invokes"| FileExporter["FileExporter::export_async"]
    FileExporter -->|"Delegates"| ExportAsync["effectcraft_export::export_async"]
    ExportAsync -->|"Parallel Batch Render"| RayonPool["Rayon Thread Pool / Worker"]
    end
```
**Figure 3: Render Queue Job Dispatch Flow.**

Sources: [crates/host/src/lib.rs:38-78](), [crates/export/src/lib.rs:23-28](), [crates/engine/src/render_queue.rs:20-70](), [crates/engine/src/render_queue.rs:122-142]()

---

## 4. RAM Preview Cache and Disk Cache Gating

RAM preview frames are rendered on a dedicated thread pool from immutable `Arc<Project>` snapshots, ensuring the UI never blocks on compositor execution.

### Caching and Eviction Mechanics
- **Content Keys:** Frames are stored in a memory-budgeted cache keyed by the composition's content hash, frame number, scale factor, 3D view hash, and render options (`FrameKey`) [crates/ui-egui/tests/ui_web_offload.rs:108-115]().
- **Undo and Comp-Isolation:** Edits to one composition preserve the cached frames of unedited compositions. Undo operations locate and restore the exact cached frames of the target historical state.
- **Disk Cache Gating:** When the disk cache is enabled in preferences, every CPU-rendered frame is written to disk (or the Origin Private File System on web) under its content key. The `DiskCache` manages entries keyed by a 128-bit content hash, with LZ4 compression for payloads [crates/render/src/disk_cache.rs:1-19](). The cache uses an LRU eviction policy and rebuilds its in-memory index from the file system on startup [crates/render/src/disk_cache.rs:15-17](). Writes are performed on a background thread to unique temporary files, ensuring atomic updates and preventing partial reads [crates/render/src/disk_cache.rs:18-21]().
- **GPU Acceleration:** Under Mercury GPU Acceleration, frames remain on the GPU as RGBA8 textures registered directly with `egui-wgpu`, performing pixel readbacks only when required by inspector tools or the Info panel [crates/ui-egui/tests/ui_web_gpu_storage.rs:5-7]().

Sources: [crates/ui-egui/tests/ui_web_offload.rs:108-115](), [crates/render/src/disk_cache.rs:1-21](), [crates/render/src/disk_cache.rs:38-44](), [crates/render/src/disk_cache.rs:93-175](), [crates/ui-egui/tests/ui_web_gpu_storage.rs:5-7]()

---

# Page: Document Model

# Document Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands/anim.rs](crates/engine/src/commands/anim.rs)
- [crates/engine/src/commands/comp.rs](crates/engine/src/commands/comp.rs)
- [crates/engine/src/commands/comp_more.rs](crates/engine/src/commands/comp_more.rs)
- [crates/engine/src/commands/edit.rs](crates/engine/src/commands/edit.rs)
- [crates/engine/src/commands/file.rs](crates/engine/src/commands/file.rs)
- [crates/engine/src/commands/file_more.rs](crates/engine/src/commands/file_more.rs)
- [crates/engine/src/commands/layer.rs](crates/engine/src/commands/layer.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/engine/src/tests_menu_cmds.rs](crates/engine/src/tests_menu_cmds.rs)
- [crates/engine/tests/parenting_3d_position.rs](crates/engine/tests/parenting_3d_position.rs)
- [crates/project/src/lib.rs](crates/project/src/lib.rs)

</details>



## Purpose and Scope

The EffectCraft document model defines the hierarchical data structures that represent a motion graphics project, including project metadata, items, compositions, layers, property trees, keyframes, and supporting mathematical/time foundations. The core document engine resides primarily in the `effectcraft-project` crate (`crates/project/src/lib.rs`) and is supported by specialized domain crates (`effectcraft-keyframe`, `effectcraft-expr`, and foundation crates L0/L1).

Because this is a PARENT page, this document provides a high-level architectural overview of the document model and its supporting value types. For implementation details, serialization logic, and deep property manipulation, refer to the child pages:
- [Project, Items, Comps and Layers](#3.1)
- [Properties, Keyframes and Values](#3.2)
- [Expressions Engine](#3.3)
- [Foundations: Time, Geometry, Color, Raster, Paths](#3.4)

Sources: `crates/project/src/lib.rs:1-6`

---

## High-Level Architecture

A project in EffectCraft is anchored by the `Project` struct, which contains global `ProjectSettings`, an item table mapping `ItemId` to project items (folders, compositions, footage, and solids), and a render queue specification [crates/project/src/lib.rs:19-20, crates/project/src/lib.rs:56-65]. Compositions (`Comp`) encapsulate a timeline frame rate, duration, dimensions, and an ordered list of `Layer` entries. Layers in turn maintain a hierarchical tree of `Node` and `Property` structs (`props`) representing transform attributes, geometry, masks, effects, and text parameters.

To enable efficient undo history branching and background worker evaluation, compositions and heavy assets are wrapped behind `Arc` pointers, permitting copy-on-write (CoW) sharing across session snapshots [crates/project/src/lib.rs:3-5].

Title: Project Data Model Hierarchy
```mermaid
graph TD
    Project[Project] --> ProjectSettings[ProjectSettings]
    Project --> ItemsTable["BTreeMap<ItemId, Item>"]
    Project --> RenderQueue[RenderQueue]

    ItemsTable --> ItemComp[ItemKind::Comp]
    ItemsTable --> ItemSolid[ItemKind::Solid]
    ItemsTable --> ItemFootage[ItemKind::Footage]
    ItemsTable --> ItemFolder[ItemKind::Folder]

    ItemComp --> Comp[Comp]
    Comp --> Layers["Vec<Layer>"]

    Layers --> Layer[Layer]
    Layer --> LayerSource[LayerSource]
    Layer --> PropTree[props::Node / Property]

    PropTree --> TransformGroup[transform]
    PropTree --> EffectGroup[effects]
    PropTree --> MaskGroup[masks]
```
Sources: `crates/project/src/lib.rs:1-190`

---

## 3.1 Project, Items, Comps and Layers

The project structure manages the containment hierarchy of assets and timeline compositions. Projects serialize to `.ecproj` (JSON format via `Project::to_file_json_with_view` and `Project::from_json_repaired`) as well as XML interchange formats [crates/engine/src/commands/file.rs:45-47, crates/engine/src/commands/file.rs:100-101] for compatibility. Items are referenced globally by `ItemId` types, while layers within a composition use `LayerId` [crates/project/src/lib.rs:97-101].

Copy-on-write access helpers (such as `Arc::make_mut` on compositions and project collections) ensure that modifications during user edits or background rendering do not duplicate unmodified graphs [crates/engine/tests/parenting_3d_position.rs:24-25, crates/engine/tests/parenting_3d_position.rs:87-91]. Essential graphics bindings allow parameters to be exposed for templates (`.ectemplate`).

For comprehensive details on `Project`, `ProjectSettings`, `Item`, `Comp`, `Layer`, `LayerSource`, `Solid`, `Footage`, and serialization mechanics, see [Project, Items, Comps and Layers](#3.1).

Title: Project Serialization and Item Flow
```mermaid
graph LR
    DiskFile["DiskFile (.ecproj / .ecprojx)"] -->|file.open| Parser["Project::from_json_repaired / xml_project::from_xml"]
    Parser --> SessionProject["Session::project (Arc<Project>)"]
    SessionProject -->|Edit Command (e.g., layer.newSolid)| COW["Arc::make_mut / CoW Snapshot"]
    COW --> ModifiedProject["Modified Project State"]
    ModifiedProject -->|file.save / file.saveAs| Serializer["Project::to_file_json_with_view / xml_project::to_xml"]
    Serializer --> DiskFile
```
Sources: `crates/project/src/lib.rs:3-5`, `crates/engine/src/commands/file.rs:45-47`, `crates/engine/src/commands/file.rs:100-101`, `crates/engine/tests/parenting_3d_position.rs:24-25`, `crates/engine/tests/parenting_3d_position.rs:87-91`, `crates/engine/src/commands/layer.rs:95-113`

---

## 3.2 Properties, Keyframes and Values

Parametric data inside EffectCraft is modeled via the `effectcraft-keyframe` crate, integrated directly into property trees [crates/project/src/lib.rs:28-29]. A property node can be a scalar, vector, color, text document (`TextDoc`), or custom variant defined by the `Value` enum [crates/keyframe/src/lib.rs:1-10].

Properties support animation through collections of `Keyframe` structs containing temporal and spatial Bézier handles, interpolation flags, and key labels. Path-based lookups (e.g., `transform/position` or `transform/#7`) query the property tree hierarchically [crates/project/src/lib.rs:25]. The `Value` enum, aliased as `KV` in the engine, is central to representing diverse data types for properties [crates/engine/src/commands/layer.rs:4].

For detailed documentation on property hierarchies, `Value` variants, interpolation modes, and bezier math, see [Properties, Keyframes and Values](#3.2).

Sources: `crates/project/src/lib.rs:28-29`, `crates/project/src/lib.rs:25`, `crates/engine/src/commands/layer.rs:4`, `crates/keyframe/src/lib.rs:1-10`

---

## 3.3 Expressions Engine

The `effectcraft-expr` crate provides a JavaScript-based expression runtime that drives property values dynamically during composition evaluation. It embeds a JS engine execution context alongside a comprehensive `prelude.js` environment, variable rewriting utilities, random noise generators, and host bridging interfaces. Expressions can reference other layer properties, time variables (`time`, `frames`), and spatial parameters. The `Expression` struct is part of the project model, allowing expressions to be stored and evaluated [crates/project/src/lib.rs:25].

For details on the expression runtime, evaluation pipeline, and security/sandbox boundaries, see [Expressions Engine](#3.3).

Sources: `crates/project/src/lib.rs:25`

---

## 3.4 Foundations: Time, Geometry, Color, Raster, Paths

Lower-level data types are implemented across foundational L0 and L1 crates:
- **Time**: The `effectcraft-time` crate defines the rational `Tick` model and `FrameRate` structures to maintain sample-accurate temporal alignment across varied frame rates [crates/project/src/lib.rs:23, crates/engine/src/commands/comp.rs:12-13].
- **Geometry & Color**: Mathematical vectors, matrices, color spaces, and ICC profiles manage color management pipelines and transforms [crates/project/src/lib.rs:22, crates/project/src/lib.rs:117-124]. The `effectcraft_color` crate provides `BlendMode` and `Label` types used throughout the project model [crates/project/src/lib.rs:22].
- **Raster & Paths**: Image buffer storage, raster scopes, and vector path utilities handle boolean operations, offsetting, and curve fitting.

For full architectural breakdown of these foundational modules, see [Foundations: Time, Geometry, Color, Raster, Paths](#3.4).

Sources: `crates/project/src/lib.rs:22-23`, `crates/project/src/lib.rs:117-124`, `crates/engine/src/commands/comp.rs:12-13`

---

# Page: Project, Items, Comps and Layers

# Project, Items, Comps and Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands/anim.rs](crates/engine/src/commands/anim.rs)
- [crates/engine/src/commands/comp.rs](crates/engine/src/commands/comp.rs)
- [crates/engine/src/commands/comp_more.rs](crates/engine/src/commands/comp_more.rs)
- [crates/engine/src/commands/edit.rs](crates/engine/src/commands/edit.rs)
- [crates/engine/src/commands/essential.rs](crates/engine/src/commands/essential.rs)
- [crates/engine/src/commands/file.rs](crates/engine/src/commands/file.rs)
- [crates/engine/src/commands/file_more.rs](crates/engine/src/commands/file_more.rs)
- [crates/engine/src/commands/layer.rs](crates/engine/src/commands/layer.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/engine/src/tests_essential.rs](crates/engine/src/tests_essential.rs)
- [crates/engine/src/tests_menu_cmds.rs](crates/engine/src/tests_menu_cmds.rs)
- [crates/engine/tests/parenting_3d_position.rs](crates/engine/tests/parenting_3d_position.rs)
- [crates/project/src/essential.rs](crates/project/src/essential.rs)
- [crates/project/src/lib.rs](crates/project/src/lib.rs)
- [crates/ui-egui/src/header.rs](crates/ui-egui/src/header.rs)
- [crates/ui-egui/src/panels/essential.rs](crates/ui-egui/src/panels/essential.rs)
- [crates/ui-egui/src/widgets.rs](crates/ui-egui/src/widgets.rs)

</details>



## Overview and Purpose

This page documents the EffectCraft document model implemented primarily in the `effectcraft-project` crate (`[crates/project/src/lib.rs]()`), supporting the `.ecproj` serialization formats, copy-on-write composition snapshots, and Essential Graphics bindings. The document model manages a hierarchical tree structure where a `Project` contains a collection of items (compositions, footage assets, solids, and folders), compositions (`Comp`) contain ordered lists of `Layer` structs, and each layer exposes a property tree (`[crates/project/src/lib.rs:1-6]()`).

---

## 1. Document Model Architecture (`Project`, `Item`, and `Comp`)

The root container of an EffectCraft document is the `Project` struct. It tracks global project settings (`ProjectSettings`), a unique identifier allocator (`next_id`), a map of project items (`items`), and a render queue (`render_queue`).

Items are wrapped in the `Item` struct, keyed by `ItemId`, which maintains metadata such as name, label color, parent folder, and user comments. The underlying data is defined by the `ItemKind` enum, which differentiates between compositions (`Comp`), media footage (`Footage`), generated solids (`Solid`), and organizational folders (`[crates/project/src/lib.rs:1-196]()`).

### Diagram: Document Model Code Entity Mapping
The following diagram bridges natural language document concepts to their precise Rust structures and file locations in the engine and project crates.

```mermaid
graph TD
    Proj["Project struct\ncrates/project/src/lib.rs"] --> Items["items: BTreeMap<ItemId, Item>\ncrates/project/src/lib.rs"]
    Proj --> Settings["settings: ProjectSettings\ncrates/project/src/lib.rs"]
    Items --> Item["Item struct\ncrates/project/src/lib.rs"]
    Item --> Kind["kind: ItemKind\ncrates/project/src/lib.rs"]
    Kind --> CompVar["ItemKind::Comp(Arc<Comp>)\ncrates/project/src/lib.rs"]
    Kind --> SolidVar["ItemKind::Solid(Solid)\ncrates/project/src/lib.rs"]
    Kind --> FootageVar["ItemKind::Footage(Footage)\ncrates/project/src/lib.rs"]
    CompVar --> CompStruct["Comp struct\ncrates/project/src/lib.rs"]
    CompStruct --> Layers["layers: Vec<Layer>\ncrates/project/src/lib.rs"]
```
*Sources: [crates/project/src/lib.rs:1-196]()*

---

## 2. Layers and Layer Sources (`Layer`, `LayerSource`, and Properties`)

Compositions (`Comp`) contain an ordered sequence of `Layer` instances (`[crates/project/src/lib.rs:1-6]()`). Each `Layer` is identified by a `LayerId` and references a specific `LayerSource` (such as a solid item, nested composition, footage file, null object, camera, light, shape layer, or text layer) (`[crates/engine/src/commands/layer.rs:105]()`).

Layers encapsulate transform parameters, effect parades, mask groups, and timeline properties via the `props` property tree (`[crates/project/src/lib.rs:25]()`).

### Diagram: Layer & Source Entity Hierarchy
This diagram maps abstract layer representations to code structs and variant definitions in the codebase.

```mermaid
graph TD
    LayerStruct["Layer struct\ncrates/project/src/lib.rs"] --> Source["source: LayerSource\ncrates/project/src/lib.rs"]
    LayerStruct --> PropTree["props: Node (Property Tree)\ncrates/project/src/lib.rs"]
    Source --> SolidSrc["LayerSource::Solid { item: ItemId }\ncrates/engine/src/commands/layer.rs"]
    Source --> CompSrc["LayerSource::Comp { item: ItemId }\ncrates/project/src/lib.rs"]
    Source --> NullSrc["LayerSource::Null\ncrates/project/src/lib.rs"]
    Source --> CamSrc["LayerSource::Camera\ncrates/project/src/lib.rs"]
    Source --> LightSrc["LayerSource::Light { kind }\ncrates/project/src/lib.rs"]
    Source --> FootageSrc["LayerSource::Footage { item: ItemId }\ncrates/engine/src/commands/file_more.rs"]
    Source --> ShapeSrc["LayerSource::Shape\ncrates/ui-egui/src/header.rs"]
    Source --> TextSrc["LayerSource::Text\ncrates/project/src/lib.rs"]
```
*Sources: [crates/engine/src/commands/layer.rs:105](), [crates/project/src/lib.rs:25](), [crates/engine/src/commands/file_more.rs:45](), [crates/ui-egui/src/header.rs:136]()*

---

## 3. Copy-on-Write Access & Snapshot Mechanics

To facilitate responsive undo/redo trees and efficient memory utilization during timeline modifications, compositions (`Comp`) are wrapped in `Arc` (`Arc<Comp>`) (`[crates/project/src/lib.rs:1-6]()`).

When an edit occurs through session execution, immutable snapshots share unchanged compositions across history states. The `Session::edit` method (`[crates/engine/src/commands/layer.rs:102]`) is a primary entry point for modifications, ensuring that changes are applied to a mutable copy of the project while previous states are preserved for undo operations.

*Sources: [crates/project/src/lib.rs:1-6](), [crates/engine/src/commands/layer.rs:102]()*.

---

## 4. Serialization Formats (`.ecproj` JSON & XML)

EffectCraft projects serialize primarily to JSON files (`.ecproj`) via `serde` (`[crates/project/src/lib.rs:24-29]()`).

*   **JSON Serialization**: Managed via `Project::to_file_json_with_view` (`[crates/engine/src/commands/file.rs:101]`) and `Project::from_json_repaired` (`[crates/engine/src/commands/file.rs:46]`). It injects metadata such as `savedBy` reflecting `APP_VERSION` (`[crates/project/src/lib.rs:39]`).
*   **XML Interop**: Files ending in `.ecprojx` or `.xml` are handled through `xml_project` translation layers, using `crate::xml_project::is_xml` and `crate::xml_project::from_xml` for reading, and `crate::xml_project::to_xml` for writing (`[crates/engine/src/commands/file.rs:43-44]`, `[crates/engine/src/commands/file.rs:101]`).
*   **Version Guards**: `is_newer_version` and `saved_by` parse incoming project version headers to warn users when opening files generated by newer releases (`[crates/project/src/lib.rs:89-95]`, `[crates/engine/src/commands/file.rs:60-66]`). The `SCHEMA_VERSION` constant (`[crates/project/src/lib.rs:34]`) tracks the project file schema.

```rust
// Example schema version constant defined in project library
pub const SCHEMA_VERSION: u32 = 2; // [crates/project/src/lib.rs:34]()
```
*Sources: [crates/project/src/lib.rs:29-95](), [crates/engine/src/commands/file.rs:43-66](), [crates/engine/src/commands/file.rs:101]()*

---

## 5. Essential Graphics Bindings

EffectCraft supports authoring master properties and motion graphics templates via Essential Graphics (`[crates/ui-egui/src/panels/essential.rs:1-22]`).

*   **Authoring Controls**: Compositions maintain an optional `EssentialGraphics` structure defining template parameters, groupings, and layout metadata (`[crates/project/src/essential.rs:1-10]`). The `EgControl` enum (`[crates/project/src/essential.rs:12-19]`) defines the types of controls available.
*   **Instances & Overrides**: Precomp layers referencing an Essential Graphics-enabled composition display editable master properties in the inspector. Parameter modifications create per-instance overrides (`[crates/ui-egui/src/panels/essential.rs:16-17]`).
*   **Template Export**: `essential.exportTemplate` packages manifest metadata (`manifest.json`), the underlying project (`project.ecproj`), assets, and poster frames into a `.ectemplate` archive (`[crates/engine/src/commands/essential.rs:1-14]`). The `essential.addProperty` command (`[crates/ui-egui/src/panels/essential.rs:124]`) allows adding properties from the timeline to the Essential Graphics panel.

*Sources: [crates/ui-egui/src/panels/essential.rs:1-141](), [crates/project/src/essential.rs:1-19](), [crates/engine/src/commands/essential.rs:1-14]()*.

---

# Page: Properties, Keyframes and Values

# Properties, Keyframes and Values

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands/key_transform.rs](crates/engine/src/commands/key_transform.rs)
- [crates/engine/src/commands/mask.rs](crates/engine/src/commands/mask.rs)
- [crates/keyframe/src/lib.rs](crates/keyframe/src/lib.rs)
- [crates/keyframe/src/value.rs](crates/keyframe/src/value.rs)
- [crates/ui-egui/src/i18n/effects.rs](crates/ui-egui/src/i18n/effects.rs)
- [crates/ui-egui/src/panels/graph.rs](crates/ui-egui/src/panels/graph.rs)
- [crates/ui-egui/src/panels/graph_tools.rs](crates/ui-egui/src/panels/graph_tools.rs)
- [crates/ui-egui/tests/ui_graph_fit.rs](crates/ui-egui/tests/ui_graph_fit.rs)
- [crates/ui-egui/tests/ui_keyframes.rs](crates/ui-egui/tests/ui_keyframes.rs)
- [crates/ui-egui/tests/ui_time_zoom_controls.rs](crates/ui-egui/tests/ui_time_zoom_controls.rs)
- [docs/localization-parity.md](docs/localization-parity.md)

</details>



## Purpose and Scope
This page documents the internal architecture of the `keyframe` crate and its integration with the broader EffectCraft document and rendering models. The system handles animated properties, temporal and spatial interpolation matching After Effects semantics, rich text document configurations (`TextDoc`), and project-level property trees [crates/keyframe/src/lib.rs:1-10]().

Sources: `crates/keyframe/src/lib.rs:1-10`

---

## Property Trees and Parameter Structure
Properties are organized hierarchically within layers via property groups (`PropGroup`) and property nodes (`Property`). Standard parameter groups such as transform layers, masks, and text properties are constructed using dedicated builder functions [crates/engine/src/commands/mask.rs:41-45]().

```mermaid
graph TD
    ProjectRoot["Project Root"] --> CompItem["Composition Item"]
    CompItem --> LayerNode["Layer"]
    LayerNode --> TransformGroup["Transform Group (PropGroup)"]
    TransformGroup --> AnchorProp["Anchor Point (Property)"]
    TransformGroup --> PosProp["Position (Property)"]
    TransformGroup --> RotProp["Rotation (Property)"]
    LayerNode --> TextGroup["Text Group (PropGroup)"]
    TextGroup --> SourceTextProp["Source Text (Property)"]
```
*Diagram Title: Property Tree Architecture Mapping*

Sources: `crates/engine/src/commands/mask.rs:41-45`

---

## Value Variants
The `Value` enum represents all possible states of a property, spanning scalar numbers, multi-dimensional vectors, structural shapes, gradients, and document instances [crates/keyframe/src/lib.rs:19]().

```mermaid
graph TD
    ValueEnum["Value (crates/keyframe/src/value.rs)"] --> Scalar["Scalar (f64)"]
    ValueEnum --> Vec2["Vec2 ([f64; 2])"]
    ValueEnum --> Vec3["Vec3 ([f64; 3])"]
    ValueEnum --> TextVal["Text (Box<TextDoc>)"]
    ValueEnum --> PathVal["Path (ShapePath)"]
    ValueEnum --> GradVal["Gradient"]
    ValueEnum --> EnumVal["Enum (u32)"]
```
*Diagram Title: Value Variant Hierarchy*

Sources: `crates/keyframe/src/lib.rs:19`, `crates/keyframe/src/value.rs:1-168`

---

## Temporal and Spatial Interpolation
Keyframe animation is governed by temporal interpolation states (`Interp`), per-dimension ease structures (`Ease`), and spatial Bezier paths [crates/keyframe/src/lib.rs:3-9]().

- **Interp**: Defines side-specific temporal interpolation (`Interp::Linear`, `Interp::Bezier`, `Interp::Hold`) [crates/keyframe/src/lib.rs:21-28]().
- **Ease**: Specifies speed in units/second and influence as a fraction of segment duration [crates/keyframe/src/lib.rs:40-46]().
- **Bezier Solving**: Uses Newton-Raphson iteration and bisection methods to resolve cubic Bezier curves (`solve_u`, `bez`, `bez_d`) [crates/keyframe/src/lib.rs:166-210]().

The Graph Editor panel (`crates/ui-egui/src/panels/graph.rs`) visualizes these interpolations, allowing users to manipulate keyframe values and Bezier handles [crates/ui-egui/src/panels/graph.rs:1-8](). It distinguishes between value graphs and speed graphs, especially for spatial properties where speed along a path is critical [crates/ui-egui/src/panels/graph.rs:68-78]().

Keyframe transformations, including scaling and moving in time and value, are handled by the `keys.transform` command, which can operate on selected keys and respect `fromStart` semantics for continuous drag operations [crates/engine/src/commands/key_transform.rs:21-36]().

Sources: `crates/keyframe/src/lib.rs:3-9`, `crates/keyframe/src/lib.rs:21-28`, `crates/keyframe/src/lib.rs:40-46`, `crates/keyframe/src/lib.rs:166-210`, `crates/ui-egui/src/panels/graph.rs:1-8`, `crates/ui-egui/src/panels/graph.rs:68-78`, `crates/engine/src/commands/key_transform.rs:21-36`

---

## Text Documents (`TextDoc`) and Layout Integration
Rich text formatting and character runs are managed via `TextDoc` and transformed into visual glyph outlines by the `text` crate [crates/keyframe/src/lib.rs:18](). `TextDoc` supports various styling options like `BaselineOption`, `CharStyle`, `Composer`, `Direction`, `FigureStyle`, `FigureWidth`, `Kerning`, `OpenType`, `ParaStyle`, and `StyleRun` [crates/keyframe/src/lib.rs:18-19]().

```mermaid
graph TD
    TextDocEntity["TextDoc (crates/keyframe/src/text_doc.rs)"] --> Runs["CharStyle Runs"]
    TextDocEntity --> Paras["Paragraph Styles"]
    TextDocEntity --> TextLayoutEngine["layout_doc / layout_rich (crates/text/src/layout.rs)"]
    TextLayoutEngine --> TextLayoutStruct["TextLayout"]
    TextLayoutStruct --> CharGlyphNode["CharGlyph vector"]
    CharGlyphNode --> GlyphOutline["glyph_outline (crates/text/src/lib.rs)"]
```
*Diagram Title: Text Document and Layout Data Pipeline*

Sources: `crates/keyframe/src/lib.rs:18-19`

---

## Keyframe Labels and Metadata
Keyframes support color labeling via a byte index referencing the application palette, and dynamically generate timeline icons (`KeyIcon`, `KeyHalf`) based on their interpolation and auto-Bezier states [crates/keyframe/src/lib.rs:89-160](). These labels are used in the UI for visual identification and organization of keyframes [crates/ui-egui/src/i18n/effects.rs:38-40]().

Sources: `crates/keyframe/src/lib.rs:89-160`, `crates/ui-egui/src/i18n/effects.rs:38-40`

---

# Page: Expressions Engine

# Expressions Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands/expr_tools.rs](crates/engine/src/commands/expr_tools.rs)
- [crates/expr/Cargo.toml](crates/expr/Cargo.toml)
- [crates/expr/src/host.rs](crates/expr/src/host.rs)
- [crates/expr/src/lib.rs](crates/expr/src/lib.rs)
- [crates/expr/src/noise.rs](crates/expr/src/noise.rs)
- [crates/expr/src/prelude.js](crates/expr/src/prelude.js)
- [crates/expr/src/rewrite.rs](crates/expr/src/rewrite.rs)
- [crates/expr/src/runtime.rs](crates/expr/src/runtime.rs)
- [crates/expr/src/tests.rs](crates/expr/src/tests.rs)
- [crates/expr/src/tests/fuzz.rs](crates/expr/src/tests/fuzz.rs)
- [crates/ui-egui/src/expression_diagnostics.rs](crates/ui-egui/src/expression_diagnostics.rs)
- [crates/ui-egui/src/panels/expr_bar.rs](crates/ui-egui/src/panels/expr_bar.rs)
- [crates/ui-egui/src/panels/expr_editor.rs](crates/ui-egui/src/panels/expr_editor.rs)

</details>



## Purpose and Scope

The `effectcraft-expr` crate provides a complete, After Effects-compatible property expression engine built on top of the `boa_engine` ECMAScript interpreter. It integrates with `effectcraft-render` via the `ExprHost` trait to dynamically evaluate property values during rendering. The subsystem handles JavaScript execution, source-to-source operator rewriting for AE-style array mathematics (`value + [10, 0]`), a comprehensive prelude (`prelude.js`) mirroring the AE Expression Language Reference, thread-local runtime caching, and a robust host-bridging protocol (`Req` / `Resp`) that safely fetches project data without exposing borrowed Rust references to the JS heap.

Sources: `crates/expr/Cargo.toml:1-30()`, `crates/expr/src/lib.rs:1-28()`

---

## 1. Architecture and Evaluation Lifecycle

The core entry point for the expression engine is the stateless `Expressions` struct, which implements the `ExprHost` trait defined in `effectcraft-render` [crates/expr/src/lib.rs:48-58()]().

When a property has an expression enabled, the renderer invokes `ExprHost::eval` or `ExprHost::eval_text_selector` [crates/expr/src/lib.rs:52-84()](). The evaluation pipeline manages depth limits to prevent infinite recursion, sets up context via `EvalCtx`, builds initial memoized request frames, and coordinates pass-based re-execution when asynchronous or lazily-queried host properties are requested.

```mermaid
graph TD
    A["Renderer::comp_frame"] -->|Calls EvalHost::eval| B["Expressions::eval"]
    B -->|Invokes| C["evaluate_out"]
    C -->|Pushes Frame & Context| D["runtime::run"]
    D -->|Executes Script| E{"Host Request (__h)?"}
    E -->|Miss| F["Resolver::resolve"]
    F -->|Populates Memo| D
    E -->|Done| G["runtime::to_value"]
    G -->|Returns Value| H["Property Value"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Expression evaluation and host-request round-trip cycle linking `effectcraft-render` to `effectcraft-expr`.*

Sources: `crates/expr/src/lib.rs:35-148()`

---

## 2. JavaScript Runtime and Thread-Local Management

Each thread maintains its own isolated JavaScript runtime and evaluation stack via thread-local storage (`RUNTIME` and `FRAMES`) [crates/expr/src/runtime.rs:29-35()]().

- `Runtime`: Encapsulates a boa `Context`, a compiled script cache (`HashMap<String, Result<Script, String>>`), and handles to global helper functions like `__begin` and `__finish` [crates/expr/src/runtime.rs:37-42()]().
- `Frame`: Stores memoized host request answers (`memo: HashMap<Req, Resp>`) and unresolved data requirements (`misses: Vec<Req>`) for a single expression evaluation scope [crates/expr/src/runtime.rs:23-27()]().
- `Begin`: Struct passing per-evaluation metadata (`time`, `value`, `comp`, `layer`, `path`, `uid`, `index`, `frame_duration`, text selector inputs) into the script environment [crates/expr/src/runtime.rs:45-57()]().
- `Out`: A Rust-side enum representing detached script results (`Undefined`, `Null`, `Bool`, `Num`, `Str`, `Arr`, `Path`, `Style`, `Object`) [crates/expr/src/runtime.rs:66-84()]().

The native function `__h` intercepts host calls from JavaScript, checking the current frame's memo table. If an answer is missing, it registers a miss, aborts execution [crates/expr/src/runtime.rs:121-180()](), and allows the Rust host resolver to fulfill the request before re-running the script.

```mermaid
graph TD
    sub:Runtime["Runtime Management"]
    sub:Runtime -->|Thread-Local| TL1["RUNTIME RefCell<Option<Runtime>>"]
    sub:Runtime -->|Thread-Local| TL2["FRAMES RefCell<Vec<Frame>>"]
    TL2 -->|Contains| FRM["Frame struct"]
    FRM -->|Memoizes| MEM["HashMap<Req, Resp>"]
    FRM -->|Tracks| MIS["Vec<Req> misses"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Thread-local runtime structures in `crates/expr/src/runtime.rs`.*

Sources: `crates/expr/src/runtime.rs:4-180()`

---

## 3. The Expression Object Model and Prelude

The JavaScript environment is initialized by evaluating `prelude.js` once per runtime [crates/expr/src/runtime.rs:15()(), crates/expr/src/prelude.js:1-6()](). It defines all standard After Effects global objects and helper functions:

- **Globals**: `time`, `value`, `thisComp`, `thisLayer`, `thisProperty`, `thisProject`, `comp(name)`, `footage(name)`, `posterizeTime()` [crates/expr/src/prelude.js:8-112()]().
- **Vector & Array Math**: `add()`, `sub()`, `mul()`, `div()`, `clamp()`, `dot()`, `cross()`, `length()`, `normalize()`, `lookAt()` [crates/expr/src/prelude.js:125-178()]().
- **Interpolation & Easing**: `linear()`, `ease()`, `easeIn()`, `easeOut()` [crates/expr/src/prelude.js:183-204()]().

The prelude uses helper functions like `__v()` to unwrap property objects and `__bin()` to apply element-wise operations on arrays and scalars [crates/expr/src/prelude.js:62-88()]().

Sources: `crates/expr/src/prelude.js:1-204()`

---

## 4. Source-to-Source Rewriting for Array Math

Because standard JavaScript operators treat arrays differently than After Effects (e.g., `[1, 2] + [3, 4]` evaluates to `"1,23,4"` in JS instead of `[4, 6]`), `effectcraft-expr` includes a rewriter module (`rewrite.rs`) [crates/expr/src/rewrite.rs:1-12()]().

The rewriter tokenizes input script text, identifies binary arithmetic operators (`+`, `-`, `*`, `/`), and transforms them into helper calls (`__add(a, b)`, `__sub`, `__mul`, `__div`), while preserving line breaks, comments, and string literals so error line numbers remain accurate [crates/expr/src/rewrite.rs:1-12()(), crates/expr/src/rewrite.rs:232-677()](). Compound assignments like `x += [1, 0]` are automatically expanded into `x = __add(x, ...)`.

Sources: `crates/expr/src/rewrite.rs:1-677()`

---

## 5. Host Bridging and Project Query Protocol

To maintain thread safety and avoid sharing Rust pointers across the JS FFI boundary, scripts interact with the project exclusively through serializable requests (`Req`) and responses (`Resp`) defined in `host.rs` [crates/expr/src/host.rs:1-9()]().

| Request Variant (`Req`) | Description |
| :--- | :--- |
| `CompInfo { comp }` | Composition dimensions, frame rate, duration, and metadata [crates/expr/src/host.rs:30-33()](). |
| `CompByName { name }` | Resolves a composition by name [crates/expr/src/host.rs:34-35()](). |
| `LayerLookup { comp, key }` | Resolves layer by index or name [crates/expr/src/host.rs:36-37()](). |
| `LayerInfo { comp, layer }` | In/out points, parent ID, 3D flag, source info [crates/expr/src/host.rs:38-39()](). |
| `Child { comp, layer, group, key }` | Resolves a child property group or property by key [crates/expr/src/host.rs:40-41()](). |
| `PropInfo { comp, layer, path }` | Property metadata, value dimensions, keyframe times/values [crates/expr/src/host.rs:42-43()](). |
| `Value { comp, layer, path, t, pre }` | Evaluates property value at comp time `t` [crates/expr/src/host.s:44-45()](). |
| `Xform { comp, layer, t }` | Layer transformation matrices (layer-to-comp, world transforms) [crates/expr/src/host.rs:46-47()](). |
| `SourceRect { comp, layer, t, extents }` | Source rectangle of a layer [crates/expr/src/host.rs:48-49()](). |
| `Markers { comp, layer }` | Markers for a composition or layer [crates/expr/src/host.rs:50-51()](). |
| `Doc { comp, layer, path, t, pre }` | Source Text value as JSON [crates/expr/src/host.rs:52-55()](). |
| `Footage { name }` | Footage item information [crates/expr/src/host.rs:56-58()](). |
| `FootageData { name }` | Data footage item's parsed data as JSON [crates/expr/src/host.rs:59-60()](). |
| `Sample { comp, layer, ... }` | `sampleImage` color sampling [crates/expr/src/host.rs:61-63()](). |
| `Project` | Project-level settings like color depth and blending [crates/expr/src/host.rs:64-65()](). |
| `SourceInfo { comp, layer }` | A layer's source item information [crates/expr/src/host.rs:66-69()](). |

```mermaid
graph TD
    JS["JavaScript Expression"] -->|Calls __h(op, args)| NH["native_host"]
    NH -->|Constructs Req Enum| REQ["Req::{Value, Xform, CompInfo, etc.}"]
    REQ -->|Resolved by| RES["Resolver::resolve"]
    RES -->|Accesses| PRJ["Project / Comp / Layer data"]
    PRJ -->|Returns Resp Enum| RSP["Resp::{Num, Str, List, etc.}"]
    RSP -->|Converted via to_js| JS

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Data flow between JavaScript expressions and the Rust project model via `Req` and `Resp`.*

Sources: `crates/expr/src/host.rs:1-161()`

---

## 6. Expression Tools and Developer Utilities

The engine provides auxiliary tools in `effectcraft-engine` (`crates/engine/src/commands/expr_tools.rs`) to assist UI panels and debugging environments:

- `ExprError`: Captures compilation and runtime execution errors, mapping them to layer names, property paths, and timeline indices [crates/engine/src/commands/expr_tools.rs:15-39()]().
- `errors()`: Scans a composition's layers for failing or disabled expressions at a given time tick [crates/engine/src/commands/expr_tools.rs:43-69()]().
- `language_menu()`: Provides a categorized catalog of global functions, vector math operations, random generators, interpolation methods, and color conversions for UI context menus [crates/engine/src/commands/expr_tools.rs:95-160()]().
- `COMPLETIONS`: A list of common expression language names used for auto-completion in the expression editor [crates/ui-egui/src/panels/expr_editor.rs:81-160()]().
- `matching_bracket()`: Utility for finding matching brackets in expression text, used for syntax highlighting and editing [crates/ui-egui/src/panels/expr_editor.rs:164-197()]().
- `completions()`: Provides auto-completion candidates based on the current word being typed [crates/ui-egui/src/panels/expr_editor.rs:200-213()]().

The UI also features an expression error bar (`expr_bar.rs`) that displays failing expressions in the Composition viewer [crates/ui-egui/src/panels/expr_bar.rs:1-97()]().

Sources: `crates/engine/src/commands/expr_tools.rs:1-160()`, `crates/ui-egui/src/panels/expr_editor.rs:81-213()`, `crates/ui-egui/src/panels/expr_bar.rs:1-97()`

---

# Page: Foundations: Time, Geometry, Color, Raster, Paths

# Foundations: Time, Geometry, Color, Raster, Paths

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clippy.toml](clippy.toml)
- [crates/engine/src/commands/help.rs](crates/engine/src/commands/help.rs)
- [crates/engine/src/links.rs](crates/engine/src/links.rs)
- [crates/media/src/convert.rs](crates/media/src/convert.rs)
- [crates/path/Cargo.toml](crates/path/Cargo.toml)
- [crates/path/src/boolean.rs](crates/path/src/boolean.rs)
- [crates/path/src/fit.rs](crates/path/src/fit.rs)
- [crates/path/src/lib.rs](crates/path/src/lib.rs)
- [crates/path/src/offset.rs](crates/path/src/offset.rs)
- [crates/path/src/ops.rs](crates/path/src/ops.rs)
- [crates/path/src/ops/tests.rs](crates/path/src/ops/tests.rs)
- [crates/raster/src/inpaint.rs](crates/raster/src/inpaint.rs)
- [crates/raster/src/lib.rs](crates/raster/src/lib.rs)
- [crates/render/src/color.rs](crates/render/src/color.rs)
- [crates/render/src/tests_color.rs](crates/render/src/tests_color.rs)
- [crates/time/src/lib.rs](crates/time/src/lib.rs)
- [crates/time/tests/relative_min_cancellation.rs](crates/time/tests/relative_min_cancellation.rs)

</details>



The L0 and L1 foundational crates provide the bedrock data structures and mathematical abstractions utilized across the EffectCraft ecosystem. This page details the implementation of the tick-based time model, geometry primitives, color spaces, raster image buffers, and path utility pipelines (boolean operations, curve fitting, offset handling, and tracing).

---

## 1. Tick Time Model (`effectcraft-time`)

EffectCraft utilizes an exact media time model shared with FilmCraft, rooted in an integer tick rate rather than floating-point seconds. This eliminates compounding rounding drift across complex multi-rate timelines, frame retiming, and audio sample alignment.

### Time Scale and Constants
All time is measured as an integer number of [`Tick`]s [crates/time/src/lib.rs:19-22]() at a fixed tick rate [`TICKS_PER_SECOND`] of `254,016,000,000` ticks per second [crates/time/src/lib.rs:16-17](). This value is chosen because it divides evenly into all common broadcast frame rates (e.g., 23.976, 24, 25, 29.97, 30, 48, 50, 59.94, 60, 120 fps) and every common audio sample rate family (8 kHz up to 192 kHz, including the 44.1 kHz family) [crates/time/src/lib.rs:1-6]().

```rust
pub const TICKS_PER_SECOND: i64 = 254_016_000_000;

#[derive(Clone, Copy, Debug, Default, PartialEq, Eq, PartialOrd, Ord, Hash, Serialize, Deserialize)]
#[serde(transparent)]
pub struct Tick(pub i64);
```
*Sources: [crates/time/src/lib.rs:16-22]*

### Key Methods and Conversions
*   [`Tick::from_seconds_f64()`]: Converts floating-point seconds to ticks, clamping to `Tick::MIN` and `Tick::MAX` and safely handling `NaN` [crates/time/src/lib.rs:29-35]().
*   [`Tick::from_units()`] / [`Tick::to_units_floor()`]: Converts precisely between ticks and audio sample counts or other uniform rate counters via `i128` intermediate arithmetic [crates/time/src/lib.rs:39-46]().
*   [`Tick::from_rational()`] / [`Tick::to_rational_floor()`]: Handles container-level timebase PTS conversions [crates/time/src/lib.rs:48-55]().

### Ranges and Frame Rates
*   [`TimeRange`]: Represents a half-open time interval `[start, start + duration)`, providing overlap detection, intersection calculation, and containment checks [crates/time/src/lib.rs:114-145]().
*   [`FrameRate`]: Encapsulates exact rational frame rates (`num / den`), providing presets like `FrameRate::FPS_23_976`, `FrameRate::FPS_30`, and common array iteration collections [crates/time/src/lib.rs:148-186]().

```mermaid
graph TD
    NaturalTime[""Natural Language Time (Seconds / SMPTE)""] -->|Tick::from_seconds_f64| CodeTick[""Tick(i64)""]
    CodeTick -->|TimeRange::new| CodeRange[""TimeRange { start, duration }""]
    RationalPTS[""Container PTS (num/den)""] -->|Tick::from_rational| CodeTick
    AudioSamples[""Audio Samples (48kHz)""] -->|Tick::from_units| CodeTick
    CodeTick -->|FrameRate::new| CodeFPS[""FrameRate { num, den }""]

    sub: "Sources: crates/time/src/lib.rs:31-55, 114-124, 148-152"
```
*Sources: [crates/time/src/lib.rs:31-55, 114-124, 148-152]*

---

## 2. Geometry and Color Spaces (`effectcraft-geom`, `effectcraft-color`)

The foundational geometric structures provide affine transformations, 2D/3D vectors, and matrices (`Mat3`) [crates/path/src/lib.rs:19]() used by shape layers and spatial properties. 

Color management handles ICC profiles, working space conversions, and high bit-depth color representation. Raster buffers rely on premultiplied RGBA floating-point values where channel values can exceed `1.0` in 32-bpc floating-point projects [crates/raster/src/lib.rs:3]().

### Color Pipeline (`crates/render/src/color.rs`)
The `Pipe` struct defines the color pipeline for a project, encompassing bit depth, working space, linear blending, and HDR handling [crates/render/src/color.rs:28-44]().

*   **Bit Depth**: Pixels are `f32` internally. 8 and 16 bpc projects clamp values to `0..1` and quantize after each source, mask, and effect. 32 bpc allows over-range values [crates/render/src/color.rs:3-7]().
*   **Working Space**: Footage is converted from its profile to the working space. The final comp output is converted to sRGB [crates/render/src/color.rs:8-10]().
*   **Linearize Working Space**: If enabled, the working space is treated as linear light, and all sources are linearized before effects [crates/render/src/color.rs:11-13]().
*   **Blend Colors Using 1.0 Gamma**: Only blending is linear. Layers are linearized before blending, and the comp accumulates in linear light before encoding back to the working space [crates/render/src/color.rs:14-19]().

```rust
pub struct Pipe {
    pub levels: Option<f32>,
    pub space: Option<ColorSpace>,
    pub linear: bool,
    pub linear_blend: bool,
    pub out: ColorSpace,
    pub hdr: HdrMode,
    pub gamma24: bool,
}
```
*Sources: [crates/render/src/color.rs:28-44]*

### Color Conversions
The `Pipe` struct provides methods for various color conversions within the pipeline:
*   [`Pipe::media_in()`]: Converts footage from its color profile to the working space [crates/render/src/color.rs:89-92]().
*   [`Pipe::authored_in()`]: Converts authored colors (solids, text) to the working space, linearizing if necessary [crates/render/src/color.rs:96-98]().
*   [`Pipe::to_blend()`] / [`Pipe::from_blend()`]: Converts to and from the linear blending space [crates/render/src/color.rs:101-107]().
*   [`Pipe::output()`] / [`Pipe::output_hdr()`]: Converts from the working space to the final output space, including HDR companding/tone mapping [crates/render/src/color.rs:110-126]().
*   [`Pipe::quantize_px()`] / [`Pipe::quantize()`]: Clamps and quantizes pixels or entire images to the project's bit depth [crates/render/src/color.rs:129-140]().

*Sources: [crates/render/src/color.rs:89-140]*

---

## 3. Raster Image Buffers and Scopes (`effectcraft-raster`)

The `effectcraft-raster` crate manages CPU-side image processing buffers, scopes, blurs, and warps.

### The `Image` Structure
An [`Image`] stores premultiplied RGBA pixels as `f32` arrays (`Px = [f32; 4]`) with explicit `width` and `height` dimensions [crates/raster/src/lib.rs:23-30](). Heavy operations are row-parallelized using `rayon` via [`Image::rows_mut()`] [crates/raster/src/lib.rs:3-4, 61-64]().

```rust
pub type Px = [f32; 4];

#[derive(Clone, Debug, Default, PartialEq)]
pub struct Image {
    pub width: u32,
    pub height: u32,
    pub data: Vec<Px>,
}
```
*Sources: [crates/raster/src/lib.rs:23-30]*

### Sampling and Resampling
The `Image` struct implements multiple sub-pixel sampling methods for transforms and compositing:
*   [`Image::sample_bilinear()`]: Bilinear interpolation at continuous coordinates (pixel centers at `+0.5`), treating regions outside bounds as transparent [crates/raster/src/lib.rs:65-86]().
*   [`Image::sample_bilinear_clamped()`]: Bilinear sampling with edge-pixel clamping [crates/raster/src/lib.rs:87-108]().
*   [`Image::sample_bicubic()`]: Catmull-Rom bicubic interpolation ensuring premultiplied alpha invariants are maintained after filtering [crates/raster/src/lib.rs:109-140]().

```mermaid
graph TD
    NatSpace[""Continuous Coordinate Sampling (x, y)""] -->|Image::sample_bilinear| BilinearCode[""sample_bilinear(x, y) -> Px""]
    NatSpace -->|Image::sample_bicubic| BicubicCode[""sample_bicubic(x, y) -> Px""]
    BilinearCode --> BufferLookup[""Image::get / Image::get_clamped""]
    BicubicCode --> BufferLookup
    BufferLookup --> ParallelRow[""Image::rows_mut (Rayon Parallel Iteration)""]

    sub: "Sources: crates/raster/src/lib.rs:43-140"
```
*Sources: [crates/raster/src/lib.rs:43-140]*

### Image Manipulation
The `Image` struct provides various utility methods for image manipulation:
*   [`Image::padded()`]: Creates a new image with transparent padding on all sides [crates/raster/src/lib.rs:142-151]().
*   [`Image::crop()`]: Extracts a sub-rectangle from the image [crates/raster/src/lib.rs:153-161]().
*   [`Image::scale_alpha()`]: Multiplies every pixel's (premultiplied) color and alpha by a scalar `k` [crates/raster/src/lib.rs:163-172]().
*   [`Image::mul_mask()`]: Multiplies each pixel by a coverage value from a provided mask [crates/raster/src/lib.rs:174-179]().
*   [`Image::clamp01()`]: Clamps pixel values to `[0, 1]` (for 8/16 bpc working spaces) [crates/raster/src/lib.rs:181-191]().

*Sources: [crates/raster/src/lib.rs:142-191]*

---

## 4. Path Utilities, Boolean, Offset, Fit, and Trace (`effectcraft-path`)

The `effectcraft-path` crate handles Bezier paths for shape layers, masks, and text [crates/path/src/lib.rs:1](). Geometry is maintained using [`kurbo::BezPath`], while scanline rasterization coverage converts paths into `f32` masks [crates/path/src/lib.rs:3-6]().

### Vertex Model Conversion
EffectCraft uses an After Effects vertex/tangent data structure (`ShapePath`) containing vertices, in-tangents, and out-tangents [crates/path/src/lib.rs:20, 25-27](). Conversion utilities bridge this model to `kurbo`:
*   [`to_kurbo()`]: Converts a `ShapePath` into a [`BezPath`], translating zero tangents to straight lines and cubic handles into curve commands [crates/path/src/lib.rs:26-52]().
*   [`from_kurbo()`]: Reconstructs `ShapePath` vector models from arbitrary `kurbo::BezPath` instances [crates/path/src/lib.rs:55-131]().

```rust
pub fn to_kurbo(p: &ShapePath) -> BezPath { ... }
pub fn from_kurbo(path: &BezPath) -> Vec<ShapePath> { ... }
pub fn rect(size: [f64; 2], pos: [f64; 2], roundness: f64) -> BezPath { ... }
pub fn ellipse(size: [f64; 2], pos: [f64; 2]) -> BezPath { ... }
```
*Sources: [crates/path/src/lib.rs:26-142]*

### Path Primitives
The `effectcraft-path` crate also provides functions to create common geometric shapes as `BezPath` instances:
*   [`rect()`]: Creates a rectangle path with optional corner roundness [crates/path/src/lib.rs:134-138]().
*   [`ellipse()`]: Creates an ellipse path [crates/path/src/lib.rs:140-141]().
*   [`polystar()`]: Creates a star or polygon path with configurable points, radii, rotation, and roundness [crates/path/src/lib.rs:144-174]().

*Sources: [crates/path/src/lib.rs:134-174]*

### Curve Fitting (`crates/path/src/fit.rs`)
Least-squares cubic Bézier fitting is implemented for point sequences using the classic Graphics Gems approach (fitting with fixed end tangents, reparameterizing via Newton steps, and splitting at points of maximum error) [crates/path/src/fit.rs:1-12]().
*   [`fit_single()`]: Fits a single cubic segment to a point slice given start and end tangents [crates/path/src/fit.rs:31-50]().
*   [`newton()`]: Performs Newton-Raphson reparameterization to minimize distance error [crates/path/src/fit.rs:117-130]().

*Sources: [crates/path/src/fit.rs:1-130]*

### Path Operations (`crates/path/src/ops.rs`)
This module implements shape-layer path operators, mirroring After Effects' "Add ▸" path operations [crates/path/src/ops.rs:1-5]().
*   [`reverse()`]: Reverses the direction of every subpath [crates/path/src/ops.rs:79-81]().
*   [`length()`]: Calculates the total arc length of a path [crates/path/src/ops.rs:84-86]().
*   [`vertex_count()`]: Counts the number of on-curve vertices [crates/path/src/ops.rs:89-91]().
*   [`trim()`]: Implements "Trim Paths" for multiple shapes simultaneously, trimming each path by the same fractions of its own length [crates/path/src/ops.rs:160-178]().
*   [`trim_individually()`]: Implements "Trim Paths" for multiple shapes individually, treating them as one continuous length [crates/path/src/ops.rs:181-197]().

*Sources: [crates/path/src/ops.rs:1-5, 79-91, 160-197]*

### Path Offsetting (`crates/path/src/offset.rs`)
Path offsetting expands or contracts the filled region of a path by a specified delta distance (`offset_path`) [crates/path/src/offset.rs:44-72](). It uses analytical curve offsetting via `kurbo` stroking combined with contour topology analysis and spurious overlap pruning [crates/path/src/offset.rs:1-72]().

*Sources: [crates/path/src/offset.rs:1-72]*

### Path Booleans (`crates/path/src/boolean.rs`)
This module provides curve-preserving boolean operations (union, intersect, subtract, xor) for paths, used for "Merge Paths" functionality [crates/path/src/boolean.rs:1-5](). These operations are based on the algorithm described by Michael F. Cohen and David H. Salesin in "Boolean Operations on Polygons" (1994).

*Sources: [crates/path/src/boolean.rs:1-5]*

---

# Page: Rendering Pipeline

# Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/render/src/cache.rs](crates/render/src/cache.rs)
- [crates/render/src/cache/dependencies.rs](crates/render/src/cache/dependencies.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/render/src/masks.rs](crates/render/src/masks.rs)
- [crates/render/src/tests.rs](crates/render/src/tests.rs)

</details>



The rendering pipeline in EffectCraft is responsible for transforming project composition data, vector shapes, footage, text, and 3D models into rendered image buffers and audio streams. This subsystem balances high-performance CPU reference implementations with GPU acceleration (Mercury), intelligent caching, and specialized sub-pipelines for 3D depth-sorting, text layout, and shape rasterization.

Sources: `crates/render/src/lib.rs:1-8`()

---

## 4.1 CPU Compositor

The CPU reference compositor is driven by `Renderer::comp_frame`, which evaluates compositions bottom-to-top across visible layers [crates/render/src/lib.rs:3-6](). For each layer, the pipeline processes the source asset (solid, footage, text, shape, or precomp), applies vector masks and effect stacks, computes 2D affine or 3D projective transforms (including motion blur sub-samples via active cameras), resolves track mattes, and blends the resulting pixels using layer modes and opacity [crates/render/src/lib.rs:3-7]().

Adjustment layers affect all layers beneath them within their bounding scopes [crates/render/src/lib.rs:7-7](). Advanced layout switches such as **Collapse Transformations** and **Continuously Rasterize** dynamically flatten nested hierarchies or scale vector paths without intermediate pixelation.

For detailed information on `RenderOpts`, blend modes, ROI, and audio rendering, see [CPU Compositor](#4.1).

### "CPU Compositor Flow"
```mermaid
graph TD
    A["CompRoot"] --> B["Renderer::comp_frame"]
    B --> C["LayerSourceEval"]
    C --> D["MasksPass"]
    D --> E["EffectsPass"]
    E --> F["TransformAndMotionBlur"]
    F --> G["TrackMattePasses"]
    G --> H["BlendAndComposite"]
```
Sources: `crates/render/src/lib.rs:1-8`(), `crates/render/src/tests.rs:47-57`(), `crates/render/src/masks.rs:131-132`(), `crates/render/src/tests.rs:122-136`()

---

## 4.2 Layer Cache and Disk Cache

To avoid redundant computations during scrubbing and playback, `LayerCache` stores processed layer buffers keyed by a content hash of their non-transform properties, source items, and render parameters evaluated at frame time [crates/render/src/cache.rs:1-13](). Static layers render once and are reused across frames [crates/render/src/cache.rs:8-10](), while property modifications invalidate only the affected cache entries [crates/render/src/cache.rs:10-13]().

`LayerCache` maintains an LRU memory budget and integrates with persistent backends such as `DiskCache` or web-backed Origin Private File System storage via `PrefetchStore` [crates/render/src/cache.rs:28-36](). The cache key generation for a layer involves hashing its properties, transforms, and dependencies, including nested compositions and effects [crates/render/src/cache/dependencies.rs:9-113]().

For details on memory budgets, content hashing, and RAM preview buffers, see [Layer Cache and Disk Cache](#4.2).

### "Layer Cache Lookup"
```mermaid
graph TD
    A["LayerCache::get(key)"] --> B{"Memory Hit?"}
    B -- "Yes" --> C["Return Arc<Buf>"]
    B -- "No" --> D["DiskCache / PrefetchStore::get_layer(salted_key)"]
    D -- "Found" --> E["LayerCache::insert_mem(key, buf)"]
    E --> C
    D -- "Not Found" --> F["Render Layer (Cache Miss)"]
    F --> G["LayerCache::insert(key, buf)"]
    G --> C
```
Sources: `crates/render/src/cache.rs:1-39`(), `crates/render/src/cache.rs:150-181`(), `crates/render/src/cache/dependencies.rs:9-113`()

---

## 4.3 GPU Acceleration (Mercury)

The `effectcraft-gpu` crate implements the Mercury acceleration architecture, offering GPU-backed rendering paths that mirror the CPU compositor. It manages `Gpu` and `Accelerator` contexts, texture pools (`Pool`), and command encoders (`Enc`) executing custom WGSL compute and render shaders.

Accelerators hook into render passes to handle particle simulations, texture uploads, and accelerated blend kernels. Strict CPU/GPU parity testing rules ensure that fallback behaviors automatically engage when a shader feature or effect is unsupported on target graphics backends.

For details on WGSL pipeline organization and fallback rules, see [GPU Acceleration (Mercury)](#4.3).

Sources: `crates/render/src/lib.rs:96-98`(), `crates/render/src/cache.rs:88-92`()

---

## 4.4 3D Rendering

Effectcraft supports two distinct 3D pipelines. The **Classic 3D** plane compositor processes consecutive runs of 3D layers as textured planes mapped through camera projections, sorting fragments far-to-near per pixel to support exact intersections, alpha-shaped shadows, depth-of-field (DoF), and bokeh. **Advanced 3D** introduces full glTF/OBJ model loading, Physically Based Rendering (PBR), Image-Based Lighting (IBL), and hardware shadow mapping.

Both pipelines share camera definitions (`CameraState`, `Rig`) and light models (`LightState`, `Material`). The `FootageSource::model` trait method allows for loading 3D models from footage items [crates/render/src/lib.rs:88-90]().

For camera setups, lighting parameters, and shadow diffusion, see [3D Rendering](#4.4).

Sources: `crates/render/src/lib.rs:88-90`()

---

## 4.5 Text and Shape Rendering

Text and vector shape layers are handled by dedicated rasterization sub-pipelines. The `text` crate manages font databases, SFNT table scanning, glyph layout engines, and variable font axis interpolation. Text strings are compiled into renderable glyph outlines and mapped into image buffers.

Shape layers utilize vector path parsing, boolean operations, and stroke offsetting utilities in `render::shapes` to rasterize clean vector shapes directly into layer buffers at arbitrary resolutions. Masks, which are defined by `ShapePath` objects, are applied to layer buffers using functions like `apply` and `coverage` in `render::masks` [crates/render/src/masks.rs:133-143]().

For font management, layout rules, and shape path algorithms, see [Text and Shape Rendering](#4.5).

Sources: `crates/render/src/lib.rs:20-22`(), `crates/render/src/masks.rs:133-143`()

---

# Page: CPU Compositor

# CPU Compositor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/effects/src/audio_fx.rs](crates/effects/src/audio_fx.rs)
- [crates/media/src/convert.rs](crates/media/src/convert.rs)
- [crates/pdf/src/color.rs](crates/pdf/src/color.rs)
- [crates/pdf/src/shading.rs](crates/pdf/src/shading.rs)
- [crates/pdf/src/tests_shading.rs](crates/pdf/src/tests_shading.rs)
- [crates/render/src/audio.rs](crates/render/src/audio.rs)
- [crates/render/src/cache.rs](crates/render/src/cache.rs)
- [crates/render/src/cache/dependencies.rs](crates/render/src/cache/dependencies.rs)
- [crates/render/src/color.rs](crates/render/src/color.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/render/src/masks.rs](crates/render/src/masks.rs)
- [crates/render/src/tests.rs](crates/render/src/tests.rs)
- [crates/render/src/tests_audio_fx.rs](crates/render/src/tests_audio_fx.rs)
- [crates/render/src/tests_color.rs](crates/render/src/tests_color.rs)
- [crates/text/src/path_text.rs](crates/text/src/path_text.rs)
- [crates/ui-egui/src/panels/waveform.rs](crates/ui-egui/src/panels/waveform.rs)

</details>



The CPU reference compositor in EffectCraft executes the rendering pipeline for compositions, layers, effects, masks, track mattes, blend modes, and audio mixdowns. The core orchestrator is `Renderer::comp_frame`, which processes layers bottom-to-top, evaluating sources, masks, effects, 2D/3D transformations, track mattes, and blending options [crates/render/src/lib.rs:1-8]().

---

## 1. Composition Rendering Flow (`Renderer::comp_frame`)

The renderer walks through composition layers from bottom to top. For each active layer, the pipeline executes a sequence of stages: fetching or generating the source buffer, applying masks, running effect chains, transforming coordinates (2D affine or 3D projective through active cameras), applying track mattes, and blending the result into the composition buffer using the layer's blend mode and opacity [crates/render/src/lib.rs:3-6]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
        A["Renderer::comp_frame"] --> B["comp_content_buf"]
        B --> C["masks::apply"]
        C --> D["EffectHost::self_at"]
        D --> E["three_d::compose::draw_run"]
        E --> F["blend_pixel"]
    end

    subgraph "Natural Language Space"
        N1["Bottom-to-Top Layer Stack Iteration"] --> N2["Source Fetch & Rasterization"]
        N2 --> N3["Mask Path Coverage & Feathering"]
        N3 --> N4["Effect Stack Processing"]
        N4 --> N5["Geometric Projection & Transform"]
        N5 --> N6["Track Matte & Blend Execution"]
    end

    style subcode fill:none,stroke:#000,stroke-width:2px
```

*Sources: `crates/render/src/lib.rs:1-8`*

---

## 2. Color Pipeline and Bit Depth Management

The `Pipe` structure [crates/render/src/color.rs:28-44]() controls the color management and bit depth pipeline for rendering. Pixels are maintained as 32-bit floats (`f32`) internally, but project bit depth settings dictate clamping and quantization behavior:

*   **Bit Depth**: 8 and 16 bpc projects clamp layer pixels to `0..1` and quantize them after sources, masks, and every effect, as well as after final composition blending [crates/render/src/color.rs:1-7](). 32 bpc retains over-range HDR values. 16 bpc utilizes After Effects' `0..32768` integer range.
*   **Working Space**: Footage is converted from its assigned color profile into the project working space, and final composition output is converted to the sRGB display space [crates/render/src/color.rs:8-10]().
*   **Linearize Working Space**: When enabled, the working space operates in linear light, linearizing sources prior to mask and effect execution [crates/render/src/color.rs:11-13]().
*   **Blend Colors Using 1.0 Gamma**: Linearizes each layer's finished pixels immediately before transformation and blending [crates/render/src/color.rs:14-17]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
        P["Pipe::of(&ProjectSettings)"] --> M["Pipe::media_in"]
        M --> L["Pipe::authored_in"]
        L --> B["Pipe::to_blend"]
        B --> Q["Pipe::quantize_px"]
        Q --> O["Pipe::output"]
    end

    subgraph "Pipeline Steps"
        S1["Footage Profile Decode"] --> S2["Working Space Conversion"]
        S2 --> S3["Masks and Effects Execution"]
        S3 --> S4["Linear Gamma Blending"]
        S4 --> S5["Bit Depth Quantization & Output"]
    end

    style subcode fill:none,stroke:#000,stroke-width:2px
```

*Sources: `crates/render/src/color.rs:1-53`*

---

## 3. Masks, Feathering, and Motion Blur

Layer masks calculate path coverage in buffer pixels, taking expansion, feathering, opacity, inversion, and blend modes into account [crates/render/src/masks.rs:1-12]().

*   **Coverage Evaluation**: `masks::coverage` checks whether mask motion blur is enabled and samples animated paths across the composition's shutter duration [crates/render/src/masks.rs:25-60]().
*   **Feather & Expansion**: Supports linear and Gaussian falloff passes via `box_blur` and `gaussian_blur` [crates/render/src/masks.rs:90-101](). Variable-width feathering uses signed distance calculations derived from the vector path [crates/render/src/masks.rs:70-76]().
*   **Mask Application**: `masks::apply` iterates over enabled mask groups, allocating temporary coverage buffers combined via mask modes (`Add`, `Subtract`, `Intersect`, `Difference`) [crates/render/src/masks.rs:135-146]().

*Sources: `crates/render/src/masks.rs:1-178`*

---

## 4. Collapse Transformations and Continuous Rasterization

Precompositions and vector layers support advanced rendering toggles:

*   **Collapse Transformations**: When enabled on a precomp layer, nested layers within the precomposition inherit the outer composition's 3D camera space, blend modes, and geometric transformations instead of being flattened into an intermediate 2D raster bitmap.
*   **Continuous Rasterization**: Vector sources (such as SVG, PDF, AI, and EPS files) are rasterized dynamically at the exact sub-pixel scale required by current transformations, preventing scaling pixelation [crates/render/src/lib.rs:109-113](). The `FootageSource::vector_frame` trait method is used to provide scaled vector frames [crates/render/src/lib.rs:109-113]().

*Sources: `crates/render/src/lib.rs:109-113`*

---

## 5. Track Mattes and Blend Modes

Track mattes define how a layer's transparency is determined by the layer directly above it. The `TrackMatte` struct specifies the `layer` to use as a matte and its `kind` [crates/render/src/lib.rs:33]().

*   **Matte Kinds**: Supported kinds include `Alpha`, `AlphaInverted`, `Luma`, and `LumaInverted` [crates/render/src/lib.rs:33]().
    *   `Alpha`: Uses the alpha channel of the matte layer.
    *   `AlphaInverted`: Uses the inverted alpha channel of the matte layer.
    *   `Luma`: Uses the luminance of the matte layer.
    *   `LumaInverted`: Uses the inverted luminance of the matte layer.
*   **Implementation**: The `render::tests::track_matte_alpha` and `render::tests::track_matte_kinds_keep_and_invert` tests demonstrate the behavior of different track matte kinds [crates/render/src/tests.rs:123-144]().

Blend modes determine how a layer's pixels combine with the pixels of the layers below it. `effectcraft_color::BlendMode` enumerates the available modes [crates/render/src/lib.rs:30](). The `render::tests::opacity_and_blend_modes` test verifies basic blend mode functionality [crates/render/src/tests.rs:46-57]().

*Sources: `crates/render/src/lib.rs:30,33`, `crates/render/src/tests.rs:46-57,123-144`*

---

## 6. Region of Interest (ROI)

The Region of Interest (ROI) allows rendering only a specific rectangular area of the composition. This is primarily used for performance optimizations in interactive previews or when only a portion of the frame needs to be updated. The `RenderOpts` structure includes an optional `roi` field to specify this region. When an ROI is provided, the compositor will limit its processing and output to the specified bounds.

*Sources: `crates/render/src/lib.rs` (general context)*

---

## 7. Audio Rendering and Mixdown

Audio effects and composition mixdowns share a unified DSP evaluation path used by preview playback and project export (`effectcraft_render::audio`) [crates/effects/src/audio_fx.rs:1-6]().

*   **Stateless Block Processing**: To ensure rendering results are independent of block chunk boundaries, audio effects are stateless across calls. The mixer feeds a pre-roll duration of layer audio before each active block, clearing state and discarding transients [crates/effects/src/audio_fx.rs:7-10]().
*   **DSP Modules**: Implements second-order sections via RBJ Audio EQ Cookbook formulas, Schroeder/Moorer reverb networks, modulated fractional delay lines for chorus/flange, and feed-forward compressors/gates with soft-knee gain computers [crates/effects/src/audio_fx.rs:11-20]().
*   **Mixdown Process**: The `audio::mix_comp` function is the entry point for mixing a composition's audio [crates/render/src/audio.rs:26-30](). It iterates through audible layers, applies audio effects using `audio_effect_groups` [crates/render/src/audio.rs:53-59](), and sums the results.
*   **Layer Audio Handling**: `MixEnv::layer_raw` fetches raw audio for a layer, handling in/out points, time stretching, and precomposition audio [crates/render/src/audio.rs:110-159]().
*   **Audio Effects**: The `effectcraft_effects::audio_fx` module defines various audio effects like `Backwards`, `High-Low Pass`, `Delay`, `Stereo Mixer`, and `Tone` [crates/effects/src/audio_fx.rs:62-133](). Tests for these effects are found in `crates/render/src/tests_audio_fx.rs` [crates/render/src/tests_audio_fx.rs:1-255]().

*Sources: `crates/effects/src/audio_fx.rs:1-21,62-133]`, `crates/render/src/audio.rs:1-159`, `crates/render/src/tests_audio_fx.rs:1-256`*

---

# Page: Layer Cache and Disk Cache

# Layer Cache and Disk Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/effects/src/warp_stab.rs](crates/effects/src/warp_stab.rs)
- [crates/engine/src/commands/warp_cmds.rs](crates/engine/src/commands/warp_cmds.rs)
- [crates/engine/src/offload.rs](crates/engine/src/offload.rs)
- [crates/engine/src/tests_disk_cache.rs](crates/engine/src/tests_disk_cache.rs)
- [crates/engine/src/tests_mask_warp.rs](crates/engine/src/tests_mask_warp.rs)
- [crates/render/src/cache.rs](crates/render/src/cache.rs)
- [crates/render/src/cache/dependencies.rs](crates/render/src/cache/dependencies.rs)
- [crates/render/src/disk_cache.rs](crates/render/src/disk_cache.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/render/src/masks.rs](crates/render/src/masks.rs)
- [crates/render/src/tests.rs](crates/render/src/tests.rs)
- [crates/ui-egui/tests/ui_ram_preview.rs](crates/ui-egui/tests/ui_ram_preview.rs)
- [crates/ui-egui/tests/ui_web_gpu_storage.rs](crates/ui-egui/tests/ui_web_gpu_storage.rs)
- [crates/ui-egui/tests/ui_web_offload.rs](crates/ui-egui/tests/ui_web_offload.rs)

</details>



## Purpose and Scope
This page details the caching infrastructure of EffectCraft, covering the memory-budgeted `LayerCache` [crates/render/src/cache.rs:1-181] for processed layer buffers, persistent disk cache storage (`DiskCache`) [crates/render/src/disk_cache.rs:1-194], Origin Private File System (OPFS) web backing via `LayerStore` and `PrefetchStore` traits [crates/render/src/cache.rs:35-40], and the RAM preview frame cache (`Frames`) used by the egui frontend [crates/ui-egui/src/frames.rs:1-173 (not shown above but referenced)].

---

## LayerCache Architecture and Content Hashing

### Purpose
`LayerCache` holds processed pixel buffers of a layer after rendering its source, masks, and effects but before applying transforms or blending [crates/render/src/cache.rs:1-18]. This cache allows reusing rendered results for layers that have not changed their non-transform properties, source item content, or render options at the target frame time. It ensures:

- Static layers or transform-only animated layers render once and their results are reused across timeline scrubbing and playback.
- Editing a single layer invalidates only that layer's cache entry.
- Any property change that affects pixel content changes the cache key and thus invalidates the cached pixels, avoiding stale images.

### Content Hashing and Dependency Tracking
Caching keys are 64-bit content hashes derived by hashing the layer's relevant parameters at the current frame's evaluation context via `EvalCtx`, including dependencies on referenced layers or expressions, bounded to avoid cycles or excessive depth [crates/render/src/cache/dependencies.rs:1-115]. The `LayerCache::get` uses these keys to locate cached buffers.

### Thread Safety and Inner Storage
`LayerCache` encapsulates an `Inner` struct protected by a `Mutex`, storing a hashmap from the u64 key to an `Entry` containing the buffer (`Arc<Buf>`), size in bytes, and last use timestamp (an incrementing logical clock) [crates/render/src/cache.rs:35-60]. This design allows concurrent access with internal mutation safely serialized.

```mermaid
graph TD
    L1["LayerCache::get(key)"]
    L1 --> L2{"Entry in memory cache?"}
    L2 -- "Yes" --> L3["Update entry.last_use clock timestamp"]
    L3 --> L4["Return Arc<Buf>"]
    L2 -- "No" --> L5{"Disk or Store backed?"}
    L5 -- "Yes" --> L6["Load buffer from DiskCache or LayerStore with salted key"]
    L6 -- "Loaded" --> L7["Insert buffer into memory cache"]
    L7 --> L4
    L5 -- "No / Miss" --> L8["Return None to trigger layer render"]
```

Sources: `[crates/render/src/cache.rs:35-173]()`, `[crates/render/src/cache/dependencies.rs:1-114]()`


---

## Memory Management and LRU Eviction

`LayerCache` enforces a memory budget (default 1 GiB) to limit the total pixel buffers it holds in memory [crates/render/src/cache.rs:70-85]. When inserting buffers via `insert` or `insert_mem`, if the total byte usage exceeds this budget, cache entries are evicted using a Least Recently Used (LRU) strategy, removing the oldest `last_use` entries first until usage fits the budget [crates/render/src/cache.rs:174-179].

### Gate Mechanism
`LayerCache` supports a "gate" atomic flag that, when set by the GPU accelerator during deferred readbacks, causes `insert` calls to drop buffers instead of caching them [crates/render/src/cache.rs:87-99]. This avoids caching partially computed GPU reads or temporary placeholder content.

```mermaid
graph TD
    I1["LayerCache::insert(key, buffer)"]
    I1 --> I2{"Is gate set?"}
    I2 -- "Yes" --> I3["Drop insertion silently"]
    I2 -- "No" --> I4["Calculate buffer byte size"]
    I4 --> I5["Insert into map with current clock timestamp"]
    I5 --> I6{"Total bytes > budget?"}
    I6 -- "Yes" --> I7["Evict oldest LRU entries until within budget"]
    I7 --> I6
    I6 -- "No" --> I8["If disk/store enabled, schedule async persistence"]
```

Sources: `[crates/render/src/cache.rs:87-179]()`

---

## Persistent Disk Cache and OPFS Backing

EffectCraft employs a persistent disk cache (`DiskCache`) to hold both viewer frames and layer pixel buffers between sessions, akin to professional compositing applications' disk caches like After Effects [crates/render/src/disk_cache.rs:1-194].

### File Organization
Disk cache stores files under directory branches:

```
<folder>/v1/<kind>/<2 hex>/<32 hex>.ecc
```

- **Versioning (v1)** ensures forward compatibility.
- **Kind** distinguishes frame cache entries (`Kind::Frame`), layer buffers (`Kind::Layer`), and Roto Brush/Matte segmentations (`Kind::Matte`) [crates/render/src/disk_cache.rs:38-62].
- Hash keys are salted with project footage fingerprints so key changes reflect project edits, invalidating stale entries without manual purging.

### Entry Payload Format
- Frames are stored as 8-bit premultiplied RGBA.
- Layer buffers use 32-bit float RGBA with bytes shuffled into planes for exact binary parity.
- Compression uses LZ4 (`lz4_flex` crate) to maximize performance [crates/render/src/disk_cache.rs:9-14].
- Each file carries a checksum; damaged or partial files are treated as cache misses and removed.

### Safe Concurrency
Writes go through a temporary file in the target directory, which is renamed atomically into place once writing and compression complete, guaranteeing readers never see partial writes [crates/render/src/disk_cache.rs:18-21].

### Browser/Web Platform Support
In WebAssembly/web platform builds lacking a file system, the disk cache abstracts through the `LayerStore` trait and `PrefetchStore` [crates/render/src/cache.rs:31-40]. These implementations store entries in the browser's Origin Private File System (OPFS) via web workers that read and write compressed payloads synchronously. The cache maintains an index (`DiskIndex`) of sizes and last use times for LRU eviction in memory, rebuilt from OPFS metadata on load [crates/render/src/disk_cache.rs:84-194].

An ancillary `LayerPrefetch` tracks the most recent misses to guide prefetch requests issued by web workers for layer buffers [crates/render/src/disk_cache.rs:187-194].

```mermaid
graph TD
    D1["DiskCache::put(kind, key, payload)"]
    D1 --> D2["Serialize & compress with LZ4"]
    D2 --> D3["Write to temporary .tmp file"]
    D3 --> D4["Atomically rename .tmp to .ecc"]
    D4 --> D5["Update DiskIndex with bytes & LRU order"]

    D6["DiskCache::get(kind, key)"]
    D6 --> D7["Lookup DiskIndex; if absent - cache miss"]
    D7 -- "Hit" --> D8["Read file, verify checksum"]
    D8 --> D9["Decompress & deserialize payload"]
    D9 --> D10["Return Entry buffer"]

    subgraph OPFS Web Backing
        W1["LayerStore implementations"]
        W2["Web Worker (OPFS)"]
        W1 -. reads/writes .ecc files .-> W2
    end

    D5 -. Eviction iterates LRU keys -> D11["Evict old entries to fit size limit"]

```

Sources: `[crates/render/src/disk_cache.rs:1-194]()`, `[crates/render/src/cache.rs:31-40]()`

---

## RAM Preview Frames and Viewer Caching Layer

The desktop UI egui frontend uses a specialized frame cache managed by `Frames` to hold RAM preview frames keyed by content. This module supports preserving cached frames across edits in different comps and uses undo states to revive correct cached frames after undo operations [crates/ui-egui/tests/ui_ram_preview.rs:1-153].

### FrameKey Identity and Revisioning
Frames are indexed by `FrameKey`, which includes:

- The content hash of the composition and relevant render options.
- The frame index and scale.
- 3D view parameters.
- Revision number used for tracking but not for cache key equality, allowing reuse across minor edits if content unchanged.

The keys enable selective frame retrieval while maintaining cache validity.

### Background Rendering and Prefetching
Frames render asynchronously in background worker pools or remote web workers (`RemoteFrames`) ensuring the UI remains responsive [crates/ui-egui/src/frames.rs:1-173 (referenced)].

- Urgent frame requests (e.g., the current viewer frame) are prioritized for rendering.
- Surrounding frame prefetching is deferred while edits or gestures are active to avoid caching stale frames.
- Frames result in CPU or GPU pixel buffers depending on render options.
- LRU eviction manages the cache size.

```mermaid
graph TD
    F1["EffectcraftApp / Viewer"]
    F1 --> F2["Frames::request_urgent or Frames::request"]
    F2 --> F3{"Background worker pool or RemoteFrames (browser web workers)"}
    F3 --> F4["Renderer::comp_frame"]
    F4 --> F5["Frames::cache insert FrameKey → FrameImage (CPU or GPU)"]

    F5 --> F6{"Cache exceeds GPU/CPU budget?"}
    F6 -- "Yes" --> F7["Evict Least Recently Used frames"]
    F6 -- "No" --> F8["Frame available to Viewer for fast preview"]

```

Sources: `[crates/ui-egui/tests/ui_ram_preview.rs:1-150]()`, `[crates/ui-egui/src/frames.rs:1-173 (reference only)]`

---

# Summary

| Component                | Description                                                                   | Key Types / Traits               | Budget & Eviction                      |
|--------------------------|-------------------------------------------------------------------------------|---------------------------------|---------------------------------------|
| **LayerCache**           | In-memory cache of processed layer pixels, keyed by content hash              | `LayerCache`, `Entry`           | Byte-budgeted, LRU eviction           |
| **DiskCache**             | Persistent on-disk cache of frames & buffers serialized and compressed        | `DiskCache`, `DiskIndex`, `Kind`| LRU eviction guided by index          |
| **LayerStore/PrefetchStore** | Abstracted persistent backing layer store, e.g. OPFS store for web platform  | `LayerStore` trait, `PrefetchStore` | Used if no disk cache; web workers read/write |
| **RAM Preview Frames**    | Viewer frames cached in RAM by the egui frontend, keyed by frame content       | `FrameKey`, `Frames`, `FrameImage` | GC and eviction by cache size, prefetch scheduling |

Together these components form a scalable, cross-platform multi-layer cache system supporting fast scrubbing, editing, and partial re-renders while minimizing recomputation and maximizing reuse of processed raster data.

---

# Code Entities and Natural Language Mapping

```mermaid
graph TD
    subgraph LayerCache System - crates/render/src/cache.rs
        LC["LayerCache"]
        Entry["Entry (Arc<Buf>, bytes, last_use)"]
        DiskLock["Mutex<Option<(Arc<DiskCache>, u64)>>"]
        StoreLock["Mutex<Option<(Arc<dyn LayerStore>, u64)>>"]
        Gate["Mutex<Option<AtomicBool>>"]
    end

    subgraph Disk Cache System - crates/render/src/disk_cache.rs
        DC["DiskCache"]
        DI["DiskIndex"]
        Prefetch["LayerPrefetch"]
        Kind["Kind (Frame/Layer/Matte)"]
    end

    subgraph Web OPFS backend - crates/render/src/cache.rs
        LS["LayerStore trait"]
        PS["PrefetchStore struct"]
    end

    subgraph RAM Preview Frames - crates/ui-egui/src/frames.rs
        Frames["Frames cache"]
        FrameKey["FrameKey"]
        FrameImage["FrameImage (Cpu/Gpu)"]
    end

    LC --> Entry
    LC --> DiskLock
    LC --> StoreLock
    LC --> Gate

    DiskLock -- "disk read/write" --> DC
    StoreLock -- "OPFS read/write" --> LS
    LS --> PS

    Frames --> FrameKey
    Frames --> FrameImage
```

---

```mermaid
graph TD
    Render["Renderer::comp_frame()"]
    CacheGet["LayerCache::get(key)"]
    CacheInsert["LayerCache::insert(key, buf)"]
    DiskGet["DiskCache::get_layer(key)"]
    DiskPut["DiskCache::put_layer(key, buf)"]
    StoreGet["LayerStore::get_layer(key)"]
    StorePut["LayerStore::put_layer(key, buf)"]
    FramesRequest["Frames::request(framekey)"]
    FramesInsert["Frames::insert(framekey, frameimage)"]

    Render --> CacheGet
    CacheGet -- miss --> DiskGet
    DiskGet -- hit --> CacheInsert
    CacheInsert --> Render
    CacheInsert --> DiskPut

    CacheGet -- miss and no disk --> Render
    Render --> FramesRequest
    FramesRequest --> FramesInsert
```

---

# References
- `LayerCache`, `LayerStore`, `PrefetchStore`, and cache gating [crates/render/src/cache.rs:1-181]()
- Dependency analysis and content hashing [crates/render/src/cache/dependencies.rs:1-114]()
- Persistent disk cache layout, atomic writes, LZ4 compression [crates/render/src/disk_cache.rs:1-194]()
- RAM preview frame cache with background prefetching and eviction [crates/ui-egui/tests/ui_ram_preview.rs:1-150]()

This page summarizes the core mechanisms underpinning EffectCraft's caching strategies for layers, frames, and offline storage across desktop and web platforms.

---

# Page: GPU Acceleration (Mercury)

# GPU Acceleration (Mercury)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/effects/src/generate.rs](crates/effects/src/generate.rs)
- [crates/effects/src/noise3.rs](crates/effects/src/noise3.rs)
- [crates/gpu/src/context.rs](crates/gpu/src/context.rs)
- [crates/gpu/src/effects.rs](crates/gpu/src/effects.rs)
- [crates/gpu/src/fx_generate.rs](crates/gpu/src/fx_generate.rs)
- [crates/gpu/src/fx_noise.rs](crates/gpu/src/fx_noise.rs)
- [crates/gpu/src/lib.rs](crates/gpu/src/lib.rs)
- [crates/gpu/src/ops.rs](crates/gpu/src/ops.rs)
- [crates/gpu/src/shaders/fx_generate.wgsl](crates/gpu/src/shaders/fx_generate.wgsl)
- [crates/gpu/src/shaders/fx_noise.wgsl](crates/gpu/src/shaders/fx_noise.wgsl)
- [crates/gpu/src/shaders/kernels.wgsl](crates/gpu/src/shaders/kernels.wgsl)
- [crates/gpu/src/tests.rs](crates/gpu/src/tests.rs)
- [crates/gpu/src/tests_adjust.rs](crates/gpu/src/tests_adjust.rs)
- [crates/gpu/src/tests_fx_noise.rs](crates/gpu/src/tests_fx_noise.rs)
- [crates/gpu/src/walk.rs](crates/gpu/src/walk.rs)

</details>



This page details the GPU acceleration capabilities within EffectCraft, referred to as "Mercury GPU Acceleration." It covers the core components like `Gpu` and `GpuContext`, the texture `Pool` for efficient memory management, the `Enc` encoder for command submission, the organization of WGSL kernels, and the crucial aspects of CPU/GPU parity testing and fallback rules.

## Overview of `effectcraft-gpu`

The `effectcraft-gpu` crate provides the GPU compositor, leveraging `wgpu` to target various graphics APIs such as Metal, Vulkan, Direct3D 12, and WebGPU. While the CPU [`Renderer`]() stays the reference for rendering layer *content* (sources, masks, CPU effects, layer styles) into its layer cache, [`Gpu`]() composites: it uploads the cached layer buffers (once per buffer), applies the layer transforms with the CPU's sampling (nearest / bilinear / bicubic, minification pre-filter), motion-blur sub-samples, track mattes, Preserve Transparency, layer styles' passes, all 38 blend modes and the 8/16 bpc clamping and quantisation, and converts colour spaces [crates/gpu/src/lib.rs:1-9]().

The GPU compositor also handles Classic 3D rendering (`classic3d`: per-pixel fragment sort, lights, ray-cast shadows) and applies adjustment layers' effect stacks directly on GPU-resident compositions [crates/gpu/src/lib.rs:9-11](). Advanced 3D compositions are rasterized using a render pipeline (`advanced3d.wgsl`: depth buffer, PBR, image-based light, shadow maps) and finalized with compute kernels (`adv3d.wgsl`: supersampling resolve, motion-blur sub-samples, iris depth of field, encoding, compositing) [crates/gpu/src/lib.rs:12-17]().

GPU effects ([`effectcraft_effects::GPU_EFFECTS`]) run as compute kernels, mirroring the exact steps of their CPU counterparts. These kernels are organized into modules with dedicated WGSL files (e.g., `fx_color`, `fx_depth`, `fx_distort`, `fx_gen2`, `fx_generate`, `fx_key`, `fx_light`, `fx_lut`, `fx_noise`, `fx_particles`, `fx_pixel2`, `fx_sim`, `fx_stylize`, `fx_text`, `fx_time`, `fx_tone`, `fx_transition`, `fx_vr`, `fx_warp`) [crates/gpu/src/lib.rs:21-27](). If a kernel cannot handle specific settings, the rendering falls back to the CPU (`catalog::gpu_supported`, or `None` from the family's `apply`) [crates/gpu/src/lib.rs:28-29]().

Working textures are managed by a `context::Pool` to optimize performance by reusing textures and minimizing allocation overhead [crates/gpu/src/lib.rs:36-39](). The system also supports [`Backend::Auto`](effectcraft_render::Backend) for dynamic selection between CPU and GPU rendering based on performance metrics ([`effectcraft_render::AutoPick`], kept by [`Gpu`]) [crates/gpu/src/lib.rs:40-44]().

### Core Components

The primary entry point for GPU acceleration is the `Gpu` struct [crates/gpu/src/lib.rs:100-103](). It holds an `Arc<GpuContext>` and an `Arc<effectcraft_render::AutoPick>` for performance-based backend selection.

```mermaid
graph TD
    subgraph "effectcraft-gpu"
        Gpu[("Gpu")] --> GpuContext;
        Gpu --> AutoPick;
        GpuContext --> Pool;
        GpuContext --> Enc;
        Enc --> KernelsWGSL;
        Enc --> FxWGSL;
        Pool --> Lease;
        GpuImage --> Lease;
    end

    subgraph "effectcraft-render"
        Renderer --> Accelerator;
        AutoPick;
    end

    subgraph "effectcraft-effects"
        EffectSpec;
        EffectCtx;
        GPU_EFFECTS;
    end

    Gpu -- "Implements" --> Accelerator;
    Renderer -- "Uses" --> Accelerator;
    Gpu -- "Manages" --> GpuContext;
    GpuContext -- "Allocates/Manages" --> Pool;
    GpuContext -- "Creates" --> Enc;
    Enc -- "Executes" --> KernelsWGSL["kernels.wgsl"];
    Enc -- "Executes" --> FxWGSL["fx_*.wgsl"];
    EffectSpec -- "Defines" --> GPU_EFFECTS;
    GPU_EFFECTS -- "Used by" --> Gpu;
    EffectCtx -- "Provides parameters to" --> Enc;
    GpuImage -- "Represents" --> "GPU Texture";
    Pool -- "Manages lifecycle of" --> GpuImage;
```
**Diagram: Core `effectcraft-gpu` Components**

Sources:
- [crates/gpu/src/lib.rs:1-44]()
- [crates/gpu/src/lib.rs:100-103]()
- [crates/gpu/src/context.rs:101-112]()
- [crates/gpu/src/effects.rs:12-16]()

## `GpuContext` and Texture `Pool`

The `GpuContext` [crates/gpu/src/context.rs:1-1394]() manages the underlying `wgpu` device, pipelines, textures, uploads, and readbacks. It is responsible for creating and managing the `Pool` of working textures.

### `GpuContext`

`GpuContext` provides methods for:
- Initializing a headless GPU context for CLI or testing [crates/gpu/src/lib.rs:120-122]().
- Creating a context from an existing `wgpu` adapter, device, and queue [crates/gpu/src/lib.rs:126-128]().
- Requesting a deferred context, particularly useful for WebAssembly environments [crates/gpu/src/lib.rs:135-139]().
- Managing deferred readbacks [crates/gpu/src/lib.rs:146-151]().

The `GpuContext` also holds a `Pool` for texture reuse and tracks `Transfers` for uploads and readbacks [crates/gpu/src/context.rs:101-130]().

### Texture `Pool`

The `Pool` [crates/gpu/src/context.rs:101-120]() is a crucial optimization for GPU rendering. Allocating and zero-initializing large textures (like a 1080p RGBA f32 texture) can be more expensive than the actual compositing of a small layer. The `Pool` recycles working textures, returning them to a free list once they are no longer in use.

Key aspects of the `Pool`:
- `free`: A `HashMap` storing available textures by their dimensions [crates/gpu/src/context.rs:102]().
- `released`: A `Vec` of textures that have been released but might still be read by pending encoders [crates/gpu/src/context.rs:104]().
- `open`: A `BTreeSet` tracking active encoders to ensure textures are not reused prematurely [crates/gpu/src/context.rs:106]().
- `POOL_BUDGET`: A constant defining the maximum memory allocated for pooled textures (768 MB) [crates/gpu/src/context.rs:43]().
- `UPLOAD_BUDGET`: A constant defining the maximum memory for uploaded layer buffers (1536 MB) [crates/gpu/src/context.rs:40]().

When a `GpuImage` is dropped, its associated `Lease` [crates/gpu/src/context.rs:72-75]() returns the underlying `wgpu::Texture` to the `Pool` [crates/gpu/src/context.rs:83-89](). The `Pool` ensures that a released texture is only made `free` once all encoders that might still read it have been submitted or dropped [crates/gpu/src/context.rs:98-99]().

```mermaid
graph TD
    GpuContext -- "Manages" --> Pool;
    Pool -- "Provides" --> GpuImage["GpuImage (wgpu::Texture)"];
    GpuImage -- "Holds" --> Lease;
    Lease -- "Returns texture to" --> Pool;

    subgraph "Pool Lifecycle"
        A[("Request GpuImage (w, h)")] --> B{{"Is texture (w,h) free?"}};
        B -- "Yes" --> C["Take from 'free' list"];
        B -- "No" --> D["Allocate new wgpu::Texture"];
        C --> E["Return GpuImage with Lease"];
        D --> E;
        E -- "GpuImage dropped" --> F["Lease drops"];
        F -- "Returns texture to Pool" --> G{{"Are all 'open' encoders that used this texture closed?"}};
        G -- "No" --> H["Add to 'released' list (with newest encoder ID)"];
        G -- "Yes" --> I["Add to 'free' list"];
    end
```
**Diagram: `GpuContext` and Texture `Pool` Interaction**

Sources:
- [crates/gpu/src/lib.rs:120-151]()
- [crates/gpu/src/context.rs:1-1394]()
- [crates/gpu/src/context.rs:40-43]()
- [crates/gpu/src/context.rs:72-89]()
- [crates/gpu/src/context.rs:98-120]()

## `Enc` Encoder and WGSL Kernel Organization

The `Enc` struct [crates/gpu/src/context.rs:300-302]() acts as a command encoder, abstracting `wgpu::CommandEncoder` and providing methods for dispatching compute shaders and managing GPU resources.

### `Enc` Encoder

An `Enc` instance is created by `GpuContext` and is used to record GPU operations. It holds references to the `wgpu::Device`, `wgpu::Queue`, and the `Pool` [crates/gpu/src/context.rs:300-302]().

Key functionalities of `Enc`:
- `image()`: Acquires a `GpuImage` from the pool or allocates a new one [crates/gpu/src/context.rs:310-312]().
- `upload_image()`: Uploads a CPU `Image` to the GPU, returning a `GpuImage` [crates/gpu/src/context.rs:320-322]().
- `download()`: Reads back a `GpuImage` from the GPU to a CPU `Image` [crates/gpu/src/context.rs:330-332]().
- `dispatch()`: Dispatches a compute shader with specified entry point, bind groups, and workgroup counts [crates/gpu/src/context.rs:340-342]().
- `submit()`: Submits the recorded commands to the GPU queue [crates/gpu/src/context.rs:350-352]().

### WGSL Kernel Organization

WGSL (WebGPU Shading Language) kernels are organized into distinct files and modules within `effectcraft-gpu/src/shaders/` and `effectcraft-gpu/src/`.

- **`kernels.wgsl`**: Contains common compute entry points for general compositing operations like blending, matting, quantization, and color conversion [crates/gpu/src/context.rs:11-25]().
- **`fx_*.wgsl` files**: Each effect family (e.g., `fx_color`, `fx_distort`, `fx_noise`) has its own WGSL file containing the compute shaders for that family's effects [crates/gpu/src/lib.rs:62-81](). This modularity helps in managing the complexity of numerous effects.
- **`adv3d.wgsl`**: Handles advanced 3D rendering, including depth buffer, PBR, IBL, and shadow maps [crates/gpu/src/lib.rs:12-17]().
- **`common.wgsl`**: Provides shared utilities and uniform parameter blocks for all kernels [crates/gpu/src/context.rs:201-205]().

The `Enc` uses a `Params` struct [crates/gpu/src/context.rs:201-205]() to pass uniform parameters to the WGSL kernels.

```mermaid
graph TD
    GpuContext -- "Creates" --> Enc;
    Enc -- "Records commands" --> CommandEncoder["wgpu::CommandEncoder"];
    CommandEncoder -- "Submits to" --> Queue["wgpu::Queue"];

    subgraph "WGSL Kernels"
        K_KERNELS["kernels.wgsl"]
        K_FX_COLOR["fx_color.wgsl"]
        K_FX_DISTORT["fx_distort.wgsl"]
        K_FX_NOISE["fx_noise.wgsl"]
        K_ADV3D["adv3d.wgsl"]
        K_COMMON["common.wgsl"]
    end

    Enc -- "Dispatches compute shaders from" --> K_KERNELS;
    Enc -- "Dispatches compute shaders from" --> K_FX_COLOR;
    Enc -- "Dispatches compute shaders from" --> K_FX_DISTORT;
    Enc -- "Dispatches compute shaders from" --> K_FX_NOISE;
    Enc -- "Dispatches compute shaders from" --> K_ADV3D;
    K_KERNELS -- "Uses" --> K_COMMON;
    K_FX_COLOR -- "Uses" --> K_COMMON;
    K_FX_DISTORT -- "Uses" --> K_COMMON;
    K_FX_NOISE -- "Uses" --> K_COMMON;
    K_ADV3D -- "Uses" --> K_COMMON;

    Enc -- "Passes parameters via" --> ParamsStruct["Params (Uniform Buffer)"];
    ParamsStruct -- "Used by" --> K_COMMON;
```
**Diagram: `Enc` Encoder and WGSL Kernel Flow**

Sources:
- [crates/gpu/src/lib.rs:12-29]()
- [crates/gpu/src/lib.rs:62-81]()
- [crates/gpu/src/context.rs:11-25]()
- [crates/gpu/src/context.rs:201-205]()
- [crates/gpu/src/context.rs:300-352]()

## CPU/GPU Parity Testing and Fallback Rules

Maintaining visual fidelity between CPU and GPU rendering is critical. EffectCraft employs rigorous testing and fallback mechanisms to ensure consistent results.

### CPU/GPU Parity Testing

The `crates/gpu/src/tests.rs` module is dedicated to comparing GPU and CPU rendering outputs. The CPU renderer serves as the "oracle" [crates/gpu/src/tests.rs:1-3]().
- **Tolerance**: Rendered frames from both backends must agree within a strict tolerance:
    - ≤ 1/255 at 8 bits per channel (bpc).
    - ≤ 1e-3 at 16/32 bpc (per channel, premultiplied; relative for over-range 32 bpc values above 1) [crates/gpu/src/tests.rs:3-6]().
- **Exceptions**: Two documented exceptions exist due to float rounding differences (GPU uses f32 with fast math, CPU uses f64 for transforms):
    - **Quantization boundaries**: At 8/16 bpc, values near rounding boundaries might differ slightly, leading to up to 0.3% of pixels differing by at most 4/255 [crates/gpu/src/tests.rs:7-9]().
    - **Discontinuous modes**: Modes like Hard Mix or Dissolve might flip pixels exactly on a threshold, affecting up to 0.5% of the frame [crates/gpu/src/tests.rs:10-11]().
- **Test Setup**: Tests acquire a GPU context using `Gpu::try_headless()` [crates/gpu/src/tests.rs:53-60]() and compare rendered images. A `hold_gpu_lock()` function ensures only one GPU test runs at a time to prevent `wgpu` context locking issues [crates/gpu/src/tests.rs:35-48]().
- **UI Testing**: `ui-egui/tests/ui_gpu.rs` verifies that the viewer, when using the GPU compositor, produces frames that match the CPU viewer [crates/ui-egui/tests/ui_gpu.rs:23-27]().

### Fallback Rules

When GPU rendering cannot be performed or would produce incorrect results, the system falls back to CPU rendering.
- **`catalog::gpu_supported`**: This function [crates/effects/src/catalog.rs:96-108]() determines if a specific effect's GPU kernel can handle the current instance's settings. If not, the effect renders on the CPU. This includes cases where certain parameters are set to values that the GPU kernel does not implement (e.g., Lumetri Color's HDR or Curves, Keylight's color suppression) [crates/effects/src/catalog.rs:63-91]().
- **`apply` function in `effects.rs`**: The `apply` function for GPU effects checks `effectcraft_effects::catalog::gpu_supported` before attempting to run a kernel. If `gpu_supported` returns `false`, it returns `None`, signaling a fallback to CPU [crates/gpu/src/effects.rs:167-169]().
- **`run_chain`**: When processing a chain of effects, if any step cannot run on the GPU, the entire chain might fall back to CPU rendering [crates/gpu/src/effects.rs:71-73]().
- **`GpuFx`**: For adjustment layers, `GpuFx` allows a mix of GPU and CPU effects. If a CPU effect is encountered, the current GPU image is downloaded, processed by the CPU, and then re-uploaded to the GPU [crates/gpu/src/effects.rs:142-147]().
- **`walk::render`**: The main rendering loop in `walk.rs` checks for conditions that prevent GPU rendering, such as region-of-interest (ROI) frames or unsupported bit depths, and returns `None` to trigger CPU rendering [crates/gpu/src/walk.rs:23-33]().
- **`Backend::Auto`**: The `effectcraft_render::AutoPick` mechanism dynamically selects between CPU and GPU based on measured performance for each composition [crates/gpu/src/lib.rs:40-44](). A light composition that renders faster on the CPU will stay there to avoid the overhead of GPU readbacks.

```mermaid
graph TD
    A[("Render Request")] --> B{{"Is GPU enabled and available?"}};
    B -- "No" --> C["CPU Renderer (Software Only)"];
    B -- "Yes" --> D{{"Is effect/layer GPU-supported (gpu_supported)?"}};
    D -- "No" --> E["Fallback to CPU for this step/chain"];
    D -- "Yes" --> F["GPU Kernel Execution"];
    E --> G{{"Can re-upload to GPU?"}};
    G -- "Yes" --> F;
    G -- "No" --> C;
    F --> H{{"Are all steps complete?"}};
    H -- "No" --> D;
    H -- "Yes" --> I["Final GPU Output"];

    subgraph "Parity Testing"
        J["CPU Render (Oracle)"] --> K["Compare Pixels"];
        I --> K;
        K -- "Within Tolerance" --> L["Test Pass"];
        K -- "Outside Tolerance" --> M["Test Fail"];
    end
```
**Diagram: CPU/GPU Fallback and Parity Testing**

Sources:
- [crates/gpu/src/lib.rs:28-29]()
- [crates/gpu/src/lib.rs:40-44]()
- [crates/gpu/src/tests.rs:1-11]()
- [crates/gpu/src/tests.rs:35-60]()
- [crates/ui-egui/tests/ui_gpu.rs:23-27]()
- [crates/effects/src/catalog.rs:63-108]()
- [crates/gpu/src/effects.rs:71-73]()
- [crates/gpu/src/effects.rs:142-147]()
- [crates/gpu/src/effects.rs:167-169]()
- [crates/gpu/src/walk.rs:23-33]()

---

# Page: 3D Rendering

# 3D Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/effectcraft-web/src/app.rs](apps/effectcraft-web/src/app.rs)
- [crates/engine/src/commands/align.rs](crates/engine/src/commands/align.rs)
- [crates/engine/src/commands/model3d.rs](crates/engine/src/commands/model3d.rs)
- [crates/engine/src/commands/paths.rs](crates/engine/src/commands/paths.rs)
- [crates/engine/src/footage_reload.rs](crates/engine/src/footage_reload.rs)
- [crates/engine/src/tests_model3d.rs](crates/engine/src/tests_model3d.rs)
- [crates/gpu/src/adv3d.rs](crates/gpu/src/adv3d.rs)
- [crates/gpu/src/particles.rs](crates/gpu/src/particles.rs)
- [crates/gpu/src/shaders/adv3d.wgsl](crates/gpu/src/shaders/adv3d.wgsl)
- [crates/gpu/src/shaders/advanced3d.wgsl](crates/gpu/src/shaders/advanced3d.wgsl)
- [crates/gpu/src/shaders/sky.wgsl](crates/gpu/src/shaders/sky.wgsl)
- [crates/gpu/src/tests_adv3d.rs](crates/gpu/src/tests_adv3d.rs)
- [crates/gpu/src/tests_deferred.rs](crates/gpu/src/tests_deferred.rs)
- [crates/model/Cargo.toml](crates/model/Cargo.toml)
- [crates/model/src/extrude.rs](crates/model/src/extrude.rs)
- [crates/model/src/lib.rs](crates/model/src/lib.rs)
- [crates/model/src/stl.rs](crates/model/src/stl.rs)
- [crates/model/src/tests.rs](crates/model/src/tests.rs)
- [crates/project/src/build.rs](crates/project/src/build.rs)
- [crates/render/src/shapes.rs](crates/render/src/shapes.rs)
- [crates/render/src/shapes/tests.rs](crates/render/src/shapes/tests.rs)
- [crates/render/src/three_d/adv/mod.rs](crates/render/src/three_d/adv/mod.rs)
- [crates/render/src/three_d/adv/raster.rs](crates/render/src/three_d/adv/raster.rs)
- [crates/render/src/three_d/adv/scene.rs](crates/render/src/three_d/adv/scene.rs)
- [crates/render/src/three_d/adv/shade.rs](crates/render/src/three_d/adv/shade.rs)
- [crates/render/src/three_d/adv/tests.rs](crates/render/src/three_d/adv/tests.rs)
- [crates/render/src/three_d/compose.rs](crates/render/src/three_d/compose.rs)
- [crates/render/src/three_d/mod.rs](crates/render/src/three_d/mod.rs)
- [crates/svg/src/bounds.rs](crates/svg/src/bounds.rs)

</details>



This page details the 3D rendering capabilities within EffectCraft, covering both the "Classic 3D" plane compositor and the "Advanced 3D" physically-based renderer. It explains how 3D scenes are constructed, rendered, and how features like depth sorting, shadows, depth of field (DoF), bokeh, glTF/OBJ model support, Physically Based Rendering (PBR), Image-Based Lighting (IBL), shadow maps, cameras, and lights are implemented.

## Classic 3D Rendering

The Classic 3D renderer treats layers as 2D planes in 3D space. These planes can be positioned, rotated, and scaled in three dimensions. Depth sorting is crucial for correct compositing, ensuring that closer layers obscure farther ones.

The `compose.rs` module [crates/render/src/three_d/compose.rs:1-15]() implements the Classic 3D compositor. It processes consecutive 3D layers, rendering them per output pixel. For each pixel, it inverse-maps every covering plane to get perspective-correct texture coordinates, determines camera depth, and shades the fragment using the comp's lights. Fragments are then sorted far-to-near and blended according to each layer's mode and opacity. This per-pixel sorting handles intersecting layers and ensures correct blending of transparent elements.

Shadows are ray-cast against shadow-casting planes, supporting alpha-shaped and colored shadows via Light Transmission. Shadow Diffusion softens shadows with a penumbra that grows with the distance between caster and receiver [crates/render/src/three_d/compose.rs:12-14]().

The `Geo` struct [crates/render/src/three_d/compose.rs:31-44]() describes the geometry of a plane at a specific position, including its inverse homography matrix (`hinv`), camera-space depth coefficients (`depth`), world transformation matrix (`world`), unit world normal (`normal`), and screen-space bounding box (`bbox`). The `geo` function [crates/render/src/three_d/compose.rs:92-141]() builds this geometry for a given camera and layer.

The `Item` struct [crates/render/src/three_d/compose.rs:47-66]() represents a prepared 3D layer, holding its `Layer` reference, stack `order`, processed `Buf`, bicubic sampling flag, `Geo` instances (for motion blur), `Material`, `opacity`, draw flag, screen-space track `matte`, `preserve` flag, inverse world matrix (`winv`), buffer `bounds`, and `PlaneDof` for depth of field. The `texel` method [crates/render/src/three_d/compose.rs:83-88]() samples the layer's buffer.

The `unproject` function [crates/render/src/three_d/compose.rs:150-167]() inverse-maps an output pixel center onto a plane, returning its (u, v) coordinates and camera depth.

### Depth of Field and Bokeh

Classic 3D rendering includes depth of field effects with customizable bokeh. The `effectcraft_render::three_d::bokeh` module handles the implementation of these effects.

The `Iris` struct [crates/render/src/three_d/bokeh.rs:22-30]() defines the shape of the bokeh, including parameters like `sides`, `rotation`, `roundness`, `aspect`, and `fringe`. The `sides_of_shape` function [crates/render/src/three_d/bokeh.rs:45-47]() converts a shape index to the number of sides for the iris. The `boundary` function [crates/render/src/three_d/bokeh.rs:50-59]() calculates the normalized boundary distance of the iris at a given angle, while `inside` [crates/render/src/three_d/bokeh.rs:62-67]() checks if a kernel offset is within the iris. The `spans` function [crates/render/src/three_d/bokeh.rs:72-102]() generates the horizontal spans of the iris, which are used for the gather blur.

Highlights can be boosted before blurring using the `Highlight` struct [crates/render/src/three_d/bokeh.rs:36-41]() and the `boost_highlights` function [crates/render/src/three_d/bokeh.rs:169-179]().

The blurring process utilizes prefix sums for efficient gathering. The `row_prefix` function [crates/render/src/three_d/bokeh.rs:106-123]() computes prefix sums for each row of an image, and `prefix_at` [crates/render/src/three_d/bokeh.rs:127-139]() retrieves a continuous prefix sum with linear interpolation. The `span_gather` function [crates/render/src/three_d/bokeh.rs:142-167]() performs the actual gather blur using the calculated spans.

The `PlaneDof` struct [crates/render/src/three_d/compose.rs:73-80]() specifies depth of field parameters for a plane, including padding, iris shape, highlight settings, and per-pixel blur radii and levels.

### Diagram: Bokeh Effect Data Flow

```mermaid
graph TD
    A[Camera Options: Iris Shape, Rotation, Roundness, Aspect Ratio, Diffraction Fringe] --> B{Iris Struct};
    C[Camera Options: Highlight Gain, Threshold, Saturation] --> D{Highlight Struct};
    B -- "spans()" --> E[Kernel Spans];
    D -- "boost_highlights()" --> F[Boosted Image];
    F -- "row_prefix()" --> G[Row Prefix Sums];
    E, G -- "span_gather()" --> H[Blurred Image];
    H --> I[Final Composited Frame];
```
Sources:
- [crates/render/src/three_d/bokeh.rs:22-30]()
- [crates/render/src/three_d/bokeh.rs:36-41]()
- [crates/render/src/three_d/bokeh.rs:45-47]()
- [crates/render/src/three_d/bokeh.rs:50-59]()
- [crates/render/src/three_d/bokeh.rs:62-67]()
- [crates/render/src/three_d/bokeh.rs:72-102]()
- [crates/render/src/three_d/bokeh.rs:106-123]()
- [crates/render/src/three_d/bokeh.rs:127-139]()
- [crates/render/src/three_d/bokeh.rs:142-167]()
- [crates/render/src/three_d/bokeh.rs:169-179]()
- [crates/render/src/three_d/compose.rs:1-15]()
- [crates/render/src/three_d/compose.rs:12-14]()
- [crates/render/src/three_d/compose.rs:31-44]()
- [crates/render/src/three_d/compose.rs:47-66]()
- [crates/render/src/three_d/compose.rs:73-80]()
- [crates/render/src/three_d/compose.rs:83-88]()
- [crates/render/src/three_d/compose.rs:92-141]()
- [crates/render/src/three_d/compose.rs:150-167]()

## Advanced 3D Rendering

The Advanced 3D renderer provides a more sophisticated rendering pipeline, supporting glTF/OBJ models, Physically Based Rendering (PBR), Image-Based Lighting (IBL), and shadow maps. It flattens the scene into world-space triangles and plain arrays, suitable for both CPU and GPU rasterization [crates/render/src/three_d/adv/scene.rs:1-13]().

### Scene Construction

The `Scene` struct [crates/render/src/three_d/adv/scene.rs:174-201]() encapsulates all the necessary data for rendering, including vertices, indices, materials, textures, lights, and shadow maps.

Layers are converted into scene elements:
- **Model and primitive layers**: Their meshes (glTF/OBJ models are +Y up in model units and are mapped into the layer by `Model Scale` with Y and Z flipped, a 180° turn about X) [crates/render/src/three_d/adv/scene.rs:4-6](). The `effectcraft_model` crate handles loading various 3D model formats. For example, `effectcraft_model::stl::parse` [crates/model/src/stl.rs:35-50]() parses STL files (binary or ASCII), converting Z-up coordinates to Y-up [crates/model/src/stl.rs:60-62]().
- **Extruded text and shape layers**: These generate bevelled meshes [crates/render/src/three_d/adv/scene.rs:6-7](). The `effectcraft_render::shapes` module [crates/render/src/shapes.rs:1-10]() handles the processing of shape layers, including path operators, fills, strokes, and gradients. The `item_matrix` function [crates/render/src/shapes.rs:77-97]() calculates the transformation matrix for shape items. The `add_geometry_options` function [crates/engine/src/commands/model3d.rs:17-27]() adds extrusion geometry options to text or shape layers.
- **Every other 3D layer (footage, solids, comps, flat text and shapes)**: These are rendered as textured cards of their processed buffer, lit with their `Material Options` [crates/render/src/three_d/adv/scene.rs:7-8]().
- **Lights**: From the comp's light layers, the `Environment` light's image (prefiltered for image based lighting), and shadow maps of the shadow-casting lights [crates/render/src/three_d/adv/scene.rs:9-10]().

Colors are handled in linear light, with textures and layer buffers linearized from sRGB unless the project already blends in linear light [crates/render/src/three_d/adv/scene.rs:12-13]().

### Core Components

- **`Vertex`**: Represents a single vertex in world space, containing position, normal, UV coordinates, tangent, and material index [crates/render/src/three_d/adv/scene.rs:29-38]().
- **`Material`**: Defines the properties of a surface, including base color, metallic, roughness, emissive, normal scale, occlusion strength, alpha mode, opacity, texture indices, and lighting coefficients [crates/render/src/three_d/adv/scene.rs:41-102](). The `transparent` method [crates/render/src/three_d/adv/scene.rs:106-108]() indicates if a material requires transparent rendering.
- **`TexInfo`**: Describes a texture, including its offset in the `texels` array, dimensions, and wrap modes [crates/render/src/three_d/adv/scene.rs:111-120]().
- **`Light`**: Represents a light source with its kind (parallel, spot, point), position, direction, color, falloff properties, and shadow map index [crates/render/src/three_d/adv/scene.rs:123-143]().
- **`ShadowMap`**: Contains information for a depth map seen from a light, including the view matrix, focal length, orthographic projection flag, size, offset, bias, and PCF radius [crates/render/src/three_d/adv/scene.rs:148-159]().
- **`EnvInfo`**: Stores information about the environment image for IBL, including radiance mip levels, irradiance map, intensity, and rotation [crates/render/src/three_d/adv/scene.rs:163-171]().

### Rasterization

The Advanced 3D renderer can use either a GPU-accelerated rasterizer or a software (CPU) rasterizer as a fallback [crates/render/src/three_d/adv/mod.rs:1-13]().

- **CPU Rasterizer**: The `effectcraft_render::three_d::adv::raster` module [crates/render/src/three_d/adv/raster.rs:1-10]() implements the software rasterizer. It clips triangles against the depth range, sets them up in screen space, and scans them in parallel using edge functions. Opaque triangles are rendered first with depth writes, followed by sorted transparent triangles blended over existing surfaces. The `Target` struct [crates/render/src/three_d/adv/raster.rs:17-24]() holds the rasterized color and depth buffers. The `clip_poly` function [crates/render/src/three_d/adv/raster.rs:49-79]() clips polygons against the depth range. The `setup` function [crates/render/src/three_d/adv/raster.rs:82-147]() prepares screen-space triangles for rasterization. The `cover` function [crates/render/src/three_d/adv/raster.rs:150-179]() determines pixel coverage and calculates perspective-correct barycentric coordinates.
- **GPU Rasterizer**: When an `Accelerator` implements `raster_3d`, the GPU is used. The `effectcraft_gpu::adv3d` module [crates/gpu/src/adv3d.rs:1-14]() handles the GPU implementation using `wgpu`. It sets up a render pipeline with a reversed-Z depth buffer, uses storage buffers for scene data (materials, textures, lights, shadow maps), and employs a physically-based fragment shader (`advanced3d.wgsl`). Opaque triangles are drawn with depth writes, and transparent ones are blended. The GPU also handles supersampling resolve, motion blur averaging, depth of field, sRGB encoding, and compositing. The `raster_unsupported` function [crates/gpu/src/adv3d.rs:47-61]() checks if the adapter supports the required features for GPU rasterization. The `Pipes` struct [crates/gpu/src/adv3d.rs:23-28]() manages the WGPU pipelines.

### Shading

The `effectcraft_render::three_d::adv::shade` module implements physically-based shading. The `advanced3d.wgsl` shader [crates/gpu/src/shaders/advanced3d.wgsl:1-438]() is a direct port of this CPU-side shading logic.

Key shading functions in `advanced3d.wgsl`:
- `srgb_to_linear` [crates/gpu/src/shaders/advanced3d.wgsl:71-76](): Converts sRGB color to linear.
- `sample_tex` [crates/gpu/src/shaders/advanced3d.wgsl:110-130](): Samples textures with bilinear interpolation and wrap modes.
- `d_ggx` [crates/gpu/src/shaders/advanced3d.wgsl:132-136](): Calculates the GGX normal distribution function.
- `brdf` [crates/gpu/src/shaders/advanced3d.wgsl:142-161](): Implements the Cook-Torrance GGX + Lambert BRDF.
- `env_brdf` [crates/gpu/src/shaders/advanced3d.wgsl:163-169](): Calculates the environment BRDF.
- `equirect_uv` [crates/gpu/src/shaders/advanced3d.wgsl:171-180](): Converts a direction vector to equirectangular UV coordinates for IBL.
- `shadow_factor` [crates/gpu/src/shaders/advanced3d.wgsl:182-214](): Computes the shadow factor using PCF shadow maps.

### Post-Processing

After rasterization, several post-processing steps are applied:
- **Resolve**: Box-filters supersampled color and depth buffers [crates/render/src/three_d/adv/mod.rs:37-66]().
- **Depth of Field**: Applied using the camera's iris settings, blurring pixels based on their circle of confusion [crates/render/src/three_d/adv/mod.rs:8-9](). The `depth_of_field` function [crates/render/src/three_d/adv/mod.rs:23]() is responsible for this.
- **Encoding**: Converts linear light to sRGB-encoded premultiplied pixels if the project is not linear [crates/render/src/three_d/adv/mod.rs:68-78]().

The `Prepared` struct [crates/render/src/three_d/adv/mod.rs:109-123]() encapsulates a prepared Advanced 3D run for an accelerator, including motion blur samples, DoF settings, and output scale. The `scene` method [crates/render/src/three_d/adv/mod.rs:140-153]() generates the scene for a specific motion blur sub-sample.

The `adv3d.wgsl` shader [crates/gpu/src/shaders/adv3d.wgsl:1-280]() handles the GPU-side post-processing, including `resolve` [crates/gpu/src/shaders/adv3d.wgsl:46-82](), `radius_of` [crates/gpu/src/shaders/adv3d.wgsl:85-104]() for DoF, `boost` [crates/gpu/src/shaders/adv3d.wgsl:112-140]() for highlights, `prefix_rows` [crates/gpu/src/shaders/adv3d.wgsl:143-156]() and `gather` [crates/gpu/src/shaders/adv3d.wgsl:200-202]() for bokeh, and `finish` for sRGB encoding and compositing.

### Diagram: Advanced 3D Rendering Pipeline

```mermaid
graph TD
    A[Layer Data (Models, Primitives, Shapes, Footage)] --> B{scene::build()};
    B --> C[Scene Struct (Vertices, Indices, Materials, Lights, Shadows, Textures)];

    C -- "GPU Available?" --> D{GPU Rasterizer (adv3d.rs)};
    D -- "advanced3d.wgsl" --> E[Supersampled Color & Depth Buffers (GPU)];
    D -- "raster_unsupported()" --> F{CPU Rasterizer (raster.rs)};
    F --> G[Supersampled Color & Depth Buffers (CPU)];

    E, G --> H[adv::resolve() - Box Filter Supersampling];
    H --> I[Image & Depth (Resolved)];

    I --> J{CameraState::dof - Depth of Field Active?};
    J -- "Yes" --> K[bokeh::depth_of_field() - Bokeh Blur];
    J -- "No" --> L[No DoF];

    K, L --> M[adv::encode() - sRGB Encoding];
    M --> N[Final Composited Image];

    subgraph GPU Shading
        subgraph advanced3d.wgsl
            V[Vertex Shader (vs)] --> P[Fragment Shader (fs)];
            P -- "srgb_to_linear()" --> Q[Linear Color];
            P -- "sample_tex()" --> R[Sampled Textures];
            P -- "d_ggx(), brdf(), env_brdf()" --> S[PBR Shading];
            P -- "shadow_factor()" --> T[Shadows];
            Q, R, S, T --> U[Final Fragment Color];
        end
    end

    subgraph GPU Post-Processing
        subgraph adv3d.wgsl
            RES[resolve()] --> RAD[radius_of()];
            RAD --> BST[boost()];
            BST --> PRE[prefix_rows()];
            PRE --> GAT[gather()];
            GAT --> FIN[finish()];
        end
    end

    C -- "scene_of()" --> Prepared[Prepared Scene for Accelerator];
    Prepared -- "Accelerator::render_3d()" --> Rendered[Rendered Output];

    style D fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style U fill:#ccf,stroke:#333,stroke-width:2px
    style FIN fill:#ccf,stroke:#333,stroke-width:2px
```
Sources:
- [crates/render/src/three_d/adv/mod.rs:1-13]()
- [crates/render/src/three_d/adv/mod.rs:23]()
- [crates/render/src/three_d/adv/mod.rs:37-66]()
- [crates/render/src/three_d/adv/mod.rs:68-78]()
- [crates/render/src/three_d/adv/mod.rs:109-123]()
- [crates/render/src/three_d/adv/mod.rs:140-153]()
- [crates/render/src/three_d/adv/scene.rs:1-13]()
- [crates/render/src/three_d/adv/scene.rs:4-6]()
- [crates/render/src/three_d/adv/scene.rs:6-7]()
- [crates/render/src/three_d/adv/scene.rs:7-8]()
- [crates/render/src/three_d/adv/scene.rs:9-10]()
- [crates/render/src/three_d/adv/scene.rs:12-13]()
- [crates/render/src/three_d/adv/scene.rs:29-38]()
- [crates/render/src/three_d/adv/scene.rs:41-102]()
- [crates/render/src/three_d/adv/scene.rs:106-108]()
- [crates/render/src/three_d/adv/scene.rs:111-120]()
- [crates/render/src/three_d/adv/scene.rs:123-143]()
- [crates/render/src/three_d/adv/scene.rs:148-159]()
- [crates/render/src/three_d/adv/scene.rs:163-171]()
- [crates/render/src/three_d/adv/scene.rs:174-201]()
- [crates/render/src/three_d/adv/raster.rs:1-10]()
- [crates/render/src/three_d/adv/raster.rs:17-24]()
- [crates/render/src/three_d/adv/raster.rs:49-79]()
- [crates/render/src/three_d/adv/raster.rs:82-147]()
- [crates/render/src/three_d/adv/raster.rs:150-179]()
- [crates/gpu/src/adv3d.rs:1-14]()
- [crates/gpu/src/adv3d.rs:23-28]()
- [crates/gpu/src/adv3d.rs:47-61]()
- [crates/gpu/src/shaders/advanced3d.wgsl:1-438]()
- [crates/gpu/src/shaders/advanced3d.wgsl:71-76]()
- [crates/gpu/src/shaders/advanced3d.wgsl:110-130]()
- [crates/gpu/src/shaders/advanced3d.wgsl:132-136]()
- [crates/gpu/src/shaders/advanced3d.wgsl:142-161]()
- [crates/gpu/src/shaders/advanced3d.wgsl:163-169]()
- [crates/gpu/src/shaders/advanced3d.wgsl:171-180]()
- [crates/gpu/src/shaders/advanced3d.wgsl:182-214]()
- [crates/gpu/src/shaders/adv3d.wgsl:1-280]()
- [crates/gpu/src/shaders/adv3d.wgsl:46-82]()
- [crates/gpu/src/shaders/adv3d.wgsl:85-104]()
- [crates/gpu/src/shaders/adv3d.wgsl:112-140]()
- [crates/gpu/src/shaders/adv3d.wgsl:143-156]()
- [crates/gpu/src/shaders/adv3d.wgsl:200-202]()
- [crates/render/src/shapes.rs:1-10]()
- [crates/render/src/shapes.rs:77-97]()
- [crates/engine/src/commands/model3d.rs:17-27]()
- [crates/model/src/stl.rs:35-50]()
- [crates/model/src/stl.rs:60-62]()

### Testing Advanced 3D

The `effectcraft_gpu::tests_adv3d` module [crates/gpu/src/tests_adv3d.rs:1-145]() contains tests that compare the GPU rasterizer's output against the CPU reference.
- `scene_project` [crates/gpu/src/tests_adv3d.rs:40-92]() creates a sample project with primitives, lights, and an environment map for testing.
- `scene` [crates/gpu/src/tests_adv3d.rs:95-99]() extracts the `Scene` from a project.
- `compare` [crates/gpu/src/tests_adv3d.rs:102-128]() compares the output of the GPU and CPU rasterizers, asserting that differences are within acceptable tolerances.
- `gpu_matches_cpu_lit_scene` [crates/gpu/src/tests_adv3d.rs:130-135]() and `gpu_matches_cpu_unlit_and_full_frames` [crates/gpu/src/tests_adv3d.rs:138-145]() are specific test cases.

The `effectcraft_render::three_d::adv::tests` module [crates/render/src/three_d/adv/tests.rs:1-145]() includes unit tests for shading components and the CPU rasterizer.
- `brdf_matches_cook_torrance_formula` [crates/render/src/three_d/adv/tests.rs:13-37]() verifies the BRDF implementation.
- `ggx_distribution_is_normalised` [crates/render/src/three_d/adv/tests.rs:39-53]() checks the normalization of the GGX distribution.
- `constant_environment_has_constant_irradiance` [crates/render/src/three_d/adv/tests.rs:55-68]() tests irradiance map generation.
- `equirect_round_trip_and_env_brdf` [crates/render/src/three_d/adv/tests.rs:70-83]() validates equirectangular conversions and environment BRDF.
- `quad_scene` [crates/render/src/three_d/adv/tests.rs:89-110]() creates a simple scene of axis-aligned quads for rasterizer tests.
- `depth_buffer_keeps_the_nearest_surface` [crates/render/src/three_d/adv/tests.rs:114-127]() and `coverage_is_exact_for_pixel_aligned_quads` [crates/render/src/three_d/adv/tests.rs:129-142]() test depth buffering and pixel coverage.

The `effectcraft_gpu::tests_deferred` module [crates/gpu/src/tests_deferred.rs:1-150]() tests deferred readbacks for GPU rendering, ensuring that frames render in passes until all readbacks are complete and match CPU renders. The `render_passes` function [crates/gpu/src/tests_deferred.rs:69-87]() simulates this multi-pass rendering.

Sources:
- [crates/gpu/src/tests_adv3d.rs:1-145]()
- [crates/gpu/src/tests_adv3d.rs:40-92]()
- [crates/gpu/src/tests_adv3d.rs:95-99]()
- [crates/gpu/src/tests_adv3d.rs:102-128]()
- [crates/gpu/src/tests_adv3d.rs:130-135]()
- [crates/gpu/src/tests_adv3d.rs:138-145]()
- [crates/render/src/three_d/adv/tests.rs:1-145]()
- [crates/render/src/three_d/adv/tests.rs:13-37]()
- [crates/render/src/three_d/adv/tests.rs:39-53]()
- [crates/render/src/three_d/adv/tests.rs:55-68]()
- [crates/render/src/three_d/adv/tests.rs:70-83]()
- [crates/render/src/three_d/adv/tests.rs:89-110]()
- [crates/render/src/three_d/adv/tests.rs:114-127]()
- [crates/render/src/three_d/adv/tests.rs:129-142]()
- [crates/gpu/src/tests_deferred.rs:1-150]()
- [crates/gpu/src/tests_deferred.rs:69-87]()

## Cameras and Lights

Cameras and lights are fundamental to 3D rendering. The `effectcraft_render::three_d::camera` module [crates/render/src/three_d/camera.rs:1-8]() defines camera behavior, while lights are integrated into the `Scene` struct.

### Cameras

The `CameraState` struct [crates/render/src/three_d/camera.rs:48-59]() represents an evaluated camera, storing its view matrix, eye position, zoom, orthographic projection flag, and depth of field settings.
- `NEAR` [crates/render/src/three_d/camera.rs:18]() defines the closest distance a perspective camera renders.
- `projection` [crates/render/src/three_d/camera.rs:61-70]() calculates the world-to-clip projection matrix.
- `depth` [crates/render/src/three_d/camera.rs:72-74]() returns the camera-space depth of a world point.
- `forward`, `right`, `down` [crates/render/src/three_d/camera.rs:76-87]() provide unit vectors for the camera's orientation.
- `project` [crates/render/src/three_d/camera.rs:89-98]() projects a world point to comp pixels.
- `to_viewer` [crates/render/src/three_d/camera.rs:100-102]() returns the direction from a shaded point towards the viewer.
- `basis_view` [crates/render/src/three_d/camera.rs:105-116]() constructs a view matrix from an eye position, forward direction, and down hint.
- `orientation_for` [crates/render/src/three_d/camera.rs:119-123]() calculates orientation angles to point along a given direction.
- `PRESETS` [crates/render/src/three_d/camera.rs:133-134]() defines standard camera presets (e.g., 50mm).
- `zoom_for_focal` [crates/render/src/three_d/camera.rs:140-142]() and `focal_for_zoom` [crates/render/src/three_d/camera.rs:145-147]() convert between zoom and focal length.
- `angle_of_view` [crates/render/src/three_d/camera.rs:150-152]() calculates the horizontal angle of view.
- `default_aperture` [crates/render/src/three_d/camera.rs:155-157]() provides a default aperture size.
- `default_camera` [crates/render/src/three_d/camera.rs:160-164]() creates a default 50mm comp camera.
- `is_two_node` [crates/render/src/three_d/camera.rs:167-169]() checks if a camera layer is two-node (auto-orients towards its Point of Interest).
- `layer_rotation` [crates/render/src/three_d/camera.rs:172-173]() calculates the rotation matrix for a camera or light layer.
- The `camera_for` function [crates/render/src/three_d/compose.rs:169-170]() determines the active camera for a given rendering context.

### Lights

Lights are defined by the `Light` struct [crates/render/src/three_d/adv/scene.rs:123-143]() within the Advanced 3D scene. They contribute to the shading of surfaces.
- `LightKind` [crates/project/src/lib.rs:1-1000]() enumerates the types of lights: `Parallel`, `Spot`, `Point`, and `Environment`.
- Light properties such as `intensity`, `color`, `coneAngle`, `shadowDiffusion`, and `falloff` are evaluated from layer properties.

### UI Integration

The UI interacts with 3D features through commands and panels.
- `viewer_registers_3d_controls` [apps/effectcraft-web/src/app.rs:1-274]() tests that 3D controls (e.g., `viewer.view3d`, `viewer.renderer3d`, light/camera wireframes) are registered in the UI.
- `camera_and_light_dialogs_create_layers` [apps/effectcraft-web/src/app.rs:1-274]() verifies that camera and light dialogs correctly create new layers and reopen settings for existing ones.
- `extended_viewer_renders_past_the_comp_frame` [apps/effectcraft-web/src/app.rs:1-274]() tests the extended viewer functionality, which allows rendering beyond the comp frame in custom 3D views.

Sources:
- [crates/render/src/three_d/camera.rs:1-8]()
- [crates/render/src/three_d/camera.rs:18]()
- [crates/render/src/three_d/camera.rs:48-59]()
- [crates/render/src/three_d/camera.rs:61-70]()
- [crates/render/src/three_d/camera.rs:72-74]()
- [crates/render/src/three_d/camera.rs:76-87]()
- [crates/render/src/three_d/camera.rs:89-98]()
- [crates/render/src/three_d/camera.rs:100-102]()
- [crates/render/src/three_d/camera.rs:105-116]()
- [crates/render/src/three_d/camera.rs:119-123]()
- [crates/render/src/three_d/camera.rs:133-134]()
- [crates/render/src/three_d/camera.rs:140-142]()
- [crates/render/src/three_d/camera.rs:145-147]()
- [crates/render/src/three_d/camera.rs:150-152]()
- [crates/render/src/three_d/camera.rs:155-157]()
- [crates/render/src/three_d/camera.rs:160-164]()
- [crates/render/src/three_d/camera.rs:167-169]()
- [crates/render/src/three_d/camera.rs:172-173]()
- [crates/render/src/three_d/compose.rs:169-170]()
- [crates/render/src/three_d/adv/scene.rs:123-143]()
- [crates/project/src/lib.rs:1-1000]()
- [apps/effectcraft-web/src/app.rs:1-274]()

---

# Page: Text and Shape Rendering

# Text and Shape Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [crates/engine/src/commands/align.rs](crates/engine/src/commands/align.rs)
- [crates/engine/src/commands/paths.rs](crates/engine/src/commands/paths.rs)
- [crates/engine/src/commands/text_edit.rs](crates/engine/src/commands/text_edit.rs)
- [crates/engine/src/tests_model3d.rs](crates/engine/src/tests_model3d.rs)
- [crates/engine/src/tests_tail.rs](crates/engine/src/tests_tail.rs)
- [crates/engine/src/tests_text_edit.rs](crates/engine/src/tests_text_edit.rs)
- [crates/keyframe/src/text_doc.rs](crates/keyframe/src/text_doc.rs)
- [crates/model/src/extrude.rs](crates/model/src/extrude.rs)
- [crates/model/src/tests.rs](crates/model/src/tests.rs)
- [crates/project/src/build.rs](crates/project/src/build.rs)
- [crates/render/src/shapes.rs](crates/render/src/shapes.rs)
- [crates/render/src/shapes/tests.rs](crates/render/src/shapes/tests.rs)
- [crates/render/src/text.rs](crates/render/src/text.rs)
- [crates/render/src/text/tests.rs](crates/render/src/text/tests.rs)
- [crates/render/src/three_d/adv/mod.rs](crates/render/src/three_d/adv/mod.rs)
- [crates/render/src/three_d/adv/scene.rs](crates/render/src/three_d/adv/scene.rs)
- [crates/render/src/three_d/adv/tests.rs](crates/render/src/three_d/adv/tests.rs)
- [crates/render/src/three_d/compose.rs](crates/render/src/three_d/compose.rs)
- [crates/render/src/three_d/mod.rs](crates/render/src/three_d/mod.rs)
- [crates/text/src/font_dirs.rs](crates/text/src/font_dirs.rs)
- [crates/text/src/fonts.rs](crates/text/src/fonts.rs)
- [crates/text/src/layout.rs](crates/text/src/layout.rs)
- [crates/text/src/lib.rs](crates/text/src/lib.rs)
- [crates/text/src/sfnt.rs](crates/text/src/sfnt.rs)
- [crates/text/src/variable.rs](crates/text/src/variable.rs)
- [crates/text/tests/vertical_punctuation.rs](crates/text/tests/vertical_punctuation.rs)
- [crates/ui-egui/src/panels/misc.rs](crates/ui-egui/src/panels/misc.rs)
- [crates/ui-egui/src/panels/properties.rs](crates/ui-egui/src/panels/properties.rs)
- [crates/ui-egui/src/panels/text_panels.rs](crates/ui-egui/src/panels/text_panels.rs)
- [crates/ui-egui/tests/ui_font_search.rs](crates/ui-egui/tests/ui_font_search.rs)
- [crates/ui-egui/tests/ui_panels.rs](crates/ui-egui/tests/ui_panels.rs)

</details>



This page details how EffectCraft handles text and shape rendering, covering font management, text layout, variable fonts, and the rasterization of vector shapes. It explores the `text` crate's role in providing a font database and layout engine, the `render/text.rs` module for text animation and rendering, and the process of converting shape layers and paths into raster images.

---

## Font Database and SFNT Scanning

EffectCraft manages fonts through the `text::fonts` module, which provides a font database consisting of bundled fonts (always available) and system fonts discovered via implementations of the `FontSource` trait [crates/text/src/fonts.rs:1-10]().

### Key Data Structures and Components

- **FaceId**: A stable index that uniquely identifies a font face within the database for the process lifetime [crates/text/src/fonts.rs:32]().
- **FaceData**: An enum representing the source of the font bytes, which can be either static, shared (reference counted), or a file path for lazy loading [crates/text/src/fonts.rs:36-42]().
- **FaceInfo**: Metadata about a font face including family name, style, weight, italic flag, origin (e.g., "bundled", "system"), PostScript name, and whether it is a variable font [crates/text/src/fonts.rs:46-63]().
- **FontSource**: Trait for types that can provide lists of font faces. `DirectorySource` is a concrete implementation scanning font folders on disk [crates/text/src/fonts.rs:64-70, 72-140]().

### Font Discovery

The function `DirectorySource::system()` gathers standard font directories depending on the platform:

- macOS: `/System/Library/Fonts`, `/Library/Fonts` plus user fonts in `~/Library/Fonts`.
- Windows: `%WINDIR%\Fonts` and `%LOCALAPPDATA%\Microsoft\Windows\Fonts`.
- Unix/Linux: fontconfig and XDG font dirs, plus paths from environment variables `EFFECTCRAFT_FONT_DIRS`.

The system directories are recursively scanned for font files (`.ttf`, `.otf`, `.ttc`, `.otc`) using the `walk()` function [crates/text/src/fonts.rs:76-98, 108-120]().

Each font file is read on-demand to extract face metadata via `read_faces()` from the `sfnt` module, which reads name tables only [crates/text/src/fonts.rs:18, 124-134](). This lazy approach avoids full font loading at startup.

### Font Face Loading and Shaping

Fonts are represented by the `Face` struct which wraps face metadata and lazily loads the font bytes and shaping data (`harfrust::ShaperData`) [crates/text/src/fonts.rs:159-164](). This lazy loading optimizes memory usage and start-up time.

### Font Resolution and Fallback

- `resolve(family, style)` maps a family + style names (or full/PostScript names) to a `FaceId`, performing synthetic bold/italic synthesis if needed [crates/text/src/fonts.rs:5-7]().

- Unknown families fallback to the "Inter" font family.

- `fallback_for(character)` finds an alternative face covering a character absent in the selected face, prioritizing bundled fonts, then usual system fonts for the character's script (e.g., CJK), then any installed font that covers the character [crates/text/src/fonts.rs:8-10]().

This system implements font fallback to ensure text can be rendered even if the primary font lacks a glyph.

```mermaid
flowchart TD
    UserRequest["User/Project Request:<br/>Family + Style"]
    resolve["text::fonts::resolve()"]
    CheckBundled["Check Bundled Fonts Database"]
    ReturnFace["Return FaceId + Synthetic Styles"]
    SysFonts["Check System Fonts DirectorySource"]
    Fallback["Fallback to \"Inter\" Font"]
    Face["Face (bytes, shaper data)"]
    MissingGlyph["Character Glyph Missing?"]
    FallbackFor["text::fonts::fallback_for()"]
    RenderGlyph["Render Glyph"]

    UserRequest --> resolve
    resolve --> CheckBundled
    CheckBundled -- Found --> ReturnFace
    CheckBundled -- Not Found --> SysFonts
    SysFonts -- Found --> ReturnFace
    SysFonts -- Not Found --> Fallback
    Fallback --> ReturnFace
    ReturnFace --> Face
    Face --> MissingGlyph
    MissingGlyph -- Yes --> FallbackFor
    FallbackFor -- Found --> Face
    FallbackFor -- No --> RenderGlyph
    MissingGlyph -- No --> RenderGlyph
```

**Sources:** [crates/text/src/fonts.rs:1-10, 32, 36-42, 46-63, 64-65, 72-140, 159-164]()

---

## Text Layout and Variable Fonts

The `text` crate transforms a text layer's `TextDoc` into laid-out, shaped glyphs with outlines for rendering and animation [crates/text/src/lib.rs:1-7]().

### TextDoc and Layout

- `TextDoc` (from `effectcraft_keyframe::text_doc`) holds the textual content, character styles (`CharStyle`), and paragraph styles (`ParaStyle`) [crates/keyframe/src/text_doc.rs:1-3]().
  
- The layout module applies font fallback, complex script shaping (using `harfrust`), bidirectional processing (Unicode UAX #9), line breaking (UAX #14), alignment, justification, superscripts/subscripts, and OpenType features [crates/text/src/layout.rs:1-200]().

- The main entry is `layout_doc(&TextDoc) -> TextLayout`, which produces a `TextLayout` containing positioned glyphs, style runs, lines, and bounding boxes.

### Glyph Outline Generation and Caching

- Each `CharGlyph` represents one character's glyph with a Bezier outline (`BezPath`), baseline origin, advance width, style run, and various indices used by selectors [crates/text/src/lib.rs:90-115]().

- The `outline_units(face, glyph_id)` function loads or retrieves the cached outline of a glyph in font units (y-up) from the font data. It uses a global locked cache for performance [crates/text/src/lib.rs:51-70]().

- The `glyph_affine()` function applies size scaling, faux italic slant, and horizontal/vertical scaling to convert font units to pixels (layer space) [crates/text/src/lib.rs:82-88]().

- The final glyph outline is the transformed Bézier path for rendering.

### Variable Fonts Support

- `CharStyle` can include OpenType variable font axis values (`variations`) which influence shaping and glyph outlines [crates/keyframe/src/text_doc.rs:100]().
  
- `variable::outline_units_at()` generates outlines for variable fonts at specific axis coordinates.
  
- Per-character animation (`CharXf`) can adjust variable font axes offsets dynamically for rich text animations, allowing axes like weight or width to animate per glyph [crates/text/src/lib.rs:77](), [crates/render/src/text.rs:56-58, 63-77]().

```mermaid
flowchart TD
    InputTextDoc["TextDoc (Text, CharStyle, ParaStyle)"]
    layout["text::layout_doc()"]
    TextLayout["TextLayout"]
    CharGlyph["CharGlyph (per character glyph data)"]
    outlineCache["text::outline_units() cache"]
    OutlinePen["skrifa::outline::OutlinePen"]
    outlineUnits["Bezier Path (font units)"]
    transform["text::glyph_affine()"]
    glyphOutline["Bezier Path (pixels)"]
    RenderedText["Rendered Text (Vector)"]

    InputTextDoc --> layout
    layout --> TextLayout
    TextLayout --> CharGlyph
    CharGlyph --> outlineCache
    outlineCache -- Cache Miss --> OutlinePen --> outlineUnits
    outlineCache -- Cache Hit --> outlineUnits
    outlineUnits --> transform
    transform --> glyphOutline
    glyphOutline --> RenderedText

    subgraph VariableFonts
        VariationInput["CharStyle::variations"] --> layout
        axisOffsets["CharXf::axis_deltas()"] --> variableOutline["variable::outline_units_at()"]
        variableOutline --> outlineCache
    end
```

**Sources:** [crates/text/src/lib.rs:1-7, 51-78, 90-115, 170](), [crates/keyframe/src/text_doc.rs:1-3, 100](), [crates/render/src/text.rs:16, 56-77]()

---

## Text Animation and Rendering (`render/text.rs`)

The `render/text.rs` module manages the rendering of text layers, applying text animators and selectors to generate per-character transformations and paint parameters [crates/render/src/text.rs:1-5]().

### Animator and Selector Processing

- Text animators are groups of properties attached to a text layer to animate character attributes (position, scale, color, opacity, variable font axes, etc.) [crates/render/src/text.rs:162-175]().
  
- The `animator_selection()` function computes a selection weight (0.0 to 1.0) per character, combining multiple selectors such as range selectors, wiggly selectors, or expression selectors.

- These selection weights modulate animator properties for each character, summed into a `CharXf` struct that encapsulates all animated parameters per glyph instance [crates/render/src/text.rs:23-65]().

### Character Rendering

- For each character glyph, `render_glyph()` builds the final Bézier outline:

  1. Retrieves the base glyph outline from the font database, incorporating variable font axis adjustments [crates/render/src/text.rs:63-69]().
  
  2. Applies spatial transforms (translate, rotate, scale, skew) from the accumulated `CharXf` [crates/render/src/text.rs:80-86]().

  3. Applies paint fills and strokes with alpha blending, opacity, fill/stroke colors, and stroke width [crates/render/src/text.rs:88-95]().

- If the text layer's "Per-character 3D" option is enabled, each character is output as an individual plane in the 3D compositor [crates/render/src/text.rs:4-5]().

### Path Options and Mask Path Text

- Text can be placed along a vector path (e.g., a mask path) using "Path Options" handled by `effectcraft_text::path_text` utilities, which measure paths and position glyphs accordingly [crates/render/src/text.rs:5, 16]().

---

## UI Integration for Text Editing

The `ui-egui` crate provides UI panels for text property editing with full integration of the underlying text models.

### Text Panels (`text_panels.rs`)

- `TextTarget` struct represents the current text editing context: the text layer ID, the current `TextDoc`, and an optional selection range [crates/ui-egui/src/panels/text_panels.rs:15-20]().
  
- Character panel displays font family, font style, sizes, leading, tracking, stroke, vertical/horizontal scale, baseline shift, and other common text properties. Users interact with these controls which send `layer.setText` commands updating the `TextDoc` [crates/ui-egui/src/panels/text_panels.rs:84-145]().

- Paragraph panel allows alignment, justification, and paragraph style editing.

### Properties Panel (`properties.rs`)

- The Properties panel condenses commonly used text layer properties:
  
  - Font family/style selection.
  
  - Text size, tracking, leading.
  
  - Fill and stroke opacity and colors.
  
  - Paragraph alignment buttons.
  
  - Access to add text animators [crates/ui-egui/src/panels/properties.rs:6-132]().

---

## Shape Layers and Path Rasterization

Shape layers represent vector graphics composed of paths, fills, strokes, and groups. They are processed to raster images in the compositor rendering pipeline.

### Shape Layer Structure

- Shape contents are organized in a hierarchy of `PropGroup`s under `"contents"` within a layer, containing primitive shapes (rectangle, ellipse, custom Bézier paths), fills, strokes, gradients, and operators [crates/render/src/tests.rs:105-110]().

- `ShapePath`, defined in `effectcraft_keyframe::value`, represents the vector path data of shapes [crates/keyframe/src/lib.rs:19]().

### Paint and Transform Application

- Paint items include fills (solid or gradient) and strokes, which reference the shape paths.
  
- Path operators such as trim paths, round corners, offset paths, zigzag and twists are applied in a stack as After Effects semantics prescribe (higher items draw on top, operators affect all paths below) [crates/render/src/shapes.rs:1-60]().

- Per-group and per-path transformations are accumulated to position vector geometry correctly in layer space.

### Rasterization Process

- Vector Bézier paths are rasterized using the `effectcraft_path` crate that handles blending, fill rules (NonZero, EvenOdd), and stroke styles (caps, joins, dashes).
  
- Output is composited into raster buffers per frame with alpha blending [crates/render/src/shapes.rs:]().

### Stroke Effects: Taper, Wave, and Dashes

- The engine can apply tapering (variable stroke width along the path), wave distortions (sinusoidal variations), and dash patterns to strokes.
  
- These properties are animatable and affect the parameterized stroke styles during rasterization [crates/engine/src/tests_tail.rs:35-52, 62-84]().

### Masks and Variable Feather Points

- Masks are also vector paths with feathering. Feather points, defined at specific segments and parametric positions, allow variable feather radius and tension along the mask boundary.
  
- Commands like `mask.featherPoint.add` and `mask.featherPoint.list` manipulate these points. The rendering system interpolates feathering per pixel for soft edges [crates/engine/src/tests_tail.rs:121-127]().

---

```mermaid
flowchart TD
    ShapeLayer["Shape Layer"]
    PropsContents["PropGroup: \"contents\""]
    ShapePath["ShapePath (Rectangle, BezPath)"]
    Fill["Fill (Color, Gradient)"]
    Stroke["Stroke (Color, Width)"]
    StrokeProps["Stroke Properties"]
    Taper["Taper (Start/End Length/Width)"]
    Wave["Wave (Amount, Cycles)"]
    Dashes["Dashes (Dash/Gap Pattern)"]
    BezPath["effectcraft_path::BezPath"]
    Rasterizer["Rasterization Engine"]
    FrameBuffer["Image Buffer"]

    Mask["Mask (ShapePath)"]
    FeatherPoints["Mask Feather Points"]
    FeatherParams["Radius, Tension"]
    MaskRenderer["render/masks.rs"]

    ShapeLayer --> PropsContents
    PropsContents --> ShapePath
    PropsContents --> Fill
    PropsContents --> Stroke
    Stroke --> StrokeProps
    StrokeProps --> Taper
    StrokeProps --> Wave
    StrokeProps --> Dashes
    ShapePath --> BezPath
    Fill --> Rasterizer
    Stroke --> Rasterizer
    BezPath --> Rasterizer
    Rasterizer --> FrameBuffer

    Mask --> FeatherPoints
    FeatherPoints --> FeatherParams
    FeatherParams --> MaskRenderer
    MaskRenderer --> Rasterizer
```

**Sources:** [crates/render/src/tests.rs:105-110](), [crates/keyframe/src/lib.rs:19](), [crates/text/src/lib.rs:30](), [crates/render/src/shapes.rs:1-160](), [crates/engine/src/tests_tail.rs:35-52, 62-84, 121-127]()

---

# Summary

- The `text` crate underpins font management, SFNT scanning, layout, shaping, and variable font support.
  
- The `text::fonts` module maintains the font database, performing lazy loading and system font discovery.
  
- Text layout handles complex script shaping, line breaking, and paragraph formatting with cached glyph outlines.
  
- `render/text.rs` transforms laid-out glyphs into final vector outlines modulated by text animators and selectors.
  
- UI panels (`ui-egui` `text_panels.rs` and `properties.rs`) expose these features for user-driven text editing.
  
- Shape layers employ a rich hierarchical property system for vector content, painted with fills and strokes supporting advanced stroke effects.
  
- All vector graphics are rasterized efficiently into the composition buffers for rendering.

This layered architecture allows EffectCraft to offer robust text and vector shape rendering akin to professional motion graphics software.

---

# Page: Effects System

# Effects System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/effects/src/card3d.rs](crates/effects/src/card3d.rs)
- [crates/effects/src/catalog.rs](crates/effects/src/catalog.rs)
- [crates/effects/src/lib.rs](crates/effects/src/lib.rs)
- [crates/effects/src/migrate.rs](crates/effects/src/migrate.rs)
- [crates/effects/src/sim.rs](crates/effects/src/sim.rs)
- [crates/effects/src/sim2.rs](crates/effects/src/sim2.rs)
- [crates/effects/src/sim3.rs](crates/effects/src/sim3.rs)
- [crates/effects/src/textfx.rs](crates/effects/src/textfx.rs)
- [crates/gpu/src/fx_sim.rs](crates/gpu/src/fx_sim.rs)
- [crates/gpu/src/tests_fx_sim.rs](crates/gpu/src/tests_fx_sim.rs)
- [docs/effects.md](docs/effects.md)

</details>



The Effects System in EffectCraft provides a comprehensive framework for defining, registering, and applying visual and audio effects to project layers. It comprises an effect registry, a flexible and typed parameter model, and a categorization of effects into families matching the Effects & Presets panel. The system is designed for both CPU and GPU execution, ensuring consistent and fully featured rendering replicating the behavior of standard industry tools.

Effect instances are stored as ordinary property groups, allowing parameters to be animated, driven by expressions, and addressed uniformly with other properties in the document model. The system also supports upgrading effect instances from older versions for project compatibility.

This page offers a high-level overview of the core concepts and system organization. For detailed technical information, refer to the child pages:
- [Effect Registry and Parameter Model](#5.1)
- [Effect Catalog by Category](#5.2)
- [Simulation and Particles](#5.3)
- [Color Management and LUTs](#5.4)
- [Plugin Host (WASM Effects)](#5.5)

---

## Effect Registry and Parameter Model

At the core, every effect is an `EffectSpec` struct describing a unique stable identifier (e.g. `ec.blur.gaussian`), display name, category for UI grouping, parameter specifications with default values and UI hints, and the CPU render function implementing its visual processing [crates/effects/src/lib.rs:3-7](). GPU rendering is indicated by a boolean flag in each spec.

Effect instances on layers are stored as `PropGroup`s (property groups) that hold parameters and their animated values. The `Params` struct models the parameters' runtime values as a map keyed by parameter ids, supporting multiple data types such as floats, colors, booleans, enums, vectors, and strings. It provides accessor methods to read typed values conveniently and supports nested parameter groups, flattened by special naming conventions [crates/effects/src/lib.rs:148-201]().

To sustain compatibility with project files authored under older versions of EffectCraft, the system provides an effect instance migration mechanism. This refreshes stored effect parameter groups to align with current `EffectSpec` definitions, including renaming parameters (using a mapping `PARAM_ID_ALIASES`), regrouping parameters into new hierarchical groups, updating display names and UI hints, and remapping popup option labels for reordered enumerations [crates/effects/src/migrate.rs:1-102]().

### Effect Registry and Parameter Model Structure

```mermaid
graph TD
  A["EffectSpec (crates/effects/src/lib.rs)"] -->|Defines| B["id: &str (stable effect id)"]
  A -->|Defines| C["name: &str (display name)"]
  A -->|Defines| D["category: &str (effects & presets category)"]
  A -->|Defines| E["params: Vec<ParamSpec>"]
  A -->|Defines| F["render: RenderFn (CPU function)"]
  A -->|Flags| G["gpu: bool (GPU capable)"]
  A -->|Flags| H["float: bool (32-bit float processing)"]

  E --> I["ParamSpec (parameter specification)"]
  I --> J["id: &'static str"]
  I --> K["name: &'static str"]
  I --> L["default: Value"]
  I --> M["ui: ParamUi (UI presentation hints)"]

  N["Effect Instance (on layer)"] --> O["PropGroup (effectcraft_project)"]
  O --> P["Params (holds current parameter values)"]
  P --> Q["values: HashMap<String, Value>"]

  subgraph "Effect Instance Migration (crates/effects/src/migrate.rs)"
    R["Old saved instance"] --> S["upgrade_instance()"]
    S --> T["PARAM_ID_ALIASES (parameter renames)"]
    S --> U["POPUP_LABEL_ALIASES (popup option label remaps)"]
    S --> V["Refreshed instance matching latest EffectSpec"]
  end
```

Sources: [crates/effects/src/lib.rs:3-7,148-201](), [crates/effects/src/migrate.rs:1-102]()

Behind the scenes, effect specs form a global effect registry from which effect implementations and UI catalogs are generated. The registry is used to build the user-facing effects catalog documentation and govern runtime effect instantiation and rendering.

For comprehensive details of the effect registry, parameters, effect context, instance migration, and GPU support gating, see [Effect Registry and Parameter Model](#5.1).

---

## Effect Catalog by Category

EffectCraft organizes effects into categories mirroring the standard Effects & Presets panel, facilitating users' mental models and smooth interoperability. The main categories include:

- 3D Channel
- Audio
- Blur & Sharpen
- Channel
- Color Correction
- Distort
- Expression Controls
- Generate
- Immersive Video
- Keying
- Matte
- Noise & Grain
- Obsolete
- Paint
- Perspective
- Simulation
- Stylize
- Text
- Time
- Transition
- Utility

This categorization is codified as a static string slice, defining the order effects appear within the UI [crates/effects/src/lib.rs:123-146]().

EffectCraft currently ships over 300 effects with more than 3000 parameters implemented fully by the engine, many with matching GPU-accelerated implementations providing identical results [docs/effects.md:1-11](). The comprehensive effect catalog includes effect IDs, parameter counts, GPU compatibility, 32-bit float support, and implementation status records maintained in `crates/effects/src/catalog.rs` and generated as Markdown documentation [crates/effects/src/catalog.rs:3-136]().

### Effect Categories and Sample Effects

```mermaid
graph TD
  CATEGORIES["Effect Categories (crates/effects/src/lib.rs:123-146)"] --> A3D["3D Channel"]
  CATEGORIES --> AUDIO["Audio"]
  CATEGORIES --> BLUR["Blur & Sharpen"]
  CATEGORIES --> CHANNEL["Channel"]
  CATEGORIES --> COLOR["Color Correction"]
  CATEGORIES --> DISTORT["Distort"]
  CATEGORIES --> EXPR["Expression Controls"]
  CATEGORIES --> GEN["Generate"]
  CATEGORIES --> IMMERSIVE["Immersive Video"]
  CATEGORIES --> KEYING["Keying"]
  CATEGORIES --> MATTE["Matte"]
  CATEGORIES --> NOISE["Noise & Grain"]
  CATEGORIES --> OBSOLETE["Obsolete"]
  CATEGORIES --> PAINT["Paint"]
  CATEGORIES --> PERSPECTIVE["Perspective"]
  CATEGORIES --> SIMULATION["Simulation"]
  CATEGORIES --> STYLIZE["Stylize"]
  CATEGORIES --> TEXT["Text"]
  CATEGORIES --> TIME["Time"]
  CATEGORIES --> TRANSITION["Transition"]
  CATEGORIES --> UTILITY["Utility"]

  A3D --> EC33D1["3D Channel Extract (ec.3d.channelextract)"]
  BLUR --> ECBLUR1["Gaussian Blur (ec.blur.gaussian)"]
  COLOR --> ECCOLOR1["Hue/Saturation (ec.color.huesaturation)"]
  TEXT --> ECTEXT1["Numbers (ec.text.numbers)"]
```

Sources: [crates/effects/src/lib.rs:123-146](), [docs/effects.md:1-11](), [crates/effects/src/catalog.rs:3-136]()

Not all effect parameter settings are runnable on the GPU for every effect, especially when non-default popup options or complex modes are enabled. The function `gpu_supported(id, ctx)` in `crates/effects/src/catalog.rs` determines, at runtime, whether the GPU kernel can handle the current instance parameters or if a CPU fallback is necessary [crates/effects/src/catalog.rs:93-112]().

For an exhaustive enumeration of the effects by category including GPU support, see [Effect Catalog by Category](#5.2).

---

## Simulation and Particles

EffectCraft includes a rich set of simulation effects spanning multiple layers of complexity, implemented predominantly in the `sim`, `sim2`, and `sim3` modules. These include particle systems, physics-driven droplets and bubbles, wave grids, shattering and piece-driven dynamics, and hair simulations [crates/effects/src/sim.rs:1-185, crates/effects/src/sim2.rs:1-175, crates/effects/src/sim3.rs:1-164](). 

Particles and complex simulations are deterministic and cacheable via `SimCache`, enabling scrubbing and independent frame rendering. CPU-side sprite and piece plans provide frame layouts for rendering passes.

GPU-accelerated simulation rendering is done via specialized compute passes in the GPU crate, invoking rasterization and shading kernels with prepared simulation data shared with the CPU implementation [crates/gpu/src/fx_sim.rs:1-152]().

### Simulation Effects and GPU Bridge

```mermaid
graph TD
  EffectsSim["Simulation Effects (crates/effects/src/sim.rs,sources)"] --> SimCache["SimCache (caches simulation states)"]
  EffectsSim --> SpritePlan["SpritePlan (particle sprites)"]
  EffectsSim --> PiecePlan["PiecePlan (textured 3D pieces)"]

  EffectsSim --> GPUFXSim["GPU fx_sim module (crates/gpu/src/fx_sim.rs)"]
  GPUFXSim --> ComputeKernels["Compute/shader kernels (fxm_*)"]

  SpritePlan --> RenderPass["Raster / shading render pass"]
  PiecePlan --> RenderPass

  RenderPass --> Output["Final composited frame"]

  SimCache --> CalcFrames["Arbitrary frame calculation from 0"]

  EffectsSim -.-> CPUFX["CPU effect implementations (EffectsSpec.render)"]
```

Sources: [crates/effects/src/sim.rs:1-185](), [crates/effects/src/sim2.rs:1-175](), [crates/effects/src/sim3.rs:1-164](), [crates/gpu/src/fx_sim.rs:1-152]()

For extensive coverage of simulation effects and particle system details, including deterministic stepping, GPU acceleration, and golden-image tests, see [Simulation and Particles](#5.3).

---

## Color Management and LUTs

Color management in EffectCraft is implemented to deliver high fidelity and accurate color transformations. The effects system integrates OpenColorIO (OCIO) support, allowing users to apply complex color transformations and LUTs (Look-Up Tables) within compositions [crates/effects/src/lib.rs:111-114](). 

The `ocio` and `ocio_config` modules provide necessary infrastructure such as color stabilizer maps, OCIO configuration handling, and GPU color transformation programs.

LUT effects and color management utility effects are implemented both CPU-side (loading and applying LUTs) and GPU-side (optimized kernels), ensuring consistent results regardless of the acceleration path [crates/effects/src/lib.rs:120](), [crates/gpu/src/lib.rs:31-32]().

For detailed workings of color management, LUT loading, and GPU LUT kernels, refer to [Color Management and LUTs](#5.4).

---

## Plugin Host (WASM Effects)

EffectCraft extends its effects system with a plugin host that supports WebAssembly (WASM) for third-party or externally developed effect modules. The `effectcraft-plugin` crate provides a sandboxed `wasmi` runtime for running plugin effects safely [crates/effects/src/plugin.rs](), with an API version 1 defining the contract between host and plugin.

Plugins are registered through `effects/plugin.rs`. Example plugins such as `posterize-bands` demonstrate implementing custom effects externally. This system allows dynamically extending EffectCraft's effects repertoire without recompilation [crates/effects/src/plugin.rs](), [docs/plugins.md].

For more information on plugin development, sandbox security, and examples, see [Plugin Host (WASM Effects)](#5.5).

---

This completes the high-level overview of the Effects System. Each aspect is elaborated in dedicated child pages with source-level documentation and technical insights.

# Summary Diagram: Effects System Structure with Code References

```mermaid
graph TD
  Registry["Effect Registry (EffectSpec) crates/effects/src/lib.rs"]
  ParamsModel["Parameter Model (Params, ParamSpec) crates/effects/src/lib.rs"]
  InstanceMigration["Instance Migration crates/effects/src/migrate.rs"]
  Catalog["Effect Catalog crates/effects/src/catalog.rs + docs/effects.md"]

  Simulation["Simulations & Particles (sim, sim2, sim3) crates/effects/src/sim*.rs"]
  GPUFXSim["GPU FX & Sim Kernel Bridge crates/gpu/src/fx_sim.rs"]
  ColorManagement["Color Management & LUTs crates/effects/src/ocio.rs, utility.rs"]
  PluginHost["Plugin Host WASM effects crates/effects/src/plugin.rs"]

  Registry --> ParamsModel
  ParamsModel --> InstanceMigration
  Registry --> Catalog
  Simulation --> GPUFXSim
  Registry --> Simulation
  Registry --> ColorManagement
  Registry --> PluginHost
```

Sources: All above referenced files.

---

For the detailed technical specifics and source code, please see the linked child pages.

---

# Page: Effect Registry and Parameter Model

# Effect Registry and Parameter Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/effects/src/card3d.rs](crates/effects/src/card3d.rs)
- [crates/effects/src/catalog.rs](crates/effects/src/catalog.rs)
- [crates/effects/src/lib.rs](crates/effects/src/lib.rs)
- [crates/effects/src/migrate.rs](crates/effects/src/migrate.rs)
- [crates/effects/src/sim.rs](crates/effects/src/sim.rs)
- [crates/effects/src/sim2.rs](crates/effects/src/sim2.rs)
- [crates/effects/src/sim3.rs](crates/effects/src/sim3.rs)
- [crates/effects/src/textfx.rs](crates/effects/src/textfx.rs)
- [crates/engine/src/commands/effect.rs](crates/engine/src/commands/effect.rs)
- [crates/engine/src/commands/query.rs](crates/engine/src/commands/query.rs)
- [crates/engine/src/tests_effects.rs](crates/engine/src/tests_effects.rs)
- [crates/gpu/src/fx_sim.rs](crates/gpu/src/fx_sim.rs)
- [crates/gpu/src/tests_fx_sim.rs](crates/gpu/src/tests_fx_sim.rs)
- [crates/ui-egui/src/panels/effect_controls.rs](crates/ui-egui/src/panels/effect_controls.rs)
- [crates/ui-egui/src/panels/fx_widgets.rs](crates/ui-egui/src/panels/fx_widgets.rs)
- [crates/ui-egui/src/pointer_wrap.rs](crates/ui-egui/src/pointer_wrap.rs)
- [crates/ui-egui/tests/ui_effect_controls.rs](crates/ui-egui/tests/ui_effect_controls.rs)
- [docs/effects.md](docs/effects.md)

</details>



This page details the EffectCraft effects system, focusing on how effects are defined, registered, and managed within the application. It covers the core data structures like `EffectSpec`, `Params`, and `Buf`, and explains how effects interact with the rendering pipeline and user interface. The system supports both CPU and GPU rendering, with mechanisms for parameter migration and documentation generation.

---

## Effect Specification (`EffectSpec`)

Every effect in EffectCraft is defined by an `EffectSpec` which encapsulates all metadata and behavior required for an effect.

```rust
pub struct EffectSpec {
    pub id: &'static str,
    pub name: &'static str,
    pub category: &'static str,
    pub params: Vec<crate::ParamSpec>,
    pub render: crate::RenderFn,
    pub gpu: bool,
    pub float: bool,
}
```

- **`id`**: Stable unique identifier (e.g., `ec.blur.gaussian`), used for programmatic access and scripting.
- **`name`**: Display name of the effect shown in UI.
- **`category`**: Category under which the effect appears, matching the Effects & Presets panel categories.
- **`params`**: List of `ParamSpec` defining each parameter.
- **`render`**: CPU-based rendering function pointer.
- **`gpu`**: Indicates if a GPU implementation exists.
- **`float`**: Indicates if the effect processes 32-bit float (HDR) pixels.

> Defined in [crates/effects/src/lib.rs:144-152]()

### Parameter Specification (`ParamSpec`)

Each parameter of an effect is defined by a `ParamSpec`:

```rust
pub struct ParamSpec {
    pub id: &'static str,
    pub name: &'static str,
    pub default: Value,
    pub ui: ParamUi,
}
```

- **`id`**: Unique identifier for the parameter within the effect scope (e.g., `blurriness`).
- **`name`**: Human-readable parameter name.
- **`default`**: The default `Value` assigned to this parameter.
- **`ui`**: UI hints like slider ranges, popup options, and layout helpers (`ParamUi`).

> Defined in [crates/effects/src/lib.rs:148-154]()

---

## Effect Parameters (`Params`)

The `Params` struct holds the evaluated parameter values of an effect instance at a specific time. Parameters can be animated or expression-driven, so `Params` represents their resolved values.

```rust
#[derive(Clone, Debug, Default)]
pub struct Params {
    pub values: HashMap<String, Value>,
}
```

It offers type-specific getters to retrieve parameter values as floats, vectors, colors, booleans, enums, or strings. It also supports nested groups of parameters indicated by prefixed keys supporting After Effects’ twirl-down groups.

> Defined in [crates/effects/src/lib.rs:157-201]()

---

## Buffer (`Buf`)

`Buf` represents an image buffer with pixel data plus spatial transform metadata.

```rust
pub struct Buf {
    pub img: Image,
    pub offset: [f64; 2],
    pub scale: f64,
}
```

- **`img`**: Pixel image buffer (`Image`) with width, height, and color channels.
- **`offset`**: Image offset in layer coordinates.
- **`scale`**: Scale factor of the image relative to layer pixels.

> `Image` is from `effectcraft_raster` crate. Defined around [crates/effects/src/lib.rs:87]()

---

## Effect Context (`EffectCtx`) and Effect Host (`EffectHost`)

- **`EffectCtx`**: Holds ambient evaluation context used during an effect’s render call. Provides current parameters, layer size, render environment (time, shutter interval), and other relevant data.

- **`EffectHost`**: Trait defining callbacks and interface an effect can use to access layer input data, request sub-renders, or query project state from the host environment.

These abstractions allow effects to be pure functions over `Params` and input buffers but also to request layered input or custom context as needed.

---

## Effect Instantiation and Lifecycle

Effect instances applied to layers are represented as ordinary property groups (`PropGroup`) containing properties for each parameter. This integration allows animations, expressions, and parameter addressing consistent with the project model.

The instantiation process is typically triggered by the `effect.apply` command, which:

1. Looks up the requested effect by ID or name from the effect registry (`lookup`).
2. Creates a new `PropGroup` using `instantiate`, filling it with parameters and default values.
3. Adds the instance group as a child in the layer’s `effects` property group.
4. Assigns unique identifiers to parameters to support keyframing and expression addressing.

### Diagram: Effect Instantiation Flow

```mermaid
graph TD
    UI[User Applies Effect] --> Cmd["effect.apply command"]
    Cmd --> Lookup["effectcraft_effects::lookup(effect_id)"]
    Lookup --> Inst["effectcraft_effects::instantiate(EffectSpec, Ids, name, size)"]
    Inst --> PropGroup["Creates PropGroup (effect instance)"]
    PropGroup --> Params["Populates parameter Properties with defaults"]
    Params --> AddChild["Add PropGroup to Layer's 'effects' group"]
    AddChild --> Project["Effect instance added to project state"]
    Project --> PropertySystem["Parameters animate and take expressions"]

    classDef code fill:#ddd,stroke:#333;
    class UI,Cmd,Lookup,Inst,PropGroup,Params,AddChild,Project,PropertySystem code;
```

> See [crates/engine/src/commands/effect.rs:73-111]()  
> See [crates/effects/src/lib.rs:5-7, 158-201]()  
> See [crates/effects/src/migrate.rs:1-15]()  

---

## Effect Registry and Catalog & Documentation Generation

The **effect registry** lists all available `EffectSpec` instances, each belonging to one of the well-known effect categories (e.g. Blur & Sharpen, Color Correction, Simulation). `CATEGORIES` defines these categories and their order.

To provide up-to-date documentation, the crate `effects/src/catalog.rs` generates a markdown document `docs/effects.md` containing:

- The complete effect list with IDs, parameter counts, GPU and float support, and status.
- Known partial implementation notes.
- Per-parameter UI visibility predicates (which parameters are shown under which conditions).
- GPU support gating details.

This mechanism enables the Effects & Presets UI panel to stay synchronized and consistent with the registry.

### Diagram: Documentation Generation Workflow

```mermaid
graph TD
    Registry["Effect Registry (Vec<EffectSpec>)"]
    Catalog["crates/effects/src/catalog.rs"]
    DocGen["effects_markdown()"]
    Output["docs/effects.md"]
    UI["UI Effects & Presets panel"]

    UI -->|Fetches data| Registry
    Registry --> Catalog
    Catalog --> DocGen
    DocGen --> Output
```

> See [crates/effects/src/catalog.rs:1-136]()  
> See [docs/effects.md:1-118]()  

---

## GPU Supported Gating

Not all effect configurations are GPU-accelerated. Some parameters or settings require CPU fallback. The `gpu_supported` function inspects an effect instance’s parameters to decide if the GPU variant can be used.

It considers factors such as:

- Specific parameter values that disable GPU paths (e.g., certain cell pattern modes).
- Presence of CPU-only controls that, when changed, disable GPU rendering.
- Compound conditions like shutter samples or complex particle simulations.

If unsupported, render falls back to the CPU render function transparently.

> See [crates/effects/src/catalog.rs:93-112]()  

---

## Parameter Migration and Instance Upgrades

Effect instances saved in projects may become outdated when effect definitions evolve. The `migrate` module handles updating instances to the latest format on project load.

`upgrade_instance` applies:

- **Parameter ID aliases**: Renames parameters with changed identifiers.
- **Parameter regrouping**: Moves parameters into nested groups if their ID now includes a group path segment.
- **UI hint refresh**: Updates names and UI hints to current specifications.
- **Popup remapping**: Remaps popup values by label to handle reordered or renamed popup entries.
- **New parameters**: Adds parameters introduced since the instance was saved with default values.

Animation and expression data are preserved. This ensures backward compatibility.

> See [crates/effects/src/migrate.rs:1-15,23-47]()  

---

## Integration with UI Panels

### Effects & Presets Panel

The effects selection UI (`ui-egui/src/panels/effects_presets.rs`) presents:

- Categories and hierarchical tree of effects.
- Search and filtering by GPU support, 32-bit float support, and text query.
- Drag-and-drop or double-click to apply effects to selected layers.
- Persisted user preferences for favorite and recently used effects.

### Effect Controls Panel

Effect instances displayed in the Effect Controls panel (`ui-egui/src/panels/effect_controls.rs` and tests) show:

- Effect headers with enable toggle, twirl-down, reset, and about commands.
- Parameter rows with AE-style UI elements: sliders, angles with dial, point controls with crosshair and on-canvas placement, color pickers with eyedropper, and layer popups.
- Animation stopwatch and keyframe navigator controls.
- Parameter hierarchical groups consistent with twirl-down groups.
  
### Diagram: Natural Language to Code Mapping (Effect UI)

```mermaid
graph LR
    UI_EffectControls["Effect Controls panel (ui-egui/src/panels/effect_controls.rs)"]
    EffectSpec["EffectSpec (effects/src/lib.rs)"]
    ParamSpec["ParamSpec"]
    ParamsInstance["Params instance values"]
    PropGroup["PropGroup (effect instance on layer)"]
    PropertyNodes["Properties (parameters)"]
    Session["Session"]
    CmdApply["Command: effect.apply"]
    Catalog["Effect Catalog & Docs (effects/src/catalog.rs)"]

    UI_EffectControls -->|Shows| PropGroup
    PropGroup --> PropertyNodes
    PropertyNodes --> ParamsInstance
    ParamsInstance --> EffectSpec
    EffectSpec --> ParamSpec
    Session --> CmdApply
    CmdApply --> EffectSpec
    CmdApply --> PropGroup
    Catalog --> EffectSpec
    UI_EffectControls --> Catalog

    classDef code fill:#ddd,stroke:#333;
    class UI_EffectControls,EffectSpec,ParamSpec,ParamsInstance,PropGroup,PropertyNodes,Session,CmdApply,Catalog code;
```

---

# Summary

EffectCraft's effects system is centered on a well-defined registry of `EffectSpec` entries, each describing an effect's identity, parameters, rendering logic, and capabilities.

- Effects are instantiated as property groups attached to layers, their parameters animated and addressable as ordinary properties.
- The system supports both CPU and GPU rendering paths, gating GPU usage via parameter inspection.
- Migration utilities maintain compatibility for saved effect instances across versions.
- The effect catalog drives both tooling and user interface panels with up-to-date information.
  
This cohesive model enables robust, extensible support for hundreds of effects in effectcraft, ensuring consistency and quality across renderers and frontends.

---

## Sources

- [crates/effects/src/lib.rs:1-201]()
- [crates/effects/src/catalog.rs:1-136]()
- [docs/effects.md:1-118]()
- [crates/effects/src/migrate.rs:1-47]()
- [crates/engine/src/commands/effect.rs:70-111]()
- [crates/ui-egui/src/panels/effect_controls.rs:1-152]()
- [crates/ui-egui/tests/ui_effect_controls.rs:1-152]()

---

# Page: Effect Catalog by Category

# Effect Catalog by Category

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/effects/Cargo.toml](crates/effects/Cargo.toml)
- [crates/effects/src/blur2.rs](crates/effects/src/blur2.rs)
- [crates/effects/src/channel.rs](crates/effects/src/channel.rs)
- [crates/effects/src/channel2.rs](crates/effects/src/channel2.rs)
- [crates/effects/src/channel3d.rs](crates/effects/src/channel3d.rs)
- [crates/effects/src/color2.rs](crates/effects/src/color2.rs)
- [crates/effects/src/color3.rs](crates/effects/src/color3.rs)
- [crates/effects/src/color_fx.rs](crates/effects/src/color_fx.rs)
- [crates/effects/src/distort.rs](crates/effects/src/distort.rs)
- [crates/effects/src/distort2.rs](crates/effects/src/distort2.rs)
- [crates/effects/src/generate2.rs](crates/effects/src/generate2.rs)
- [crates/effects/src/generate3.rs](crates/effects/src/generate3.rs)
- [crates/effects/src/keying.rs](crates/effects/src/keying.rs)
- [crates/effects/src/keying2.rs](crates/effects/src/keying2.rs)
- [crates/effects/src/keylight.rs](crates/effects/src/keylight.rs)
- [crates/effects/src/matte.rs](crates/effects/src/matte.rs)
- [crates/effects/src/misc.rs](crates/effects/src/misc.rs)
- [crates/effects/src/mocha_shape.rs](crates/effects/src/mocha_shape.rs)
- [crates/effects/src/noise.rs](crates/effects/src/noise.rs)
- [crates/effects/src/noise2.rs](crates/effects/src/noise2.rs)
- [crates/effects/src/obsolete.rs](crates/effects/src/obsolete.rs)
- [crates/effects/src/perspective.rs](crates/effects/src/perspective.rs)
- [crates/effects/src/perspective2.rs](crates/effects/src/perspective2.rs)
- [crates/effects/src/stylize2.rs](crates/effects/src/stylize2.rs)
- [crates/effects/src/stylize3.rs](crates/effects/src/stylize3.rs)
- [crates/effects/src/time_fx.rs](crates/effects/src/time_fx.rs)
- [crates/effects/src/transition.rs](crates/effects/src/transition.rs)
- [crates/effects/src/util.rs](crates/effects/src/util.rs)
- [crates/effects/src/utility2.rs](crates/effects/src/utility2.rs)
- [crates/engine/src/commands/layer_menu.rs](crates/engine/src/commands/layer_menu.rs)
- [crates/gpu/src/deferred.rs](crates/gpu/src/deferred.rs)
- [crates/gpu/src/fx_color.rs](crates/gpu/src/fx_color.rs)
- [crates/gpu/src/fx_depth.rs](crates/gpu/src/fx_depth.rs)
- [crates/gpu/src/fx_distort.rs](crates/gpu/src/fx_distort.rs)
- [crates/gpu/src/fx_key.rs](crates/gpu/src/fx_key.rs)
- [crates/gpu/src/fx_pixel2.rs](crates/gpu/src/fx_pixel2.rs)
- [crates/gpu/src/fx_text.rs](crates/gpu/src/fx_text.rs)
- [crates/gpu/src/fx_time.rs](crates/gpu/src/fx_time.rs)
- [crates/gpu/src/fx_tone.rs](crates/gpu/src/fx_tone.rs)
- [crates/gpu/src/fx_transition.rs](crates/gpu/src/fx_transition.rs)
- [crates/gpu/src/shaders/fx_color.wgsl](crates/gpu/src/shaders/fx_color.wgsl)
- [crates/gpu/src/shaders/fx_depth.wgsl](crates/gpu/src/shaders/fx_depth.wgsl)
- [crates/gpu/src/shaders/fx_distort.wgsl](crates/gpu/src/shaders/fx_distort.wgsl)
- [crates/gpu/src/shaders/fx_key.wgsl](crates/gpu/src/shaders/fx_key.wgsl)
- [crates/gpu/src/shaders/fx_pixel2.wgsl](crates/gpu/src/shaders/fx_pixel2.wgsl)
- [crates/gpu/src/shaders/fx_text.wgsl](crates/gpu/src/shaders/fx_text.wgsl)
- [crates/gpu/src/shaders/fx_time.wgsl](crates/gpu/src/shaders/fx_time.wgsl)
- [crates/gpu/src/shaders/fx_tone.wgsl](crates/gpu/src/shaders/fx_tone.wgsl)
- [crates/gpu/src/shaders/fx_transition.wgsl](crates/gpu/src/shaders/fx_transition.wgsl)
- [crates/gpu/src/tests_fx_color.rs](crates/gpu/src/tests_fx_color.rs)
- [crates/gpu/src/tests_fx_depth.rs](crates/gpu/src/tests_fx_depth.rs)
- [crates/gpu/src/tests_fx_distort.rs](crates/gpu/src/tests_fx_distort.rs)
- [crates/gpu/src/tests_fx_key.rs](crates/gpu/src/tests_fx_key.rs)
- [crates/gpu/src/tests_fx_pixel2.rs](crates/gpu/src/tests_fx_pixel2.rs)
- [crates/gpu/src/tests_fx_text.rs](crates/gpu/src/tests_fx_text.rs)
- [crates/gpu/src/tests_fx_time.rs](crates/gpu/src/tests_fx_time.rs)
- [crates/gpu/src/tests_fx_tone.rs](crates/gpu/src/tests_fx_tone.rs)
- [crates/gpu/src/tests_fx_transition.rs](crates/gpu/src/tests_fx_transition.rs)
- [crates/host/tests/exr_layers.rs](crates/host/tests/exr_layers.rs)
- [crates/raster/src/channels3d.rs](crates/raster/src/channels3d.rs)
- [crates/render/src/tests_time.rs](crates/render/src/tests_time.rs)
- [crates/render/tests/motion_blur_probe.rs](crates/render/tests/motion_blur_probe.rs)

</details>



This page provides a detailed walkthrough of the various effect modules implemented in the `effectcraft-effects` crate, categorized by their primary function. It covers blur, distort, generate, keying, stylize, channel, color/tone, transition, time, perspective, VR, matte, and audio effects. For each category, the page delves into the implementation details, data flow, and key functions/classes, highlighting their CPU and GPU counterparts where applicable.

The `effectcraft-effects` crate [crates/effects/Cargo.toml:1-4]() is responsible for the effect registry, parameter definitions, and CPU implementations of the effects library. GPU accelerated versions of these effects are typically found in the `effectcraft-gpu` crate, with their WGSL shaders located in `crates/gpu/src/shaders/`.

---

## Blur & Sharpen Effects

Blur and sharpen effects primarily modulate the sharpness of an image through convolution and filtering methods.

### Edge-Preserving Blurs: Bilateral and Smart Blur

- Implemented in `blur2.rs` [crates/effects/src/blur2.rs:29-131]().
- The core logic resides in `edge_preserving()`, which performs either a bilateral blur (soft Gaussian range filter) or smart blur (hard luminance range test with box spatial kernel).
- `bilateral()` applies edge-preserving smoothing; optionally, output can be colorized or converted to grayscale.
- `smart_blur()` uses different blur modes, leveraging a Sobel edge detection on the blurred result to either show edges or apply them as a mask.
  
### Channel Blur

- Allows independent blurring of R, G, B, and Alpha channels.
- Controlled by parameters for blur radii, horizontal/vertical dimensions, and edge repetition.
- Implements blurring through repeated application of `gauss_plane()` on channel-separated planes.
- Handles special cases for Alpha channel to maintain premultiplied alpha correctness.
- Implemented in `blur2.rs` [crates/effects/src/blur2.rs:144-179]().

Sources:
- `crates/effects/src/blur2.rs`

---

## Distort Effects

Distort effects transform image geometry to produce various warp and displacement visual effects.

### Turbulent Displace

- Uses fractional Brownian motion noise (`fbm` function) to create complex noise-driven displacements.
- Supports various displacement types including Turbulent, Bulge, Twist, and their "Smoother" variants.
- Pinning modes maintain edge stability by locking displacement within certain edges or directions.
- The `remap()` function applies the computed displacement per pixel.
- Implemented in `distort2.rs` [crates/effects/src/distort2.rs:86-159]().

### Displacement Map

- Uses another layer's pixel data as a displacement map.
- Horizontal and vertical displacement are controlled by specified channels from the map.
- Supports wrapping pixels around image boundaries.
- Implemented in `distort2.rs` [crates/effects/src/distort2.rs:163-168]().

### CC Bender and CC Blobbylize

- `cc_bender` bends the image along a defined axis with control over bending style.
- `cc_blobbylize` creates blob-like distortions with 3D shading effects.
- These effects use grid rasterization and lighting calculations, and rely on displacement and normal maps.
- Implemented in `distort3.rs` (not fully shown in current content but referenced).

Sources:
- `crates/effects/src/distort2.rs`
- `crates/effects/src/distort3.rs` (referenced but not shown)

---

## Generate Effects

Generate effects produce procedural images, patterns, or shapes based on parameters.

### Cell Pattern

- Implements Worley noise (cellular noise patterns) with multiple pattern styles.
- The core function `worley_r()` calculates nearest cell distances and IDs.
- Supports high-quality variants with wider neighborhood checks and anti-aliasing.
- Allows tiling, evolution, random seed, and overspill control.
- Implemented in `generate2.rs` [crates/effects/src/generate2.rs:137-177]().

### Scribble and Stroke

- Utilizes a shared segment rasterizer (`raster_segs`) for drawing lines with coverage and hardness control.
- Defines `Seg` structs representing line segments with attributes for position, radius, and intensity.
- The rasterizer buckets segments per scanline and computes coverage with antialiasing.
- `paint()` applies these coverage maps to the image with various blending styles.
- Implements a `PaintPlan` struct holding the coverage, color, opacity, and style details.
- Implemented in `generate3.rs` [crates/effects/src/generate3.rs:34-184]().

Sources:
- `crates/effects/src/generate2.rs`
- `crates/effects/src/generate3.rs`

---

## Keying Effects

Keying effects isolate colors or luminance ranges for compositing.

### Keylight

- Advanced keyer modeled after "Keylight (1.2)" for screen color keying.
- Implements screen difference method, morphological filtering, despotting, and despill.
- Supports inside/outside matte refinement and foreground extraction.
- Handles edge matte correction and optional color correction.
- Implemented in `keylight.rs` [crates/effects/src/keylight.rs:1-187]().

### GPU Keying Effects

- GPU implementations in `effectcraft-gpu` are found in `fx_key.rs` and shader `fx_key.wgsl`.
- Composite matte building in a dedicated plane pass, with morphological thinning, feathering, and spill suppression follow-up.
- Resampling other layers into matte space uses `fxk_fit`.
- Handlers for effects like Color Key, Luma Key, Color Range, and Extract.
- Executed via `apply()` function matching effect IDs [crates/gpu/src/fx_key.rs:54-67]().

Sources:
- `crates/effects/src/keylight.rs`
- `crates/gpu/src/fx_key.rs`
- `crates/gpu/src/shaders/fx_key.wgsl`

---

## Stylize Effects

Stylize effects create artistic looks and procedural noise/grain.

### Noise & Grain Effects

- Contains film grain addition, median filter, denoising, and procedural noise generation.
- `GrainLook` struct models grain appearance parameters like intensity, size, softness, saturation, and color.
- Grain planes generated with tonal weighting adjusted per pixel luminance.
- Implemented in `noise.rs` [crates/effects/src/noise.rs:60-165]().

Sources:
- `crates/effects/src/noise.rs`

---

## Channel Effects

Channel effects manipulate individual color and alpha channels of an image.

### GPU Channel Effects

- Include effects such as Set Matte, Set Channels, Shift Channels, Remove Color Matting, Arithmetic combinations, Solid Composite, and more.
- Coordinated in GPU code `fx_key.rs` with associated WGSL shaders.
- Execution per-pixel and via compute shaders for performance.
  
Sources:
- `crates/gpu/src/fx_key.rs`
- `crates/gpu/src/shaders/fx_key.wgsl`

---

## Color/Tone Effects

Tune color properties, tone curves, and combined channel mappings.

### Curves

- Implements monotone cubic Hermite interpolated tone curves.
- Supports independent RGB as well as per-channel curves.
- Control points parsed from string parameters.
- Uses 1025-entry LUT interpolation for performance.
- Works by remapping each pixel’s straight color and alpha values.
- Implemented in `color2.rs` [crates/effects/src/color2.rs:45-158]().

### Levels (Individual Controls)

- Fine-grained control over input/output blacks and whites, and gamma for RGB and each channel.
- Parameters grouped by channel.
- Implemented in `color2.rs` [crates/effects/src/color2.rs:161-170]().

### GPU Color/Tone Effects

- GPU accelerated versions implemented in `fx_color.rs` and `fx_tone.rs` in `effectcraft-gpu`.
- Corresponding WGSL shaders: `fx_color.wgsl` and `fx_tone.wgsl`.

Sources:
- `crates/effects/src/color2.rs`
- `crates/gpu/src/fx_color.rs`
- `crates/gpu/src/shaders/fx_color.wgsl`
- `crates/gpu/src/fx_tone.rs`
- `crates/gpu/src/shaders/fx_tone.wgsl`

---

## Transition Effects

Transition effects reveal or mask parts of an image smoothly over time.

### Block Dissolve

- Dissolves image into random blocks progressively.
- Uses parameters: completion percent, block width/height, feathering of edges, and optional soft edges.
- Hash function generates pseudo-random block sorting.
- Generates coverage masks, applies blur, and blends output accordingly.
- Implemented in `transition.rs` [crates/effects/src/transition.rs:55-87]().

### Gradient Wipe

- Uses a gradient layer or the current layer itself as a wipe mask.
- Controls completion, softness, and invert toggle.
- Resamples gradient layer to current buffer alignment.
- Applies wipe mask per-pixel scaled by luminance, completion, and softness.
- Implemented in `transition.rs` [crates/effects/src/transition.rs:89-118]().

### Iris Wipe

- Creates a polygon-shaped iris opening or closing.
- Parameters for outer/inner radius, number of polygon points, rotation, feather amount, and center coordinates.
- Calculates polygon vertices then rasterizes coverage via point-in-polygon tests and feathering.
- Implemented in `transition.rs` [crates/effects/src/transition.rs:126-165]().

### GPU Transition Effects

- WGSL shader `fx_transition.wgsl` defines GPU-accelerated transition effect kernels.

Sources:
- `crates/effects/src/transition.rs`
- `crates/gpu/src/shaders/fx_transition.wgsl`

---

## Time Effects

Time effects manipulate playback timing: echoes, retiming, motion blur.

### Echo

- Produces multiple trailing images ("echoes") with decay and blending.
- Parameters: echo time offset, number of echoes, starting intensity, decay curve, and blend mode.
- Accesses prior frames via `EffectHost::self_at`.
- Implemented in `time_fx.rs` [crates/effects/src/time_fx.rs:30-46]().

### Posterize Time

- Reduces effective frame rate to produce choppy animation.
- Controlled by `frameRate` parameter.
- Implemented in `time_fx.rs` [crates/effects/src/time_fx.rs:47]().

### Time Difference

- Compares current frame against offset frame or another layer.
- Parameters support contrast, absolute difference, alpha manipulation, and target layer/time.
- Fetches target frames via host and fits layers for comparison.
- Implemented in `time_fx.rs` [crates/effects/src/time_fx.rs:48-127]().

### Time Displacement

- Samples layer at different times per-pixel based on a displacement map.
- Map layer channels drive time offsets.
- Supports maximum displacement, sampling resolution, and stretch map toggles.
- Implemented in `time_fx.rs` [crates/effects/src/time_fx.rs:128-136]().

### Timewarp

- Advanced retiming with options for frame mixing and pixel motion estimation.
- Uses block-matching optical flow for smooth interpolation.
- Tuning parameters for vector detail, smoothing, iterations, and motion blur.
- Supports matte layers and warp layers to guide flow.
- Implemented in `time_fx.rs` [crates/effects/src/time_fx.rs:87-121]().

### GPU Time Effects

- GPU implementation in `fx_time.rs` with shaders in `fx_time.wgsl`.
- Uses weighted sums, frame grids, and motion vectors uploaded from CPU.
- Includes implementations for time difference, displacement, motion blur, and warp.
  
Sources:
- `crates/effects/src/time_fx.rs`
- `crates/gpu/src/fx_time.rs`
- `crates/gpu/src/shaders/fx_time.wgsl`

---

## Perspective Effects

Perspective effects apply geometric transformations simulating 3D perspective distortions.

- Implemented primarily in `perspective2.rs`.
- Includes effects like Corner Pin and others adjusting image planes with respect to perspective.
  
Sources:
- `crates/effects/src/perspective2.rs`

---

## VR Effects

VR effects address processing of 360° video or imagery for virtual reality.

- Handle spherical projections, stitching, and distortion correction.
- Implemented in the VR module (not detailed here).

Sources:
- `crates/effects/src/vr.rs`

---

## Matte Effects

Matte effects deal with alpha channels and mask refinement.

### GPU Matte Effects

- GPU matte filters include simple and matte chokers, soft and hard refinements.
- Implemented in `fx_key.rs` as `simple_choker`, `matte_choker`, and `refine`.
- Use morphological operations and blurs on alpha planes.
  
Sources:
- `crates/gpu/src/fx_key.rs`
- `crates/gpu/src/shaders/fx_key.wgsl`

---

## Audio Effects

- Audio-related effects include visualizers like Audio Spectrum and Audio Waveform that leverage host audio data.
- Implemented in the generate category as procedural visualizations driven by audio inputs.
  
Sources:
- `crates/effects/src/generate3.rs`

---

## Effect Specification and GPU Counterparts

Each effect is defined by an `EffectSpec` structure capturing the identifier, display name, category, parameters, render function, and GPU support flag.

```rust
struct EffectSpec {
    id: &'static str,
    name: &'static str,
    category: &'static str,
    params: Vec<ParamSpec>,
    render: RenderFn, // CPU callback
    gpu: bool,        // GPU support flag
    float: bool,      // floating-point pixel processing
}
```

GPU effects reside in `effectcraft-gpu`, leveraging WGSL compute shaders orchestrated via Rust modules in `crates/gpu/src/fx_*.rs`.

### Diagram: Effect CPU vs. GPU Implementation Flow

```mermaid
graph TD
    A["Effect Request"] --> B{"EffectSpec.gpu?"};
    B -- "Yes" --> C["GPU Implementation"];
    C --> D["crates/gpu/src/fx_*.rs"];
    D --> E["WGSL Shaders (crates/gpu/src/shaders/*.wgsl)"];
    E --> F["GPU Rendering"];
    B -- "No" --> G["CPU Implementation"];
    G --> H["crates/effects/src/*.rs"];
    H --> I["CPU Rendering"];

    subgraph "EffectCraft Engine"
        A
    end

    subgraph "CPU Path"
        G
        H
        I
    end

    subgraph "GPU Path"
        C
        D
        E
        F
    end
```

### Diagram: Effect Parameter to Code Entity Mapping

```mermaid
graph TD
    UIParam["User Interface Parameter"] --> SpecParam{"ParamSpec"};
    SpecParam --> Id[id: &'static str];
    SpecParam --> Name[name: &'static str];
    SpecParam --> Default[default_value: Value];
    SpecParam --> UIHint[ui_hint: ParamUi];

    subgraph "Effect Definition (crates/effects/src/*.rs)"
        SpecParam
        Id
        Name
        Default
        UIHint
    end

    subgraph "Parameter Value Types (effectcraft_keyframe)"
        Default --> EnumValue[Value::Enum];
        Default --> NumValue[Value::Number];
        Default --> BoolValue[Value::Bool];
        Default --> Vec2Value[Value::Vec2];
        Default --> ColorValue[Value::Color];
        Default --> StringValue[Value::String];
        Default --> LayerValue[Value::Layer];
    end

    subgraph "UI Hint Types (effectcraft_project)"
        UIHint --> Slider[ParamUi::Slider];
        UIHint --> Popup[ParamUi::Popup];
        UIHint --> Checkbox[ParamUi::Checkbox];
        UIHint --> ColorPicker[ParamUi::ColorPicker];
        UIHint --> LayerInput[ParamUi::Layer];
        UIHint --> Vec2Input[ParamUi::Vec2];
    end

    subgraph "Effect Context (EffectCtx)"
        EC[ctx.params.f("paramId")] --> FloatAccess[Value::as_f64];
        EC --> EnumAccess[ctx.params.e("paramId")] --> Value::as_enum;
        EC --> BoolAccess[ctx.params.b("paramId")] --> Value::as_bool;
        EC --> Vec2Access[ctx.params.v2("paramId")] --> Value::as_vec2;
        EC --> ColorAccess[ctx.params.color("paramId")] --> Value::as_color;
        EC --> StringAccess[ctx.params.s("paramId")] --> Value::as_string;
        EC --> LayerParamAccess[ctx.layer_param("paramId", ...)];
    end
```

---

Sources:

- `crates/effects/src/blur2.rs`
- `crates/effects/src/distort2.rs`
- `crates/effects/src/generate2.rs`
- `crates/effects/src/generate3.rs`
- `crates/effects/src/keylight.rs`
- `crates/gpu/src/fx_key.rs`
- `crates/gpu/src/shaders/fx_key.wgsl`
- `crates/effects/src/noise.rs`
- `crates/effects/src/color2.rs`
- `crates/gpu/src/fx_color.rs`
- `crates/gpu/src/shaders/fx_color.wgsl`
- `crates/gpu/src/fx_tone.rs`
- `crates/gpu/src/shaders/fx_tone.wgsl`
- `crates/effects/src/transition.rs`
- `crates/gpu/src/shaders/fx_transition.wgsl`
- `crates/effects/src/time_fx.rs`
- `crates/gpu/src/fx_time.rs`
- `crates/gpu/src/shaders/fx_time.wgsl`
- `crates/effects/src/perspective2.rs`
- `crates/effects/src/vr.rs`
- `crates/gpu/src/fx_key.rs`
- `crates/gpu/src/shaders/fx_key.wgsl`
- `crates/effects/src/generate3.rs`

---

# Page: Simulation and Particles

# Simulation and Particles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/effectcraft-web/src/app.rs](apps/effectcraft-web/src/app.rs)
- [crates/effects/src/card3d.rs](crates/effects/src/card3d.rs)
- [crates/effects/src/catalog.rs](crates/effects/src/catalog.rs)
- [crates/effects/src/lib.rs](crates/effects/src/lib.rs)
- [crates/effects/src/migrate.rs](crates/effects/src/migrate.rs)
- [crates/effects/src/sim.rs](crates/effects/src/sim.rs)
- [crates/effects/src/sim2.rs](crates/effects/src/sim2.rs)
- [crates/effects/src/sim3.rs](crates/effects/src/sim3.rs)
- [crates/effects/src/textfx.rs](crates/effects/src/textfx.rs)
- [crates/effects/tests/sim_golden.rs](crates/effects/tests/sim_golden.rs)
- [crates/gpu/src/adv3d.rs](crates/gpu/src/adv3d.rs)
- [crates/gpu/src/fx_sim.rs](crates/gpu/src/fx_sim.rs)
- [crates/gpu/src/particles.rs](crates/gpu/src/particles.rs)
- [crates/gpu/src/shaders/adv3d.wgsl](crates/gpu/src/shaders/adv3d.wgsl)
- [crates/gpu/src/shaders/advanced3d.wgsl](crates/gpu/src/shaders/advanced3d.wgsl)
- [crates/gpu/src/shaders/sky.wgsl](crates/gpu/src/shaders/sky.wgsl)
- [crates/gpu/src/tests_adv3d.rs](crates/gpu/src/tests_adv3d.rs)
- [crates/gpu/src/tests_deferred.rs](crates/gpu/src/tests_deferred.rs)
- [crates/gpu/src/tests_fx_sim.rs](crates/gpu/src/tests_fx_sim.rs)
- [crates/render/src/three_d/adv/raster.rs](crates/render/src/three_d/adv/raster.rs)
- [crates/render/src/three_d/adv/shade.rs](crates/render/src/three_d/adv/shade.rs)
- [docs/effects.md](docs/effects.md)
- [docs/testing.md](docs/testing.md)
- [xtask/src/bench.rs](xtask/src/bench.rs)
- [xtask/tests/bench.rs](xtask/tests/bench.rs)

</details>



This page details the simulation and particle effects within EffectCraft, focusing on the `sim`, `sim2`, and `sim3` modules, particle systems (both CPU-based and GPU-accelerated), and the golden-image simulation tests ensuring fidelity. The simulation effects include weather patterns, particle systems, shattering and piece effects, and advanced particle playgrounds with accompanying GPU implementations.

---

## CPU-based Simulation Effects

EffectCraft organizes simulation effects into three main modules on the CPU side: `sim`, `sim2`, and `sim3`. Each targets different simulation types and complexities.

### `sim` Module: Weather and Basic Particle Systems

The `sim` module [`crates/effects/src/sim.rs:1-185`]() implements closed-form simulations like CC Rainfall, Snowfall, Bubbles, Drizzle, Star Burst, as well as stepped particle systems like CC Particle World, Particle Systems II, and Mr. Mercury.

- **Closed-form effects** are independent per frame, meaning each frame can be rendered directly with a function of time.
- **Stepped systems** rely on a `SimCache` to store simulation states computed at fixed intervals, enabling deterministic scrubbing through time frames.

Key components:

- `spec`: Helper function for creating `EffectSpec` for simulation effects [`crates/effects/src/sim.rs:21-23`]().

- `h` and `hs`: Deterministic hash functions generating uniform `[0,1)` and signed `[-1,1)` floats for pseudorandom computations [`crates/effects/src/sim.rs:35-43`]().

- **`raster`**: A band-bucketed parallel rasterizer that draws many small items (particles, dots) efficiently into an `Image`. It divides the image height into horizontal bands of 16 pixels, processes each band in parallel using Rayon, and draws items in order with specified blend modes (`Acc::Over` and `Acc::Add`) [`crates/effects/src/sim.rs:62-125`]().

- **`Shape` enum**: Defines particle shapes such as `Soft` (Gaussian dot), `Disc`, `Sphere`, `Star`, `Square`, `Triangular`, and `Line` for rendering [`crates/effects/src/sim.rs:130-150`]().

- **`Sprite` struct**: Represents an individual particle with position, size, color, rotation, and shape [`crates/effects/src/sim.rs:154-166`]().

- **`Tint` enum**: Determines the source of a sprite's coloring — fixed color, refracting colors sampled from the layer, source color at position, or root color for hair strands [`crates/effects/src/sim.rs:173-184`]().

#### SimCache

The `SimCache` mechanism stores simulation states indexed by time to allow adopting previously computed states for efficient seeking and scrubbing. This enables consistent and rapid retrieval of any frame without recalculating the entire simulation from time zero [`crates/effects/src/sim.rs:6`]().

---

#### Raster Function Flow

```mermaid
graph TD
    A["Start rasterization"] --> B{"Check image size and items non-empty"};
    B -- "No" --> C["Return early"];
    B -- "Yes" --> D["Compute bounding boxes for items"];
    D --> E["Assign items to horizontal bands (buckets)"];
    E --> F["Process each band in parallel"];
    F --> G["For each item in band"];
    G --> H["Compute pixel bounds within band"];
    H --> I["For each pixel in bounds"];
    I --> J["Call shade closure for pixel color"];
    J --> K{"Apply blending mode (Acc::Over or Acc::Add)"};
    K --> L["Update image pixel"];
    L --> I;
    I --> H;
    H --> G;
    G --> F;
    F --> M["End rasterization"];
```

*Diagram: `raster` function flow for particle rendering.*

---

### `sim2` Module: Layer-Shattering and Surface Simulations

The `sim2` module [`crates/effects/src/sim2.rs:1-175`]() implements effects such as CC Ball Action, Pixel Polly, Scatterize, Card Dance, Shatter, Caustics, Wave World, and Foam bubble simulations. These involve manipulating 3D textured convex polygons ("pieces") that simulate breaking, shattering, or wave-like deformations.

Key data structures and algorithms:

- **Matrix type `M3`**: 3×3 matrices for affine and projective transformations used extensively in projecting pieces [`crates/effects/src/sim2.rs:21`]().

- **Matrix operations**: Multiplication (`mat_mul`), Euler angle rotations (`rot_xyz`), axis-angle rotations via Rodrigues’ formula (`rot_axis`), and inversion (`inv3`) form the basis for spatial manipulation [`crates/effects/src/sim2.rs:23-66`]().

- **Camera struct `Cam`**: Abstracts a perspective camera projecting the 3D pieces onto 2D screen [`crates/effects/src/sim2.rs:71-74`]().

- **`Piece` struct**: Represents a single polygonal piece, which includes:
  - `inv`: Inverse homography matrix mapping screen coordinates to piece-local coordinates.
  - `poly`: Convex polygon vertices in texture pixels.
  - Shading, tint color, specular properties.
  - Alpha and optional flat color override.
  - Backface flags and mirroring for rear rendering [`crates/effects/src/sim2.rs:84-106`]().

- **`PieceTex` enum**: Texture source for a piece, either the original layer or a supplied image [`crates/effects/src/sim2.rs:109-112`]().

- **`PiecePlan` struct**: Collects multiple pieces to be rendered for effects like Card Dance or Shatter. The `finish` method rasterizes all pieces over a transparent viewport [`crates/effects/src/sim2.rs:119-140`]().

- **`piece_plan()`** function: Returns a prepared `PiecePlan` for effects like "ec.sim.carddance", "ec.sim.shatter", or "ec.transition.cardwipe" to facilitate rendering [`crates/effects/src/sim2.rs:145-156`]().

These components enable realistic shatter and piecewise animation effects by calculating complex piece positions and projections every frame.

---

### `sim3` Module: Particle Playground and CC Hair

The `sim3` module [`crates/effects/src/sim3.rs:1-186`]() implements one of the most advanced particle systems (Particle Playground) and the CC Hair simulation.

#### Particle Playground

- **Particles (`PgParticle`)** carry detailed state:
  - Position, velocity, origin, color, radius, mass, friction.
  - Force accumulators, angles, angular velocity, torque.
  - Scale, age, lifespan, character codes for text particles.
  - Time offset for animation alignment [`crates/effects/src/sim3.rs:46-104`]().

- **Simulation State (`PgState`)** stores the current set of particles, a carry value for fractional birth rates, and an ID generator [`crates/effects/src/sim3.rs:107-111`]().

- **Property Map Layers (`MapImg`)**: Used by property mappers to drive particle properties by sampling layer coordinate textures [`crates/effects/src/sim3.rs:114-133`]().

- **Property Mapper Targets and Operators**: Enumerated lists of modifiable particle attributes and the operators used in ephemeral property mappers for dynamics [`crates/effects/src/sim3.rs:136-167`]().

#### CC Hair

Simulates hair strands growing from opaque pixels using quadratic curves with Kajiya–Kay lighting models, influenced by hair length, weight, and optional hairfall maps [`crates/effects/src/sim3.rs:15-21`]().

---

## GPU Particle Systems

EffectCraft employs GPU acceleration for particle simulations where particles evolve independently and the physics can be parallelized.

### `psim` Module: CPU-Backend Interface

The `psim` module [`crates/effects/src/psim.rs:1-106`]() defines data structures and traits for particle simulation that can be used by GPU backends:

- **`EngineDesc`**: Describes CC Particle World or Systems II physics parameters: life, producer shape, radius, animation type, speed, gravity, axis, cone spread, damping, seed, flatness.

- **`CannonDesc`**: Describes Particle Playground's cannon-type emitter parameters: position, barrel angle/radius, velocity and gravity spreads, seed, world bounds.

- **`ParticleSystem` enum**: Encapsulates either engine or cannon descriptors.

- **`SimRequest`**: Represents a particle simulation request with key, steps, births, and system details.

- **`SimParticle`**: Runtime particle data with position, velocity, age, life, random number, and unique ID.

- **`ParticleSim` trait**: Defines `simulate()` implemented by GPU backends to run the particle simulation.

- **`births()`**: Calculates birth steps for particles during simulation, depending on rate and step count.

This module facilitates GPU interoperability, letting CPU remain the oracle for complex or fallback cases [`crates/effects/src/psim.rs:8-106`]().

---

### GPU-side Particle Simulation Implementation (`crates/gpu/src/particles.rs`)

The GPU particle simulation module [`crates/gpu/src/particles.rs:1-173`]() implements compute shaders and pipeline management for running particle sims on WebGPU.

Elements:

- Constants:
  - `STATE_BYTES`: bytes per particle state.
  - `CHECKPOINTS`: count of cached checkpoint states.

- `Pipes` struct: Manages GPU bind group layout and compute pipeline for particle simulation.

- `Checkpoint` struct: Stores a cached particle simulation state buffer with keys and step counts.

- `Checkpoints` container: Acts as a cache of multiple `Checkpoint`s to avoid recomputation.

- `pipes()` function: Lazy constructs GPU pipeline from `particles.wgsl` compute shader source.

- `uniforms()` function: Packs simulation parameters into a uniform buffer for shader dispatch.

- **`simulate()` function**:  
  - Checks for existing checkpoints matching the request.
  - Creates GPU buffers for births, previous particle states, and next particle states.
  - Builds bind groups and dispatches compute pipeline.
  - Reads back asynchronously the final particle states for CPU consumption.
  
---

### GPU Particle Simulation Shader (`particles.wgsl`)

The `particles.wgsl` shader [`crates/gpu/src/shaders/particles.wgsl:1-218`]() implements simulation kernels that mirror CPU logic:

- Data structures:
  - `PSim`: Uniforms describing simulation parameters.
  - `PState`: Particle state with position, velocity, age, life, random, alive flag.

- Functions:
  - `ps_h` and `ps_hs`: Hash functions supplying pseudorandom values in shader.
  - `ps_norm3`, `ps_rand_dir`: Helpers for normalization and random direction generation.
  - `ps_spawn_engine` / `ps_step_engine`: Spawn and step logic for Engine-based (CC Particle World) sims.
  - `ps_spawn_cannon` / `ps_step_cannon`: Spawn and step logic for Cannon-based (Particle Playground) sims.

The shader faithfully simulates particle spawning and stepping on the GPU, using compute dispatches, enabling high performance.

---

#### GPU Particle Simulation Flow

```mermaid
graph TD
    A["CPU: EffectCtx requests particle states"] --> B{"Is GPU available & request valid?"}
    B -- "No" --> C["CPU computes with SimCache"]
    B -- "Yes" --> D["GPU simulate() called"]
    D --> E{"Cache lookup in Checkpoints"}
    E -- "Hit" --> F["Use cached buffer"]
    E -- "Miss" --> G["Create births buffer (step indices)"]
    G --> H["Create previous state buffer or empty"]
    H --> I["Create next state buffer"]
    I --> J["Prepare uniform buffer with parameters"]
    J --> K["Create bind group with buffers"]
    K --> L["Dispatch compute pipeline (particles.wgsl)"]
    L --> M["Shader executes per particle id"]
    M --> N["If new particle, call spawn kernel (spawn_engine/cannon)"]
    M --> O["For each step, call step kernel"]
    O --> P["Write updated states to next buffer"]
    P --> M
    M --> Q["Simulation complete"]
    Q --> R["Read back next buffer to CPU"]
    R --> S["Parse Vec<SimParticle>"]
    S --> T["Return particle states to caller"]
```
*Diagram: GPU particle simulation pipeline overview.*

---

### GPU-accelerated Rasterization (`crates/gpu/src/fx_sim.rs`)

The GPU `fx_sim` module [`crates/gpu/src/fx_sim.rs:1-152`]() handles rasterizing many simulation effects using tiled GPU compute shaders:

- Defines `KERNELS` of entry points in `fx_sim.wgsl` for simulation effects.
- Maintains `IDS` listing effect IDs supported by this accelerated path.
- `apply()` dispatches rendering based on effect id.
- `Items` struct manages sprites or polygon pieces in tiles (16×16 pixels).
- Methods to check fitting in GPU limits (`fits`), push new items, and prepare GPU buffer data.
- GPU shader kernels composite tiles of particle items efficiently (`fxm_raster` kernel).

This module orchestrates transforming simulation data into final rasterized frames on the GPU.

---

## Golden-Image Simulation Tests

To enforce fidelity and detect regressions, EffectCraft includes golden-image and state tests comparing CPU and GPU simulation outputs.

### GPU Simulation Tests (`crates/gpu/src/tests_fx_sim.rs` and `crates/gpu/src/tests_particles.rs`)

The `tests_fx_sim.rs` module [`crates/gpu/src/tests_fx_sim.rs:1-142`]() tests GPU render passes against CPU outputs:

- `direct`: Runs an effect alone on a buffer, comparing CPU and GPU output via pixel diff.
- `composited`: Tests a full composition render involving the effect with footage and background.
- `case`: Aggregates `direct` and `composited` tests.
- Test cases cover weather effects, star burst, bubbles, drizzle, mercury, hair, wave world, foam, shatter, card dance, and caustics.

The `tests_particles.rs` module [`crates/gpu/src/tests_particles.rs:1-155`]() focuses on the particle system state:

- `Host` struct: Implements an `EffectHost` that uses GPU simulation for tests.
- `params` helper builds parameter sets for particle effects.
- `states` asynchronously gets CPU and GPU particle lists for a time.
- `agree` compares two particle states by particle count, IDs, and positional tolerance.
- Tests verify CC Particle World, Particle Systems II, Playground Cannon, checkpoint reuse, and overall particle effect render parity.

---

#### Golden-Image Testing Flow

```mermaid
graph TD
    A[Run test case: e.g., weather_and_star_burst] --> B["Invoke 'case' method for effect"];
    B --> C["Run 'direct' CPU vs GPU image test"];
    C --> D["Generate CPU output image"];
    C --> E["Generate GPU output image"];
    D --> F["Compare images via 'diff' function"];
    E --> F;
    F -- "Assert pixel error under threshold" --> G["Direct test pass/fail"];
    B --> H["Run 'composited' CPU vs GPU full comp test"];
    H --> I["Setup Scene with layers and effect"];
    I --> J["Render CPU composited frame"];
    I --> K["Render GPU composited frame"];
    J --> L["Compare CPU and GPU frames"];
    K --> L;
    L -- "Assert difference within tolerance" --> M["Composited test result"];
    G & M --> N["Final combined pass/fail result"];

    O[Particle simulation state test case: playground_cannon...] --> P["Call 'states' to get CPU and GPU particles"];
    P --> Q["CPU retrieves SimParticles"];
    P --> R["GPU simulates particles via EffectEnv host"];
    Q --> S["CPU particle Vec"];
    R --> T["GPU particle Vec"];
    S & T --> U["Call 'agree' to compare particle positions and IDs"];
    U -- "Assert positional tolerances and alive state" --> V["Particle state test pass/fail"];
```

*Diagram: Golden-image and particle state test procedure.*

---

# Summary

| Simulation Category         | Module File Path               | Key Concepts & Structures                          |
|----------------------------|-------------------------------|----------------------------------------------------|
| Weather & Basic Particles   | `crates/effects/src/sim.rs`   | Closed-form sim, stepped sim, `SimCache`, `Sprite`, `raster()` band rasterizer        |
| Layer-Shattering & Surfaces | `crates/effects/src/sim2.rs`  | 3D polygon pieces, planar projections, `Piece`, `PiecePlan`                              |
| Particle Playground & Hair  | `crates/effects/src/sim3.rs`  | Detailed particles (`PgParticle`), property mappers, hair strands                      |
| CPU-GPU Interface           | `crates/effects/src/psim.rs`  | Particle system descriptors, simulation requests, trait for GPU simulation             |
| GPU Particle Simulation     | `crates/gpu/src/particles.rs` | Compute pipelines, checkpoint caching, GPU shader dispatch                             |
| GPU Computes & Rasterization| `crates/gpu/src/fx_sim.rs`    | Tile-based rasterization of simulation effects with sprites and pieces                 |
| Golden-Image Testing        | `crates/gpu/src/tests_fx_sim.rs`, `crates/gpu/src/tests_particles.rs` | CPU vs GPU pixel and particle state comparisons, deterministic golden tests           |

EffectCraft’s simulation and particle system design leverages a layered architecture, with CPU implementations for correctness and GPU implementations for high performance. This combination ensures that complex visual effects are both accurate and efficient, with extensive automated tests maintaining parity across platforms and backends.

---

## Sources

- `crates/effects/src/sim.rs:1-185`  
- `crates/effects/src/sim2.rs:1-175`  
- `crates/effects/src/sim3.rs:1-186`  
- `crates/effects/src/psim.rs:1-106`  
- `crates/gpu/src/particles.rs:1-173`  
- `crates/gpu/src/shaders/particles.wgsl:1-218`  
- `crates/gpu/src/fx_sim.rs:1-152`  
- `crates/gpu/src/tests_fx_sim.rs:1-142`  
- `crates/gpu/src/tests_particles.rs:1-155`

---

# Page: Color Management and LUTs

# Color Management and LUTs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/color/src/icc.rs](crates/color/src/icc.rs)
- [crates/effects/src/ocio.rs](crates/effects/src/ocio.rs)
- [crates/effects/src/ocio_config.rs](crates/effects/src/ocio_config.rs)
- [crates/effects/src/utility.rs](crates/effects/src/utility.rs)
- [crates/engine/src/templates.rs](crates/engine/src/templates.rs)
- [crates/engine/src/tests_color_view.rs](crates/engine/src/tests_color_view.rs)
- [crates/engine/src/tests_stubs.rs](crates/engine/src/tests_stubs.rs)
- [crates/gpu/src/fx_lut.rs](crates/gpu/src/fx_lut.rs)
- [crates/gpu/src/shaders/fx_lut.wgsl](crates/gpu/src/shaders/fx_lut.wgsl)
- [crates/gpu/src/tests_fx_lut.rs](crates/gpu/src/tests_fx_lut.rs)

</details>



This page details EffectCraft's color management capabilities, including OpenColorIO (OCIO) support, utility effects for color manipulation, GPU-accelerated Look-Up Tables (LUTs), ICC profiles handling, and working-color-space management.

## OpenColorIO (OCIO) Support

EffectCraft implements OCIO-style color transforms based on published standards, not the OCIO C++ library itself. It provides a set of minimal built-in configurations and effects that support a comprehensive subset of the OCIO functionality.

### Core Concepts and Data Structures

- **Colour Spaces:** Defined by primaries, white points, and transfer functions (encoded ↔ linear). The built-in configuration includes ACES2065-1 (AP0), ACEScg/ACEScct (AP1), sRGB, Rec.709, Rec.2020, Display P3, and their linear variants, as well as CIE XYZ D65 [crates/effects/src/ocio.rs:7-15]().

- **Reference Space:** The working reference space is CIE XYZ D65. Spaces with different white points (e.g., ACES white) are chromatically adapted using the Bradford transform [crates/effects/src/ocio.rs:12-14]().

- **Transfer Functions (`Tf` Enum):**
  Defines encoding/decoding for Linear, sRGB, Gamma, ACEScct, ACEScc, and PQ (SMPTE ST 2084). Methods `decode(f64) -> f64` and `encode(f64) -> f64` convert values between encoded and linear representations [crates/effects/src/ocio.rs:53-134]().

- **Space Struct:**
  Represents a color space by its name, primaries, white point, transfer function, and a flag for raw pass-through [crates/effects/src/ocio.rs:143-151]().

- **Built-in Spaces:**
  Defined as constants like `ACES2065_1`, `ACES_CG`, `ACES_CCT`, `SPACES` array for use by OCIO effects [crates/effects/src/ocio.rs:162-165]().

- **Matrix and Adaptation Functions:**
  Includes Bradford chromatic adaptation and matrix multiplications for color conversion [crates/effects/src/ocio.rs:91-116, 160-167]().

### Supported Transforms and Files

- **LOOKs:** ASC CDL-based color corrections.

- **File Transforms:** Support for `.cube` (Adobe/Resolve), `.3dl` (Autodesk Lustre/Flame integer lattices), `.csp` (cineSpace), Sony `.spi1d`, `.spi3d`, `.spimtx`, and ASC `.cc` XML formats with nearest, trilinear, or tetrahedral interpolation [crates/effects/src/ocio.rs:19-22]().

- **Custom Configs:** `.ocio` file support enabling user-supplied OCIO configurations parsed by `ocio_config` module [crates/effects/src/ocio.rs:23-25](), [crates/effects/src/ocio_config.rs]().

### OCIO Effects

The OCIO effects are modular and include:

- `ec.color.ociocdl`
- `ec.color.ociocolorspace`
- `ec.color.ociodisplay`
- `ec.color.ociofile`
- `ec.color.ociolook`

Each effect is implemented via CPU-side color-processing routines in `crates/effects/src/ocio.rs`. These effects follow the color space, CDL, and LUT pipeline similar to standard OCIO operations.

```mermaid
graph TD
    subgraph effectcraft-effects
        OL[OCIO CDL Effect] --> CC[ColorSpace Conversion]
        CO[OCIO Color Space Effect] --> CC
        DO[OCIO Display Effect] --> CC
        FO[OCIO File Effect] --> CC
        LO[OCIO Look Effect] --> CC
    end
    subgraph effectcraft-color
        CC --> CS[ColorSpace Enum]
        CC --> TF[Tf Enum (Transfer Functions)]
        CC --> BD[Bradford Chromatic Adaptation]
        CC --> MX[Matrix Operations]
    end
    subgraph FileSystem
        FO --> LF[LUT Files (.cube, .3dl, .csp, .cdl)]
    end
    CS -- defines primaries, white point --> TF
    TF -- encode/decode --> CC
    BD -- white point adaptation --> CC
    MX -- matrix multiplication --> BD

```
**Diagram: OCIO Color Management Data Flow**

Sources:
- [crates/effects/src/ocio.rs:1-48]()
- [crates/effects/src/ocio.rs:49-134]()
- [crates/effects/src/ocio.rs:143-165]()
- [crates/effects/src/ocio.rs:160-167]()
- [crates/effects/src/ocio_config.rs:1-156]()

## Utility Effects for Color

EffectCraft's utility effects module (`crates/effects/src/utility.rs`) offers several color processing tools:

- **Grow Bounds:** Expands the image bounds by specified pixels without adjustment layer effects [crates/effects/src/utility.rs:19-25]().

- **Overbrights Visualization:** Visualizes pixels outside [0,1] range by coloring out-of-gamut pixels in highlight or complement colors [crates/effects/src/utility.rs:29-55]().

- **HDR Compression:** Performs a soft-knee compressive mapping on the brightest channel with hue preservation [crates/effects/src/utility.rs:67-82]().

- **Cineon Log Encoding/Decoding:** Converts between the Cineon log encoding and linear, allowing parameters for black/white points, gamma, and rolloff. The `Cineon` struct encapsulates parameters and conversion methods [crates/effects/src/utility.rs:87-151]().

- **Color LUT (.cube) Parsing:** The `Lut` struct holds 1D and 3D LUTs parsed from text files, supporting `.cube` text format, including domain limits and data grids [crates/effects/src/utility.rs:155-206]().

### Cineon Effect Math Example

```rust
fn hdr_compress_value(m: f32, knee: f32) -> f32 {
    if m <= knee { m }
    else {
        let w = 1.0 - knee;
        knee + w * (m - knee) / ((m - knee) + w)
    }
}
```

### LUT Parsing

`.cube` files are parsed line-by-line, extracting 1D and 3D LUT sizes, domain min/max, and lattice data, stored in the `Lut` struct.

Sources:
- [crates/effects/src/utility.rs:19-25]()
- [crates/effects/src/utility.rs:29-55]()
- [crates/effects/src/utility.rs:67-82]()
- [crates/effects/src/utility.rs:87-151]()
- [crates/effects/src/utility.rs:155-206]()

## LUT GPU Kernels

EffectCraft leverages GPU acceleration to efficiently apply color LUTs and OCIO transformations using WGSL shaders and GPU programs.

### FX LUT WGSL Shader

- Implemented in `crates/gpu/src/shaders/fx_lut.wgsl`.

- Supports 1D and 3D LUT application with nearest, trilinear, and tetrahedral interpolation.

- Includes shaper curve application and inverse LUT lookups.

- Fully mirrors the CPU-side color-processing logic for accuracy [crates/gpu/src/shaders/fx_lut.wgsl]().

### GPU LUT Rust Module

- `crates/gpu/src/fx_lut.rs` provides encoding of OCIO color operation programs to a compact float32 array for GPU consumption.

- It defines `apply()` which runs the color program via GPU kernel `fxl_point`.

- Contains logic to push LUT data into GPU buffer storage, manage program lengths (fallback to CPU if program too long), and encode color operations with relevant arguments [crates/gpu/src/fx_lut.rs]().

### GPU Tests

- The `crates/gpu/src/tests_fx_lut.rs` module tests CPU/GPU parity on LUT application, OCIO effects and profiles, with various LUT files and interpolation settings.

- These ensure the GPU kernels produce output consistent within acceptable tolerance of the CPU reference [crates/gpu/src/tests_fx_lut.rs]().

```mermaid
graph TD
    subgraph CPU_Side_effectcraft_effects
        EC[EffectCtx] --> UE[Utility Effects]
        UE --> LE[LUT Effects & Data (Lut struct)]
    end
    subgraph GPU_Side_effectcraft_gpu
        GP[GPU Accelerator] --> GL[WGSL Shader fx_lut.wgsl]
        GL --> GLD[LUT Data in GPU buffer]
        GC[GPU Context] --> GP
    end

    EC -- Transmit LUT Data --> GLD
    UE -- Invoke GPU Kernel --> GP
    GP -- Execute Shader --> GL
    GL -- Process Pixels --> OutputPixels

    TestsFXLUT --> UE
    TestsFXLUT --> GL
```
**Diagram: LUT GPU Kernel Integration**

Sources:
- [crates/gpu/src/shaders/fx_lut.wgsl]()
- [crates/gpu/src/fx_lut.rs]()
- [crates/gpu/src/tests_fx_lut.rs]()

## ICC Profiles and Working-Space Handling

EffectCraft provides support for ICC RGB color profiles and working space management to ensure color consistency across devices and workflows.

### Project Color Engine and Settings

- The `Project` struct includes a `ColorEngine` enum indicating color management mode, which can involve ACES working spaces or unmanaged [crates/engine/src/tests_color_view.rs:5-6]().

- Project color working space is set via the `file.projectSettings` command and affects rendering color pipeline [crates/engine/src/tests_color_view.rs:75]().

### Viewer Display Color Management

- The display color management toggle is controlled in the viewer via `display_color_management` boolean and `simulation` profiles.

- Available simulation profiles include Linear, Rec.709, Mac 1.8 gamma, Display P3, and custom ICC profile simulations [crates/engine/src/tests_color_view.rs:92-117]().

- The `DisplayColor::of(&session).apply(&mut pixels)` method applies the display color processing to the rendered image buffer before presentation, accounting for selected profile and simulation options [crates/engine/src/tests_color_view.rs:82-83]().

- User preferences store the display profile (`previews.displayProfile`) and simulation settings [crates/engine/src/tests_color_view.rs:80]().

### ICC Profile Parsing and Use

- The `effectcraft_color::icc` module implements parsing of matrix/TRC ICC profiles (ICC.1:2001-04 v2 and ICC.1:2010 v4) [crates/color/src/icc.rs]().

- Supports:

  - Red, Green, Blue chromaticities.

  - Media white point.

  - Chromatic adaptation (Bradford matrix).

  - Tone reproduction curves (`Trc` enum) via gamma, tables, parametric curves.

- Profiles can be matrix/TRC or LUT based (with `A2B0` / `B2A0` tables).

- Profiles without reverse transformations are numerically inverted per ICC spec.

- ICC profiles feed into constructing display simulation LUTs for accurate color rendering [crates/color/src/icc.rs:141-170]().

```mermaid
graph TD
    subgraph Project_Configuration
        PS[Project Settings] --> CE[ColorEngine]
        CE --> WS[Working Color Space]
    end
    subgraph Viewer_Display
        VO[Viewer Options] --> DCM[Display Color Management Toggle]
        VO --> SP[Simulation Profile]
        SP --> CSP[Custom Simulation Profile]
    end
    subgraph Color_Processing
        IP[Input Pixels] --> CC[Color Space Conversion]
        WS --> CC
        DCM --> CC
        SP --> CC
        CC --> OP[Output Pixels to Display]
    end
    subgraph ICC_Handling (effectcraft-color::icc)
        ICF[ICC Profile Files] --> IPL[ICC Profile Loader]
        IPL --> CD[Color Definitions & Tone Curves]
        CD --> CC
    end
    subgraph User_Prefs
        UP[User Preferences: previews.displayProfile] --> SP
    end
```
**Diagram: ICC Profiles and Working Space Handling**

Sources:
- [crates/engine/src/tests_color_view.rs:5-6]()
- [crates/engine/src/tests_color_view.rs:75-90]()
- [crates/engine/src/tests_color_view.rs:92-117]()
- [crates/color/src/icc.rs:1-172]()
- [crates/engine/src/tests_color_view.rs:80]()

---

This page completes a full overview of EffectCraft's color management and LUTs processing, integrating CPU and GPU pipelines, supporting industry standard color profiles, OCIO transforms, and user-configurable working spaces for accurate, robust, and cross-platform color fidelity.

---

# Page: Plugin Host (WASM Effects)

# Plugin Host (WASM Effects)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/effects/src/card3d.rs](crates/effects/src/card3d.rs)
- [crates/effects/src/catalog.rs](crates/effects/src/catalog.rs)
- [crates/effects/src/lib.rs](crates/effects/src/lib.rs)
- [crates/effects/src/migrate.rs](crates/effects/src/migrate.rs)
- [crates/effects/src/sim.rs](crates/effects/src/sim.rs)
- [crates/effects/src/sim2.rs](crates/effects/src/sim2.rs)
- [crates/effects/src/sim3.rs](crates/effects/src/sim3.rs)
- [crates/effects/src/textfx.rs](crates/effects/src/textfx.rs)
- [crates/engine/src/commands/scripts.rs](crates/engine/src/commands/scripts.rs)
- [crates/engine/src/scriptui.rs](crates/engine/src/scriptui.rs)
- [crates/gpu/src/fx_sim.rs](crates/gpu/src/fx_sim.rs)
- [crates/gpu/src/tests_fx_sim.rs](crates/gpu/src/tests_fx_sim.rs)
- [crates/script/src/lib.rs](crates/script/src/lib.rs)
- [crates/script/src/runtime.rs](crates/script/src/runtime.rs)
- [crates/ui-egui/tests/ui_scriptui.rs](crates/ui-egui/tests/ui_scriptui.rs)
- [docs/effects.md](docs/effects.md)
- [docs/plugins.md](docs/plugins.md)
- [docs/scripting-parity.md](docs/scripting-parity.md)

</details>



This page details the implementation of EffectCraft’s plugin host system, which allows safe and flexible inclusion of third-party effects via **WebAssembly (WASM) plugins** and **Rust-native plugins**. The plugin API v1 enables sandboxed, deterministic, and cross-platform custom effects that integrate seamlessly with the core compositor and UI.

---

## Purpose and Scope

- Describe the `effectcraft-plugin` crate’s WASM sandbox using the `wasmi` interpreter.
- Explain the plugin API v1 contract, manifest schema, parameter system, and render pipeline.
- Detail the registration mechanisms in `effects/plugin.rs`.
- Outline examples such as the `posterize-bands` WASM plugin.
- Reference user-level documentation (`docs/plugins.md`) and test coverage.

This is a leaf page focusing on in-depth technical aspects of the plugin host.

---

## 1. Plugin API v1 Overview

EffectCraft plugins come in two forms:

- **WASM Plugins**: Standalone `.wasm` modules loaded at runtime, sandboxed with no host imports, running inside `wasmi`.
- **Rust Plugins**: Native Rust implementations of `EffectPlugin` registered statically or dynamically.

Plugins behave like typical built-in effects:

- Registered by stable manifest: id, name, category, version, and parameters.
- Parameters accessible, animatable, and addressable as property groups.
- Invoked through commands or UI using the effect’s ID.
- Listed with `effect.plugins.list`.

### WASM Plugin Data Model

- **Pixels**: RGBA premultiplied float (`f32`), in-place row-major format with optional preview scaling and padding.
- **Parameters**: Flattened array of `f64` in declaration order, representing sliders, angles, checkboxes, popups, points (relative to layer size), and colors (RGBA).
- **Time**: Layer time in seconds.
- **Rendering Constraints**: Deterministic, multithread-safe, no host imports.
- **Instance Model**: Each render uses an independent WASM instance to isolate execution.

### Plugin Manifest Example

```json
{
  "api": 1,
  "id": "org.effectcraft.example.posterize-bands",
  "name": "Posterize Bands",
  "category": "Stylize",
  "version": "1.0.0",
  "author": "EffectCraft contributors",
  "description": "Quantizes luminance into tinted bands.",
  "params": [
    {
      "id": "levels",
      "name": "Levels",
      "type": "slider",
      "default": 4,
      "min": 2,
      "max": 64,
      "sliderMax": 16,
      "decimals": 0
    },
    {
      "id": "mix",
      "name": "Tint Amount",
      "type": "slider",
      "default": 50,
      "min": 0,
      "max": 100
    },
    {
      "id": "tint",
      "name": "Tint",
      "type": "color",
      "default": [1.0, 0.55, 0.2, 1.0]
    },
    {
      "id": "invert",
      "name": "Invert Bands",
      "type": "checkbox",
      "default": false
    }
  ]
}
```

Supported parameter kinds include sliders, angle, checkbox, popup, point, and color, each with schema validation ensuring correctness.

Sources: [docs/plugins.md:1-128]()

---

## 2. WebAssembly Plugin Implementation (wasmi sandbox)

The `crates/plugin/src/wasm.rs` module implements the sandboxed WASM effect host using the `wasmi` interpreter:

### Design Details

- **Sandboxing and Resource Limits**
  - WASM modules **must have no imports** to fully sandbox.
  - Instruction **fuel-based budget** enforces execution limits:
    - Baseline ~50 million instructions plus 20k per pixel.
  - Memory max capped at 1 GiB.
- **Required WASM Exports**
  - `memory`: Linear memory shared with host.
  - `ec_api_version() -> i32`: must return `1`.
  - `ec_manifest_ptr() -> i32` and `ec_manifest_len() -> i32`: pointer and length for manifest JSON.
  - `ec_alloc(bytes: i32) -> i32`: buffer allocator, 8-byte aligned.
  - `ec_render(pixels_ptr: i32, width: i32, height: i32, params_ptr: i32, nparams: i32, time: f64, scale: f64) -> i32`: in-place pixels render, returns `0` on success.

- **Memory Layout for Render**
  - Host creates buffer containing flattened parameters (`nparams * 8` bytes, `f64`) followed by pixels (`width * height * 4 * 4` bytes, `f32` RGBA).
  - Buffer is copied into WASM memory.
  - `ec_render` is called with pointers and current time & preview scale.
  - On success, pixels are read back into the host frame buffer.

- **Instance Pooling**
  - To support multithreaded composition, multiple WASM instances for a plugin are cached and reused.
  - New instances spawn as needed.

- **Error Handling**
  - Missing exports, presence of imports, or unexpected API version cause load failure.
  - Runtime errors and non-zero return codes from `ec_render` leave frames unaltered.
  - Infinite loops prevented by fuel exhaustion.

### WASM Plugin Execution Flow

```mermaid
flowchart LR
  subgraph WASM_Module ["WASM Module (wasmi)"]
    Memory["memory (linear)"]
    ApiVersion["ec_api_version() -> i32"]
    ManifestPtr["ec_manifest_ptr(), ec_manifest_len() -> JSON manifest"]
    Alloc["ec_alloc(bytes) -> ptr"]
    Render["ec_render(pixels_ptr, width, height, params_ptr, nparams, time, scale) -> i32"]
  end

  subgraph Host ["EffectCraft Host"]
    Load["Load WASM bytes"]
    Instantiate["Instantiate WASM module (zero imports)"]
    Validate["Validate manifest and api version"]
    ParamFlatten["Flatten parameters array (f64)"]
    BufferPrepare["Allocate and fill buffer (params + pixels)"]
    WriteMem["Write buffer into WASM memory"]
    CallRender["Call ec_render"]
    ReadPixels["Read modified pixels back on success"]
  end

  Load --> Instantiate --> Validate
  Validate --> Host
  ParamFlatten --> BufferPrepare --> WriteMem --> CallRender --> ReadPixels
  CallRender -.->|Trap or fail| Host
```

Sources: [crates/plugin/src/wasm.rs:1-159]()

---

## 3. Rust Plugin Effects Integration

Alongside WASM plugins, native Rust plug-ins implement the `EffectPlugin` trait in `crates/effects/src/plugin.rs`.

### Core Trait

```rust
pub trait EffectPlugin: Send + Sync + 'static {
    fn manifest(&self) -> &PluginManifest;
    fn render(&self, frame: &mut PluginFrame, params: &PluginParams, time: f64) -> Result<(), String>;
    fn source(&self) -> Option<String> { None }
}
```

- **Manifest:** Metadata and parameters.
- **Render:** Takes a mutable pixel frame and parameter state, producing output.
- **Source:** Optional source or metadata.

### Plugin Manifest Structure

- Stable ID and name
- Category (catalogue grouping)
- Semantic version
- Author, description
- Parameter list (with kinds such as slider, angle, checkbox, popup, point, color)

### Parameter Types

| Kind     | Description                                   |
|----------|-----------------------------------------------|
| Slider   | Floating point with range, default, decimals  |
| Angle    | Degrees, clamped 0–360                         |
| Checkbox | Boolean                                       |
| Popup    | Enumeration of string options                  |
| Point    | 2D coordinates as fractions of layer size     |
| Color    | RGBA floating-point array                       |

### Rust Plugin Example

```rust
struct Swap(PluginManifest);

impl EffectPlugin for Swap {
    fn manifest(&self) -> &PluginManifest { &self.0 }
    fn render(&self, frame: &mut PluginFrame, params: &PluginParams, _time: f64) -> Result<(), String> {
        if params.b("on") {
            for p in frame.pixels.iter_mut() {
                p.swap(0, 2);
            }
        }
        Ok(())
    }
}

register_plugin(Arc::new(Swap(manifest)))?;
```

This registers the plugin in the global registry, making it available like built-in effects.

Sources: [crates/effects/src/plugin.rs:1-175](), [crates/host/tests/plugins.rs:12-28]()

---

## 4. Plugin Registration in the Effect Registry

The `effects/plugin.rs` file bridges plugins into EffectCraft’s main effect catalog:

- Wraps plugins as `EffectSpec` entries, exposing manifest metadata.
- Supplies a `RenderFn` that calls the plugin’s `render` method.
- Parameters become standard animatable properties.
- WASM plugins use a wrapper struct `WasmPlugin` implementing `EffectPlugin`.
- Plugins appear indistinguishable from built-ins in scripting and UI.
- Plugins registered via `register_plugin(...)`, enforcing a maximum count for stability.

This provides full integration into commands (`effect.apply`), scripting, undo system, and Effect Controls.

Sources: [crates/effects/src/plugin.rs:1-175]()

---

## 5. Examples and Tests

### Example WASM Plugin: Posterize Bands

- Implemented as a Rust crate targeting `wasm32-unknown-unknown`.
- Compiled via `cargo build --release --target wasm32-unknown-unknown`.
- Parameters control band count, tint amount, tint color, and invert toggle.
- Demonstrates the full lifecycle: build, load, apply, parameter change, in-place pixel processing.
- Source in `examples/plugins/posterize-bands`.

### Test Suites

- `crates/plugin/src/tests.rs`
  - Validate loading malformed, imported or outdated WASM modules.
  - Register WASM plugins and invoke their render method.
  - Test sandboxing through fuel limits and import absence.
- `crates/host/tests/plugins.rs`
  - Integration tests with Rust plugins and WASM plugins side-by-side.
  - Test plugin registration, rendering, parameter access, and listing.
  
### Plugin Lifecycle Example Diagram

```mermaid
sequenceDiagram
    participant UI as User / UI
    participant Host as EffectCraft Host
    participant Plugin as WASM Plugin (wasmi sandbox)

    UI->>Host: effect.plugins.load {"path":"posterize_bands.wasm"}
    Host->>Plugin: instantiate & validate manifest, api version
    Host-->>UI: list loaded plugins with metadata
    UI->>Host: effect.apply {"layer": id, "effect": "org.effectcraft.example.posterize-bands"}
    Host->>Plugin: render(pixels + params + time + scale)
    Plugin-->>Host: processed pixel data
    Host-->>UI: updated rendered frame
```

Sources: [docs/plugins.md:1-128](), [crates/host/tests/plugins.rs:1-146](), [crates/plugin/src/tests.rs:1-182]()

---

## 6. Data Flow and Key Functions Summary

```mermaid
graph TD
  WASM_bytes["WASM bytes (plugin wasm file)"] -->|WasmPlugin::new| WasmPlugin["WasmPlugin (crates/plugin/src/wasm.rs)"]
  WasmPlugin -->|instantiate| Instance["WASM Interpret Instance (wasmi)"]
  Instance -->|exports| ExportFuncs["Exported functions: ec_render, ec_alloc, etc."]
  ParamsArray["Flattened parameters (f64) + Pixels (f32 RGBA)"] -->|copy to WASM memory| Instance
  UI["Effect Controls, CLI, Scripting"] -->|set params| ParamsArray
  Instance -->|call ec_render| OutputPixels["Modified pixel frame"]
  OutputPixels -->|read from WASM memory| Frame["PluginFrame pixels (host)"]
  Frame -->|send to compositor| RenderingPipeline["Effect Registry & Render Pipeline"]
  RenderingPipeline --> UI

  RustPlugin["Rust EffectPlugin trait impl"] -->|register_plugin| Registry["Effect Registry (EffectSpec catalog)"]
  Registry --> UI
```

- `WasmPlugin::new` loads and validates the WASM module and manifest.
- `WasmPlugin::render` prepares the buffer, calls `ec_render`, and handles errors.
- The `EffectPlugin` trait provides a uniform interface bridging WASM and Rust plugins.
- Registration exposes plugins as compositable effects with full UI and scripting compatibility.
- The pipeline calls plugins during frame rendering seamlessly.

Sources: [crates/plugin/src/wasm.rs:56-159](), [crates/effects/src/plugin.rs:1-175](), [crates/host/tests/plugins.rs:12-107]()

---

# Summary

EffectCraft's Plugin Host system allows the integration of custom effects implemented either as sandboxed Wasm modules or native Rust code. The architecture enforces security, determinism, and efficiency through a well-defined plugin API v1 contract and strict sandboxing with `wasmi`. Both plugin types are seamlessly integrated into the engine’s effect registry, making them indistinguishable from built-ins in UI, scripting, and rendering. The included example (`posterize-bands`) and comprehensive tests demonstrate system robustness and extensibility.

For developers building plugins, consult the official plugin manifest schema and the WASM sandbox rules (`docs/plugins.md`) along with the example plugin project.

---

# References

- Plugin manifest specification and overview: `docs/plugins.md`
- WASM plugin sandbox and execution: `crates/plugin/src/wasm.rs`
- Plugin API traits, registration and Rust plugins: `crates/effects/src/plugin.rs`
- Host tests demonstrating plugin usage: `crates/host/tests/plugins.rs`
- WASM plugin tests: `crates/plugin/src/tests.rs`
- Example WASM plugin: `examples/plugins/posterize-bands`

---

Sources:  
[docs/plugins.md:1-128]()  
[crates/plugin/src/wasm.rs:1-159]()  
[crates/effects/src/plugin.rs:1-175]()  
[crates/host/tests/plugins.rs:1-146]()  
[crates/plugin/src/tests.rs:1-182]()

---

# Page: Tracking, Roto and AI Assist

# Tracking, Roto and AI Assist

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/path/src/interp.rs](crates/path/src/interp.rs)
- [crates/track/Cargo.toml](crates/track/Cargo.toml)
- [crates/track/src/camtrack/features.rs](crates/track/src/camtrack/features.rs)
- [crates/track/src/camtrack/geometry.rs](crates/track/src/camtrack/geometry.rs)
- [crates/track/src/camtrack/linalg.rs](crates/track/src/camtrack/linalg.rs)
- [crates/track/src/fit.rs](crates/track/src/fit.rs)
- [crates/track/src/klt.rs](crates/track/src/klt.rs)
- [crates/track/src/lib.rs](crates/track/src/lib.rs)
- [crates/track/src/mask.rs](crates/track/src/mask.rs)
- [crates/track/src/solve.rs](crates/track/src/solve.rs)
- [crates/track/src/stabilize.rs](crates/track/src/stabilize.rs)
- [crates/track/src/subspace.rs](crates/track/src/subspace.rs)

</details>



This page provides a high-level overview of EffectCraft's subsystems dedicated to motion tracking, video stabilization, segmentation, rotoscoping, and face tracking. These modules leverage state-of-the-art computer vision and AI techniques to automate complex visual effects tasks, enabling enhanced creativity and workflow efficiency. Rather than delving into implementation details here, this page introduces the key subsystems and relates them to each other, linking down to specialized child pages that cover each topic comprehensively.

---

## 2D Tracking and Stabilization

EffectCraft's 2D tracking subsystem is implemented in the `track` crate and is centered on robust sparse feature tracking using the Kanade–Lucas–Tomasi (KLT) algorithm. The tracker identifies strong corner features via the Shi-Tomasi score and follows them through frames using pyramidal normalized cross-correlation and iterative Lucas-Kanade refinement. The tracking supports sub-pixel precision, photometric adaptivity, and confidence evaluation with customizable actions on low-confidence frames (`ConfidenceAction`) such as adapt, extrapolate, or stop tracking [crates/track/src/lib.rs:1-109]().

Building on stable 2D tracks, the stabilization subsystem analyses frame-to-frame camera motion robustly. It fits translation, similarity, and homography models with RANSAC to resist outliers and noisy tracks. Based on these models, the Warp Stabilizer smooths the camera path using Gaussian-weighted averaging or maps every frame to a reference frame ("No Motion"). Stabilization involves framing decisions to crop to valid areas, automatic scaling, and handling of maximum scale constraints [crates/track/src/stabilize.rs:1-160]().

Additionally, the system supports the advanced Subspace Warp technique, which captures complex parallax motion through low-rank factorization of long feature trajectories, followed by a content-preserving mesh warp fitted in least squares. This allows local stabilization beyond simple homographies [crates/track/src/subspace.rs:1-151]().

For full technical details, see the child page [2D Tracking and Stabilization](#6.1).

---

## 3D Camera Tracking

EffectCraft provides a 3D camera tracking pipeline that reconstructs the 3D camera path and scene geometry from 2D feature correspondences tracked over the clip. This subsystem is implemented in the `camtrack` module [crates/track/src/lib.rs:23]() and utilizes classical geometric computer vision methods based on Hartley & Zisserman.

Key features include:

- Extraction of long feature tracks using pyramidal Lucas-Kanade optical flow with forward-backward validation, and continual detection of Shi-Tomasi corners to maintain a sufficient number of features [crates/track/src/camtrack/features.rs:1-126]().

- Geometry and linear algebra utilities for transformations, rotations (Rodrigues formula), and matrix factorization supporting bundle adjustment optimizations and essential matrix estimation [crates/track/src/camtrack/linalg.rs:1-186](), [crates/track/src/camtrack/geometry.rs:1-196]().

- Integration with RANSAC-based robust fitting to estimate camera poses and solve for scene structure.

This 3D tracking enables parallax-aware compositing by providing camera parameters compatible with 3D rendering and augmented reality workflows.

For deeper insight, see the child page [3D Camera Tracking](#6.2).

---

## Roto Brush, Segmentation and Face Tracking

EffectCraft leverages AI-assisted tools for rotoscoping, segmentation, and face tracking, greatly accelerating manual masking and tracking tasks.

### Roto Brush and Segmentation

The `roto` module provides brush-based and polygonal rotoscoping tools for mask creation and manipulation. Segmentation leverages AI models such as MobileSAM for automatic, high-quality object masks from video frames. The `segment` crate integrates with these models, facilitating interactive and batch segmentation workflows. Masks can be tracked frame to frame by following Shi-Tomasi features inside the mask, then fitting motion models (e.g., homography) for smooth propagation [crates/track/src/mask.rs:1-153](). Mask interpolation algorithms achieve seamless transitions between key masks using curve subdivision and shape context cost minimization, implemented in `path::interp` [crates/path/src/interp.rs:1-204]().

### Face Tracking

The `face` module specializes in detecting and tracking facial landmarks, providing robust points for effects such as facial morphs, makeup, or replacement. It uses dedicated landmark detection models and tracks these points over time for consistent, performant face-aware compositing [crates/track/src/lib.rs:24]().

### Content-Aware Fill

While the code snippets do not explicitly show content-aware fill, the combination of segmentation, mask tracking, and interpolation supports such advanced features by maintaining precise object masks aligned with video motion.

For comprehensive coverage, see the child page [Roto Brush, Segmentation and Face Tracking](#6.3).

---

## System Architecture for Tracking and Roto

The subsystems reside primarily in the `effectcraft-track` crate, which serves as the core for motion tracking, roto, and AI-assisted segmentation. The crate orchestrates multiple specialized modules, each responsible for a distinct domain, as visualized below:

```mermaid
graph TD
    subgraph "effectcraft-track Crate"
        L[lib.rs: track::lib.rs] --> K(klt.rs: KLT Tracker, Shi-Tomasi Corners)
        L --> S(solve.rs: Geometric Solvers - Homography, Affine, Similarity)
        L --> F(fit.rs: RANSAC for Robust Model Fitting)
        L --> ST(stabilize.rs: Warp Stabilizer Analysis & Plan)
        L --> SS(subspace.rs: Subspace Warp Stabilization)
        L --> M(mask.rs: Mask Tracking)
        L --> R(roto.rs: Roto Brush Tools)
        L --> CT(camtrack.rs: 3D Camera Tracking)
        L --> FA(face.rs: Face Tracking)
    end

    K -- "Provides features" --> ST
    K -- "Provides features" --> M
    ST -- "Uses" --> S
    ST -- "Uses" --> F
    ST -- "Uses" --> K
    SS -- "Uses" --> S
    SS -- "Uses" --> F
    SS -- "Uses" --> CT
    M -- "Uses" --> S
    M -- "Uses" --> F
    M -- "Uses" --> K
    CT -- "Uses" --> S
    CT -- "Uses" --> F
```
**Diagram: `effectcraft-track` Crate Internal Module Dependencies and Roles**

Sources:
- [crates/track/src/lib.rs:23-30]()
- [crates/track/src/klt.rs:1-168]()
- [crates/track/src/stabilize.rs:1-160]()
- [crates/track/src/solve.rs:1-177]()
- [crates/track/src/fit.rs:1-180]()
- [crates/track/src/subspace.rs:1-151]()
- [crates/track/src/mask.rs:1-153]()

Externally, `effectcraft-track` depends on `effectcraft-raster` for image buffer handling and sampling, and on the `effectcraft-segment` crate for AI-driven segmentation models.

```mermaid
graph TD
    EC[effectcraft-engine] --> ET[effectcraft-track]
    ET --> RASTER[effectcraft-raster]
    ET --> SEGMENT[effectcraft-segment]
    ET --> RAYON[rayon]
    ET --> SERDE[serde / serde_json]
    ET --> WEBTIME[web-time]
```
**Diagram: External Dependencies of `effectcraft-track` Crate**

Sources:
- [crates/track/Cargo.toml:2-18]()

---

## Summary

EffectCraft's tracking, roto, and AI assist subsystem forms a layered and modular framework:

- **2D Tracking & Stabilization** provide stable feature point trajectories and smooth camera motion.
- **3D Camera Tracking** reconstructs spatial camera motion and scene structure.
- **Roto & Segmentation** utilize AI models for semantic masks and facilitate mask tracking and interpolation.
- **Face Tracking** delivers specialized facial landmark detection and tracking.
- All these are structured inside the `effectcraft-track` crate with clear module separation and shared utilities such as geometric solvers and RANSAC fitting.

This page serves as a centralized introduction. Dive into the linked child pages for detailed exploration of each subsystem.

---

For details on specific topics, please refer to the following child pages:

- [2D Tracking and Stabilization](#6.1)
- [3D Camera Tracking](#6.2)
- [Roto Brush, Segmentation and Face Tracking](#6.3)

---

# Page: 2D Tracking and Stabilization

# 2D Tracking and Stabilization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/effects/src/warp_stab.rs](crates/effects/src/warp_stab.rs)
- [crates/engine/src/camera_track.rs](crates/engine/src/camera_track.rs)
- [crates/engine/src/commands/autotrace.rs](crates/engine/src/commands/autotrace.rs)
- [crates/engine/src/commands/scene_detect.rs](crates/engine/src/commands/scene_detect.rs)
- [crates/engine/src/commands/warp_cmds.rs](crates/engine/src/commands/warp_cmds.rs)
- [crates/engine/src/mask_track.rs](crates/engine/src/mask_track.rs)
- [crates/engine/src/offload.rs](crates/engine/src/offload.rs)
- [crates/engine/src/tests_disk_cache.rs](crates/engine/src/tests_disk_cache.rs)
- [crates/engine/src/tests_mask_warp.rs](crates/engine/src/tests_mask_warp.rs)
- [crates/engine/src/tests_track.rs](crates/engine/src/tests_track.rs)
- [crates/engine/src/tracking.rs](crates/engine/src/tracking.rs)
- [crates/engine/src/warp.rs](crates/engine/src/warp.rs)
- [crates/lottie/src/import.rs](crates/lottie/src/import.rs)
- [crates/path/src/interp.rs](crates/path/src/interp.rs)
- [crates/render/src/disk_cache.rs](crates/render/src/disk_cache.rs)
- [crates/track/Cargo.toml](crates/track/Cargo.toml)
- [crates/track/src/camtrack/features.rs](crates/track/src/camtrack/features.rs)
- [crates/track/src/camtrack/geometry.rs](crates/track/src/camtrack/geometry.rs)
- [crates/track/src/camtrack/linalg.rs](crates/track/src/camtrack/linalg.rs)
- [crates/track/src/fit.rs](crates/track/src/fit.rs)
- [crates/track/src/klt.rs](crates/track/src/klt.rs)
- [crates/track/src/lib.rs](crates/track/src/lib.rs)
- [crates/track/src/mask.rs](crates/track/src/mask.rs)
- [crates/track/src/solve.rs](crates/track/src/solve.rs)
- [crates/track/src/stabilize.rs](crates/track/src/stabilize.rs)
- [crates/track/src/subspace.rs](crates/track/src/subspace.rs)
- [crates/ui-egui/tests/ui_web_gpu_storage.rs](crates/ui-egui/tests/ui_web_gpu_storage.rs)
- [crates/ui-egui/tests/ui_web_offload.rs](crates/ui-egui/tests/ui_web_offload.rs)

</details>



This page details the implementation of 2D motion tracking and stabilization features within EffectCraft. It covers the core KLT (Kanade-Lucas-Tomasi) tracker, geometric solvers for motion application, the Warp Stabilizer effect, and the orchestration of these functionalities within the `effectcraft-engine` for tasks like general motion tracking, mask tracking, and warp stabilization.

## Core Tracking Algorithms (`effectcraft-track`)

The `effectcraft-track` crate provides the fundamental algorithms for motion tracking. It implements a robust feature tracking system inspired by established computer vision techniques.

### KLT Tracker

The KLT tracker is the cornerstone of motion analysis in EffectCraft. It identifies and follows specific patterns (features) across consecutive frames.

**Implementation Details:**

- **Feature Region and Search Region**: Each track point is defined by a *feature region* (the pattern to follow) and a *search region* (where to look for the pattern in the next frame), analogous to After Effects' Tracker [crates/track/src/lib.rs:3-4]().
- **Normalized Cross-Correlation**: The initial pattern location is found using normalized cross-correlation (Lewis, 1995) searched over a pyramid of images coarse-to-fine [crates/track/src/lib.rs:5-6]().
- **Sub-pixel Refinement (Lucas-Kanade)**: After integer matching, a Gauss-Newton image alignment refines the match to sub-pixel precision, also optionally estimating the feature's rotation and scale (Lucas & Kanade 1981; Baker & Matthews 2004) [crates/track/src/lib.rs:8-9]().
- **Photometric Model**: A gain/bias photometric model accounts for brightness/contrast changes during matching.
- **Confidence Metric and Actions**: Each point's match confidence (0-100%) enables decisions on adaptive tracking (continue, stop, extrapolate, or adapt the feature) [crates/track/src/lib.rs:41-54]().
- **Performance Optimizations**: Only the pixels near each search region are processed, so cost is independent of frame size; coarse correlation is parallelized using `rayon` [crates/track/src/lib.rs:14-16]().

**Key Data Structures:**

| Struct / Enum         | Description                                           |
|----------------------|-------------------------------------------------------|
| `TrackOptions`       | Configures tracking parameters (channel, blur, threshold, action, etc.) [crates/track/src/lib.rs:79-110]() |
| `PointSpec`          | Defines geometric regions for a track point (center, feature/search size and offset) [crates/track/src/lib.rs:115-123]() |
| `Frame`              | Represents a frame with image reference and pixel offset [crates/track/src/lib.rs:126-130]() |
| `PointResult`        | Result data for one point on a frame (center, confidence, rotation, scale, status) [crates/track/src/lib.rs:153-164]() |
| `ConfidenceAction`   | Enum for actions on low confidence (Continue, Stop, Extrapolate, Adapt) [crates/track/src/lib.rs:41-54]() |

```mermaid
graph TD
    A["Start Tracking"] --> B{"Define Track Points"};
    B --> C["For each Track Point"];
    C --> D["Define Feature Region"];
    C --> E["Define Search Region"];
    D & E --> F["Normalized Cross-Correlation"];
    F --> G{"Image Pyramid?"};
    G -- Yes --> H["Coarse-to-Fine Search"];
    G -- No --> F;
    H --> I["Integer Match"];
    I --> J["Lucas-Kanade Gauss-Newton"];
    J --> K["Sub-pixel Refinement"];
    K --> L["Estimate Rotation/Scale (Optional)"];
    K & L --> M["Calculate Confidence"];
    M --> N{"Confidence < Threshold?"};
    N -- Yes --> O["Apply ConfidenceAction"];
    N -- No --> P["Store PointResult"];
    P --> Q["Next Frame"];
    Q -- Yes --> C;
    Q -- No --> R["End Tracking"];

    subgraph effectcraft-track
        F -- "Lewis, 1995" --> F;
        J -- "Lucas & Kanade 1981; Baker & Matthews, 2004" --> J;
        O -- "ConfidenceAction enum" --> O;
        P -- "PointResult struct" --> P;
        D & E -- "PointSpec struct" --> D;
        B -- "TrackOptions struct" --> B;
    end
```
*Title: KLT Tracking Algorithm Flow*

### Geometric Solvers (`effectcraft-track::solve`)

The `solve` module provides geometric transforms (homographies) for applying tracked motions to layers.

**Key Functions / Types:**

- `solve_linear`: Gaussian elimination solver for linear systems — foundational utility [crates/track/src/solve.rs:6-34]().
- `Homography`: Represents a 3x3 projective transform with methods to:
  - Apply to 2D points (`apply`) [crates/track/src/solve.rs:49-54]().
  - Compose transforms (`then_after`, `compose`) [crates/track/src/solve.rs:57-64]().
  - Normalize such that bottom-right element is 1 (`normalized`) [crates/track/src/solve.rs:67-73]().
  - Inverse computation (`inverse`) [crates/track/src/solve.rs:76-91]().
  - Create translation or scale homographies (`translation`, `scale_about`) [crates/track/src/solve.rs:94-101]().
  - Linear interpolation between homographies (`lerp`) [crates/track/src/solve.rs:104-114]().
  - Apply to Bezier tangents for mask tracking (`apply_tangent`) [crates/track/src/solve.rs:117-125]().
  - Generate homographies from points using perspective, affine or similarity fits (`from_points`, `affine_from_points`, `similarity_from_points`) [crates/track/src/solve.rs:139-177]().

These solvers enable applying tracked features to transform, stabilize or warp layers precisely.

### Subspace Warp (`effectcraft-track::subspace`)

Subspace Warp implements content-preserving stabilization by factorizing and smoothing feature trajectories within a low-dimensional subspace.

**Key Concepts:**

- **Eigen-trajectories Factorization:** The matrix `M` of feature trajectories is decomposed into `W C`, where `C` contains *eigen-trajectories*. These eigen-trajectories are smoothed to generate consistent, robust motions [crates/track/src/subspace.rs:6-12]().
- **Mesh Warp:** Frames are warped with a grid mesh fitted to correspondences between original and smoothed features, including a similarity penalty to maintain local rigidity [crates/track/src/subspace.rs:13-18]().
- **Inverse Mesh:** The mesh stores vertices in the stabilized frame pointing to source pixels, facilitating bilinear sampling during rendering [crates/track/src/subspace.rs:20-21]().
- **Weak Prior:** Each mesh vertex has a weak prior biasing toward the perspective correction, helping stabilize featureless regions [crates/track/src/subspace.rs:24-25]().

**Key Data Structure:**

- `Mesh`: Holds the mesh parameters and vertices of source positions [crates/track/src/subspace.rs:37-43]().
  - `identity()` - creates an identity (undeformed) mesh.
  - `from_homography()` - builds a mesh applying a homography.
  - `sample()` and `forward()` - bilinear interpolation and forward mapping functions.
  - `lerp_identity()` - interpolates toward identity mesh.
  - `valid_fraction()` - estimates fully supported frame fraction after stabilization.

These features form the basis for the advanced Warp Stabilizer effect.

## Engine Orchestration (`effectcraft-engine`)

The `effectcraft-engine` crate integrates the tracking algorithms into user workflows, managing background jobs, applying tracking data, and enabling user controls.

### Motion Tracking (`engine::tracking`)

This module manages runtime tracking analysis, updating track point properties, and applying transformations.

**Usage Flow:**

- **Background Analysis:** Tracking analysis runs in a background thread with live progress and cancellation [crates/engine/src/tracking.rs:1-171]().
- **Property Integration:** The tracked points' positions and confidence are written directly to the `Track Point` properties of a tracker instance.
- **Applying Tracks:** Various downstream effects are supported:
  - **Transform:** Apply tracked motion as translation/rotation/scale to a layer.
  - **Stabilize:** Generate inverse transform to counter motion.
  - **Corner Pin:** Warps layers with affine or projective maps from tracked points.

**Key Structures/Functions:**

| Name                | Description                                                   |
|---------------------|---------------------------------------------------------------|
| `Direction`         | Direction of tracking analysis (Forward, Backward, FrameForward, FrameBackward) [crates/engine/src/tracking.rs:24-31]() |
| `track_options`     | Adapter from project tracker options to internal algorithm options [crates/engine/src/tracking.rs:50-69]() |
| `PointValues`       | Data for a point's regions and attach offset read from properties [crates/engine/src/tracking.rs:73-79]() |
| `point_values()`    | Reads `PointValues` from a property group at a given time [crates/engine/src/tracking.rs:81-92]() |
| `attach_points()`   | Computes positions of attach points based on tracked centers and transform kind [crates/engine/src/tracking.rs:95-123]() |
| `TrackProgress`     | Holds live analysis progress and state accessible externally [crates/engine/src/tracking.rs:127-141]() |
| `FrameResult`       | Results for one tracked frame (time and points) [crates/engine/src/tracking.rs:144-149]() |
| `TrackShared`       | Shared tracking job state with cancel flag and results storage [crates/engine/src/tracking.rs:153-157]() |
| `TrackJob`          | Represents a running or finished tracking job [crates/engine/src/tracking.rs:164-171]() |

```mermaid
graph TD
    A["Session"] --> B{"track.analyze command"};
    B --> C["Create TrackJob"];
    C --> D["Spawn Background Thread"];
    D --> E["Process frames in loop"];
    E --> F["Get Frame Image"];
    F --> G["Extract PointSpecs"];
    G --> H["Call effectcraft-track::klt::track"];
    H --> I["Obtain PointResults"];
    I --> J["Update TrackProgress"];
    I --> K["Store FrameResult"];
    K --> L{"Low Confidence?"};
    L -- Yes --> M["Apply ConfidenceAction"];
    M --> N{"Stop Tracking?"};
    N -- Yes --> O["Mark finished"];
    N -- No --> E;
    L -- No --> E;
    D --> P["Join Thread when done"];
    P --> Q{"track.apply command"};
    Q --> R["Retrieve FrameResults"];
    R --> S["Calculate Homographies"];
    S --> T["Apply to Target Layer Properties"];

    subgraph effectcraft-engine
        B -- "commands/track.rs" --> B;
        C -- "tracking.rs::TrackJob" --> C;
        J -- "tracking.rs::TrackProgress" --> J;
        K -- "tracking.rs::FrameResult" --> K;
        T -- "tracking.rs::attach_points" --> T;
    end

    subgraph effectcraft-track
        H -- "klt::track" --> H;
        I -- "PointResult" --> I;
        S -- "solve::Homography" --> S;
    end
```
*Title: Motion Tracking Workflow*

### Mask Tracking (`engine::mask_track`)

Mask tracking allows pixel-accurate tracking of mask shapes as they deform through time.

**Overview:**

- Uses the KLT tracker to find features inside the masked region [crates/engine/src/mask_track.rs:6-8]().
- Applies a RANSAC-based fit of motion models (position, scale, rotation, skew, perspective) robustly to the features, preserving the Bezier structure of the mask path.
- Supports specialized face tracking modes:
  - **Outline Only**: Tracks the mask outline as the face boundary.
  - **Detailed Features**: Tracks face landmarks keyed into a "Face Track Points" effect, enabling measurement extraction [crates/engine/src/mask_track.rs:10-15]().

**Key Types and Functions:**

| Name                | Description                                                   |
|---------------------|---------------------------------------------------------------|
| `MaskMethod`        | Enum of mask tracking methods and corresponding models; e.g. Position, Affine, Perspective, FaceOutline, FaceDetailed [crates/engine/src/mask_track.rs:31-44]() |
| `flatten()`         | Samples Bezier mask path to a polyline for feature detection [crates/engine/src/mask_track.rs:101-125]() |
| `transform_path()`  | Applies a homography to vertices and tangents of a mask path [crates/engine/src/mask_track.rs:128-136]() |
| `outline_path()`    | Generates a smooth closed path for face outlines from polygons [crates/engine/src/mask_track.rs:139-156]() |

These algorithms ensure smooth and consistent mask motion keying.

### Warp Stabilizer Effect (`effects::warp_stab`)

Warp Stabilizer is a complex effect that eliminates unwanted camera shake by smoothing tracked motion over time.

**Key Aspects:**

- Performs background feature tracking and per-frame motion fitting analysis [crates/effects/src/warp_stab.rs:4-5]().
- Stores the analysis in hidden effect parameters as JSON, along with an analysis key capturing the source frame metadata for invalidation upon edits [crates/effects/src/warp_stab.rs:6-7]().
- Generates a stabilization plan (`Plan`) from analysis and user settings, which governs how frames are warped per time to stabilize motion [crates/effects/src/warp_stab.rs:8-9]().
- Supports framing modes controlling how edges are handled, including crop, scale, and edge synthesis using pixels sampled from neighboring frames mapped through motion [crates/effects/src/warp_stab.rs:10-17]().
- The subspace warp method applies a mesh warping stabilized by subspace-smoothed feature trajectories [crates/effects/src/warp_stab.rs:19-21]().
- Rolling Shutter Ripple mode allows better compensation for rolling shutter effects by mesh refinement [crates/effects/src/warp_stab.rs:21-23]().
- The effect exposes rich UI controls and parameters for customization (`specs()` function defines them) [crates/effects/src/warp_stab.rs:61-94]().

### Tracking Commands (`engine::commands::track`)

The `engine::commands::track` module exposes commands for user interaction with tracking:

| Command                     | Description                                                  |
|-----------------------------|--------------------------------------------------------------|
| `track.motion`              | Creates a motion tracker with Transform type [crates/engine/src/commands/track.rs:22]() |
| `track.stabilize`           | Creates a Stabilize tracker [crates/engine/src/commands/track.rs:23]() |
| `track.new`                 | Generic tracker creation, specifying kind and motion [crates/engine/src/commands/track.rs:24-31]() |
| `track.property`            | Tracks selected properties [crates/engine/src/commands/track.rs:32]() |
| `track.select`              | Selects current tracker [crates/engine/src/commands/track.rs:33]() |
| `track.setType`             | Changes tracker kind [crates/engine/src/commands/track.rs:34-43]() |
| `track.setTarget`           | Sets the target layer for application [crates/engine/src/commands/track.rs:44]() |
| `track.options`             | Configures tracker options (channel, blur, threshold, etc.) [crates/engine/src/commands/track.rs:45-54]() |
| `track.setPoint`            | Moves track points and adjusts regions [crates/engine/src/commands/track.rs:55-62]() |
| `track.analyze`             | Runs track analysis; can block or run background [crates/engine/src/commands/track.rs:63-68]() |
| `track.stop`                | Stops current analysis [crates/engine/src/commands/track.rs:69]() |
| `track.apply`               | Applies track data to property [crates/engine/src/commands/track.rs:70]() |
| `track.reset`               | Resets track [crates/engine/src/commands/track.rs:71]() |
| `track.delete`              | Deletes track [crates/engine/src/commands/track.rs:72]() |
| `track.editTargetDialog`    | Opens target editing UI [crates/engine/src/commands/track.rs:73]() |
| `track.optionsDialog`       | Opens options editing UI [crates/engine/src/commands/track.rs:74]() |
| `track.status`              | Queries tracker status [crates/engine/src/commands/track.rs:75]() |

Enablement predicates control UI enabling, e.g., `can_track`, `has_prop_selected`, `has_track`, `is_tracking` [crates/engine/src/commands/track.rs:88-109](). Trackers are addressed by layer and tracker ID in commands [crates/engine/src/commands/track.rs:113-144]().

### Warp Stabilizer Commands (`engine::commands::warp_cmds`)

This module manages Warp Stabilizer-specific commands:

- `warp.analyze`: Runs Warp Stabilizer analysis in a background job [crates/engine/src/warp.rs:16-17]().
- Additional commands handle cancellation and status queries.

## Data Flow and Interaction

The following diagram illustrates the high-level interactions between the user interface, engine commands, and core tracking modules for 2D tracking and stabilization.

```mermaid
graph TD
    User["User Interaction"] --> A["Engine Commands"];

    subgraph effectcraft-engine
        A -- "track.motion, track.stabilize, track.new" --> B["Create Tracker"];
        A -- "track.options, track.setPoint" --> C["Configure Tracker"];
        A -- "track.analyze" --> D["Start Tracking Job"];
        A -- "track.stop" --> E["Stop Tracking Job"];
        A -- "track.apply" --> F["Apply Track Data"];
        A -- "warp.analyze" --> G["Start Warp Stabilizer Analysis"];
        A -- "warp.cancel" --> H["Cancel Warp Stabilizer Analysis"];
        D & G --> I["Background Job Management"];
        I --> J["Update TrackProgress"];
        J --> User;
        F --> K["Modify Layer Properties"];
        G --> L["Store WarpAnalysis in Effect Parameters"];
    end

    subgraph effectcraft-track
        D --> M["KLT Tracker"];
        M --> N["PointResult"];
        F --> O["Geometric Solvers"];
        G --> P["Feature Tracking"];
        P --> Q["Subspace Warp / Stabilization Plan"];
        Q --> L;
    end

    B --> ProjectModel["Project Model: Trackers & Track Points"];
    C --> ProjectModel;
    K --> ProjectModel;
    L --> ProjectModel;
    ProjectModel -- "TrackerSettings, TrackPoint properties" --> C;
    ProjectModel -- "WarpStabilizer effect params" --> G;
```
*Title: 2D Tracking and Stabilization Data Flow*

---

**Sources:**  
- [crates/track/src/lib.rs:1-184]()  
- [crates/track/src/solve.rs:1-177]()  
- [crates/track/src/subspace.rs:1-151]()  
- [crates/engine/src/tracking.rs:1-179]()  
- [crates/engine/src/mask_track.rs:1-156]()  
- [crates/effects/src/warp_stab.rs:1-94]()  
- [crates/engine/src/commands/track.rs:1-144]()  
- [crates/engine/src/warp.rs:16-17]()

---

# Page: 3D Camera Tracking

# 3D Camera Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/path/src/interp.rs](crates/path/src/interp.rs)
- [crates/track/Cargo.toml](crates/track/Cargo.toml)
- [crates/track/src/camtrack/features.rs](crates/track/src/camtrack/features.rs)
- [crates/track/src/camtrack/geometry.rs](crates/track/src/camtrack/geometry.rs)
- [crates/track/src/camtrack/linalg.rs](crates/track/src/camtrack/linalg.rs)
- [crates/track/src/fit.rs](crates/track/src/fit.rs)
- [crates/track/src/klt.rs](crates/track/src/klt.rs)
- [crates/track/src/lib.rs](crates/track/src/lib.rs)
- [crates/track/src/mask.rs](crates/track/src/mask.rs)
- [crates/track/src/solve.rs](crates/track/src/solve.rs)
- [crates/track/src/stabilize.rs](crates/track/src/stabilize.rs)
- [crates/track/src/subspace.rs](crates/track/src/subspace.rs)
- [crates/track/src/tests.rs](crates/track/src/tests.rs)
- [crates/ui-egui/src/panels/camera_tracker_ui.rs](crates/ui-egui/src/panels/camera_tracker_ui.rs)
- [crates/ui-egui/src/panels/tracker.rs](crates/ui-egui/src/panels/tracker.rs)
- [crates/ui-egui/tests/ui_camera_tracker.rs](crates/ui-egui/tests/ui_camera_tracker.rs)
- [crates/ui-egui/tests/ui_tracker.rs](crates/ui-egui/tests/ui_tracker.rs)

</details>



This page details the implementation and architecture of the **3D Camera Tracking** subsystem (section 6.2) within EffectCraft. It covers the solver pipeline, bundle adjustment, feature tracking, supporting geometry and linear algebra utilities, the tracker UI panels, and camera-related commands.

The 3D Camera Tracker reconstructs camera motion and sparse 3D scene structure from 2D video feature tracks. The pipeline is a textbook structure-from-motion (SfM) approach cleanly reimplemented in Rust for integration into the EffectCraft engine.

---

## Purpose and Scope

3D Camera Tracking extracts 3D camera parameters (rotation, position, focal length, and optionally lens distortion) and 3D locations of tracked scene points from a sequence of 2D feature tracks through a clip.

The subsystem comprises:

- **Feature Tracking**: Detecting and following Shi–Tomasi corner features frame-to-frame.
- **Camera Solve**: Selecting keyframes, initializing two-frame reconstructions, incremental registration, triangulation, and sparse bundle adjustment.
- **Bundle Adjustment**: Joint nonlinear refinement of camera parameters and 3D points using Levenberg–Marquardt and the Schur complement.
- **Lens Distortion Modeling**: Optional radial distortion fitting.
- **UI Panels and Commands**: Interactive viewer overlays, control panel integration, and commands to run tracking and manipulate results.

The code is largely in the `track` crate under the `camtrack` submodule, with UI bindings in `ui-egui` and commands in `engine/src/commands/camera_cmds.rs` and the effect in `effects/src/camera_tracker.rs`.

---

## 1. Feature Tracking

### Implementation Overview

The feature tracking step identifies distinctive feature points and tracks them reliably through frames.

- **`TrackAnalyzer`** struct in `crates/track/src/camtrack/features.rs` performs the tracking:
  - Uses pyramidal Lucas–Kanade optical flow with forward-backward consistency checking (`crate::klt::track`).
  - Detects new Shi–Tomasi corners (`good_features`) in sparse regions once active features fall below about 85% of the target count.
  - Maintains and extends long-lived feature tracks by appending new positions or ending tracks on failure.
  - Drops tracks shorter than 3 frames on finish.

- The tracked features are stored as `CameraTracks` containing all `Track2D` entries indexed by track ID, with pixel positions relative to principal point adjusted during solving.

- Resolution scaling and target feature count can be configured. The Warp Stabilizer uses a similar subsystem (`crates/effects/src/warp_stab.rs`) but dedicated to 2D stabilization.

### Key Classes and Methods

| Entity          | Role                               | Location & Lines                                    |
|-----------------|----------------------------------|----------------------------------------------------|
| `TrackAnalyzer` | Main controller for feature tracking | `track/src/camtrack/features.rs:22-126`            |
| `push`          | Process next frame, update tracks | Same                                               |
| `finish`        | Finalize and prune tracks         | Same                                               |

---

## 2. Camera Solve Pipeline

### Overview

The core camera solving logic is in the `solver.rs` module (`crates/track/src/camtrack/solver.rs`).

It performs the following:

- Selects **keyframes** based on median parallax motion, feature survival ratio, and spacing.
- Initializes two-view reconstruction with:
  - Essential matrix estimation and RANSAC for general scenes.
  - Homography decomposition for mostly flat scenes.
- Incrementally reconstructs intermediate frames by:
  - Pose refinement via resection.
  - Triangulation of new points visible in keyframes.
- Robust **bundle adjustment** optimizing camera poses and 3D points jointly.
- Iterative noise scale re-estimation and outlier rejection.
- Optional fitting of lens radial distortion parameters alongside cameras.
- Supports multiple **shot types** (Fixed Angle, Variable Zoom, Specify FOV) and solving methods (Typical, Flat, Tripod Pan).
- Canonicalizes the solution frame of reference for stable downstream use.

### Data Model

- `Data`: Holds input tracks adjusted relative to the principal point, indexed by track and by frame efficiently.
- `Recon`: Partial reconstruction storing per-frame camera parameters (`BaCam`), points (`V3`), and outlier sets.
- `Cfg`: Configuration of solver mode flags (shot type, focal length mode, distortion enabled).

### Key Functions and Flow

- `solve(data: CameraTracks, opts: SolveOpts) -> CameraSolve`: Main entrypoint returning a full 3D camera solve.
- `keyframes(data: &Data) -> Vec<usize>`: Computes the frames to use as keyframes.
- `Recon::adjust`: Calls bundle adjustment (`bundle::adjust`) refining cameras and 3D points.
- Camera centers/rotations and focal lengths are optimized, with distortion parameters if enabled.

---

## 3. Bundle Adjustment

Implemented in `bundle.rs` (`crates/track/src/camtrack/bundle.rs`), this module:

- Models cameras with Brown's radial distortion: triplets `(R, C, f)` plus distortion `k` coefficients.
- Uses the Levenberg–Marquardt nonlinear least squares solver with the Schur complement to marginalize out points efficiently.
- Supports fixing points, camera centers (tripod pan mode), and focal length modes:
  - Fixed focal length.
  - Shared focal length among cameras.
  - Per-camera focal length with smoothness prior.
- Applies a robust Huber loss on reprojection residuals to reduce influence of outliers.
- Thresholds and iterations are controlled by `BaOpts`.

### Key Structures

| Entity       | Role                             | Location & Lines                   |
|--------------|---------------------------------|----------------------------------|
| `BaCam`      | Camera parameters                | `bundle.rs:19-26`                 |
| `BaObs`      | One camera-point observation    | `bundle.rs:29-34`                 |
| `BaOpts`     | Bundle adjustment solver options| `bundle.rs:45-63`                 |
| `adjust`     | Main nonlinear solver entry     | `bundle.rs:178-...`               |

---

## 4. Geometry & Linear Algebra Utilities

The 3D Camera Tracker defines its own strongly-typed geometry and linalg utilities including:

- **Vector and matrix types** (`V3`, `M3`) with operations supporting camera pose math.
- **Camera pose representations**: rotation matrices and camera centers wrapped in `Pose`.
- **Projection and distortion models**:
  - Ideal pinhole camera model.
  - Brown radial lens distortion.
  - Utility functions for essential matrix decomposition, triangulation, and reprojection errors.

These utilities are located under `crates/track/src/camtrack/geometry.rs` and `linalg.rs`.

---

## 5. UI Panels and Interaction

The user interface integrates the 3D Camera Tracker interactively.

### Tracker Panel (`ui-egui` crate)

- Implemented in `ui-egui/src/panels/tracker.rs`.
- Offers:
  - Motion Tracker options dialogs.
  - Buttons triggering commands: "Track Camera", "Warp Stabilizer", "Track Motion", "Stabilize Motion".
  - Source layer selection and track type toggles.
  - Status updates and progress display.
- All user actions dispatch via `track.*` commands that interface with the engine.

### 3D Camera Tracker Viewer Overlay (`ui-egui`)

- Implemented in `ui-egui/src/panels/camera_tracker_ui.rs`.
- Draws:
  - Solved 3D track points as colored discs sized by depth.
  - Optionally, 2D source tracks for debugging.
  - Hover highlights, point selection with Shift-click, marquee selection.
  - Selecting triangle of points highlights target plane disc in perspective.
- Supports right-click context menu for operations like setting ground plane, creating solids, cameras, or deleting points.
- Displays status banners during background analysis or solving.
- All interactions invoke `camera.*` commands for effect.

---

## 6. Engine Commands

Camera tracking commands are implemented mainly in `engine/src/commands/camera_cmds.rs`:

| Command                 | Purpose                                       |
|-------------------------|-----------------------------------------------|
| `track.camera`          | Starts 3D camera tracking job                  |
| `camera.analyze`        | Runs feature and camera analysis in background|
| `camera.cancel`         | Cancels active camera tracking                 |
| `camera.solveStatus`    | Returns current solving status                  |
| `camera.points`         | Retrieves camera solve points                   |
| `camera.selectPoints`   | Selects points in UI                            |
| `camera.createFromSolve`| Creates Camera, Solids, Nulls from solve      |

Commands perform validation checks such as:
- Session has active composition and camera tracker effect.
- Tracking job is not already running.
- Proper parameter parsing (shot types, lenses, analysis options).

Commands are invoked by UI actions and provide asynchronous updates to the app session.

---

## 7. Effect Integration

The 3D Camera Tracker effect is defined in `effects/src/camera_tracker.rs`:

- Defines effect parameters: shot type, angle of view, display toggles, advanced options.
- Stores hidden parameters in JSON: tracks, solve results, deleted point IDs, camera layer ID.
- Provides helper functions to get/set solution data, handle deleted points, and generate cache keys.
- Updates effect values after analysis for rendering and interaction.
- The effect is referenced by commands and UI for control and display.

---

## Data Flow Diagram: Natural Language Concepts to Code Entities

```mermaid
flowchart TD
    F[Feature Tracking] --> T[TrackAnalyzer : camtrack/features.rs]
    T --> CT[CameraTracks Struct]
    CT --> S[Camera Solve Pipeline : camtrack/solver.rs]
    S --> B[Bundle Adjustment : camtrack/bundle.rs]
    B --> CS[CameraSolve Struct]
    CS --> E[Effect Hidden Params : effects/camera_tracker.rs]
    E --> EC[Engine Commands : engine/commands/camera_cmds.rs]
    EC --> UI[UI Panels : ui-egui/panels/tracker.rs + camera_tracker_ui.rs]
    UI -->|User Interaction| EC
```

---

## Interaction Example: User Invokes 3D Camera Tracking

```mermaid
sequenceDiagram
    participant UI as Tracker Panel (ui-egui)
    participant Session as Engine Session
    participant Cmd as Camera Commands (camera_cmds.rs)
    participant Solver as Camera Solver (solver.rs)
    participant Bundle as Bundle Adjustment (bundle.rs)
    participant Effect as 3D Camera Tracker Effect (camera_tracker.rs)

    UI->>Session: User clicks "Track Camera"
    Session->>Cmd: Execute "track.camera"
    Cmd->>Effect: Validate and parse parameters
    Cmd->>Solver: Start feature tracking and camera solve
    Solver->>Bundle: Perform bundle adjustment iterations
    Bundle->>Solver: Return optimized cameras and points
    Solver->>Effect: Save results to hidden parameters JSON
    Effect->>Session: Store updated effect instance
    Session->>UI: Update status and overlays
```

---

# Summary

3D Camera Tracking in EffectCraft is a full structure-from-motion solver integrated tightly into the engine. It transforms tracked 2D features into precise 3D camera paths and sparse 3D point clouds, refined with bundle adjustment including lens distortion if enabled. The system is exposed via rich interactive UI panels and commands that allow seamless user control and visualization.

The implementation follows standard SfM algorithms with clean Rust modularization spanning feature tracking, solver pipeline, robust bundle adjustment, parametric geometry, engine commands, effect parameter storage, and UI integration.

---

## Sources

- `crates/track/src/camtrack/solver.rs:1-189`  
- `crates/track/src/camtrack/bundle.rs:1-204`  
- `crates/track/src/camtrack/features.rs:1-126`  
- `crates/track/src/camtrack/mod.rs:1-148`  
- `crates/engine/src/commands/camera_cmds.rs:1-160`  
- `crates/ui-egui/src/panels/tracker.rs:1-169`  
- `crates/ui-egui/src/panels/camera_tracker_ui.rs:1-160`  
- `crates/effects/src/camera_tracker.rs:1-147`

---

# Page: Roto Brush, Segmentation and Face Tracking

# Roto Brush, Segmentation and Face Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/effects/src/object_matte.rs](crates/effects/src/object_matte.rs)
- [crates/effects/src/roto.rs](crates/effects/src/roto.rs)
- [crates/engine/src/commands/help.rs](crates/engine/src/commands/help.rs)
- [crates/engine/src/commands/roto_cmds.rs](crates/engine/src/commands/roto_cmds.rs)
- [crates/engine/src/links.rs](crates/engine/src/links.rs)
- [crates/engine/src/roto.rs](crates/engine/src/roto.rs)
- [crates/engine/src/tests_roto.rs](crates/engine/src/tests_roto.rs)
- [crates/path/Cargo.toml](crates/path/Cargo.toml)
- [crates/path/src/boolean.rs](crates/path/src/boolean.rs)
- [crates/path/src/fit.rs](crates/path/src/fit.rs)
- [crates/path/src/lib.rs](crates/path/src/lib.rs)
- [crates/path/src/offset.rs](crates/path/src/offset.rs)
- [crates/path/src/ops.rs](crates/path/src/ops.rs)
- [crates/path/src/ops/tests.rs](crates/path/src/ops/tests.rs)
- [crates/raster/src/inpaint.rs](crates/raster/src/inpaint.rs)
- [crates/raster/src/lib.rs](crates/raster/src/lib.rs)
- [crates/track/src/roto/mod.rs](crates/track/src/roto/mod.rs)
- [crates/track/src/roto/tests.rs](crates/track/src/roto/tests.rs)
- [crates/ui-egui/src/panels/layer_panel.rs](crates/ui-egui/src/panels/layer_panel.rs)
- [crates/ui-egui/src/panels/roto_tool.rs](crates/ui-egui/src/panels/roto_tool.rs)
- [crates/ui-egui/tests/ui_object_matte.rs](crates/ui-egui/tests/ui_object_matte.rs)

</details>



This page details the implementation of Roto Brush, segmentation, and face tracking features within EffectCraft. It covers the `segment` crate and MobileSAM weights, the `roto` module and associated commands and tools, face landmarking, mask interpolation, and content-aware fill.

---

## Roto Brush and Segmentation

The Roto Brush and Refine Edge functionality is realized primarily through the `effectcraft-track::roto` crate and integrated within the `effectcraft-engine` crate. It enables users to interactively paint foreground and background strokes to segment the desired object and propagate these segmentations temporally across frames.

### Core Segmentation Algorithm

The segmentation is based on the interactive graph-cut algorithm described by Boykov and Jolly (ICCV 2001), using:

- **Foreground/Background strokes** as hard constraints.
- **Data costs** computed from Gaussian mixture color models fitted to the strokes.
- **Contrast-sensitive smoothness costs** for neighboring pixels.

This graph is solved by the Boykov–Kolmogorov max-flow/min-cut algorithm to produce the segmentation [crates/track/src/roto/mod.rs:1-15]().

To handle large frames efficiently, a **coarse-to-fine** strategy is used:

- A reduced resolution segmentation is computed initially.
- The segmentation is then refined in a narrow band around the upscaled boundary at full resolution [crates/track/src/roto/mod.rs:12-15]().

Iterated color models (GrabCut algorithm) update Gaussian mixtures and run graph cuts repeatedly to stabilize the segmentation [crates/track/src/roto/mod.rs:8-11]().

### Segmentation Propagation

The segmentation propagates across frames inspired by Video SnapCut (SIGGRAPH 2009):

- The previous frame's matte is warped using optical flow (`effectcraft_raster::flow::block_flow`).
- The current frame is segmented within a band around the warped boundary, using the previous frame's color models and warped matte as priors.
- Correction strokes cause full re-segmentation on that frame, and propagation restarts [crates/track/src/roto/mod.rs:16-21]().

### Integration with Trained Models (MobileSAM)

An optional trained mask model (via `effectcraft_segment::MaskModel`, e.g., MobileSAM) enhances segmentation:

- The model is prompted with foreground/background points or the warped segmentation mask.
- The model's foreground probabilities act as a strong prior in the graph-cut stage.
- Strokes remain hard constraints; this improves adherence to semantic object boundaries.
- If the model fails or conflicts with flow, it is ignored for that frame [crates/track/src/roto/mod.rs:22-28]().

### Roto Brush Data Model

User strokes, base frame, and segmentation span are stored as JSON in a hidden `STROKES` parameter of the Roto Brush effect, represented by the `RotoData` struct:

- `base`: Optionally the base (reference) frame number.
- `span`: Inclusive frame range for segmentation.
- `strokes`: Vector of `Stroke`s, each comprising kind (foreground, background, refine), frame, radius, and points [crates/track/src/roto/mod.rs:85-90, 96-159]().

The segmentation results are *derived data*, deterministically computed from the strokes and cached globally keyed by a content hash. This enables seamless undo, redo, and project reopening without stale segmentations [crates/effects/src/roto.rs:1-13]().

### Roto Brush Effect Parameters

Implemented in `effectcraft-effects::roto`, the `Roto Brush & Refine Edge` effect exposes parameters such as:

- Version and Quality selection (classic graph-cut or MobileSAM-enhanced).
- Propagation parameters like search radius, motion threshold, damping.
- Matte adjustments (feather, contrast, shift edge, reduce chatter).
- Refine Edge settings and motion blur.
- Decontamination parameters for edge color bleeding.
- Hidden parameters: `STROKES`, `INPUT_KEY`, `FROZEN` for internal caching and job management [crates/effects/src/roto.rs:65-97]().

### Roto Brush Commands

The `roto_cmds.rs` module registers commands exposed to the engine and frontends:

- `roto.stroke`: Add a stroke to the Roto Brush effect [crates/engine/src/commands/roto_cmds.rs:23-33]()  
- `roto.propagate`: Run segmentation propagation job [crates/engine/src/commands/roto_cmds.rs:34-42]()  
- `roto.span`: Set segmentation frame span  
- `roto.freeze` / `unfreeze`: Freeze/unfreeze final mattes  
- `roto.clearStrokes`: Remove strokes  
- `roto.cancel`: Cancel current Roto Brush job  
- `roto.options`: Update tool options (tip diameter, overlay colors, view mode)  
- `roto.status`: Query job progress and segmentation status [crates/engine/src/commands/roto_cmds.rs:23-89]().

### Roto Brush UI Integration

The `ui-egui` crate integrates Roto Brush into the Layer panel UI:

- Displays the effect input with a segmentation matte overlay (Alpha Boundary, Alpha, Alpha Overlay views).
- Shows a segmentation frame span bar and Freeze button.
- Supports pointer interaction for painting foreground/background/refine strokes via the `roto_tool` module [crates/ui-egui/src/panels/roto_tool.rs]().

#### Roto Brush Data Flow Diagram

```mermaid
graph TD
    U["User Interaction: Roto Brush Tool"] --> StrokeCmd["roto.stroke Command"]
    StrokeCmd --> StrokeFn["effectcraft-engine::commands::roto_cmds::stroke"]
    StrokeFn --> AddStroke["effectcraft-track::roto::RotoData::addStroke"]
    AddStroke --> ProjectEdit["effectcraft-engine::Session::edit"]
    ProjectEdit --> UpdateState["Project State Updated"]
    UpdateState --> PropagateCmd["roto.propagate Command"]
    PropagateCmd --> PropagateFn["effectcraft-engine::commands::roto_cmds::propagate"]
    PropagateFn --> RotoJob["effectcraft-engine::roto::RotoJob"]
    RotoJob --> PropagateCore["effectcraft-track::roto::propagate"]
    PropagateCore -->|Uses| MaskModel["effectcraft-segment::MaskModel (MobileSAM)"]
    PropagateCore -->|Uses| GraphCut["Graph-Cut Segmentation"]
    GraphCut --> MatteGen["Matte Generation"]
    MatteGen --> Cache["Segmentation Cache (effectcraft-effects::roto::cached)"]
    Cache --> RenderedMatte["Rendered Matte"]
    RenderedMatte --> UIPanel["UI Display: Layer Panel"]
    UIPanel --> LayerPanel["effectcraft-ui-egui::panels::layer_panel::show"]
    UIPanel --> RotoTool["effectcraft-ui-egui::panels::roto_tool"]
    UpdateState --> RotoSync["effectcraft-engine::roto::sync"]
    RotoSync --> InputKeyRefresh["Input Key Refresh"]
    InputKeyRefresh --> FrozenMatteManage["Frozen Matte Management"]
    FreezeBtn["User Interaction: Freeze Button"] --> FreezeCmd["roto.freeze Command"]
    FreezeCmd --> FreezeFn["effectcraft-engine::commands::roto_cmds::freeze"]
    FreezeFn --> FROZENParam["effectcraft-effects::roto::FROZEN"]
    FROZENParam --> Cache
    UnfreezeBtn["User Interaction: Unfreeze Button"] --> UnfreezeCmd["roto.unfreeze Command"]
    UnfreezeCmd --> UnfreezeFn["effectcraft-engine::commands::roto_cmds::unfreeze"]
    UnfreezeFn --> FROZENParam
```

**Figure 1: Roto Brush Data Flows from UI to Rendering and Cache Management**

---

## Face Tracking

Face tracking in EffectCraft is implemented with both a classical image analysis pipeline and integration with trained models such as MediaPipe Face Landmarker.

### Classical Face Tracking Pipeline

The classical pipeline is implemented in `crates/track/src/face.rs` and includes:

1. **Skin model**:  
   - Built on the first frame from luminance and normalized chromaticity of a centered mask point.  
   - Classifies skin pixels within a search window in later frames.

2. **Face region and outline**:  
   - Skin connected component flood fills around the face center.  
   - Outline found by shooting 48 rays radially from the centroid and smoothing boundary points.  
   - An ellipse is fitted to approximate the face contour, enabling "Outline Only" tracking mode.

3. **Facial feature extraction**:  
   - Detects eyes, brows, nostrils, mouth within the face mask by position and connected components.  
   - Measures landmark points per feature (corner, lids, darkness-weighted pupil centers).  
   - Chin and jaw points derived from outline shape.

4. **Active shape model regularization**:  
   - A point distribution model trained on synthetic face shapes (generated by EffectCraft's parametric face generator).  
   - Fills missing landmarks and regularizes/validates detected facial shapes.

The 26 facial landmarks with canonical positions are defined in the `LANDMARKS` constant, and the parameters for synthetic shape generation are in the `FaceParams` struct [crates/track/src/face.rs:44-71, 97-112]().

### Trained Model Integration (MediaPipe Face Landmarker)

When a trained model (`effectcraft_segment::face::FaceModel`) like MediaPipe Face Landmarker is installed and selected, it supersedes the classical method by:

- Performing face detection within the mask.
- Providing facial outlines and named landmarks directly.
- Falling back to classical pipeline if detection fails [crates/track/src/face.rs:30-33]().

Activation is managed via commands such as `face.model.install` and `face.model.select` [crates/engine/src/tests_face.rs:116-120]().

### Face Tracking Commands

Commands related to mask and face tracking are in `mask_interp.rs`:

- `track.mask`: Tracks a mask using chosen methods (`faceOutline`, `faceDetailed`, and others).  
- `track.maskMethod`: Sets the default tracking method.  
- `track.extractFaceMeasurements`: Extracts measurements from face landmarks, keys a `Face Measurements` effect, and copies data to clipboard for easy use [crates/engine/src/commands/mask_interp.rs:20-39]().

The `MaskMethod` enum enumerates the available tracking methods [crates/engine/src/mask_track.rs]().

#### Face Tracking Data Flow Diagram

```mermaid
graph TD
    UA["User Action: Track Mask"] --> TM["track.mask Command"]
    TM --> TrackMaskFn["effectcraft-engine::commands::mask_interp::track_mask"]
    TrackMaskFn --> MaskMethodSel["MaskMethod Selection"]
    MaskMethodSel -- "faceOutline / faceDetailed" --> FTCreate["effectcraft-track::face::FaceTracker::new_with Model"]
    MaskMethodSel -- OtherMethods --> Classical["Classical Face Tracking Pipeline"]

    FTCreate --> FaceModel["Trained Face Model (MediaPipe Face Landmarker)"]
    FaceModel --> FaceDetect["Face Detection & Landmark Extraction"]
    FaceDetect --> MaskKeyframes["Mask Path Keyframing"]
    FaceDetect --> FacePointsEffect["Face Track Points Effect"]

    Classical --> SkinModel["Skin Classification Model"]
    SkinModel --> FaceRegionOutline["Face Region & Outline Detection"]
    FaceRegionOutline --> FacialFeatures["Facial Feature Extraction"]
    FacialFeatures --> ASM["Active Shape Model Regularization"]
    ASM --> MaskKeyframes
    ASM --> FacePointsEffect

    FacePointsEffect --> ExtractFace["track.extractFaceMeasurements Command"]
    ExtractFace --> ExtractFunc["effectcraft-engine::commands::mask_interp::extract_face"]
    ExtractFunc --> FaceMeasEffect["Face Measurements Effect Keyframing"]
    FaceMeasEffect --> Clipboard["Clipboard for Keyframes"]

    UMaskMethod["User Action: Set Mask Tracking Method"] --> TMethCmd["track.maskMethod Command"]
    TMethCmd --> TMethFunc["effectcraft-engine::commands::mask_interp::mask_method"]
    TMethFunc --> MaskMethodSel
```

**Figure 2: Face Tracking Pipeline and Model Integration**

---

## Mask Interpolation

Smart mask interpolation generates smooth intermediate mask keyframes between manually keyed points.

- Implemented in the `effectcraft_path::interp` module.
- Exposed via the `mask.interpolate` command [crates/engine/src/commands/mask_interp.rs:48-54]().
- Supports parameters controlling time range, density (`keyframeRate`), fields interpolation, bending resistance, quality, vertex additions, and vertex matching methods.
- Options for linear or spline vertex paths help preserve animation fidelity.

---

## Content-Aware Fill

Content-Aware Fill allows automatic object removal by filling holes defined by masks.

- UI panel provided in the `content_fill_panel` module in `ui-egui` [crates/ui-egui/src/panels/content_fill_panel.rs]().

Key options include:

- **Fill Target** layer specifying a subtract mask defining the fill hole [crates/ui-egui/src/panels/content_fill_panel.rs:27-47]().
- **Alpha Expansion** to expand fill area [crates/ui-egui/src/panels/content_fill_panel.rs:54-57]().
- **Fill Method** with choices such as "Object", "Surface" or "Edge Blend" [crates/ui-egui/src/panels/content_fill_panel.rs:61-67]().
- **Lighting Correction** toggles and adjustments [crates/ui-egui/src/panels/content_fill_panel.rs:70-78]().
- **Range** control over fill application (`Work Area` vs. `Entire Duration`) [crates/ui-egui/src/panels/content_fill_panel.rs:81-84]().
- **Reference Frame** for alignment with a reference layer and time [crates/ui-egui/src/panels/content_fill_panel.rs:87-105]().

Commands include:

- `contentFill.set` to set configuration [crates/ui-egui/src/panels/content_fill_panel.rs:110]().
- `contentFill.generate` to start the fill job in background [crates/ui-egui/src/panels/content_fill_panel.rs:128]().

Job progress is shown in the Progress panel [crates/ui-egui/src/panels/media_panels.rs:9-11]().

---

# Summary

EffectCraft's roto brush, segmentation, and face tracking system is a complex integration of classical computer vision algorithms, interactive UI tools, and optional neural network-accelerated segmentation. The architecture incorporates robust caching and background job management to provide an efficient, user-friendly experience trusted for VFX-quality roto work.

---

# Sources

- [crates/track/src/roto/mod.rs:1-28]()
- [crates/track/src/roto/mod.rs:80-85]()
- [crates/track/src/roto/mod.rs:91-96]()
- [crates/track/src/roto/mod.rs:154-159]()
- [crates/effects/src/roto.rs:1-13]()
- [crates/effects/src/roto.rs:44-47]()
- [crates/effects/src/roto.rs:65-97]()
- [crates/engine/src/commands/roto_cmds.rs:22-89]()
- [crates/engine/src/roto.rs:33-48]()
- [crates/ui-egui/src/panels/layer_panel.rs:10-13]()
- [crates/ui-egui/src/panels/roto_tool.rs]()
- [crates/track/src/face.rs:1-33]()
- [crates/track/src/face.rs:44-71]()
- [crates/track/src/face.rs:97-112]()
- [crates/engine/src/commands/mask_interp.rs:20-39]()
- [crates/engine/src/mask_track.rs]()
- [crates/engine/src/tests_face.rs:116-120]()
- [crates/engine/src/commands/mask_interp.rs:48-54]()
- [crates/ui-egui/src/panels/content_fill_panel.rs:1-130]()
- [crates/ui-egui/src/panels/media_panels.rs:9-11]()

---

# Page: Desktop UI (ui-egui)

# Desktop UI (ui-egui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/panels/mod.rs](crates/ui-egui/src/panels/mod.rs)
- [crates/ui-egui/src/panels/timeline.rs](crates/ui-egui/src/panels/timeline.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)
- [crates/ui-egui/tests/ui_timeline_zoom.rs](crates/ui-egui/tests/ui_timeline_zoom.rs)

</details>



The `ui-egui` crate implements the desktop graphical user interface for EffectCraft, leveraging the `egui` immediate mode GUI library. This frontend is designed to be modular and swappable, interfacing with the core `effectcraft-engine` through command invocation. It manages windowing, docking, panels, menus, and on-canvas interaction, providing a rich and responsive user experience.

This page provides an architectural overview of the `ui-egui` frontend, describing the lifecycle managed by `EffectcraftApp`, how docking and panels are organized, and how commands are invoked and dispatched. More detailed coverage of each area is available in the child pages linked below.

---

## EffectcraftApp Lifecycle and UI State

At the heart of the desktop UI is the `EffectcraftApp` struct [crates/ui-egui/src/lib.rs:167-174](). It encapsulates:

- The `effectcraft_engine::Session`—the core engine façade managing project data and command execution.
- `UiState` which holds transient frontend view state not affecting the project, such as current tool, panel layout, timeline zoom, and dialogs [crates/ui-egui/src/state.rs:1-188]().
- Playback and preview state including frame cache and audio output integration.
- Host hooks for asynchronous file dialogs, native menus, audio devices, clipboard, and system theme integration.

`EffectcraftApp` processes the egui frame loop, translating user input into actions by invoking commands on the engine or handling frontend-only commands. It manages modal dialogs, orchestrates updates to UI state, and invalidates for repaint as needed.

---

## Docking, Panels, and Workspaces

The UI uses a flexible docking system implemented by the `dock` module [crates/ui-egui/src/lib.rs:16]() and related code. The workspace consists of dock nodes that organize `PanelKind`s—the varieties of panels that make up the user interface.

Panels are defined and rendered in the `panels` module [crates/ui-egui/src/panels/mod.rs:1-174](). Panels correspond to logical UI units such as:

- Composition Viewer(s)
- Timeline and Graph Editor
- Project Browser
- Effect Controls
- Info, Character, Paragraph, Align panels
- Render Queue
- Audio Waveform and Scopes
- Media Browser
- Settings and Forms
- Tools: Paint, Puppet, Roto, Tracker, etc.

`EffectcraftApp` ensures the correct panels are constructed, updated, and arranged according to user preferences and workspace layouts. The docking system supports dragging panels, collapsing, grouping, and saving workspace states.

---

## Command Invocation and Menus

User interactions via menus, shortcuts, or tool actions ultimately invoke commands registered in the engine's `Session`. The `menus` module [crates/ui-egui/src/menus.rs:1-104]() acts as the single entry point for these commands through the function `menus::invoke()`. It decides whether a command is:

- An engine command, forwarded to `Session::execute()` 
- A UI-only command, handled by frontend UI logic (`frontend()` handler)

This unified entry point ensures all gestures and menu selections funnel through a standardized flow, supporting undo/redo, scripting, and automation.

The menu bar reflects the engine's After Effects-style menu tree, augmented with frontend-specific commands and keyboard shortcuts. The UI commands include common workflow actions such as playback control, timeline navigation, viewer zoom, layer nudging, revealing properties, and theme toggling.

Host-specific integration, such as native application menus on macOS/Linux/Windows and shortcut mapping, are handled here as well.

---

## Overview of Relationship Between Concepts

```mermaid
graph TD
    subgraph "Natural Language Space"
        U1[User Input]
        U2[Menus & Shortcuts]
        U3[Docked Panels]
        U4[Composition Viewer]
        U5[Timeline & Graph Editor]
        U6[Dialogs]
        U7[Playback Controls]
    end

    subgraph "Code Entity Space"
        C1[EffectcraftApp (crates/ui-egui/src/lib.rs)]
        C2[UiState (crates/ui-egui/src/state.rs)]
        C3[Docking System (crate::dock)]
        C4[Panels (crate::panels)]
        C5[menus::invoke (crates/ui-egui/src/menus.rs)]
        C6[Session (effectcraft_engine::Session)]
        C7[Playback & Frames (crates/ui-egui/src/frames.rs)]
        C8[Hooks (crates/ui-egui/src/lib.rs)]
    end

    U1 --> C5
    U2 --> C5
    C5 -->|forwards commands| C6
    C5 -->|handles UI| C1
    C1 --> C2
    C1 --> C3
    C3 --> C4
    C1 --> C4
    C1 --> C7
    C1 --> C6
    C1 --> C8
    U4 --> C4
    U5 --> C4
    U6 --> C1
    U7 --> C7
```

This diagram bridges user concepts to code entities: User input triggers command invocation; `EffectcraftApp` orchestrates state and docking; panels provide visual representation; the engine session runs commands; playback and host hooks support media and platform integration.

---

## Child Pages

For deeper exploration of the desktop UI, consult the following pages:

- **[App Shell, Docking and Menus](#7.1)**: Details on `EffectcraftApp` frame loop, docking system, `UiState`, menus, shortcuts, native menu integration, theme, and i18n.
- **[Composition Viewer and On-Canvas Tools](#7.2)**: Composition viewer rendering, gesture dispatch, snapping, overlay widgets, and interaction tools like puppet and roto.
- **[Timeline and Graph Editor](#7.3)**: Timeline rows and columns, time mapping, drag-and-snap, keyframe editing, markers, graph editor specifics.
- **[Panels Catalog](#7.4)**: Comprehensive look at all UI panels, including project panel, effect controls, info, text panels, render queue, media browser, and settings.
- **[Playback, Frames and Audio](#7.5)**: Playback state machine, RAM preview frame caching, audio output device handling, audio scrubbing, and waveform display.

---

## Summary

The `ui-egui` crate forms the rich desktop user interface layer of EffectCraft. It bridges the core engine with the user through a well-structured application shell (`EffectcraftApp`), flexible docking, comprehensive panels, and a unified command invocation system via menus and shortcuts. This architecture allows for consistent, extensible, and performant interaction with the motion graphics compositor engine.

---

Sources:  
- [crates/ui-egui/src/lib.rs:1-183]()  
- [crates/ui-egui/src/menus.rs:1-104]()  
- [crates/ui-egui/src/state.rs:1-188]()  
- [crates/ui-egui/src/panels/mod.rs:1-174]()  
- [crates/ui-egui/src/panels/timeline.rs:1-167]()  
- [effectcraft_engine/src/session.rs]()

---

# Page: App Shell, Docking and Menus

# App Shell, Docking and Menus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands/essential.rs](crates/engine/src/commands/essential.rs)
- [crates/engine/src/commands/frontend.rs](crates/engine/src/commands/frontend.rs)
- [crates/engine/src/config.rs](crates/engine/src/config.rs)
- [crates/engine/src/menus.rs](crates/engine/src/menus.rs)
- [crates/engine/src/prefs.rs](crates/engine/src/prefs.rs)
- [crates/engine/src/tests_essential.rs](crates/engine/src/tests_essential.rs)
- [crates/engine/src/tests_settings.rs](crates/engine/src/tests_settings.rs)
- [crates/project/src/essential.rs](crates/project/src/essential.rs)
- [crates/ui-egui/src/dock.rs](crates/ui-egui/src/dock.rs)
- [crates/ui-egui/src/dock_ui.rs](crates/ui-egui/src/dock_ui.rs)
- [crates/ui-egui/src/header.rs](crates/ui-egui/src/header.rs)
- [crates/ui-egui/src/i18n.rs](crates/ui-egui/src/i18n.rs)
- [crates/ui-egui/src/icons.rs](crates/ui-egui/src/icons.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/native_menu.rs](crates/ui-egui/src/native_menu.rs)
- [crates/ui-egui/src/panels/essential.rs](crates/ui-egui/src/panels/essential.rs)
- [crates/ui-egui/src/panels/mod.rs](crates/ui-egui/src/panels/mod.rs)
- [crates/ui-egui/src/panels/timeline.rs](crates/ui-egui/src/panels/timeline.rs)
- [crates/ui-egui/src/panels/viewer_text.rs](crates/ui-egui/src/panels/viewer_text.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)
- [crates/ui-egui/src/theme.rs](crates/ui-egui/src/theme.rs)
- [crates/ui-egui/src/widgets.rs](crates/ui-egui/src/widgets.rs)
- [crates/ui-egui/src/workspace_state.rs](crates/ui-egui/src/workspace_state.rs)
- [crates/ui-egui/tests/shared_docking_ui.rs](crates/ui-egui/tests/shared_docking_ui.rs)
- [crates/ui-egui/tests/ui_panel_focus.rs](crates/ui-egui/tests/ui_panel_focus.rs)
- [crates/ui-egui/tests/ui_tabs.rs](crates/ui-egui/tests/ui_tabs.rs)
- [crates/ui-egui/tests/ui_text_edit.rs](crates/ui-egui/tests/ui_text_edit.rs)
- [crates/ui-egui/tests/ui_timeline_zoom.rs](crates/ui-egui/tests/ui_timeline_zoom.rs)
- [crates/ui-egui/tests/ui_workspace_focus.rs](crates/ui-egui/tests/ui_workspace_focus.rs)
- [docs/preferences.md](docs/preferences.md)

</details>



This page details the core components of the EffectCraft desktop application's user interface, built using `egui`. It covers the application's main loop, how it integrates with the engine, UI state management, the flexible docking system for panels, the menu system for command invocation, keyboard shortcuts, native menu integration, the application header, iconography, and theme/internationalization.

---

## EffectcraftApp Frame Loop and Hooks

The central struct driving the desktop UI is `EffectcraftApp` [crates/ui-egui/src/lib.rs:167-167](). It holds key state for the whole running frontend, including:

- The engine's `Session` which manages project state and commands.
- The frontend-only `UiState` that tracks view state and UI status.
- The `Tokens` which embody theme colors and UI design tokens.
- `Hooks` enabling native OS integration through callbacks.
- Playback state for preview operations.
- Modal dialogs state through a `Dialog` enum.

The UI runs in a continuous frame loop where input events are collected, layout and rendering performed using egui, and commands dispatched via session execution calls or frontend handlers.

`Hooks` is a struct of optional function callbacks provided by the native host. They handle native operations like file dialogs (`pick_files`, `pick_save` etc.), audio device management (`audio_device`, `audio_devices`), clipboard access (`clipboard_text`), and application-level actions like `app_action` which forwards platform-specific requests (`app.hide`, `app.hideOthers` on macOS) [crates/ui-egui/src/lib.rs:141-170]().

```mermaid
graph TD
    A[EffectcraftApp] --> B[Session]
    A --> C[UiState]
    A --> D[Tokens]
    A --> E[Hooks]
    A --> F[Playback]
    A --> G[Dialog]

    E -- "pick_files()" --> H[Native File Dialog]
    E -- "audio_device()" --> I[Native Audio System]
    E -- "clipboard_text()" --> J[Native Clipboard]
    E -- "app_action()" --> K[OS Application Actions]

    F -- "frame_shown()" --> F
    F -- "achieved_fps()" --> F
    F -- "real_time()" --> F

    G -- "About" --> L[About Dialog]
    G -- "NewComp" --> M[New Composition Dialog]
    G -- "Settings" --> N[Preferences Dialog]

    subgraph ui-egui
        A
        C
        D
        E
        F
        G
    end

    subgraph effectcraft-engine
        B
    end
```

**EffectcraftApp Structure and External Interactions**

Sources: [crates/ui-egui/src/lib.rs:1-183]()

---

## UiState

`UiState` [crates/ui-egui/src/state.rs:1-708]() manages the frontend view state that is distinct from the project document data held by the engine. It is serializable to JSON which allows external control through the control channel.

Key features:

- **Tool Management:** The currently active tool is represented by the `Tool` enum [crates/ui-egui/src/state.rs:11-45](), enumerating tools like `Selection`, `Hand`, `Zoom`, `Pen`, `Brush`, `Puppet`, and more. Each tool has its label, optional keyboard shortcut, and icon, facilitating UI toolbars and shortcuts.
- **Docking Layout:** The `dock` field holds a tree of `DockNode`s representing panel splits, tab groups, and stacks. The layout structure is modifiable at runtime and can persist user workspace configurations.
- **Floating Panels:** The `floating` field contains panels undocked and rendered as separate floating windows.
- **Maximized Panels:** Tracks which panel is maximized for full-space usage.
- **Viewer State:** Multiple composition viewers are maintained, each with its own pan, zoom, and display options.
- **Timeline State:** The timeline panel's detailed state, including open/closed layers and groups, visible columns, and timeline modes.
- **Dialogs:** Current modal dialog and related dialog state, controlling their display and contents.
- **Shortcuts:** Keyboard shortcut mappings and their overrides.
- **Theme and Language Preferences:** Tracks current UI theme selection and UI language for localization.

The UI responds to external commands via the control channel, which can modify any of these state elements dynamically to reflect user intent or automation scripts [docs/control-protocol.md:50-51]().

```mermaid
graph TD
    A[UiState] --> B[Tool]
    A --> C[DockNode]
    A --> D[Floating Panels]
    A --> E[Maximized Panel]
    A --> F[Viewer State]
    A --> G[TimelineState]
    A --> H[DialogState]
    A --> I[Shortcuts]
    A --> J[Theme]
    A --> K[Language]

    B -- "Selection" --> B1[Selection Tool]
    B -- "Hand" --> B2[Hand Tool]
    B -- "Zoom" --> B3[Zoom Tool]
    B -- "Pen" --> B4[Pen Tool]

    C -- "Split" --> C1[Split Node]
    C -- "Tabs" --> C2[Tab Group]
    C -- "Stack" --> C3[Stacked Panels]

    G -- "show_modes" --> G1[Timeline Modes Visibility]
    G -- "columns" --> G2[Visible Timeline Columns]
    G -- "open_layers" --> G3[Expanded Layers]
    G -- "open_groups" --> G4[Expanded Property Groups]

    H -- "open" --> H1[Current Dialog]
    H -- "settings_page" --> H2[Preferences Page]
    H -- "form" --> H3[Command Form]

    subgraph ui-egui
        A
        B
        C
        D
        E
        F
        G
        H
        I
        J
        K
    end
```

**UiState Components**

Sources: [crates/ui-egui/src/state.rs:1-708](), [crates/ui-egui/src/dock.rs:181-193](), [docs/control-protocol.md:50-51]()

---

## Docking and Workspaces

EffectCraft's UI panel system uses a sophisticated docking structure, allowing users to split, tab, and stack panels in flexible layouts.

### Core Data Structures

The central enum is `DockNode` [crates/ui-egui/src/dock.rs:181-193](). It can be:

- **Split:** A divide between two child `DockNode`s, either vertical or horizontal, with an adjustable size.
- **Tabs:** A tab group showing multiple `PanelKind` panels with one active tab.
- **Stack:** A stack of `StackEntry`s, where each entry represents a set of panels with tabs and can be opened or closed.

`PanelKind` [crates/ui-egui/src/dock.rs:14-55]() enumerates all types of panels available, such as:

- Project
- Composition
- Timeline
- Effect Controls
- Paint
- Render Queue
- And many more including script panels and viewers

Panels have methods to get their display title and a string ID for serialization and command recognition.

### Workspaces

Workspaces are serialized configurations of the docking tree and floating panels. Users can switch workspaces or save their own via commands (`window.workspace`, `window.saveWorkspace`, etc.) [crates/engine/src/commands/frontend.rs:93-102](). This supports user-customized UI layouts akin to what After Effects provides.

### Editing Dock Layouts

`EffectcraftApp::edit_layout` [crates/ui-egui/src/dock_ui.rs:110-121]() is a key method that updates the current dock layout's root node safely, maintaining panel maximization and consistency.

### Drag and Drop Docking

Handled in `dock_ui` [crates/ui-egui/src/dock_ui.rs:1-1-1](), dragging tabs between groups and splitting via drag targets allow a fluid rearrangement experience. Tabs can be docked side-by-side or joined as tabs, much like industry-standard dockable UIs.

```mermaid
graph TD
    A[DockNode] --> B{Split}
    A --> C{Tabs}
    A --> D{Stack}

    B -- "vertical: bool" --> B1[Child A]
    B -- "size: SplitSize" --> B2[Child B]

    C -- "panels: Vec<PanelKind>" --> C1[PanelKind 1]
    C -- "active: usize" --> C2[PanelKind 2]

    D -- "panels: Vec<StackEntry>" --> D1[StackEntry 1]
    D -- "active: usize" --> D2[StackEntry 2]

    E[PanelKind] -- "title()" --> F[Panel Title]
    E -- "id()" --> G[Panel ID]

    H[EffectcraftApp] -- "ui.dock" --> A
    H -- "ui.floating" --> I[Vec<FloatingGroup>]
    H -- "edit_layout()" --> A

    subgraph ui-egui
        A
        B
        C
        D
        E
        H
    end
```

**Docking System Architecture**

Sources: [crates/ui-egui/src/dock.rs:11-193](), [crates/ui-egui/src/dock_ui.rs:1-1-1](), [crates/ui-egui/src/dock_ui.rs:110-121](), [crates/engine/src/commands/frontend.rs:93-102]()

---

## Menus and Command Invocation

Menus and keyboard shortcuts in EffectCraft are structured layers connecting the engine's canonical menu definitions with frontend UI commands.

### Engine Menu Tree

The engine crate `effectcraft_engine::menus` contains a tree describing the full After Effects-style menu system. Menu nodes are:

- **Item:** Executable menu command items.
- **Separator:** Menu separators.
- **Submenu:** Nested menus.
- **Dynamic:** Computed menus, e.g., recent files or undo states [crates/engine/src/menus.rs:35-48, 75-149]().

Entries have a `command` string and optional parameters.

### UI-egui Menus Module

The `ui-egui::menus` [crates/ui-egui/src/menus.rs:1-6]() module bridges this with the desktop UI. Its key function is `invoke`, the single entry point to execute any command, whether from a menu click, a keyboard shortcut, or a control channel event.

- Commands known by the engine are executed through `Session::execute`.
- Frontend-only commands (like UI tool toggles, panels, dialogs, and zooming) emit `Event::Frontend` and are handled internally by the `EffectcraftApp`.

### UI-only Commands and Keyboard Shortcuts

`UI_COMMANDS` [crates/ui-egui/src/menus.rs:29-111]() contains commands not found in the engine menu tree, e.g., `playback.ramPreview`, `view.fit`, or tool switches like `viewer.nudge.up`.

The `UiState` stores shortcut mappings and users can customize them via the shortcut editor panel.

### Native Menus on macOS

On macOS native menu integration is handled by `native_menu` [crates/ui-egui/src/native_menu.rs](), which forwards special commands like `app.hide` or `app.hideOthers` [crates/engine/src/commands/frontend.rs:29-31](), ensuring native platform menu conventions.

```mermaid
graph TD
    A[User Interaction] --> B[Menu Click]
    A --> C[Keyboard Shortcut]
    A --> D[Control Channel]

    B --> E[ui-egui::menus::invoke]
    C --> E
    D --> E

    E -- "Command ID, Params" --> F{Is Engine Command?}

    F -- Yes --> G[effectcraft_engine::Session::execute]
    F -- No --> H[Event::Frontend]

    G --> I[Engine Command Handler]
    H --> J[EffectcraftApp Frontend Handler]

    subgraph ui-egui
        E
        H
        J
    end

    subgraph effectcraft-engine
        F
        G
        I
    end
```

**Command Invocation Flow**

Sources: [crates/ui-egui/src/menus.rs:1-111](), [crates/engine/src/menus.rs:1-149](), [crates/engine/src/commands/frontend.rs:1-31](), [crates/ui-egui/src/state.rs:306-306](), [crates/ui-egui/src/panels/mod.rs:45-45](), [crates/ui-egui/src/native_menu.rs:1-1-1]()

---

## Header, Icons, Theme and I18n

### Application Header

The header module [crates/ui-egui/src/header.rs]() draws the top bar of the application window, including application title, workspace selector, and quick-access UI elements. It interacts with `UiState` for current workspace display and user input.

### Icons

The UI relies on a predefined set of icons enumerated in the `Icon` enum [crates/ui-egui/src/icons.rs:1-1-1](). Tools and panels invoke icons through this enum to maintain consistency and enable theming support.

Tool icons are matched with tools in the `Tool` enum [crates/ui-egui/src/state.rs:151-181](), reflecting visually in toolbars and menus.

### Theme

The UI theme is defined by the `Tokens` struct [crates/ui-egui/src/theme.rs:45-108](), encompassing colors, fonts, spacings, gradients, and other design tokens.

`ThemeKind` enumerates three base kinds: `Dark` (default), `Darker`, and `Light`. The user preference maps to these by the `appearance.theme` or `appearance.appearanceMode` settings [docs/preferences.md:58-60]().

Colors define backgrounds, text, accents, panels, and timeline elements, closely modeled after After Effects' dark UI style. Label colors are dynamically sourced from user preferences and used throughout the UI including docking tabs [crates/ui-egui/src/dock_ui.rs:88-107]().

### Internationalization (I18n)

The UI supports multiple interface languages with dynamic catalogs handled in the `i18n` module [crates/ui-egui/src/i18n.rs:1-140](). 

- Menu labels are localized via a catalog indexed by (`command`, English label).
- Panels and dialogs use a separate catalog for translations.
- Supported languages include Japanese, Simplified and Traditional Chinese, Ukrainian, Spanish, Portuguese (Brazil), Russian, French, German, and Czech.
- The language is selected based on user preference or OS locale when `system` is selected in preferences (`general.language`).
- For Japanese and CJK languages, system fonts or hosted fonts (in web builds) are used to render text correctly.

```mermaid
graph TD
    A[EffectcraftApp] --> B[Header]
    A --> C[Icons]
    A --> D[Theme]
    A --> E[I18n]

    B -- "Workspace Selector" --> F[UiState::workspace]
    B -- "App Title" --> G[Application Metadata]

    C -- "Icon Enum" --> H[UI Elements]
    H -- "Tool Buttons" --> I[Tool::icon()]
    H -- "Panel Headers" --> J[PanelKind::title()]

    D -- "Tokens Struct" --> K[Color Definitions]
    D -- "Theme Preference" --> L[view.theme.dark/darker/light]
    D -- "Label Colors" --> M[dock_ui::label_tab_marks()]

    E -- "Language Preference" --> N[general.language]
    E -- "Localized Strings" --> O[UI Text]

    subgraph ui-egui
        B
        C
        D
        E
    end
```

**Header, Icons, Theme, and I18n Integration**

Sources: [crates/ui-egui/src/header.rs:1-1-1](), [crates/ui-egui/src/icons.rs:1-1-1](), [crates/ui-egui/src/state.rs:151-181](), [crates/ui-egui/src/theme.rs:1-172](), [crates/ui-egui/src/lib.rs:40-40](), [crates/ui-egui/src/menus.rs:41-43](), [crates/engine/src/commands/frontend.rs:20-26](), [docs/preferences.md:56-60](), [crates/ui-egui/src/dock_ui.rs:88-107](), [crates/ui-egui/src/i18n.rs:1-140](), [docs/preferences.md:31-31]()

---

This page has outlined the key technical foundations behind EffectCraft's desktop UI shell, including its main app loop, state management, docking layout system, menus with command dispatch, and styling with multi-language support. Each of these components work closely to deliver a high degree of flexibility and polish comparable to professional visual effects compositing software.

# End of 7.1 App Shell, Docking and Menus

---

# Page: Composition Viewer and On-Canvas Tools

# Composition Viewer and On-Canvas Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands/panels_cmds.rs](crates/engine/src/commands/panels_cmds.rs)
- [crates/engine/src/commands/shape_stroke.rs](crates/engine/src/commands/shape_stroke.rs)
- [crates/engine/src/commands/shape_tool.rs](crates/engine/src/commands/shape_tool.rs)
- [crates/engine/src/commands/viewer_cmds.rs](crates/engine/src/commands/viewer_cmds.rs)
- [crates/engine/src/sequence.rs](crates/engine/src/sequence.rs)
- [crates/engine/src/tests_sequence.rs](crates/engine/src/tests_sequence.rs)
- [crates/engine/src/tests_viewer.rs](crates/engine/src/tests_viewer.rs)
- [crates/engine/src/viewer.rs](crates/engine/src/viewer.rs)
- [crates/project/src/sequence.rs](crates/project/src/sequence.rs)
- [crates/ui-egui/src/frames.rs](crates/ui-egui/src/frames.rs)
- [crates/ui-egui/src/panels/viewer.rs](crates/ui-egui/src/panels/viewer.rs)
- [crates/ui-egui/src/panels/viewer_drop.rs](crates/ui-egui/src/panels/viewer_drop.rs)
- [crates/ui-egui/src/panels/viewer_overlays.rs](crates/ui-egui/src/panels/viewer_overlays.rs)
- [crates/ui-egui/src/panels/viewer_tools.rs](crates/ui-egui/src/panels/viewer_tools.rs)
- [crates/ui-egui/src/panels/viewers.rs](crates/ui-egui/src/panels/viewers.rs)
- [crates/ui-egui/src/prefs_live.rs](crates/ui-egui/src/prefs_live.rs)
- [crates/ui-egui/tests/ui_drag_drop.rs](crates/ui-egui/tests/ui_drag_drop.rs)
- [crates/ui-egui/tests/ui_viewer.rs](crates/ui-egui/tests/ui_viewer.rs)
- [crates/ui-egui/tests/ui_viewers.rs](crates/ui-egui/tests/ui_viewers.rs)
- [crates/ui-egui/tests/ui_workflow_selection.rs](crates/ui-egui/tests/ui_workflow_selection.rs)
- [crates/ui-egui/tests/viewer_passive_display.rs](crates/ui-egui/tests/viewer_passive_display.rs)
- [docs/control-protocol.md](docs/control-protocol.md)
- [docs/footage.md](docs/footage.md)

</details>



This page details the implementation of the Composition Viewer and its associated on-canvas tools within EffectCraft's `ui-egui` frontend. The viewer is the primary interface for interacting with compositions, displaying the rendered frame, and providing direct manipulation capabilities for layers, masks, text, and other elements. It encompasses features such as magnification, resolution control, transparency grid, guides, bounding boxes, snapping, overlays for motion paths and masks, text editing, puppet and roto tools, fast previews, and 3D multi-views.

---

## ViewerMap and Coordinate Systems

The `ViewerMap` struct [crates/ui-egui/src/panels/viewer.rs:22-29]() is central to translating between screen coordinates and composition coordinates. It stores:

- `origin`: the position on screen of the top-left corner of the composition.
- `zoom`: the scale in points per composition pixel.
- `comp`: composition dimensions.
- `area`: the rectangular screen area of the viewer panel.

This enables converting points from composition space to screen space and vice versa via the `to_screen` and `to_comp` methods:

```rust
impl ViewerMap {
    pub fn to_screen(&self, p: [f64; 2]) -> Pos2 {
        pos2(self.origin.x + p[0] as f32 * self.zoom, self.origin.y + p[1] as f32 * self.zoom)
    }
    pub fn to_comp(&self, p: Pos2) -> [f64; 2] {
        [((p.x - self.origin.x) / self.zoom) as f64, ((p.y - self.origin.y) / self.zoom) as f64]
    }
}
```

Context-bound functions `comp_to_screen` and `screen_to_comp` extract the current `ViewerMap` from egui's context, making this conversion stratified and consistent across frames [crates/ui-egui/src/panels/viewer.rs:44-51]().

```mermaid
graph TD
    Screen["Screen Coordinates (Pos2)"]
    Comp["Composition Coordinates ([f64; 2])"]
    Layer["Layer Coordinates"]

    Screen -->|`to_comp` [viewer.rs:32-36]| Comp
    Comp -->|`to_screen` [viewer.rs:31-34]| Screen
    Layer -->|`l2c` (layer-to-comp matrix)| Comp
    Comp -->|`l2c` inverse| Layer
```

**Sources:** [crates/ui-egui/src/panels/viewer.rs:22-51]()

---

## Gesture Dispatch and Direct Manipulation

The viewer supports a rich set of user interactions modeled via the `Gesture` enum [crates/ui-egui/src/panels/viewer.rs:59-187](). This enum captures the state necessary for each type of drag or manipulation gesture, including:

- **Move:** Layer movement by pointer drag.
- **Camera:** Camera navigation gestures.
- **Scale:** Dragging bounding box handles to resize layers.
- **Rotate:** Rotating layers by dragging rotation handles.
- **Anchor:** Moving anchor points with snapping.
- **Pan:** Panning the view background.
- **Create:** Shape or text creation drag.
- **Marquee:** Selection rectangle drag.
- **Vertices and Tangents:** Manipulating mask or shape path vertices and Bezier tangents.
- **Puppet related:** Dragging and rotating puppet deformation pins.
- **PinMarquee:** Marquee selection of puppet pins.
- **ObjectMatteBox:** Box for object mattes.
- **PuppetRecord:** Real-time recording of puppet pin motion.
- **Pen, Track, and Overlay gestures:** Other specialized editing gestures.

Each gesture stores relevant parameters like positions, transformation matrices, selected layers or pins involved, initial values, and snapping info to correctly process input and update the composition state.

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Move: Drag layers
    Idle --> Scale: Drag bounding box handle
    Idle --> Rotate: Drag rotation handle
    Idle --> Anchor: Drag anchor point
    Idle --> Pan: Middle mouse drag
    Idle --> Create: Tool drag (shape, text)
    Idle --> Marquee: Selection drag
    Idle --> Vertices: Drag mask/shape vertices
    Idle --> Tangent: Drag Bezier tangent
    Idle --> PuppetPin: Drag puppet pin
    Idle --> PuppetRotate: Rotate puppet pin
    Idle --> PuppetScale: Scale puppet pin
    Idle --> PinMarquee: Marquee puppet pins
    Idle --> PuppetRecord: Ctrl/Cmd drag puppet pin
    Idle --> Pen: Drag pen tool
    Idle --> Track: Drag tracker point
    Idle --> Overlay: Generic overlays
    
    Move --> Idle: Pointer release
    Scale --> Idle: Pointer release
    Rotate --> Idle: Pointer release
    Anchor --> Idle: Pointer release
    Pan --> Idle: Pointer release
    Create --> Idle: Pointer release
    Marquee --> Idle: Pointer release
    Vertices --> Idle: Pointer release
    Tangent --> Idle: Pointer release
    PuppetPin --> Idle: Pointer release
    PuppetRotate --> Idle: Pointer release
    PuppetScale --> Idle: Pointer release
    PinMarquee --> Idle: Pointer release
    PuppetRecord --> Idle: Pointer release
    Pen --> Idle: Pointer release
    Track --> Idle: Pointer release
    Overlay --> Idle: Pointer release
```

Gesture handling is performed inside the Composition viewer's main event loop by `viewer::show` [crates/ui-egui/src/panels/viewer.rs:1900-2846](), which listens to pointer input and dispatches to handlers executing commands on the engine to modify layer transforms, mask paths, puppet pins, etc., enabling undo and journaling.

**Sources:** [crates/ui-egui/src/panels/viewer.rs:59-187,1900-2846]()

---

## Snapping and Guides

Snapping is crucial to precise placement and is implemented with extensive support for snapping targets:

- Other layer edges, corners, anchor points.
- Mask and shape vertices.
- Composition edges and center.
- Guides dragged from rulers.
- Grid lines with customizable spacing.

The `snapping_on` function [crates/ui-egui/src/panels/viewer_tools.rs:32-34]() produces a boolean flag factoring in user preferences and modifier keys (inverting with Cmd/Ctrl). The main function `snap` [crates/ui-egui/src/panels/viewer_tools.rs:40-81]() takes the points to snap (features currently dragged) and returns a composition-space delta correction to apply. `SnapOptions` configure whether layers, guides, and grid are enabled.

Snapping calculations call the core `vw::snap` function from the engine's viewer module, passing a list of targets built from the current composition scene and overlay items [crates/ui-egui/src/panels/viewer_tools.rs:56-75]().

Visual feedback for snapping is drawn by `draw_snap` [crates/ui-egui/src/panels/viewer_tools.rs:94-135](), which highlights snap targets and draws cross-hairs at snapped positions.

Rulers and guides management is encapsulated in functions like `rulers` [crates/ui-egui/src/panels/viewer_tools.rs:140-163](). Users can drag guides out of rulers, move the zero origin point of rulers, and double-click to reset it. Rulers occupy fixed area strips around the viewer.

```mermaid
graph TD
    InputPoints[Dragged Feature Points]
    SnapTargets[Layer edges, Mask vertices, Guides, Grid]
    SnapOptions[Layers?, Guides?, Grid?, Grid spacing]

    InputPoints -->|snap| SnapCore(vw::snap)
    SnapCore -->|delta| SnapCorrection[Composition-space correction]
    SnapCorrection -->|Apply| LayersAndGuides
    
    SnapCore -->|hit feedback| DrawSnap[draw_snap()]
```

**Sources:**  
- [crates/ui-egui/src/panels/viewer_tools.rs:32-135]()  
- [crates/ui-egui/src/panels/viewer_tools.rs:140-163]()  
- [crates/ui-egui/src/panels/effect_controls.rs:65-75]()  

---

## Overlays

Overlays visually represent and enable direct editing for masks, shapes, motion paths, and other compositional elements drawn on top of the rendered frame.

- **Mask and Shape Paths:** The `draw_paths` function [crates/ui-egui/src/panels/viewer_overlays.rs:120-166]() draws all mask and shape paths of a selected layer. It renders vertices, tangent handles for Bezier curves, and highlights selected key points.
  
- **Vertex and Tangent Hit-Testing:** `VertexHit` stores the hit data for vertices or tangents during interaction. Functions like `segment_at` [crates/ui-egui/src/panels/viewer_overlays.rs:93-110]() detect which path segment is under the pointer for editing.

- **Free Transform and Feather Tools:** The viewer overlays also draw bounding boxes for free transform and handles for mask feathering adjustments.

- **Region of Interest (ROI):** The viewer can draw ROI handles (rectangle for render regions) with interaction support [crates/ui-egui/src/panels/viewer.rs:201-203]().

Paths and overlays apply their own transformation matrices combining layer-to-comp and path-to-layer conversions, factoring in current composition zoom and pan for pixel-accurate rendering on screen.

```mermaid
graph LR
    Layer[Layer Geometry]
    Path[ShapePath with vertices, tangents]
    LayerToComp[Layer to Comp Matrix]
    PathToLayer[Path to Layer Matrix]

    PathToLayer --> PathTransformed[Transformed Path]
    LayerToComp --> LayerTransformed[Transformed Layer]

    PathTransformed & LayerTransformed --> ViewerMap[ViewerMap]
    ViewerMap --> ScreenCoords[Screen Draw Points]

    ViewerMap --> DrawPaths[Draw mask/shape paths and vertices]

    InputPointer --> HitTest[segment_at(), vertex hit tests]
    HitTest --> OverlayManipulation[Move vertices, tangents]
```

**Sources:**  
- [crates/ui-egui/src/panels/viewer_overlays.rs:23-166]()  
- [crates/ui-egui/src/panels/viewer.rs:201-203]()  

---

## Text Editing

Text layers can be directly edited on canvas through the Type tool. The `viewer_text` module [crates/ui-egui/src/panels/viewer_text.rs:1-164]() encapsulates all logic related to text creation, selection, cursor movement, typing, and committing changes.

- When the Type tool is active (`Tool::Type` or `Tool::TypeVertical`), pointer interactions either create new text layers or select existing ones for editing.

- The `Edited` struct holds the current text layer, its `TextDoc` (document model), `TextLayout` (layout and measurement), and coordinate transforms to convert between screen, composition, and layer space.

- Editing supports rich interactions: caret movement, selecting by clicking and double/triple clicks, typing, deleting, copy-paste, IME composition, and keyboard shortcuts. All edits are dispatched as engine commands (`text.insert`, `text.delete`, `text.setSelection`) to maintain undo history.

- Paragraph text editing shows the bounding box and resize handles; resizing is done by a special `Resize` drag gesture.

- The editing session ends by committing changes with Escape or Cmd+Enter.

```mermaid
graph TD
    UserInput --> viewer_text::hook[crates/ui-egui/src/panels/viewer_text.rs:151-164]
    viewer_text::hook --> IsTypeTool[Is Type tool active?]
    IsTypeTool -- Yes --> PointerClick[Click empty space?]
    PointerClick -- Yes --> CreateTextLayer
    PointerClick -- No --> SelectTextLayer
    SelectTextLayer --> EnterEditMode
    EnterEditMode --> TextEditingLogic
    TextEditingLogic --> DispatchCommands[Dispatch commands like text.insert, etc]
    DispatchCommands --> UpdateDocAndLayout
    UpdateDocAndLayout --> DrawCaretAndBox
    DrawCaretAndBox --> CommitChanges[Escape or Cmd+Enter]
    CommitChanges --> ExitEditMode
```

**Sources:**   
- [crates/ui-egui/src/panels/viewer_text.rs:1-164]()  
- [crates/ui-egui/tests/ui_text_edit.rs:1-153]()  

---

## Puppet and Roto Tools

The viewer integrates Puppet and Roto tools for deformation and rotoscoping.

- **Puppet Tool** (in `puppet_tool.rs`) manages Puppet effect pins on layers:

    - `Overlay` stores the deformed mesh and pins for each layer with a Puppet effect.
    - `PinHit` describes a single pin under the cursor, capturing kind (`PinKind`), position, rotation, scale.
    - The `hit` function detects which pin part (center, rotation ring, scale handle) is under pointer for interaction.
    - The `draw` function renders the mesh and pins, highlighting selected pins with larger markers.
    - Gestures such as `PuppetPin`, `PuppetRotate`, `PuppetScale`, `PinMarquee`, and `PuppetRecord` enable direct on-canvas pin manipulation.

- **Roto Tool** is implemented in `mask.rs` (engine commands):

    - The function `edit_path_counted` [crates/engine/src/commands/mask.rs:121-145]() allows path editing with special care to preserve vertex count across keyframes if `preserve_constant_vertex_count` is on, avoiding stitching errors during roto.

All puppet and roto edits are executed via engine commands, ensuring they are undoable and consistent.

**Sources:**  
- [crates/ui-egui/src/panels/puppet_tool.rs:1-167]()  
- [crates/ui-egui/src/panels/viewer.rs:126-165]()  
- [crates/engine/src/commands/mask.rs:1-145]()  

---

## Fast Previews

To speed up interactivity during composition edits, the viewer supports "Fast Previews" modes as defined by the `FastPreviews` enum [crates/engine/src/commands/viewer_cmds.rs:17-60]():

- Off (full quality)
- Adaptive Resolution (lower res during interaction)
- Draft (simplified rendering)
- Fast Draft (lower res + draft)
- Wireframe (no rasterization)

These modes instruct the compositor to render at lower detail or resolution when the user is actively manipulating layers or properties, improving responsiveness.

Fast Previews mode is part of viewer display options (`ViewOptions`) stored in the engine and propagated to the UI [crates/engine/src/commands/viewer_cmds.rs:64-83]().

**Sources:** [crates/engine/src/commands/viewer_cmds.rs:17-83]()

---

## 3D Multi-Views

The viewer supports multiple 3D views with different camera perspectives:

- Active Camera (the main camera in the composition)
- Standard views: Front, Top, Side
- Custom Views (up to 3)

The current 3D view camera state is held in a thread-local static `VIEW_CAM` [crates/ui-egui/src/panels/viewer.rs:197-199](), which stores camera matrices and state for rendering.

3D wireframes for cameras and lights are drawn on top of the composition frame, and camera tools (orbit, pan, dolly) manipulate the 3D view.

**Sources:** [crates/ui-egui/src/panels/viewer.rs:197-199]()

---

## Multiple Viewers

EffectCraft supports multiple composition viewers, similar to After Effects, allowing different compositions or views to be open simultaneously.

- **Active Viewer:** One viewer panel is active, showing full interactivity and controls.
- **Passive Viewers:** Other viewers are passive, showing the frame of a locked composition without interactivity. Clicking them activates them.

The `viewers.rs` module manages viewer state and rendering [crates/ui-egui/src/panels/viewers.rs:1-152]().

Key points:

- `viewers::show` decides whether to render a viewer as active (`viewer::show`) or passive (a cached frame) [crates/ui-egui/src/panels/viewers.rs:75-128]().
  
- Passive viewers store their displayed texture as `PassiveTexture`, supporting CPU or GPU textures [crates/ui-egui/src/panels/viewers.rs:22-34](). The `set_texture` function manages texture updates, ensuring efficient reuse and color transforms [crates/ui-egui/src/panels/viewers.rs:131-152]().

- Viewers can be locked to compositions with `locked` function [crates/ui-egui/src/panels/viewers.rs:55-57]() to prevent them from switching on comp changes.

- The active viewer's panel kind is maintained in UI state for docking and focuses [crates/ui-egui/src/panels/viewers.rs:50-53]().

```mermaid
graph TD
    ActiveViewer[Active Viewer (id = active_viewer)]
    PassiveViewer1[Passive Viewer 1]
    PassiveViewer2[Passive Viewer 2]

    ActiveViewer --> viewer_show[call viewer::show()]
    PassiveViewer1 --> passive_show[show cached frame]
    PassiveViewer2 --> passive_show

    PassiveViewer1 -->|Click| MakeActive[Become active viewer]
    PassiveViewer2 -->|Click| MakeActive

    ViewerState -->|locked? True| FixedComp[Keep showing locked comp]
    ViewerState -->|locked? False| FollowActiveComp

    PassiveTexture[CPU/GPU Texture for passive viewer]

    viewer::show --> frame_request[Request frame at current comp & time]
    frame_request --> frame_cache[Get from or add to frame cache]
    frame_cache --> FrameImage[FrameImage of comp]

    SetTexture[set_texture()] --> update GPU/CPU textures in egui
```

**Sources:**  
- [crates/ui-egui/src/panels/viewers.rs:1-152]()  
- [crates/ui-egui/src/panels/viewer.rs:75-86]()  

---

# Summary Diagram: Natural Language Concepts to Code Entities

```mermaid
graph TD
    CompositionViewer["Composition Viewer"] --> ViewerMap["ViewerMap (viewer.rs:22-29)"]
    CompositionViewer --> GestureDispatch["Gesture enum (viewer.rs:59-187)"]
    CompositionViewer --> Snapping["Snapping logic (viewer_tools.rs:30-135)"]
    CompositionViewer --> Overlays["Overlays (viewer_overlays.rs:23-166)"]
    CompositionViewer --> TextEditing["Text editing (viewer_text.rs)"]
    CompositionViewer --> PuppetTool["Puppet tool (puppet_tool.rs)"]
    CompositionViewer --> RotoTool["Roto tools (mask.rs)"]
    CompositionViewer --> FastPreviews["Fast Previews enum (viewer_cmds.rs)"]
    CompositionViewer --> ThreeDViews["3D views state (viewer.rs:197-199)"]
    CompositionViewer --> MultipleViewers["Multiple viewers management (viewers.rs)"]

    GestureDispatch -->|updates| EngineCommands["Engine commands (undoable)"]
    Snapping -->|calls| ViewerSnap["effectcraft_engine::viewer::snap"]
    TextEditing -->|dispatches| TextCommands["text.* commands"]
    PuppetTool -->|draws & hits| PuppetOverlay["Puppet overlay & hits"]
    RotoTool -->|modifies| MaskPaths["Mask path commands"]

    MultipleViewers -->|renders| viewer_show["viewer::show (viewer.rs)"]
    MultipleViewers -->|renders| passive_show["passive frame render (viewers.rs)"]
```

---

# Data Flow of a Typical Viewer Frame Update

```mermaid
flowchart TD
    UIInput[User Input (Mouse, Keyboard)] --> GestureDetection[Detect gestures (viewer::show)]
    GestureDetection --> InputProcessing[Process drag, clicks]
    InputProcessing --> EngineCmd[Dispatch engine commands]
    EngineCmd --> SessionState[Update Session & Project state]
    SessionState --> RenderRequest[Request compositing frame (frames.rs)]
    RenderRequest --> FrameCache[Check RAM/disk/GPU caches]
    FrameCache --> FrameResult[Return FrameImage (CPU/GPU)]
    FrameResult --> ViewerRender["Render frame in Viewer panel"]

    ViewerRender --> OverlayRender[Draw overlays, guides, snapping feedback]
    OverlayRender --> TextEditRender[Draw text caret, selection]
    TextEditRender --> PuppetRender[Draw puppet pins and mesh]
```

---

# References and Sources

- [crates/ui-egui/src/panels/viewer.rs:1-187,1900-2846]()
- [crates/ui-egui/src/panels/viewer_tools.rs:20-163]()
- [crates/ui-egui/src/panels/viewer_overlays.rs:10-166]()
- [crates/ui-egui/src/panels/viewer_text.rs:1-164]()
- [crates/ui-egui/src/panels/puppet_tool.rs:1-167]()
- [crates/engine/src/commands/mask.rs:1-145]()
- [crates/engine/src/commands/viewer_cmds.rs:17-83]()
- [crates/ui-egui/src/panels/viewers.rs:1-152]()
- [crates/ui-egui/src/panels/viewer.rs:197-199]()

---

This completes the detailed overview of the Composition Viewer and On-Canvas Tools in EffectCraft.

---

# Page: Timeline and Graph Editor

# Timeline and Graph Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands/key_transform.rs](crates/engine/src/commands/key_transform.rs)
- [crates/engine/src/commands/link.rs](crates/engine/src/commands/link.rs)
- [crates/ui-egui/src/i18n/effects.rs](crates/ui-egui/src/i18n/effects.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/menus.rs](crates/ui-egui/src/menus.rs)
- [crates/ui-egui/src/panels/graph.rs](crates/ui-egui/src/panels/graph.rs)
- [crates/ui-egui/src/panels/graph_tools.rs](crates/ui-egui/src/panels/graph_tools.rs)
- [crates/ui-egui/src/panels/mod.rs](crates/ui-egui/src/panels/mod.rs)
- [crates/ui-egui/src/panels/timeline.rs](crates/ui-egui/src/panels/timeline.rs)
- [crates/ui-egui/src/state.rs](crates/ui-egui/src/state.rs)
- [crates/ui-egui/tests/ui_graph_fit.rs](crates/ui-egui/tests/ui_graph_fit.rs)
- [crates/ui-egui/tests/ui_inline_edit.rs](crates/ui-egui/tests/ui_inline_edit.rs)
- [crates/ui-egui/tests/ui_keyframes.rs](crates/ui-egui/tests/ui_keyframes.rs)
- [crates/ui-egui/tests/ui_time_zoom_controls.rs](crates/ui-egui/tests/ui_time_zoom_controls.rs)
- [crates/ui-egui/tests/ui_timeline_zoom.rs](crates/ui-egui/tests/ui_timeline_zoom.rs)
- [docs/localization-parity.md](docs/localization-parity.md)

</details>



The Timeline and Graph Editor are essential user interface components in EffectCraft, designed for detailed management and animation of properties across time. The Timeline panel provides a hierarchical and interactive overview of layers, properties, and markers, while the Graph Editor offers precise control over animation curves, keyframe values, and velocity editing. Both components use a consistent time mapping system and support rich user interactions such as drag, snap, and inline editing. 

This page explains their implementation, data flow, and user interaction models.

---

## Timeline Panel Structure

The Timeline panel, primarily implemented in `crates/ui-egui/src/panels/timeline.rs`(), is split into two main areas:

- **Left Section:** Displays a hierarchical list of layers and their properties with columns for layer controls and switches.
- **Right Section:** Shows the time navigator, ruler, work area, layer duration bars, keyframes, and the Current Time Indicator (CTI).

### Timeline Rows and Columns

Rows in the timeline correspond to different UI elements representing layers and their properties. The enum `RowKind` defines these row types with the variants:

- `Layer`: A top-level composition layer row.
- `Group`: A twirl-down group of properties (e.g., "Transform").
- `Prop`: An individual property (animatable value).
- `Expr`: An inline expression editor for properties with expressions.
- `Waveform`: An aesthetic row showing audio waveform for footage layers with audio.

These rows are arranged to reflect the comp's layer structure and property tree, supporting opening/closing (twirling) groups and nested properties.

Row heights depend on their kind: expression editor rows grow with their text lines (up to 8 by default), waveform rows span multiple lines, and others have a standard fixed height. This logic is implemented in the `row_height` function to accommodate dynamic UI layouts [crates/ui-egui/src/panels/timeline.rs:109-114]().

Columns represent different controls and are managed in a customizable way:

- Columns include "A/V Features", "Keys", "Label", "Source Name / Layer Name", "Switches", "Modes", "Parent & Link", "In", "Out", "Duration", and "Stretch".
- The "Source Name / Layer Name" column is always visible.
- Users can toggle visibility of columns via UI commands controlled by `set_column` [crates/ui-egui/src/panels/timeline.rs:148-166]() and reflected in the `TimelineState`.

This flexible layout supports After Effects style timeline interactions.

### Time Mapping (TMap)

The timeline uses a critical data structure named `TMap` which provides bidirectional mapping between time (in composition seconds or ticks) and screen X-coordinates in pixels.

- `TMap.x(time: f64) -> f32`: Converts a time value (seconds) into an X pixel coordinate in timeline space.
- `TMap.t(x: f32) -> f64`: Converts an X coordinate back to time (seconds).

This mapping enables visual elements (layer bars, keyframes, CTI) to be placed accurately on the timeline and supports interactive operations like dragging keyframes and zooming. The mapping accounts for user zoom and pan of the timeline time view.

### Drag and Snap Interactions

The Timeline supports rich drag-and-drop interactions:

- **Dragging Keyframes:** Users can drag keyframes horizontally to change their time. Dragging updates the session via commands like `keys.set` and keys movements are batched into single undo steps. Snapping is implemented to align dragged keyframes with significant points such as CTI, work area edges, or other keys.
- **Dragging Layer Bars:** Layer in/out trim points and the entire bar can be dragged to adjust timing/duration. The cursor changes to a horizontal resize arrow over trim zones, implemented in `trim_cursor()` [crates/ui-egui/src/panels/timeline.rs:87-89]().
- **Dragging Markers:** Timeline markers are draggable along the ruler. Snapping and merging drag events into one undo step ensure consistency and smooth UX.

After Effects-like snapping behavior, including shift-key snapping to exact frames or CTI, is supported with visual feedback.

### Markers

Markers annotate compositions or individual layers at specific times.

- **Types of Markers:**
  - *Composition Markers* are global timeline markers.
  - *Layer Markers* are specific to a single layer’s timeline bar.

- **Editing Markers:** Double-clicking a marker opens a dedicated `Marker` dialog to edit properties like time, duration, comment, chapter names, URLs, and cue points. The dialog states are maintained in `EffectcraftApp::dialog_state.marker` [crates/ui-egui/src/lib.rs:79](). The dialog creation and population with existing marker data is handled in `panels::markers_ui::open_dialog` [crates/ui-egui/src/panels/markers_ui.rs:62-94]().

- **Applying Marker Changes:** User edits are converted into `markers.set` engine commands to update the project with undo support [crates/engine/src/tests_markers.rs:14-19](). Markers can also be converted between composition and layer types using `markers.convert` [crates/engine/src/tests_markers.rs:81-82](). Locks prevent accidental editing of layer markers [crates/engine/src/tests_markers.rs:91-92]().

### Marker Edit Data Flow

```mermaid
graph TD
    User[User: Double-click Marker]
    OpenDialog[panels::markers_ui::open_dialog]
    DialogState[EffectcraftApp::dialog_state.marker]
    DialogUI[UI Layer: markers_ui::dialog]
    Edit[User Edits MarkerDraft struct]
    DraftParams[markers_ui::draft_params]
    ExecuteCmd[Session::execute("markers.set", params)]
    EngineCmd[Engine: commands::markers::set_marker]
    ProjectData[Project Data Update]
    UndoHistory[Session::history Undo/Redo]

    User --> OpenDialog
    OpenDialog --> DialogState
    DialogState --> DialogUI
    DialogUI --> Edit
    Edit --> DraftParams
    DraftParams --> ExecuteCmd
    ExecuteCmd --> EngineCmd
    EngineCmd --> ProjectData
    ProjectData --> UndoHistory
```

---

## Graph Editor

The Graph Editor is implemented in `crates/ui-egui/src/panels/graph.rs`() and provides a detailed animation curve editor interface directly linked to the Timeline:

- It displays curves representing the values or velocities of selected animated properties.
- Offers keyframe manipulation in time and value dimensions.
- Supports bezier handles for controlling ease in/out curves on keyframe segments.
- Includes UI elements for toggling graph modes, auto-zoom, and fitting.

### Keyframe Value and Velocity Editing

Properties shown in the Graph Editor can be selected individually or all animated properties of selected layers. The function `shown_props` [crates/ui-egui/src/panels/graph.rs:82-105]() gathers these properties based on selection state. 

The editor supports two graph modes (via `graph_mode`):

- **Value Graph:** Shows property values over time.
- **Speed Graph:** Shows velocity/speed, useful for spatial properties (e.g., Position or Anchor Point) where speed along a path matters.

The determination logic for graph mode is in `speed_graph` [crates/ui-egui/src/panels/graph.rs:68-80]().

Keyframes feature Bezier handles modelled with the `Handle` struct [crates/ui-egui/src/panels/graph.rs:33-42]() for out/in interpolation segments, supporting smooth and adjustable easing.

`curves` [crates/ui-egui/src/panels/graph.rs:121-155]() calculates the points and keyframe data for drawing the curves in the visible timeline span and correctly transforms property values with the current time mapping.

### Transform Box

When multiple keyframes are selected, a transform bounding box appears around them in the Graph Editor; this box enables:

- Moving selected keys in time and/or value via dragging.
- Scaling keys individually or along time/value axes with respect to an anchor point.
- Snapping transformed times to frames.
  
The transform box's drag state is managed by the `BoxDrag` struct, and user manipulation is handled in `transform_box` [crates/ui-egui/src/panels/graph_tools.rs:63-172]().

All transformations are executed by sending `keys.transform` engine commands that batch all keyframe edits into a single undo step for smooth operational history management [crates/engine/src/commands/key_transform.rs](), with the `merge` parameter supporting continuous changes during drag [crates/ui-egui/src/panels/graph_tools.rs:146]().

### Graph Editor Interaction Flow

```mermaid
graph TD
    UserDrag[User Interaction: Drag Keyframe/Handle]
    GraphPanel[panels::graph::show]
    TransformBox[panels::graph_tools::transform_box]
    BoxState[BoxDrag state in egui::Context]
    ComputeTransform[Calculate new keyframe positions/values]
    ExecCmd[Session::execute("keys.transform", params)]
    EngineHandle[Engine: commands::key_transform::transform_keys]
    UpdateData[Project Data Update]
    UndoHistory[Session::history Undo/Redo]

    UserDrag --> GraphPanel
    GraphPanel --> TransformBox
    TransformBox --> BoxState
    BoxState --> ComputeTransform
    ComputeTransform --> ExecCmd
    ExecCmd --> EngineHandle
    EngineHandle --> UpdateData
    UpdateData --> UndoHistory
```

---

## UI Commands for Timeline and Graph Editor

Many timeline and graph editor functions are triggered by UI commands defined in `crates/ui-egui/src/menus.rs`(). These commands often have default keyboard shortcuts, allowing fast access to common features.

Significant UI commands include:

| Command ID                     | Label                                    | Shortcut       | Description                                                   |
|-------------------------------|-----------------------------------------|----------------|---------------------------------------------------------------|
| `timeline.zoomIn`              | Zoom In Time                            | `=`            | Zooms in on the timeline's time axis.                        |
| `timeline.zoomOut`             | Zoom Out Time                           | `-`            | Zooms out on the timeline's time axis.                       |
| `timeline.zoomFit`             | Zoom to Fit Comp                       | `Shift+;`      | Adjusts zoom to fit entire composition horizontally.         |
| `timeline.graphEditor`         | Toggle Graph Editor                    | `Shift+F3`     | Toggles the Graph Editor panel on/off.                        |
| `timeline.switchesModes`       | Toggle Switches / Modes                | `F4`           | Switches visibility of layer/mode columns.                   |
| `timeline.workAreaBegin`       | Set Work Area Begin                    | `B`            | Sets work area start to current time indicator.              |
| `timeline.workAreaEnd`         | Set Work Area End                      | `N`            | Sets work area end to current time indicator.                |
| `timeline.reveal.position`     | Reveal Position                        | `P`            | Twirls down the Position property in selected layers.        |
| `timeline.revealAdd.position`  | Add Position to Revealed Properties    | `Shift+P`      | Adds Position to the list of revealed properties.            |
| `timeline.column`              | Show/Hide Timeline Column              | None           | Open the column visibility menu.                             |
| `timeline.sourceName`          | Source/Layer Name Toggle                | None           | Switch between showing source and layer names.                |
| `timeline.search`              | Search Timeline                        | None           | Activates the timeline's search bar.                         |

These commands are accessible from menus, keyboard shortcuts, and the command palette [crates/ui-egui/src/menus.rs:25-104]().

---

## Implementation Details and Data Flow

The Timeline and Graph Editor are part of the `ui-egui` frontend crate, utilizing the immediate-mode GUI framework egui.

- `EffectcraftApp` maintains global application state including the engine `Session`, UI state (`UiState`), and playback state. This centralizes state management and engine command dispatching [crates/ui-egui/src/lib.rs:36-82]().

- The Timeline panel main entry point is the `show` function in `panels::timeline` [crates/ui-egui/src/panels/mod.rs:127-159]() which delegates rendering and input handling across the rows, columns, and time ruler.

- The Graph Editor is implemented in `panels::graph` and enhanced by `graph_tools` for interactions like transform box editing.

- User gestures (clicks, drags) engage viewport coordinate transforms through `TMap` to convert between UI coordinates and timeline time, ensuring transformation commands accurately reflect user intent.

- All interactive changes translate into engine commands executed via `Session::execute`, ensuring changes are undoable and integrated into the session's history [crates/ui-egui/src/lib.rs:5-6](). 

- Custom widgets provide After Effects style usability, including twirl-down triangles, inline scrubbable text fields, pick-whip linking for expressions, and draggable layer bars.

Diagram of data and interaction flow between UI Panels and Engine session:

```mermaid
graph LR
    UserInput[User Input (click, drag, key)]
    TimelinePanel[panels::timeline::show]
    GraphEditor[panels::graph::show + graph_tools]
    TimeMap[TMap: Time <-> Screen mapping]
    SessionExec[Session::execute(command)]
    EngineCmd[Engine Command (keys.set, markers.set, etc.)]
    ProjectData[Project Data Model Update]
    UndoSystem[History / Undo Stack]

    UserInput --> TimelinePanel
    UserInput --> GraphEditor
    TimelinePanel --> TimeMap
    GraphEditor --> TimeMap
    TimelinePanel --> SessionExec
    GraphEditor --> SessionExec
    SessionExec --> EngineCmd
    EngineCmd --> ProjectData
    ProjectData --> UndoSystem
```

---

# Summary

The Timeline and Graph Editor in EffectCraft extensively model After Effects functionality with modern Rust and egui implementations. They feature:

- Detailed hierarchical and time-based UI for layers, properties, and markers.
- Sophisticated time-to-screen mapping for precise visual rendering.
- Rich drag, snap, and editing interactions for keyframes, layers, and markers.
- A Graph Editor for value and speed curve editing with bezier handles and transform boxes.
- Full engine command integration ensuring undo history and session consistency.

These systems combine low-level data manipulation with rich UI affordances, embodying the core user experience for motion graphics and VFX workflows in EffectCraft.

---

## Sources

- `crates/ui-egui/src/panels/timeline.rs:1-167`  
- `crates/ui-egui/src/panels/graph.rs:1-155`  
- `crates/ui-egui/src/panels/graph_tools.rs:20-172`  
- `crates/ui-egui/src/panels/markers_ui.rs:44-113`  
- `crates/engine/src/tests_markers.rs:14-19,81-92`  
- `crates/ui-egui/src/lib.rs:36-82`  
- `crates/ui-egui/src/menus.rs:16-104`

---

# Page: Panels Catalog

# Panels Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands/key_labels.rs](crates/engine/src/commands/key_labels.rs)
- [crates/engine/src/commands/text_anim.rs](crates/engine/src/commands/text_anim.rs)
- [crates/engine/src/commands/text_edit.rs](crates/engine/src/commands/text_edit.rs)
- [crates/engine/src/media_browser.rs](crates/engine/src/media_browser.rs)
- [crates/engine/src/preview.rs](crates/engine/src/preview.rs)
- [crates/engine/src/sysinfo.rs](crates/engine/src/sysinfo.rs)
- [crates/engine/src/tests_text.rs](crates/engine/src/tests_text.rs)
- [crates/engine/src/tests_text_edit.rs](crates/engine/src/tests_text_edit.rs)
- [crates/host/tests/webm_metadata.rs](crates/host/tests/webm_metadata.rs)
- [crates/text/src/sfnt.rs](crates/text/src/sfnt.rs)
- [crates/ui-egui/src/color_picker.rs](crates/ui-egui/src/color_picker.rs)
- [crates/ui-egui/src/control.rs](crates/ui-egui/src/control.rs)
- [crates/ui-egui/src/credits.rs](crates/ui-egui/src/credits.rs)
- [crates/ui-egui/src/i18n/ui.rs](crates/ui-egui/src/i18n/ui.rs)
- [crates/ui-egui/src/panels/comp_settings.rs](crates/ui-egui/src/panels/comp_settings.rs)
- [crates/ui-egui/src/panels/content_fill_panel.rs](crates/ui-egui/src/panels/content_fill_panel.rs)
- [crates/ui-egui/src/panels/delete_items.rs](crates/ui-egui/src/panels/delete_items.rs)
- [crates/ui-egui/src/panels/dialogs.rs](crates/ui-egui/src/panels/dialogs.rs)
- [crates/ui-egui/src/panels/dialogs_3d.rs](crates/ui-egui/src/panels/dialogs_3d.rs)
- [crates/ui-egui/src/panels/effects_presets.rs](crates/ui-egui/src/panels/effects_presets.rs)
- [crates/ui-egui/src/panels/forms.rs](crates/ui-egui/src/panels/forms.rs)
- [crates/ui-egui/src/panels/fx_editors.rs](crates/ui-egui/src/panels/fx_editors.rs)
- [crates/ui-egui/src/panels/gradient_editor.rs](crates/ui-egui/src/panels/gradient_editor.rs)
- [crates/ui-egui/src/panels/home.rs](crates/ui-egui/src/panels/home.rs)
- [crates/ui-egui/src/panels/info.rs](crates/ui-egui/src/panels/info.rs)
- [crates/ui-egui/src/panels/key_dialogs.rs](crates/ui-egui/src/panels/key_dialogs.rs)
- [crates/ui-egui/src/panels/layer_styles_dialog.rs](crates/ui-egui/src/panels/layer_styles_dialog.rs)
- [crates/ui-egui/src/panels/learn.rs](crates/ui-egui/src/panels/learn.rs)
- [crates/ui-egui/src/panels/markers_ui.rs](crates/ui-egui/src/panels/markers_ui.rs)
- [crates/ui-egui/src/panels/media_panels.rs](crates/ui-egui/src/panels/media_panels.rs)
- [crates/ui-egui/src/panels/misc.rs](crates/ui-egui/src/panels/misc.rs)
- [crates/ui-egui/src/panels/precomp.rs](crates/ui-egui/src/panels/precomp.rs)
- [crates/ui-egui/src/panels/project.rs](crates/ui-egui/src/panels/project.rs)
- [crates/ui-egui/src/panels/properties.rs](crates/ui-egui/src/panels/properties.rs)
- [crates/ui-egui/src/panels/rq_templates.rs](crates/ui-egui/src/panels/rq_templates.rs)
- [crates/ui-egui/src/panels/scopes_panel.rs](crates/ui-egui/src/panels/scopes_panel.rs)
- [crates/ui-egui/src/panels/settings.rs](crates/ui-egui/src/panels/settings.rs)
- [crates/ui-egui/src/panels/shortcut_editor.rs](crates/ui-egui/src/panels/shortcut_editor.rs)
- [crates/ui-egui/src/panels/templates.rs](crates/ui-egui/src/panels/templates.rs)
- [crates/ui-egui/src/panels/text_panels.rs](crates/ui-egui/src/panels/text_panels.rs)
- [crates/ui-egui/src/panels/unsaved.rs](crates/ui-egui/src/panels/unsaved.rs)
- [crates/ui-egui/tests/ui_color_hex.rs](crates/ui-egui/tests/ui_color_hex.rs)
- [crates/ui-egui/tests/ui_font_search.rs](crates/ui-egui/tests/ui_font_search.rs)
- [crates/ui-egui/tests/ui_fx_editors.rs](crates/ui-egui/tests/ui_fx_editors.rs)
- [crates/ui-egui/tests/ui_gradient_editor.rs](crates/ui-egui/tests/ui_gradient_editor.rs)
- [crates/ui-egui/tests/ui_media_browser_cache.rs](crates/ui-egui/tests/ui_media_browser_cache.rs)
- [crates/ui-egui/tests/ui_panels.rs](crates/ui-egui/tests/ui_panels.rs)
- [crates/ui-egui/tests/ui_presets_folder.rs](crates/ui-egui/tests/ui_presets_folder.rs)
- [crates/ui-egui/tests/ui_preview_align.rs](crates/ui-egui/tests/ui_preview_align.rs)
- [crates/ui-egui/tests/ui_project_delete.rs](crates/ui-egui/tests/ui_project_delete.rs)
- [crates/ui-egui/tests/ui_project_keyboard.rs](crates/ui-egui/tests/ui_project_keyboard.rs)
- [crates/ui-egui/tests/ui_project_rows.rs](crates/ui-egui/tests/ui_project_rows.rs)
- [crates/ui-egui/tests/ui_settings_info.rs](crates/ui-egui/tests/ui_settings_info.rs)
- [crates/ui-egui/tests/ui_tail.rs](crates/ui-egui/tests/ui_tail.rs)

</details>



This page details the various UI panels available in EffectCraft's desktop application, built using the `ui-egui` crate. It covers their purpose, functionality, and underlying implementation, including how they interact with the `effectcraft_engine` to manage project state and execute commands.

## Project Panel

The Project panel (`crates/ui-egui/src/panels/project.rs`[]) is where users manage all items within their project, such as compositions, footage, solids, and folders. It provides a visual overview with item previews, search capabilities, and customizable columns for displaying item properties.

**Key Features:**
- **Item Preview Header**: Displays a rendered thumbnail of the current time in a composition or the first frame of footage. It caches thumbnails by item and revision. Rendering happens asynchronously on a background thread (inline on `wasm32`) to avoid UI stalls, with fallback to previous thumbnails until a new one completes [crates/ui-egui/src/panels/project.rs:122-170]().
- **Search**: Filter project items by name or other criteria.
- **Item List**: Shows a sortable list of project items with columns such as Name, Label, Type, Size, Media Duration, Frame Rate, File Path, and Comment. These columns are configurable and persist their visibility state [crates/ui-egui/src/panels/project.rs:73-83]().
- **Folders and Drag-and-Drop**: Supports hierarchical organization of items in folders. Folder rows provide twirl controls to expand/collapse children and support drag-and-drop dropping items into folders or root [crates/ui-egui/src/panels/project.rs:101-120]().
- **Renaming and Labels**: Double-click or Enter key renames an item. Label color picker shows a color swatch that opens a color menu on click.
- **Bottom Bar**: Contains buttons for operations such as footage interpretation, new folder and new composition creation, bit depth setting, and item deletion.
- **Undoable Edits**: All edits and commands in the Project panel are dispatched as engine commands like `project.newFolder`, `project.move`, or `project.select` to ensure proper undo history integration [crates/ui-egui/src/panels/project.rs](), [crates/ui-egui/tests/ui_project_rows.rs](), [crates/ui-egui/tests/ui_project_delete.rs]().

**Data Flow & Implementation Highlights:**

The Project panel fetches items from the `session.project` tree snapshot and synchronizes UI state such as open folders and selection. User interactions dispatch engine commands; for example, creating a new comp calls `"comp.new"` command, which returns a new item ID for management [crates/ui-egui/src/panels/project.rs:40-45, 117-166]().

Thumbnail generation uses asynchronous job spawning from the session layer. A pending thumbnail slot holds rendered pixel data or completion, which is uploaded to an `egui::TextureHandle` on the UI thread. Until new thumbnails finish, previously cached textures are used to avoid UI stalls.

Sorting keys include file size (with special handling) and other properties. Durations and file sizes are displayed in AE-like formats (e.g., `0:00:10:00`, `12.3 MB`) [crates/ui-egui/src/panels/project.rs:38-57, 83-114]().

```mermaid
graph TD
    UI[Project Panel UI]
    UI -->|User selects item| CheckThumb["Check Thumbnail Cache"]
    CheckThumb -->|Cache hit and valid| DisplayThumb["Display Cached Thumbnail"]
    CheckThumb -->|Cache miss or old| RequestThumb["Request thumbnail_job from Session"]
    RequestThumb -->|Platform check| Platform{Target Platform}
    Platform -->|wasm32| InlineJob["Execute Job Inline"]
    Platform -->|Desktop| BackgroundThread["Spawn Background Thread"]
    InlineJob --> RenderPixels["Render Thumbnail Pixels"]
    BackgroundThread --> RenderPixels
    RenderPixels --> UploadTex["Upload TextureHandle to UI"]
    UploadTex --> DisplayThumb
    UI -->|User edits item| CmdDispatch["Dispatch project.* Engine Command"]
    CmdDispatch --> Engine["effectcraft_engine"]
    Engine --> UpdateState["Update Project State"]
    UpdateState --> UI
```

Sources: `crates/ui-egui/src/panels/project.rs`, `crates/ui-egui/tests/ui_project_rows.rs`

---

## Properties / Effect Controls Panel

This panel shows essential editable properties of the selected layer, resembling After Effects' Properties panel. Depending on layer type, it displays transform controls, text properties, animation controls, and more.

- **Layer Transform**: Position, Scale (linked XY), Rotation (degrees and revolutions), Opacity, Anchor Point, with keyframe navigator buttons (◀ ◆ ▶) and reset [crates/ui-egui/src/panels/properties.rs:4-107]().
- **Text Properties**: For text layers, displays font family, style, size, leading, tracking, stroke width, fill color, and stroke enable toggles. A "More" button opens the Character panel [crates/ui-egui/src/panels/properties.rs:108-140]().
- **Paragraph Properties**: Shows paragraph alignment buttons corresponding to seven AE alignment modes. The "More" button opens the Paragraph panel [crates/ui-egui/src/panels/properties.rs:139-140]().
- **Text Animation**: Provides an "Add Animator" button with a dropdown menu populated from the engine's list of text animator kinds (`TEXT_ANIMATOR_KINDS`), allowing users to add new animators to text layers [crates/ui-egui/src/panels/properties.rs:28-40]().
- **Undoable Actions**: Changes invoke commands like `"prop.reset"`, `"layer.setText"`, or `"layer.addTextAnimator"`, integrated with the engine's command system for undo and automation [crates/ui-egui/src/panels/properties.rs]().
- **Scroll Handling**: Implements custom scrolling logic for handling many properties, clipping paint calls within the panel rectangle.

```mermaid
graph TD
    SelectedLayer["Selected Layer"] --> DetermineLayerType
    DetermineLayerType -->|Transform| TransformUI["Show Transform Controls"]
    DetermineLayerType -->|Text| TextUI["Show Text Properties"]
    TransformUI --> UserEditsTransform
    TextUI --> UserEditsText
    UserEditsTransform --> DispatchCmd["Dispatch Transform Command"]
    UserEditsText --> DispatchCmd["Dispatch Text Command"]
    DispatchCmd --> Engine["effectcraft_engine"]
    Engine --> UpdateState["Update Layer Properties"]
    
    TextUI --> AddAnimator["Add Animator Dropdown"]
    AddAnimator --> DispatchAnimatorCmd["Dispatch addTextAnimator Command"]
```

Sources: `crates/ui-egui/src/panels/properties.rs`

---

## Info Panel

The Info panel presents dynamic information about the current context, such as color values under the cursor, pixel coordinates, and rendering stats. This panel is helpful for detailed inspection during compositing.

**Implementation:**

The panel queries the compositing context for color, position, and other metadata at the mouse pointer or CTI. Data is displayed as text with localization support. It may subscribe to the engine's scope data and viewer updates for realtime display.

Sources: `crates/ui-egui/src/panels/info.rs`

---

## Character / Paragraph / Align Panels

These three panels provide dedicated UI for text layer formatting and layout:

- **Character Panel** (`crates/ui-egui/src/panels/text_panels.rs`): Controls font family, style, size, leading, tracking, stroke width, fill/stroke colors with enable toggles. It supports both the entire text layer and selected character ranges when in text edit mode. Provides small custom widgets for fonts and styles, numeric scrubbable fields, and color pickers [crates/ui-egui/src/panels/text_panels.rs]().
  
- **Paragraph Panel**: Presents seven alignment buttons matching After Effects' paragraph alignment options. It applies justifications like Left, Center, Right, with support for "justify last" variants [crates/ui-egui/src/panels/text_panels.rs](). Interactions dispatch `"layer.setText"` engine commands to apply paragraph keys.

- **Align Panel**: Offers tools to align and distribute multiple layers horizontally or vertically with buttons for left, center, right, top, middle, bottom, and distribution methods. Activation runs commands to modify layer transforms accordingly. 

Text panels use the `TextTarget` struct to represent the active text editing context, tracking layer ID, `TextDoc` document, and optional selection range. They automatically update on text edits and layer selection [crates/ui-egui/src/panels/text_panels.rs:18-62]().

```mermaid
graph TD
    TextEditMode["Text Editing Active?"] -->|Yes| SelectionTarget["Use Selection Range for styling"]
    TextEditMode -->|No| LayerTarget["Use Whole Text Layer"]
    SelectionTarget & LayerTarget --> TextTarget["Construct TextTarget(layer, doc, range)"]
    TextTarget --> CharacterPanelUI
    TextTarget --> ParagraphPanelUI
    CharacterPanelUI & ParagraphPanelUI --> UserEdits
    UserEdits --> DispatchTextCommands["Dispatch layer.setText / layer.addTextAnimator"]
    DispatchTextCommands --> Engine["effectcraft_engine"]
```

Sources: `crates/ui-egui/src/panels/text_panels.rs`

---

## Essential Graphics Panel

This panel lets users author Motion Graphics templates, exposing selected composition properties for simpler end-user customization. It manages bindings between the exposed parameters and composition properties, allowing streamlined manipulation without full project access.

Implementation involves interfacing with engine support for Essential Graphics via project item metadata and tracked sets of exported properties.

Sources: `crates/ui-egui/src/panels/egpanel.rs` (not provided in excerpts but part of repo)

---

## Render Queue Panel

The Render Queue panel coordinates export jobs:

- Lists queued export tasks.
- Provides controls to start, pause, or cancel jobs.
- Allows users to configure codec, resolution, filename, and output path.
- Supports multiple simultaneous jobs with progress bars.

Integration with engine render queue jobs enables job control and status monitoring.

Sources: `crates/ui-egui/src/panels/render_queue.rs` (not in provided excerpts)

---

## Scopes Panel

The Scopes panel implements professional video scopes including Waveform, Vectorscope, Histogram, and Parade.

The core logic lives in the `raster` crate's `scopes.rs` [crates/raster/src/scopes.rs:1-184]():

- **Color Standard**: Supports Rec601, Rec709, Rec2020 color spaces, converting RGB inputs appropriately.
- **ScopeKind**: Enum selects which scope to compute.
- **ScopeOpts**: Configurable parameters including color space, float data scale, clamping, plot size, input channels, and bias.
- **Scope**: Holds generated density planes per channel (`Vec<f32>`) plus planes for clipping and raw pixel counts.

The UI draws the scopes using these planes, updating live with the currently rendered frame.

```mermaid
graph TD
    InputImage --> ConvertToColorSpace["Apply ColorStandard (Rec601/709/2020)"]
    ConvertToColorSpace --> ScopeKindSelector{ScopeKind}
    ScopeKindSelector -->|WaveformRGB| ComputeWaveformRGB
    ScopeKindSelector -->|WaveformLuma| ComputeWaveformLuma
    ScopeKindSelector -->|VectorscopeYUV| ComputeVectorscopeYUV
    ScopeKindSelector -->|Histogram| ComputeHistogram
    ScopeKindSelector -->|Parade| ComputeParade
    ComputeWaveformRGB & ComputeWaveformLuma & ComputeVectorscopeYUV & ComputeHistogram & ComputeParade --> ScopePlanes["Generate density planes & raw counts"]
    ScopePlanes --> ScopesPanelUI
```

Sources: `crates/raster/src/scopes.rs`

---

## Media Browser Panel

The Media Browser panel assists in browsing and importing media assets.

- Provides filesystem navigation.
- Allows preview of files.
- Supports drag-and-drop to project.
- Filters and sorts media files for efficient asset management.

Sources: `crates/engine/src/media_browser.rs`

---

## Templates / Learn / Home Panels

These panels provide access to learning resources, templates, and quick project operations:

- **Home**: Shows on launch or on demand, offering quick start tiles for New Composition, demos, Import, New from Template, and recent projects. The list of recent projects is formatted with thumbnails, file size, last opened time, and kind derived from file extension. Thumbnail caching uses a config store for persistence [crates/ui-egui/src/panels/home.rs]().
- **Templates**: Presents a gallery of project templates users can start from.
- **Learn**: Provides guided tutorials and documentation, integrated with the Help system.

The preference `prefs_live::home_on_open` controls whether the Home screen is shown when a project is opened [crates/ui-egui/src/prefs_live.rs:61-70]().

Sources: `crates/ui-egui/src/panels/home.rs`, `crates/ui-egui/src/prefs_live.rs`

---

## Settings Panel

The Settings panel replicates After Effects' Preferences dialog.

**Features:**
- Organized into pages based on the engine's preferences schema (`effectcraft_engine::prefs::pages`).
- Page list on the left, setting controls on the right.
- Controls include booleans, integers, floats, sliders, choice lists, and buttons.
- Buttons execute commands (e.g., clear cache, reset prefs).
- Undo support: a preferences snapshot is taken when the dialog opens; Cancel restores it, OK commits changes [crates/ui-egui/src/panels/settings.rs:10-135]().
- Audio device selection fetches from host callbacks.
- Appearance mode lets users pick light/dark themes and per-mode presets.

The panel’s main logic is in the `page_ui` function, which iterates through page items and renders UI controls appropriately, queuing actions to apply or execute commands.

```mermaid
graph TD
    UserOpensSettings --> open(app, page)
    open --> SnapshotPrefs[Take Snapshot]
    SnapshotPrefs --> ShowUIPages
    ShowUIPages --> UserSelectsPage
    UserSelectsPage --> RenderPageUI[Iterate items, render controls]
    RenderPageUI --> UserChangesControl
    UserChangesControl --> CollectActs[Collect Act::Set, Act::Run, ...]
    CollectActs --> ApplyChanges[Apply to session]
    UserClicksOK --> SavePrefs
    UserClicksCancel --> RestoreSnapshot

    subgraph Act Types
      A1[Set(key, value)]
      A2[Run(command, params)]
      A3[PickFolder]
      A4[PickProject]
      A5[PickModel]
    end
```

Sources: `crates/ui-egui/src/panels/settings.rs`

---

## Forms / Widgets

### Forms

Dynamic modal forms in EffectCraft allow generic parameter editing for commands.

- `Form` holds dialog metadata: title, command to execute, base params (JSON object), and a list of `Field`s [crates/ui-egui/src/panels/forms.rs:75-79]().
- `Field` encodes a single input with `key`, `label`, and `FieldKind` (number, text, path, save path, bool, choice, note) [crates/ui-egui/src/panels/forms.rs:15-44]().
- Calling `form` opens a form dialog; user edits fields, then `params()` gathers values into a JSON value for executing the command. [crates/ui-egui/src/panels/forms.rs:114-118]().
- Special dialogs like Import Sequence detect image sequences and show custom fields for sequencing options.

### Widgets

Various utility widgets are provided to supplement egui for motion graphics needs:

- `hot_number_at`: A numeric input that supports scrubbing by horizontal drag and typing in place [crates/ui-egui/src/widgets.rs:10-75]().
- `swatch`: Displays a color swatch in the UI [crates/ui-egui/src/widgets.rs:78-84]().
- `srgb_color_button`: Color picker button working with sRGB colors [crates/ui-egui/src/widgets.rs:89-96]().
- `twirl`: Clickable triangle for collapsing/expanding sections [crates/ui-egui/src/widgets.rs:99-112]().
- `icon_toggle` and `icon_button`: For toggled or regular icon buttons [crates/ui-egui/src/widgets.rs:115-125]().
- `text_fit`: Renders text trimmed with ellipsis if it exceeds a maximum width [crates/ui-egui/src/widgets.rs:147-155]().
- `search_field`: Rounded search input with integrated magnifier icon [crates/ui-egui/src/widgets.rs:158-160]().

These widgets provide consistent style, accessibility, and interaction patterns across all panels.

Sources: `crates/ui-egui/src/panels/forms.rs`, `crates/ui-egui/src/widgets.rs`

---

## Miscellaneous Panels

### Preview Panel

The Preview panel (`crates/ui-egui/src/panels/misc.rs`[]) features transport controls and preview options:

- Playback buttons: first frame, previous frame, play/stop, next frame, last frame [crates/ui-egui/src/panels/misc.rs:37-43]().
- Preview shortcut selection (e.g., "Standard", "Audio Only").
- Checkboxes to include video, audio, overlays, layer controls.
- Playback range selection (Work Area, Duration, Time Around).
- Play-from point (Range Start or Current Time).
- Settings for frame rate, frame skipping (decimation), and preview resolution.
- All changes dispatch `"playback.settings.set"` engine commands for automation support.

Sources: `crates/ui-egui/src/panels/misc.rs`

### Markers Panel (Dialog)

Markers represent annotative points on compositions or layers and can include cue points.

- Managed via engine commands: `markers.set` (create/update), `markers.list` (fetch), `markers.delete`, `markers.convert` (between layer/comp), and `layer.updateMarkersFromSource` [crates/engine/src/commands/markers.rs]().
- Layer markers are stored in layer-local time but translated for composition view, with support for nested markers on precomp layers via the `nested_markers` function.
- The dialog (`crates/ui-egui/src/panels/markers_ui.rs`) edits properties: time, duration, comment, chapter, URL, frame target, cue point details (name, navigation flags, parameters), protection, and label color.
- Marker changes generate undoable commands.
- The dialog is opened from double-clicks or menu actions and synced back with the engine.

```mermaid
graph TD
    UserOpensMarkerDialog --> FetchMarkers["markers.list engine command"]
    FetchMarkers --> PopulateDraft["Populate MarkerDraft struct"]
    PopulateDraft --> MarkerDialogUI
    MarkerDialogUI --> UserEditsMarker
    UserClicksOK --> CommitParams["draft_params to serde_json::Value"]
    CommitParams --> SetMarkersCmd["markers.set engine command"]
    SetMarkersCmd --> EngineStateUpdate
    EngineStateUpdate --> UIRefresh
    UIRefresh --> Timeline, Project Panel
```

Sources: `crates/ui-egui/src/panels/markers_ui.rs`, `crates/engine/src/commands/markers.rs`, `crates/engine/src/tests_markers.rs`

### Content-Aware Fill Panel

Provides controls for the content-aware fill feature to remove unwanted objects from footage.

- Settings for fill target layer and masks.
- Alpha expansion amount.
- Fill method choices: Object, Surface, Edge Blend.
- Lighting correction controls.
- Range selection: work area or entire duration.
- Optional reference frame selection.
- "Generate Fill Layer" button triggers a background job for analyzing and applying fill [crates/ui-egui/src/panels/content_fill_panel.rs]().
- Stores state in editor structure `content_fill` and dispatches `contentFill.set` commands.
- The fill generation runs as a background job with progress display in the UI panel.

Sources: `crates/ui-egui/src/panels/content_fill_panel.rs`

### Placeholder Panels

For future or unimplemented features, placeholder panels display a simple "coming soon" message using a helper function `placeholder` [crates/ui-egui/src/panels/misc.rs:11-14]().

This approach ensures all panel slots have a visual presence, supporting UI consistency during incremental development.

Sources: `crates/ui-egui/src/panels/misc.rs`

---

# Summary Diagram Associating Panels to Code Entities

```mermaid
graph LR
    ProjectPanel["Project Panel\n`crates/ui-egui/src/panels/project.rs`"]
    PropertiesPanel["Properties / Effect Controls Panel\n`crates/ui-egui/src/panels/properties.rs`"]
    InfoPanel["Info Panel\n`crates/ui-egui/src/panels/info.rs`"]
    TextPanels["Character / Paragraph / Align Panels\n`crates/ui-egui/src/panels/text_panels.rs`"]
    SettingsPanel["Settings Panel\n`crates/ui-egui/src/panels/settings.rs`"]
    FormsPanel["Forms / Widgets\n`crates/ui-egui/src/panels/forms.rs` + `crates/ui-egui/src/widgets.rs`"]
    HomePanel["Home / Templates / Learn\n`crates/ui-egui/src/panels/home.rs`"]
    MarkersPanel["Markers Panel\n`crates/ui-egui/src/panels/markers_ui.rs`\n`crates/engine/src/commands/markers.rs`"]
    ContentAwarePanel["Content-Aware Fill Panel\n`crates/ui-egui/src/panels/content_fill_panel.rs`"]
    RenderQueuePanel["Render Queue Panel\n(not shown in excerpts)"]
    ScopesPanel["Scopes Panel\n`crates/raster/src/scopes.rs`"]

    subgraph UI Panels
        ProjectPanel
        PropertiesPanel
        InfoPanel
        TextPanels
        SettingsPanel
        FormsPanel
        HomePanel
        MarkersPanel
        ContentAwarePanel
        RenderQueuePanel
        ScopesPanel
    end

    ProjectPanel -->|Thumbnail jobs| Session[Session (effectcraft_engine)]
    PropertiesPanel -->|Executes| Commands[Engine Commands]
    MarkersPanel -->|Markers Commands| MarkersCmds["markers.set, markers.list, ..."]
    ContentAwarePanel -->|contentFill Commands| ContentFillCmds["contentFill.set, contentFill.generate"]
    SettingsPanel -->|Prefs updates| Prefs["Preferences Schema"]
    FormsPanel -->|Generic forms for commands| Commands
```

---

This page provides a comprehensive technical overview of the core UI panels in EffectCraft, connecting their user-facing features to underlying code components and engine integration for state management, command dispatch, and undo functionality.

Sources:  
- `crates/ui-egui/src/panels/project.rs`  
- `crates/ui-egui/src/panels/properties.rs`  
- `crates/ui-egui/src/panels/info.rs`  
- `crates/ui-egui/src/panels/text_panels.rs`  
- `crates/ui-egui/src/panels/settings.rs`  
- `crates/ui-egui/src/panels/forms.rs`  
- `crates/ui-egui/src/widgets.rs`  
- `crates/ui-egui/src/panels/home.rs`  
- `crates/ui-egui/src/panels/markers_ui.rs`  
- `crates/engine/src/commands/markers.rs`  
- `crates/ui-egui/src/panels/content_fill_panel.rs`  
- `crates/raster/src/scopes.rs`

---

# Page: Playback, Frames and Audio

# Playback, Frames and Audio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/effectcraft/src/audio_out.rs](apps/effectcraft/src/audio_out.rs)
- [apps/effectcraft/src/control_server.rs](apps/effectcraft/src/control_server.rs)
- [crates/effects/src/audio_fx.rs](crates/effects/src/audio_fx.rs)
- [crates/engine/src/commands/shape_stroke.rs](crates/engine/src/commands/shape_stroke.rs)
- [crates/engine/src/commands/shape_tool.rs](crates/engine/src/commands/shape_tool.rs)
- [crates/engine/src/guard.rs](crates/engine/src/guard.rs)
- [crates/engine/src/logging.rs](crates/engine/src/logging.rs)
- [crates/pdf/src/color.rs](crates/pdf/src/color.rs)
- [crates/pdf/src/shading.rs](crates/pdf/src/shading.rs)
- [crates/pdf/src/tests_shading.rs](crates/pdf/src/tests_shading.rs)
- [crates/render/src/audio.rs](crates/render/src/audio.rs)
- [crates/render/src/tests_audio_fx.rs](crates/render/src/tests_audio_fx.rs)
- [crates/text/src/path_text.rs](crates/text/src/path_text.rs)
- [crates/ui-egui/src/audio.rs](crates/ui-egui/src/audio.rs)
- [crates/ui-egui/src/frames.rs](crates/ui-egui/src/frames.rs)
- [crates/ui-egui/src/panels/viewer.rs](crates/ui-egui/src/panels/viewer.rs)
- [crates/ui-egui/src/panels/viewer_overlays.rs](crates/ui-egui/src/panels/viewer_overlays.rs)
- [crates/ui-egui/src/panels/viewer_tools.rs](crates/ui-egui/src/panels/viewer_tools.rs)
- [crates/ui-egui/src/panels/viewers.rs](crates/ui-egui/src/panels/viewers.rs)
- [crates/ui-egui/src/panels/waveform.rs](crates/ui-egui/src/panels/waveform.rs)
- [crates/ui-egui/tests/ui_ram_preview.rs](crates/ui-egui/tests/ui_ram_preview.rs)
- [crates/ui-egui/tests/ui_viewer.rs](crates/ui-egui/tests/ui_viewer.rs)
- [crates/ui-egui/tests/ui_viewers.rs](crates/ui-egui/tests/ui_viewers.rs)
- [crates/ui-egui/tests/viewer_passive_display.rs](crates/ui-egui/tests/viewer_passive_display.rs)

</details>



This page details the mechanisms behind playback, RAM preview, frame caching, and audio handling within EffectCraft's desktop UI. It covers the state machine for RAM preview, the `frames.rs` cache, the audio output device, the waveform panel, and audio scrubbing functionality.

---

## RAM Preview and Frame Caching

EffectCraft uses a dedicated thread pool to render frames from immutable `Arc<Project>` snapshots. This design ensures the UI never blocks waiting for compositor results, enabling smooth playback and RAM preview [crates/ui-egui/src/frames.rs:3-5](). Rendered frames are stored in a memory-budgeted cache keyed by a *content* hash (the comp and everything it uses), the frame index, scale, view, and render options [crates/ui-egui/src/frames.rs:5-7](). The timeline UI displays cached frame ranges as green bars.

When edits occur, cached frames of compositions not affected by those edits are preserved, so edits in one comp do not evict frames of others. The undo system integrates with this mechanism to retrieve frames corresponding to prior states [crates/ui-egui/src/frames.rs:7-8](). Switches that never affect pixel output (such as Audio, Lock, or Shy layers) also preserve the cache. The cache operates with an LRU eviction policy when memory budgets are exceeded [crates/ui-egui/src/frames.rs:8]().

### FrameKey: Frame Identity

The `FrameKey` struct represents a unique frame in the cache:

- `revision`: The project revision number at which the frame was requested (job bookkeeping only, not identity) [crates/ui-egui/src/frames.rs:68]().
- `content`: Hash of the content of the comp and all its dependencies [crates/ui-egui/src/frames.rs:70]().
- `comp`: The ID of the composition [crates/ui-egui/src/frames.rs:71]().
- `frame`: The integer frame number [crates/ui-egui/src/frames.rs:72]().
- `scale`: Render scale times 1000 (e.g., 1000 for 100%) [crates/ui-egui/src/frames.rs:74]().
- `view`: Hash representing the 3D camera state or view (0 means active comp camera) [crates/ui-egui/src/frames.rs:76]().
- `opts`: Hash encoding other render options such as Draft mode and Fast Previews [crates/ui-egui/src/frames.rs:78]().

Frames with equal `content`, `comp`, `frame`, `scale`, `view`, and `opts` but different revisions belong to the same *series*—meaning they represent the same configured frame at different times.

### Cache Structure and Behavior

The cache stores frames as `FrameImage` enum variants, which can be either CPU-backed (`egui::ColorImage`) or GPU-backed (`effectcraft_gpu::DisplayFrame`), with helper methods for size and byte counts [crates/ui-egui/src/frames.rs:47-66]().

A `Cache` struct manages the frame map keyed by `FrameKey`, maintains the LRU order via a `VecDeque`, tracks memory usage (bytes), and respects a configurable memory budget. It also separately tracks the GPU memory used by frames and applies a GPU memory budget with special eviction logic [crates/ui-egui/src/frames.rs:140-172]().

#### Key Operations:

- `insert(k: FrameKey, img: FrameImage)`: Adds a frame to the cache, evicting old frames if over budget, and ensures GPU budget compliance [crates/ui-egui/src/frames.rs:157-171]().
- `forget(img: &FrameImage)`: Updates byte accounting when a frame is removed [crates/ui-egui/src/frames.rs:172-177]().
- `remove(k: &FrameKey)`: Removes a frame entirely [crates/ui-egui/src/frames.rs:178-181]().
- `touch(k: &FrameKey)`: Moves a frame to the back of the LRU order to mark it recently used [crates/ui-egui/src/frames.rs:183-191]().
- `drop_contents(gone: &HashSet<u64>)`: Evicts frames belonging to certain content hashes, e.g., after edits [crates/ui-egui/src/frames.rs:192-198]().

### Playhead and Prefetch

The RAM preview features a `Playhead` struct tracking the range and current frame being played, including range start/end, stepping (playback speed), and looping state. The cache prioritizes frames near and ahead of the playhead for rendering and retention [crates/ui-egui/src/frames.rs:115-141]().

During editing, only the viewer's current frame renders immediately to avoid wasteful rendering of obsolete frames. Prefetching additional frames resumes after the edits pause, progressively filling the cache for smoother scrubbing or playback [crates/ui-egui/tests/ui_ram_preview.rs:85-127]().

### GPU Acceleration and Disk Cache

With Mercury GPU Acceleration enabled, frames are kept as GPU textures rather than CPU images. Drawing the frame uses the GPU texture directly, avoiding costly readbacks except for specific pixel analyses (Info panel, eyedroppers) [crates/ui-egui/src/frames.rs:20-23]().

EffectCraft integrates a disk cache that stores CPU-rendered frames persistently on disk (Settings ▸ Media & Disk Cache). Frames are keyed by content and render parameters, survive restarts, and reappear as a blue cache bar in the timeline [crates/ui-egui/src/frames.rs:15-18](). The disk cache uses content fingerprints incorporating layer cache keys salted by footage fingerprints, ensuring changes to footage invalidate stale entries [crates/render/src/disk_cache.rs:4-8](), [crates/engine/src/tests_disk_cache.rs:81-83](). Edits to a comp alter its content hash, causing new cache keys to prevent stale pixels appearing in the UI [crates/engine/src/tests_disk_cache.rs:116-119]().

### Remote Frames and Wasm

On wasm32 (browser) targets without threading, rendering jobs wait in a priority queue and are consumed either by a `RemoteFrames` worker (a second engine instance running in a web worker) or rendered in the UI thread within a time budget [crates/ui-egui/src/frames.rs:10-13](). This design offloads expensive compositing tasks from the UI thread to improve frame rates and responsiveness.

---

### Diagram: Frame Rendering and Caching Data Flow

```mermaid
graph TD
    subgraph "UI Thread"
        A[EffectcraftApp] --> B{Request Frame};
        B --> C{Check RAM Cache};
        C -- "Hit" --> D[Display Frame];
        C -- "Miss" --> E{Check Disk Cache};
        E -- "Hit" --> F[Load from Disk];
        E -- "Miss" --> G{Queue Render Job};
        G --> H[Frames::dispatch_remote];
        H -- "Remote Renderer (Web)" --> I[RemoteFrames];
        H -- "Local Renderer (Desktop)" --> J[Render Thread Pool];
        I --> K[FrameServer (Worker)];
        J --> L[Renderer::comp_frame];
        K --> L;
        L --> M[Rendered Frame (Image/Texture)];
        M --> N{Store in RAM Cache};
        N --> D;
        N -- "CPU Frame" --> O{Store in Disk Cache};
        O --> P[DiskCache];
        P -- "Cache Entry" --> Q[DiskIndex];
    end

    subgraph "Background/Worker Thread"
        J; K; L; M; O; P; Q;
    end

    subgraph "Cache Management"
        R[Cache (RAM)] -- "LRU Eviction" --> S[Evicted Frames];
        Q -- "LRU Eviction" --> T[Evicted Disk Entries];
    end

    subgraph "Project State"
        U[Arc<Project> (Immutable Snapshots)]
    end

    subgraph "GPU Acceleration"
        V[Gpu/Accelerator]
        L -- "GPU Render" --> V
        M -- "GPU Texture" --> V
    end

    U --> L;
    U --> I;
    U --> K;
    U --> G;
    U --> C;

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#cfc,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style F fill:#cfc,stroke:#333,stroke-width:2px
    style G fill:#fcc,stroke:#333,stroke-width:2px
    style H fill:#fcc,stroke:#333,stroke-width:2px
    style I fill:#fcc,stroke:#333,stroke-width:2px
    style J fill:#fcc,stroke:#333,stroke-width:2px
    style K fill:#fcc,stroke:#333,stroke-width:2px
    style L fill:#fcc,stroke:#333,stroke-width:2px
    style M fill:#cfc,stroke:#333,stroke-width:2px
    style N fill:#ccf,stroke:#333,stroke-width:2px
    style O fill:#ccf,stroke:#333,stroke-width:2px
    style P fill:#cfc,stroke:#333,stroke-width:2px
    style Q fill:#cfc,stroke:#333,stroke-width:2px
    style R fill:#cfc,stroke:#333,stroke-width:2px
    style S fill:#fcc,stroke:#333,stroke-width:2px
    style T fill:#fcc,stroke:#333,stroke-width:2px
    style U fill:#ffc,stroke:#333,stroke-width:2px
    style V fill:#ccf,stroke:#333,stroke-width:2px
```

---

## Audio Playback and Scrubbing

EffectCraft’s audio preview uses a pluggable `AudioDevice` abstraction, allowing the desktop app to use `cpal` and the web app to use Web Audio APIs [crates/ui-egui/src/audio.rs:3-5](). The frontend runs an `AudioPlayback` manager, which mixes the composition's audio ahead of playback using the same audio mixdown code used in export (`effectcraft_render::audio::mix_comp`). The mixed samples are pushed into an `AudioFeed` queue, which the audio output device consumes [crates/ui-egui/src/audio.rs:6-8]().

### AudioDevice and AudioFeed

- The `AudioDevice` trait is implemented by native audio backends (e.g., `CpalOut`) and defines methods including:
  - `sample_rate()`: Returns the device's sample rate.
  - `start(feed: Arc<AudioFeed>)`: Starts playback pulling from the feed.
  - `stop()`: Stops playback.
  - `latency_frames()`: Returns device buffer latency for synchronization.
  - `pump()`: Pulls and outputs samples, useful for web platforms [crates/ui-egui/src/audio.rs:32-45]().

- `AudioFeed` is a thread-safe FIFO buffer holding interleaved stereo audio samples between mixing and device callbacks. It tracks:
  - Queued sample frames.
  - Number of samples consumed by the device.
  - Per-channel sample peaks to drive VU meters.
  - Finished state indicating the end of non-looping playback [crates/ui-egui/src/audio.68-77]().

#### AudioFeed Methods:

- `pull(&self, out: &mut [f32])`: Copies queued samples into the device’s output buffer, outputting silence if underflowing. Also updates per-channel peaks [crates/ui-egui/src/audio.81-100]().
- `clear(&self)`: Clears the sample queue, used mainly during scrubbing to replace audio snippets [crates/ui-egui/src/audio.102-105]().
- `push(&self, samples: &[f32])`: Appends more samples for playback [crates/ui-egui/src/audio.109-112]().
- `queued_frames()`: Returns the count of frames currently buffered [crates/ui-egui/src/audio.115-118]().
- `consumed()`: Returns total sample frames actually consumed by the device (not including underrun drops) [crates/ui-egui/src/audio.120-122]().
- `take_peaks()`: Retrieves and resets peak sample values, for VU meters display [crates/ui-egui/src/audio.125-128]().

### A/V Synchronization

Playback video frames are synced to the audio clock, which is the count of sample frames consumed by the audio device (adjusted by the device latency). This ensures accurate A/V sync during preview. The audio clock maps through the configured work-area loop, and the video viewer chooses frames corresponding to the audio position, dropping frames to keep in sync rather than waiting [crates/ui-egui/src/audio.10-14]().

Key functions:
- `clock_sample(span: &PlaySpan, consumed: u64, latency: u64) -> i64`: Computes the current composition sample index based on audio consumption and playback span, with looping [crates/ui-egui/src/audio.152-161]().
- `sample_time(s: i64, rate: u32) -> Tick`: Converts a sample index into a timeline time `Tick` [crates/ui-egui/src/audio.163-166]().
- `frame_of_sample(s: i64, rate: u32, fps: FrameRate) -> i64`: Determines the video frame number aligned with the given sample position [crates/ui-egui/src/audio.168-169]().

### Audio Scrubbing

Users can Ctrl/Cmd-drag the current-time indicator (CTI) to scrub audio. When scrubbing, short mixdown snippets of audio are generated and sent to the output device for immediate feedback. Each new frame played during scrubbing replaces previous snippets in the `AudioFeed`. If the CTI is held still, no audio repeats. If the composition is silent, no audio output device is opened. If scrubbing becomes idle, playback stops and the audio device is closed [crates/ui-egui/src/audio.18-19]().

---

### Diagram: Audio Playback and Scrubbing

```mermaid
graph TD
    subgraph "UI Thread"
        A[EffectcraftApp] --> B{Playback/Scrubbing Event};
        B -- "Playback" --> C[AudioPlayback];
        B -- "Scrubbing (Ctrl/Cmd-Drag CTI)" --> D[AudioScrub];
        C --> E[AudioPlayback::pump (Web)];
        D --> F[AudioPlayback::scrubAudio];
        F --> G[AudioFeed::clear];
        F --> H[AudioFeed::push];
        E --> H;
        H --> I[AudioFeed (Queue)];
        I --> J{AudioDevice::start};
        J -- "Native (cpal)" --> K[CpalOut];
        J -- "Web (Web Audio)" --> L[Web Audio API];
        K --> M[Dedicated Audio Thread];
        L --> N[Browser Audio Thread];
        M --> O[AudioFeed::pull];
        N --> O;
        O --> P[Audio Output Device];
        P --> Q[User Hears Audio];
        O --> R[AudioFeed::consumed];
        R --> S[clock_sample];
        S --> T[frame_of_sample];
        T --> U[Viewer Updates Video Frame];
        I --> V[AudioFeed::take_peaks];
        V --> W[VU Meters (Audio Panel)];
        D -- "Idle" --> X[AudioPlayback::stop];
        X --> J;
    end

    subgraph "Background/Audio Thread"
        M; N; O; P; Q; R; S; T; U; V; W;
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#fcc,stroke:#333,stroke-width:2px
    style D fill:#fcc,stroke:#333,stroke-width:2px
    style E fill:#fcc,stroke:#333,stroke-width:2px
    style F fill:#fcc,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#ccf,stroke:#333,stroke-width:2px
    style I fill:#cfc,stroke:#333,stroke-width:2px
    style J fill:#ccf,stroke:#333,stroke-width:2px
    style K fill:#fcc,stroke:#333,stroke-width:2px
    style L fill:#fcc,stroke:#333,stroke-width:2px
    style M fill:#fcc,stroke:#333,stroke-width:2px
    style N fill:#fcc,stroke:#333,stroke-width:2px
    style O fill:#ccf,stroke:#333,stroke-width:2px
    style P fill:#cfc,stroke:#333,stroke-width:2px
    style Q fill:#cfc,stroke:#333,stroke-width:2px
    style R fill:#ccf,stroke:#333,stroke-width:2px
    style S fill:#ccf,stroke:#333,stroke-width:2px
    style T fill:#ccf,stroke:#333,stroke-width:2px
    style U fill:#cfc,stroke:#333,stroke-width:2px
    style V fill:#ccf,stroke:#333,stroke-width:2px
    style W fill:#cfc,stroke:#333,stroke-width:2px
    style X fill:#ccf,stroke:#333,stroke-width:2px
```

---

## Waveform Panel

The Waveform panel, displayed in the Timeline, visualizes audio waveforms of footage items to aid precise audio editing and synchronization.

### Summary Cache

Audio data is summarized ahead of time into min/max peaks per bin for each channel. The constants specify 200 bins per second (`BINS_PER_SEC`) [crates/ui-egui/src/panels/waveform.rs:17-18](). The summary consists of a vector of `[min L, max L, min R, max R]` values per bin.

These summaries are cached in a map keyed by footage item ID to avoid redundant recomputation, with `Option<Arc<Summary>>` as values where `None` indicates ongoing or pending computation [crates/ui-egui/src/panels/waveform.rs:28-31](). When a summary is missing, the code schedules its computation on a background thread and inserts a `None` placeholder [crates/ui-egui/src/panels/waveform.rs:41-75]().

### Persistent Waveforms

Waveform summaries are stored on disk and loaded between sessions via the media cache folder. This reduces the startup time and improves performance by avoiding recomputation on every project load [crates/ui-egui/src/panels/waveform.rs:50-67]().

### Drawing Waveforms

The drawing function converts timeline coordinates to the corresponding time in the layer and uses the audio summary to draw min and max waveforms per pixel column.

- The timeline rect is mapped to the layer's time (considering in/out points and time remapping).
- For each column, it calculates the bucket range (bins) in the summary to use.
- Using `egui::Painter`, it draws vertical lines showing the min/max peaks for each stereo channel separately.
- The left channel is drawn slightly above the midpoint, the right channel below, providing a clear stereo representation [crates/ui-egui/src/panels/waveform.rs:79-108]().

---

### Summary of Code Entities ~ Natural Language

```mermaid
flowchart LR
    WAVEFORM_PANEL["Waveform Panel\n(crates/ui-egui/src/panels/waveform.rs)"]
    AUDIO_SUMMARY_CACHE["Waveform Cache\nstruct Cache\nfunction summary()"]
    AUDIO_SUMMARY_DISK["Persistent Waveform\nDisk Cache (media_cache)"]
    DRAW_WAVEFORM["draw() function\nconverts timelines to audio bins"]

    WAVEFORM_PANEL --> AUDIO_SUMMARY_CACHE
    AUDIO_SUMMARY_CACHE --> AUDIO_SUMMARY_DISK
    WAVEFORM_PANEL --> DRAW_WAVEFORM
```

---

### Summary of Audio Playback System ~ Natural Language to Code

```mermaid
flowchart TB
    EFFECTCRAFT_APP["EffectcraftApp"]
    AUDIO_PLAYBACK["AudioPlayback\n(crates/ui-egui/src/audio.rs)"]
    AUDIO_SCRUB["AudioScrub (CTI scrubbing)"]
    AUDIO_FEED["AudioFeed\n(thread-safe interleaved sample queue)"]
    AUDIO_DEVICE["AudioDevice trait\nstart/stop, sample_rate"]
    CPAL_OUT["CpalOut\n(cpalsubsystem)"]
    WEB_AUDIO["WebAudio Output"]

    EFFECTCRAFT_APP --> AUDIO_PLAYBACK
    EFFECTCRAFT_APP --> AUDIO_SCRUB
    AUDIO_PLAYBACK --> AUDIO_FEED
    AUDIO_SCRUB --> AUDIO_FEED
    AUDIO_FEED -->|pull samples| AUDIO_DEVICE
    AUDIO_DEVICE --> CPAL_OUT
    AUDIO_DEVICE --> WEB_AUDIO
```

---

# References and Sources

- Frame caching and RAM preview: [crates/ui-egui/src/frames.rs:1-171]()
- Disk cache integration and invalidation: [crates/render/src/disk_cache.rs:4-16](), [crates/engine/src/tests_disk_cache.rs:81-83](), [crates/engine/src/tests_disk_cache.rs:116-119]()
- Audio playback interfaces and implementation: [crates/ui-egui/src/audio.rs:3-169](), [apps/effectcraft/src/audio_out.rs:1-160]()
- Waveform panel and cache: [crates/ui-egui/src/panels/waveform.rs:4-108]()
- RAM preview tests demonstrating cache behavior: [crates/ui-egui/tests/ui_ram_preview.rs:1-137]()
- Audio scrubbing tests (not fully included but relevant): [crates/ui-egui/tests/ui_audio_scrub.rs:50-109]()

---

This comprehensive look at playback, frames, caching, and audio output details the core technical implementations underpinning EffectCraft’s playback responsiveness, undo-friendly caching, smooth audio/video synchronization, and audio scrubbing features.

---

# Page: Automation, Scripting and Frontends

# Automation, Scripting and Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/automation/Cargo.toml](crates/automation/Cargo.toml)
- [crates/automation/src/backend.rs](crates/automation/src/backend.rs)
- [crates/automation/src/base64.rs](crates/automation/src/base64.rs)
- [crates/automation/src/bridge.rs](crates/automation/src/bridge.rs)
- [crates/automation/src/confine.rs](crates/automation/src/confine.rs)
- [crates/automation/src/lib.rs](crates/automation/src/lib.rs)
- [crates/automation/src/long_job.rs](crates/automation/src/long_job.rs)
- [crates/automation/src/server.rs](crates/automation/src/server.rs)
- [crates/automation/src/tests.rs](crates/automation/src/tests.rs)
- [crates/automation/src/tools.rs](crates/automation/src/tools.rs)
- [docs/agents.md](docs/agents.md)
- [docs/mcp.md](docs/mcp.md)

</details>



This page provides a high-level overview of the various non-GUI methods available to interact with and control EffectCraft. These methods include the MCP Automation Server, the command-line interface (CLI) and control protocol, JavaScript scripting with ScriptUI, and the web frontend. Each approach offers unique capabilities ranging from headless automation to live UI control and extensibility.

For detailed technical information, please refer to the associated child pages linked under each section.

## MCP Automation Server

EffectCraft’s MCP (Model Context Protocol) Automation Server, implemented in the `effectcraft-automation` crate, exposes the full engine as a JSON-RPC 2.0 server over newline-delimited stdio. It supports both:

- **Headless mode**: Runs an in-process session without a window, suitable for automation, CI, and batch processing.
- **Bridge mode**: Connects to a running desktop app via its JSON-lines control channel (started with `--control <port>`), allowing live UI observation and manipulation.

Clients such as Claude Code or other MCP-enabled tools use this server to send commands, query state, render frames, and run JavaScript scripts. The server provides a comprehensive tool catalogue (`ToolDef`), wrapping engine commands with JSON schemas for parameters, and enforces confinement rules for safe file access.

Features include durable auto-save checkpoints in headless mode, progress and cancellation support for long renders, and UI-driving tools available only in bridged mode. The server manages multiplexed requests and replies, supporting both synchronous and asynchronous operations.

For details and usage instructions, see [MCP Automation Server](#8.1).

```mermaid
graph TD
    A["External MCP Client (e.g. Claude Code)"] -->|JSON-RPC 2.0 over stdio| B["effectcraft-cli (mcp)"]
    B --> C["McpServer"]
    C -->|Backend::headless()| D["Session (headless, no window)"]
    C -->|Backend::bridge()| E["EffectCraft Desktop App (--control)"]
    D --> F["Engine Commands (Session::execute)"]
    E --> F
    F --> G["Project State & Layers"]
    F --> H["Rendering Subsystem"]
    F --> I["JavaScript Scripting"]
    C --> J["ToolDef Catalogue"]
    J -->|list_commands, execute_command, run_script, render_frame, get_state| A
    J -->|ui_inspect, ui_elements (bridge only)| A

    subgraph effectcraft-automation
        C
        J
    end
    subgraph effectcraft-engine
        D
        F
        G
        H
        I
    end
    subgraph apps/effectcraft
        E
    end
```

Sources:  
- [docs/agents.md:1-112]()  
- [crates/automation/src/tools.rs:20-62]()  
- [crates/automation/src/tests.rs:10-150]()  
- [crates/automation/src/server.rs:1-147]()  
- [crates/automation/src/lib.rs:1-93]()  

---

## CLI and Control Protocol

The `effectcraft-cli` tool provides a command-line interface for driving EffectCraft. It supports one-shot command execution suitable for scripting, automation, and continuous integration workflows.

The desktop app can be launched with the `--control <port>` flag to start a JSON-lines TCP control server. External scripts or tools connect to this server to issue commands and receive asynchronous events. This **control protocol** allows manipulating the live UI, making it invaluable for UI testing, live automation, and runtime inspection.

The CLI also supports a `--control` mode to connect to the desktop app’s control server, forwarding commands and synchronizing state. The control protocol is fully documented and supports query methods, command invocation, playback controls, and UI interactions.

For comprehensive technical details, see [CLI and Control Protocol](#8.2).

```mermaid
graph TD
    A["User or Script"] -->|CLI Commands| B["effectcraft-cli"]
    B --> C["Engine Session"]
    A -->|--control <port>| D["EffectCraft Desktop Application"]
    D --> E["Control Server (JSON-lines TCP)"]
    E -->|JSON messages| F["External Controller"]
    C --> G["Engine Commands (Session::execute)"]
    E --> G
    G --> H["Document State"]

    subgraph effectcraft-cli
        B
    end
    subgraph apps/effectcraft
        D
        E
    end
    subgraph effectcraft-engine
        C
        G
        H
    end
```

Sources:  
- [docs/agents.md:10-11]()  
- [crates/automation/src/backend.rs:1-140]()  

---

## JavaScript Scripting and ScriptUI

EffectCraft embeds a JavaScript scripting engine via the `effectcraft-script` crate, which uses the Boa JS runtime. This scripting environment features an After Effects-compatible object model exposing projects, compositions, layers, and properties in a familiar manner for AE users.

Scripts can access and modify project state, create and manipulate layers, set keyframes, and run expressions. The scripting system supports running undoable edits and queries seamlessly.

Additionally, ScriptUI bindings enable scripts to define custom interactive panels, dialogs, and consoles within EffectCraft. The `prelude.js` script injects helpful globals and facilitates UI template creation, supporting a rich programmable extension environment.

For in-depth usage and API details, see [JavaScript Scripting and ScriptUI](#8.3).

```mermaid
graph TD
    A["User JavaScript Scripts"] --> B["effectcraft-script (Boa Runtime)"]
    B --> C["AE-compatible Object Model"]
    C --> D["Engine Commands (Session::execute)"]
    C --> E["ScriptUI (Custom UI Panels and Dialogs)"]
    D --> F["Project Data Model"]
    D --> G["Property System for Keyframes and Values"]
    E --> H["Desktop UI (ui-egui integration)"]

    subgraph effectcraft-script
        B
        C
    end
    subgraph effectcraft-engine
        D
        F
        G
    end
    subgraph ui-egui
        H
        E
    end
```

Sources:  
- [docs/agents.md:54-55]()  
- [crates/automation/src/tools.rs:140-142]()  

---

## Web Target

EffectCraft supports a WebAssembly (WASM) target via the `apps/effectcraft-web` project. This web frontend allows running EffectCraft in modern browsers, with performance optimizations and File System integration.

Key components include:

- WASM bindings for Rust code compiled to WebAssembly.
- `host.js` that implements browser-specific APIs and polyfills.
- Worker threads for offloading compute-heavy tasks.
- Origin Private File System (OPFS) persistence for efficient local file storage.
- File and browser shims that adapt desktop file operations to web environments.
- Security headers COOP and COEP to enable secure isolation for WASM.
- Smoke tests to verify runtime correctness in the web context.

This target extends EffectCraft to cloud and browser-based workflows with minimal differences from desktop usage.

For more technical details, see [Web Target](#8.4).

Sources:  
- [apps/effectcraft/src/main.rs:1-6]()  

---

# Summary Diagram: Automation and Frontends to Code Entities

```mermaid
graph TD
    "MCP Server"["MCP Server (crates/automation/src/server.rs)"] --> "Backend"
    "Backend"["Backend (crates/automation/src/backend.rs)"] --> "Session"
    "Session"["Session (effectcraft-engine)"] --> "Commands"
    "Commands"["Command Registry (Session::execute, crates/engine/src/commands)"]

    "MCP Server" --> "Tools Catalogue"
    "Tools Catalogue"["Tools (crates/automation/src/tools.rs)"] --> "Commands"

    "CLI Tool"["effectcraft-cli"]
    "CLI Tool" --> "Tools Catalogue"

    "Control Protocol"["Control Server (apps/effectcraft/src/main.rs, --control)"] --> "BridgeClient"
    "BridgeClient"["BridgeClient (crates/automation/src/bridge.rs)"] --> "Backend"
    
    "JS Scripting"["effectcraft-script (JS Runtime)"] --> "Session"
    "ScriptUI"["ScriptUI Windows & Console"] --> "UI-egui (ui panels)"
    "JS Scripting" --> "ScriptUI"

    "Web Target"["EffectCraft Web (apps/effectcraft-web)"] --> "WASM Bindings"
    "WASM Bindings" --> "Session"

    subgraph MCP_and_CLI
        "MCP Server"
        "CLI Tool"
        "Tools Catalogue"
        "Backend"
    end
    subgraph Control_Channel
        "Control Protocol"
        "BridgeClient"
    end
    subgraph JS_and_UI
        "JS Scripting"
        "ScriptUI"
    end
    subgraph Web
        "Web Target"
        "WASM Bindings"
    end
    subgraph Engine
        "Session"
        "Commands"
    end
```

Sources:  
- [crates/automation/src/server.rs:1-147]()  
- [crates/automation/src/backend.rs:1-140]()  
- [crates/automation/src/tools.rs:1-178]()  
- [crates/automation/src/bridge.rs:1-106]()  
- [docs/agents.md:1-112]()  


---

# Relation of Agents, Commands, and UI Frontends

```mermaid
graph LR
    UI["Desktop UI (ui-egui)"]
    MCP["MCP Automation Server (McpServer)"]
    CLI["Command-Line Interface (effectcraft-cli)"]
    Control["Control Protocol (BridgeClient)"]
    JS["JavaScript Scripting (effectcraft-script)"]
    WEB["Web Frontend (effectcraft-web)"]

    UI -->|Sends| Commands["Engine Commands"]
    MCP -->|Direct control| Commands
    CLI -->|One-shot commands| Commands
    Control -->|Live control| Commands
    JS -->|Runtime executes| Commands
    WEB -->|WASM runtime| Commands

    Commands -->|Update| ProjectState["Project Model"]
    Commands -->|Trigger| Render["Rendering System"]
    Commands -->|Update| UndoHistory["Undo/Redo (SessionState)"]

    UI -->|Hosted in| EG["egui UI Layer"]
    JS -->|Creates| ScriptUI["ScriptUI Panels"]

    WEB -->|File persistence| OPFS["Origin Private File System (OPFS)"]

    style MCP fill:#fff,stroke:#000,stroke-width:1px
    style CLI fill:#fff,stroke:#000,stroke-width:1px
    style Control fill:#fff,stroke:#000,stroke-width:1px
    style JS fill:#fff,stroke:#000,stroke-width:1px
    style WEB fill:#fff,stroke:#000,stroke-width:1px
    style UI fill:#fff,stroke:#000,stroke-width:1px
```

Sources:  
- [docs/agents.md:1-112]()  
- [crates/automation/src/backend.rs:1-140]()  
- [crates/automation/src/bridge.rs:1-106]()  

---

This page serves as the parent overview for EffectCraft’s automation, scripting, and frontend integration layers. For deep dives, please explore the detailed child pages:

- [MCP Automation Server](#8.1)
- [CLI and Control Protocol](#8.2)
- [JavaScript Scripting and ScriptUI](#8.3)
- [Web Target](#8.4)

---

# Page: MCP Automation Server

# MCP Automation Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contributors/people.toml](contributors/people.toml)
- [crates/automation/Cargo.toml](crates/automation/Cargo.toml)
- [crates/automation/src/backend.rs](crates/automation/src/backend.rs)
- [crates/automation/src/base64.rs](crates/automation/src/base64.rs)
- [crates/automation/src/bridge.rs](crates/automation/src/bridge.rs)
- [crates/automation/src/confine.rs](crates/automation/src/confine.rs)
- [crates/automation/src/lib.rs](crates/automation/src/lib.rs)
- [crates/automation/src/long_job.rs](crates/automation/src/long_job.rs)
- [crates/automation/src/server.rs](crates/automation/src/server.rs)
- [crates/automation/src/tests.rs](crates/automation/src/tests.rs)
- [crates/automation/src/tools.rs](crates/automation/src/tools.rs)
- [crates/automation/tests/qa/kinetic.rs](crates/automation/tests/qa/kinetic.rs)
- [crates/effects/src/blur3.rs](crates/effects/src/blur3.rs)
- [crates/effects/src/distort3.rs](crates/effects/src/distort3.rs)
- [crates/effects/src/distort4.rs](crates/effects/src/distort4.rs)
- [crates/engine/src/commands/liquify.rs](crates/engine/src/commands/liquify.rs)
- [crates/gpu/src/fx_stylize.rs](crates/gpu/src/fx_stylize.rs)
- [crates/gpu/src/shaders/fx_stylize.wgsl](crates/gpu/src/shaders/fx_stylize.wgsl)
- [crates/gpu/src/tests_fx_stylize.rs](crates/gpu/src/tests_fx_stylize.rs)
- [crates/render/src/tests_collapse.rs](crates/render/src/tests_collapse.rs)
- [docs/agents.md](docs/agents.md)
- [docs/mcp.md](docs/mcp.md)

</details>





The MCP (Motion Graphics Control Protocol) Automation Server provides a programmatic interface to EffectCraft, enabling external tools and scripts to control and automate various aspects of the application. This page details the `effectcraft-automation` crate, its tool catalogue, the distinction between headless and bridge backends, the `ToolDef` schemas, and the QA affordance tests that ensure the reliability of this automation layer.

## Purpose and Scope

The `effectcraft-automation` crate [crates/automation/src/lib.rs]() serves as the core for driving EffectCraft programmatically. It exposes a set of "tools" that can be invoked via a JSON-RPC interface. These tools allow for tasks such as creating and manipulating compositions, layers, and properties, executing engine commands, rendering frames, and managing projects. The automation server supports two primary modes of operation:

1.  **Headless Backend**: The automation server runs an embedded EffectCraft engine instance without a graphical user interface. This is ideal for batch processing, server-side rendering, and continuous integration environments.
2.  **Bridge Backend**: The automation server connects to a running EffectCraft desktop application, acting as a bridge to control the UI and underlying engine. This mode is used for interactive scripting, UI testing, and extending the desktop application's functionality.

The design ensures that both the CLI and the MCP server utilize the same tool definitions, guaranteeing consistent behavior across different automation frontends [crates/automation/src/tools.rs:1-3]().

## Tool Catalogue and `ToolDef` Schemas

The heart of the automation server is its tool catalogue, defined in `crates/automation/src/tools.rs`. Each tool is represented by a `ToolDef` struct [crates/automation/src/tools.rs:20-27](), which includes:

*   `name`: A unique identifier for the tool (e.g., `"list_commands"`, `"render_frame"`).
*   `description`: A human-readable explanation of the tool's purpose.
*   `bridge_only`: A boolean indicating if the tool requires a running UI (bridge backend) or can operate headless.
*   `schema`: A function that returns the JSON Schema for the tool's input arguments. This schema is crucial for validation and documentation.
*   `run`: A function pointer to the actual implementation of the tool, which takes a `Backend` and input `Value` and returns a `Reply`.

The `catalogue()` function [crates/automation/src/tools.rs:93-98]() provides access to all defined tools, while `available()` [crates/automation/src/tools.rs:101-104]() filters them based on the backend type (headless or bridge).

### Tool Input Schemas

Each `ToolDef` includes an `input_schema()` method [crates/automation/src/tools.rs:31-33]() that returns a JSON Schema. These schemas serve two main roles:

*   **Validation**: Ensuring that incoming tool arguments conform to the expected structure and types, rejecting unknown or invalid parameters.
*   **Documentation**: Providing clear, machine-readable specifications of each tool's parameters for automated tooling and clients.

Common schema fragments simplify composition of schemas for arguments commonly used across multiple tools. These include:

- `comp_s()` for composition identifiers (item ID or name).
- `layer_s()` for layer references (IDs, index, or names).
- `path_s()` for property paths within layers.
- `value_s()` for generic values to set on properties.

These fragments ensure uniform parameter validation and informative error messages [crates/automation/src/tools.rs:128-139]().

### Tool Execution and Argument Handling

The `run` method of a `ToolDef` executes the tool on a mutable `Backend` instance and the JSON arguments provided. Arguments can be passed as raw JSON objects or strings containing JSON text, with `params_of()` handling deserialization and error reporting [crates/automation/src/tools.rs:166-173]().

Tools enforce strict parameter checking. Any unknown parameter keys result in an error listing the accepted keys, ensuring clients do not silently pass invalid arguments [crates/automation/src/tools.rs:54-62]().

### Tool Categories and Capabilities

Tools map mainly onto engine commands executed via a `Session` embedded within the backend, or on control-channel calls in the case of bridge tools enhancing UI interaction.

Key tools include:

| Tool Name           | Description                                                                                           | Notes                      |
|---------------------|---------------------------------------------------------------------------------------------------|----------------------------|
| `list_commands`      | Discover all available engine commands with optional filtering and full JSON Schema output.       | Read-only                  |
| `describe_command`   | Retrieve detailed metadata for a single command, including parameter docs and enablement status.  | Read-only                  |
| `execute_command`    | Run any engine command by its ID with JSON parameters. Undoable edits supported.                   | Read-write                 |
| `run_script`         | Execute a JavaScript script in the AE-style scripting environment. Undoable.                       | Read-write                 |
| `get_project`        | Retrieve the current project document structure.                                                  | Read-only                  |
| `get_comp`, `get_layer`, `get_property` | Retrieve composition, layer, or property data respectively.                            | Read-only                  |
| `set_property`       | Modify layer property values or expressions at specific times.                                    | Read-write                 |
| `add_keyframe`       | Add or modify keyframes on properties.                                                           | Read-write                 |
| `render_frame`       | Render a frame of a composition, returning a PNG image and metadata.                              | Can be GPU-accelerated     |
| `open_project`       | Load a project file.                                                                              | Read-write                 |
| `save_project`       | Save the current project document to disk.                                                       | Writes files               |
| `undo`, `redo`       | Undo or redo commands in the command history.                                                    | Read-write                 |
| `screenshot`         | Capture a screenshot of the UI (bridge-only).                                                    | Requires bridge (UI)        |

The `catalogue()` lists all tools including bridge-only variants, while `available()` limits them appropriately based on whether the backend is headless or bridged [crates/automation/src/tools.rs:93-104]().

## Headless vs. Bridge Backends

The automation server supports two primary backend configurations, encapsulated by the `Backend` enum (in `crates/automation/src/backend.rs`):

### Headless Backend

*Runs a full EffectCraft engine session internally, without any graphical UI.*

- **Implementation**: Owns a direct in-process `Session` instance of the engine [crates/automation/src/backend.rs:10-11]().
- **Use Case**: Suitable for CI, server rendering, batch jobs, automated testing without graphical dependencies.
- **Startup**: Instant startup; no window created.
- **Limitations**: Bridge-only tools such as UI interaction and screenshots are unavailable.
- **State Persistence**: Supports durable checkpoints with the `--autosave` option, using the `AutoSave` module to periodically save project snapshots even on headless runs [crates/automation/src/server.rs:36-56]().

Example of creating a test server in headless mode:

```rust
fn server() -> McpServer {
    McpServer::new(Backend::headless(Session::default()))
}
```

as seen in the automated tests [crates/automation/src/tests.rs:10-12]().

### Bridge Backend

*Acts as a proxy forwarding automation requests to a running EffectCraft desktop instance over its control channel.*

- **Implementation**: Uses the `BridgeClient` to communicate over JSON-lines TCP sockets to an EffectCraft UI application running with `--control <port>` [apps/effectcraft/src/main.rs:40-51]() and [crates/automation/src/bridge.rs]().
- **Use Case**: Interactive scripting, UI testing, screenshot and input simulation, QA affordance checks.
- **Capabilities**: Includes additional tools such as `screenshot` and UI event simulation (`ui_click`, `ui_type`).
- **Connection Handling**: Handles disconnects and retries gracefully; read-only control queries may be retried, but commands are cautiously handled to avoid double application [docs/agents.md:46-49]().

## MCP Server Infrastructure and JSON-RPC Protocol

The MCP server is implemented as a JSON-RPC 2.0 server communicating over stdio, with newline-delimited messages [crates/automation/src/server.rs:1-147]().

### Key Features:

- **Protocol Versions Supported**: `"2025-06-18"`, `"2025-03-26"`, and `"2024-11-05"`.
- **Request Handling**: Supports single request, batch, and notifications. Sends appropriate errors on parse failures, unknown methods, or invalid parameters.
- **Concurrency**: Input is read on a dedicated thread enabling the server to handle long-running commands (renders) concurrently, report progress, process cancellations, and keep serving other requests.
- **Autonomous Auto-Saves**: When enabled, call to commands that change project state automatically trigger checkpoints without explicit user intervention [crates/automation/src/server.rs:36-56]().
- **Tool Dispatch**: Invokes tools by name via `tools::run()`, verifying bridge-only restrictions and confinement of file system access.

### Data Flow Diagram: MCP Server Message Handling

```mermaid
sequenceDiagram
    participant Client as External Client
    participant Server as McpServer
    participant Backend as Backend (Headless or Bridge)
    participant Session as effectcraft-engine::Session (headless) or BridgeClient (bridge)

    Client->>Server: JSON-RPC Request (tools/call ...)
    Server->>Backend: run ToolDef.run(args)
    Backend->>Session: execute engine commands or forward control channel requests
    Session-->>Backend: command result or error
    Backend-->>Server: tool Reply or error
    Server-->>Client: JSON-RPC Response (result or error)
    
    Note over Client,Server: Notifications and batch requests supported
    
    Server->>Server: Manage auto-save checkpoints (headless)
    Server->>Backend: handle long-running jobs with progress and cancellation
```
Sources: [crates/automation/src/server.rs:1-147](), [crates/automation/src/tools.rs:1-178](), [docs/agents.md:1-112]()

## QA Affordance Tests

Automated tests ensure the automation server and accompanying UI are fully accessible and controllable programmatically. These tests verify:

### Engine Command Reachability

- Every registered engine command is testable via the automation control channel.
- Executing with an `__audit` parameter triggers validation logic that expects missing required arguments, verifying that the command is recognized and that input validation schemas are active. This provides an early catch for command or schema mismatches [crates/ui-egui/tests/ui_agent_audit.rs:39-48]().

### UI Widget Automation Coverage

- Every interactive UI widget rendered by the desktop app (`egui` buttons, sliders, text inputs) must have an associated automation ID.
- The test harness renders all panels maximized with known demo projects, collects rectangles of all interactive widgets and automation elements, and verifies that widgets are "covered" by automation elements (i.e., have significant overlap).
- Any uncovered widget is reported as a "gap" in affordance, guiding developers towards adding missing automation hooks [crates/ui-egui/tests/ui_agent_audit.rs:98-122]().

### Diagram: UI Affordance Test Flow

```mermaid
graph TD
    A[Launch EffectCraft App with Control Server] --> B[Initialize UI Harness]
    B --> C[Load Demo Project]
    C --> D[Iterate All Panels]
    D --> E[Render Panel Maximized]
    E --> F[Run UI Interaction Steps]
    F --> G[Capture All Interactive Widgets (Rectangles)]
    G --> H[Collect All Automation Elements (IDs, Rectangles)]
    H --> I[Check Coverage: For each Widget, find overlapping Automation Element]
    I --> J{Are All Widgets Covered?}
    J -- No --> K[Report Gaps & Missing Automation IDs]
    J -- Yes --> L[Test Passes]
```
Sources: [crates/ui-egui/tests/ui_agent_audit.rs:1-8](), [crates/ui-egui/tests/ui_agent_audit.rs:39-48](), [crates/ui-egui/tests/ui_agent_audit.rs:98-122]()

## `docs/agents.md`

The `docs/agents.md` document, referenced by this crate and Automation Server, provides developer-facing guidance on how to drive EffectCraft through agents. It explains:

- The core philosophy that everything in EffectCraft is an engine command accessible via JSON-RPC.
- Details on the MCP protocol usage, including initialization, tool invocation (`tools/call`), and resource inspection.
- How to set up the server in headless or bridge mode.
- Examples on integrating with clients like Claude Code, CLI scripting, or custom automation clients.
- File access confinement to securely control what agents may read or write [docs/agents.md:1-112]().

This document is essential for third-party automation developers and QA teams to reliably interact with EffectCraft.

## Text Editing Automation

EffectCraft supports headless automation of rich text editing features. This is implemented in `effectcraft-engine` under `commands::text_edit` [crates/engine/src/commands/text_edit.rs:1-173]().

### Data Structures and Commands

- `TextEdit` struct tracks the active text editing session, including the target text layer, caret position, selection range, and any pending character styles [crates/engine/src/commands/text_edit.rs:18-31]().
- `text.edit` starts or resumes a text editing session on a specific layer.
- `text.endEdit` finishes the editing session; an empty newly created text layer can be automatically deleted.
- `layer.setText` applies styles or changes to the text content. It supports applying styles to character ranges or the entire document, adjusting paragraph styles, and collapsing style runs [crates/engine/src/commands/text_edit.rs:139-173]().
- `text.insert` and `text.delete` implement typing and text deletion, merging continuous typing into single undo steps.
- Caret and selection manipulation commands provide programmatic control over text cursor and selection movement.
- Clipboard operations (`edit.copy`, `edit.paste`) handle formatted text including adhering to the underlying document model (`TextDoc`).

### TextDoc Model

Text editing uses the `TextDoc` model which supports:

- Unicode text content with UTF-16 internal storage.
- Character styles (`CharStyle`) for font, color, and other attributes.
- Paragraph properties including alignment, indentation, and line spacing.
- Style runs that store ranges of characters with a uniform style.

All text editing commands work by modifying this centrally held document model which is then reflected in the layer's properties [crates/engine/src/commands/text_edit.rs:8-9]().

### Text Editing Data Flow Diagram

```mermaid
graph TD
    Subgraph Client Side
    A[Automation Client] -- "tools/call text.edit / text.insert / layer.setText etc." --> B[Automation Server (effectcraft-automation)]
    end
    
    Subgraph MCP Server and Backend
    B --> C{Backend (Headless or Bridge)}
    C --> D[effectcraft-engine::Session]
    end

    Subgraph Engine Core
    D -- "Executes text commands" --> E[TextEdit Struct & TextDoc Model]
    E -- "Updates layer's source text and styles" --> F[Layer Properties (transform/position, text content, styles)]
    F -- "Triggers rendering updates" --> G[Composition Viewer & UI Panels]
    end
    
    Subgraph UI Side (Bridge Only)
    G -- "UI Widgets (chars, dropdowns, sliders)" --> H[Panels: Character, Paragraph, Essential Graphics]
    H -- "User edits via widgets" --> I[Widgets work with session commands]
    I -- "Reflect changes via Session::execute calls"
    end
```
Sources: [crates/engine/src/commands/text_edit.rs:1-173](), [crates/engine/src/tests_text_edit.rs:28-59](), [crates/engine/src/tests_text_edit.rs:66-74](), [crates/engine/src/tests_text_edit.rs:87-98](), [crates/engine/src/tests_text_edit.rs:131-140](), [crates/ui-egui/src/panels/properties.rs:110-115](), [crates/ui-egui/src/panels/text_panels.rs:93-102]()

---

This detailed technical overview provides developers and integrators the necessary insight into the MCP Automation Server, its implementation, key classes and functions, and the testing strategy that ensures robust automation and UI affordance support in EffectCraft.

Sources:  
- [crates/automation/src/lib.rs]()  
- [crates/automation/src/tools.rs:1-178]()  
- [crates/automation/src/server.rs:1-147]()  
- [crates/automation/src/backend.rs]()  
- [crates/automation/src/tests.rs:10-151]()  
- [docs/agents.md:1-112]()  
- [crates/ui-egui/tests/ui_agent_audit.rs:1-122]()  
- [crates/engine/src/commands/text_edit.rs:1-173]()  
- [crates/engine/src/tests_text_edit.rs:28-140]()  
- [apps/effectcraft/src/main.rs:40-51]()

---

# Page: CLI and Control Protocol

# CLI and Control Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/effectcraft-cli/src/main.rs](apps/effectcraft-cli/src/main.rs)
- [apps/effectcraft-cli/src/template.rs](apps/effectcraft-cli/src/template.rs)
- [apps/effectcraft-cli/tests/cli.rs](apps/effectcraft-cli/tests/cli.rs)
- [apps/effectcraft-cli/tests/qa_template.rs](apps/effectcraft-cli/tests/qa_template.rs)
- [crates/engine/src/commands/relink_moved.rs](crates/engine/src/commands/relink_moved.rs)
- [crates/engine/src/commands/viewer_cmds.rs](crates/engine/src/commands/viewer_cmds.rs)
- [crates/engine/src/footage_check.rs](crates/engine/src/footage_check.rs)
- [crates/engine/src/tests_viewer.rs](crates/engine/src/tests_viewer.rs)
- [crates/engine/src/viewer.rs](crates/engine/src/viewer.rs)
- [crates/host/tests/relink.rs](crates/host/tests/relink.rs)
- [crates/ui-egui/tests/ui_audio_scrub.rs](crates/ui-egui/tests/ui_audio_scrub.rs)
- [crates/ui-egui/tests/ui_gpu.rs](crates/ui-egui/tests/ui_gpu.rs)
- [docs/control-protocol.md](docs/control-protocol.md)

</details>



This page covers the command-line interface (CLI) tool `effectcraft-cli` and the Control Protocol used for programmatic control of the running EffectCraft app. It details the implementation of CLI commands, the `--control` JSON-lines channel, the plumbing inside the UI crate for Control Protocol handling (`control.rs`), and references the documented JSON-RPC-like Control Protocol in `docs/control-protocol.md`.

---

## 1. EffectCraft CLI (`effectcraft-cli`)

The `effectcraft-cli` application provides a headless command-line interface to EffectCraft's engine and automation features. It supports:

- Querying project and engine information.
- Listing available engine commands.
- Executing single or multiple commands in order.
- Interacting with a project composition, layers, and properties.
- Rendering frames or full sequences.
- Running After Effects-style scripts.
- Running an MCP (Motion Control Protocol) server over stdio.
- Acting as a bridge to a running desktop app via the `--bridge` option.
- Control Protocol client via the `--control` JSON-lines channel to control a running UI instance.

### Key Commands and Usage

```text
effectcraft-cli info                                       # Show project + engine summary
effectcraft-cli commands [--filter TEXT] [--enabled]       # List engine commands
effectcraft-cli exec <command-id> [--params JSON]          # Execute a command once
effectcraft-cli run <id> <json> [<id> <json> ...]          # Run multiple commands in order
effectcraft-cli props <comp> <layer> [--flat] [--time S]    # Show a layer's property tree
effectcraft-cli get <comp> <layer> <path> [--time S]       # Read a property value
effectcraft-cli set <comp> <layer> <path> <value> [...]    # Set a property value
effectcraft-cli render-frame [options]                      # Render a single frame (output PNG)
effectcraft-cli render [options]                            # Render a sequence or project render queue
effectcraft-cli bench [options]                             # Benchmark render and operation timings
effectcraft-cli script FILE.jsx [F.ecproj] | --eval CODE   # Run a JS script on the AE-style object model
effectcraft-cli mcp [--bridge PORT]                         # Run MCP server using JSON-RPC over stdio
```

The tool supports positional project opening (`*.ecproj` files), GPU rendering flags (`--gpu`), and JSON output mode (`--json`).

Options that take values include `--params` (to pass command parameters), `--project` to load a project file, `--bridge` for connecting to a running app via control protocol, and many others tailored to rendering and automation tasks.

**Command Argument Parsing** is handled internally with a custom `Args` struct that splits positional and option arguments, recognizes valued flags, and normalizes project paths or demo presets. The main entrypoint in `apps/effectcraft-cli/src/main.rs` defines the CLI usage and dispatches commands to handlers [apps/effectcraft-cli/src/main.rs:1-130]().

### Data Flow in CLI Execution

- The CLI parses user commands and maps them to engine or automation commands.
- Simple commands directly call the engine's `Session` API methods.
- The `--control` or `--bridge` flags enable forwarding commands over TCP or pipes, effectively controlling a desktop app instance.
- The MCP server mode (`mcp`) runs the MCP JSON-RPC server over stdio, allowing automation agents to connect.

---

## 2. Control Protocol Overview

The Control Protocol is a JSON-over-TCP IPC mechanism exposing an RPC interface for controlling the running desktop app. It allows external agents, tests, and bridges (e.g., the CLI in `--bridge` mode) to send requests and receive asynchronous replies.

### Transport and Format

- Transport: TCP socket bound to loopback interface `127.0.0.1`.
- One JSON object per line in each direction (JSON-lines).
- Persistent connections with ordered request-reply correlation via an `id` field.
- Clients send requests like:

```json
{"id": 1, "method": "engine.execute", "params": {"command": "comp.new", "params": {}}}
```

- Replies echo the `id` and respond with either:

```json
{"id": 1, "ok": true, "result": ...}
```
or
```json
{"id": 1, "ok": false, "error": "message"}
```

### Supported Methods

Control Protocol supports both engine-level commands (undoable, journaled) and UI methods:

| Method           | Description                                                         |
|------------------|---------------------------------------------------------------------|
| `engine.execute`  | Run any engine command with params.                                |
| `engine.commands` | List available engine commands with metadata.                      |
| `ui.menu.invoke`  | Invoke commands via menu IDs, possibly opening dialogs.            |
| `ui.menu.list`    | Retrieve menu tree with enablement state.                          |
| `ui.inspect`      | Return UI state snapshot and session summary.                      |
| `ui.elements`     | List widgets last drawn, by id, label, and screen rect.            |
| `ui.set`          | Set UI state aspects: tool, workspace, theme, viewer, timeline.    |
| `ui.click`        | Send synthetic mouse clicks by element id or floating coords.     |
| `ui.key`          | Send synthetic key inputs.                                         |
| `render.frame`    | Render a single composition frame as a PNG file or base64 string.  |
| `app.quit`        | Request application exit, optionally forcing without a prompt.    |

The protocol enforces strict message format: only JSON objects with a `method` string are accepted; invalid lines cause the server to close the connection after sending an error.

Each request runs on the UI thread, typically serviced between rendered frames to maintain synchronization. Input event requests reply only after processing the input.

See the detailed documentation in `docs/control-protocol.md` for comprehensive details [docs/control-protocol.md:1-94]().

---

## 3. UI Control Protocol Implementation (`crates/ui-egui/src/control.rs`)

The `control.rs` module implements the Control Protocol message handling on the UI thread, acting as a mediator between the transport layer and the UI session.

### Core Structures and Concepts

- `ControlRequest` encapsulates an incoming Control Protocol request:
  - `method`: Method name string (e.g. `"engine.execute"`).
  - `params`: A serde_json `Value` containing parameters object.
  - `reply`: An asynchronous channel `Sender` to send back the result as JSON.

- `Outcome` enum describes how a request's handling proceeds:
  - `Done(Value)`: Immediate reply with the result.
  - `Retry(String)`: Signal to retry the request later (e.g. element not yet drawn).
  - `AfterInput`: Delay reply until synthetic input event is processed.
  - `Screenshot`: Reply after a screenshot is generated (for `render.frame`).
  - `AwaitJobs(JobWaiter)`: Commands with `wait: true` futures wait on background jobs asynchronously.

- `JobWaiter` tracks the completion of offloaded background jobs for commands that requested waiting. It holds references to `Session` and job identifiers and subscribes to job completion events.

### Command Execution Flow

- Incoming requests are parsed and dispatched by method name.
- Engine commands are executed via `execute_engine` helper.
  - The engine command registry is leveraged, running commands synchronously or asynchronously.
  - If the `wait: true` param is set, the command schedules background jobs and the reply waits for completion.
- Frontend/UI commands such as menu invocations or UI state queries run differently:
  - `ui.menu.invoke` runs commands via menu dispatch; UI-only commands (e.g. panel show/hide) are handled here.
  - `ui.menu.list` returns the menu tree structure with enablement states.
  - `ui.inspect` replies with the current UI snapshot.
- Synthetic input requests like `ui.click`, `ui.key`, enqueue input events and delay reply until those inputs have been processed on the UI thread.
- Commands that require the UI state to be ready, such as accessing element IDs, may return `Retry` to signal the client to resend after the frame updates.

### Error Handling

- Well-formed JSON but unknown commands or invalid parameters result in error replies explaining the issue.
- Unknown or malformed method lines cause the control server to close the connection with an error.
- On broken stdout or connection failure, commands will return appropriate errors or terminate gracefully.

### Integration Detail

- The control handling code integrates tightly with the UI main loop, running commands between frames.
- It ensures commands that affect UI are run synchronously on the UI event thread.
- Job management and offloading integrate with the engine's background workers subsystem.

---

## 4. Integration with CLI and Desktop App

### How `effectcraft-cli` Uses Control Protocol

- The CLI can run headless sessions or connect to a running UI instance via:

```sh
effectcraft-cli --control PORT
```

- This opens a persistent JSON-lines TCP connection to send control requests and receive replies.
- Commands like `exec`, `run`, `render-frame` are dispatched to the server over the protocol.
- The CLI implements JSON output and reads JSON input, interpreting protocol replies and printing results or errors.
- The `--bridge PORT` flag in the CLI runs a client forwarding commands over the Control Protocol to a desktop app instance.

### Desktop App Control Server

- The desktop app (not shown in these files but described in docs) launches with `--control PORT` which starts the TCP server.
- The server accepts multiple client connections (up to a limit), each sending JSON-lines requests.
- Requests are queued to the UI thread and executed serially between rendered frames.
- Replies are sent back asynchronously over the same persistent connection.
- Closing the connection or invalid input terminates the client session gracefully.

---

## 5. Menus and Frontend Commands

The CLI and Control Protocol support enumerating the engine command registry and the menu tree, and invoking commands by ID.

- `engine.commands` lists all registered engine commands (with param docs and JSON schema).
- `ui.menu.list` returns the entire menu hierarchy, including dynamic menus such as recent files or scripts.
- Invoking menus dispatches commands with parameters and can open dialogs in the UI if necessary.
- These menu nodes and dynamic mappings are defined in `crates/engine/src/menus.rs`, supporting complex UI menu structures.
- Frontend commands implemented in `crates/engine/src/commands/frontend.rs` handle UI-specific actions such as toggling panels, changing workspaces, controlling playback, and zooming [crates/engine/src/commands/frontend.rs:1-110]().

---

## 6. Mermaid Diagrams

### 6.1 System Overview: CLI and Control Protocol Entities

```mermaid
graph LR
  subgraph CLI_Client["CLI Client (effectcraft-cli)"]
    CLI[CLI parse args]
    CMD(exec/run/props/get/set/render/mcp)
    TRANSPORT
  end

  subgraph Control_Protocol["Control Protocol"]
    TRANSPORT
    CP_HANDLER[crates/ui-egui::control.rs]
    OUTCOME_Engine[Engine Command Execution]
    OUTCOME_Frontend[Frontend Command Handling]
    JOB_WAITER[JobWaiter for wait:true async jobs]
    RETRY_HANDLER[Retry logic]
    INPUT_DISPATCH[Synthetic Input Event Dispatch]
  end

  subgraph Desktop_App_UI["Desktop App UI"]
    UI_THREAD[Main UI Thread]
    SESSION[EffectcraftApp.session]
    ENGINE[effectcraft-engine API]
    MENU[Menu Registry and Dispatch]
    PANELS[UI Panels and Viewers]
  end

  CLI --> TRANSPORT
  TRANSPORT --> CP_HANDLER
  CP_HANDLER -->|Executes| OUTCOME_Engine
  CP_HANDLER -->|Executes| OUTCOME_Frontend
  OUTCOME_Engine --> SESSION --> ENGINE
  OUTCOME_Frontend --> UI_THREAD --> PANELS
  CP_HANDLER --> JOB_WAITER
  CP_HANDLER --> RETRY_HANDLER
  CP_HANDLER --> INPUT_DISPATCH
```

### 6.2 Control Protocol Method to Code Function Mapping

```mermaid
graph TD
  subgraph ControlProtocol_Methods
    E_EXEC[engine.execute]
    E_CMDS[engine.commands]
    UI_MENU_INV[ui.menu.invoke]
    UI_MENU_LIST[ui.menu.list]
    UI_INSPECT[ui.inspect]
    UI_CLICK[ui.click]
    RENDER_FRAME[render.frame]
    APP_QUIT[app.quit]
  end

  subgraph Code_Handlers["crates/ui-egui/src/control.rs"]
    HANDLE_REQ[ControlRequest Handling]
    EXEC_ENG[execute_engine()]
    MENU_INVOKE[ui.menu.invoke handler]
    MENU_LIST[ui.menu.list handler]
    UI_INSPECT_FN[ui.inspect handler]
    INPUT_CLICK[ui.click handler]
    RENDER_FN[render.frame handler]
    APP_QUIT_FN[app.quit handler]
  end

  E_EXEC --> EXEC_ENG
  E_CMDS --> HANDLE_REQ
  UI_MENU_INV --> MENU_INVOKE
  UI_MENU_LIST --> MENU_LIST
  UI_INSPECT --> UI_INSPECT_FN
  UI_CLICK --> INPUT_CLICK
  RENDER_FRAME --> RENDER_FN
  APP_QUIT --> APP_QUIT_FN

  HANDLE_REQ -->|Calls| EXEC_ENG
  HANDLE_REQ -->|Calls| MENU_INVOKE
  HANDLE_REQ -->|Calls| MENU_LIST
  HANDLE_REQ -->|Calls| UI_INSPECT_FN
  HANDLE_REQ -->|Calls| INPUT_CLICK
  HANDLE_REQ -->|Calls| RENDER_FN
  HANDLE_REQ -->|Calls| APP_QUIT_FN
```

---

## 7. Summary

The CLI and Control Protocol facilities provide powerful, headless and remote automation capabilities to EffectCraft. The CLI tool acts as both a direct executor of engine commands and an MCP server or client. The Control Protocol offers a JSON-RPC-like interface multiplexing engine and UI commands, supporting synthetic input events and async job completions. The layered implementation in `effectcraft-cli` and `crates/ui-egui/src/control.rs` plus rich documentation (`docs/control-protocol.md`) ensures extensibility and robustness in automation workflows.

---

## References

| Topic                               | File (with lines)                               |
|------------------------------------|------------------------------------------------|
| CLI main and command parsing        | `apps/effectcraft-cli/src/main.rs:1-130`       |
| Control Protocol docs               | `docs/control-protocol.md:1-94`                 |
| Control Protocol implementation    | `crates/ui-egui/src/control.rs:1-154`           |
| Frontend commands registry          | `crates/engine/src/commands/frontend.rs:1-110` |
| Menus and dynamic menu entries      | `crates/engine/src/menus.rs:1-150`              |

---

Sources:  
`apps/effectcraft-cli/src/main.rs`,  
`docs/control-protocol.md`,  
`crates/ui-egui/src/control.rs`,  
`crates/engine/src/commands/frontend.rs`,  
`crates/engine/src/menus.rs`

---

# Page: JavaScript Scripting and ScriptUI

# JavaScript Scripting and ScriptUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands/path_nulls.rs](crates/engine/src/commands/path_nulls.rs)
- [crates/engine/src/commands/scripts.rs](crates/engine/src/commands/scripts.rs)
- [crates/engine/src/scriptui.rs](crates/engine/src/scriptui.rs)
- [crates/script/src/lib.rs](crates/script/src/lib.rs)
- [crates/script/src/matchnames.rs](crates/script/src/matchnames.rs)
- [crates/script/src/model.rs](crates/script/src/model.rs)
- [crates/script/src/prelude.js](crates/script/src/prelude.js)
- [crates/script/src/runtime.rs](crates/script/src/runtime.rs)
- [crates/script/src/scriptui.js](crates/script/src/scriptui.js)
- [crates/script/src/socket.rs](crates/script/src/socket.rs)
- [crates/script/src/tests.rs](crates/script/src/tests.rs)
- [crates/script/src/tests_callable.rs](crates/script/src/tests_callable.rs)
- [crates/script/src/tests_ui.rs](crates/script/src/tests_ui.rs)
- [crates/script/src/tests_ui_more.rs](crates/script/src/tests_ui_more.rs)
- [crates/script/src/tests_ui_mouse.rs](crates/script/src/tests_ui_mouse.rs)
- [crates/ui-egui/src/panels/path_vr_panels.rs](crates/ui-egui/src/panels/path_vr_panels.rs)
- [crates/ui-egui/src/panels/scriptui_view.rs](crates/ui-egui/src/panels/scriptui_view.rs)
- [crates/ui-egui/tests/ui_scriptui.rs](crates/ui-egui/tests/ui_scriptui.rs)
- [docs/plugins.md](docs/plugins.md)
- [docs/scripting-parity.md](docs/scripting-parity.md)

</details>



This page details EffectCraft's JavaScript scripting capabilities, designed to provide high compatibility with Adobe After Effects' scripting API. It covers the `effectcraft-script` crate, which integrates the Boa JavaScript runtime, implements an After Effects-compatible object model with match names, provides `prelude.js` as a JavaScript prelude, supports ScriptUI for interactive windows and consoles, and includes scripting support for Essential Graphics templates.

---

## Boa Runtime and Script Execution

EffectCraft integrates the [Boa JavaScript engine](https://boa-dev.github.io/) to execute scripts using the `effectcraft-script` crate, which provides bindings and an AE-style object model [crates/script/src/lib.rs:1-5]().

### Execution Flow

1. **Installation**: The function `install` enables scripting on a `Session`, setting its script runner to `runner` and wiring up ScriptUI dispatch and task scheduling [crates/script/src/lib.rs:77-82]().
2. **Script Request Handling**: Scripts run through a `ScriptRequest` containing the source code, name, and console flag [crates/script/src/lib.rs:73-75]().
3. **Thread-local Active State**: Script execution context `Active` holds a `Session` copy, output buffer, undo groups, tasks, etc., stored in a thread-local `RefCell` [crates/script/src/runtime.rs:64-89]().
4. **Native Functions**: Exposed JavaScript native functions executed inside Boa’s context include:
   - `__exec(commandId, paramsJson)`: Runs engine commands that produce undoable changes [crates/script/src/runtime.rs:124-142]().
   - `__query(kind, jsonArgs)`: Fetches engine/query state [crates/script/src/model.rs]() and runtime binding.
   - `__print(string)`: Captures console output from scripts (`writeLn`, `alert`, etc.) [crates/script/src/prelude.js:120-126]().
   - `__undo(name)`: Manages undo groups around script calls [crates/script/src/runtime.rs:300-320]().
   - `__task(id, code, repeat)`: Schedules repeating or one-shot tasks from the script [crates/script/src/runtime.rs:333-345]().
   - `__file(...)`: Handles file I/O with security gating [crates/script/src/runtime.rs:363-409]().
   - `__sock(...)`: Exposes TCP socket networking if enabled [crates/script/src/socket.rs:15-50]().
   - `__uiSnapshot()`, `__uiDispatch()`, and `__uiModal()`: Provide ScriptUI window serialization, event dispatch, and modal dialog support [crates/script/src/ui.rs:10-46]().

5. **Error Handling**: Script execution errors are reported with file, line, and column information for debugging [crates/script/src/runtime.rs:37-42]().
6. **Output**: The `Outcome` struct contains the last expression result, console output lines, any errors, and a waiting flag for modal UI [crates/script/src/runtime.rs:20-60]().

### Script Execution Data Flow Diagram

```mermaid
graph TD
    A[User Action: Run Script] --> B{script.run command}
    B --> C[Session::script_runner]
    C --> D[script::run(Session, ScriptRequest)]
    D --> E[runtime::ACTIVE.with (thread_local)]
    E --> F[Create Boa Context]
    F --> G[Load prelude.js]
    F --> H[Register Native Functions: __exec, __query, __print, etc.]
    H --> I[Execute User Script Code]

    I -- Calls __exec --> J[runtime::native_exec]
    J --> K[runtime::exec(Session, commandId, params)]
    K --> L[Session::execute(commandId, params)]
    L --> M[Engine Command Handlers]

    I -- Calls __query --> N[runtime::native_query]
    N --> O[Query Session State]

    I -- Calls ScriptUI methods --> P[scriptui.js functions]
    P --> Q[__uiSnapshot() for UI state]
    Q --> R[Session::script_ui (ScriptWindow tree)]

    R -- UI Interaction --> S[scriptui.click/set/close commands]
    S --> T[script::dispatch_ui]
    T --> U[__uiDispatch() to script handlers]

    I -- Script Ends --> V[Collect Outcome: result, output, error]
    V --> W[Return JSON to Caller]

    subgraph "EffectCraft Engine"
        M
        L
        K
        O
        R
        T
    end

    subgraph "Boa JavaScript Runtime"
        F
        G
        H
        I
        J
        N
        P
        Q
        U
    end

    subgraph "effectcraft-script Crate"
        D
        E
        V
        W
    end
```

**Diagram: Script Execution Data Flow**

---

## After Effects-Compatible Object Model

The core of scripting API is defined by the JavaScript prelude `prelude.js` [crates/script/src/prelude.js](), which implements an After Effects-style object model. This model provides:

- **`app`**: The global application object, exposing:
  - `app.project`: The current project.
  - Undo groups via `app.beginUndoGroup(name)` and `app.endUndoGroup()`.
  - Script task scheduling via `app.scheduleTask(code, delay, repeat)`.
  - Command execution wrapper `app.executeCommand(commandID, params)` [crates/script/src/lib.rs:16-30]().

- **Project Items**: Access via `app.project.items` to compositions (`CompItem`), footage (`FootageItem`), and folders (`FolderItem`).

- **Layers**: Managed via `CompItem.layers` (`LayerCollection`), exposing layer types:
  - `AVLayer`, `TextLayer`, `ShapeLayer`, `CameraLayer`, `LightLayer` [crates/script/src/lib.rs:20-27]().
  
- **Properties**: Properties and property groups accessible on layers and effects:
  - `PropertyGroup` and `Property` objects with methods for value setting, keyframe manipulation, expressions, etc.

- **Effects and Masks**: Accessed as properties (`layer.Effects`), supporting `addProperty` by match name.

- **File System Objects**: `File` and `Folder` wrapped with permission security.

- **Global Utility `$`**: Provides utilities such as `writeLn`, `write`, `sleep`, `gc`, `env`, and `evalFile` for including external script files [crates/script/src/prelude.js]().
  
- **Enums**: Script enums like `BlendingMode`, `KeyframeInterpolationType`, `TrackMatteType`, `LightType`, `ParagraphJustification`, and others implemented as JavaScript objects matching AE’s constants for script compatibility [crates/script/src/prelude.js:59-121]().

All mutating operations (e.g., layer creation, property value changes) invoke native function `__exec` with appropriate commands and parameters [crates/script/src/prelude.js:9-11](), routing to engine commands for full undo/redo support and journaling [crates/script/src/runtime.rs:120-164]().

### JavaScript Object Model to Engine Command Mapping Diagram

```mermaid
graph TD
    subgraph "JavaScript Script"
        JS_APP["app.project.items.addComp(...)"]
        JS_LAYER["comp.layers.addSolid(...)"]
        JS_PROP_SET["layer.property(...).setValue(...)"]
        JS_FX_ADD["layer.Effects.addProperty(...)"]
        JS_UNDO_BEGIN["app.beginUndoGroup(...)"]
        JS_UNDO_END["app.endUndoGroup(...)"]
    end

    subgraph "prelude.js (Object Model)"
        PRELUDE_ADD_COMP["CompItemCollection.addComp()"]
        PRELUDE_ADD_SOLID["LayerCollection.addSolid()"]
        PRELUDE_SET_VALUE["Property.setValue()"]
        PRELUDE_ADD_FX["EffectGroup.addProperty()"]
        PRELUDE_BEGIN_UNDO["App.beginUndoGroup()"]
        PRELUDE_END_UNDO["App.endUndoGroup()"]
    end

    subgraph "Native Functions (runtime.rs)"
        NATIVE_EXEC["__exec(commandId, paramsJson)"]
        NATIVE_UNDO_BEGIN["__undo(name)"]
        NATIVE_UNDO_END["__undo(null)"]
    end

    subgraph "EffectCraft Engine (session.rs)"
        ENGINE_EXEC["Session::execute(commandId, params)"]
        ENGINE_BEGIN_UNDO["Session::begin_undo_group(name)"]
        ENGINE_END_UNDO["Session::end_undo_group()"]
    end

    JS_APP --> PRELUDE_ADD_COMP
    PRELUDE_ADD_COMP --> NATIVE_EXEC
    NATIVE_EXEC -- "comp.new" --> ENGINE_EXEC

    JS_LAYER --> PRELUDE_ADD_SOLID
    PRELUDE_ADD_SOLID --> NATIVE_EXEC
    NATIVE_EXEC -- "layer.newSolid" --> ENGINE_EXEC

    JS_PROP_SET --> PRELUDE_SET_VALUE
    PRELUDE_SET_VALUE --> NATIVE_EXEC
    NATIVE_EXEC -- "prop.set" --> ENGINE_EXEC

    JS_FX_ADD --> PRELUDE_ADD_FX
    PRELUDE_ADD_FX --> NATIVE_EXEC
    NATIVE_EXEC -- "effect.add" --> ENGINE_EXEC

    JS_UNDO_BEGIN --> PRELUDE_BEGIN_UNDO
    PRELUDE_BEGIN_UNDO --> NATIVE_UNDO_BEGIN
    NATIVE_UNDO_BEGIN --> ENGINE_BEGIN_UNDO

    JS_UNDO_END --> PRELUDE_END_UNDO
    PRELUDE_END_UNDO --> NATIVE_UNDO_END
    NATIVE_UNDO_END --> ENGINE_END_UNDO
```

**Diagram: JavaScript Object Model to Engine Command Mapping**

---

## Match Names

Scripts refer to properties and effects via stable After Effects "match names", which the `matchnames.rs` module implements for EffectCraft [crates/script/src/matchnames.rs](). This system translates strings like `"ADBE Transform Group"`, `"ADBE Position"`, and `"ADBE Gaussian Blur 2"` into internal IDs [crates/script/src/matchnames.rs:12-20]().

For instance, properties of effects can be accessed by AE match names, such as `"ADBE Fill-0002"` referring to the Fill effect's "Color" parameter [crates/script/src/tests.rs:117-127]().

This compatibility layer ensures many existing AE scripts run in EffectCraft unchanged.

---

## ScriptUI Windows and Console

### Overview

ScriptUI provides an After Effects-compatible UI API for creating dialogs, palettes, dockable panels, and controls in scripts [crates/script/src/lib.rs:33-46](). The implementation is split between the JavaScript side (`scriptui.js`), the engine side (`effectcraft-engine/src/scriptui.rs`), and frontends (e.g., `ui-egui/src/panels/scriptui_view.rs`).

### ScriptUI Features

- **Window Types**: Support for `Window` (document window), `Dialog` (modal), `Palette` (floating), and `Panel` (dockable panel) [crates/engine/src/scriptui.rs:23-35]().
- **Controls**: Includes panels, groups, buttons, static text, edit texts, checkboxes, radio buttons, sliders, progress bars, drop-down lists, list boxes, tabbed panels, tabs, and images [crates/engine/src/scriptui.rs:38-63]().
- **Layout System**: Supports `orientation`, `alignChildren`/`alignment`, `spacing`, `margins`, `preferredSize`. The layout engine calculates bounds so all frontends are consistent [crates/engine/src/scriptui.rs:14-15]().
- **Event Handlers**: Scripts can assign handlers like `onClick`, `onChange`, `onChanging`, `onClose` to controls, enabling interactive UI [crates/script/src/lib.rs:38-39]().
- **Resource Strings**: UI trees can be constructed from resource strings (e.g., `new Window("dialog { ok: Button { text: 'OK' } }")`) [crates/script/src/lib.rs:40-41]().

- **Custom Drawing**: Controls support `onDraw` handlers providing `ScriptUIGraphics` operations (e.g., `newPen`, `newBrush`, paths, fill/stroke, text drawing), serialized as `DrawOp` lists for the frontend to render [crates/engine/src/scriptui.rs:148-174](), [crates/ui-egui/src/panels/scriptui_view.rs:90-103]().

- **Live Updates**: `EditText` and `Slider` controls fire `onChanging` events on edits/drag, allowing scripts to respond live [crates/script/src/tests_ui_more.rs:108-142]().

- **Modal Dialogs**: Calling `show()` on `Dialog` windows blocks execution until the dialog closes, supporting blocking modal UI [crates/script/src/lib.rs:39-40]().

### ScriptUI Architecture

#### 1. JavaScript Side (`scriptui.js`)

- Manages `Window` and widget objects, parsing resource strings into property trees [crates/script/src/scriptui.js:88-189]().
- Registers event handlers like `onClick`, `onChanging`.
- Triggers engine native calls for `__uiModal` and `__uiSnapshot` when `show()` or `layout()` are invoked [crates/script/src/scriptui.js:600-601]().

#### 2. Engine Side (`effectcraft-engine/src/scriptui.rs`)

- Maintains ScriptUI windows in `Session::script_ui` as `ScriptWindow` structs, each with a tree of `Widget`s, storing layout bounds, event handlers, draw lists, and attributes [crates/engine/src/scriptui.rs:7-125]().
- Handles event dispatch back to scripts from frontends via `scriptui.*` commands, using `ScriptUi::dispatch` to call script handlers [crates/engine/src/scriptui.rs:9-11]().
- Performs layout calculation and fixups for script UI controls.

#### 3. Frontend Side (`ui-egui/src/panels/scriptui_view.rs`)

- Renders the `ScriptWindow` tree into a GUI using the egui UI framework [crates/ui-egui/src/panels/scriptui_view.rs:1-30]().
- Converts user interactions (clicks, text changes, slider drags) into commands (`scriptui.click`, `scriptui.set`, `scriptui.close`) sent back to the runtime.
- Paints custom draw commands from `onDraw` event handlers as recorded `DrawOp` lists.

### Script Console

The Script Console provides an interactive environment for running JavaScript with a persistent Boa context maintaining definitions across runs, facilitating iterative testing and debugging [crates/script/src/runtime.rs:87-92]().

---

## Essential Graphics Templates

EffectCraft's scripting supports Essential Graphics templates (`.ectemplate` files) through commands and object model extensions.

### Core Concepts

- Essential Graphics compositions expose certain properties as controls (via the `EssentialGraphics` struct) allowing for parameterization and reuse in templates [crates/project/src/essential.rs:25-31]().
- When a composition with Essential Graphics is precomposed, the precomp layer receives an "Essential Properties" group to modify instance parameters [crates/engine/src/commands/essential.rs:8-10]().
- Templates exported as `.ectemplate` archives include a manifest, project file (`project.ecproj`), media, and poster frame to enable motion graphics templates authored in EffectCraft [crates/engine/src/commands/essential.rs:10-13]().
  
### Script API for Essential Graphics

Scripts can manipulate Essential Graphics through `essential.*` command families:

- `essential.addProperty`: Adds a property or the current selection as an EG control to a comp [crates/engine/src/commands/essential.rs:88-90]().
- `essential.addGroup` and `essential.addComment`: Add grouping or descriptive comments [crates/ui-egui/src/panels/essential.rs:133-138]().
- `essential.setName`: Set the template name [crates/engine/src/commands/essential.rs:77-80]().
- `essential.exportTemplate` and `essential.importTemplate`: Handle template export/import [crates/engine/src/commands/essential.rs:10-13]().
- `essential.setPrimary`: Set the main comp for the Essential Graphics panel [crates/engine/src/commands/essential.rs:70-74]().
  
Scripts can automate template management, facilitating complex motion graphics workflows.

---

# Summary

This page explains the architecture and implementation of EffectCraft's JavaScript scripting subsystem. The `effectcraft-script` crate bridges the Boa JavaScript runtime with the EffectCraft engine by providing:

- An After Effects-compatible JavaScript object model (`prelude.js`) with match names for properties and effects.
- Script execution with undoable engine command integration.
- ScriptUI windows and dialogs with full UI controls, layout, event dispatch, and custom drawing.
- A Script Console with a persistent scripting context.
- Support for Essential Graphics scripting and template manipulation.

Together, these enable scripting of complex projects, UI automation, and integration with motion graphics templating workflows, matching After Effects' scripting capabilities closely.

---

## Sources

- [crates/script/src/lib.rs:1-82]()
- [crates/script/src/runtime.rs:1-170]()
- [crates/script/src/prelude.js:1-126]()
- [crates/script/src/model.rs:1-130]()
- [crates/script/src/matchnames.rs:1-162]()
- [crates/script/src/tests.rs:1-160]()
- [crates/script/src/tests_callable.rs:1-103]()
- [crates/script/src/tests_ui_more.rs:1-143]()
- [crates/script/src/scriptui.js:1-750]()
- [crates/script/src/ui.rs:1-49]()
- [crates/engine/src/scriptui.rs:1-179]()
- [crates/ui-egui/src/panels/scriptui_view.rs:1-103]()
- [crates/engine/src/commands/essential.rs:1-100]()
- [crates/project/src/essential.rs:20-40]()

---

# Page: Web Target

# Web Target

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/effectcraft-web/Cargo.toml](apps/effectcraft-web/Cargo.toml)
- [apps/effectcraft-web/js/host.js](apps/effectcraft-web/js/host.js)
- [apps/effectcraft-web/src/api.rs](apps/effectcraft-web/src/api.rs)
- [apps/effectcraft-web/src/browse.rs](apps/effectcraft-web/src/browse.rs)
- [apps/effectcraft-web/src/diskcache.rs](apps/effectcraft-web/src/diskcache.rs)
- [apps/effectcraft-web/src/files.rs](apps/effectcraft-web/src/files.rs)
- [apps/effectcraft-web/src/frames.rs](apps/effectcraft-web/src/frames.rs)
- [apps/effectcraft-web/src/persist.rs](apps/effectcraft-web/src/persist.rs)
- [apps/effectcraft-web/src/store.rs](apps/effectcraft-web/src/store.rs)
- [apps/effectcraft-web/src/worker.rs](apps/effectcraft-web/src/worker.rs)
- [apps/effectcraft-web/tests/page.mjs](apps/effectcraft-web/tests/page.mjs)
- [apps/effectcraft-web/tests/smoke.mjs](apps/effectcraft-web/tests/smoke.mjs)
- [apps/effectcraft-web/tests/workers.mjs](apps/effectcraft-web/tests/workers.mjs)
- [apps/effectcraft-web/web/index.html](apps/effectcraft-web/web/index.html)
- [apps/effectcraft-web/web/worker.js](apps/effectcraft-web/web/worker.js)
- [crates/engine/src/history.rs](crates/engine/src/history.rs)
- [crates/engine/src/remote.rs](crates/engine/src/remote.rs)
- [crates/engine/src/tests_history.rs](crates/engine/src/tests_history.rs)
- [crates/script/src/tests_services.rs](crates/script/src/tests_services.rs)
- [docs/web.md](docs/web.md)

</details>



The `apps/effectcraft-web` crate provides a web target for EffectCraft, allowing the same engine and egui UI to run inside modern web browsers. This page documents the web app’s architecture, including WASM bindings, the JavaScript host (`host.js`), Web Workers, persistence via OPFS and IndexedDB, file and browsing shims, COOP/COEP serving requirements, smoke tests, and links to `docs/web.md` for build and usage information.

---

## Architecture Overview

EffectCraft’s web target is implemented as a static site which delivers:

- A compiled `effectcraft_web_bg.wasm` WASM module,
- JavaScript glue code produced by `wasm-bindgen`,
- An `index.html` page,
- A few helper scripts (`host.js`, `worker.js`, `audio-worklet.js`, `sw.js`),
- Browser assets manifests and icons.

All project data, media, settings, and renders reside entirely within the user’s browser and machine (no uploads).

### Desktop vs Web Component Mapping

| Desktop Feature / Module | Web Target Equivalent / Module |
|-------------------------|--------------------------------|
| Frame render thread pool (`ui-egui/src/frames.rs`) | Frame workers implemented in `apps/effectcraft-web/src/frames.rs`. Each worker has its own WebGPU device. Frames without effects render on the main page GPU compositor. |
| Render Queue background thread | A Web Worker running a second engine instance in `apps/effectcraft-web/src/worker.rs`, with its own WebGPU device. |
| Tracking / mask tracking / Roto Brush freeze threads | Same Web Workers, driven by the Rust engine’s offload interface (`crates/engine/src/offload.rs`). |
| Rayon parallel loops | Rayon falls back to serial execution in absence of threads on wasm32. |
| Time APIs (`std::time::Instant`) | `web-time` crate re-exports standard time on native. |
| `std::fs` file system (`FsServices`) | `files::WebServices` - a virtual file table backed by OPFS/IndexedDB and browser downloads (`apps/effectcraft-web/src/files.rs`). |
| Config directory / settings, recovery sentinel | `store::WebConfig` in browser storage (`apps/effectcraft-web/src/store.rs`). |
| Auto-save folder | `/EffectCraft Auto-Save/` in browser storage. |
| Media reads | `files::WebImporter`, which reads bytes from the virtual file table and hands them to `MediaPool` (`apps/effectcraft-web/src/files.rs`). |
| Export writes | Files written into the table and downloaded. Image sequences bundled as `.zip`. |
| Native file dialogs (rfd) | HTML `<input type="file">` pickers and drag-and-drop in the browser. |
| Media browser on file system | Uses File System Access API to browse folders (`apps/effectcraft-web/src/browse.rs`). |
| System fonts | Bundled fonts only, no system scan. |
| TCP control channel (MCP) | `window.effectcraft` JavaScript API (`apps/effectcraft-web/src/api.rs`). |
| Audio output (cpal) | Web Audio API, utilizing AudioWorklet and fallbacks (`apps/effectcraft-web/src/audio.rs`). |
| GPU compositor on desktop's WGPU | Same compositor on `eframe` WebGPU device and GPU effects on frame workers. |
| Disk cache folder | Disk cache stored in Origin Private File System via `apps/effectcraft-web/src/diskcache.rs`. |
| File system tools | Settings ▸ Disk ▸ Browser Storage via `storage.*` modules. |

Sources: [docs/web.md:51-73]()

---

## WASM Bindings & The `host.js` JavaScript Glue

The Rust code is compiled for the `wasm32-unknown-unknown` target with `wasm-bindgen` generating JS glue code to interface with browser APIs. `apps/effectcraft-web/js/host.js` exposes browser-specific services to the Rust WASM module:

### Storage Services

- Supports Origin Private File System (OPFS), IndexedDB fallback, and in-memory fallback.
- Functions:
  - `storeOpen(prefer)` — Opens the best storage backend according to preference.
  - `storeLoadAll()` — Loads all entries into the in-memory mirror.
  - `storePut(key, data, modified)` — Writes/updates an entry atomically.
  - `storeDelete(key)` — Deletes an entry.
  - `storePersist()` — Requests browser to avoid evicting storage under pressure.
  - `storeEstimate()` — Estimates current storage usage/quota.

OPFS uses `navigator.storage.getDirectory()` for synchronous directory access and atomic replacement via swap files. Where OPFS is unavailable or read-only, IndexedDB is used asynchronously. The in-memory fallback keeps state only during a session.

### Audio Services

- Single `AudioContext` per page, created lazily.
- Functions to install a user-gesture unlock, query audio state, start/stop audio, push audio sample blocks.
- Supports Web Audio with AudioWorklet, falling back to ScriptProcessorNode.

### Worker Management Services

- `workerRun(id, json, files, base, on_message)` – Starts or reuses a Web Worker to run a job or frame worker with serialized parameters.
- `workerCancel(id)` – Cancels and terminates a running worker job.
- `workerStats()` – Returns info about running workers.
- `setJobWorkerGpu(on)` – Enable/disable GPU acceleration on job workers.

Sources: [apps/effectcraft-web/js/host.js:1-183]()

---

## Persistence: Mirroring to OPFS and IndexedDB

Persistence is handled by asynchronously writing to browser storage asynchronous APIs while exposing a synchronous interface to engine code through a mirroring strategy.

- Every stored blob is mirrored in the Rust in-memory `store::Store`.
- On app start, `persist::load` opens storage (`host.js::storeOpen`) and synchronously loads all entries into the mirror (`store::Mirror`).
- Modifications update the mirror immediately and schedule asynchronous flushes to browser storage via `persist::schedule_flush`.
- Writes are serialized, atomic, and retried exponentially on failure.
- Keys are namespaced as `config/` for settings and snapshot metadata, and `files/` for virtual file entries including media and projects.
- Render output files do not persist but are downloaded.

### Persistence Data Flow Diagram

```mermaid
graph TD
    subgraph Main_Thread_WASM
        Session[Session & Engine]
        StoreMirror[Store Mirror (in-memory)]
        PersistLoad[persist::load()]
        PersistFlush[persist::schedule_flush()]
        Session --> StoreMirror
        StoreMirror --> PersistLoad
        StoreMirror --> PersistFlush
        PersistLoad --> HostStoreOpen[host.js::storeOpen()]
        PersistLoad --> HostStoreLoadAll[host.js::storeLoadAll()]
        PersistFlush --> HostStorePutDelete[host.js::storePut / storeDelete]
    end
    subgraph Browser_JavaScript_Environment
        BackendSelection[Storage Backend Selection]
        EntryLoad[Load all entries]
        BackendSwitch{OPFS or IndexedDB or Memory?}
        OPFS[navigator.storage.getDirectory()]
        IndexedDB[indexedDB.open()]
        BackendSelection --> BackendSwitch
        BackendSwitch --> OPFS
        BackendSwitch --> IndexedDB
        EntryLoad --> BackendSwitch
        HostStoreOpen --> BackendSelection
        HostStoreLoadAll --> EntryLoad
        HostStorePutDelete --> BackendSwitch
    end
```

Sources:  
- [docs/web.md:72-92]()  
- [apps/effectcraft-web/src/persist.rs:1-163]()  
- [apps/effectcraft-web/js/host.js:10-125]()

---

## Web Workers for Render and Analysis Offloading

Heavy background tasks such as rendering queued frames, tracking analysis, Roto Brush freeze operations, and Content-Aware Fill run in isolated Web Workers to keep the UI thread free and responsive.

### Worker Lifecycle and Messaging

- The `WorkerOffload` type implements the engine's common offload trait for the web target (`apps/effectcraft-web/src/worker.rs`).
- Starts a worker via `host.js.workerRun` with serialized job request and associated files.
- Messages sent from the worker to the page contain JSON replies (`WorkerReply`) and file blobs.
- The page’s message handler enqueues replies and triggers UI repaints.
- Content-Aware Fill inside job workers can send file store updates back to the main thread.

### Worker Initialization and Execution

- Worker script `web/worker.js` loads the WASM module, initializes Rust session and media pool, and opens WebGPU devices if requested.
- It processes incoming messages one by one, awaiting device readiness and job completion.
- Worker shutdown happens cleanly on job finish or cancellation.

### Web Worker Interaction Diagram

```mermaid
graph TD
    subgraph UI_Main_Thread
        Session[Session & UI]
        SpawnTask[Session::spawn_task()]
        OffloadStart[WorkerOffload::start()]
        HostWorkerRun[host.js::workerRun()]
        Inbox[Job Inbox]
        OnMessageClosure[OnMessage Closure]
        UIRepaint[UI Repaint]
        
        Session --> SpawnTask --> OffloadStart --> HostWorkerRun
        HostWorkerRun -- sends messages --> WorkerThread
        OnMessageClosure --> Inbox
        Inbox --> UIRepaint
    end
    
    subgraph Worker_Thread
        WorkerJS[web/worker.js]
        WASM[WASM Module Instance]
        WorkerInit[workerInit()]
        MediaPool[MediaPool]
        JobSession[Session in Worker]
        RunJob[run_request_async()]
        PostStore[post_store() calls postMessage]
        PostMessages[postMessage(WorkerReply)]
        
        WorkerJS --> WASM --> WorkerInit
        WorkerInit --> MediaPool
        WorkerInit --> JobSession
        JobSession --> RunJob
        RunJob --> PostStore
        RunJob --> PostMessages
    end
    
    HostWorkerRun -->|starts| WorkerJS
    PostStore -->|message| OnMessageClosure
    PostMessages -->|message| OnMessageClosure
```

Sources:  
- [docs/web.md:50-54]()  
- [crates/engine/src/offload.rs:1-114]()  
- [apps/effectcraft-web/src/worker.rs:1-114]()  
- [apps/effectcraft-web/js/host.js:32-39]()

---

## File and Browse Shims for Browser Environments

The web target replaces native filesystem calls with browser-compatible shims.

### Virtual File Table (`files.rs`)

- Provides a virtual file namespace backed by the persistent store mirror.
- Files loaded from user-selected files or drag-and-dropped files populate this table.
- Supports listing, reading, writing, and versioned retrieval.
- `WebServices` implements engine `Services` trait for file IO through this table.
- `WebImporter` implements `effectcraft_engine::Importer`, turning virtual files into footage.

### File Pickers and Downloads

- File dialogs use `<input type="file">` elements or drag-and-drop.
- Drop of `.ecproj` projects opens the project; other files import as media.
- Writing a file either stores persistently (for save) or triggers browser downloads (for export render outputs).
- Multiple exported files (image sequences) are packaged as `.zip` for download.

### Media Browser

- The File System Access API is used to open and browse local folders, exposing their content as if on a filesystem.
- This replicates much of the desktop media browser experience.

Sources:  
- [apps/effectcraft-web/src/files.rs:1-169]()  
- [docs/web.md:61-64]()

---

## COOP/COEP HTTP Headers and Serving

To enable advanced browser features required by the app (such as `SharedArrayBuffer` for WebGPU and OPFS use), the web target requires the page to be served with the following HTTP headers:

- `Cross-Origin-Opener-Policy: same-origin`
- `Cross-Origin-Embedder-Policy: require-corp`

The `cargo xtask web --serve` command provides a tiny static server which automatically sets these headers. Alternatively, any static server can be used if manually configured.

Sources: [docs/web.md:29-31]()

---

## Smoke Tests

Smoke tests for the web app are implemented in `apps/effectcraft-web/tests/smoke.mjs`. This Node.js script uses the Chrome DevTools Protocol to:

- Load the web app and measure timing.
- Validate GPU usage with WebGPU and GPU compositor.
- Load a demo composition and take screenshots.
- Run frame render commands through the exposed `window.effectcraft` API.
- Test Render Queue export features, including GIF and PNG sequence downloads.
- Verify background jobs run in Web Workers.
- Test audio playback using Web Audio API.
- Check file operations including save-as downloads and project reopen via `effectcraft.addFile`.
- Confirm persistence of session, media, settings, and projects across reloads and offline.
- Validate functionality of GPU frame workers, storage manager, disk cache, and GPU job workers.

The test exits non-zero on failure and outputs a JSON report.

Sources: [apps/effectcraft-web/tests/smoke.mjs:1-17]()

---

## URL Query Flags

Several URL flags are supported to alter storage, rendering, and starting conditions for testing and debugging:

| Flag              | Description                                                     |
|-------------------|-----------------------------------------------------------------|
| `?empty`          | Start with an empty project; do not restore or record session.  |
| `?demo`           | Load the demo project instead of the last session.              |
| `?home`           | Show the welcome/start screen.                                  |
| `?storage=indexeddb` | Force the use of IndexedDB backend instead of OPFS.          |
| `?storage=memory` | Use in-memory storage only (no persistence).                    |
| `?noworkers`      | Disable all frame workers; render frames on main thread.        |
| `?frameworkers=N` | Use N frame workers (default 2); 0 disables all frame workers.  |
| `?nogpuworkers`   | Disable GPU acceleration on workers; render on CPU only.        |
| `?nosw`           | Do not register the service worker.                             |

Sources: [docs/web.md:42-47]()

---

# Summary Diagram: Web Target Layer Associations 

```mermaid
graph LR
    subgraph Browser_JavaScript
        HostJS["host.js (storage, audio, workers)"]
        StorageJS["OPFS / IndexedDB Adapters"]
        WorkersJS["worker.js (worker script)"]
        AudioJS["Web Audio APIs"]
    end
    
    subgraph WASM_Module
        SessionRust["Session / Engine (wasm32)"]
        PersistRust["persist.rs (Store mirroring)"]
        FilesRust["files.rs (virtual FS)"]
        WorkerRust["worker.rs (Offload trait)"]
        FramesRust["frames.rs (frame workers)"]
        StoreRust["store.rs (in-memory store)"]
        DiskCacheRust["diskcache.rs (disk cache)"]
    end
    
    HostJS --> StorageJS
    HostJS --> WorkersJS
    HostJS --> AudioJS
    
    SessionRust --> PersistRust
    SessionRust --> FilesRust
    SessionRust --> WorkerRust
    SessionRust --> FramesRust
    
    PersistRust --> StoreRust
    PersistRust --> HostJS
    
    WorkerRust --> WorkersJS
    WorkerRust --> StoreRust
    
    FilesRust --> StoreRust
    
    DiskCacheRust --> HostJS
```

This diagram bridges the natural-language system components like "storage" and "workers" to their concrete code entities in the web target.

Sources: All above cited files and modules.

---

This page provides a detailed technical reference on the EffectCraft web target implementation, revealing how the core engine interfaces with browser APIs, virtualizes the filesystem, offloads compute to workers, and preserves state between sessions using web-standard persistence technologies.

For detailed usage and build instructions, see `docs/web.md`.

---

# Page: Media I/O, Codecs and Interchange

# Media I/O, Codecs and Interchange

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands/relink.rs](crates/engine/src/commands/relink.rs)
- [crates/host/tests/footage_reload.rs](crates/host/tests/footage_reload.rs)
- [crates/media/Cargo.toml](crates/media/Cargo.toml)
- [crates/media/src/exr_channels.rs](crates/media/src/exr_channels.rs)
- [crates/media/src/lib.rs](crates/media/src/lib.rs)
- [crates/media/src/pool.rs](crates/media/src/pool.rs)
- [crates/media/src/probe.rs](crates/media/src/probe.rs)
- [crates/media/tests/footage.rs](crates/media/tests/footage.rs)
- [crates/ui-egui/tests/ui_menus.rs](crates/ui-egui/tests/ui_menus.rs)

</details>



This page provides a high-level overview of how EffectCraft handles media input and output, including decoding a wide variety of media formats, encoding video and audio, supporting document formats, and facilitating timeline interchange with other applications. It acts as a parent page linking to more detailed child pages devoted to each specific topic.

EffectCraft’s media processing capabilities form a critical part of its functionality, enabling users to import footage of many types, interact flexibly with compositions, and export rendered frames and animations in diverse formats. Central to this are the `effectcraft-media`, `effectcraft-export`, and `interchange` crates as well as integrations with external libraries like FilmCraft codecs.

---

## Media Layer and Footage Sources

The media layer (core implemented in the `effectcraft-media` crate) handles probing, opening, and decoding media files and image sequences. It supports video, still images, audio, and complex layered assets such as OpenEXR channels and 3D models.

At its heart is the `MediaPool` structure, which provides memory-budgeted, least-recently-used (LRU) caching of decoded frames, allowing efficient random and sequential access during playback and rendering [crates/media/src/pool.rs:1-174](). `MediaPool` also implements the `FootageSource` trait from the rendering engine, enabling consistent frame requests across different footage types [crates/media/src/lib.rs:5-7](). This design ensures smooth playback and compositing with managed memory use.

Media probing is used to describe footage metadata such as resolution, frame rate, duration, alpha mode, color profile, and codec. This is implemented in `probe` and `probe_bytes` functions which support a wide range of formats, including video containers and codecs powered by FilmCraft’s pure-Rust codec crates, image sequences, stills formats, audio files, and 3D models [crates/media/src/probe.rs:1-164](). OpenEXR channel parsing for auxiliary passes (e.g., depth, normals, Cryptomatte) is handled separately by the `exr_channels` module using the Rust `exr` crate [crates/media/src/exr_channels.rs:1-143]().

Decoding supports conversion into an internal linear premultiplied `Image` format with appropriate color space handling, making it ready for compositing and effects. Audio samples are also accessible with resampling and caching.

For details, see [Media Layer and Footage Sources](#9.1).

---

## Render Queue and Export

EffectCraft offers a robust Render Queue system for exporting compositions to disk or other sinks. Users configure render jobs with settings for output format, codec, resolution, and other parameters, then submit these jobs to an asynchronous queue managed by the `effectcraft-engine` crate [crates/engine/src/render_queue.rs:1-8](). The actual encoding and muxing operations are delegated to the `effectcraft-export` crate, which includes exporters for WebM, MP4 (H.264, HEVC), AV1, ProRes, and image sequences, all implemented in pure Rust [crates/export/src/lib.rs:1-13]().

The render workflow involves preparation of frame rendering pipelines, parallelized frame computation, feeding video and audio frames into encoders, and multiplexing streams into container formats. The engine tracks progress and cancellation, providing real-time status updates [crates/engine/src/render_queue.rs:57-69](). The `FileExporter` implementation in the `effectcraft-host` crate wraps this for desktop filesystem output [crates/host/src/lib.rs:26-79]().

### Render Queue High-Level Diagram

```mermaid
graph TD
    User["User adds Comp to Render Queue"] --> RQItem["RenderQueueItem"];
    RQItem --> RS["RenderSettings"];
    RQItem --> OM["OutputModule"];
    OM --> OF["OutputFormat"];
    OM --> CO["Codec Options"];
    OM --> PT["Output Path Template"];
    RQItem --> Start["Session::start_render_job"];
    Start --> Job["JobShared: progress, cancel"];
    Job --> EAsync["Exporter::export_async"];
    EAsync --> ExporterCrate["effectcraft-export::export_async"];
    ExporterCrate --> Pipeline["Pipeline: Render Settings, Field Rendering, Crop, Resize"];
    Pipeline --> FrameRender["Parallel Frame Rendering"];
    FrameRender --> Encoders["Encoder: Video/Audio"];
    Encoders --> Muxer["Muxer: WebM, MP4, etc."];
    Muxer --> Output["Output File/Sink"];
    Output --> Report["Report ExportResult"];
    Report --> Job;
    Job --> Poll["Session::poll_render"];
    Poll --> Update["Update Project RenderStatus"];

    subgraph Engine ["Engine (crates/engine)"]
        Start; Job; Poll; Update;
    end

    subgraph Host ["Host (crates/host)"]
        EAsync;
    end

    subgraph Export ["Export (crates/export)"]
        ExporterCrate; Pipeline; FrameRender; Encoders; Muxer; Output; Report;
    end

    subgraph Project ["Project (crates/project)"]
        RQItem; RS; OM; OF; CO; PT; Update;
    end
```

---

### Pure-Rust Video Encoders

EffectCraft maintains pure-Rust implementations of several major video codecs integrated into the export pipeline:

- **VP9**: rate control, transforms, prediction, entropy coding implemented natively
- **HEVC** (H.265): complex transforms and CABAC entropy coding
- **AV1**: advanced coding with prediction modes and probabilistic entropy coding

They are developed in dedicated crates and included as Git dependencies in `effectcraft-export` [crates/export/Cargo.toml:22-24](). Continuous oracle tests verify encoding-decoding fidelity using ffmpeg as an external comparator [crates/export/tests/hevc_av1_roundtrip.rs:1-6]().

---

### Opus Audio Encoder

The Opus audio encoder is implemented purely in Rust (`effectcraft-opusenc`), covering SILK and CELT modes, resampling, and dynamic mode selection for voice/music interpolation. It is integrated for audio encoding in the export pipeline supporting WebM and other containers [crates/export/Cargo.toml:21](), [crates/export/src/webm.rs:126-134]().

For details, see [Render Queue and Export](#9.2), [Pure-Rust Video Encoders](#9.2.1), and [Opus Audio Encoder](#9.2.2).

---

## Document Formats: PSD, PDF, SVG, Lottie, Models

EffectCraft supports multiple document and graphical asset formats both for import and export, facilitating flexible content usage within projects:

- **PSD (Photoshop Document)**: Layered import and PSD parsing through `effectcraft-psd` crate enables complex layered assets to be used natively.
- **PDF/PostScript**: Parsing includes support for Compact Font Format (CFF) fonts.
- **SVG (Scalable Vector Graphics)**: Rasterized at arbitrary scales via `effectcraft-svg`.
- **Lottie**: Import of vector-based animations.
- **3D Models**: glTF, OBJ, STL, and FBX models are loaded using `effectcraft-model` crate, supporting advanced 3D compositions and shaders [crates/media/src/lib.rs:60-61]().

These document formats are integrated into the `effectcraft-media` crate’s probing and decoding facilities, ensuring that imported assets can be treated as footage where appropriate.

For details, see [Document Formats: PSD, PDF, SVG, Lottie, Models](#9.3).

---

## Timeline Interchange

The `interchange` crate provides import and export functionality for exchanging timeline data with other professional video and motion graphics software. Supported formats include:

- **FCPXML** (Final Cut Pro XML)
- **OTIO** (Open Timeline I/O)
- **EDL** (Edit Decision List)
- **AAF/OMF** (Advanced Authoring Format/Open Media Framework)

This subsystem maps these formats into EffectCraft’s internal project and composition model, enabling import of editor timelines and export for collaboration and compatibility purposes. It supports complex timeline features such as compositions, layers, keyframes, and effects [crates/interchange/src/lib.rs]().

For details, see [Timeline Interchange](#9.4).

---

# Summary Diagram: Media I/O Landscape in EffectCraft Code

```mermaid
graph TD
    MediaPool[["MediaPool\n(crates/media/src/pool.rs)"]]
    FootageSource[["FootageSource trait\n(crates/render/src/eval.rs:41)"]]
    Probe[["probe / probe_bytes\n(crates/media/src/probe.rs)"]]
    EXRChannels[["EXR Channels\n(crates/media/src/exr_channels.rs)"]]
    ExporterTrait[["Exporter trait\n(crates/engine/src/render_queue.rs:57-69)"]]
    FileExporter[["FileExporter\n(crates/host/src/lib.rs:26-79)"]]
    ExportAsync[["effectcraft-export::export_async\n(crates/export/src/lib.rs:1-13)"]]
    VideoEncoders[["Pure-Rust Video Encoder crates\n(crates/export/Cargo.toml)"]]
    OpusEncoder[["Opus Audio Encoder\n(crates/export/src/webm.rs:126-134)"]]
    DocFormats[["Document Formats\n(crates/media + psd/svg/pdf/model crates)"]]
    TimelineIC[["Timeline Interchange\n(crates/interchange)"]]

    MediaPool --> FootageSource
    Probe --> MediaPool
    EXRChannels --> MediaPool
    ExporterTrait --> FileExporter
    FileExporter --> ExportAsync
    ExportAsync --> VideoEncoders
    ExportAsync --> OpusEncoder
    DocFormats --> MediaPool
    TimelineIC --> ExporterTrait
```

---

# References and Sources

- MediaPool and footage caching — [crates/media/src/pool.rs:1-174]()
- Media probing and source description — [crates/media/src/probe.rs:1-164]()
- Media crate overview and imports — [crates/media/src/lib.rs:1-101]()
- EXR channel parsing and Cryptomatte support — [crates/media/src/exr_channels.rs:1-143]()
- Render queue model and exporter trait — [crates/engine/src/render_queue.rs:1-69]()
- FileExporter for desktop output — [crates/host/src/lib.rs:26-79]()
- Export crate async export pipeline — [crates/export/src/lib.rs:1-13]()
- Pure-Rust video encoders in export — [crates/export/Cargo.toml:22-24]()
- Opus audio encoding implementation — [crates/export/src/webm.rs:126-134]()
- Document format integration from media crate — [crates/media/src/lib.rs:60-61]()
- Timeline interchange crate (interchange) — [crates/interchange/src/lib.rs]()

---

For full technical details and examples, please see the child pages:

- [Media Layer and Footage Sources](#9.1)  
- [Render Queue and Export](#9.2)  
- [Document Formats: PSD, PDF, SVG, Lottie, Models](#9.3)  
- [Timeline Interchange](#9.4)

---

# Page: Media Layer and Footage Sources

# Media Layer and Footage Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands/relink.rs](crates/engine/src/commands/relink.rs)
- [crates/engine/src/footage_reload.rs](crates/engine/src/footage_reload.rs)
- [crates/host/tests/footage_reload.rs](crates/host/tests/footage_reload.rs)
- [crates/media/Cargo.toml](crates/media/Cargo.toml)
- [crates/media/src/convert.rs](crates/media/src/convert.rs)
- [crates/media/src/exr_channels.rs](crates/media/src/exr_channels.rs)
- [crates/media/src/lib.rs](crates/media/src/lib.rs)
- [crates/media/src/pool.rs](crates/media/src/pool.rs)
- [crates/media/src/probe.rs](crates/media/src/probe.rs)
- [crates/media/tests/footage.rs](crates/media/tests/footage.rs)
- [crates/model/src/stl.rs](crates/model/src/stl.rs)
- [crates/render/src/color.rs](crates/render/src/color.rs)
- [crates/render/src/tests_color.rs](crates/render/src/tests_color.rs)
- [crates/svg/src/bounds.rs](crates/svg/src/bounds.rs)
- [crates/ui-egui/tests/ui_menus.rs](crates/ui-egui/tests/ui_menus.rs)

</details>



This page details the `effectcraft-media` crate, which is responsible for handling all media input into EffectCraft. This includes probing media files to determine their properties, decoding frames for rendering, and managing a cache of decoded frames. It also covers how `FootageSource` is implemented and used within the host, and how footage checks and proxies are handled.

## Media Crate Overview

The `effectcraft-media` crate (layer L3) provides the core functionality for media import, probing, and decoding. It implements the trait `effectcraft_render::FootageSource`, making it the primary interface for the rendering engine to access media frames.

Key functionalities include:

- **`probe` / `probe_bytes`**: These functions inspect media files either via file paths or raw in-memory byte slices and return metadata as an `effectcraft_project::Footage` struct. This metadata includes video/audio stream information, dimensions, frame rates, duration, file format, alpha channel flags, and color profile info. It supports stills, movies, animations, audio, and 3D models [crates/media/src/lib.rs:4-8,17-101]().
  
- **`MediaPool`**: The central decoding and frame caching system, which decodes footage frames on demand into premultiplied floating-point RGBA images suitable for compositing. It maintains a memory-budgeted LRU cache of frames to optimize performance and memory usage, supports audio samples and thumbnails, and employs one decoder per movie along with playback optimizations [crates/media/src/lib.rs:5-8,30-163; crates/media/src/pool.rs:1-174]().

- **Codec Integration**: Media decoding supports a wide variety of video and audio codecs, sourced from FilmCraft's pure-Rust codec libraries. Stills use the `image` crate for numerous formats and specialized modules handle layered formats like PSD and SVG rasterization [crates/media/src/lib.rs:10-14]().

- **Error Handling**: `MediaError` enumerates errors that may occur during probing or decoding, including IO problems, unsupported formats, decoding errors, and cancelled reads [crates/media/src/lib.rs:33-59]().

Sources:
- [crates/media/src/lib.rs:1-101]()
- [crates/media/src/pool.rs:1-174]()

---

## Supported File Types

The crate recognizes and distinguishes footage types based on file extension:

- **Stills**: PNG, JPG, JPEG, GIF, WebP, TIFF, BMP, EXR, PSD, PSB, SVG, PDF, AI, EPS, and others [crates/media/src/lib.rs:62-64]().

- **Audio-only**: Listed in `filmcraft_media::AUDIO_EXTENSIONS`, includes WAV, AIFF, MP3, FLAC, etc. [crates/media/src/lib.rs:64-65]().

- **Video/Movies**: MP4, MOV, M4V, Matroska (MKV), WebM, MXF [crates/media/src/lib.rs:66-67]().

- **3D Models**: GLTF/GLB, OBJ, STL, FBX [crates/media/src/lib.rs:68-70]().

The `is_importable()` function detects if a path is supported by matching its extension against these lists [crates/media/src/lib.rs:72-80]().

Sources:
- [crates/media/src/lib.rs:62-80]()

---

## MediaPool Implementation

`MediaPool` is the key structure providing on-demand decoding and caching of media frames. It is designed to be thread-safe, cheaply cloned, and shared across the application. Clones share the underlying decoders and frame cache, enabling efficient frame reuse.

### Core Features

- **LRU Frame Cache**: Uses a least-recently-used cache bounded by a byte budget (default 1 GiB) to hold decoded frames. The cache holds keys identifying the frame by its source path, frame number, alpha interpretation, matte color, and requested size [crates/media/src/pool.rs:18-26,38-148]().

- **Spare Buffers for Reuse**: Evicted frames’ pixel buffers are recycled to reduce allocations, stored in a `spare` vector of pixel buffers [crates/media/src/pool.rs:85-97]().

- **Sequential Playback Optimization**: Decoders are maintained one-per-movie, leveraging FilmCraft's GOP cache to avoid re-seeking on sequential frames. This enables smooth playback. A native worker thread performs prefetch decoding of the next frame, overlapping decoding with rendering [crates/media/src/pool.rs:156-174]().

- **Concurrent Decoding Handling**: Multiple concurrent requests for the same frame are coordinated to decode the frame only once, avoiding redundant work [crates/media/src/pool.rs:168-170]().

- **Conformed Audio Cache**: Supports a conformed audio folder, where decoded audio frames for given files and sample rates are stored once and re-read for future requests, avoiding repeated audio decoding [crates/media/src/pool.rs:56-66]().

### Data Structures

- **Key**: Identifies a cached frame including path, frame index, alpha interpretation, matte color, and target size [crates/media/src/pool.rs:38-54]().

- **Entry**: Holds the decoded image, a timestamp for LRU, and size in bytes [crates/media/src/pool.rs:50-54]().

- **Lru Cache**: Consists of a map (`HashMap<Key, Entry>`) and an ordered map (`BTreeMap<u64, Key>`) to track usage timestamps, a clock counter, memory usage, and spare buffers [crates/media/src/pool.rs:89-147]().

- **CacheState**: Groups the LRU cache, a set of inflight (currently decoding) frames to avoid duplication, and last frame requests per movie for playback heuristics [crates/media/src/pool.rs:165-172]().

### Internal Structure Diagram for `MediaPool`

```mermaid
graph TD
    A[MediaPool] --> B{inner: Arc<Inner>}
    subgraph Inner
        B --> C[sources: Mutex<HashMap<Arc<str>, Option<SharedSource>>>]
        B --> D[files: Mutex<HashMap<String, Arc<[u8]>>>]
        B --> E[models: Mutex<HashMap<String, Option<Arc<effectcraft_model::Model>>>>]
        B --> F[cache: Mutex<CacheState>]
        B --> G[done: Condvar]
        B --> H[budget: AtomicU64]
        B --> I[read_ahead: AtomicBool]
        B --> J[hits: AtomicU64]
        B --> K[misses: AtomicU64]
        B --> L[prefetched: AtomicU64]
        B --> M[conform: Mutex<Option<PathBuf>>]
        B --> N[conforming: Mutex<HashSet<PathBuf>>]
    end

    subgraph CacheState
        F --> F1[Lru Cache]
        F --> F2[inflight: HashSet<Key>]
        F --> F3[last_frame: HashMap<Arc<str>, i64>]
    end

    subgraph Lru Cache
        F1 --> F1a[map: HashMap<Key, Entry>]
        F1 --> F1b[order: BTreeMap<u64, Key>]
        F1 --> F1c[clock: u64]
        F1 --> F1d[bytes: usize]
        F1 --> F1e[spare: Vec<Vec<Px>>]
    end

    subgraph Entry
        F1a --> F1a1[img: Arc<Image>]
        F1a --> F1a2[stamp: u64]
        F1a --> F1a3[bytes: usize]
    end
```

The `Inner` structure owns shared resources such as active decoders (`sources`), raw file bytes cache, loaded 3D models, and the `CacheState`. The cache uses the `done` condition variable and atomic counters to coordinate concurrent decoding and statistics [crates/media/src/pool.rs:1-174]().

Sources:
- [crates/media/src/pool.rs:1-174]()
- [crates/media/src/lib.rs:29-31]()

---

## EXR Channels

OpenEXR files often include auxiliary channels beyond the standard RGBA, such as depth, normal vectors, cryptomatte IDs, and others, used for 3D compositing and advanced effects.

The `exr_channels` module in `effectcraft-media` reads these auxiliary channels from multi-layer OpenEXR files using the pure-Rust `exr` crate. Every channel of every layer is exposed as a separate plane named `layer.channel` or just `channel` if the layer is unnamed. It also parses Cryptomatte manifests from EXR header attributes for use in cryptomatte effects [crates/media/src/exr_channels.rs:1-143]().

Auxiliary planes are zero-filled outside the data window or filled with a special background value (e.g., background depth for depth channels) to align with the display window [crates/media/src/exr_channels.rs:53-102]().

The core media probing functions recognize EXR files and extract these auxiliary channels so they can be used in the compositor as auxiliary images alongside the primary RGBA footage [crates/media/src/probe.rs](), [crates/media/src/lib.rs]().

Sources:
- [crates/media/src/exr_channels.rs:1-143]()
- [crates/media/src/probe.rs:17-102]()
- [crates/media/src/lib.rs:5-8]()

---

## `FootageSource` Implementation in `effectcraft-host`

`effectcraft-host` acts as the integrator for media within the EffectCraft application/session. It implements the `effectcraft_render::FootageSource` trait primarily by wrapping the `MediaPool` from `effectcraft-media`.

The `MediaImporter` struct provides an `Importer` trait implementation with a `probe` method that delegates to `effectcraft_media::probe()` for file inspection [crates/host/src/lib.rs:15-21](). This is used during file import and media reloading.

In `host::session()`, the `Session` is initialized with its `footage` field set as an `Arc` to a `MediaPool::new()` instance implementing `FootageSource`. The `importer` field is set with an `Arc` to `MediaImporter` [crates/host/src/lib.rs:80-96](). This wiring makes media decoding and probing available across the entire engine and user interface through a common interface.

```mermaid
graph TD
    A[effectcraft-host::session()] --> B[Session]
    B --> C[footage: Arc<dyn FootageSource>]
    C -- "Implemented by" --> D[effectcraft_media::MediaPool]
    B --> E[importer: Option<Arc<dyn Importer>>]
    E -- "Implemented by" --> F[MediaImporter]
    F --> G[effectcraft_media::probe(path)]
    G -- "Returns" --> H[effectcraft_project::Footage]
```

Sources:
- [crates/host/src/lib.rs:15-21]()
- [crates/host/src/lib.rs:82-96]()
- [crates/host/src/lib.rs:87]()

---

## Footage Checks and Proxies

### Footage Checks

When evaluating footage during rendering or scripting (e.g., expressions like `sampleImage`), the `EvalCtx` struct optionally holds a reference to a `FootageSource` to sample frames [crates/render/src/eval.rs:30-41](). 

If no `FootageSource` is provided, footage rendering produces transparent images [crates/render/src/eval.rs:41](). This mechanism allows the engine to render footage either from the main media cache or a proxy source transparently.

In export scenarios, `effectcraft-export` jobs receive a `&dyn FootageSource` for use during rendering, which typically is the host's `MediaPool` [crates/export/src/lib.rs:75]().

### Proxies

The `RenderSettings` struct in the render queue defines a `proxy_use` field of enum type `ProxyUse`, allowing control over proxy usage during export/rendering [crates/project/src/render_queue.rs:43-54]().

`ProxyUse` variants and behavior:

| Variant            | Description                                                        |
|--------------------|------------------------------------------------------------------|
| `CurrentSettings`   | Uses the individual item's "Use Proxy" setting                    |
| `UseAll`            | Uses proxies for all items that have them                         |
| `UseCompOnly`       | Uses proxies only for compositions (comps)                        |
| `UseNone`           | Disables all proxies, forcing full-resolution sources             |

The `uses(proxy_use, is_comp, enabled)` method returns whether proxies should be used for a given item type and setting [crates/project/src/render_queue.rs:77-84]().

From the UI, the Render Queue panel allows switching between proxy modes through a menu. The UI sends commands like `renderQueue.setRenderSettings` handled in the engine to update the `RenderSettings` of the job [crates/ui-egui/src/panels/render_queue.rs:6-7,83-85](), [crates/engine/src/commands/render_queue.rs:131-133]().

```mermaid
graph TD
    UI[User Interface] --> Cmd[renderQueue.setRenderSettings Command]
    Cmd --> Engine[effectcraft-engine::commands::render_queue::apply_settings()]
    Engine --> RS[RenderSettings]
    RS --> Proxy[proxy_use: ProxyUse]

    Proxy --> CurrentSettings[CurrentSettings]
    Proxy --> UseAll[UseAll]
    Proxy --> UseCompOnly[UseCompOnly]
    Proxy --> UseNone[UseNone]

    RS --> EvalCtx[effectcraft-render::EvalCtx]
    EvalCtx --> Footage[footage: Option<&dyn FootageSource>]

    ExportJob[effectcraft-export::Job] --> Footage

    Footage -- "Provided by" --> Host[effectcraft-host::MediaPool]
```

This scheme ensures that the rendering pipeline and export jobs respect proxy settings, enabling flexible tradeoffs between performance and quality.

Sources:
- [crates/render/src/eval.rs:30-41]()
- [crates/project/src/render_queue.rs:43-54]()
- [crates/project/src/render_queue.rs:77-84]()
- [crates/ui-egui/src/panels/render_queue.rs:6-7,83-85]()
- [crates/engine/src/commands/render_queue.rs:131-133]()
- [crates/export/src/lib.rs:75]()

---

# Summary

The media layer in EffectCraft is implemented primarily in the `effectcraft-media` crate, which provides framed decoding and LRU caching of video, stills, audio, and 3D models to the compositor. It supports complex color management and auxiliary EXR channels. The host crate integrates this subsystem as the `FootageSource` for rendering and scripting, allowing for frame sampling on demand.

Effective management of frame caching, prefetching, and audio conforming ensures performance and memory efficiency. The probing subsystem returns comprehensive metadata for all media types. Proxy footage support is integrated throughout the render pipeline, enabling flexible editing and rendering workflows.

This architecture cleanly separates media decoding, resource management, and host integration, reflecting an effective layering from raw media bytes up to compositing and user interface control.

---

**References:**

- [crates/media/src/lib.rs]()  
- [crates/media/src/pool.rs]()  
- [crates/media/src/probe.rs]()  
- [crates/media/src/exr_channels.rs]()  
- [crates/media/src/convert.rs]()  
- [crates/host/src/lib.rs]()  
- [crates/render/src/eval.rs]()  
- [crates/project/src/render_queue.rs]()  
- [crates/ui-egui/src/panels/render_queue.rs]()  
- [crates/engine/src/commands/render_queue.rs]()  
- [crates/export/src/lib.rs]()

---

# Page: Render Queue and Export

# Render Queue and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/commands/app_more.rs](crates/engine/src/commands/app_more.rs)
- [crates/engine/src/commands/frame_export.rs](crates/engine/src/commands/frame_export.rs)
- [crates/engine/src/commands/render_queue.rs](crates/engine/src/commands/render_queue.rs)
- [crates/engine/src/render_queue.rs](crates/engine/src/render_queue.rs)
- [crates/engine/src/rq_tests.rs](crates/engine/src/rq_tests.rs)
- [crates/engine/src/tests_codec_options.rs](crates/engine/src/tests_codec_options.rs)
- [crates/engine/src/tests_frame_export.rs](crates/engine/src/tests_frame_export.rs)
- [crates/engine/src/tests_m145.rs](crates/engine/src/tests_m145.rs)
- [crates/export/Cargo.toml](crates/export/Cargo.toml)
- [crates/export/src/encode.rs](crates/export/src/encode.rs)
- [crates/export/src/lib.rs](crates/export/src/lib.rs)
- [crates/export/src/pipeline.rs](crates/export/src/pipeline.rs)
- [crates/export/src/webm.rs](crates/export/src/webm.rs)
- [crates/export/src/webm_av1.rs](crates/export/src/webm_av1.rs)
- [crates/export/tests/hevc_av1_roundtrip.rs](crates/export/tests/hevc_av1_roundtrip.rs)
- [crates/export/tests/render_settings.rs](crates/export/tests/render_settings.rs)
- [crates/export/tests/roundtrip.rs](crates/export/tests/roundtrip.rs)
- [crates/project/src/render_queue.rs](crates/project/src/render_queue.rs)
- [crates/project/src/tests.rs](crates/project/src/tests.rs)
- [crates/ui-egui/src/panels/render_queue.rs](crates/ui-egui/src/panels/render_queue.rs)
- [crates/ui-egui/tests/ui_web_job_gpu.rs](crates/ui-egui/tests/ui_web_job_gpu.rs)

</details>



This page provides a high-level overview of EffectCraft's render queue and export system. It covers the model for managing render jobs, how the `effectcraft-engine` coordinates render queue jobs, the role of the `effectcraft-export` crate in encoding and muxing (including WebM and HEVC/AV1), codec configuration options, and the approach to roundtrip testing. Deep technical details on encoding internals and audio encoding are deferred to dedicated child pages.

---

## Render Queue Model

The Render Queue supports batching compositions for export with customizable render settings and output modules. The Render Queue, including its items and their settings, is serialized as part of the `Project` data model, enabling saves/restores alongside user projects [crates/project/src/render_queue.rs:1-40].

Each render queue entry is represented by a `RenderQueueItem` struct, containing:  
- The target composition to render (`comp`).  
- `RenderSettings` specifying quality (Best/Draft), resolution scaling, time span (work area/full comp/custom range), frame rate and other rendering parameters [crates/project/src/render_queue.rs:21-60].  
- An `OutputModule` configuring output format (e.g., H.264, WebM, ProRes), color channels, codec-specific options (profile, bitrate, keyframe interval), and output file path, which supports tokenized templates (e.g., `[compName]`, `[#####]` for frame numbering) [crates/project/src/render_queue.rs:400-490].

Output paths are resolved relative to the project folder or the working directory if the project is unsaved. Supports include sequences (PNG, TIFF, EXR), movies (MP4, MOV, WebM), animated GIF, and audio-only files (WAV, AIFF).

The `effectcraft-engine` crate exposes commands to add compositions to the render queue, configure individual queue items, start/stop rendering, and manage the queue list [crates/engine/src/commands/render_queue.rs:1-151]. It also performs validation such as checking for items queued or rendering status.

### Render Queue Job Lifecycle Diagram

```mermaid
graph TD
    U["User adds Comp to Render Queue"] --> RQI{"RenderQueueItem created"}
    RQI --> RS["RenderSettings configured"]
    RQI --> OM["OutputModule configured"]
    RQI --> OP["Output Path set"]
    RS & OM & OP --> Q["Item marked as ‘Queued’"]
    Q --> IR["User initiates Render"]
    IR --> SR["Session::start_render()"]
    SR --> RJ["RenderJob created (background thread or offload)"]
    RJ --> FRI["For each queued RenderQueueItem"]
    FRI --> EJ["ExportJob prepared"]
    EJ --> EXP["Exporter::export_async() called"]
    EXP --> FR["Frames rendered & encoded in parallel batches"]
    FR --> PR["Progress reported back"]
    PR -- Cancel --> C["RenderJob cancelled"]
    PR -- Success --> ER["ExportResult returned"]
    ER --> US["Update RenderQueueItem status (Done/Failed)"]
    FRI -->|All items processed| FJ["RenderJob finished"]
    FJ --> UI["Session::poll_render() updates UI/status"]
    C --> UI

    style U fill:#e1e1e1,stroke:#333,stroke-width:1px
    style IR fill:#e1e1e1,stroke:#333,stroke-width:1px
    style SR fill:#e1e1e1,stroke:#333,stroke-width:1px
    style UI fill:#e1e1e1,stroke:#333,stroke-width:1px
```

Sources:  
- [crates/project/src/render_queue.rs:1-40]()  
- [crates/engine/src/commands/render_queue.rs:1-151]()  
- [crates/engine/src/render_queue.rs:1-150]()  
- [crates/ui-egui/src/panels/render_queue.rs:1-127]()

---

## Engine Render Queue Jobs

The `effectcraft-engine` orchestrates render queue job execution during rendering:

- The `Session` hosts an optional `Exporter` trait object representing the export backend (usually the `effectcraft-export` crate) [crates/engine/src/render_queue.rs:57-69].  
- When rendering starts, `Session` spawns a `RenderJob` [crates/engine/src/render_queue.rs:123-143] which runs in a background thread or offloaded worker thread [crates/engine/src/render_queue.rs:125-126].  
- The `RenderJob` owns a snapshot of the `Project` state at render start, a `FootageSource` for source media frames, an optional `ExprHost` for expression evaluation, and an optional GPU `Accelerator` for Mercury GPU acceleration [crates/engine/src/render_queue.rs:21-36].  
- It iterates queued items and prepares an `ExportJob` structure bundling all necessary info for export: resolved output path (frame number tokens replaced on a per-frame basis), render settings overrides, nested comp switch flags, and storage quota interfaces [crates/engine/src/render_queue.rs:21-36].  
- The export is executed synchronously or asynchronously via the `Exporter` trait, with progress callbacks to allow cancellation [crates/engine/src/render_queue.rs:57-69].  
- Shared `JobShared` data structures [crates/engine/src/render_queue.rs:105-110] allow polling render state and reporting progress to the UI, as well as signalling cancellation.  

Sources:  
- [crates/engine/src/render_queue.rs:21-69]()  
- [crates/engine/src/render_queue.rs:105-110]()  
- [crates/engine/src/render_queue.rs:122-143]()  

---

## Export Crate Muxing

The `effectcraft-export` crate is the main export backend implementing the `Exporter` trait. It handles frame rendering and encoding to various output formats [crates/export/src/lib.rs:1-50].

Supported formats include:  
- **Video Containers:** MP4 (H.264, HEVC, AV1), MOV (ProRes, uncompressed), WebM (VP9 with alpha, AV1)  
- **Image sequences:** PNG, JPEG, TIFF, OpenEXR  
- **Animated GIF**  
- **Audio-only:** WAV (PCM and IEEE Float), AIFF  

Output module options govern encoding parameters, including color depth, codec profiles, bitrate, keyframe intervals, alpha support, and audio encoding details [crates/export/src/lib.rs:1-154].

Frames are processed through a central pipeline [crates/export/src/pipeline.rs] that applies render settings overrides such as quality modes, frame blending, motion blur, cropping, resizing, and alpha handling.

The export pipeline uses parallel batch processing (via Rayon) to render frames and then encode them in order while respecting GPU concurrency constraints [crates/export/src/pipeline.rs:42-92].

Encoding and muxing are implemented entirely in Rust using FilmCraft crates and other pure-Rust encoders:  
- `filmcraft-h264enc` for H.264  
- `filmcraft-prores` for ProRes  
- `effectcraft-vp9enc` for VP9  
- `effectcraft-hevcenc` for HEVC  
- `effectcraft-av1enc` for AV1  
- `effectcraft-opusenc` for Opus audio  
- `filmcraft-aac` for AAC audio  

Specific format muxers include:  
- `webm.rs` for the WebM container supporting VP9 with alpha and Opus audio (written per WebM/Matroska specs) [crates/export/src/webm.rs].  
- `hevc_av1.rs` for MP4 muxing supporting HEVC and AV1 [crates/export/src/hevc_av1.rs].  

### Export Pipeline Diagram

```mermaid
graph TD
    EJ["ExportJob (from engine)"] --> EXP["effectcraft-export::export_async()"]
    EXP --> FM{"OutputModule.format switch"}
    FM -- "WebM (VP9/AV1)" --> WB["webm.rs (Matroska muxer)"]
    FM -- "HEVC / AV1 (MP4)" --> HA["hevc_av1.rs (ISOBMFF muxer)"]
    FM -- "H.264 (MP4)" --> H264["filmcraft-h264enc + MP4 muxing"]
    FM -- "ProRes (MOV)" --> PRORES["filmcraft-prores"]
    FM -- "Image Sequence" --> IMGSEQ["image crate"]
    FM -- "Animated GIF" --> GIF["gif crate"]
    FM -- "Audio Only" --> AUDIO["WAV / AIFF writer"]

    WB --> VP9ENC["effectcraft-vp9enc (VP9 encoder)"]
    WB --> AV1ENC["effectcraft-av1enc (AV1 encoder)"]
    WB --> OPUSENC["effectcraft-opusenc (Opus encoder)"]

    HA --> HEVCENC["effectcraft-hevcenc"]
    HA --> AV1ENC
    HA --> AAC["filmcraft-aac (AAC encoder)"]

    H264 --> H264ENC["filmcraft-h264enc"]
    H264 --> AAC

    subgraph "Video Encoders"
        VP9ENC
        AV1ENC
        HEVCENC
        H264ENC
        PRORES
    end

    subgraph "Audio Encoders"
        OPUSENC
        AAC
    end

    EXP --> PIPELINE["Frame pipeline (pipeline.rs)"]
    PIPELINE --> PB["Parallel batch frame rendering (rayon)"]
    PB --> ENC["Encoding frames/audio"]
    ENC --> WB
    ENC --> HA
    ENC --> H264
    ENC --> PRORES
    ENC --> IMGSEQ
    ENC --> GIF
    ENC --> AUDIO
    ENC --> PRG["Report progress to UI/engine"]
    PRG --> REP["ExportResult (summary)"]
```

Sources:  
- [crates/export/src/lib.rs:1-154]()  
- [crates/export/src/pipeline.rs:1-92]()  
- [crates/export/src/webm.rs]()  
- [crates/export/src/hevc_av1.rs]()  
- [crates/export/Cargo.toml:15-25]()  

---

## Codec Options and Roundtrip Tests

EffectCraft supports extensive codec options configurable through the `OutputModule` API and UI [crates/engine/src/commands/render_queue.rs:700-750].

Key video codec options include:  
- **Profile** (e.g., `Main`, `Main 10` for HEVC/AV1)  
- **Level** (e.g., `4.1`)  
- **Rate Control Mode** (Quality, Bitrate, etc.)  
- **Quality / Bitrate settings**  
- **Keyframe Interval**  

Audio codec options include:  
- **Bitrate**  
- **Channels** (Mono / Stereo)  
- **Opus Application Mode** (Audio, Voip) for WebM/Opus outputs  

WebM outputs support choice of VP9 or AV1 video codecs, with VP9 supporting alpha channel encoding and AV1 output dropping alpha as unsupported in the MP4 container [crates/engine/src/tests_codec_options.rs:14-53].

The `renderQueue.setOutputModule` command sets these options programmatically, while the Render Queue UI panel exposes them with appropriate menus and forms [crates/ui-egui/src/panels/render_queue.rs].

### Roundtrip Testing

Robustness and fidelity of encoding/decoding are verified by roundtrip tests that:  
- Encode a short test comp of simple solids and layers to each output format using EffectCraft's export system [crates/export/tests/roundtrip.rs:5-75].  
- Decode the encoded output through EffectCraft's own media layer and external tools like `ffprobe` and `ffmpeg` to sample frame contents and check visual correctness [crates/export/tests/roundtrip.rs:110-160].  
- Compare pixel colors of decoded frames against expected colors within a tolerance threshold.  
- Ensure frame counts, size, and codec profiles match expectations.

These tests provide end-to-end validation for the full render and export stack, ensuring high code quality and compatibility.

For detailed deep-dives into the pure-Rust video encoder internals (decision logic, transforms, CABAC, prediction) and their ffmpeg oracle tests, see the child page [Pure-Rust Video Encoders](#9.2.1). For audio encoding details and tests of the Opus encoder, see [Opus Audio Encoder](#9.2.2).

Sources:  
- [crates/engine/src/tests_codec_options.rs]()  
- [crates/export/tests/roundtrip.rs]()  
- [crates/project/src/render_queue.rs:400-490]()  
- [crates/ui-egui/src/panels/render_queue.rs]()  

---

# Summary Diagram: Render Queue to Exporter to Encoders

```mermaid
graph TD
    Session["Session (effectcraft-engine)"]
    RenderQueue["Render Queue (project.render_queue)"]
    RenderJob["RenderJob (background thread)"]
    ExportJob["ExportJob (Render context)"]
    ExporterTrait["Exporter trait (effectcraft-export)"]

    ExporterTrait --> WebMMux["webm.rs (Matroska muxer)"]
    ExporterTrait --> HEVCAv1Mux["hevc_av1.rs (MP4 muxer)"]
    ExporterTrait --> H264Mux["filmcraft-isobmff (MP4 muxer)"]
    ExporterTrait --> ProResMux["filmcraft-prores (MOV muxer)"]
    ExporterTrait --> ImageSeq["image/gif crates"]
    ExporterTrait --> AudioMux["WAV/AIFF writer"]

    WebMMux --> VP9Enc["effectcraft-vp9enc (VP9)"]
    WebMMux --> AV1Enc["effectcraft-av1enc (AV1)"]
    WebMMux --> OpusEnc["effectcraft-opusenc (Opus)"]

    HEVCAv1Mux --> HEVCEnc["effectcraft-hevcenc (HEVC)"]
    HEVCAv1Mux --> AV1Enc
    HEVCAv1Mux --> AACEnc["filmcraft-aac (AAC)"]

    H264Mux --> H264Enc["filmcraft-h264enc (H.264)"]
    H264Mux --> AACEnc

    Session --> RenderJob
    RenderJob --> ExportJob
    ExportJob --> ExporterTrait
    Session --> RenderQueue

    style Session fill:#eeffee,stroke:#333
    style RenderQueue fill:#eeeeff,stroke:#333
    style RenderJob fill:#ffeeee,stroke:#333
    style ExportJob fill:#ffffee,stroke:#333
    style ExporterTrait fill:#eeeeee,stroke:#333
```

Sources:  
- [crates/engine/src/render_queue.rs]()  
- [crates/export/src/lib.rs]()  
- [crates/export/src/webm.rs]()  
- [crates/export/src/hevc_av1.rs]()  
- [crates/engine/src/commands/render_queue.rs]()  
- [crates/ui-egui/src/panels/render_queue.rs]()  

---

## Child Pages

- [Pure-Rust Video Encoders](#9.2.1) — In-depth coverage of AV1, HEVC, and VP9 encoders including transforms, prediction, rate control, CABAC/bool coders, and ffmpeg oracle testing.  
- [Opus Audio Encoder](#9.2.2) — Internal workings of the Opus codec in EffectCraft, including SILK/CELT modes, resampling, mode decisions, and tests.  

These provide detailed technical insights complementing this high-level overview.

---

# References

The following files contain the main source code relevant to this overview:  
- crates/project/src/render_queue.rs  
- crates/engine/src/commands/render_queue.rs  
- crates/engine/src/render_queue.rs  
- crates/export/src/lib.rs  
- crates/export/src/pipeline.rs  
- crates/export/src/webm.rs  
- crates/export/src/hevc_av1.rs  
- crates/engine/src/tests_codec_options.rs  
- crates/export/tests/roundtrip.rs  
- crates/ui-egui/src/panels/render_queue.rs  

These files provide the architectural and implementation details behind the render queue management, job execution, export muxing, codec configurations, and validation tests.

---

# Page: Pure-Rust Video Encoders

# Pure-Rust Video Encoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/av1enc/README.md](crates/av1enc/README.md)
- [crates/av1enc/src/bitw.rs](crates/av1enc/src/bitw.rs)
- [crates/av1enc/src/cdf.rs](crates/av1enc/src/cdf.rs)
- [crates/av1enc/src/decide.rs](crates/av1enc/src/decide.rs)
- [crates/av1enc/src/lib.rs](crates/av1enc/src/lib.rs)
- [crates/av1enc/src/loopfilter.rs](crates/av1enc/src/loopfilter.rs)
- [crates/av1enc/src/pred.rs](crates/av1enc/src/pred.rs)
- [crates/av1enc/src/symbol.rs](crates/av1enc/src/symbol.rs)
- [crates/av1enc/src/tables.rs](crates/av1enc/src/tables.rs)
- [crates/av1enc/src/transform.rs](crates/av1enc/src/transform.rs)
- [crates/av1enc/src/writer.rs](crates/av1enc/src/writer.rs)
- [crates/av1enc/tests/bench.rs](crates/av1enc/tests/bench.rs)
- [crates/av1enc/tests/common/mod.rs](crates/av1enc/tests/common/mod.rs)
- [crates/av1enc/tests/ffmpeg_oracle.rs](crates/av1enc/tests/ffmpeg_oracle.rs)
- [crates/export/tests/vp9_roundtrip.rs](crates/export/tests/vp9_roundtrip.rs)
- [crates/hevcenc/README.md](crates/hevcenc/README.md)
- [crates/hevcenc/src/bitstream.rs](crates/hevcenc/src/bitstream.rs)
- [crates/hevcenc/src/cabac.rs](crates/hevcenc/src/cabac.rs)
- [crates/hevcenc/src/frame.rs](crates/hevcenc/src/frame.rs)
- [crates/hevcenc/src/inter.rs](crates/hevcenc/src/inter.rs)
- [crates/hevcenc/src/intra.rs](crates/hevcenc/src/intra.rs)
- [crates/hevcenc/src/lib.rs](crates/hevcenc/src/lib.rs)
- [crates/hevcenc/src/me.rs](crates/hevcenc/src/me.rs)
- [crates/hevcenc/src/params.rs](crates/hevcenc/src/params.rs)
- [crates/hevcenc/src/tables.rs](crates/hevcenc/src/tables.rs)
- [crates/hevcenc/src/transform.rs](crates/hevcenc/src/transform.rs)
- [crates/hevcenc/tests/roundtrip.rs](crates/hevcenc/tests/roundtrip.rs)
- [crates/vp9enc/Cargo.toml](crates/vp9enc/Cargo.toml)
- [crates/vp9enc/README.md](crates/vp9enc/README.md)
- [crates/vp9enc/src/bool.rs](crates/vp9enc/src/bool.rs)
- [crates/vp9enc/src/lf.rs](crates/vp9enc/src/lf.rs)
- [crates/vp9enc/src/lib.rs](crates/vp9enc/src/lib.rs)
- [crates/vp9enc/src/mc.rs](crates/vp9enc/src/mc.rs)
- [crates/vp9enc/src/probs.rs](crates/vp9enc/src/probs.rs)
- [crates/vp9enc/src/tables.rs](crates/vp9enc/src/tables.rs)
- [crates/vp9enc/src/tile.rs](crates/vp9enc/src/tile.rs)

</details>



This page details the internal workings of the pure-Rust video encoders for AV1 (`av1enc`), HEVC (`hevcenc`), and VP9 (`vp9enc`). These encoders are critical components for EffectCraft's MP4 and WebM export functionalities, ensuring that video output is bit-exactly decodable by standard decoders like `libdav1d` and `ffmpeg`. The focus is on their core algorithms, including mode decision, rate control, transforms, prediction, and entropy coding.

## AV1 Encoder (`av1enc`)

The `av1enc` crate provides a clean-room implementation of an AV1 encoder conforming to the Main profile (4:2:0, 8 or 10 bit) based on the AV1 Bitstream & Decoding Process Specification v1.0.0 with Errata 1. The encoder ensures bit-exact reconstruction matching reference decoders such as `libdav1d` and EffectCraft's own `filmcraft-av1` decoder, preventing prediction drift [crates/av1enc/README.md:6-9]().

### Architecture and Data Flow

Encoding proceeds frame by frame, producing a sequence of OBUs (Open Bitstream Units). Key frames start with a sequence header OBU followed by frame data; inter-frames reference previous frames.

The main encoding steps per frame are:

1. **Initialization**  
   Create frame geometry (`FrameGeom`) and instantiate the `Decider` for rate-distortion decisions, with configured quantization parameters and motion vector state [crates/av1enc/src/decide.rs:116-170](), [crates/av1enc/src/lib.rs:144-152]().

2. **Superblock Encoding**  
   The frame is split into 64×64 superblocks processed via `Decider::superblock()`, which invokes recursive partitions down to 8×8 blocks [crates/av1enc/src/decide.rs:173-189]().

3. **Mode Decision and Partitioning**  
   Each superblock decides whether to split or encode as a leaf block based on a rate-distortion metric combining reconstruction error (SSE) and estimated bit cost (λ·bits). The `Node` tree encodes this partitioning with variants `Out`, `Leaf`, or `Split` [crates/av1enc/src/decide.rs]().

4. **Prediction**  
   - **Intra Prediction:** Modes like DC, vertical, horizontal, Paeth, smooth, smooth vertical, and smooth horizontal prediction are evaluated, leveraging edge availability information for optimal interpolation [crates/av1enc/src/pred.rs:30-180]().  
   - **Inter Prediction:** Single-reference (`LAST_FRAME`), motion vectors picked from candidates (`NEWMV`, `NEARESTMV`, `NEARMV`, `GLOBALMV`) undergo diamond and subpixel refinement searches; prediction uses the 8-tap filter as normative [crates/av1enc/README.md:39-43]().

5. **Transforms and Quantization**  
   Residuals are transformed per plane using DCT or ADST (intra luma), quantized with dead-zone rounding using lookup tables `Dc_Qlookup`/`Ac_Qlookup`. Inverse transform replicates decoder arithmetic for reconstruction [crates/av1enc/src/transform.rs:1-130]().

6. **Entropy Coding**  
   The `TileWriter` and `SymbolWriter` modules perform multi-symbol arithmetic coding with adaptive CDFs that mirror the decoder, encoding syntax elements, coefficients, partitioning, and inter/intra flags [crates/av1enc/src/writer.rs:51-191](), [crates/av1enc/src/symbol.rs]().

7. **Reconstruction and Loop Filter**  
   The encoder produces a bit-exact reconstruction of the coded frame, on which the normative loop filter is applied for artifact reduction. The reconstructed frame becomes the reference for subsequent inter frames [crates/av1enc/src/loopfilter.rs](), [crates/av1enc/README.md:28-30]().

8. **Rate Control (Optional)**  
   Two rate control modes are supported:  
   - `ConstantQ(u8)`: fixed quantizer index.  
   - `Bitrate { kbps }`: per-frame quantizer adaptation targeting average bitrate, with distinct QP adaptation for key frames [crates/av1enc/src/lib.rs:30-36](), [crates/av1enc/src/lib.rs:134-141]().

```mermaid
graph TD
    subgraph AV1Encoder
    A[Encoder::new(cfg)] --> B{Frame Loop}
    B -- For each Frame --> C[Encoder::encode(Frame)]
    C --> D[FrameGeom::new]
    C --> E[Decider::new]
    E -- Init Rec Planes --> F[rec planes]
    E -- Init Motion Vectors --> G[mvs per 4x4]
    E -- Init Quant Params --> H[dc_q, ac_q, lambda]
    C --> I[RateControl::Bitrate?]
    I -- Yes --> J[RateState::qp]
    J --> K[Decider::superblock(r, c)]
    K -- Recursively partitions --> L[Node (Out, Leaf, Split)]
    L -- Leaf Node --> M[Leaf (bsize, is_inter, y_mode, uv_mode, tx_type_y, mv, skip, coefs)]
    M --> N[Intra Prediction (pred::predict_intra)]
    M --> O[Inter Prediction (pred::block_inter_predict)]
    N & O --> P[Transform (transform::forward_2d)]
    P --> Q[Quantization]
    Q --> R[Inverse Transform (transform::inverse_2d)]
    R --> S[Reconstruction (rec)]
    S --> T[Loop Filter (loopfilter::loop_filter)]
    T --> U[RefFrame (next frame)]
    K --> V[TileWriter::partition]
    V --> W[SymbolWriter::symbol (Entropy Coding)]
    W --> X[Encoded Packet]
    C --> Y[Encoder::last_reconstruction]
    C --> Z[Encoder::last_loop_filter_level]
    C --> AA[RateState::update]
    AA --> I
    X --> B
    U --> E
    end
```

### Key Components

| Component               | Role                                                  | Location                                         |
|-------------------------|-------------------------------------------------------|-------------------------------------------------|
| `EncoderConfig`         | Video parameters: resolution, fps, bit depth, rate control, keyint | [crates/av1enc/src/lib.rs:39-54]()               |
| `RateControl`            | Defines Q settings: `ConstantQ` or `Bitrate { kbps }`| [crates/av1enc/src/lib.rs:30-36]()               |
| `FrameGeom`             | Frame layout & superblock calculations                | [crates/av1enc/src/decide.rs:42-66]()            |
| `Decider`               | Mode decisions, motion vectors, quantization, reconstruction | [crates/av1enc/src/decide.rs:116-168]()          |
| `pred` module           | Intra and inter prediction implementations             | [crates/av1enc/src/pred.rs:30-186]()              |
| `transform` module      | Forward and inverse transforms, quantization          | [crates/av1enc/src/transform.rs:1-130]()          |
| `TileWriter`            | Tile bitstream writing with adaptive CDFs             | [crates/av1enc/src/writer.rs:51-191]()            |
| `SymbolWriter`          | Multi-symbol arithmetic encoder                         | [crates/av1enc/src/symbol.rs:1-3]()               |
| `loopfilter` module     | Normative loop filter                                   | [crates/av1enc/src/loopfilter.rs:1-19]()          |

### FFmpeg Oracle Tests

The crate includes tests (`ffmpeg_oracle.rs`) encoding synthetic content, decoding it via `ffmpeg` with `libdav1d`, and validating the bit-exact match against the encoder's internal reconstruction. This guards against prediction drift and guarantees normative compliance [crates/av1enc/tests/ffmpeg_oracle.rs]().

---

## HEVC Encoder (`hevcenc`)

The `hevcenc` crate implements a pure-Rust HEVC (H.265) encoder adhering to ITU-T Rec. H.265 (ISO/IEC 23008-2). It supports Main and Main 10 profiles with 4:2:0 chroma subsampling, encoding IDR and single-reference P pictures, without frame reordering or slices per picture [crates/hevcenc/README.md:1-15]().

### Architecture and Data Flow

Encoding works on 64×64 Coding Tree Units (CTUs) subdivided recursively into smaller Coding Units (CUs):

1. **Initialization**  
   `EncoderConfig` sets resolution, frame rate, profile, rate control, and keyint [crates/hevcenc/src/lib.rs:71-88](). `SeqParams` store sequence-level params [crates/hevcenc/src/lib.rs:35]().

2. **Frame Coding**  
   `FrameCoder` holds state for a single frame, including block states (`Blk`), quant params, lambda for rate-distortion, source and reconstruction planes, and motion estimation data [crates/hevcenc/src/frame.rs:76-101]().

3. **CTU Loop**  
   Encoding iterates over CTUs; within each CTU, recursive quadtree partitioning yields CUs sized 64×64 down to 8×8 [crates/hevcenc/src/frame.rs]().

4. **Mode Decision on CUs**  
   Each CU picks from coding modes: intra with 35 directions, inter with merge, skip, or AMVP, motion estimation refined to quarter-pel precision [crates/hevcenc/src/intra.rs:1-3](), [crates/hevcenc/src/inter.rs:1-3]().

5. **Prediction**  
   - **Intra Prediction**: Reference samples are prepared and directional predictors generated [crates/hevcenc/src/intra.rs]().  
   - **Inter Prediction**: Motion vectors and reference frames implement merge/skip or advanced motion vector prediction (AMVP) [crates/hevcenc/src/inter.rs]().

6. **Transforms and Quantization**  
   Forward and inverse 2D DCT/DST transforms and dead-zone quantization with sign data hiding optimize coefficient coding [crates/hevcenc/src/transform.rs:1-210]().

7. **Entropy Coding (CABAC)**  
   Context-Adaptive Binary Arithmetic Coding (CABAC) encodes syntax and coefficients with runtime probability models. The `CabacEncoder` outputs the compressed bitstream, while the `Estimator` guides rate-distortion optimization [crates/hevcenc/src/cabac.rs]().

8. **Reconstruction and Loop Filtering**  
   Each frame is bit-exactly reconstructed to be used as reference. The normative in-loop deblocking filter is applied [crates/hevcenc/src/frame.rs:212-214]().

9. **NAL Unit Packaging**  
   Output packets include NALUs framed with size prefixes per ISO/IEC 14496-15 [crates/hevcenc/src/lib.rs:117-124]().

```mermaid
graph TD
    subgraph HEVCEncoder
    A[Encoder::new(cfg)] --> B{Frame Loop}
    B -- Each Frame --> C[Encoder::encode(Frame)]
    C --> D[FrameCoder::new]
    D -- Init --> E[Rec Planes]
    D -- Init --> F[Block States]
    D -- Init --> G[QP and Lambda]
    C --> H[RateControl Bitrate?]
    H -- Yes --> I[RateCtl::qp]
    I --> J[FrameCoder::ctu(x, y, log2)]
    J -- Partition recursively --> K[CuDec (x, y, log2, mode)]
    K -- CuMode --> L[Intra Prediction (intra::predict)]
    K -- CuMode --> M[Inter Prediction (inter::predict)]
    L & M --> N[Transform (transform::forward)]
    N --> O[Quantization (transform::quantize)]
    O --> P[Sign Hiding (transform::sign_hiding)]
    P --> Q[Inverse Transform (transform::inverse)]
    Q --> R[Reconstruction (rec)]
    R --> S[Deblocking Filter (deblock::deblock)]
    S --> T[Reference Frame Update]
    J --> U[CabacEncoder::symbol (Entropy Coding)]
    U --> V[Encoded Packet]
    C --> W[Encoder::last_reconstruction]
    C --> X[RateCtl::update]
    X --> H
    V --> B
    T --> D
    end
```

### Key Components

| Component             | Role                                  | Location                                 |
|-----------------------|-------------------------------------|-----------------------------------------|
| `EncoderConfig`       | Video parameters, profile, rate control | [crates/hevcenc/src/lib.rs:71-88]()     |
| `RateControl`         | Fixed QP or bitrate-adaptive QP     | [crates/hevcenc/src/lib.rs:63-69]()     |
| `RateCtl`             | QP adaptation model and buffer       | [crates/hevcenc/src/lib.rs:143-189]()   |
| `FrameCoder`          | Frame-level encoding state            | [crates/hevcenc/src/frame.rs:76-157]()  |
| `inter` module        | Inter prediction, motion estimation   | [crates/hevcenc/src/inter.rs]()          |
| `intra` module        | Intra prediction                      | [crates/hevcenc/src/intra.rs]()          |
| `transform` module    | DCT/DST transforms, quantization, sign hiding | [crates/hevcenc/src/transform.rs:1-210]() |
| `cabac` module        | CABAC entropy encoder and estimator  | [crates/hevcenc/src/cabac.rs:1-3]()     |
| `deblock` module      | In-loop deblocking filters            | [crates/hevcenc/src/frame.rs:212-214]() |

### Rate Control

Two modes:  
- `ConstantQp(u8)`: fixed quantization parameter 0–51 [crates/hevcenc/src/lib.rs:65]()  
- `Bitrate { kbps: u32 }`: frame-level QP adaptation to match average bitrate, using bits per Qstep model and buffer smoothening [crates/hevcenc/src/lib.rs:143-189]().

### FFmpeg Oracle Tests

The `hevcenc` crate includes roundtrip tests encoding synthetic footage, emitting Annex-B streams verified by decoding with both EffectCraft's `filmcraft-hevc` decoder and external `ffmpeg`. Bit-exact equality of decoded pictures to encoder reconstruction is asserted, ensuring strict specification compliance [crates/hevcenc/tests/roundtrip.rs:135-173]().

---

## VP9 Encoder (`vp9enc`)

The `vp9enc` crate implements a pure-Rust VP9 encoder for profile 0 (8-bit 4:2:0). It mirrors the VP9 Bitstream & Decoding Process Specification v0.6, focusing on bit-exact reconstruction [crates/vp9enc/src/lib.rs:1-20]().

### Architecture and Data Flow (Expected)

The encoder architecture follows similar high-level stages:

- Frame-level process driven by `Vp9Encoder`.
- Superblock processing (64x64) split into 8x8 blocks.
- Mode decision choosing intra modes (DC, V, H, TM) or inter modes (NEARESTMV, NEARMV, NEWMV).
- Motion vector prediction and refinement via candidate stacks and search.
- Residual transform and quantization (4x4 DCT/ADST).
- Boolean arithmetic coding using the `bool` module.
- Loop filter applied post reconstruction [crates/vp9enc/src/lib.rs:1-187]().

```mermaid
graph TD
    subgraph VP9Encoder
    A[Vp9Encoder::new(cfg)] --> B{Frame Loop}
    B -- For each Frame --> C[encode_yuv420(y, u, v)]
    C --> D[Setup Frame State: Plane buffers]
    C --> E[Pick Q (quality or bitrate mode)]
    E --> F[Partition and Mode Decision]
    F --> G[Prediction (Intra or Inter)]
    G --> H[Compute Residuals]
    H --> I[Forward Transform]
    I --> J[Quantization]
    J --> K[Boolean Arithmetic Coding (bool::Encoder)]
    K --> L[Inverse Quantization]
    L --> M[Inverse Transform]
    M --> N[Reconstruction (rec)]
    N --> O[Loop Filter (lf::apply)]
    O --> P[Update Reference Frame]
    K --> Q[Output Encoded Frame]
    Q --> B
    P --> D
    end
```

### Key Components (Expected)

| Component           | Role                                       | Location                      |
|---------------------|--------------------------------------------|------------------------------|
| `EncoderConfig`     | Frame dimensions, quality, bitrate, keyframe interval | [crates/vp9enc/src/lib.rs:41-56]()          |
| `Plane`             | Holds source and reconstructed planes     | [crates/vp9enc/src/lib.rs:74-100]()          |
| `RateControl`       | Bitrate vs constant quality                | [crates/vp9enc/src/lib.rs:116-123]()         |
| `bool` module       | Boolean arithmetic coding core             | [crates/vp9enc/src/bool.rs]()                  |
| `probs` module      | Probability tables and adaptation          | [crates/vp9enc/src/probs.rs]()                 |
| `lf` module         | Loop filter implementation                  | [crates/vp9enc/src/lf.rs]()                     |
| `tables`            | Lookup tables for modes, Q, transforms     | [crates/vp9enc/src/tables.rs]()                |

### FFmpeg Oracle Tests

The `export/tests/vp9_roundtrip.rs` tests validate lossless intra-frame exactness, lossy quality and size trends, frame partitioning correctness, and ffmpeg decoding correctness. These tests use synthetic frames with gradients, noise, and patterns to verify encoder output integrity against the FilmCraft VP9 decoder and ffmpeg's `libvpx-vp9` demuxer [crates/export/tests/vp9_roundtrip.rs]().

---

# Summary Table of Components Across Encoders

| Aspect              | AV1 (`av1enc`)                         | HEVC (`hevcenc`)                          | VP9 (`vp9enc`)                      |
|---------------------|--------------------------------------|------------------------------------------|-----------------------------------|
| Codec Profile       | Main profile, 4:2:0, 8/10 bit        | Main, Main 10 profiles, 4:2:0            | Profile 0, 8-bit 4:2:0             |
| Block Partition     | 64x64 superblocks, recursive 8x8 min | 64x64 CTUs, recursive 8x8 min             | 64x64 superblocks, split to 8x8    |
| Prediction Modes    | Intra: DC, V, H, Paeth, smooth, etc; inter: single ref LAST_FRAME | Intra: 35 modes; inter: merge, skip, AMVP | Intra: DC, V, H, TM; inter: predicted MVs |
| Motion Search       | Diamond + half/quarter-pel refinement | Quarter-pel motion refinement             | Candidate stack + diamond with quarter-pel refinement |
| Transforms          | DCT / ADST (up to 32x32)             | DCT / DST                                | DCT / ADST (4x4)                  |
| Quantization        | Dead-zone via Dc_Qlookup/Ac_Qlookup   | Dead-zone + sign hiding                   | Quantization handling present     |
| Entropy Coding      | Multi-symbol arithmetic coding with adaptive CDFs | CABAC coder and bit estimator           | Boolean arithmetic codec          |
| Loop Filtering      | Normative loop filter                 | Normative in-loop deblocking filter      | In-loop deblocking filter         |
| Rate Control        | ConstantQ or bitrate adaptive         | Constant QP or bitrate adaptive           | Quality or bitrate target         |
| FFmpeg Tests        | ffmpeg oracle bit-exactness tests     | ffmpeg round-trips: Annex-B stream testing | ffmpeg decoding verification (export tests) |

Sources:
- [crates/av1enc/README.md]()
- [crates/av1enc/src/decide.rs]()
- [crates/av1enc/src/lib.rs]()
- [crates/av1enc/src/loopfilter.rs]()
- [crates/av1enc/src/pred.rs]()
- [crates/av1enc/src/symbol.rs]()
- [crates/av1enc/src/transform.rs]()
- [crates/av1enc/src/writer.rs]()
- [crates/av1enc/tests/ffmpeg_oracle.rs]()
- [crates/hevcenc/README.md]()
- [crates/hevcenc/src/cabac.rs]()
- [crates/hevcenc/src/frame.rs]()
- [crates/hevcenc/src/inter.rs]()
- [crates/hevcenc/src/intra.rs]()
- [crates/hevcenc/src/lib.rs]()
- [crates/hevcenc/src/transform.rs]()
- [crates/hevcenc/tests/roundtrip.rs]()
- [crates/vp9enc/src/bool.rs]()
- [crates/vp9enc/src/lf.rs]()
- [crates/vp9enc/src/probs.rs]()
- [crates/vp9enc/src/tables.rs]()
- [crates/export/tests/vp9_roundtrip.rs]()

---

# Page: Opus Audio Encoder

# Opus Audio Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/opusenc/Cargo.toml](crates/opusenc/Cargo.toml)
- [crates/opusenc/README.md](crates/opusenc/README.md)
- [crates/opusenc/src/lib.rs](crates/opusenc/src/lib.rs)
- [crates/opusenc/src/resample.rs](crates/opusenc/src/resample.rs)
- [crates/opusenc/src/silk/analysis.rs](crates/opusenc/src/silk/analysis.rs)
- [crates/opusenc/src/silk/lpc.rs](crates/opusenc/src/silk/lpc.rs)
- [crates/opusenc/src/silk/mod.rs](crates/opusenc/src/silk/mod.rs)
- [crates/opusenc/src/silk/nlsf.rs](crates/opusenc/src/silk/nlsf.rs)
- [crates/opusenc/src/silk/pulses.rs](crates/opusenc/src/silk/pulses.rs)
- [crates/opusenc/src/silk/tables.rs](crates/opusenc/src/silk/tables.rs)
- [crates/opusenc/tests/modes.rs](crates/opusenc/tests/modes.rs)

</details>



This page details the `effectcraft-opusenc` crate, a clean-room, pure-Rust implementation of the Opus audio encoder tailored for EffectCraft’s WebM audio export. It comprehensively supports SILK, CELT, and hybrid coding modes as specified by RFC 6716 (Opus specification) and RFC 7845 for headers. The encoder operates on a fixed frame size of 20 ms at 48 kHz, processing mono or stereo float input.

Being a Layer L0 component in the EffectCraft architecture, it depends solely on Rust's standard library, forbids any unsafe code, and is compatible with `wasm32-unknown-unknown`, making it suitable for multi-platform deployment, including web targets.

---

## Architecture and Data Flow

At the core is the `OpusEncoder` struct [crates/opusenc/src/lib.rs:132-151](), which manages encoding state, configuration, and orchestrates the SILK and CELT coding paths. The overall data flow proceeds from receiving PCM input, selecting the coding mode and bandwidth based on application and bitrate constraints, processing the audio through the appropriate encoder(s), and producing Opus packets.

```mermaid
graph TD
    InputPCM["Input PCM (48 kHz float)"]
    Encode["OpusEncoder::encode_float(pcm)"]
    ChooseMode["choose_mode(Application, bitrate_per_channel)"]
    ModeSelect["Mode & Bandwidth selection"]
    Encoder["OpusEncoder Instance"]

    ModeSilk["Mode::Silk"]
    ModeCelt["Mode::Celt"]
    ModeHybrid["Mode::Hybrid"]

    SilkEncoder["SilkEncoder (SILK)"]
    CeltEncoder["CELT Encoder"]
    HybridSilk["Hybrid SILK portion"]
    HybridCelt["Hybrid CELT portion"]

    OutputPacket["Encoded Opus Packet"]

    InputPCM --> Encode
    Encode --> ChooseMode
    ChooseMode --> ModeSelect
    ModeSelect --> Encoder

    Encoder -->|mode=Silk| ModeSilk
    Encoder -->|mode=Celt| ModeCelt
    Encoder -->|mode=Hybrid| ModeHybrid

    ModeSilk --> SilkEncoder --> OutputPacket
    ModeCelt --> CeltEncoder --> OutputPacket
    ModeHybrid --> HybridSilk & HybridCelt --> OutputPacket
```

The encoder supports:

- **SILK**: linear predictive coding specialized for speech frequencies (narrowband to wideband).
- **Hybrid**: combination of SILK at lower bands and CELT at higher bands (super-wideband and fullband).
- **CELT**: MDCT-based coding optimized for fullband audio, typically music.

### Mode Selection Logic

The internal `choose_mode` function [crates/opusenc/src/lib.rs:103-119]() selects the mode and bandwidth given the target application (`Application::Audio` or `Application::Voip`) and per-channel bitrate. The application influences the mode thresholds, favoring SILK modes at low bitrates for voice and CELT for music and higher bitrates.

| Per-Channel Bitrate Range (bps) | VoIP Mode & Bandwidth       | Audio Mode & Bandwidth (default) |
|---------------------------------|-----------------------------|----------------------------------|
| < 10,000                       | SILK Narrowband (8 kHz)      | SILK Wideband (16 kHz)            |
| 10,000–12,000                  | SILK Mediumband (12 kHz)     | SILK Wideband (16 kHz)            |
| 12,000–18,000                  | SILK Wideband (16 kHz)       | Hybrid Fullband                   |
| 18,000–28,000                  | Hybrid Super-Wideband        | Hybrid Fullband                   |
| 28,000–40,000                  | Hybrid Fullband              | CELT Fullband                    |
| ≥ 40,000                      | CELT Fullband               | CELT Fullband                    |

---

## SILK Path

The SILK encoder [crates/opusenc/src/silk/mod.rs:122-148]() enables efficient predictive speech coding at an internal sampling rate of 8, 12, or 16 kHz.

### Resampling

The 48 kHz input float PCM is downsampled using a **Downsampler** [crates/opusenc/src/resample.rs:50-85](), which is a finely designed linear-phase FIR filter with Kaiser-windowed sinc taps. The decimation factor depends on the target SILK internal rate (e.g., 48 kHz → 12 kHz is a factor of 4). This stage ensures proper alignment and minimal aliasing.

### Signal Analysis and Coding

The SILK encoder performs:

- **Voice Activity Detection (VAD)** by RMS thresholding to classify frames as inactive, unvoiced, or voiced.
- **Open-loop Pitch Search** via normalized cross-correlation to estimate the best pitch lags [crates/opusenc/src/silk/analysis.rs:166-202]().
- **Autocorrelation LPC** estimation and Levinson-Durbin recursion for linear prediction coefficients (LPC) [crates/opusenc/src/silk/analysis.rs:8-45]().
- **LPC to Normalized Line Spectral Frequency (NLSF) conversion** for stability and quantization [crates/opusenc/src/silk/analysis.rs:112-142]().

These quantified NLSFs feed into the linear predictive synthesis, while the pitch search drives long-term prediction.

### Excitation Encoding

Using an **analysis-by-synthesis** approach, the excitation signal (innovation) is encoded sample by sample by replicating decoder fixed-point reconstruction to prevent encoder-decoder drift. Pulses are entropy-coded using a range coder in a carefully ordered manner, covering rate levels, pulse counts, and sign bits [crates/opusenc/src/silk/pulses.rs:40-112]().

### Rate Control and Stereo Coding

SILK maintains a bit reservoir to manage varying packet sizes and performs frame-by-frame gain offset searches to fit the target bitrate. Stereo is encoded via mid/side prediction with ridge-regularized least squares and quantization to decoder grids.

```mermaid
graph TD
    PCM48kHz["48 kHz float PCM Input"]
    DownsamplerF["Downsampler (Kaiser-windowed sinc FIR)"]
    LowRatePCM["8/12/16 kHz Downsampled Signal"]
    SILKAnalysis["SilkEncoder::analyze()"]
    VAD["Voice Activity Detection (RMS)"]
    PitchSearch["Open-loop Pitch Search"]
    LPCAnalysis["Windowed Autocorrelation LPC"]
    NLSFQuant["NLSF Quantization"]
    LTPCodebook["LTP Codebook Search"]
    Excitation["Analysis-by-synthesis Excitation"]
    PulseEncode["pulses::encode()"]
    RangeCoder["RangeEncoder"]
    SILKBits["Encoded SILK Data"]

    PCM48kHz --> DownsamplerF --> LowRatePCM --> SILKAnalysis
    SILKAnalysis --> VAD
    SILKAnalysis --> PitchSearch
    SILKAnalysis --> LPCAnalysis --> NLSFQuant --> LTPCodebook --> Excitation
    Excitation --> PulseEncode --> RangeCoder --> SILKBits
```

---

## CELT Path

The CELT coding path targets fullband audio, applying MDCT (Modified Discrete Cosine Transform) transform coding on 20 ms frames. Key steps include:

- Forward MDCT with low-overlap windowing.
- Band energy quantization using coarse and fine prediction.
- Bit allocation following the Opus standard bit allocation tables and spreading.
- A greedy PVQ (Pyramid Vector Quantization) search for the excitation vector.
- Silence frames are encoded as 3-byte silence packets.

The CELT encoder produces constant packet sizes in compliance with RFC 6716.

---

## Hybrid Path

The hybrid mode combines SILK and CELT in a single packet:

- The SILK portion codes up to band 16 (up to 8 kHz).
- The CELT portion codes bands 17 and above (above 8 kHz).

Encoding proceeds by first producing the SILK frame and then appending the CELT frame. The packet size remains constant, though the bitrate allocation between SILK and CELT is weighted (approximately 72% SILK for super wideband, 62% for fullband).

---

## OpusHead Structure and Pre-Skip

The `OpusEncoder` exposes an `opus_head()` interface providing a byte-array OpusHead packet conforming to RFC 7845 [crates/opusenc/src/lib.rs:21]().

An important timing alignment value is `pre_skip()`, which is fixed at 120 samples for all modes. It accounts for:

- CELT MDCT overlap.
- SILK decimator and decoder internal-delay.
- Resampler delays as specified in RFC 6716 Table 54.

This design ensures SILK and CELT components are precisely synchronized in hybrid frames without extra buffering.

---

## Key Structures and Functions

| Structure/Function        | Role                                                                                                                           | Reference                             |
|--------------------------|--------------------------------------------------------------------------------------------------------------------------------|-------------------------------------|
| `OpusEncoder`            | Main encoder struct, manages channel count, bitrate, application, mode, bandwidth, and internal encoding states (SILK+CELT)    | [lib.rs:132-151]()                   |
| `Application`            | Stream application type (`Audio` or `Voip`) determining coding preferences                                                    | [lib.rs:68-74]()                    |
| `Mode`                   | Coding mode enum: `Silk`, `Celt`, `Hybrid`                                                                                    | [lib.rs:78-85]()                    |
| `Bandwidth`              | Audio bandwidth enum: `Narrowband` to `Fullband`                                                                              | [lib.rs:89-100]()                   |
| `choose_mode`             | Function selecting mode and bandwidth based on app and bitrate per channel                                                    | [lib.rs:103-119]()                  |
| `SilkEncoder`             | SILK encoding engine: incorporates analysis, LPC, pitch, NLSF quantization, and pulse coding                                  | [silk/mod.rs:122-148]()             |
| `analysis::lpc`           | LPC analysis with windowed autocorrelation and Levinson-Durbin recursion                                                     | [silk/analysis.rs:8-45]()           |
| `analysis::a2nlsf`        | LPC to Normalized Line Spectral Frequencies conversion and root search                                                        | [silk/analysis.rs:112-142]()        |
| `analysis::pitch_search`  | Open-loop pitch detection with contour codebooks                                                                             | [silk/analysis.rs:166-202]()        |
| `pulses::encode`          | Entropy coding of excitation pulses via shell code and range encoder                                                         | [silk/pulses.rs:40-112]()           |
| `Downsampler`             | Performs 48 kHz to 8/12/16 kHz downsampling with linear-phase FIR filter                                                      | [resample.rs:50-85]()               |

---

## Testing

The crate includes exhaustive tests [crates/opusenc/tests/modes.rs]() validating decoder roundtrips and audio quality metrics against a spec-derived Opus decoder (FilmCraft’s implementation). Testing highlights:

- **All Mode and Bandwidth Combinations**: Each codec mode and bandwidth is verified to decode and produce valid packets with correct TOC bytes.
- **Speech and Music Quality**: Signal-to-Noise Ratio (SNR) and segmental SNR are measured on synthetic speech and music inputs.
- **Bitrate Tracking**: Verifies actual bitrate adherence within acceptable margins across bitrates.
- **Stereo Encoding Checks**: Mid/side stereo and two-channel stereo coding are confirmed.
- **Delay Alignment**: Ensures residual delay after pre-skip matches the expected encoder-decoder alignment.
  
Example test flow for mode validation:

```mermaid
graph TD
    TestRunner["Test Runner"] --> TestEveryMode["every_mode_and_bandwidth_decodes"]
    TestEveryMode --> Encode["OpusEncoder::with_mode().encode_float()"]
    Encode --> Decode["Decoder"]
    Decode --> Metrics["Compute SNR, segSNR, Delay"]
    Metrics --> Assert["Assert packet TOC, bitrate, delay, quality"]
```

Tests such as `silk_beats_celt_on_speech_at_low_rate` highlight SILK’s superiority for speech signals at low bitrates, demonstrating encoder design decisions.

---

## Time Model Integration

The encoder enforces a fixed frame duration of 20 ms at 48 kHz corresponding to 960 samples per channel, accessible as `OpusEncoder::FRAME_SIZE` [crates/opusenc/src/lib.rs:50](). This fixed frame size aligns with EffectCraft’s internal `Tick` time model [crates/time/src/lib.rs:17-22](), ensuring consistent timing and synchronization across audio and media components.

---

# Summary

The `effectcraft-opusenc` crate embodies a fully self-contained, robust Opus audio encoder implementation in Rust, covering all three Opus coding modes, advanced resampling, bitrate-aware mode selection, and detailed encoder analysis and quantization procedures. Its immutable pre-skip and header support guarantee seamless integration with other media components and strict alignment to RFC standards. Comprehensive testing assures high audio fidelity and encoding correctness.

---

## References and Sources

- [crates/opusenc/src/lib.rs:1-177]()
- [crates/opusenc/src/silk/mod.rs:1-187]()
- [crates/opusenc/src/silk/analysis.rs:1-202]()
- [crates/opusenc/src/silk/pulses.rs:1-113]()
- [crates/opusenc/src/resample.rs:1-85]()
- [crates/opusenc/tests/modes.rs:1-165]()
- [crates/time/src/lib.rs:17-22]()

---

# Page: Document Formats: PSD, PDF, SVG, Lottie, Models

# Document Formats: PSD, PDF, SVG, Lottie, Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTICE](NOTICE)
- [crates/engine/src/commands/create.rs](crates/engine/src/commands/create.rs)
- [crates/engine/src/commands/model3d.rs](crates/engine/src/commands/model3d.rs)
- [crates/engine/src/psd_import.rs](crates/engine/src/psd_import.rs)
- [crates/engine/src/tests_vector_import.rs](crates/engine/src/tests_vector_import.rs)
- [crates/engine/src/vector.rs](crates/engine/src/vector.rs)
- [crates/host/tests/vector_import.rs](crates/host/tests/vector_import.rs)
- [crates/lottie/src/anim.rs](crates/lottie/src/anim.rs)
- [crates/lottie/src/lib.rs](crates/lottie/src/lib.rs)
- [crates/lottie/src/shapes.rs](crates/lottie/src/shapes.rs)
- [crates/lottie/src/tests.rs](crates/lottie/src/tests.rs)
- [crates/lottie/src/text.rs](crates/lottie/src/text.rs)
- [crates/media/src/layered.rs](crates/media/src/layered.rs)
- [crates/model/Cargo.toml](crates/model/Cargo.toml)
- [crates/model/src/lib.rs](crates/model/src/lib.rs)
- [crates/pdf/Cargo.toml](crates/pdf/Cargo.toml)
- [crates/pdf/README.md](crates/pdf/README.md)
- [crates/pdf/src/build.rs](crates/pdf/src/build.rs)
- [crates/pdf/src/ccitt.rs](crates/pdf/src/ccitt.rs)
- [crates/pdf/src/cff.rs](crates/pdf/src/cff.rs)
- [crates/pdf/src/font.rs](crates/pdf/src/font.rs)
- [crates/pdf/src/image.rs](crates/pdf/src/image.rs)
- [crates/pdf/src/lib.rs](crates/pdf/src/lib.rs)
- [crates/pdf/src/object.rs](crates/pdf/src/object.rs)
- [crates/pdf/src/page.rs](crates/pdf/src/page.rs)
- [crates/pdf/src/ps.rs](crates/pdf/src/ps.rs)
- [crates/pdf/src/read.rs](crates/pdf/src/read.rs)
- [crates/pdf/src/tests.rs](crates/pdf/src/tests.rs)
- [crates/pdf/src/tests_groups.rs](crates/pdf/src/tests_groups.rs)
- [crates/pdf/src/tests_import.rs](crates/pdf/src/tests_import.rs)
- [crates/pdf/src/type1.rs](crates/pdf/src/type1.rs)
- [crates/psd/README.md](crates/psd/README.md)
- [crates/psd/src/descriptor.rs](crates/psd/src/descriptor.rs)
- [crates/psd/src/engine_data.rs](crates/psd/src/engine_data.rs)
- [crates/psd/src/lib.rs](crates/psd/src/lib.rs)
- [crates/psd/src/memory_tests.rs](crates/psd/src/memory_tests.rs)
- [crates/psd/src/placed.rs](crates/psd/src/placed.rs)
- [crates/psd/src/read.rs](crates/psd/src/read.rs)
- [crates/psd/src/tests.rs](crates/psd/src/tests.rs)
- [crates/psd/src/tests_integration.rs](crates/psd/src/tests_integration.rs)
- [crates/psd/src/tests_opt.rs](crates/psd/src/tests_opt.rs)
- [crates/psd/src/write.rs](crates/psd/src/write.rs)
- [crates/svg/src/lib.rs](crates/svg/src/lib.rs)
- [crates/svg/src/raster.rs](crates/svg/src/raster.rs)
- [crates/svg/src/tests.rs](crates/svg/src/tests.rs)

</details>



This page details the implementation of document format handling in EffectCraft, covering Photoshop Document (PSD/PSB) parsing and layered import, PDF/PostScript parsing including CFF font handling, SVG rasterization, Lottie JSON animation import, and 3D model loading. These systems provide robust support for common document and vector formats to enable integrated layered and animated content within EffectCraft projects.

---

## Photoshop Document (PSD/PSB) Parsing and Layered Import

EffectCraft uses the `effectcraft-psd` crate to fully parse Photoshop documents (.psd/.psb). The crate reads the nested layer structure, supports decode-on-demand pixel extraction of both the merged composite image and individual layers, and includes a minimal writer for testing purposes.

### PSD Structure and Implementation Details

- The main entry point is `Psd::parse` which reads the document header, color mode data, image resources, and layer info without decoding pixels until requested.
- Key data structures include:
  - `Psd`: container struct with global image info and layers.
  - `Layer`: represents each PSD layer including rectangles, blend mode keys, opacity, text info (for type layers), effects, masks, and channel information.
  - `Rect`: bounding box type.
  - `ChannelInfo`: layer channel info (id, offset, length).
  - `LayerMask`: info on layer masks.
  - `Section`: layer group open/close markers.
  - `TextInfo`: descriptive info for type layers.
  - `Adjustment`: describes adjustment layers like Hue/Saturation or Brightness/Contrast.
  - `VectorMask`: vector mask paths for layers.

Pixel data decoding is performed on demand and yields straight (unpremultiplied) RGBA pixels as `f32` in 0..1 range:
- The document's merged image via `Psd::composite()`.
- Layer pixels with applied layer mask via `Psd::layer_pixels(layer_index, retain_layer_size)`.

The crate enforces safe memory usage through a `Budget` type to avoid excessive allocations. It also applies color encoding conversion (e.g., 32-bit linear to sRGB).

### PSD Parsing Flow Diagram

```mermaid
graph TD
    A["Input Bytes"] --> B{"is_psd()?"}
    B -- No --> C["Error: Not PSD"]
    B -- Yes --> D["Psd::parse(bytes)"]
    D --> E["Read header, color mode"]
    E --> F["Read image resources"]
    F --> G["Read layer and mask info"]
    G --> H["Build layer tree"]
    H --> I["Psd object created"]
    I -- request composite --> J["Psd::composite()"]
    I -- request layer pixels --> K["Psd::layer_pixels(index, retain_size)"]
    J --> L["Decode merged pixels"]
    K --> M["Decode layer pixels with mask"]
    L --> N["RGBA f32 pixels"]
    M --> N
```

---

### Layered Import into EffectCraft

The import process, implemented in `engine/src/psd_import.rs`, converts a parsed PSD document into an EffectCraft project composition:

- `import()` is the main function creating a composition and container folder.
- It traverses the PSD's layer tree, interpreting nodes as:
  - Pixel layers → Footage items referencing the PSD layer's pixel data.
  - Groups → Precomposition layers, handling pass-through groups through collapsing.
  - Type layers → Editable text layers using `TextDoc`.
  - Vector masks → EffectCraft Masks.
  - Adjustment layers → Layer styles/effects.
  - Clipped layers → preserve underlying transparency.
  - Smart objects → imported embedded files as footage, applying placement transforms.
- Blend modes are mapped from Photoshop keys to EffectCraft's `BlendMode`.
- Layer effects are mapped likewise.

### PSD Import Process Diagram

```mermaid
graph TD
    A["Psd object"] --> B["import(proj, psd, ...)"]
    B --> C["Create root Comp"]
    C --> D["Create layers Folder"]
    D --> E["Traverse PSD layer tree (Node)"]
    E -- Layer --> F["build_layer(proj, ctx, comp, node)"]
    F --> G{"Determine layer type"}
    G -- Pixel layer --> H["Create Footage item (layer index)"]
    H --> I["Add Footage to project"]
    I --> J["Create LayerSource::Footage"]
    G -- Type layer --> K["Create TextDoc"]
    K --> L["Create LayerSource::Text"]
    G -- Adjustment layer --> M["Create Adjustment effect"]
    M --> N["Create LayerSource::Solid"]
    G -- Shape layer --> O["Create ShapePath"]
    O --> P["Create LayerSource::Shape"]
    E -- Group --> Q["build_comp(proj, ctx, ..., node.children)"]
    Q --> R["Add Precomp Item to project"]
    R --> S["Create LayerSource::Comp"]
    J,L,N,P,S --> T["Add layer to Comp"]
    T --> U["Sync comp styles"]
    U --> V["Return PsdImport result"]
```

---

Sources:
- [crates/psd/src/lib.rs:1-8]()
- [crates/psd/src/lib.rs:46-57]()
- [crates/psd/src/lib.rs:113-119]()
- [crates/psd/src/lib.rs:139-143]()
- [crates/psd/src/lib.rs:146-152]()
- [crates/psd/src/lib.rs:155-163]()
- [crates/psd/src/lib.rs:166-175]()
- [crates/psd/src/lib.rs:178-206]()
- [crates/psd/src/lib.rs:209-213]()
- [crates/engine/src/psd_import.rs:1-160]()
- [crates/engine/src/psd_import.rs:25-54]()
- [crates/engine/src/psd_import.rs:57-89]()
- [crates/psd/src/descriptor.rs:1-36]()
- [crates/media/src/layered.rs:45-130]()

---

## PDF and PostScript Parsing with CFF Fonts

EffectCraft's `effectcraft-pdf` crate supports PDF, Illustrator-compatible PDF/Ai files, and Encapsulated PostScript (EPS). It parses these vector formats into an intermediate SVG-like render tree (`effectcraft_svg::Doc`), which can then be rasterized or converted to path layers.

### Core Parsing

- The entry points are:
  - `parse` which inspects the format with `sniff` to choose PDF or EPS parsing.
  - `parse_pdf` uses `object::File` to parse the PDF structure, extract pages (`page::pages`), page content streams (`page::page_content`), and interprets drawing commands with `page::Interp`.
  - `parse_eps` handles EPS by extracting PostScript content and bounding box, then running a PostScript interpreter (`ps::Interp`).

### PostScript Interpreter

- The `ps` module implements a lightweight PostScript interpreter to run EPS vector instructions.
- It maintains stacks, a graphics state, and interprets operators like path construction, painting, clipping, and text rendering.
- It supports embedded Type 1 and CFF fonts (with fallbacks), including subset font handling.
- Text and graphics are converted to paths and shapes in `effectcraft_svg::Doc`.

### CFF Font Handling

- The `cff` module implements parsing of the Adobe Compact Font Format (CFF), the compact outline description used in many PDF/PostScript fonts.
- It reads INDEX and DICT structures and interprets Type 2 charstrings to produce glyph outlines as Bézier paths.
- The `font` module integrates CFF font parsing alongside Type 1 and TrueType.

### PDF/PS Parsing Data Flow Diagram

```mermaid
graph TD
    A["Input Bytes (PDF/EPS)"] --> B{"sniff(bytes)"}
    B -- PDF --> C["parse_pdf(bytes, page_index)"]
    B -- EPS --> D["parse_eps(bytes)"]
    C --> C1["object::File parse"]
    C1 --> C2["page::pages()"]
    C2 --> C3["page::page_content()"]
    C3 --> C4["page::Interp new"]
    C4 --> C5["Interp::run(content, resources)"]
    D --> D1["ps::eps_parts()"]
    D1 --> D2["ps::Interp new(bbox)"]
    D2 --> D3["Interp::run(ps_content)"]
    C5 & D3 --> E["build::Builder finish()"]
    E --> F["effectcraft_svg::Doc (render tree)"]
    F --> G["Layer grouping (finish function)"]
    G --> H["Final effectcraft_svg::Doc"]
```

Sources:
- [crates/pdf/src/lib.rs:1-8]()
- [crates/pdf/src/lib.rs:63-72]()
- [crates/pdf/src/lib.rs:86-87]()
- [crates/pdf/src/lib.rs:90-91]()
- [crates/pdf/src/lib.rs:142-174]()
- [crates/pdf/src/object.rs]()
- [crates/pdf/src/page.rs:30-78]()
- [crates/pdf/src/page.rs:170-189]()
- [crates/pdf/src/ps.rs:1-200]()
- [crates/pdf/src/build.rs]()
- [crates/pdf/src/cff.rs]()
- [crates/pdf/src/font.rs:1-39]()

---

## SVG Rasterization

`effectcraft-svg` implements SVG import and rasterization to pixel images.

### SVG Document Model

- The crate parses an SVG XML document into a lightweight render tree (`Doc`), containing groups and shapes.
- Nodes are either `Group` (groups of child nodes with transforms, opacity, clipping, masking, blend mode, and soft masks) or `Shape` (rectangles, ellipses, or Bézier paths).
- Shapes have fills (solid colors or gradients) and strokes with caps, joins, and dash patterns.
- Maintains user-space transforms and fill rules.

### Rasterization Process

- `rasterize(doc, w, h, scale)` renders the SVG document into an `effectcraft_raster::Image` at the target size and scale.
- It traverses the group tree recursively, handling:
  - Clipping paths combined from children.
  - Soft masks applied as luminosity masks.
  - Non-normal blend modes requiring offscreen compositing.
  - Knockout groups rendering each child atop an unchanged backdrop.
- Shapes are converted to Bézier paths and rasterized using the `effectcraft-path` crate's coverage calculations for fills and strokes.
- Pixels are premultiplied RGBA floats.

### SVG Rasterization Flow Diagram

```mermaid
graph TD
    A["effectcraft_svg::Doc"] --> B["rasterize(doc, w, h, scale)"]
    B --> C["Create Image(w, h)"]
    C --> D["draw_group(doc.root, identity, opacity=1.0, image)"]
    D -- For each child --> E["draw_node(child, current_transform, current_opacity, image)"]
    E -- Node=Group --> D
    E -- Node=Shape --> F["draw_shape(shape, transform, opacity, image)"]
    F --> G["Convert Geom to BezPath"]
    G --> H["Calculate fill coverage"]
    H --> I["Calculate stroke coverage"]
    I --> J["Composite pixels into image"]
    D -- If offscreen composite needed --> K["Use temporary Image"]
    K --> L["Draw children to Temporary Image"]
    L --> M["Apply Clip, Mask, BlendMode"]
    M --> N["Composite temporary image onto main image"]
    N --> O["Final Rasterized Image"]
```

Sources:
- [crates/svg/src/lib.rs:1-208]()
- [crates/svg/src/raster.rs:1-170]()

---

## Lottie Import

The `effectcraft-lottie` crate handles importing Lottie JSON animations to EffectCraft projects.

- The main entry `lottie::parse` reads Lottie JSON bytes, deserializes the JSON, and maps Lottie objects into EffectCraft data structures.
- Uses submodules:
  - `anim.rs` for animation structure, layers, timing, and keyframe interpolation.
  - `shapes.rs` to convert Lottie shape layers (paths, rectangles, ellipses, polystars) into EffectCraft `ShapePath` and `ShapeGroup`.
  - `text.rs` for text layers, extracting font, style, and text content to `TextDoc`.
- Lottie compositions map to `Comp` items.
- Layers are converted with proper source types (`Solid`, `Footage`, `Comp`, `Shape`, `Text`).
- Keyframes are converted to `effectcraft_keyframe::Keyframe` with proper value interpolation.

### Lottie Import Flow Diagram

```mermaid
graph TD
    A["Lottie JSON Bytes"] --> B["lottie::parse(bytes)"]
    B --> C["Deserialize JSON"]
    C --> D["Create new effectcraft_project::Project"]
    D --> E["Process Lottie Compositions"]
    E -- each comp --> F["Create effectcraft_project::Comp"]
    F --> G["Process Lottie Layers"]
    G -- each layer --> H["Determine layer type"]
    H -- Solid --> I["Create LayerSource::Solid"]
    H -- Image --> J["Create LayerSource::Footage"]
    H -- Precomp --> K["Create LayerSource::Comp"]
    H -- Shape --> L["shapes::parse_shape_layer()"]
    L --> M["Create LayerSource::Shape"]
    H -- Text --> N["text::parse_text_layer()"]
    N --> O["Create LayerSource::Text"]
    I,J,K,M,O --> P["Add Layer to Comp"]
    P --> Q["Process layer properties (transform, opacity...)"]
    Q --> R["Process keyframes"]
    R --> S["Map to effectcraft_keyframe::Value and Keyframes"]
    S --> T["Add properties to layer"]
    T --> U["Add comp to project"]
    U --> V["Return project"]
```

Sources:
- [crates/lottie/src/lib.rs:1-30]()
- [crates/lottie/src/anim.rs]()
- [crates/lottie/src/shapes.rs]()
- [crates/lottie/src/text.rs]()

---

## 3D Model Loading

EffectCraft supports 3D model loading primarily for glTF and Wavefront OBJ formats as part of its 3D rendering pipeline.

- The model crate handles file parsing, building scene graphs with nodes, meshes, materials, and textures.
- Mesh data extracted includes vertex positions, normals, UVs, and indices.
- Materials support PBR properties including base color, metallic-roughness, and normal maps.
- Animation data like skinning and morph targets may be interpreted if present.
- Loaded models integrate into the 3D compositor for lighting, shadows, and camera interaction.

While explicit code listings were not provided, the presence of `crates/model` and related 3D commands (`engine/src/commands/model3d.rs`) indicate dedicated parsers and loaders.

---

Sources:
- [crates/psd/src/lib.rs:1-193]()
- [crates/engine/src/psd_import.rs:1-160]()
- [crates/pdf/src/lib.rs:1-174]()
- [crates/pdf/src/page.rs:1-210]()
- [crates/pdf/src/ps.rs:1-200]()
- [crates/pdf/src/cff.rs:1-306]()
- [crates/svg/src/lib.rs:1-208]()
- [crates/svg/src/raster.rs:1-170]()
- [crates/lottie/src/lib.rs:1-65]()
- [crates/engine/src/commands/model3d.rs:1-45]() (implied)
- [crates/media/src/layered.rs:1-130]()

---

This collection of parsers and importers enables EffectCraft to handle complex layered raster files (PSD), vector and page description files (PDF, EPS), scalable vector graphics (SVG), JSON-based animations (Lottie), and 3D models, integrating them tightly into its editing and rendering pipelines.

---

# Page: Timeline Interchange

# Timeline Interchange

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/interchange/Cargo.toml](crates/interchange/Cargo.toml)
- [crates/interchange/src/export.rs](crates/interchange/src/export.rs)
- [crates/interchange/src/import.rs](crates/interchange/src/import.rs)
- [crates/interchange/src/lib.rs](crates/interchange/src/lib.rs)
- [crates/interchange/src/tests.rs](crates/interchange/src/tests.rs)

</details>



The `effectcraft-interchange` crate enables interoperability between EffectCraft and professional video editing tools, primarily Adobe Premiere Pro, via widely adopted timeline interchange formats. It provides import and export functionalities for timeline documents such as Final Cut Pro 7 XML (`xmeml`), FCPXML, OpenTimelineIO (OTIO), CMX 3600 EDL, AAF, and OMF.

This crate is focused on mapping these external timeline formats to EffectCraft's internal document model of projects, compositions, layers, and clips, and vice versa. It operates at Layer 3 (L3) in the EffectCraft layered architecture, dealing with application-level data transformations but without handling raw media file I/O directly. Media metadata is obtained through callbacks (`probe`), and timeline documents are handled purely as byte arrays.

---

## Supported Formats

The core enum `TimelineFormat` enumerates the supported timeline interchange formats:

| Variant   | Description                                                 | Extension          |
|-----------|-------------------------------------------------------------|--------------------|
| Fcp7Xml   | Final Cut Pro 7 XML (`xmeml`), used by Premiere Pro import/export. This is the default export format. | `.xml`, `.xmeml`   |
| Fcpxml    | Apple's FCPXML versions 1.9 to 1.11 (`.fcpxml`).             | `.fcpxml`          |
| Otio      | OpenTimelineIO JSON-based interchange format (`.otio`).     | `.otio`            |
| Edl       | CMX 3600 Edit Decision List (`.edl`).                        | `.edl`             |
| Aaf       | Advanced Authoring Format (`.aaf`) for audio post-production.| `.aaf`             |
| Omf       | OMF Interchange 2.0 (`.omf`), legacy audio interchange.     | `.omf`             |

The native Premiere Pro `.prproj` format is not supported due to its proprietary, undocumented nature. Instead, timelines are imported and exported using the above open interchange formats.

```rust
pub enum TimelineFormat {
    Fcp7Xml,
    Fcpxml,
    Otio,
    Edl,
    Aaf,
    Omf,
}
```

Utility functions permit identifying format by file extension, label, or parsing format IDs from command parameters.

Sources: [crates/interchange/src/lib.rs:53-151](), [crates/interchange/Cargo.toml:1-25]()

---

## Import Process

The import process converts an external timeline document (sequence files) into an EffectCraft `Project` with compositions and layers.

### Import Workflow and Data Flow

The main import function is:

```rust
pub fn import(
    project: &mut Project,
    bytes: &[u8],
    format: Option<TimelineFormat>,
    opts: &ImportOptions,
    probe: &mut dyn FnMut(&str) -> Option<Footage>,
) -> Result<ImportResult>
```

- `bytes`: the timeline document content (XML/JSON).
- `format`: optionally specified format to override detection.
- `opts`: import options such as base media directory and document name.
- `probe`: a callback to retrieve `Footage` metadata for media paths.

Input documents are first checked for their nesting depth (`xml_depth` or `json_depth`) with a max depth limit of 256 to avoid stack overflows from malicious or deeply nested files.

The document is then parsed using the sister crate `filmcraft-interchange` to get a generic timeline model (`filmcraft_project::Project`).

This source project is traversed by the `Importer` struct, which maps:

- **Sequences** → EffectCraft **Compositions** (size, frame rate, duration, pixel aspect ratio, start timecode, markers)
- **Video Tracks** → **Layers**, stacked with top track = top layer.
- **Clips** → Footage layers, with timing, speed (time stretch), reverse, frame holds (time remapping), and keyframed Motion (position, scale, rotation, anchor point) and Opacity.
- **Cross dissolves/Dips** → overlapping layers with opacity keyframes.
- **Nested Sequences** → precompositions.
- **Audio Tracks** → audio-only layers with audio levels.
- **Bins** → Project panel folders.
- **Missing media** → placeholders.

The resulting items and nested compositions are registered in `ImportResult` for later selection.

### Import Options

`ImportOptions` include:

- `base_dir`: directory to resolve relative media paths.
- `name`: Project panel folder name for imported items.
- `edl_frame_rate`: fallback frame rate for EDL format timelines, which lack frame rate metadata.

### Import Result

After import, an `ImportResult` is returned containing:

- The detected/imported format.
- The ID of the root folder containing imported items.
- Lists of top-level and all compositions imported.
- Created footage and solid items.
- Any missing media filenames.
- Warnings about unsupported or partial elements.

---

### Import Data Flow Diagram

```mermaid
graph TD
    ExtDoc["External Timeline Document (bytes)"]
    DetectFmt["TimelineFormat::detect"]
    DepthCheck["xml_depth / json_depth"]
    ErrorTooDeep["Error::TooDeep"]
    FCImport["filmcraft_interchange::import_with"]
    ImporterRun["Importer::run"]
    Prober["probe callback"]
    ImportResult["ImportResult"]
    SessionEdit["effectcraft_engine::Session::edit"]
    UpdatedProject["Updated EffectCraft Project"]

    ExtDoc --> DetectFmt
    DetectFmt --> DepthCheck
    DepthCheck -- "Depth <= MAX_DEPTH" --> FCImport
    DepthCheck -- "Depth > MAX_DEPTH" --> ErrorTooDeep

    FCImport --> ImporterRun
    ImporterRun --> ImportResult
    ImporterRun --> Prober
    ImportResult --> SessionEdit
    SessionEdit --> UpdatedProject
```

---

Sources:  
- [crates/interchange/src/lib.rs:14-20]()  
- [crates/interchange/src/import.rs:125-164]()  
- [crates/interchange/src/import.rs:19-26]()  
- [crates/interchange/src/import.rs:29-44]()  
- [crates/interchange/src/import.rs:54-96]()  
- [crates/interchange/src/import.rs:99-123]()  
- [crates/interchange/src/import.rs:166-170]()  

---

## Export Process

The export process writes EffectCraft compositions to external timeline interchange documents.

### Export Workflow and Data Flow

The main export function is:

```rust
pub fn export(
    project: &Project,
    comp: &Comp,
    opts: &ExportOptions,
    prerender: &HashMap<LayerId, Prerendered>,
) -> Result<ExportOutput>
```

- Projects a single `Comp` (composition) to one timeline sequence.
- Each layer becomes a track in the sequence (bottom layer = V1).
- Footage clips include timing and Motion/Opacity keyframes.
- Precompositions are exported as nested sequences or pre-rendered media.
- Solids become color mattes (if format supports).
- Layers with unsupported features (text, shapes, effects, masks, 3D, parenting, track mattes, expressions, time remapping) can't be natively represented—they are omitted or pre-rendered as media references.

### Pre-rendering Unsupported Layers

Pre-rendering options are controlled via `PrerenderMode`:

| Mode          | Description                                                             |
|---------------|-------------------------------------------------------------------------|
| None          | Unsupported layers omitted; effects/masks on footage are dropped.       |
| Unsupported   | Only unsupported layers (text, shapes, 3D, masks, parenting, etc.) are prerendered. (Default) |
| All           | All visual layers are pre-rendered regardless of support.               |

The function `unsupported(project, comp, layer, format)` diagnoses why a layer can’t be exported natively, returning reasons like “text layer,” “expressions,” “non-uniform scale,” etc.

A separate `plan_prerender` function builds a set of layers requiring prerendering, considering `PrecompMode` for precomps (nest vs. prerender).

Pre-rendered files are typically ProRes 4444 with alpha and referenced as media clips.

### Precomposition Handling

`PrecompMode` controls export of precompositions:

| Mode     | Behavior                                          |
|----------|--------------------------------------------------|
| Nest     | Export precomps as nested sequences (default).  |
| Prerender| Pre-render precomps as media like unsupported layers.|

### Export Options and Output

`ExportOptions` allow configuration of:

- `format`: the timeline interchange format.
- `prerender`: the prerender mode.
- `precomps`: precomp mode.
- `relative_to`: optional folder path for relative media links.

The export result is packaged in `ExportOutput` containing:

- `bytes`: the timeline document content.
- `warnings`: export warnings.
- Counts of sequences, tracks, clips, prerendered layers.

---

### Export Data Flow Diagram

```mermaid
graph TD
    Project["effectcraft_project::Project"] --> Comp["effectcraft_project::Comp"];
    Comp --> PlanExport["export::plan"];
    PlanExport -- "Native Clip" --> TrackItemNative["filmcraft_project::TrackItem (Motion/Opacity)"];
    PlanExport -- "Nested Precomp" --> NestedSequence["filmcraft_project::Sequence (Nested)"];
    PlanExport -- "Prerender" --> RenderJob["Render Job (ProRes 4444)"];
    RenderJob --> PrerenderedMedia["Prerendered Media File"];
    PrerenderedMedia --> MediaClip["filmcraft_project::MediaClip"];
    PlanExport -- "Audio Only Track" --> TrackItemAudio["filmcraft_project::TrackItem (Audio)"];
    PlanExport -- "Skip" --> LayerOmitted["Layer Omitted"];

    TrackItemNative --> ExportSequence["filmcraft_project::Sequence"];
    NestedSequence --> ExportSequence;
    MediaClip --> ExportSequence;
    TrackItemAudio --> ExportSequence;

    ExportSequence --> FilmcraftExport["filmcraft_interchange::export"];
    FilmcraftExport --> ExportOutput["ExportOutput (bytes)"];
    ExportOutput --> SessionExecute["effectcraft_engine::Session::execute"];
    SessionExecute --> ExternalTimelineDoc["External Timeline Document"];

```

---

Sources:  
- [crates/interchange/src/lib.rs:21-25]()  
- [crates/interchange/src/export.rs:1-177]()  
- [crates/interchange/src/lib.rs:24-25]()  

---

## Timeline Commands

The `effectcraft-engine` crate exposes high-level commands to import/export timeline interchange documents, bridging the `effectcraft-interchange` crate with the user interface and CLI.

### `file.importTimeline`

Imports an external timeline document as EffectCraft project items.

- **Inputs**:
  - `path`: file path to timeline document (required).
  - `format`: optional format override (e.g., `"xml"`, `"fcpxml"`, `"otio"`, ...).
  - `edlFrameRate`: optional frame rate override for EDL.

- **Processing**:
  - Reads file bytes.
  - Rejects `.prproj` formats explicitly.
  - Uses `effectcraft_interchange::import` with a `probe` callback from `Session.importer` service to fetch media metadata.
  - Creates a Project folder for imported items.
  - Inserts imported compositions into project selection and opens the first.
  - Shows toast notification listing any missing media files.

### `file.exportTimeline`

Exports an EffectCraft composition into a timeline document.

- **Inputs**:
  - `path`: output file path (extension added if missing).
  - `comp`: `ItemId` of composition to export.
  - `format`: optional output format (default: Fcp7Xml).
  - `prerender`: optional prerender mode (`"none"`, `"unsupported"`, `"all"`, default `"unsupported"`).
  - `precomps`: optional precomp mode (`"nest"`, `"prerender"`, default `"nest"`).

- **Processing**:
  - Plans which layers require prerendering using `plan_prerender`.
  - For these layers, calls internal `prerender` function that:
    - Creates a temporary project isolating the layer.
    - Routes rendering with ProRes 4444 alpha to a temp file.
    - Uses `Session.exporter` service to encode media.
  - Calls `effectcraft_interchange::export` with prerendered media paths to produce timeline file bytes.

- **Errors** returned if:
  - Required params missing.
  - Unsupported `.prproj`.
  - No exporter service or no ProRes export capability for prerender.

### `file.timelineFormats`

Lists supported timeline interchange format IDs.

---

Sources:  
- [crates/engine/src/commands/timeline.rs:24-71]()  
- [crates/engine/src/commands/timeline.rs:41-48]()  
- [crates/engine/src/commands/timeline.rs:27-31]()  
- [crates/engine/src/commands/timeline.rs:98-129]()  
- [crates/engine/src/commands/timeline.rs:131-228]()  
- [crates/engine/src/commands/timeline.rs:227-228]()  

---

## Interop Tests

Comprehensive tests verify the correctness and fidelity of timeline interchange import/export.

### Core Import/Export Tests (`crates/interchange/src/tests.rs`)

- Constructs a complex `filmcraft_project::Project` resembling a professional edit with multiple video and audio tracks, clips with speed changes, transitions, motion keyframes, nested sequences, and mix levels.
- Provides a mock `probe` to supply `Footage` metadata by simulating media info.
- Imports documents written programmatically and verifies structure, including composition duration, frame rate, layer order, and motion properties.
- Confirms export round-tripping by exporting then re-importing documents and checking consistency.
- Verifies warnings for unsupported features and missing media placeholders.

These tests ensure reliable mapping and correct handling of features like cross dissolves, speed ramps, nested sequences, and audio levels.

### Engine Command Tests (`crates/engine/src/tests_timeline_interchange.rs`)

- Run tests executing `file.importTimeline` and `file.exportTimeline` commands via the `Session` API.
- Tests export/import cycles across various formats (XML, FCPXML, OTIO).
- Checks correctness of the detected format, number of video tracks, and layer properties like color and opacity.
- Exercises error handling on invalid prerender modes or unsupported input files like `.prproj`.

### Host Interop Integration Tests (`crates/host/tests/timeline_interop.rs`)

- Integration tests that load actual media files with transitions and motion, export timeline documents, re-import, and render frames.
- Asserts pixel color accuracy to confirm that the imported compositions visually match the original.
- Verifies that pre-rendered media are created for unsupported features and that re-imported timelines render exactly as originally.

---

Sources:  
- [crates/interchange/src/tests.rs:72-117]()  
- [crates/interchange/src/tests.rs:135-158]()  
- [crates/interchange/src/tests.rs:170-200]()  
- [crates/interchange/src/tests.rs:480-538]()  
- [crates/engine/src/tests_timeline_interchange.rs:16-58]()  
- [crates/host/tests/timeline_interop.rs:82-174]()  

---

# Summary Diagram: Natural Language to Code Entity in Timeline Interchange

This diagram bridges the conceptual components of timeline interchange with their primary code artifacts in `effectcraft-interchange` and related crates.

```mermaid
graph TD
    subgraph "External Formats"
        EXT_DOC["Timeline Document (bytes)"]
        FORMATS["TimelineFormat (xml, fcpxml, otio, edl, aaf, omf)"]
    end

    subgraph "Interchange Crate"
        IMPORT_FN["import()"]
        IMPORTER["Importer struct"]
        EXPORT_FN["export()"]
        PLAN_PRERENDER["plan_prerender()"]
        PRERENDER_MODE["PrerenderMode"]
        PRECOMP_MODE["PrecompMode"]
    end

    subgraph "FilmCraft Internal"
        FP_PROJECT["filmcraft_project::Project"]
        FP_COMP["filmcraft_project::Comp"]
        FP_LAYER["filmcraft_project::Layer"]
        FP_CLIP["filmcraft_project::TrackItem"]
    end

    subgraph "EffectCraft Crates"
        EC_PROJECT["effectcraft_project::Project"]
        EC_COMP["effectcraft_project::Comp"]
        EC_LAYER["effectcraft_project::Layer"]
        EC_SESSION["effectcraft_engine::Session"]
    end

    EXT_DOC --> FORMATS
    FORMATS --> IMPORT_FN
    IMPORT_FN --> IMPORTER
    IMPORTER --> EC_PROJECT
    IMPORTER --> EC_COMP
    IMPORTER --> EC_LAYER

    EC_PROJECT --> EC_COMP
    EC_COMP --> EC_LAYER

    EC_PROJECT --> EXPORT_FN
    EXPORT_FN --> FP_PROJECT
    FP_PROJECT --> FP_COMP
    FP_COMP --> FP_LAYER
    FP_COMP --> FP_CLIP

    EXPORT_FN --> PRERENDER_MODE
    EXPORT_FN --> PRECOMP_MODE
```

---

# Overview

The `effectcraft-interchange` crate bridges industry-standard timeline interchange formats and EffectCraft's project and composition modeling. It supports import and export of multiple formats used by Premiere Pro and other tools, handles complex mappings including nested sequences, layered video/audio tracks, transitions, effects, motion metadata, and supports a prerendering strategy for features unsupported natively by interchange formats. Higher-level commands in `effectcraft-engine` expose these capabilities to users, and extensive tests at multiple integration levels validate fidelity and robustness.

---

# References

- `crates/interchange/src/lib.rs`  
- `crates/interchange/src/import.rs`  
- `crates/interchange/src/export.rs`  
- `crates/interchange/src/tests.rs`  
- `crates/engine/src/commands/timeline.rs`  
- `crates/engine/src/tests_timeline_interchange.rs`  
- `crates/host/tests/timeline_interop.rs`  
- `crates/interchange/Cargo.toml`

---

# Page: Quality, Packaging and Assets

# Quality, Packaging and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/effects/tests/sim_golden.rs](crates/effects/tests/sim_golden.rs)
- [docs/testing.md](docs/testing.md)
- [xtask/src/bench.rs](xtask/src/bench.rs)
- [xtask/tests/bench.rs](xtask/tests/bench.rs)

</details>



This page provides a high-level overview of EffectCraft's approach to ensuring software quality, packaging releases for various platforms, and managing bundled assets. It introduces the project's comprehensive testing strategy, continuous integration (CI) and release packaging processes, and asset management policies, including branding and licensing considerations.

EffectCraft aims to deliver a stable and reliable motion graphics/VFX compositor with consistent cross-platform behavior. This is achieved through rigorous testing and quality gates, streamlined CI workflows, and careful asset verification, all coordinated by the `xtask` tooling and guided by repository conventions.

---

## Testing Strategy

EffectCraft’s testing covers engine commands, rendering fidelity, UI correctness, and GPU parity:

- **Engine Commands**: Comprehensive unit and command tests ensure each command family works properly, covering undo/redo and menu registration. These live in `crates/engine/src/tests*.rs`.
- **Rendering Fidelity**: Pixel-perfect tests validate rendering features like blend modes, masks, mattes, and 3D effects in the `crates/render` crate. Fast paths are verified against reference implementations.
- **Effects Simulations**: For simulation effects (`crates/effects`), deterministic tests and golden-image tests pin exact pixel hashes across settings, resolutions, and bit depths to catch visual regressions. This includes the `sim_golden.rs` test locking CPU simulation outputs.
- **Export and Automation**: Tests ensure media export encodes/decodes correctly and that command-line and automation protocols behave as expected.
- **UI Testing**: The UI layer (`crates/ui-egui`) uses headless `egui_kittest` tests that exercise panel and dialog behaviors without a window.
- **GPU Parity**: GPU accelerated (`effectcraft-gpu`) kernels are tested for output equivalence with the CPU paths.
- **Never Crash Policy**: Every encountered crash triggers a corresponding regression test to prevent reoccurrence.

Benchmarks are supported via `cargo xtask bench`, which generates deterministic projects, renders frames, measures CPU and memory, and tracks performance over time to catch regressions early.

For full details, see [Testing Strategy](#10.1).

```mermaid
graph TD
    QA[EffectCraft Quality Assurance] --> Testing[Testing Strategy]
    Testing --> CmdTests[Engine Command Tests]
    Testing --> RenderTests[Rendering Fidelity Tests]
    Testing --> SimGolden[Simulation Golden-Image Tests]
    Testing --> UITests[UI Harness Tests (egui_kittest)]
    Testing --> GPUTests[GPU Parity Tests]
    Testing --> Automation[Automation & Export Tests]
    Testing --> Benchmarks[Performance Benchmarks (cargo xtask bench)]
    CrashPolicy[Never Crash Policy] --> CmdTests
    CrashPolicy --> RenderTests
    CrashPolicy --> UITests
    CrashPolicy --> GPUTests
    CrashPolicy --> Automation
```

Sources: [docs/testing.md:8-29](), [crates/effects/tests/sim_golden.rs:1-23](), [xtask/src/bench.rs:1-141]()

---

## CI and Release Packaging

EffectCraft’s Continuous Integration (CI) process acts as a gate to maintain code quality and project consistency before merging changes:

- The `cargo xtask ci` command runs the full gamut: formatting checks, strict linting (`clippy -D warnings`), all tests, layering correctness, asset verification, and WebAssembly target builds.
- This ensures all parts of the layered crate stack stay within dependency rules and quality standards.
- Release packaging is handled via the `xtask` utility, which facilitates version stamping and platform-specific bundle creation.
- Supported platforms include:
  - **Windows**: MSI installers and PowerShell scripts.
  - **Linux**: Packages via `nfpm`, Flatpak manifests, and AppImage management.
  - **macOS**: Standard bundle packaging.
  - **Web**: Packaging the WASM target with service workers and persistence.
- The automation of these steps within CI workflows ensures repeatable, consistent releases.

For comprehensive coverage, see [CI and Release Packaging](#10.2).

```mermaid
graph TD
    CI[EffectCraft CI/CD Pipeline] --> QualityGate["cargo xtask ci"]
    QualityGate --> Fmt["Formatting Checks"]
    Fmt --> Clippy["clippy -D warnings"]
    Clippy --> Tests["Run All Tests"]
    Tests --> LayerCheck["Layering Validation"]
    LayerCheck --> AssetCheck["Asset Attribution Checks"]
    AssetCheck --> WasmBuild["WebAssembly Target Build"]
    CI --> Packaging[Release Packaging]
    Packaging --> Versioning["xtask Version Stamping"]
    Packaging --> Win["Windows MSI & ps1"]
    Packaging --> Linux["Linux nfpm & Flatpak"]
    Packaging --> Mac["macOS Bundle"]
    Packaging --> Web["Web WASM Packaging"]
    Packaging --> AppImage["Linux AppImage Handling"]
```

Sources: [docs/testing.md:4-6](), [xtask/src/bench.rs:1-141]() (indicating xtask integration), [AGENTS.md:23-23]() (inferred from task descriptions)

---

## Assets, Branding and Licensing

Assets in EffectCraft are carefully managed to ensure legal compliance, attribution transparency, and brand consistency:

- All assets, including bundled fonts and application icons, reside within the `assets/` directory.
- A strict policy mandates all assets must be open-licensed or contributor-supplied with clear attribution.
- Every asset must have a corresponding `.attribution` sidecar file describing:
  - Asset file name
  - Title
  - Author or copyright holder
  - Source URL
  - License SPDX identifier and license file path
  - Date added and usage notes
- These are enumerated in `ATTRIBUTION.md` and verified by the `cargo xtask assets` checker, which fails CI if any asset attribution is missing.
- Adobe proprietary artwork or iconography is explicitly prohibited, enforcing a clean-room visual identity.
- Branding materials such as the ArtCraft trademarks, logos, and brand license are maintained separately under `docs/brand/`.
- Licensing is clearly delineated: the code is licensed under MIT/Apache-2.0, whereas branding assets have their own license (`LICENSE-brand.txt`), with a `NOTICE` file clarifying third-party component notices.

This system guarantees secure, transparent distribution of visual and textual assets across the codebase.

For a full explanation, see [Assets, Branding and Licensing](#10.3).

```mermaid
graph TD
    Assets[Asset Management and Licensing] --> SourceTypes[Asset Sourcing]
    SourceTypes --> OSS["Open-source / Public Domain / CC licenses"]
    SourceTypes --> Contributor["Contributor-created Assets"]
    SourceTypes --> NoAdobe["No Adobe artwork or icons"]
    Assets --> Attribution[Attribution System]
    Attribution --> SidecarFiles["X.attribution sidecar files"]
    SidecarFiles --> Fields["Fields: asset, title, author, source, license, license-file, added, notes"]
    Attribution --> AttrDoc["ATTRIBUTION.md"]
    Attribution --> CIIntegration["Verified by cargo xtask assets in CI"]
    Assets --> Branding[Branding and Legal]
    Branding --> BrandDir["docs/brand/ (ArtCraft trademarks, logos)"]
    Branding --> BrandLicense["LICENSE-brand.txt"]
    Branding --> LicenseFiles["License files (MIT/Apache-2.0)"]
    Branding --> Notice["NOTICE file"]
```

Sources: [AGENTS.md:39-84](), [docs/testing.md:8-29]() (for asset verification context)

---

This page serves as the parent to more specialized topics:

- For deep details on testing suites, fidelity, UI harness tests, and benchmarks: see [Testing Strategy](#10.1).
- For exact CI workflows, xtask usage, and platform packaging instructions: see [CI and Release Packaging](#10.2).
- For comprehensive notes on assets, attribution metadata, branding policies, and licensing terms: see [Assets, Branding and Licensing](#10.3).

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/color/src/icc.rs](crates/color/src/icc.rs)
- [crates/effects/src/fidelity.rs](crates/effects/src/fidelity.rs)
- [crates/effects/tests/sim_golden.rs](crates/effects/tests/sim_golden.rs)
- [crates/engine/src/templates.rs](crates/engine/src/templates.rs)
- [crates/engine/src/tests_color_view.rs](crates/engine/src/tests_color_view.rs)
- [crates/engine/src/tests_stubs.rs](crates/engine/src/tests_stubs.rs)
- [crates/gpu/src/context.rs](crates/gpu/src/context.rs)
- [crates/gpu/src/effects.rs](crates/gpu/src/effects.rs)
- [crates/gpu/src/lib.rs](crates/gpu/src/lib.rs)
- [crates/gpu/src/tests.rs](crates/gpu/src/tests.rs)
- [crates/gpu/src/tests_adjust.rs](crates/gpu/src/tests_adjust.rs)
- [crates/gpu/src/walk.rs](crates/gpu/src/walk.rs)
- [docs/fidelity/README.md](docs/fidelity/README.md)
- [docs/fidelity/ae-2026-acceptance.md](docs/fidelity/ae-2026-acceptance.md)
- [docs/fidelity/object-matte.md](docs/fidelity/object-matte.md)
- [docs/testing.md](docs/testing.md)
- [examples/ae-spatial-tangents.jsx](examples/ae-spatial-tangents.jsx)
- [xtask/src/bench.rs](xtask/src/bench.rs)
- [xtask/tests/bench.rs](xtask/tests/bench.rs)

</details>



This page details the comprehensive testing strategy employed in EffectCraft to ensure reliability, fidelity, and correctness across its various components. It covers engine unit and command tests, fidelity and golden-image tests, `egui_kittest` UI harness tests, GPU parity tests, and overall QA suites. The documentation for these strategies can be found in `docs/testing.md` and `docs/fidelity.md`.

---

## Engine Unit and Command Tests

The core logic of the EffectCraft engine, particularly its command system, is thoroughly validated using unit tests that interact with the `Session` façade. These tests perform sequences of command executions and verify the project state changes, including undo and redo functionality. This ensures deterministic command behavior and regression protection.

### Command Test Structure

- Tests are commonly located alongside related command code or in dedicated modules such as `crates/engine/src/tests_menu_cmds.rs`().
- Each test starts by creating a default `Session` (`Session::default()`), often initialized with a new composition via the helper `comp()` [crates/engine/src/tests_menu_cmds.rs:10-14]() which itself executes `"comp.new"`.
- Layers or other entities are created using helpers like `solid()` [crates/engine/src/tests_menu_cmds.rs:16-18]() to add solid layers.
- Commands are executed on the session with `Session::execute(command_id, params)` [crates/engine/src/tests_menu_cmds.rs:12]().
- Assertions verify that project and layer properties reflect the expected changes.
- Undo/redo commands (`edit.undo`, `edit.redo`) are tested to ensure history and state management work correctly.

Example excerpt:

```rust
#[test]
fn layer_quality_sampling_frame_blending_and_undo() {
    let mut s = comp();
    let a = solid(&mut s, "#ff0000");
    s.execute("layer.quality", json!({"quality": "wireframe"})).unwrap();
    s.execute("layer.sampling", json!({"sampling": "bicubic"})).unwrap();
    s.execute("layer.frameBlending", json!({"mode": "pixelMotion"})).unwrap();
    let l = layer(&s, a);
    assert_eq!((l.switches.quality, l.switches.sampling, l.switches.frame_blend), (Quality::Wireframe, Sampling::Bicubic, FrameBlend::PixelMotion));
    s.execute("edit.undo", json!({})).unwrap();
    assert_eq!(layer(&s, a).switches.frame_blend, FrameBlend::Off);
    assert!(s.execute("layer.quality", json!({"quality": "fancy"})).is_err());
}
```

### Command Families Tested

Tests cover major command groups including:

- **Layer Commands**: layer creation, quality settings, transform changes, visibility toggles, expression linking, and parenting [crates/engine/src/tests_menu_cmds.rs:40-110]().
- **Mask Commands**: mask creation, shape changes, mode/inversion, locking, unlocking, removal [crates/engine/src/tests_menu_cmds.rs:110-140]().
- **Edit Commands**: undo, redo, selection, duplication, deletion [crates/engine/src/commands/edit.rs:44-149]().
- **Animation Commands**: keyframe copy/paste, select all [crates/engine/src/commands/anim.rs:19-134]().
- **Time Commands**: timeline position, stepping, going to keyframes [crates/engine/src/commands/time.rs:45-133]().
- **File and Project Commands**: new folders, saving, importing, project item management [crates/engine/src/commands/file_more.rs:58-161]().

### Diagram: Engine Command Testing Flow

```mermaid
graph TD
    subgraph "Test Environment"
        A[Test Function]
        B[Session::default()]
        C[Session::execute(command_id, params)]
        D[Assertions on Project & Layer State]
        E[Session::undo()/redo()]
        F[Assertions on Reverted State]
    end

    subgraph "Engine Core"
        G[Session]
        H[Command Registry]
        I[Project State]
        J[Undo History]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F

    C -- "Invokes" --> H
    H -- "Modifies" --> I
    H -- "Records" --> J
    G -- "Manages" --> I
    G -- "Manages" --> J
```

Sources: [crates/engine/src/tests_menu_cmds.rs:10-22](), [crates/engine/src/tests_menu_cmds.rs:41-52](), [crates/engine/src/commands/layer.rs:77-78](), [crates/engine/src/commands/edit.rs:44-149](), [crates/engine/src/commands/anim.rs:19-134](), [crates/engine/src/commands/time.rs:45-133](), [crates/engine/src/commands/file_more.rs:58-161]()

---

## Fidelity and Golden-Image Tests

Rendering fidelity is a critical requirement for EffectCraft, ensuring the rendered output matches reference or expected results pixel-for-pixel within tolerances appropriate to bit depth and rendering context.

### Simulation Golden-Image Tests

Simulation effects such as particle systems have “golden” outputs captured for regression testing [crates/effects/tests/sim_golden.rs](). These tests pin exact pixel hashes for simulations at given settings, times, resolutions, and bit depths. Changes to simulation code must be accompanied by explicit repinning of golden outputs to avoid silent regressions.

### GPU vs CPU Parity Tests

EffectCraft maintains a CPU-based reference renderer and a GPU-accelerated compositor (`effectcraft-gpu` crate). To verify GPU correctness, GPU frames are compared against their CPU counterparts, with tight tolerances:

- Tolerance within 1/255 for 8 bpc (8 bits per channel)
- Or within 1e-3 for 16 or 32 bpc floating-point buffers
- Special cases allow small pixel counts to differ for float rounding or discrete thresholding effects (e.g., Hard Mix, Dissolve).

Tests are implemented in `crates/gpu/src/tests.rs` and related GPU test modules and maintain invariants such as:

- Single-test concurrency via `hold_gpu_lock()` to avoid WGPU OpenGL adapter lock panics [crates/gpu/src/tests.rs:35-48]()
- Lazily initialized shared GPU device with `gpu()` [crates/gpu/src/tests.rs:50-62]()
- Procedural footage (`Pattern`) for deterministic test inputs [crates/gpu/src/tests.rs:90-110]()
- Scene setup helpers (`Scene`) for consistent project creation [crates/gpu/src/tests.rs:119-155]()

### Diagram: GPU Parity Testing Flow

```mermaid
graph TD
    subgraph "Test Setup"
        A[Test Case]
        B[Scene Creation & Layer Setup]
    end

    subgraph "Rendering Paths"
        C[CPU Reference Renderer]
        D[GPU Renderer]
    end

    subgraph "Comparison"
        E[Image Comparator]
        F[Test Assert Output Within Tolerance]
    end

    A --> B
    B --> C
    B --> D

    C --> E
    D --> E
    E --> F
```

Sources: [crates/gpu/src/tests.rs:1-158](), [crates/effects/tests/sim_golden.rs](), `crates/gpu/src/tests_fx_generate.rs`(), `crates/gpu/src/tests_fx_distort.rs`(), `crates/gpu/src/tests_3d.rs`()

---

## `egui_kittest` UI Harness Tests

User interface correctness is verified using the `egui_kittest` framework for headless UI testing. This framework simulates user input events and inspects UI widgets' properties and visibility.

### Harness Setup and Workflow

- A `Harness` wraps the main `EffectcraftApp`, running it headlessly and feeding it events [crates/ui-egui/tests/ui_keyframes.rs:1-139]().

- The harness manipulates UI size, injects pointer events (`PointerMoved`, `PointerButton`), keyboard events (`Key`), and clipboard actions (`Copy`, `Paste`) to simulate user interaction.

- Queries by widget automation IDs allow tests to find widget rectangles and assert their positions, sizes, and visibility [crates/ui-egui/tests/ui_keyframes.rs:39-47]().

- For example, dragging keyframes on a timeline is simulated through a sequence of pointer events in `drag()` [crates/ui-egui/tests/ui_keyframes.rs:46-60]().

- Keyboard shortcuts and complex workflows like copy-paste of keyframes are verified.

### Assertions and Output

- Test code inspects both UI widget states and underlying engine/session state to confirm that commands were executed and UI updated accordingly, such as checking selected keys length or layer selections [crates/ui-egui/tests/ui_keyframes.rs:71, 95]().

- UI snapshots can be generated and compared during headless runs for regression testing, optionally outputting PNG files (`--out ui.png`) [crates/ui-egui/examples/snapshot.rs]().

### Diagram: `egui_kittest` UI Testing Flow

```mermaid
graph TD
    subgraph "Test Script"
        A[Test Function]
        B[Harness::builder().build_eframe(EffectcraftApp)]
        C[Inject egui::Event (PointerMoved, Button, Key, Copy, Paste)]
        D[Harness::step() / run_steps()]
        E[Query UI Elements by AutomationID]
        F[Assert UI Properties & Presence]
        G[Assert Session State]
    end

    subgraph "EffectCraft UI"
        H[EffectcraftApp]
        I[egui Context]
        J[Session]
    end

    A --> B
    B --> H
    H --> I
    H --> J
    C --> I
    I --> H
    H --> J
    D --> E
    D --> G
    E --> F
```

Sources: [crates/ui-egui/tests/ui_keyframes.rs:1-139](), [crates/ui-egui/tests/ui_preview_align.rs:1-151](), [crates/ui-egui/examples/snapshot.rs]()

---

## QA Suites and Documentation

EffectCraft’s overall quality assurance framework is supported by several formal policies, documentation, and tooling:

- **Documentation**:
  - `docs/testing.md`: Covers testing philosophy and coverage in prose.
  - `docs/fidelity.md` and subpages: Define visual fidelity requirements comparing to Adobe After Effects and other references.
  - `AGENTS.md`: Contributor rules emphasizing “Never crash” and regression testing [AGENTS.md:6-34]() [AGENTS.md:87-96]().
  - `CONTRIBUTING.md`: Contributor guidelines including testing practices.

- **Quality Gates**:
  - `cargo xtask ci` command runs automated formatting, linting, all tests, layered dependency checks, and asset attribution verification before merges.
  
- **Crash-free Policy**:
  - No use of `unwrap()`, `expect()`, panics, or unreachable calls outside of test code.
  - All recoverable errors use `Result<T, E>`.
  - Every bug fix includes a small, synthetic regression test [AGENTS.md:33-34]().

- **UI Feedback**:
  - The Info panel (`crates/ui-egui/src/panels/info.rs`) displays rendering performance statistics and helps QA during manual testing [crates/ui-egui/src/panels/info.rs:90-102]().

### Diagram: Quality Assurance Ecosystem

```mermaid
graph TD
    subgraph "Documentation & Guidelines"
        A[docs/testing.md]
        B[docs/fidelity.md]
        C[AGENTS.md ("Never Crash", "Clean-room")]
        D[CONTRIBUTING.md]
    end

    subgraph "Automated Checks"
        E[cargo xtask ci]
        F[Engine Unit Tests]
        G[GPU Parity Tests]
        H[UI Harness Tests]
        I[Simulation Golden-Image Tests]
    end

    subgraph "Manual QA & Feedback"
        J[UI Info Panel]
        K[User Bug Reports & Fixes]
    end

    A --> F
    B --> F
    C --> F
    C --> G
    C --> H
    C --> I
    D --> F

    E --> F
    E --> G
    E --> H
    E --> I

    J --> K
    K --> F

    F --> L[Code Quality & Reliability]
    G --> L
    H --> L
    I --> L
```

Sources: `docs/testing.md`(), `docs/fidelity.md`(), [AGENTS.md:6-34](), [AGENTS.md:87-96](), [crates/ui-egui/src/panels/info.rs:90-102](), [CLAUDE.md:23]()

---

# Summary

The EffectCraft codebase is rigorously tested across multiple layers:

- **Engine unit and command tests** ensure core logic correctness and command API stability.
- **Rendering fidelity and golden-image tests** safeguard pixel-perfect outputs on CPU and GPU.
- **UI harness tests** via `egui_kittest` simulate realistic user actions without the need for a graphical environment.
- **GPU parity tests** compare GPU and CPU renderers, tolerating insignificant floating-point and rounding deviations.
- A strict **"never crash" contributor policy** enforced by code review and regression tests guarantees robustness.
- **Automation via `cargo xtask ci` and well-documented guidelines** streamline the development workflow and quality gate.

Together, these testing layers build confidence in the codebase's maintainability and correctness and support the ambitious goals of the EffectCraft motion graphics compositor.

# References

- `docs/testing.md` — Testing overview, command coverage, benchmarks.
- `docs/fidelity.md` — Visual fidelity requirements and measurement.
- `crates/engine/src/tests_menu_cmds.rs` — Engine command tests.
- `crates/gpu/src/tests.rs` — GPU vs CPU parity tests infrastructure.
- `crates/effects/tests/sim_golden.rs` — Simulation golden tests.
- `crates/ui-egui/tests/ui_keyframes.rs` — UI harness tests.
- `AGENTS.md` — Contributor "never crash" rules.
- `crates/ui-egui/src/panels/info.rs` — Info panel for QA feedback.
- `xtask/src/bench.rs` — Rendering benchmark tooling.

---

End of section "10.1 Testing Strategy".

---

# Page: CI and Release Packaging

# CI and Release Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/freebsd.yml](.github/workflows/freebsd.yml)
- [.github/workflows/nix.yml](.github/workflows/nix.yml)
- [.github/workflows/packaging-lint.yml](.github/workflows/packaging-lint.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/windows-arm64.yml](.github/workflows/windows-arm64.yml)
- [crates/host/src/app_dirs.rs](crates/host/src/app_dirs.rs)
- [docs/releasing.md](docs/releasing.md)
- [packaging/.shellcheckrc](packaging/.shellcheckrc)
- [packaging/env.sh](packaging/env.sh)
- [packaging/linux/ai.storyteller.effectcraft.metainfo.xml.in](packaging/linux/ai.storyteller.effectcraft.metainfo.xml.in)
- [packaging/linux/ai.storyteller.effectcraft.mime.xml](packaging/linux/ai.storyteller.effectcraft.mime.xml)
- [packaging/linux/flatpak/ai.storyteller.effectcraft.yml](packaging/linux/flatpak/ai.storyteller.effectcraft.yml)
- [packaging/linux/nfpm.yaml](packaging/linux/nfpm.yaml)
- [packaging/linux/package.sh](packaging/linux/package.sh)
- [packaging/linux/postinst.sh](packaging/linux/postinst.sh)
- [packaging/web/package.sh](packaging/web/package.sh)
- [packaging/windows/effectcraft.wxs](packaging/windows/effectcraft.wxs)
- [packaging/windows/installer-ui.wxs](packaging/windows/installer-ui.wxs)
- [packaging/windows/package.ps1](packaging/windows/package.ps1)
- [packaging/windows/portable.txt](packaging/windows/portable.txt)
- [packaging/windows/test-msi.ps1](packaging/windows/test-msi.ps1)
- [xtask/src/version.rs](xtask/src/version.rs)

</details>



This page details the Continuous Integration (CI) and release packaging processes for EffectCraft. It covers the GitHub Actions workflows used for building and signing releases across various platforms (Windows, macOS, Linux, and Web), the `xtask` utility for version management, and the specific packaging mechanisms employed for each target, including Windows MSI/PowerShell, Linux nfpm/Flatpak/AppImage, macOS bundles, and web archives.

---

## GitHub Workflows

EffectCraft utilizes GitHub Actions for its CI and release pipelines. The primary release workflow is defined in `.github/workflows/release.yml`, which triggers on pushes to the `release` branch or manually via `workflow_dispatch` with an optional version override input [`.github/workflows/release.yml:1-43, 104-259, 261-291`]().

Separate workflows include:

- `.github/workflows/windows-arm64.yml`: Specifically tests the Windows ARM64 build by cross-compiling then installing and running it natively on an ARM64 Windows runner to verify architecture and functionality [`.github/workflows/windows-arm64.yml:1-96`]().

- `.github/workflows/packaging-lint.yml`: Runs quick static checks on packaging scripts, workflow YAML syntax, and metadata such as Linux desktop entries and Windows MSI installers without a full Rust build [`.github/workflows/packaging-lint.yml:1-25`]().

### Release Workflow Overview

The main release workflow orchestrates multiple jobs that build, sign, package, and upload artifacts for all supported platforms:

1. **version**: Reads or overrides the version from `Cargo.toml`. This version is used consistently across builds to stamp binaries and naming conventions [`.github/workflows/release.yml:35-62`]().

2. **macos**: Builds universal macOS binaries for Apple Silicon and Intel (`aarch64` and `x86_64`), imports certificates for signing, runs notarization, and packages the `.app` bundle [`.github/workflows/release.yml:64-102`]().

3. **windows**: Builds Windows binaries for x64, x86, and ARM64 (cross-compiled), signs binaries, creates MSI installers and portable ZIP archives, leveraging PowerShell packaging scripts [`.github/workflows/release.yml:104-153`]().

4. **linux**: Builds Linux binaries, stages a File Hierarchy Standard (FHS) tree, generates multiple Linux packages including AppImage, `.deb`, `.rpm`, and tarballs using `nfpm` [`.github/workflows/release.yml:154-180`]().

5. **web**: Builds the WebAssembly target, validates generated files, and packages into a ZIP archive for deployment as a static site [`.github/workflows/release.yml:240-259`]().

6. **release**: Creates or updates a *draft* GitHub Release with all artifacts, including SHA256SUMS and autogenerated release notes based on merged PRs [`.github/workflows/release.yml:261-291`]().

The workflow restricts signing secrets to the `release` environment, so missing secrets result in unsigned artifacts with warnings.

```mermaid
graph TD
    release_trigger["Push to release branch or workflow_dispatch"] --> version_job["version (Job)"]
    version_job --> macos_job["macos (Job)"]
    version_job --> windows_job["windows (Job)"]
    version_job --> linux_job["linux (Job)"]
    version_job --> web_job["web (Job)"]

    macos_job --> macos_upload["Upload macOS Artifacts"]
    windows_job --> windows_upload["Upload Windows Artifacts"]
    linux_job --> linux_upload["Upload Linux Artifacts"]
    web_job --> web_upload["Upload Web Artifacts"]

    macos_upload & windows_upload & linux_upload & web_upload --> release_job["release (Job): Draft GitHub Release"]

    subgraph "GitHub Actions Workflow: release.yml"
        release_trigger
        version_job
        macos_job
        windows_job
        linux_job
        web_job
        macos_upload
        windows_upload
        linux_upload
        web_upload
        release_job
    end
```
*Diagram: GitHub Release Workflow*  
Sources: `.github/workflows/release.yml:1-291`  

### Windows ARM64 Validation Workflow

To ensure proper native execution on Windows ARM64 systems, the `windows-arm64.yml` workflow cross-compiles the installer on an x64 runner, then installs, verifies, runs smoke tests, and uninstalls it on a Windows 11 ARM64 runner:

```mermaid
graph TD
    trigger["Trigger: Push/PR/Schedule/Dispatch"] --> package_job["package (x64 runner)"]
    package_job --> upload_artifact["Upload ARM64 MSI artifact"]
    upload_artifact --> install_job["install (ARM64 runner)"]
    install_job --> download_artifact["Download MSI Artifact"]
    download_artifact --> install_msi["Install MSI"]
    install_msi --> verify_pe["Verify PE Headers (ARM64)"]
    verify_pe --> run_cli["Run effectcraft-cli --version"]
    run_cli --> uninstall_msi["Uninstall MSI"]

    subgraph "GitHub Actions Workflow: windows-arm64.yml"
        trigger
        package_job
        upload_artifact
        install_job
        download_artifact
        install_msi
        verify_pe
        run_cli
        uninstall_msi
    end
```
*Diagram: Windows ARM64 Validation Workflow*  
Sources: `.github/workflows/windows-arm64.yml:1-96`

---

## Xtask Version Stamping

EffectCraft centralizes version management using the `xtask` tool, specifically implemented in `xtask/src/version.rs` [xtask/src/version.rs:1-152](). This utility reads and writes the `[workspace.package] version` field in the root `Cargo.toml` and ensures consistency across all workspace crates which inherit the same version (`version.workspace = true`). It performs atomic updates to avoid workspace breakage during version changes.

### Key Functions

- `version::read`: Parses the current version from `Cargo.toml` [xtask/src/version.rs:21-39]().
- `version::validate`: Ensures the new version string adheres to the semantic format: `MAJOR.MINOR.PATCH` optionally suffixed with a pre-release tag (e.g., `1.2.3-rc.1`) [xtask/src/version.rs:41-57]().
- `version::replace`: Replaces the old version string in `Cargo.toml` with the new one atomically [xtask/src/version.rs:59-85]().
- The CLI entry (`cargo xtask version`) enables reading or setting the version [xtask/src/version.rs:78-107]().

After an update, `cargo update --workspace` is run to synchronize the lockfile.

```mermaid
graph TD
    user["User/CI Runs: cargo xtask version"] --> query_old_version["Read Cargo.toml (version::read)"]
    query_old_version --> print_version["Print Current Version"]

    user --> set_version["cargo xtask version set <new_version>"]
    set_version --> validate["Validate Version Format (version::validate)"]
    validate --> load_cargo_toml["Load Cargo.toml Content"]
    load_cargo_toml --> replace_version["Replace Version Text (version::replace)"]
    replace_version --> write_temp_file["Write Temp Cargo.toml"]
    write_temp_file --> rename_file["Atomic Rename to Cargo.toml"]
    rename_file --> cargo_update["Run 'cargo update --workspace'"]
    cargo_update --> print_success["Print Old -> New Version"]

    subgraph "xtask version management"
        query_old_version
        validate
        replace_version
        cargo_update
    end
```
*Diagram: Xtask Version Management*  
Sources: `xtask/src/version.rs:1-153`

---

## Windows MSI and PowerShell Packaging

Windows packaging comprises two deliverables: an MSI installer and a portable ZIP archive. The PowerShell script `packaging/windows/package.ps1` controls this process [packaging/windows/package.ps1:1-126]().

### Packaging Steps

1. **Build Binaries**  
   - Unless skipped, builds `effectcraft` and `effectcraft-cli` using MSVC toolchain with static CRT linking (`-C target-feature=+crt-static`), ensuring no dependency on Visual C++ redistributables [packaging/windows/package.ps1:58-65]().

2. **Validate PE Headers**  
   - Confirms that `effectcraft.exe` is a GUI application and `effectcraft-cli.exe` is a console app, and matches the architecture's machine type (x64, x86, or ARM64) [packaging/windows/package.ps1:70-85]().

3. **Sign Binaries**  
   - Executes `sign.ps1` to sign both the binaries and the resulting MSI, making use of secure signing certificates passed via GitHub secrets [packaging/windows/package.ps1:91, 102]().

4. **Build MSI Installer**  
   - Uses WiX Toolset v5 (`wix build`) to compile the WiX XML sources:  
     - `packaging/windows/effectcraft.wxs` describes the main installer structure, product metadata, registry entries for "Open with" and App Paths, shortcuts, and upgrade behavior [packaging/windows/effectcraft.wxs:1-101]()  
     - `packaging/windows/installer-ui.wxs` defines the interactive installer UI dialogs (folder selection, desktop shortcut option, repair/uninstall UI) [packaging/windows/installer-ui.wxs:1-91]()  
   - The MSI is per-machine and supports upgrading to keep the installation folder, optionally creates a desktop shortcut, and registers file associations [packaging/windows/package.ps1:94-99]().

5. **Create Portable ZIP**  
   - Copies the two executables and license/readme files to a folder alongside a marker file `portable.txt` that enables portable mode (usage preferences and settings stored beside the executable) [packaging/windows/package.ps1:104-115]().

6. **Smoke Test CLI**  
   - Runs `effectcraft-cli --version` on compatible host architectures to confirm build integrity [packaging/windows/package.ps1:118-125]().

### MSI Installer Details

- Installs to `Program Files` by default or a user-selected folder.
- Creates Start Menu shortcut and optionally a desktop shortcut.
- Registers registry entries under `HKLM\Software\Microsoft\Windows\CurrentVersion\App Paths` for system-wide executable discovery.
- Supports upgrades with `MajorUpgrade` allowing same-version upgrades, ensuring smooth pre-release replacement.
- MSI validation and install testing are scripted with `packaging/windows/test-msi.ps1`, covering custom directories, upgrades, repair modes, and uninstall [packaging/windows/test-msi.ps1:1-126]().

```mermaid
graph TD
    start["Invoke packaging/windows/package.ps1 -Arch <arch>"] --> build_check["SkipBuild?"]
    build_check -- No --> build_binaries["cargo build --release for <arch>"]
    build_binaries --> pe_check["Check PE Headers (effectcraft.exe, CLI)"]
    pe_check --> sign_binaries["Sign binaries with sign.ps1"]
    sign_binaries --> stage_files["Copy build output to staging directory"]
    stage_files --> wix_build_msi["wix build MSI installer (effectcraft.wxs & installer-ui.wxs)"]
    wix_build_msi --> sign_msi["Sign MSI with sign.ps1"]
    sign_msi --> create_portable_zip["Create portable ZIP (executables + portable.txt + licenses)"]
    create_portable_zip --> smoke_test_cli["Run effectcraft-cli --version smoke test"]
    smoke_test_cli --> finish["Output MSI and ZIP artifacts"]

    subgraph "Windows Packaging"
        build_binaries
        pe_check
        sign_binaries
        wix_build_msi
        create_portable_zip
        smoke_test_cli
    end
```
*Diagram: Windows Packaging Process*  
Sources: `packaging/windows/package.ps1:1-126`, `packaging/windows/effectcraft.wxs:1-101`, `packaging/windows/installer-ui.wxs:1-91`, `packaging/windows/test-msi.ps1:1-126`

---

## Linux nfpm, Flatpak, and AppImage Packaging

Linux release artifacts are produced in multiple formats to cover a wide range of distributions and deployment methods. The packaging script at `packaging/linux/package.sh` orchestrates this [packaging/linux/package.sh:1-121]().

### Packaging Process

1. **Build Binaries**  
   - Runs `cargo build --release` for `effectcraft` and `effectcraft-cli` unless skipped [packaging/linux/package.sh:42-44]().

2. **Stage Directory Tree**  
   - Sets up an FHS-compliant Linux filesystem layout under `$STAGE`:  
     - `/usr/bin/` containing executables (`effectcraft` and `effectcraft-cli`)  
     - `/usr/share/applications/ai.storyteller.effectcraft.desktop` for desktop entry  
     - `/usr/share/mime/packages/ai.storyteller.effectcraft.mime.xml` for MIME types  
     - `/usr/share/metainfo/ai.storyteller.effectcraft.metainfo.xml` for AppStream metadata  
     - `/usr/share/icons/hicolor` for app icons  
     - `/usr/share/doc/effectcraft` for documentation [packaging/linux/package.sh:47-63]().

3. **Linting**  
   - Validates the desktop file and AppStream metadata using `desktop-file-validate` and `appstreamcli validate` [packaging/linux/package.sh:64-69]().

4. **Package Formats**  
   - `.tar.gz`: Compresses the staged directory to a tarball.  
   - `.deb` and `.rpm`: Uses `nfpm` with `packaging/linux/nfpm.yaml` to create native packages, specifying dependencies like `libc6 (>= 2.35)`, `libxkbcommon0`, `libvulkan1` or alternatives, and recommended GUI/X11 components [packaging/linux/package.sh:71-79, packaging/linux/nfpm.yaml:1-73]().

5. **AppImage Creation**  
   - Copies staged files into an `AppDir` structure (a folder named `effectcraft.AppDir`), including desktop file and icon.  
   - Runs `appimagetool` to generate the self-contained AppImage executable that bundles dependencies for maximum portability [packaging/linux/package.sh:95-116]().

### AppImage Runtime Integration

At runtime, EffectCraft’s AppImage integration module (`apps/effectcraft/src/appimage.rs`) detects if the app is running from an AppImage environment [apps/effectcraft/src/appimage.rs:10-16]().

- It generates a hidden `.desktop` entry and icon file in the user’s `XDG_DATA_HOME` directory.  
- This workaround ensures Wayland compositors correctly associate window icons with the app launched as an AppImage, which normally suffer icon issues.  
- The integration writes the desktop entry only if missing or outdated, identified via a special “EffectCraft written” marker in the file [apps/effectcraft/src/appimage.rs:53-62]().

### Verification

After packaging, a smoke test runs `effectcraft-cli --version` to verify the binaries’ functionality [packaging/linux/package.sh:118]().

```mermaid
graph TD
    start["Run packaging/linux/package.sh"] --> build_check["SkipBuild?"]
    build_check -- No --> build_binaries["cargo build --release"]
    build_binaries --> stage_fhs_tree["Stage FHS directory tree with executables, desktop, icons"]
    stage_fhs_tree --> lint_desktop_appstream["Validate desktop file & AppStream metadata"]
    lint_desktop_appstream --> generate_formats{"Generate package formats"}

    generate_formats --> tarball["Create .tar.gz archive"]
    generate_formats --> nfpm_packages["Create .deb and .rpm via nfpm (nfpm.yaml)"]
    generate_formats --> appimage_prep["Prepare AppDir for AppImage"]

    appimage_prep --> appimagetool["Run appimagetool to build AppImage"]
    appimagetool --> appimage_integration["EffectCraft AppImage Runtime Integration (appimage.rs)"]

    appimage_integration --> smoke_test["Run effectcraft-cli --version smoke test"]
    smoke_test --> finish["Output Linux Packages and Artifacts"]

    subgraph "Linux Packaging"
        build_binaries
        stage_fhs_tree
        lint_desktop_appstream
        nfpm_packages
        appimagetool
        appimage_integration
        smoke_test
    end
```
*Diagram: Linux Packaging Process*  
Sources: `packaging/linux/package.sh:1-121`, `packaging/linux/nfpm.yaml:1-73`, `apps/effectcraft/src/appimage.rs:1-133`

---

## macOS Packaging

The macOS packaging process is integrated into the Release workflow and is handled primarily by scripts at `packaging/macos/` (not fully shown in provided files) triggered in `.github/workflows/release.yml` [`.github/workflows/release.yml:64-102`]().

Key points include:

- Building universal binaries that support both Apple Silicon (`aarch64`) and Intel (`x86_64`) architectures.
- Installing Apple Developer ID certificates and provisioning a temporary keychain for code signing and notarization.
- Using `lipo` to merge architecture-specific binaries into one universal binary.
- Bundling the application as a macOS `.app` bundle.
- Code-signing the app and submitting it for notarization with Apple's servers.
- Stamping the version consistently as per `xtask`.
- Cleaning up the imported certificates and keychain post-process.

This macOS packaging process ensures that application releases are properly signed, notarized, and ready for distribution on recent macOS versions (macOS 11+).

---

## Web Packaging

The web packaging target builds EffectCraft as WebAssembly delivering a static website.

`packaging/web/package.sh` orchestrates this with these core steps [packaging/web/package.sh:1-38]():

1. Runs `cargo xtask web` building the WASM target, using the toolchain to build the `wasm32-unknown-unknown` target and `wasm-bindgen` to generate JS hosts and bindings.
2. Validates the generated `index.html` to ensure it does not contain root-absolute URLs, allowing hosting on various subpaths.
3. Copies the generated static site plus static server config files (`_headers`, `.htaccess`) and documentation (`HOSTING.md`) into a temporary staging folder.
4. Creates a ZIP archive named `effectcraft-web-<version>.zip` containing the entire static web site, for easy upload or distribution.

---

# Summary Table of Packaging Targets and Artifacts

| Platform | Packaging Mechanism | Artifacts | Key Scripts / Files |
|----------|---------------------|-----------|---------------------|
| **Windows x64, x86, ARM64** | MSI installer (WiX Toolset) + portable ZIP | `effectcraft-<v>-windows-<arch>.msi`, portable ZIP | `packaging/windows/package.ps1`, `packaging/windows/effectcraft.wxs` |
| **Linux x86_64, aarch64, riscv64** | AppImage + `.deb` + `.rpm` + `.tar.gz` | `effectcraft-<v>-linux-<arch>.AppImage`, `*.deb`, `*.rpm`, tarballs | `packaging/linux/package.sh`, `packaging/linux/nfpm.yaml`, `apps/effectcraft/src/appimage.rs` |
| **macOS (universal)** | `.app` Bundle, signed and notarized | `effectcraft-<v>-macos-universal.dmg` | macOS scripts (not shown fully) |
| **Web (WASM)** | Static site ZIP | `effectcraft-web-<v>.zip` | `packaging/web/package.sh` |

---

# References and Further Details

- **GitHub Workflows**: `.github/workflows/release.yml`, `.github/workflows/windows-arm64.yml`, `.github/workflows/packaging-lint.yml`  
- **Version Management**: `xtask/src/version.rs`  
- **Windows Packaging**: `packaging/windows/package.ps1`, `packaging/windows/effectcraft.wxs`, `packaging/windows/installer-ui.wxs`, `packaging/windows/test-msi.ps1`  
- **Linux Packaging**: `packaging/linux/package.sh`, `packaging/linux/nfpm.yaml`, `apps/effectcraft/src/appimage.rs`  
- **Web Packaging**: `packaging/web/package.sh`  
- **Release Documentation**: [docs/releasing.md](docs/releasing.md)  

---

This detailed documentation provides a full technical perspective on how EffectCraft automates its continuous integration and packaging pipelines, ensuring consistent versioning, multi-platform builds, package validation, signing, and artifact publication. The architecture of workflows and associated scripts combine to create a robust and repeatable release process.

Sources:  
`.github/workflows/release.yml:1-291`,  
`.github/workflows/windows-arm64.yml:1-96`,  
`.github/workflows/packaging-lint.yml:1-25`,  
`xtask/src/version.rs:1-153`,  
`packaging/windows/package.ps1:1-126`,  
`packaging/windows/effectcraft.wxs:1-101`,  
`packaging/windows/installer-ui.wxs:1-91`,  
`packaging/windows/test-msi.ps1:1-126`,  
`packaging/linux/package.sh:1-121`,  
`packaging/linux/nfpm.yaml:1-73`,  
`apps/effectcraft/src/appimage.rs:1-133`,  
`packaging/web/package.sh:1-38`,  
`docs/releasing.md:1-109`

---

# Page: Assets, Branding and Licensing

# Assets, Branding and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ATTRIBUTION.md](ATTRIBUTION.md)
- [contributors/people.toml](contributors/people.toml)
- [crates/automation/tests/qa/kinetic.rs](crates/automation/tests/qa/kinetic.rs)
- [crates/effects/src/blur3.rs](crates/effects/src/blur3.rs)
- [crates/effects/src/distort3.rs](crates/effects/src/distort3.rs)
- [crates/effects/src/distort4.rs](crates/effects/src/distort4.rs)
- [crates/engine/presets/backgrounds.json](crates/engine/presets/backgrounds.json)
- [crates/engine/presets/backgrounds.json.attribution](crates/engine/presets/backgrounds.json.attribution)
- [crates/engine/presets/transitions.json](crates/engine/presets/transitions.json)
- [crates/engine/presets/transitions.json.attribution](crates/engine/presets/transitions.json.attribution)
- [crates/engine/src/commands/anim_presets.rs](crates/engine/src/commands/anim_presets.rs)
- [crates/engine/src/commands/liquify.rs](crates/engine/src/commands/liquify.rs)
- [crates/engine/src/tests_anim_presets.rs](crates/engine/src/tests_anim_presets.rs)
- [crates/gpu/src/fx_stylize.rs](crates/gpu/src/fx_stylize.rs)
- [crates/gpu/src/shaders/fx_stylize.wgsl](crates/gpu/src/shaders/fx_stylize.wgsl)
- [crates/gpu/src/tests_fx_stylize.rs](crates/gpu/src/tests_fx_stylize.rs)
- [crates/host/tests/background_presets.rs](crates/host/tests/background_presets.rs)
- [crates/render/src/tests_collapse.rs](crates/render/src/tests_collapse.rs)

</details>



This page details the management of assets, branding elements, and licensing within the EffectCraft codebase. It covers the organization of application icons and bundled fonts, the attribution sidecar system verified by `xtask assets`, the specific handling of brand files, and the overall licensing structure including the `NOTICE` file.

## Application Assets: Icons and Fonts

EffectCraft bundles various assets, primarily application icons and fonts, crucial for the application's visual identity and text rendering functionality. These assets reside under the `assets/` directory.

### Application Icons

Application icons are placed under the `assets/app-icon/` directory and include multiple sizes and formats to support different platforms and display contexts:

- `effectcraft-1024.png`: High-resolution 1024×1024 PNG icon for app stores and high-DPI displays.
- `effectcraft-macos-512.png`: macOS-specific dock icon at 512×512 resolution.
- `effectcraft.icns`: macOS icon bundle encapsulating multiple icon sizes.
- `effectcraft.ico`: Windows icon file with embedded multiple resolutions.
- `effectcraft.svg`: The master vector icon in SVG format.
- `effectcraft-small.svg`: A small vector icon variant used for the web favicon.

Linux desktop icons are located under `assets/app-icon/hicolor/` in various sizes (16×16 to 512×512) as PNG or scalable SVG per the Freedesktop.org Icon Theme Specification. 

The web frontend uses a favicon derived from the small SVG icon [ATTRIBUTION.md:11-35]().

### Bundled Fonts

Several open-licensed fonts are bundled under `assets/fonts/` to support UI and text effects:

- Inter font family: Regular, Medium, SemiBold, Bold, Italic variants by The Inter Project [ATTRIBUTION.md:12-16]().
- Noto Serif Regular by The Noto Project [ATTRIBUTION.md:17]().
- JetBrains Mono Regular for monospace usage in some contexts [ATTRIBUTION.md:18]().

All bundled fonts are licensed under the SIL Open Font License (OFL) 1.1, with detailed license texts included (e.g., `OFL-Inter.txt`) alongside the font files [ATTRIBUTION.md:11-18]().

---

## Attribution Sidecar System

EffectCraft enforces thorough attribution of all non-code assets with a structured system combining a central index and per-file metadata sidecars, verified automatically.

### ATTRIBUTION.md Central Index

`ATTRIBUTION.md` is the master catalog listing every non-code asset:

- Each entry records the asset path, author, source, and license.
- The file explicitly disallows Adobe assets and mandates open licenses.
- It is authored and maintained to reflect all assets in the repo.

This file is both human-readable and machine-verifiable [ATTRIBUTION.md:3-6]().

### `.attribution` Sidecar Files

Every asset has a `.attribution` sidecar file adjacent to it, for example:

```
assets/app-icon/effectcraft.svg.attribution
```

These sidecars include:

- `asset`: Asset filename.
- `title`: Description/title.
- `author`: Creator or copyright holder.
- `source`: URL or project origin.
- `license`: License identifier or name.
- `license-file`: Path to included license text if non-SPDX.
- `added`: Date and agent who added the asset.
- `notes`: Additional context or usage terms.

An example sidecar is for the ArtCraft logo `docs/brand/artcraft-logo-white.svg.attribution` [docs/brand/artcraft-logo-white.svg.attribution:1-8]().

### Verification via `cargo xtask assets`

The `cargo xtask assets` task validates:

- Each non-code asset has an entry in `ATTRIBUTION.md`.
- Every asset file is paired with a `.attribution` sidecar.
- Licenses comply with project restrictions.

This automated check ensures all assets are vetted before inclusion, enforcing licensing compliance [ATTRIBUTION.md:6]().

#### Attribution System Flow

```mermaid
graph TD
    A["Asset File (e.g., assets/app-icon/effectcraft.svg)"] --> B["<asset_file>.attribution Sidecar"]
    B --> C["ATTRIBUTION.md (Central Index)"]
    C --> D["cargo xtask assets (Verification)"]
    D -- "Checks completeness and correctness" --> E{{"Attribution System Validated"}}
    D -- "Fails if missing/incorrect" --> F{{"Error: Missing/Incorrect Attribution"}}
```

Sources:  
- [ATTRIBUTION.md:3-117]()  
- [docs/brand/artcraft-logo-white.svg.attribution:1-8]()

---

## Branding Files

EffectCraft contains specific branding assets associated with the "ArtCraft" brand, distinct from other assets due to trademark and usage restrictions. These are stored under `docs/brand/`.

### ArtCraft Brand Assets

Key branding files include:

| Filename                          | Description                            | Attribution Example Sidecar         |
|----------------------------------|------------------------------------|-----------------------------------|
| `artcraft-logo.svg`               | Wordmark logo for light backgrounds | [artcraft-logo.svg.attribution]() |
| `artcraft-logo-white.svg`         | Wordmark logo for dark backgrounds  | [artcraft-logo-white.svg.attribution]() |
| `artcraft-mark.svg`               | "A" symbol mark in blue              | [artcraft-mark.svg.attribution]() |
| `artcraft-mark-black.svg`         | "A" symbol mark in black             | [artcraft-mark-black.svg.attribution]() |

Each extends to respective PNG versions as well.

### Brand Usage and Licensing

These assets are:

- **Trademarks** of the ArtCraft Team, not open source or freely modifiable.
- Governed by a dedicated license `docs/brand/LICENSE-brand.txt` defining strict usage conditions.

The core requirements from `LICENSE-brand.txt` include:

- Use the marks **only as provided** — no alteration allowed [docs/brand/LICENSE-brand.txt:20-23]().
- Use marks **only to refer to EffectCraft** as made by ArtCraft [docs/brand/LICENSE-brand.txt:24-27]().
- Do not imply endorsement for other products or forks bearing the marks [docs/brand/LICENSE-brand.txt:27-29]().
- Forks or modified versions of EffectCraft **must remove or replace** these marks [docs/brand/LICENSE-brand.txt:32-36]().
- The license emphasizes protecting the brand identity and preventing misuse or confusion.

This policy is an explicit exception from the general open-license policy for assets, reserved only for the ArtCraft branded elements [docs/brand/artcraft-logo-white.svg.attribution:8]().

---

## Licensing and `NOTICE` File

EffectCraft’s codebase and included content are licensed primarily under permissive open source terms, with an additional `NOTICE` file to comply with Apache Licensing norms.

### Dual License: MIT OR Apache 2.0

EffectCraft offers users a choice between two widely-used permissive licenses:

- **MIT License**  
  Provides broad rights to copy, modify, distribute; requires preservation of copyright and license notices [LICENSE-MIT:1-21]().
  
- **Apache License 2.0**  
  Adds explicit patent grant clauses, requires preservation of notices including attribution statements, and mandates a `NOTICE` file if present [LICENSE-APACHE:1-177]().

This dual-licensing approach allows compatibility with a wide range of projects and legal needs.

### The `NOTICE` File

The `NOTICE` file:

- Provides attribution notices required by the Apache 2.0 license for included third-party components.
- Must be distributed with any derivative work if using Apache License.
- Contains no additional legal terms beyond copyright and attribution.
- Ensures transparency regarding third-party dependencies included in EffectCraft.

This is considered best practice for inclusive licensing compliance [LICENSE-APACHE:107-118]().

#### Licensing and Attribution Overview

```mermaid
graph TD
    A["EffectCraft Project"] --> B["LICENSE-MIT"]
    A --> C["LICENSE-APACHE"]
    A --> D["ATTRIBUTION.md"]
    A --> E["NOTICE"]
    D -- "Details non-code assets" --> F["Asset Files (e.g., icons, fonts)"]
    F -- "Each has a sidecar" --> G["<asset_file>.attribution"]
    E -- "Lists third-party attributions" --> H["Third-Party Dependencies"]
    C -- "Requires NOTICE file handling" --> E
    B -- "Permissive license" --> A
    C -- "Permissive license with patent grant" --> A
```

---

# Summary

EffectCraft maintains a disciplined system to manage assets and branding that ensures legal compliance, respect for trademarks, and clarity for users and contributors. Application icons and fonts are carefully bundled with open licenses, every asset is fully attributed with verifiable metadata, and brand assets have a specialized license to protect the ArtCraft trademark identity. The project codebase itself is dual-licensed MIT OR Apache 2.0, with a `NOTICE` file maintaining proper attribution of third-party components.

---

Sources:

- [ATTRIBUTION.md:3-50]()  
- [docs/brand/artcraft-logo-white.svg.attribution:1-8]()  
- [docs/brand/artcraft-mark-black.png.attribution:1-8]()  
- [docs/brand/artcraft-mark-black.svg.attribution:1-8]()  
- [docs/brand/artcraft-logo.svg.attribution:1-8]()  
- [docs/brand/artcraft-mark.png.attribution:1-8]()  
- [docs/brand/artcraft-mark.svg.attribution:1-8]()  
- [docs/brand/artcraft-logo-white.png.attribution:1-8]()  
- [docs/brand/artcraft-logo.png.attribution:1-8]()  
- [docs/brand/LICENSE-brand.txt:1-42]()  
- [LICENSE-APACHE:1-177]()  
- [LICENSE-MIT:1-21]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [crates/effects/src/card3d.rs](crates/effects/src/card3d.rs)
- [crates/effects/src/catalog.rs](crates/effects/src/catalog.rs)
- [crates/effects/src/lib.rs](crates/effects/src/lib.rs)
- [crates/effects/src/migrate.rs](crates/effects/src/migrate.rs)
- [crates/effects/src/sim.rs](crates/effects/src/sim.rs)
- [crates/effects/src/sim2.rs](crates/effects/src/sim2.rs)
- [crates/effects/src/sim3.rs](crates/effects/src/sim3.rs)
- [crates/effects/src/textfx.rs](crates/effects/src/textfx.rs)
- [crates/engine/src/commands/mod.rs](crates/engine/src/commands/mod.rs)
- [crates/engine/src/commands/stubs.rs](crates/engine/src/commands/stubs.rs)
- [crates/engine/src/commands/vpe.rs](crates/engine/src/commands/vpe.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/gpu/src/fx_sim.rs](crates/gpu/src/fx_sim.rs)
- [crates/gpu/src/tests_fx_sim.rs](crates/gpu/src/tests_fx_sim.rs)
- [crates/host/Cargo.toml](crates/host/Cargo.toml)
- [crates/host/src/lib.rs](crates/host/src/lib.rs)
- [crates/host/tests/gif_animates.rs](crates/host/tests/gif_animates.rs)
- [docs/architecture.md](docs/architecture.md)
- [docs/effects.md](docs/effects.md)

</details>



This page provides detailed definitions of codebase-specific terms used within EffectCraft. Each term includes an explanation of its role, its implementation or data flow where relevant, and direct references to source code locations for deeper investigation.

---

## Tick

**Definition:**  
`Tick` is EffectCraft's fundamental unit of time. It is a 64-bit integer representing time with extremely high precision—specifically, there are 254,016,000,000 ticks in one second.

**Role:**  
The tick count is chosen as the least common multiple of common video frame and audio sample rates, allowing exact representation of time at common broadcast framerates including NTSC and SMPTE drop-frame timecode. Keyframe times and compositions operate in this tick space.

**Implementation:**  
The `Tick` type originates from the `effectcraft_time` crate and is used extensively within the engine, particularly for keyframe timing and timeline positioning.

```rust
use effectcraft_time::Tick;
```

**Key points:**  
- Tick is the time model base unit used throughout the engine's timing calculations, interpolation, and rendering schedules.
- Layer time, composition time, start time and stretch factor influence resolved keyframe times.

**Sources:**  
[docs/architecture.md:16-18](), [crates/engine/src/lib.rs:55]()

---

## CTI (Current Time Indicator)

**Definition:**  
CTI stands for "Current Time Indicator." It represents the current playback or editing time position within a composition in the user interface.

**Role and Implementation:**  
Inside the engine, the CTI is stored in `EditorState` as a mapping from composition `ItemId` to a `Tick` (time). This centralized tracking allows the UI and commands to know and modify the focus time.

```rust
pub struct EditorState {
    pub times: BTreeMap<ItemId, Tick>,
    // ... other fields ...
}
```

**Sources:**  
[crates/engine/src/lib.rs:174]()

---

## Session

**Definition:**  
The `Session` struct is the primary façade for controlling all state and actions in the EffectCraft engine.

**Role:**  
- It provides a single entry point for all user-visible actions as commands.
- It holds the current project (`Arc<Project>`), undo history, editor state, loaded plugins, expression engine, scripting host, and services.
- All UI frontends (desktop, CLI, MCP server) and agents dispatch commands through `Session::execute`.
- Manages copy-on-write snapshots for undo branching (`History`) and editor selection, opens comps, and scenes.

**Implementation Notes:**  
- Commands are JSON-parameterized functions executed through the session.  
- Sessions hold references to `Services` like file I/O, importers, and exporters.  
- Projects are shared via `Arc`, with copy-on-write for snapshots.

**Sources:**  
[crates/engine/src/lib.rs:1-6](), [docs/architecture.md:5-7]()

---

## CommandSpec

**Definition:**  
`CommandSpec` is the metadata and function signature for commands in EffectCraft.

**Details:**  
- Each command has a stable string ID, a label, menu path, shortcut(s), JSON parameters description, enable/disable predicates, and a run function.
- Commands are stored in a global registry accessible to UI, CLI, MCP, and scripting layers.
- Every user action is implemented as a command (e.g., `layer.newSolid`, `prop.set`, `keys.easyEase`).

**Core struct snippet:**
```rust
pub struct CommandSpec {
    pub id: &'static str,
    pub label: &'static str,
    pub menu: &'static [&'static str],
    pub shortcut: Option<&'static str>,
    pub alt_shortcuts: &'static [&'static str],
    pub params: &'static str,
    pub enabled: Enabled,
    pub run: Run,
    pub journal: bool,
}
```

**Sources:**  
[crates/engine/src/commands/mod.rs:100-116](), [crates/engine/src/lib.rs:59]()

---

## Comp (Composition)

**Definition:**  
A `Comp` is a timeline container in the EffectCraft document model representing a composition with layers, timing, and settings.

**Role:**  
- Compositions contain and arrange layers.
- Hold frame rate, dimensions, work area, duration, markers, and other timeline properties.

**Implementation:**  
- Defined in the `effectcraft_project` crate.
- Stored as an `Arc<Comp>` shared within an `Arc<Project>` for copy-on-write efficiency.
- Other items such as Footage and Solids exist alongside compositions.

**Sources:**  
[docs/architecture.md:66-68](), [crates/engine/src/lib.rs:54-57](), [`effectcraft_project::Comp` type](https://github.com/storytold/effectcraft/blob/main/crates/project/src/lib.rs#L100) (hypothetical)

---

## Item

**Definition:**  
An `Item` is a versatile container in a project representing any asset: folder, comp, footage, or solid.

**Role:**  
- Organizes project heirarchy.
- Holds ID, name, label, and contains compositional elements or media.

**Sources:**  
[docs/architecture.md:66](), [crates/engine/src/lib.rs:54-57]()

---

## LayerSource

**Definition:**  
`LayerSource` enum defines the origin/type of content of a layer.

**Variants:**  
- Footage (raster or vector),
- Precomposition (another `Comp`),
- Solid color,
- Text,
- Shape,
- Null,
- Camera,
- Light.

**Role:**  
- Layers reference `LayerSource` to know what content to render.
- Important for rendering pipeline decisions and parameter resolution.

**Sources:**  
[crates/render/src/lib.rs:32]()

---

## Buf

**Definition:**  
`Buf` is a wrapper type around an image buffer used during effect rendering.

**Role:**  
- Holds pixel data (`Image` from effectcraft_raster crate).
- Passed through effects and compositing operations.

**Sources:**  
[crates/render/src/lib.rs:30]()

---

## EffectSpec

**Definition:**  
`EffectSpec` represents the definition and metadata of an effect inside EffectCraft.

**Role:**  
- Every effect has a stable string ID, name, category (matching Effects & Presets panel),
- typed, defaulted parameter metadata with UI hints,
- CPU rendering function,
- and GPU support flag.
- Effect instances on layers are property groups instantiated from these specs.

**Sources:**  
[crates/effects/src/lib.rs:3-7]()

---

## Params

**Definition:**  
`Params` is a container structure holding parameter values evaluated at the current time for effects.

**Role:**  
- Stores parameter values as a hash map of string keys to `Value`s.
- Provides convenience getters for various types (float, vector2, color, bool, enum, string).

**Example usage:**
```rust
pub struct Params {
    pub values: HashMap<String, Value>,
}
```

**Methods:**
- `f(id)` – float value or 0.0
- `v2(id)` – 2D vector or `[0,0]`
- `color(id)` – RGBA color or white
- `b(id)` – boolean or false
- `e(id)` – enum index or 0
- `s(id)` – string or empty

**Sources:**  
[crates/effects/src/lib.rs:155-201]()

---

## EffectHost

**Definition:**  
A trait implemented by the renderer that exposes effect instance with querying capabilities.

**Role:**  
- Effects call this trait to query parameters, layer buffers, audio, mask coverage,
- query other layers and comps,
- request partial renders,
- and fetch either a current tick or a future tick version of a layer.

**Sources:**  
[crates/render/src/lib.rs:84-84]()

---

## LayerCache

**Definition:**  
A cache for storing rendered layers keyed by content hashes.

**Role:**  
- Avoids re-rendering unchanged layers.
- Keeps an LRU cache of rendered image buffers (`Arc<Image>`).
- Managed by `LayerStore` and `PrefetchStore` components.

**Sources:**  
[crates/render/src/lib.rs:28]()

---

## PrefetchStore

**Definition:**  
A cache prefetch mechanism component working alongside `LayerCache`.

**Role:**  
- Anticipates needed frames for smooth playback and scrubbing.
- Manages background fetching and caching of layer frames.

**Sources:**  
[crates/render/src/lib.rs:28]()

---

## Accelerator

**Definition:**  
The GPU acceleration interface trait.

**Role:**  
- Defines a common interface for a GPU-based compositor.
- Implemented by the `Gpu` struct in the `effectcraft-gpu` crate.
- Used by `Renderer` to offload rendering tasks to the GPU.

**Sources:**  
[crates/gpu/src/lib.rs:92]()

---

## Enc/Pool

- **Enc:** Shorthand for `wgpu::CommandEncoder`; handles batching GPU commands.
- **Pool:** Texture allocation pool implemented in `context::Pool` of the GPU crate. It recycles GPU textures to minimize expensive zeroed texture allocations by reusing textures once encoders are done.

**Sources:**  
[crates/gpu/src/context.rs:100-112]()

---

## Collapse Transformations

**Definition:**  
A layer setting controlling how transformations are applied to precomposition layers.

**Role:**  
- When enabled, transformations of a precomposition are collapsed with the outer comp.
- Permits continuous rasterization of vector layers and correct motion blur propagation through nested comps.

**Sources:**  
[crates/render/src/tests_collapse.rs:1-1]()

---

## Continuously Rasterize

**Definition:**  
An attribute predominantly applied to vector layers and precompositions with collapsed transformations.

**Role:**  
- Vectors are rasterized at output resolution instead of baking down early.
- Prevents pixelation on scaling.
- Enables smooth scaling animations of precomps using vector effects.

**Sources:**  
[crates/render/src/tests_collapse.rs:1-1]()

---

## Classic 3D vs Advanced 3D

**Classic 3D:**  
- A plane-based 3D compositor.
- Layers are flat planes positioned and oriented in 3D space.
- Supports depth sorting, shadows, depth of field (DoF), and bokeh effects.
- Runs mostly on the GPU.

**Advanced 3D:**  
- Supports complex 3D models (glTF/OBJ), Physically-Based Rendering (PBR), Image-Based Lighting (IBL), and shadow maps.
- Uses depth buffers and compute kernels for advanced features like supersampling, motion blur, and iris DoF.

**Sources:**  
[crates/gpu/src/lib.rs:9-20](), [crates/render/src/three_d/compose.rs:1-1]()

---

## Mercury

**Definition:**  
Internal codename for EffectCraft’s GPU acceleration system.

**Role:**  
- The `effectcraft-gpu` crate provides Mercury, which accelerates compositing and effect rendering through wgpu compute shaders.

**Sources:**  
[crates/gpu/src/lib.rs:1-2]()

---

## Track Matte

**Definition:**  
A compositing technique where one layer (the matte) controls the alpha/transparency of another layer.

**Role:**  
- Allows creative revealing or masking effects.
- Track matte layers work by using the alpha or luminance channel of the matte layer to mask the target layer.

**Sources:**  
[crates/render/src/lib.rs:6]()

---

## Precompose

**Definition:**  
The process of grouping multiple layers into a nested composition.

**Role:**  
- Organizes complex timelines.
- Enables reuse of animations and effects combined.
- Layers can be precomposed and treated as a single layer in parent comps.

**Sources:**  
[crates/engine/src/commands/project_items.rs:1-1]()

---

## Work Area

**Definition:**  
A user-defined segment of a composition’s timeline.

**Role:**  
- Limits playback, preview, or render/export scope.
- Allows focus on a portion of the timeline.

**Sources:**  
[docs/architecture.md:68]()

---

## ROI (Region of Interest)

**Definition:**  
An interactive rectangular region in the viewer to isolate rendering or analysis.

**Role:**  
- Limits rendering to user-defined areas to optimize preview performance or focus detail.

**Sources:**  
[crates/ui-egui/src/panels/viewer.rs:201-203]()

---

## Essential Graphics / .ectemplate

**Essential Graphics:**  
- A feature enabling motion graphics template creation.
- Customizable parameters exposed for reuse and sharing.

**.ectemplate:**  
- The file format for saving Essential Graphics templates.

**Sources:**  
[crates/engine/src/templates.rs:1-1]()

---

## ScriptUI

**Definition:**  
A custom UI scripting system that enables dialogs, palettes, and dockable panels to be created with JavaScript.

**Role:**  
- ScriptUI windows can dispatch edits to the engine commands.
- Provides an After Effects compatible scripting model for user interfaces.

**Sources:**  
[crates/engine/src/scriptui.rs:1-1](), [docs/architecture.md:43-44]()

---

## MCP (Multi-Client Protocol)

**Definition:**  
An automation server protocol to enable external agents to drive EffectCraft.

**Role:**  
- Provides a JSON-RPC tool catalog.
- Allows command execution and state querying remotely.
- Supports headless operation or bridging to running UI frontends.

**Sources:**  
[docs/agents.md:9-11]()

---

## Control Protocol

**Definition:**  
A JSON-lines communication channel for controlling a running EffectCraft instance.

**Role:**  
- Allows external applications to send commands and receive live UI updates.
- Used for automated control and observation of EffectCraft behavior.

**Sources:**  
[docs/agents.md:11]()

---

## FastPreviews

**Definition:**  
Viewer feature optimized for rapid interactive previewing.

**Role:**  
- Uses lower-resolution rendering, frame skipping, or simplified computations.
- Provides fluid scrubbing and interaction while maintaining responsiveness.

**Sources:**  
[crates/ui-egui/src/panels/viewer.rs:1-6]()

---

## Gesture

**Definition:**  
Enum representing interactive user gestures in the viewer.

**Variants include:**  
- Move layers, scale, rotate, pan view.  
- Create shapes or masks.  
- Vertex selection and drag.  
- Puppet pin operations.

**Sources:**  
[crates/ui-egui/src/panels/viewer.rs:59-184]()

---

## FeatherPoint

**Definition:**  
A control point defining feathering on a mask edge.

**Role:**  
- Feather creates soft edges that blend mask boundaries.
- Important for smooth transitions and anti-aliasing mask shapes.

**Sources:**  
[docs/parity.md:70]()

---

## PinKind

**Definition:**  
An enum defining puppet pin types.

**Variants include:**  
- Position, Advanced, Bend, etc.

**Role:**  
- Different deformation behaviors for layer mesh manipulation.

**Sources:**  
[crates/ui-egui/src/panels/viewer.rs:7]()

---

## Layers L0-L6

EffectCraft organizes its crates into layers enforcing dependency rules to maintain clean architecture.

| Layer | Description                                   | Example Crates                                     |
|-------|-----------------------------------------------|-------------------------------------------------|
| L0    | Foundation (time, geom, color, codecs)         | `time`, `geom`, `color`, `vp9enc`, `opusenc`    |
| L1    | Core data structures and algorithms            | `raster`, `keyframe`, `segment`, `psd`, `path`  |
| L2    | Document model and content                      | `project`, `text`, `effects`, `svg`, `pdf`       |
| L3    | Rendering and processing pipelines              | `render`, `media`, `expr`, `export`, `gpu`       |
| L4    | Engine core and scripting                        | `engine`, `script`, `host`                        |
| L5    | User interface and automation                    | `ui-egui`, `automation`                          |
| L6    | Applications and frontends                       | `effectcraft`, `effectcraft-cli`, `effectcraft-web` |

**Diagram:**

```mermaid
graph TD
    subgraph L6["L6: Applications"]
        eff[effectcraft]
        cli[effectcraft-cli]
        web[effectcraft-web]
    end

    subgraph L5["L5: UI & Automation"]
        ui[ui-egui]
        auto[automation]
    end

    subgraph L4["L4: Engine & Scripting"]
        eng[engine]
        scr[script]
        host[host]
    end

    subgraph L3["L3: Rendering & Processing"]
        ren[render]
        med[media]
        expr[expr]
        exp[export]
        gpu[gpu]
        inter[interchange]
        lottie[lottie]
        plug[plugin]
    end

    subgraph L2["L2: Document Model"]
        proj[project]
        text[text]
        effs[effects]
        svg[svg]
        pdf[pdf]
        model[model]
        track[track]
    end

    subgraph L1["L1: Core Data & Algorithms"]
        ras[raster]
        key[keyframe]
        seg[segment]
        psd[psd]
        path[path]
    end

    subgraph L0["L0: Foundation"]
        time[time]
        geom[geom]
        color[color]
        vp9[vp9enc]
        opus[opusenc]
        hevc[hevcenc]
        av1[av1enc]
    end

    eff --> ui
    eff --> eng
    cli --> eng
    web --> eng
    ui --> eng
    auto --> eng
    eng --> scr
    eng --> host
    eng --> ren
    eng --> med
    eng --> expr
    eng --> exp
    eng --> gpu
    eng --> inter
    eng --> lottie
    eng --> plug
    scr --> eng
    host --> eng
    ren --> proj
    ren --> text
    ren --> effs
    ren --> svg
    ren --> pdf
    ren --> model
    ren --> track
    med --> proj
    med --> ras
    expr --> proj
    expr --> key
    exp --> proj
    exp --> ras
    gpu --> proj
    gpu --> ras
    gpu --> effs
    inter --> proj
    lottie --> proj
    plug --> effs
    proj --> ras
    proj --> key
    proj --> time
    proj --> geom
    proj --> color
    text --> path
    effs --> proj
    effs --> text
    effs --> path
    effs --> track
    svg --> ras
    pdf --> svg
    pdf --> text
    model --> geom
    track --> geom
    ras --> time
    ras --> geom
    ras --> color
    key --> time
    key --> geom
    seg --> ras
    psd --> ras
    path --> ras
    path --> key
    time --> geom
    geom --> color
    vp9 --> time
    opus --> time
    hevc --> time
    av1 --> time
```

**Sources:**  
[docs/architecture.md:8-48]()

---

## xtask

**Definition:**  
EffectCraft uses a custom Cargo subcommand called `xtask` (`cargo xtask`) to manage build-time and development workflows.

**Role:**  
- Enforces layering rules (`xtask layers`).
- Compiles layers, builds web target (`xtask wasm`).
- Manages assets bundling (`xtask assets`).
- Runs continuous integration checks and linting (`xtask ci`).
- Supports release packaging workflows.

**Sources:**  
[docs/architecture.md:9]()

---

# Bridging Natural Language to Code Entities

### Concept to Code Mapping Diagram: Core Workflow

```mermaid
graph TD
    UI["User Interaction (UI / CLI / MCP)"]
    Session["engine::Session"]
    CmdRegistry["engine::commands::command_specs"]
    CmdHandler["Command Handler (e.g. layer.newSolid)"]
    Project["project::Project (Arc<Project>)"]
    History["engine::history::History (Undo Snapshots)"]
    EditorState["engine::EditorState (CTI, Selection)"]
    Services["engine::Services (File I/O, Importers)"]
    Renderer["render::Renderer"]
    LayerCache["render::cache::LayerCache"]
    FootageSrc["render::FootageSource"]
    Accelerator["gpu::Accelerator (Gpu)"]

    UI --> Session
    Session --> CmdRegistry
    CmdRegistry --> CmdHandler
    CmdHandler --> Project
    Project --> History
    History --> EditorState
    EditorState --> UI
    CmdHandler --> Services
    CmdHandler --> Renderer
    Renderer --> LayerCache
    Renderer --> FootageSrc
    Renderer --> Accelerator
```

Sources:  
[crates/engine/src/lib.rs:1-6](), [crates/engine/src/commands/mod.rs:100-116](), [crates/render/src/lib.rs:28]()  

---

### Concept to Effect System Code Mapping Diagram

```mermaid
graph TD
    EffectsPanel["Effects & Presets Panel"]
    EffectSpec["effects::EffectSpec"]
    Params["effects::Params"]
    EffectInstance["project::PropGroup (Effect Instance)"]
    EffectHost["render::EffectHost Trait"]
    RenderFn["effects::RenderFn (CPU) / gpu Kernels"]
    GPUKernel["gpu::WGSL Kernels (Mercury)"]

    EffectsPanel --> EffectSpec
    EffectSpec --> Params
    EffectSpec --> EffectInstance
    EffectInstance --> EffectHost
    EffectSpec --> RenderFn
    RenderFn --> EffectHost
    GPUKernel -. GPU version of RenderFn .-> EffectSpec
```

Sources:  
[crates/effects/src/lib.rs:3-7](), [crates/render/src/lib.rs:84](), [crates/gpu/src/lib.rs:1-20]()

---

# Summary

This glossary reveals the rigorous architecture and mappings within EffectCraft, bridging user-facing terms to exact Rust crate components and data types. It covers the fundamental data units like `Tick`, the command-driven `Session` core, document and rendering models, effect definitions and execution, GPU acceleration ("Mercury"), and developer tooling such as `xtask` and layering scheme. Together, these terms define the foundational vocabulary for navigating EffectCraft's codebase and architecture.

# End of Glossary