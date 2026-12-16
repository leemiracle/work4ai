<!-- source: DeepWiki mcp.deepwiki.com · repo fearkov/zakuro · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/game-report.yml](.github/ISSUE_TEMPLATE/game-report.yml)
- [COMPATIBILITY.md](COMPATIBILITY.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/zakuro-core/src/lib.rs](crates/zakuro-core/src/lib.rs)
- [crates/zakuro-core/src/mods.rs](crates/zakuro-core/src/mods.rs)
- [crates/zakuro/src/recompile.rs](crates/zakuro/src/recompile.rs)
- [docs/screenshots/pokemon-y.png](docs/screenshots/pokemon-y.png)

</details>



Zakuro is a High-Level Emulation (HLE) Nintendo 3DS emulator written in Rust that achieves high-performance execution by utilizing ahead-of-time (AOT) recompilation via `3dsrecomp` rather than a traditional runtime JIT interpreter [README.md:1-3](). This parent page provides a high-level architectural introduction to the Zakuro codebase, workspace layout, and core subsystems, linking to detailed child pages for specific domains.

---

## High-Level Architecture & System Components

At the heart of the emulator is the `System` struct defined in `crates/zakuro-core/src/lib.rs`, which orchestrates the CPU, memory, HLE kernel, graphics pipeline, and system services [crates/zakuro-core/src/lib.rs:1-2, 157-186](). Configuration parameters—such as console model, region, language, and hardware renderer flags—are controlled via the `Config` struct [crates/zakuro-core/src/lib.rs:35-94](). Emulation execution steps are measured and bounded by `FrameOutcome` results indicating whether a frame completed successfully, the process exited, or a fault occurred [crates/zakuro-core/src/lib.rs:126-135]().

### Diagram: System Architecture and Component Relationships
```mermaid
graph TD
    Config["Config"] --> System["System"]
    System --> Cpu["zakuro_cpu::Cpu"]
    System --> Memory["zakuro_core::memory::Memory"]
    System --> Kernel["zakuro_core::kernel::Kernel"]
    System --> Services["zakuro_core::services::ServiceState"]
    System --> Gpu["zakuro_gpu::Gpu"]
    System --> Renderer["zakuro_gpu::Renderer"]
```
*Sources: [crates/zakuro-core/src/lib.rs:35-94](), [crates/zakuro-core/src/lib.rs:157-186]()*

---

## Workspace & Crate Map

Zakuro is structured as a Cargo workspace containing multiple specialized crates that isolate concerns such as architecture definitions, memory management, instruction decoding, graphics processing, and the frontend application interface [Cargo.toml:1-10](). 

### Diagram: Workspace Crate Dependency Graph
```mermaid
graph TD
    zakuro["zakuro (Frontend)"] --> zakuro_core["zakuro-core"]
    zakuro_core --> zakuro_cpu["zakuro-cpu"]
    zakuro_core --> zakuro_gpu["zakuro-gpu"]
    zakuro_core --> zakuro_fs["zakuro-fs"]
    zakuro_core --> zakuro_common["zakuro-common"]
    zakuro_cpu --> zakuro_common
    zakuro_gpu --> zakuro_common
    zakuro_fs --> zakuro_common
```
*Sources: [Cargo.toml:1-25]()*, [crates/zakuro-core/src/lib.rs:23-28]()

For a granular breakdown of each crate's role and its dependency edges, see [Workspace & Crate Map](#1.2).

---

## Getting Started & Build Setup

Building Zakuro requires Rust 1.95 or newer [README.md:25](). The workspace configures optimized compilation profiles in `Cargo.toml` to ensure high-speed execution of performance-critical crates (`zakuro-cpu`, `zakuro-gpu`, `zakuro-core`) even when building under the `dev` profile [Cargo.toml:36-57](). 

For instructions on building the workspace, managing toolchains, configuring data directories, handling CLI flags, and running debugging examples, see [Getting Started & Build Setup](#1.1).

*Sources: [README.md:25-31](), [Cargo.toml:36-57]()*

---

## Compatibility & Game Reports

Zakuro tracks game execution states via `COMPATIBILITY.md`, categorizing titles into statuses such as `Playable`, `In-game`, `Intro`, `Boots`, and `Nothing` [COMPATIBILITY.md:1-12](). Issue templates are provided to capture structured game reports from users [1.09:.github/ISSUE_TEMPLATE/game-report.yml:1-61]().

For the current testing status of titles, title IDs, and reporting guidelines, see [Compatibility & Game Reports](#1.3).

*Sources: [COMPATIBILITY.md:1-51](), [.github/ISSUE_TEMPLATE/game-report.yml:1-60]()*

---

