<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/soundcraft · page 1 Overview · fetched 2026-11-16 -->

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

