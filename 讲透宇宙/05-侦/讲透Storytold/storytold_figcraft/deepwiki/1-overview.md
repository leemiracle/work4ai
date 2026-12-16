<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/figcraft · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [apps/figcraft-web/index.html](apps/figcraft-web/index.html)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/live.rs](crates/engine/src/live.rs)
- [crates/format/Cargo.toml](crates/format/Cargo.toml)
- [crates/ui-egui/src/live.rs](crates/ui-egui/src/live.rs)
- [docs/collab-protocol.md](docs/collab-protocol.md)
- [docs/collaboration-parity.md](docs/collaboration-parity.md)
- [docs/mcp.md](docs/mcp.md)
- [docs/releasing.md](docs/releasing.md)
- [docs/server.md](docs/server.md)
- [docs/target-app-parity.md](docs/target-app-parity.md)

</details>



FigCraft is a clean-room, open-source, pure-Rust reimplementation of the Figma design workflow, operating natively across macOS, Windows, Linux, FreeBSD, and modern web browsers via WebAssembly [`README.md:1-20`]. It provides end-to-end vector editing, auto layout, component variants, styles, variables, prototyping, and Dev Mode, while remaining fully drivable programmatically through a CLI, a local JSON control channel, and an MCP server [`ROADMAP.md:46-48`, `docs/mcp.md:1-6`]. 

The codebase is structured as a Cargo workspace containing core domain libraries (`crates/`), application shells (`apps/`), packaging scripts (`packaging/`), and task automation infrastructure (`xtask`) [`Cargo.toml:1-6`].

```mermaid
graph TD
    Root["Cargo Workspace Root [Cargo.toml:1-6]"] --> Crates["Core Crates [Cargo.toml:16-34]"]
    Root --> Apps["Applications [Cargo.toml:3]"]
    Root --> Xtask["Build Automation [xtask]"]

    Crates --> Engine["figcraft-engine [crates/engine/src/lib.rs:1-58]"]
    Crates --> Doc["figcraft-doc [Cargo.toml:19]"]
    Crates --> UI["figcraft-ui-egui [Cargo.toml:30]"]
    Crates --> Render["figcraft-render [Cargo.toml:23]"]

    Apps --> FigApp["apps/figcraft [Cargo.toml:3]"]
    Apps --> CLI["apps/figcraft-cli [docs/mcp.md:8]"]
    Apps --> Server["apps/figcraft-server [docs/server.md:1]"]

    Xtask --> TaskRun["xtask binary [Cargo.toml:3]"]
```
Sources: [`Cargo.toml:1-34]`, [`crates/engine/src/lib.rs:1-58]`, [`docs/mcp.md:8]`, [`docs/server.md:1`]()

## Workspace Layout & Architecture

The workspace isolates concerns cleanly across independent crates, ensuring that UI components, geometric calculations, file format interop, rendering pipelines, and collaboration logic remain modular. Every user action in the application—whether initiated from the `egui` frontend, the CLI, or an AI agent via Model Context Protocol—flows through the central engine command execution pipeline [`crates/engine/src/lib.rs:1-8`, `docs/mcp.md:1-6`].

```mermaid
graph TD
    Frontend["egui Frontend Shell [Cargo.toml:30]"] -->|Commands| Engine["Engine Core [crates/engine/src/lib.rs:3-5]"]
    CLI["CLI / MCP Server [docs/mcp.md:5]"] -->|Commands| Engine
    Network["Collab Net [crates/collab-net]"] -->|Remote Batches| Engine

    Engine -->|Mutates Document| DocModel["Document Model [Cargo.toml:19]"]
    DocModel --> LayoutEngine["Layout & Constraints [Cargo.toml:20]"]
    DocModel --> RenderPipeline["Raster Renderer [Cargo.toml:23]"]
```
Sources: [`crates/engine/src/lib.rs:1-58]`, [`docs/mcp.md:1-10]`, [`Cargo.toml:16-34`]()

The workspace layout consists of:
- **`crates/`**: Core domain libraries including geometry (`geom`), color management (`color`), scene graph (`doc`), layout calculation (`layout`), text shaping (`text`), boolean path operations (`pathops`), rendering (`render`), SVG/PDF export (`svg`, `pdf`), file format interop (`format`), tool handling (`tools`), real-time sync (`collab`, `collab-net`), the core editing engine (`engine`), the egui UI shell (`ui-egui`), MCP protocol support (`mcp`), and WebAssembly plugins (`plugin`) [`Cargo.toml:16-34`].
- **`apps/`**: Standalone runnable packages including the main desktop/web application (`apps/figcraft`), the headless CLI tool (`apps/figcraft-cli`), and the multi-tenant real-time collaboration server (`apps/figcraft-server`) [`Cargo.toml:3`, `docs/server.md:1-8`].
- **`packaging/`**: Platform-specific packaging scripts, MSI configurations, AppImage definitions, Flatpak manifests, and system service deployment examples [`docs/releasing.md:73-82`].
- **`xtask/`**: Cargo xtask runner handling version bumping, release checks, icon generation, and parity checklist validations [`docs/releasing.md:28-34`, `docs/target-app-parity.md:15-18`].

Sources: [`Cargo.toml:1-34]`, [`docs/server.md:1-8]`, [`docs/releasing.md:28-82`], [`docs/target-app-parity.md:15-18`]()

---

## Child Pages & Detailed Guides

For deeper technical specifications and subsystem documentation, consult the following child pages:

- **Workspace & Build Configuration (#1.1)** — Detailed documentation on Cargo workspace member configuration, strict workspace lint policies (forbidding `unsafe_code`, `unwrap_used`, `expect_used`, `panic`), release and web-release optimization profiles, `xtask` tooling, and repository workflow conventions defined in `AGENTS.md` [`Cargo.toml:81-118`, `docs/releasing.md:28-34`].
- **Roadmap & Parity Tracking (#1.2)** — Comprehensive breakdown of parity assessment documents (`target-app-parity.md`, `gaps.md`, `ui-parity.md`, `components-parity.md`, `parity-checklist.md`), driving feature implementation and alpha/beta release gates [`ROADMAP.md:1-50`, `docs/target-app-parity.md:1-13`].

Sources: [`Cargo.toml:81-118]`, [`ROADMAP.md:1-50]`, [`docs/target-app-parity.md:1-13`], [`docs/releasing.md:28-34`]()

---

