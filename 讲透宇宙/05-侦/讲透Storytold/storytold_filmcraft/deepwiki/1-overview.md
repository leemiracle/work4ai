<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/filmcraft · page 1 Overview · fetched 2026-11-16 -->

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

