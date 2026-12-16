# Page: Overview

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

# Page: Getting Started & Build Setup

# Getting Started & Build Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/game-report.yml](.github/ISSUE_TEMPLATE/game-report.yml)
- [COMPATIBILITY.md](COMPATIBILITY.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/zakuro-core/build.rs](crates/zakuro-core/build.rs)
- [crates/zakuro-core/examples/boot.rs](crates/zakuro-core/examples/boot.rs)
- [crates/zakuro-core/src/recompiled.rs](crates/zakuro-core/src/recompiled.rs)
- [crates/zakuro/build.rs](crates/zakuro/build.rs)
- [crates/zakuro/src/cli.rs](crates/zakuro/src/cli.rs)
- [crates/zakuro/src/main.rs](crates/zakuro/src/main.rs)
- [rust-toolchain.toml](rust-toolchain.toml)

</details>



This page covers building the Zakuro workspace, configuring the Rust toolchain, adjusting Cargo profiles and optimization levels, parsing command-line interface flags, handling data directories, and running core examples.

---

## 1. Toolchain & Workspace Configuration

Zakuro is structured as a Cargo workspace containing multiple member crates (`zakuro`, `zakuro-core`, `zakuro-cpu`, `zakuro-gpu`, `zakuro-fs`, and `zakuro-common`) [Cargo.toml:1-10](). 

The build environment relies on a pinned toolchain specification. The `rust-toolchain.toml` file enforces the stable channel along with required formatting and linting components:

```toml
[toolchain]
channel = "stable"
components = ["rustfmt", "clippy"]
```
*Sources: [rust-toolchain.toml:1-3]()*

### Platform-Specific Stack Size
Because the main thread executes heavy emulation loops and CPU/interpreter steps, default stack sizes on Windows (1 MiB) are insufficient and would lead to stack overflow. Build scripts for both the frontend (`crates/zakuro/build.rs`) and core examples (`crates/zakuro-core/build.rs`) inject linker arguments to request an 8 MiB stack (`/STACK:8388608` for MSVC or `-Wl,--stack,8388608` for GNU/MinGW targets):

```rust
let windows = std::env::var("CARGO_CFG_TARGET_FAMILY").is_ok_and(|family| family == "windows");
if windows {
    let stack = 8 << 20;
    match std::env::var("CARGO_CFG_TARGET_ENV").as_deref() {
        Ok("msvc") => println!("cargo:rustc-link-arg-bins=/STACK:{stack}"),
        _ => println!("cargo:rustc-link-arg-bins=-Wl,--stack,{stack}"),
    }
}
```
*Sources: [crates/zakuro/build.rs:1-13](), [crates/zakuro-core/build.rs:1-14]()*

```mermaid
graph TD
    A["Workspace Root Cargo.toml"] --> B["crates/zakuro"]
    A --> C["crates/zakuro-core"]
    A --> D["crates/zakuro-cpu"]
    A --> E["crates/zakuro-gpu"]
    A --> F["crates/zakuro-fs"]
    A --> G["crates/zakuro-common"]
    
    B --> H["crates/zakuro/build.rs (Win Stack Size)"]
    C --> I["crates/zakuro-core/build.rs (Win Stack Size)"]
    J["rust-toolchain.toml"] --> K["Stable Toolchain & Components"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [Cargo.toml:1-10](), [rust-toolchain.toml:1-3](), [crates/zakuro/build.rs:1-13](), [crates/zakuro-core/build.rs:1-14]()*

---

## 2. Cargo Profiles & Optimization Levels

A default unoptimized Rust debug build runs an emulator at unusably low frame rates. To mitigate this, `Cargo.toml` defines a customized `[profile.dev]` configuration that applies aggressive optimization levels (`opt-level`) to performance-critical crates while retaining standard debugging facilities for the rest of the workspace:

| Profile Target | Opt-Level | Purpose |
|----------------|-----------|---------|
| Workspace Default (`dev`) | `1` | Fast compilation for general code |
| `zakuro-cpu` | `3` | Maximum performance for ARM11 instruction interpretation |
| `zakuro-gpu` | `3` | Full optimization for PICA200 rasterization and command processing |
| `zakuro-core` | `2` | Balanced optimization for scheduling, memory, and HLE kernel loops |
| `naga` | `3` | Optimized WGSL/SPIR-V shader translation |
| Release Profile (`release`) | `3` | LTO thin, 4 codegen units, debug info level 1 |

The profile overrides are declared as follows:
```toml
[profile.dev]
opt-level = 1
debug = true

[profile.dev.package.zakuro-cpu]
opt-level = 3
[profile.dev.package.zakuro-gpu]
opt-level = 3
[profile.dev.package.zakuro-core]
opt-level = 2
[profile.dev.package.naga]
opt-level = 3

[profile.release]
opt-level = 3
lto = "thin"
codegen-units = 4
panic = "unwind"
debug = 1
```
*Sources: [Cargo.toml:36-57]()*

```mermaid
graph TD
    A["Cargo Build Command"] --> B{"Profile Selected?"}
    B -- "cargo build (dev)" --> C["Default Opt-Level 1"]
    B -- "cargo build --release" --> D["Opt-Level 3, LTO Thin, 4 Codegen Units"]
    
    C --> E["crates/zakuro-cpu Package Override"]:::codeNode
    C --> F["crates/zakuro-gpu Package Override"]:::codeNode
    C --> G["crates/zakuro-core Package Override"]:::codeNode
    C --> H["naga Package Override"]:::codeNode

    E --> I["opt-level = 3"]
    F --> J["opt-level = 3"]
    G --> K["opt-level = 2"]
    H --> L["opt-level = 3"]

    classDef codeNode font-family:monospace;
```
*Sources: [Cargo.toml:36-57]()*

---

## 3. Command Line Interface & Configuration Flags

The frontend entry point `crates/zakuro/src/main.rs` invokes `zakuro::run(None)` [crates/zakuro/src/main.rs:1-3](), which evaluates CLI parameters through `cli::parse()` [crates/zakuro/src/cli.rs:70-144]().

The parsed arguments populate the `cli::Options` struct:
```rust
pub struct Options {
    pub rom: Option<String>,
    pub renderer: Option<RendererKind>,
    pub scale: Option<u32>,
    pub headless: Option<u64>,
    pub profile: bool,
    pub new3ds: bool,
    pub test_pattern: bool,
    pub recompiled: Option<String>,
    pub hardware_rasterizer: Option<bool>,
    pub data: Option<String>,
    pub interpreter: bool,
    pub mute: bool,
}
```
*Sources: [crates/zakuro/src/cli.rs:5-31]()*

### Supported Flags & Usage
* `--renderer <vulkan|gl|software>`: Selects the host presentation backend [crates/zakuro/src/cli.rs:42-43]().
* `--rasterizer <hardware|software>`: Determines whether 3D graphics execute via host GPU acceleration (Vulkan) or software emulation [crates/zakuro/src/cli.rs:44-46]().
* `--scale <n>`: Window scale factor relative to the base 400x480 console screen dimensions [crates/zakuro/src/cli.rs:47]().
* `--headless <frames>`: Executes without opening a window for a specified frame count and prints a performance report [crates/zakuro/src/cli.rs:49]().
* `--new3ds`: Emulates New Nintendo 3DS hardware profiles [crates/zakuro/src/cli.rs:50]().
* `--recompiled <path>`: Specifies a precompiled library (`.so` or `.dll`) generated by `3dsrecomp` for Ahead-Of-Time execution [crates/zakuro/src/cli.rs:52-57]().
* `--interpreter`: Forces software instruction interpretation even when precompiled libraries are present [crates/zakuro/src/cli.rs:58-59]().
* `--mute`: Disables audio generation [crates/zakuro/src/cli.rs:60]().
* `--data <dir>`: Sets the target directory for game saves and persistent storage [crates/zakuro/src/cli.rs:61-63]().

```mermaid
graph TD
    A["User CLI Input"] --> B["cli::parse()"]:::codeNode
    B --> C{"Matches Argument?"}
    C -- "--renderer" --> D["RendererKind::parse()"]:::codeNode
    C -- "--rasterizer" --> E["hardware_rasterizer bool"]
    C -- "--headless" --> F["headless frame count"]
    C -- "--recompiled" --> G["recompiled path string"]
    C -- "--data" --> H["data directory string"]
    
    D --> I["cli::Options struct"]:::codeNode
    E --> I
    F --> I
    G --> I
    H --> I

    classDef codeNode font-family:monospace;
```
*Sources: [crates/zakuro/src/cli.rs:5-31](), [crates/zakuro/src/cli.rs:70-144]()*

---

## 4. Data Directories & Environment Configuration

Core configuration settings and runtime behaviors can also be driven via environment variables, particularly when executing debug examples like `boot.rs`. 

The core configuration struct accepts values mapping to environment variables:
* `ZAKURO_NEW3DS=1`: Boots the target under New 3DS capability checks [crates/zakuro-core/examples/boot.rs:19-20]().
* `ZAKURO_NICK`: Sets the host console nickname and derives the `console_id` hash [crates/zakuro-core/examples/boot.rs:21-26]().
* `ZAKURO_RECOMPILED=<path>`: Specifies an explicit AOT recompiled library path [crates/zakuro-core/examples/boot.rs:31-32]().
* `ZAKURO_RASTERIZER=hardware`: Enables GPU hardware accelerated rasterization [crates/zakuro-core/examples/boot.rs:36-37]().
* `ZAKURO_RESOLUTION=<n>`: Multiplier for internal rendering resolution [crates/zakuro-core/examples/boot.rs:38-39]().
* `ZAKURO_DATA=<dir>`: Sets the root directory for user saves (`dir/user`) and mods (`dir/mods`) [crates/zakuro-core/examples/boot.rs:44-46]().
* `ZAKURO_CAMERA=<path>`: Loads binary PPM files to simulate hardware camera inputs [crates/zakuro-core/examples/boot.rs:119-126]().

### System Fonts
Rendering UI text requires a system font dump. Place the system font file at `sysdata/shared_font.bin` either in the working directory or within the data directory path [crates/zakuro/src/cli.rs:66-67]().

---

## 5. Running Examples & Debugging

The `zakuro-core` crate provides standalone binary examples under `crates/zakuro-core/examples/`. For example, `boot.rs` loads a ROM and executes a fixed frame budget for pipeline testing:

```bash
cargo run -p zakuro-core --example boot -- <rom> [frames]
```
*Sources: [crates/zakuro-core/examples/boot.rs:1]*

Within `boot.rs`, system loading is handled by invoking `loader::load()` with a constructed `Config` instance [crates/zakuro-core/examples/boot.rs:77-83](). Profiling counters can be enabled by setting `system.enable_profiler()` when `ZAKURO_PROFILE` is present in the environment [crates/zakuro-core/examples/boot.rs:85-87]().

---

---

# Page: Workspace & Crate Map

# Workspace & Crate Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/game-report.yml](.github/ISSUE_TEMPLATE/game-report.yml)
- [.gitignore](.gitignore)
- [COMPATIBILITY.md](COMPATIBILITY.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [LICENSE](LICENSE)
- [crates/zakuro-common/Cargo.toml](crates/zakuro-common/Cargo.toml)
- [crates/zakuro-common/src/bits.rs](crates/zakuro-common/src/bits.rs)
- [crates/zakuro-common/src/lib.rs](crates/zakuro-common/src/lib.rs)
- [crates/zakuro-common/src/result.rs](crates/zakuro-common/src/result.rs)
- [crates/zakuro-core/Cargo.toml](crates/zakuro-core/Cargo.toml)
- [crates/zakuro-core/src/room.rs](crates/zakuro-core/src/room.rs)
- [crates/zakuro-core/src/services/cfg.rs](crates/zakuro-core/src/services/cfg.rs)
- [crates/zakuro/Cargo.toml](crates/zakuro/Cargo.toml)
- [crates/zakuro/src/gui.rs](crates/zakuro/src/gui.rs)

</details>



Zakuro is architected as a Cargo workspace containing six distinct crates (`zakuro`, `zakuro-core`, `zakuro-cpu`, `zakuro-gpu`, `zakuro-fs`, and `zakuro-common`). This modular separation decouples the platform-agnostic high-level emulation (HLE) logic, CPU interpretation, PICA200 GPU rasterization, and filesystem parsing from the host-specific windowing and user interface frontend.

Sources: `[Cargo.toml:1-10]()`

---

## 1. Crate Roles and Responsibilities

Each workspace member fulfills a specific architectural role in the emulation pipeline:

*   **`zakuro` (`crates/zakuro`)**: The main binary and UI frontend crate. It integrates `winit` for window management, `egui` for the overlay and configuration menus, `cpal` for host audio output, `gilrs` for gamepad inputs, and the recompilation workflow tools (`recomp3ds`) `[crates/zakuro/Cargo.toml:1-37]`.
*   **`zakuro-core` (`crates/zakuro-core`)**: The central emulation orchestrator. It houses the `System` struct, frame pacing loop, the CTR HLE kernel (SVC dispatch, synchronization primitives, handle tables, IPC command buffers), and all high-level system services (`cfg`, `gsp`, `apt`, `hid`, `dsp`, `fs`, etc.) `[crates/zakuro-core/Cargo.toml:1-27]`.
*   **`zakuro-cpu` (`crates/zakuro-cpu`)**: The ARM11 CPU subsystem. It implements ARM/Thumb instruction decoding (`arm/`, `thumb.rs`), VFP floating-point registers/emulation, instruction test suites, and AOT recompiled code linkage via `recomp-abi` `[Cargo.toml:22, 30]`.
*   **`zakuro-gpu` (`crates/zakuro-gpu`)**: The PICA200 graphics pipeline. It handles command list parsing (`process_command_list`), a software rasterizer (`raster.rs`), Vulkan/OpenGL hardware rasterizer backends (`backend/vulkan.rs`), fixed-function TEV combiners, and shader translation (`Cranelift`, `naga`) `[Cargo.toml:23]`, `[Cargo.toml:44-50]`.
*   **`zakuro-fs` (`crates/zakuro-fs`)**: The filesystem and ROM container parser. It processes 3DS container formats (NCCH, NCSD, CIA, ExeFS, RomFS), LZ77 decompression, and implements layered virtual filesystems and patching (`ips`/`bps`) `[Cargo.toml:21]`.
*   **`zakuro-common` (`crates/zakuro-common`)**: Low-level foundational types shared across all workspace crates, including virtual/physical address type aliases (`VAddr`, `PAddr`), screen dimensions (`Screen`), console models (`ConsoleModel`), and 3DS result codes (`ResultCode`) `[crates/zakuro-common/src/lib.rs:1-48]`, `[crates/zakuro-common/src/result.rs:1-15]`.

Sources: `[Cargo.toml:1-35]()`, `[crates/zakuro/Cargo.toml:1-37]`, `[crates/zakuro-core/Cargo.toml:1-27]`, `[crates/zakuro-common/src/lib.rs:1-48]`

---

## 2. Workspace Dependency Topology

The following diagram maps the workspace crate dependencies, linking the high-level system names to their concrete code entities and package directories.

```mermaid
graph TD
    zakuro["zakuro (crates/zakuro)"] --> zakuro_core["zakuro-core (crates/zakuro-core)"]
    zakuro --> zakuro_fs["zakuro-fs (crates/zakuro-fs)"]
    zakuro --> zakuro_gpu["zakuro-gpu (crates/zakuro-gpu)"]
    zakuro --> zakuro_common["zakuro-common (crates/zakuro-common)"]

    zakuro_core --> zakuro_cpu["zakuro-cpu (crates/zakuro-cpu)"]
    zakuro_core --> zakuro_gpu
    zakuro_core --> zakuro_fs
    zakuro_core --> zakuro_common

    zakuro_gpu --> zakuro_common
    zakuro_fs --> zakuro_common
    zakuro_cpu --> zakuro_common
```

Sources: `[Cargo.toml:1-25]()`, `[crates/zakuro/Cargo.toml:15-19]()`, `[crates/zakuro-core/Cargo.toml:7-14]()`

---

## 3. Subsystem Data Flow

During an emulation frame, data flows from the frontend event loop down through the core orchestrator into the specialized emulation subsystems.

```mermaid
sequenceDiagram
    participant UI as "zakuro::App (crates/zakuro)"
    participant Core as "System (zakuro-core)"
    participant CPU as "ARM11/Recomp (zakuro-cpu)"
    participant GPU as "PICA200 (zakuro-gpu)"
    participant FS as "RomFS/NCCH (zakuro-fs)"

    UI->>Core: "run_frame()" / step
    Core->>CPU: "step() / execute instructions"
    CPU-->>Core: instruction cycles consumed
    Core->>GPU: "process_command_list()"
    GPU-->>Core: rendered framebuffers
    Core->>FS: archive/file read requests
    FS-->>Core: data buffers
    Core-->>UI: presentation swapchain / overlay
```

Sources: `[Cargo.toml:1-35]`, `[crates/zakuro/Cargo.toml:15-37]`, `[crates/zakuro-core/Cargo.toml:7-27]`

---

## 4. Optimization Profiles & Build Configuration

Because emulation loops and shader translation workloads are computationally intensive, the workspace overrides default Cargo profile settings in `Cargo.toml`. Standard debug builds (`opt-level = 0`) render the emulator unusably slow. To mitigate this, specific performance-critical crates are assigned elevated optimization levels (`opt-level = 2` or `3`) even when building under the development profile:

| Crate / Dependency | Dev Profile Opt-Level | Release Profile Opt-Level | Purpose / Rationale |
|---|---|---|---|
| `zakuro-cpu` | `3` | `3` | Maximizes speed for ARM11 instruction interpretation and decoding loops. |
| `zakuro-gpu` | `3` | `3` | Accelerates rasterization math, vertex layouts, and PICA200 state processing. |
| `zakuro-core` | `2` | `3` | Balances kernel scheduling overhead and system service dispatch performance. |
| `naga` | `3` | `3` | Optimizes translation of translated vertex/fragment shaders at runtime. |

Sources: `[Cargo.toml:36-57]()`

---

# Page: Compatibility & Game Reports

# Compatibility & Game Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/game-report.yml](.github/ISSUE_TEMPLATE/game-report.yml)
- [COMPATIBILITY.md](COMPATIBILITY.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [docs/screenshots/majoras-mask-3d.png](docs/screenshots/majoras-mask-3d.png)
- [docs/screenshots/persona-q.png](docs/screenshots/persona-q.png)

</details>



## Purpose & Scope
This page details the compatibility tracking infrastructure for the Zakuro emulator, focusing on `COMPATIBILITY.md`, standardized status classifications, title ID structures, issue reporting templates, and visual regression verification via screenshot assets. Zakuro relies on structured compatibility tracking to document execution milestones across thousands of Nintendo 3DS titles, differentiating between interpreter execution and AOT-recompiled execution paths.

Sources: [`COMPATIBILITY.md:1-52`](), `[.github/ISSUE_TEMPLATE/game-report.yml:1-60]()`

---

## Status Categories & Execution Tiers
Zakuro classifies tested titles into five distinct status tiers, ranging from full gameplay capability to failure at initialization. These categories are maintained in `COMPATIBILITY.md` and updated alongside emulator releases.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Playable"]
        B["In-game"]
        C["Intro"]
        D["Boots"]
        E["Nothing"]
    end

    subgraph "CodeEntitySpace"
        F["COMPATIBILITY.md:5-12"]
        G["game-report.yml:36-47"]
        H["Cargo.toml:36-51"]
    end

    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    A --> G
    B --> G
    C --> G
    D --> G
    E --> G
    H -->|OptimizesHotCrates| F

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Diagram 1: Mapping human-readable compatibility status categories to documentation and issue schema entities.*

Sources: [`COMPATIBILITY.md:5-12`](), `[.github/ISSUE_TEMPLATE/game-report.yml:36-47]`, [`Cargo.toml:36-51`]()

### Status Definitions Table
| Status | Meaning | Source Reference |
|---|---|---|
| `Playable` | Can be played from start to finish without blocking errors. | [`COMPATIBILITY.md:7-7`]() |
| `In-game` | Boots and reaches active gameplay, but exhibits noticeable graphical, audio, or logic issues. | [`COMPATIBILITY.md:8-8`]() |
| `Intro` | Reaches title screen, menus, or introductory sequences before freezing or crashing. | [`COMPATIBILITY.md:9-9`]() |
| `Boots` | Process initializes, executes early initialization, but terminates early. | [`COMPATIBILITY.md:10-10`]() |
| `Nothing` | Fails to initialize or start up entirely. | [`COMPATIBILITY.md:11-11`]() |

Sources: [`COMPATIBILITY.md:5-12`]()

---

## Title IDs & Metadata Structure
Nintendo 3DS titles are uniquely identified by a 16-character hexadecimal Title ID. Zakuro's compatibility registry tracks regional variants, application types, and recompiled states.

```mermaid
sequenceDiagram
    participant User as "User/Tester"
    participant Template as "game-report.yml"
    participant Doc as "COMPATIBILITY.md"
    participant Build as "Cargo.toml"

    User->>Template: "Fill Title ID & Region"
    Template->>Doc: "Append entry to table"
    Doc->>Build: "Verify opt-levels for zakuro-cpu/gpu"
    Build--execution->>User: "Render frame (e.g. majoras-mask-3d.png)"
```
*Diagram 2: Data flow of game report generation and compatibility tracking integration.*

Sources: [`COMPATIBILITY.md:13-50`](), `[.github/ISSUE_TEMPLATE/game-report.yml:1-61]`, [`Cargo.toml:36-51`]()

### Sample Title ID Entries
Examples of tracked titles include:
* **Pokémon X**: `0004000000055D00` (USA, Playable, Recompiled: Yes) [`COMPATIBILITY.md:15-15`]()
* **Super Mario 3D Land**: `0004000000054000` (USA, Playable, Recompiled: Yes, 30 FPS cap) [`COMPATIBILITY.md:22-22`]()
* **Animal Crossing: New Leaf**: `0004000000086300` (USA, Playable, requires v0.2.9+) [`COMPATIBILITY.md:32-32`]()

Sources: [`COMPATIBILITY.md:13-50`]()

---

## Game Report Issue Template Schema
To standardize user submissions, Zakuro utilizes a structured GitHub issue template (`game-report.yml`). This ensures maintainers receive consistent metadata regarding software versioning, compilation flags, and failure logs.

```yaml
name: Game report
description: How a game runs in Zakuro
labels: ["game report"]
body:
  - type: input
    id: game
    attributes:
      label: Game
      description: The game's name, and its title ID if you know it
    validations:
      required: true
  - type: input
    id: region
    attributes:
      label: Region
      placeholder: USA, EUR, JPN...
    validations:
      required: true
  - type: input
    id: version
    attributes:
      label: Zakuro version
      placeholder: v0.2.7
    validations:
      required: true
  - type: dropdown
    id: recompiled
    attributes:
      label: Recompiled
      description: Whether the game was recompiled from Zakuro's library
      options:
        - "Yes"
        - "No"
    validations:
      required: true
  - type: dropdown
    id: status
    attributes:
      label: Status
      options:
        - Playable
        - In-game
        - Intro
        - Boots
        - Nothing
    validations:
      required: true
  - type: textarea
    id: what
    attributes:
      label: What happened
      description: How far it got and what went wrong, screenshots help
    validations:
      required: true
  - type: textarea
    id: log
    attributes:
      label: Log
      description: What Zakuro printed in the terminal, if anything looked wrong
    render: text
```

Sources: `[.github/ISSUE_TEMPLATE/game-report.yml:1-60]()`

---

## Recompilation Status & Performance Impact
Compatibility reports explicitly distinguish whether a title was tested using AOT recompilation via `3dsrecomp` / `recomp-abi`. Because unoptimized debug interpreters execute ARMv7 emulation too slowly for full-speed gameplay, Zakuro's workspace overrides optimization profiles for performance-critical crates even in development profiles (`[profile.dev.package.*]`).

```toml
[profile.dev.package.zakuro-cpu]
opt-level = 3
[profile.dev.package.zakuro-gpu]
opt-level = 3
[profile.dev.package.zakuro-core]
opt-level = 2
[profile.dev.package.naga]
opt-level = 3
```

Sources: [`COMPATIBILITY.md:3`](), [`Cargo.toml:36-51`]()

---

## Visual Evidence & Regression Testing
Compatibility reports often rely on visual verification. Stored screenshot assets under `docs/screenshots/` (such as `majoras-mask-3d.png` and `persona-q.png`) validate rasterization accuracy, texture environment (TEV) combiners, and framebuffer presentations against real hardware behavior.

Sources: [`docs/screenshots/majoras-mask-3d.png:1-26`](), [`docs/screenshots/persona-q.png:1-20`]()

---

# Page: Emulation Core (zakuro-core)

# Emulation Core (zakuro-core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-core/src/lib.rs](crates/zakuro-core/src/lib.rs)

</details>



The `zakuro-core` crate serves as the central emulation engine for Zakuro, orchestrating the Nintendo 3DS hardware subsystems. It integrates the ARM11 CPU interpreter/recompiler (`zakuro-cpu`), PICA200 GPU graphics pipeline (`zakuro-gpu`), high-level emulated (HLE) kernel, system services, memory management, and file loaders into a cohesive system loop.

### System Architecture Overview

At the heart of the core is the `System` struct, which aggregates all emulated hardware components and runtime state [crates/zakuro-core/src/lib.rs:157-186](). Configuration parameters are supplied via the `Config` struct [crates/zakuro-core/src/lib.rs:37-94](), allowing the frontend to control console models, regions, hardware rendering options, and debugging features.

```mermaid
graph TD
    System["System (crates/zakuro-core/src/lib.rs:157)"] --> Cpu["Cpu (zakuro_cpu::Cpu)"]
    System --> Memory["Memory (memory::Memory)"]
    System --> Kernel["Kernel (kernel::Kernel)"]
    System --> Gpu["Gpu (zakuro_gpu::Gpu)"]
    System --> Services["ServiceState (services::ServiceState)"]
    System --> Config["Config (crates/zakuro-core/src/lib.rs:37)"]
    System --> Cro["CroManager (cro::CroManager)"]
```

Sources: [crates/zakuro-core/src/lib.rs:37-186]()

---

## 2.1. System Loop, Config & Pacing

The system execution loop drives emulation forward frame-by-frame or step-by-step. `System` manages cycle budgets, thread scheduling quanta, and frame pacing to synchronize the emulated hardware clock with host display refresh rates. The `FrameOutcome` enum [crates/zakuro-core/src/lib.rs:127-135]() tracks whether a frame completed successfully, or if the guest application triggered an exit or fault condition.

For details on initialization, `System::run_frame`, cycle accounting, idle loops, and frame pacing mechanics, see [System Loop, Config & Pacing](#2.1).

Sources: [crates/zakuro-core/src/lib.rs:37-135]()

---

## 2.2. HLE Kernel

Zakuro implements a high-level emulation (HLE) kernel that mimics the Nintendo 3DS CTR-SDK operating system kernel services. This includes supervisor call (SVC) dispatching, thread scheduling, synchronization primitives (mutexes, semaphores, events, and address arbiters), handle tables, and inter-process communication (IPC) command buffers.

For details on supervisor calls, scheduling priorities, thread states, and kernel synchronization objects, see [HLE Kernel](#2.2).

Sources: [crates/zakuro-core/src/lib.rs:11-30]()

---

## 2.3. Memory Subsystem

The memory subsystem manages the 3DS address space, mapping virtual memory pages to physical memory blocks such as FCRAM, VRAM, and application-specific memory regions. It enforces page permissions (read, write, execute) and handles shared memory pages used for inter-service communication and configuration data storage.

For details on virtual/physical address translation, FCRAM/VRAM allocation, and shared memory layouts, see [Memory Subsystem](#2.3).

Sources: [crates/zakuro-core/src/lib.rs:13-31]()

---

## 2.4. Title Loading & Module Linking

Titles (CIAs, 3DS ROMs, ExeFS, RomFS) are loaded through the boot pipeline, which parses exheaders, sets up initial process memory maps, and maps code and BSS segments. The module linker handles dynamic shared modules (`.cro` files via `ldr:ro`), system updates, and downloadable content (DLC) attachments.

For details on the `loader::load` pipeline, exheader parsing, and dynamic module loading, see [Title Loading & Module Linking](#2.4).

Sources: [crates/zakuro-core/src/lib.rs:7-12]()

---

## 2.5. Save States, Cheats & Enhancements

Persistence and enhancements are managed through state serialization, an integrated cheat engine, and input recording/replay systems. The core supports saving and restoring full emulation states, applying custom patch codes, and running built-in game enhancements.

For details on state serialization, cheat code execution, and input recording, see [Save States, Cheats & Enhancements](#2.5).

Sources: [crates/zakuro-core/src/lib.rs:5-19]()

---

# Page: System Loop, Config & Pacing

# System Loop, Config & Pacing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-core/src/hints.rs](crates/zakuro-core/src/hints.rs)
- [crates/zakuro-core/src/idle.rs](crates/zakuro-core/src/idle.rs)
- [crates/zakuro-core/src/lib.rs](crates/zakuro-core/src/lib.rs)
- [crates/zakuro-core/src/memory/mod.rs](crates/zakuro-core/src/memory/mod.rs)
- [crates/zakuro-cpu/src/lib.rs](crates/zakuro-cpu/src/lib.rs)

</details>



The purpose of this page is to document the core emulation system loop, runtime configuration options, cycle budgeting, frame pacing, idle loop detection, and execution hinting mechanisms within `zakuro-core`. 

---

## System Configuration (`Config`)

The frontend interacts with and customizes the emulated 3DS environment using the `Config` struct defined in `crates/zakuro-core/src/lib.rs:37-94` and initialized via `Config::default()` in `crates/zakuro-core/src/lib.rs:96-124`.

Key configuration properties control console models, regions, languages, rendering backends, and debugging enhancements:
- `model` and `new3ds`: Specifies whether the emulated hardware is an original 3DS (`ConsoleModel::Old3ds`) or a New Nintendo 3DS (`crates/zakuro-core/src/lib.rs:38-39`).
- `region` and `language`: Configures the system region (`services::cfg::REGION_USA`) and system language (`crates/zakuro-core/src/lib.rs:41-42`).
- `recompiled`, `linked`, and `find_recompiled`: Manages AOT-recompiled binaries and static linkage options (`crates/zakuro-core/src/lib.rs:44-52`).
- `hardware_renderer` and `texture_packs`: Toggles Vulkan-based hardware rendering and custom texture pack loading (`crates/zakuro-core/src/lib.rs:56-60`).
- `skip_idle_loops`: Enables or disables the idle-skipping optimization module (`crates/zakuro-core/src/lib.rs:91-94`).

```mermaid
graph TD
    Frontend["Frontend Application"] -->|Modifies| ConfigStruct["Config struct\ncrates/zakuro-core/src/lib.rs:37-94"]
    ConfigStruct -->|Initializes| SystemStruct["System struct\ncrates/zakuro-core/src/lib.rs:157-186"]
    SystemStruct -->|Drives| CpuInst["Cpu instance\ncrates/zakuro-cpu/src/lib.rs:56-82"]
    SystemStruct -->|Manages| KernelInst["Kernel instance\ncrates/zakuro-core/src/kernel/"]
    SystemStruct -->|Allocates| MemInst["Memory subsystem\ncrates/zakuro-core/src/memory/mod.rs:66-101"]

    subsource[Sources: crates/zakuro-core/src/lib.rs:37-124, crates/zakuro-core/src/lib.rs:157-186]
```

Sources: `crates/zakuro-core/src/lib.rs:37-124`, `crates/zakuro-core/src/lib.rs:157-186`

---

## The Main Emulation Loop & Cycle Budgets

Emulation is driven per-frame or per-step via methods on the `System` struct. The loop divides time into cycle budgets based on the 3DS ARM11 clock frequency (roughly 268 MHz). 

Execution outcomes of a frame or stepping phase are encapsulated in the `FrameOutcome` enum (`crates/zakuro-core/src/lib.rs:127-135`):
- `FrameOutcome::Completed`: A full frame's worth of cycles ran successfully.
- `FrameOutcome::Exited`: The guest application called `svcExitProcess`.
- `FrameOutcome::Faulted`: The guest application triggered a memory fault (`svcBreak`) or executed an unsupported opcode.

```mermaid
sequenceDiagram
    participant Frontend as "Frontend App"
    participant System as "System (crates/zakuro-core/src/lib.rs)"
    participant CPU as "Cpu (crates/zakuro-cpu/src/lib.rs)"
    participant Idle as "IdleLoops (crates/zakuro-core/src/idle.rs)"

    Frontend->>System: "run_frame()"
    loop "Cycle Budget / Slices"
        System->>Idle: "idle_until(deadline)"
        alt "Idle Loop Detected"
            Idle-->>System: "Jump ahead to deadline"
        else "Active Execution"
            System->>CPU: "Cpu::run(budget)"
            CPU-->>System: "Exit::Timeout / Supervisor / Undefined"
        end
    end
    System-->>Frontend: "FrameOutcome (Completed / Exited / Faulted)"

    subsource[Sources: crates/zakuro-core/src/lib.rs:127-135, crates/zakuro-core/src/idle.rs:65-119]
```

Sources: `crates/zakuro-core/src/lib.rs:127-135`, `crates/zakuro-core/src/idle.rs:65-119`

---

## Idle Loop Detection and Skipping (`idle.rs`)

To prevent the emulator from burning host CPU cycles when a guest thread enters a busy-wait polling loop (e.g., waiting for VBlank or an IPC reply without kernel intervention), `zakuro-core` implements an idle-skipping heuristic (`crates/zakuro-core/src/idle.rs:27-140`).

When a thread runs continuously without kernel calls past a threshold (`QUIET`, `crates/zakuro-core/src/idle.rs:14`), the `IdleLoops` engine begins watching instruction pointers and CPU snapshots (`crates/zakuro-core/src/idle.rs:51-60`). If a recurring turn leaves CPU registers and stack scratch space identical (`crates/zakuro-core/src/idle.rs:82-97`), the system logs memory writes (`crates/zakuro-core/src/memory/mod.rs:100`) and fast-forwards emulation time directly to the next scheduled event or frame boundary (`crates/zakuro-core/src/idle.rs:106-118`).

```mermaid
graph TD
    Start["System::idle_until\ncrates/zakuro-core/src/idle.rs:65"] --> CheckActive{"Others Runnable?"}
    CheckActive -->|Yes| SetShared["Delay next check\ncrates/zakuro-core/src/idle.rs:70"]
    CheckActive -->|No| WatchThread["Record Watch State\ncrates/zakuro-core/src/idle.rs:72"]
    WatchThread --> LogWrites["Log Memory Writes\ncrates/zakuro-core/src/memory/mod.rs:100"]
    LogWrites --> CompareTurn{"Turn Changed Nothing?"}
    CompareTurn -->|No| GiveUp["Give up & Backoff\ncrates/zakuro-core/src/idle.rs:122"]
    CompareTurn -->|Yes| SkipAhead["Fast-forward cycles\ncrates/zakuro-core/src/idle.rs:117"]

    subsource[Sources: crates/zakuro-core/src/idle.rs:27-140, crates/zakuro-core/src/memory/mod.rs:98-101]
```

Sources: `crates/zakuro-core/src/idle.rs:27-140`, `crates/zakuro-core/src/memory/mod.rs:98-101`

---

## Execution Hints (`hints.rs`)

When running with AOT recompiled libraries (`3dsrecomp`), portions of guest code executed in the interpreter fall outside recompiled bounds. The `Hints` mechanism (`crates/zakuro-core/src/hints.rs:12-77`) tracks addresses executed by the interpreter (`Hints::interpreted`, `crates/zakuro-core/src/hints.rs:54-60`) and serializes them to a `.hints` file (`crates/zakuro-core/src/hints.rs:63-76`). These hints guide subsequent recompiler build passes to cover missing basic blocks.

Sources: `crates/zakuro-core/src/hints.rs:12-77`

---

## Frame Pacing & Interpolation

The `Pacing` struct (`crates/zakuro-core/src/lib.rs:141-155`) tracks presentation frames, refresh counts, and interpolation markers. When `config.interpolate` is enabled, intermediate frames are synthesized between native guest refreshes using uniform-based frame timing to enhance motion smoothness on high-refresh host displays (`crates/zakuro-core/src/lib.rs:75-78`).

Sources: `crates/zakuro-core/src/lib.rs:141-155`

---

# Page: HLE Kernel

# HLE Kernel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-core/src/kernel/mod.rs](crates/zakuro-core/src/kernel/mod.rs)
- [crates/zakuro-core/src/kernel/svc.rs](crates/zakuro-core/src/kernel/svc.rs)
- [crates/zakuro-core/src/kernel/sync.rs](crates/zakuro-core/src/kernel/sync.rs)
- [crates/zakuro-core/src/kernel/thread.rs](crates/zakuro-core/src/kernel/thread.rs)

</details>



## Purpose and Scope
The HLE Kernel module (`zakuro-core::kernel`) implements high-level emulation (HLE) of the Nintendo 3DS CTR OS kernel services. It provides the core abstractions required to run guest 3DS titles without emulating low-level hardware kernel binaries. Responsibilities include guest thread management, context switching, supervisor call (`svc`) dispatch, handle tables, object storage, IPC routing, and synchronization primitives.

This page serves as a high-level overview of the HLE kernel architecture. For deep technical details, refer to the child pages:
- [Supervisor Calls & Scheduling](#2.2.1) — Covers `svc::dispatch`, thread states, priorities, starvation relief, and context switching.
- [Kernel Objects, IPC & Synchronization](#2.2.2) — Covers handle tables, `ObjectStore`, mutexes, events, timers, address arbiters, and IPC command buffers.

---

## Kernel Architecture Overview

The central coordinator of the emulation kernel is the `Kernel` struct defined in `crates/zakuro-core/src/kernel/mod.rs` [crates/zakuro-core/src/kernel/mod.rs:25-73](). It maintains ownership of all active guest threads, kernel objects, handles, and timers. 

When guest code invokes a supervisor call (`svc`), control is transferred to the host via `svc::dispatch` [crates/zakuro-core/src/kernel/svc.rs:34-109](), which routes the request based on the SVC number to subsystems like memory control, thread manipulation, or synchronization.

### Kernel Entity Mapping

```mermaid
graph TD
    System["System"] --> Kernel["Kernel (crates/zakuro-core/src/kernel/mod.rs)"]
    Kernel --> ObjectStore["ObjectStore (objects)"]
    Kernel --> HandleTable["HandleTable (handles)"]
    Kernel --> Threads["Vec<Thread> (threads)"]
    
    Kernel --> SvcDispatch["svc::dispatch (crates/zakuro-core/src/kernel/svc.rs)"]
    Threads --> ThreadStruct["Thread (crates/zakuro-core/src/kernel/thread.rs)"]
    ObjectStore --> KObjects["KObject (Mutex, Event, Timer, AddressArbiter)"]

    subclass Kernel style
```
*Sources: `crates/zakuro-core/src/kernel/mod.rs:25-73`, `crates/zakuro-core/src/kernel/svc.rs:34-109`, `crates/zakuro-core/src/kernel/thread.rs:111-142`*

---

## Subsystem Summary

### Supervisor Calls & Scheduling
The kernel intercepts ARM11 SVC instructions and processes them inside `svc::dispatch` [crates/zakuro-core/src/kernel/svc.rs:34-109](). Threads execute according to priority levels ranging from `0` (highest) to `0x3F` (lowest, defined by `LOWEST_PRIORITY` [crates/zakuro-core/src/kernel/mod.rs:18-19]()). To prevent high-priority threads from starving lower-priority tasks, the scheduler implements starvation relief mechanisms based on execution ticks (`STARVATION_TICKS`) [crates/zakuro-core/src/kernel/mod.rs:21-23]().

For detailed mechanics on thread scheduling states, context preservation (`ThreadContext`), and SVC implementations, see [Supervisor Calls & Scheduling](#2.2.1).

*Sources: `crates/zakuro-core/src/kernel/mod.rs:18-24`, `crates/zakuro-core/src/kernel/svc.rs:34-109`*

### Kernel Objects, IPC & Synchronization
Kernel resources are managed via reference-counted objects stored in `ObjectStore` and exposed to guest processes through numerical `Handle` wrappers mapped in `HandleTable`. The synchronization layer provides primitives such as recursive `Mutex`, `Event`, `Semaphore`, `Timer`, and `AddressArbiter` (the 3DS equivalent of a futex) [crates/zakuro-core/src/kernel/sync.rs:46-90](). Inter-process communication (IPC) relies on command buffers mapped within thread-local storage (TLS) areas.

For detailed information on handle resolution, object lifetimes, synchronization wait types, and IPC request handling, see [Kernel Objects, IPC & Synchronization](#2.2.2).

*Sources: `crates/zakuro-core/src/kernel/mod.rs:25-30`, `crates/zakuro-core/src/kernel/sync.rs:1-133`*

---

# Page: Supervisor Calls & Scheduling

# Supervisor Calls & Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-core/src/kernel/mod.rs](crates/zakuro-core/src/kernel/mod.rs)
- [crates/zakuro-core/src/kernel/svc.rs](crates/zakuro-core/src/kernel/svc.rs)
- [crates/zakuro-core/src/kernel/sync.rs](crates/zakuro-core/src/kernel/sync.rs)
- [crates/zakuro-core/src/kernel/thread.rs](crates/zakuro-core/src/kernel/thread.rs)

</details>



## Purpose & Scope
This page documents the High-Level Emulation (HLE) kernel's supervisor call (`svc`) dispatch mechanism and thread scheduling subsystem in Zakuro. It covers how ARM guest supervisor calls are intercepted and routed, the lifecycle and representation of thread contexts and states, priority management, and the starvation relief mechanism designed to prevent thread lockouts.

Sources:
- `crates/zakuro-core/src/kernel/svc.rs:1-109`
- `crates/zakuro-core/src/kernel/mod.rs:1-74`
- `crates/zakuro-core/src/kernel/thread.rs:1-142`

---

## 1. Supervisor Call Dispatch (`svc::dispatch`)

When the guest CPU executes an SVC instruction, control transfers to the HLE kernel. The entry point for processing supervisor calls is `svc::dispatch`, which extracts the SVC number from the instruction and inspects the CPU registers (`r0`-`r3`) for arguments.

### Dispatch Flow

```mermaid
graph TD
    A["Cpu::step"] --> B["svc::dispatch(system, number)"]
    B --> C{{"match number"}}
    C -->|"0x01"| D["control_memory(system)"]
    C -->|"0x08"| E["create_thread(system)"]
    C -->|"0x24"| F["wait_synchronization1(system)"]
    C -->|"0x32"| G["send_sync_request(system)"]
    C -->|"Other / Unimplemented"| H["Log warning & set errors::UNIMPLEMENTED"]
    
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 1: SVC dispatch execution path mapping guest traps to internal kernel handlers.*

Sources:
- `crates/zakuro-core/src/kernel/svc.rs:33-109`

The `dispatch` function logs trace information if tracing is enabled, displaying the current thread name, syscall number, and registers `r0` through `r3` along with the link register (`lr`) and program counter (`pc`) [crates/zakuro-core/src/kernel/svc.rs:35-49](). Unimplemented or unknown SVC numbers populate `system.unimplemented_svcs` and return `errors::UNIMPLEMENTED.0` via `r0` [crates/zakuro-core/src/kernel/svc.rs:96-107()`.

Sources:
- `crates/zakuro-core/src/kernel/svc.rs:33-109`

---

## 2. Thread States & Context Switching

Threads in Zakuro encapsulate both their scheduling metadata and their complete ARM CPU register state. A context switch requires saving the outgoing thread's registers, program status registers, VFP co-processor state, and Thread Local Storage (TLS) pointer, then restoring the incoming thread's state.

### Thread Status and Lifecycle

Threads can reside in one of several states defined by `ThreadStatus`:

```mermaid
graph TD
    Dormant["ThreadStatus::Dormant"] --> Ready["ThreadStatus::Ready"]
    Ready --> Running["ThreadStatus::Running"]
    Running --> Ready["Ready (Preempted)"]
    Running --> Blocked["ThreadStatus::is_blocked() <br/>(Sleeping / WaitSync / WaitArbiter)"]
    Blocked --> Ready["Ready (Signaled / TimedOut)"]
    Running --> Dead["ThreadStatus::Dead"]
    
    style Dormant fill:#fff,stroke:#000,stroke-width:1px
    style Ready fill:#fff,stroke:#000,stroke-width:1px
    style Running fill:#fff,stroke:#000,stroke-width:1px
    style Blocked fill:#fff,stroke:#000,stroke-width:1px
    style Dead fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Thread state machine transitions governed by the scheduler and sync primitives.*

Sources:
- `crates/zakuro-core/src/kernel/thread.rs:86-108`

### Context Management (`ThreadContext`)

The `ThreadContext` struct stores the complete register set, CPSR, VFP registers, and the CP15 TLS pointer (`thread_id_ro`) [crates/zakuro-core/src/kernel/thread.rs:25-34](). 
- `ThreadContext::save_from(&mut self, cpu: &Cpu)` copies active execution state from the `Cpu` instance [crates/zakuro-core/src/kernel/thread.rs:62-69]().
- `ThreadContext::restore_to(&self, cpu: &mut Cpu)` writes saved registers back into the `Cpu`, clearing any exclusive monitor reservations (`cpu.exclusive_addr = None`) [crates/zakuro-core/src/kernel/thread.rs:70-80]().

Sources:
- `crates/zakuro-core/src/kernel/thread.rs:25-81`

---

## 3. Priorities & Starvation Relief

Threads are prioritized numerically, where `0` represents the highest priority and `LOWEST_PRIORITY` (`0x3F`) represents the lowest priority [crates/zakuro-core/src/kernel/mod.rs:18-19]().

### Starvation Prevention
To prevent high-priority threads from permanently starving lower-priority background tasks, Zakuro implements a tick-based relief mechanism. 
- `STARVATION_TICKS` is defined as 4 frames worth of CPU cycles (`4 * crate::CYCLES_PER_FRAME`) [crates/zakuro-core/src/kernel/mod.rs:21-23]().
- The `Kernel` struct tracks a `relief` boolean flag that toggles to hand execution slices to lower-priority threads when a high-priority thread runs uninterrupted beyond the threshold [crates/zakuro-core/src/kernel/mod.rs:58-60]().
- `reschedule_pending` and `all_blocked` flags coordinate whether the system loop needs to invoke the scheduler or enter an idle wait state instead of spinning [crates/zakuro-core/src/kernel/mod.rs:52-57]().

Sources:
- `crates/zakuro-core/src/kernel/mod.rs:18-60`

---

# Page: Kernel Objects, IPC & Synchronization

# Kernel Objects, IPC & Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-core/src/kernel/ipc.rs](crates/zakuro-core/src/kernel/ipc.rs)
- [crates/zakuro-core/src/kernel/mod.rs](crates/zakuro-core/src/kernel/mod.rs)
- [crates/zakuro-core/src/kernel/object.rs](crates/zakuro-core/src/kernel/object.rs)
- [crates/zakuro-core/src/kernel/svc.rs](crates/zakuro-core/src/kernel/svc.rs)
- [crates/zakuro-core/src/kernel/sync.rs](crates/zakuro-core/src/kernel/sync.rs)
- [crates/zakuro-core/src/kernel/thread.rs](crates/zakuro-core/src/kernel/thread.rs)
- [crates/zakuro-core/src/services/dsp.rs](crates/zakuro-core/src/services/dsp.rs)

</details>



This page details the implementation of the CTR HLE kernel's object management subsystem, per-process handle tables, synchronization primitives (mutexes, events, semaphores, timers, and address arbiters), and Thread Local Storage (TLS) IPC command buffers.

---

## 1. Object Store and Handle Tables

The kernel manages kernel resources via a slab-allocated store (`ObjectStore`) and maps them to guest-visible indices via `HandleTable`. 

### `ObjectId` and `KObject`
Guest code interacts with kernel entities through handles, but the kernel internally tracks them using `ObjectId` slab indices [crates/zakuro-core/src/kernel/object.rs:17-20](). The `KObject` enum encapsulates all concrete kernel resource types:

* `Thread(ThreadId)` [crates/zakuro-core/src/kernel/object.rs:23]()
* `Event(Event)` [crates/zakuro-core/src/kernel/object.rs:24]()
* `Mutex(Mutex)` [crates/zakuro-core/src/kernel/object.rs:25]()
* `Semaphore(Semaphore)` [crates/zakuro-core/src/kernel/object.rs:26]()
* `Timer(Timer)` [crates/zakuro-core/src/kernel/object.rs:27]()
* `AddressArbiter(AddressArbiter)` [crates/zakuro-core/src/kernel/object.rs:28]()
* `SharedMemory(SharedMemory)` [crates/zakuro-core/src/kernel/object.rs:29]()
* `ClientSession(ClientSession)` [crates/zakuro-core/src/kernel/object.rs:31]()
* `ClientPort(String)` [crates/zakuro-core/src/kernel/object.rs:33]()
* `Process` [crates/zakuro-core/src/kernel/object.rs:34]()
* `ResourceLimit` [crates/zakuro-core/src/kernel/object.rs:35]()

### Slab Storage & Reference Counting
`ObjectStore` maintains a vector of optional slots and a vector of free indices for reuse [crates/zakuro-core/src/kernel/object.rs:87-90](). Each allocated slot tracks an internal `refcount` used by both guest handles and kernel subsystems to manage object lifecycles safely [crates/zakuro-core/src/kernel/object.rs:80-84](). `ObjectStore::add_ref` increments the reference count [crates/zakuro-core/src/kernel/object.rs:123-127](), and `ObjectStore::release` decrements it, purging the slab entry and recycling the index when the count reaches zero [crates/zakuro-core/src/kernel/object.rs:130-139]().

### Handle Tables & Pseudo-Handles
`HandleTable` maintains a bidirectional mapping between guest-provided `Handle` (`u32`) values and internal `ObjectId` entries [crates/zakuro-core/src/kernel/object.rs:155-161](). Real handles start at `0x0001_0000` to catch uninitialized handle bugs [crates/zakuro-core/src/kernel/object.rs:167-170](). 

Special pseudo-handles are resolved directly by SVC handlers without querying the handle table:
* `CURRENT_THREAD` (`0xFFFF_8000`) [crates/zakuro-core/src/kernel/object.rs:15]()
* `CURRENT_PROCESS` (`0xFFFF_8001`) [crates/zakuro-core/src/kernel/object.rs:14]()

Sources: `crates/zakuro-core/src/kernel/object.rs:1-226`

---

## 2. Synchronization Primitives

Synchronization primitives are stored inside `KObject` variants and managed via kernel wait queues and timer subsystems.

### Mutexes
The `Mutex` struct tracks an recursive lock owner (`Option<ThreadId>`) and a `lock_count` representing how many times the owning thread has acquired the mutex [crates/zakuro-core/src/kernel/sync.rs:47-53]().

### Events & Timers
Events (`Event`) and timers (`Timer`) support three reset behaviors defined by `ResetType` [crates/zakuro-core/src/kernel/sync.rs:8-17]():
1. `OneShot`: Releases exactly one waiting thread and automatically clears its signalled state.
2. `Sticky`: Remains signalled until explicitly cleared via system calls like `svcClearEvent` [crates/zakuro-core/src/kernel/svc.rs:66]().
3. `Pulse`: Releases waiters and immediately clears when signalled.

Timers track expiration ticks (`fire_at`) and periodic reload intervals (`interval`) [crates/zakuro-core/src/kernel/sync.rs:73-80]().

### Address Arbiters (Futexes)
`AddressArbiter` acts as the 3DS kernel equivalent of a futex, allowing threads to park on arbitrary virtual memory addresses [crates/zakuro-core/src/kernel/sync.rs:83-90](). Threads queue into `waiters: Vec<(ThreadId, VAddr)>` [crates/zakuro-core/src/kernel/sync.rs:89]() and are unblocked by `svcArbitrateAddress` based on `ArbitrationType` operations (e.g., `Signal`, `WaitIfLessThan`, `DecrementAndWaitIfLessThan`) [crates/zakuro-core/src/kernel/sync.rs:93-112]().

Sources: `crates/zakuro-core/src/kernel/sync.rs:1-134`

---

## 3. IPC Command Buffers and Descriptors

IPC communication relies on command buffers structured within Thread Local Storage (TLS).

### Command Buffer Layout
`CommandBuffer` reads and writes parameters directly to the thread's TLS IPC buffer area (`TLS_IPC_COMMAND_BUFFER`) [crates/zakuro-core/src/kernel/ipc.rs:87-110]().

The leading header word (`Header`) packs three fields [crates/zakuro-core/src/kernel/ipc.rs:8-30]():
* **Command ID** (bits 16–31): Service request identifier [crates/zakuro-core/src/kernel/ipc.rs:19-21]().
* **Normal Parameters** (bits 6–13): Count of inline 32-bit parameters [crates/zakuro-core/src/kernel/ipc.rs:23-25]().
* **Translate Parameters** (bits 0–5): Count of descriptor words following the normal parameters [crates/zakuro-core/src/kernel/ipc.rs:27-29]().

### Descriptors
`Descriptor` parses translation headers that dictate how handles, static buffers, and mapped memory regions are transferred between client and service processes [crates/zakuro-core/src/kernel/ipc.rs:32-69]():
* `Descriptor::Handles`: Transfers or copies object handles [crates/zakuro-core/src/kernel/ipc.rs:36]().
* `Descriptor::CurrentProcessId`: Substitutes the sender's process ID [crates/zakuro-core/src/kernel/ipc.rs:38]().
* `Descriptor::StaticBuffer`: Points to pre-allocated static receiver buffers [crates/zakuro-core/src/kernel/ipc.rs:40]().
* `Descriptor::MappedBuffer`: Creates temporary read/write windows into the sender's address space [crates/zakuro-core/src/kernel/ipc.rs:42]().

Sources: `crates/zakuro-core/src/kernel/ipc.rs:1-193`

---

## 4. Architecture & Data Flow Diagrams

### Diagram 1: Object Resolution and Handle Mapping
The following diagram illustrates how guest code presents a `Handle` to an SVC, which `HandleTable` resolves to an `ObjectId`, allowing `ObjectStore` to access the concrete `KObject`.

```mermaid
graph TD
    A["GuestCode"] -->|"svcFunction(handle)"| B["svc::dispatch"]
    B -->|"HandleTable::resolve(handle)"| C["HandleTable"]
    C -->|"ObjectId"| D["ObjectStore"]
    D -->|"ObjectStore::get(ObjectId)"| E["KObject"]
    
    sub:KObject["KObject Types"]
    E -->|Mutex| F["Mutex"]
    E -->|Event| G["Event"]
    E -->|Timer| H["Timer"]
    E -->|AddressArbiter| I["AddressArbiter"]
    E -->|ClientSession| J["ClientSession"]
```
Sources: `crates/zakuro-core/src/kernel/svc.rs:33-109`, `crates/zakuro-core/src/kernel/object.rs:21-36`, `crates/zakuro-core/src/kernel/object.rs:155-187`

### Diagram 2: IPC Command Buffer & TLS Data Flow
This diagram shows how IPC command structures flow between guest thread TLS memory, `CommandBuffer` helpers, and service dispatch handlers.

```mermaid
graph TD
    A["GuestThreadTLS"] -->|"TLS_IPC_COMMAND_BUFFER"| B["CommandBuffer::new"]
    B -->|"CommandBuffer::header"| C["Header"]
    C -->|"command_id()"| D["ServiceDispatcher"]
    B -->|"CommandBuffer::get"| E["NormalParameters"]
    B -->|"Descriptor::parse"| F["TranslateDescriptors"]
    D -->|"CommandBuffer::reply"| A
```
Sources: `crates/zakuro-core/src/kernel/ipc.rs:8-69`, `crates/zakuro-core/src/kernel/ipc.rs:87-128`, `crates/zakuro-core/src/services/dsp.rs:144-182`

---

# Page: Memory Subsystem

# Memory Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-common/src/memory_map.rs](crates/zakuro-common/src/memory_map.rs)
- [crates/zakuro-core/src/idle.rs](crates/zakuro-core/src/idle.rs)
- [crates/zakuro-core/src/memory/config.rs](crates/zakuro-core/src/memory/config.rs)
- [crates/zakuro-core/src/memory/mod.rs](crates/zakuro-core/src/memory/mod.rs)
- [crates/zakuro-core/src/memory/physical.rs](crates/zakuro-core/src/memory/physical.rs)
- [crates/zakuro-core/src/services/gsp.rs](crates/zakuro-core/src/services/gsp.rs)
- [crates/zakuro-cpu/src/lib.rs](crates/zakuro-cpu/src/lib.rs)
- [crates/zakuro-fs/src/ncch.rs](crates/zakuro-fs/src/ncch.rs)

</details>



## Purpose and Scope

The Memory Subsystem manages the 3DS guest virtual address space, physical memory allocations (FCRAM, VRAM, AXI WRAM, DSP RAM), guest page tables, permissions, memory states, configuration memory, shared kernel pages, and synchronization between host GPU rendering results and guest CPU accesses. 

Sources: `[crates/zakuro-core/src/memory/mod.rs:1-150]()`, `[crates/zakuro-common/src/memory_map.rs:1-102]()`

---

## Virtual and Physical Memory Layout

The 3DS features both physical memory regions and a segmented process virtual memory map defined in `zakuro-common`. Physical memory addresses include ARM9 RAM `[crates/zakuro-common/src/memory_map.rs:9-11]()`, I/O space `[crates/zakuro-common/src/memory_map.rs:13-14]()`, VRAM `[crates/zakuro-common/src/memory_map.rs:16-17]()`, DSP RAM `[crates/zakuro-common/src/memory_map.rs:19-20]()`, AXI WRAM `[crates/zakuro-common/src/memory_map.rs:22-23]()`, and FCRAM `[crates/zakuro-common/src/memory_map.rs:25-27]`.

Process virtual memory maps userland regions such as the process image (`PROCESS_IMAGE_VADDR`), control memory heap (`HEAP_VADDR`), shared memory blocks (`SHARED_MEMORY_VADDR`), the linear heap (`LINEAR_HEAP_VADDR_OLD3DS` / `LINEAR_HEAP_VADDR_NEW3DS`), VRAM mapping (`VRAM_VADDR`), configuration memory (`CONFIG_MEM_VADDR`), the shared status page (`SHARED_PAGE_VADDR`), and per-thread local storage areas (`TLS_AREA_VADDR`) `[crates/zakuro-common/src/memory_map.rs:33-72]()`.

Title compatibility with firmware versions determines linear heap base placement through `linear_heap_base()` `[crates/zakuro-common/src/memory_map.rs:81-93]()`.

Title: "Virtual-to-Physical Memory Subsystem Architecture"
```mermaid
graph TD
    subgraph "zakuro_common::memory_map"
        VM["Virtual Address Space\n(PROCESS_IMAGE_VADDR, HEAP_VADDR, LINEAR_HEAP_VADDR)"]
        PM["Physical Address Space\n(FCRAM_PADDR, VRAM_PADDR, AXI_WRAM_PADDR)"]
    end
    subgraph "zakuro_core::memory"
        MEM["Memory\n(read_table, write_table, mappings)"]
        PHYS["PhysicalMemory\n(fcram, vram, axi_wram, allocated)"]
    end
    VM -->|Page Tables & Mappings| MEM
    MEM -->|Host Pointers| PHYS
    PHYS -->|Physical Backing| PM
```
Sources: `[crates/zakuro-common/src/memory_map.rs:1-102](), [crates/zakuro-core/src/memory/mod.rs:66-101]()`

---

## FCRAM and Physical Allocation (`PhysicalMemory`)

Physical memory backing is managed by `PhysicalMemory` in `zakuro-core`. FCRAM is divided into three regions: `MemoryRegion::Application`, `MemoryRegion::System`, and `MemoryRegion::Base` `[crates/zakuro-core/src/memory/physical.rs:5-12]()`. 

Allocation behaviors are split into two primary strategies:
* `allocate()`: Standard bottom-up contiguous allocation of physical blocks `[crates/zakuro-core/src/memory/physical.rs:104-135]()`.
* `allocate_top()`: Top-down contiguous allocation utilized for process code, stack, and heap. This leaves the bottom of the region open for the linear heap, preserving address predictability that software and cheats rely upon `[crates/zakuro-core/src/memory/physical.rs:137-171]()`.

Freeing physical blocks is handled by `PhysicalMemory::free()` which resets the allocation bitmap bit flags `[crates/zakuro-core/src/memory/physical.rs:173-180]()`.

Sources: `[crates/zakuro-core/src/memory/physical.rs:1-180]()`

---

## Page Tables, Permissions, and GPU Synchronization (`Memory`)

The `Memory` struct acts as the primary bus interface and guest MMU manager. It maintains page tables (`read_table`, `write_table`, `cpu_read_table`, `cpu_write_table`) pointing to host allocations `[crates/zakuro-core/src/memory/mod.rs:66-86]()`.

### Page Permissions and States
Page permissions are governed by the `Permission` bitflags (`Permission::READ`, `Permission::WRITE`, `Permission::EXECUTE`, along with helper constants `Permission::RW` and `Permission::RX`) `[crates/zakuro-core/src/memory:14-27]()`. Memory states reported via `svcQueryMemory` are classified by the `MemoryState` enum (`Free`, `Reserved`, `Io`, `Static`, `Code`, `Private`, `Shared`, `Continuous`, `Aliased`, `Alias`, `AliasCode`, `Locked`) `[crates/zakuro-core/src/memory/mod.rs:29-45]()`.

### GPU Synchronization (`GpuSync`)
To coordinate rendering output between the host GPU and guest CPU reads/writes, `Memory` implements a `GpuSync` mechanism `[crates/zakuro-core/src/memory/mod.rs:117-133]`. When guest code reads or writes to a VRAM or linear heap region that the host GPU has drawn into, null page entries in `cpu_read_table` or `cpu_write_table` trigger synchronization callbacks (`sync` and `sync_write`), flushing GPU render targets back into guest memory before the CPU proceeds.

Title: "Page Table Dispatch and GPU Sync Flow"
```mermaid
graph TD
    subgraph "zakuro_cpu"
        CPU["Bus Implementation\n(read32 / write32)"]
    end
    subgraph "zakuro_core::memory"
        M["Memory Struct"]
        RT["read_table / cpu_read_table"]
        WT["write_table / cpu_write_table"]
        GS["GpuSync\n(sync / sync_write)"]
        PHYS["PhysicalMemory"]
    end
    CPU -->|Guest Virtual Address| M
    M -->|Lookup Page Index| RT
    RT -->|Null Pointer / Guarded| GS
    GS -->|Flush Host GPU Target| M
    M -->|Valid Host Pointer| PHYS
```
Sources: `[crates/zakuro-core/src/memory/mod.rs:66-133]()`

---

## Config Memory and Shared Pages (`config.rs`)

The kernel exposes two read-only pages mapped into AXI WRAM: configuration memory (`CONFIG_MEM_VADDR`) and the live shared status page (`SHARED_PAGE_VADDR`) `[crates/zakuro-common/src/memory_map.rs:58-64]()`.

### Configuration Memory
`init_config_mem()` initializes hardware and firmware metadata at `CONFIG_MEM_VADDR` `[crates/zakuro-core/src/memory/config.rs:23-59]()`. It sets kernel versions, SDK versions, system modes, and application memory parameters.

### Shared Status Page
`init_shared_page()` and `update_datetime()` populate time slots, MAC addresses (`MAC_ADDRESS`), Wi-Fi status flags, battery state, and the 3D stereoscopic slider position (`set_slider_3d()`) `[crates/zakuro-core/src/memory/config.rs:60-120]()`. Time synchronization is maintained relative to emulation ticks to prevent the clock from jumping backwards during frame pacing.

Sources: `[crates/zakuro-core/src/memory/config.rs:1-120]()`, `[crates/zakuro-common/src/memory_map.rs:58-64]()`

---

# Page: Title Loading & Module Linking

# Title Loading & Module Linking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-core/src/cro/format.rs](crates/zakuro-core/src/cro/format.rs)
- [crates/zakuro-core/src/cro/mod.rs](crates/zakuro-core/src/cro/mod.rs)
- [crates/zakuro-core/src/loader.rs](crates/zakuro-core/src/loader.rs)
- [crates/zakuro-core/src/services/ldr_ro.rs](crates/zakuro-core/src/services/ldr_ro.rs)
- [crates/zakuro-gpu/src/interpolation.rs](crates/zakuro-gpu/src/interpolation.rs)

</details>



This page documents the boot pipeline, ExHeader parsing, memory mapping (code/BSS/stack), dynamic module management (`ldr:ro` and CRO/CRS formats), and the attachment of updates and downloadable content (DLC) in Zakuro.

---

## 1. Boot Pipeline & Exheader Parsing

The title loading pipeline begins in `loader::load`, which transforms a compressed or containerized 3DS ROM into a running emulation process [crates/zakuro-core/src/loader.rs:1-68](). 

When a ROM path and configuration are supplied to `loader::load`, the system performs the following sequence:
1. Loads the container using `zakuro_fs::Title::load` [crates/zakuro-core/src/loader.rs:66]().
2. Attaches updates and mods via `attach_update` and `crate::mods::lay` [crates/zakuro-core/src/loader.rs:68-69]().
3. Discovers and loads DLC via `load_dlc` [crates/zakuro-core/src/loader.rs:70]().
4. Parses the `ExHeader` structure from the title container to extract memory types, system modes, stack sizes, and thread priorities [crates/zakuro-core/src/loader.rs:72-127]().
5. Configures the system console model, memory manager, and kernel environment [crates/zakuro-core/src/loader.rs:82-117]().
6. Maps special memory pages, code segments, and the main thread stack [crates/zakuro-core/src/loader.rs:119-122]().
7. Spawns the main thread at the `.text` entry point defined in the ExHeader [crates/zakuro-core/src/loader.rs:125-136]().

```mermaid
graph TD
    A["loader::load"] --> B["zakuro_fs::Title::load"]
    B --> C["loader::attach_update"]
    C --> D["zakuro::mods::lay"]
    D --> E["loader::load_dlc"]
    E --> F["ExHeader Parsing"]
    F --> G["System::new & Memory::new"]
    G --> H["kernel::Kernel::new"]
    H --> I["loader::map_code & map_stack"]
    I --> J["kernel::Kernel::create_thread"]

    sub5["Sources: crates/zakuro-core/src/loader.rs:65-136"]
    style sub5 fill:none,stroke:none
```
Sources: `crates/zakuro-core/src/loader.rs:65-136`

---

## 2. Code, Data, and BSS Memory Mapping

Once the ExHeader is validated and system parameters are determined, the loader maps the executable's segments into the virtual address space managed by `memory::Memory` [crates/zakuro-core/src/loader.rs:119-122]().

- **Special Pages**: Mapped via `map_special_pages` to set up shared memory regions, configuration blocks, and hardware IO vectors [crates/zakuro-core/src/loader.rs:119]().
- **Code & BSS**: `map_code` reads the segments defined in the ExHeader/ExeFS, allocating physical backing and mapping virtual pages with appropriate permissions (`Permission::RW`, `Permission::EXECUTE`) [crates/zakuro-core/src/loader.rs:120]().
- **Stack & TLS**: `map_stack` provisions the stack space ending right before `SHARED_MEMORY_VADDR` (`0x1FF0_0000`) [crates/zakuro-core/src/loader.rs:61-63,121](). The main thread's Thread Local Storage (TLS) page is subsequently mapped via `system.map_tls_page(main)` [crates/zakuro-core/src/loader.rs:136]().

```mermaid
graph TD
    K["loader::load"] --> L["loader::map_special_pages"]
    K --> M["loader::map_code"]
    K --> N["loader::map_stack"]
    K --> O["System::map_tls_page"]

    sub6["Sources: crates/zakuro-core/src/loader.rs:119-136"]
    style sub6 fill:none,stroke:none
```
Sources: `crates/zakuro-core/src/loader.rs:119-136`

---

## 3. Dynamic Module Subsystem (`ldr:ro` & CRO/CRS)

Dynamic modules (CRO - Code Redirectable Object, and CRS - Code Redirectable Static) are managed by the `ldr:ro` service handler [crates/zakuro-core/src/services/ldr_ro.rs:1-121]() working in tandem with the `CroManager` [crates/zakuro-core/src/cro/mod.rs:28-40]().

### Service Dispatch and Relocation
The `ldr_ro::handle` function intercepts SVC-driven IPC commands from the guest application:
- `INITIALIZE`: Sets up the CRS static module buffer [crates/zakuro-core/src/services/ldr_ro.rs:27-41]().
- `LOAD_CRO` / `LOAD_CRO_NEW`: Copies the module into isolated physical blocks via `copy_in`, loads segment layouts, resolves internal and external relocations, and invokes `system.cro.load` [crates/zakuro-core/src/services/ldr_ro.rs:51-98]().
- `UNLOAD_CRO`: Unmaps memory, updates export tables, and removes the module from the active tracking lists via `system.cro.unload` [crates/zakuro-core/src/services/ldr_ro.rs:101-111]().

```mermaid
graph TD
    P["ldr_ro::handle"] --> Q{"command_id"}
    Q -->|"INITIALIZE"| R["cro::CroManager::initialize"]
    Q -->|"LOAD_CRO"| S["ldr_ro::copy_in"]
    S --> T["cro::CroManager::load"]
    T --> U["ldr_ro::copy_back & shrink"]
    Q -->|"UNLOAD_CRO"| V["cro::CroManager::unload"]

    sub7["Sources: crates/zakuro-core/src/services/ldr_ro.rs:22-111, crates/zakuro-core/src/cro/mod.rs:28-40"]
    style sub7 fill:none,stroke:none
```
Sources: `crates/zakuro-core/src/services/ldr_ro.rs:22-111`, `crates/zakuro-core/src/cro/mod.rs:28-40`

---

## 4. Update and DLC Attachment

Titles often have associated update files and downloadable content (DLC) containers that modify the root filesystem or override specific executables.

- **Update Attachment**: `attach_update` loads a 3DS update file (`zakuro_fs::Update`) and verifies whether its low-order title ID matches the base program via `same_game` [crates/zakuro-core/src/loader.rs:20-42](). If valid, the update is registered onto the `Title` instance.
- **DLC Loading**: `load_dlc` scans candidate paths for DLC containers (`zakuro_fs::Dlc`), filters them against the title's program ID, and returns a collection of validated DLC metadata structures attached to `System::dlc` [crates/zakuro-core/src/loader.rs:45-60,94]().

```mermaid
graph TD
    W["loader::load"] --> X["zakuro_fs::Update::load"]
    X --> Y["loader::same_game"]
    Y -->|"Match"| Z["Title::attach_update"]
    W --> AA["loader::load_dlc"]
    AA --> AB["zakuro_fs::Dlc::load"]

    sub8["Sources: crates/zakuro-core/src/loader.rs:20-60"]
    style sub8 fill:none,stroke:none
```
Sources: `crates/zakuro-core/src/loader.rs:20-60`

---

# Page: Save States, Cheats & Enhancements

# Save States, Cheats & Enhancements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-core/src/cheats.rs](crates/zakuro-core/src/cheats.rs)
- [crates/zakuro-core/src/enhancements.rs](crates/zakuro-core/src/enhancements.rs)
- [crates/zakuro-core/src/enhancements.txt](crates/zakuro-core/src/enhancements.txt)
- [crates/zakuro-core/src/replay.rs](crates/zakuro-core/src/replay.rs)
- [crates/zakuro-core/src/services/hid.rs](crates/zakuro-core/src/services/hid.rs)
- [crates/zakuro-core/src/state/arrays.rs](crates/zakuro-core/src/state/arrays.rs)
- [crates/zakuro-core/src/state/mod.rs](crates/zakuro-core/src/state/mod.rs)
- [crates/zakuro/src/gamepad.rs](crates/zakuro/src/gamepad.rs)
- [crates/zakuro/src/input.rs](crates/zakuro/src/input.rs)

</details>



This section details the subsystems responsible for runtime persistence (save states), custom code execution (Gateway/Action Replay cheat engine and builtin enhancements), and input management (keyboard/gamepad mapping, recording, and deterministic replay).

---

## 1. State Serialization (`zakuro-core/src/state/`)

Zakuro provides full system state serialization, capturing the state of the CPU, HLE kernel, active services, open files, dynamic CRO modules, GPU context, and physical memory regions (`FCRAM`, `VRAM`, `DSP RAM`, `AXI WRAM`). 

When `System::save_state` is invoked [crates/zakuro-core/src/state/mod.rs:95](), the GPU writes back any uncommitted cache lines via `gpu.write_back_all` [crates/zakuro-core/src/state/mod.rs:98-99](). Non-memory state is serialized using the `postcard` format into a `SavedRef` structure containing:
- `cpu`: ARM11 CPU core state [crates/zakuro-core/src/state/mod.rs:29]()
- `kernel`: Kernel handles, objects, and scheduler state [crates/zakuro-core/src/state/mod.rs:30]()
- `services`: Active service states (HID, FS, GSP, etc.) [crates/zakuro-core/src/state/mod.rs:31]()
- `files`: Open filesystem handles and states [crates/zakuro-core/src/state/mod.rs:32]()
- `cro`: Dynamically loaded module manager [crates/zakuro-core/src/state/mod.rs:33]()
- `gpu`: PICA200 GPU state (`GpuState`) [crates/zakuro-core/src/state/mod.rs:34]()
- `map`: Virtual memory mapping state [crates/zakuro-core/src/state/mod.rs:35]()
- `console`: Execution metrics, clock data, frame counts, and active enhancements [crates/zakuro-core/src/state/mod.rs:53-73]()

The binary layout of a saved state file is structured sequentially:
1. Magic bytes: `ZAKUROST` [crates/zakuro-core/src/state/mod.rs:22]().
2. Version string length and UTF-8 version bytes (`CARGO_PKG_VERSION`) [crates/zakuro-core/src/state/mod.rs:142-143]().
3. Target Program ID (`u64`) [crates/zakuro-core/src/state/mod.rs:144]().
4. Serialized `SavedRef` section [crates/zakuro-core/src/state/mod.rs:138,145]().
5. Physical memory sections (`fcram`, `vram`, `dsp_ram`, `axi_wram`) [crates/zakuro-core/src/state/mod.rs:146-149]().

```mermaid
graph TD
    A["System::save_state"] --> B["gpu.write_back_all"]
    B --> C["postcard::to_allocvec(SavedRef)"]
    C --> D["Append MAGIC (ZAKUROST)"]
    D --> E["Append Version & Program ID"]
    E --> F["Append Serialized State Section"]
    F --> G["Append Physical RAM Blocks (FCRAM, VRAM, DSP, AXI)"]
    
    classDef default font-family:monospace;
```
Sources: `crates/zakuro-core/src/state/mod.rs:95-151`

---

## 2. Cheat Engine (`zakuro-core/src/cheats.rs`)

The cheat engine supports Citra and Azahar compatible cheat files located at `cheats/<program_id>.txt` [crates/zakuro-core/src/cheats.rs:1-3](). 

### Parsing and Execution
Cheats are parsed via `cheats::parse()` [crates/zakuro-core/src/cheats.rs:102](). Each cheat contains a title enclosed in brackets (`[Cheat Name]`), optional notes prefixed by `*`, an optional activation flag `*citra_enabled`, and a series of 17-character hexadecimal lines representing Gateway / Action Replay codes (`XXXXXXXX YYYYYYYY`) [crates/zakuro-core/src/cheats.rs:53,117-128]().

Line types are determined by the leading nibble of the first 32-bit word (`Line::parse`) [crates/zakuro-core/src/cheats.rs:66]():
- `0x0`: Write 32-bit/16-bit/8-bit value to address.
- `0xD`: Control flow, conditional checks, pointers, and looping constructs managed via an internal `State` machine [crates/zakuro-core/src/cheats.rs:163-173]().

To prevent infinite loops during cheat execution, individual cheat scripts are bounded by `MOST_STEPS` (100,000 operations per frame) [crates/zakuro-core/src/cheats.rs:55-57]().

```mermaid
graph TD
    A["cheats::load"] --> B["cheats::parse"]
    B --> C["Cheat structs created"]
    C --> D["Line::parse"]
    D --> E["Execute Code Lines per Frame"]
    E --> F["CodeRanges::of"]
    F --> G["Track Overwrote Bytes (Overwrote struct)"]
    
    classDef default font-family:monospace;
```
Sources: `crates/zakuro-core/src/cheats.rs:1-197`

---

## 3. Builtin Enhancements (`zakuro-core/src/enhancements.rs`)

Enhancements are community-vetted patches (such as 60 FPS modifications) embedded in `crates/zakuro-core/src/enhancements.txt` [crates/zakuro-core/src/enhancements.rs:1-10](). 

### Build Matching & Integration
The engine inspects the running title to determine its exact build identifier using `enhancements::build()` [crates/zakuro-core/src/enhancements.rs:24]():
- **Updates**: Formats as `update <major>.<minor>` [crates/zakuro-core/src/enhancements.rs:26]().
- **Cartridges**: Formats as `rev<remaster_version>` [crates/zakuro-core/src/enhancements.rs:27]().

Enhancements matching the current title ID and build are exposed as builtin cheats (`builtin = true`) [crates/zakuro-core/src/enhancements.rs:63-75](). When toggled on, changes are tracked in `Console::enhancements` so that disabling an enhancement successfully restores original memory bytes [crates/zakuro-core/src/state/mod.rs:71-72]().

```mermaid
graph TD
    A["enhancements::for_title"] --> B["Parse enhancements.txt"]
    B --> C["Match TitleID & Build String"]
    C --> D["enhancements::cheats"]
    D --> E["Construct builtin Cheat with builtin = true"]
    E --> F["System::save_state / load_state preserves overwrites"]
    
    classDef default font-family:monospace;
```
Sources: `crates/zakuro-core/src/enhancements.rs:1-75`, `crates/zakuro-core/src/state/mod.rs:71-72`

---

## 4. Input Recording & Replay (`zakuro-core/src/replay.rs`)

Deterministic input logging allows recording and replaying user sessions.

### Input Structures & Delta Compression
Inputs are encapsulated in `InputState` [crates/zakuro-core/src/services/hid.rs:63-79](), which tracks:
- `buttons`: Bitflags representing 3DS physical buttons via `PadState` [crates/zakuro-core/src/services/hid.rs:32-60]()
- `circle_x`, `circle_y`: Circle pad axes (`-1.0` to `1.0`) [crates/zakuro-core/src/services/hid.rs:67-69]()
- `c_stick_x`, `c_stick_y`: New 3DS C-stick axes [crates/zakuro-core/src/services/hid.rs:70-72]()
- `touch`: Screen coordinate tuples `Option<(u16, u16)>` [crates/zakuro-core/src/services/hid.rs:73-74]()
- `tilt`: Motion/gyro simulation axes `[f32; 2]` [crates/zakuro-core/src/services/hid.rs:75-78]()

The `Recorder` struct logs input state changes delta-encoded by frame number to disk, prefixed by the session's starting clock [crates/zakuro-core/src/replay.rs:12-25](). Conversely, `Replay` parses the recording file and feeds back matching input states during emulation steps [crates/zakuro-core/src/replay.rs:51-112]().

### Frontend Input Sources
The frontend aggregates inputs from two primary sources:
1. **Keyboard (`Keyboard`)**: Maps host keys (`winit::keyboard::KeyCode`) to `PadState` bits, circle pad direction vectors, and mouse tilt [crates/zakuro/src/input.rs:1-106](). Opposite directional keys cancel out [crates/zakuro/src/input.rs:91-92]().
2. **Gamepads (`Gamepads`)**: Integrates with `gilrs` to map physical controllers, supporting deadzones and axis mappings [crates/zakuro/src/gamepad.rs:1-89]().

```mermaid
graph TD
    A["Keyboard::key / touch / tilt"] --> C["Keyboard::state"]
    B["Gamepads::poll / apply"] --> C
    C --> D["InputState"]
    D --> E["Recorder::record"]
    D --> F["HID Shared Memory Block (hid.rs)"]
    E --> G["Recording File (.txt)"]
    G --> H["Replay::open / input"]
    H --> F
    
    classDef default font-family:monospace;
```
Sources: `crates/zakuro-core/src/replay.rs:1-114`, `crates/zakuro-core/src/services/hid.rs:30-105`, `crates/zakuro/src/input.rs:1-106`, `crates/zakuro/src/gamepad.rs:1-89`

---

# Page: CPU Emulation (zakuro-cpu)

# CPU Emulation (zakuro-cpu)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-core/src/idle.rs](crates/zakuro-core/src/idle.rs)
- [crates/zakuro-core/src/memory/mod.rs](crates/zakuro-core/src/memory/mod.rs)
- [crates/zakuro-cpu/src/arm/mod.rs](crates/zakuro-cpu/src/arm/mod.rs)
- [crates/zakuro-cpu/src/lib.rs](crates/zakuro-cpu/src/lib.rs)

</details>



The `zakuro-cpu` crate implements an ARM11 MPCore (ARMv6K) CPU emulator [crates/zakuro-cpu/src/lib.rs:1-8], providing both an interpreter for instruction execution and the interface required for Ahead-Of-Time (AOT) recompiled code integration. It models the CPU registers, banked registers for exception modes, the Program Status Registers (CPSR/SPSR), the CP15 system control coprocessor, and the VFPv2 floating-point unit.

For details on individual sub-topics, see the respective child pages:
- ARM & Thumb Instruction Decoding: See [ARM & Thumb Instruction Decoding](#3.1)
- VFP Floating Point: See [VFP Floating Point](#3.2)
- CPU Test Suite: See [CPU Test Suite](#3.3)
- AOT Recompiled Code Integration: See [AOT Recompiled Code Integration](#3.4)

---

## 3.1. ARM & Thumb Instruction Decoding

Instruction emulation is divided into ARM-state and Thumb-state decoders. The ARM state decoder [crates/zakuro-cpu/src/arm/mod.rs:1-164] handles condition code checking via `zakuro_cpu::psr::check_condition` and dispatches instructions to specialized submodules: `alu`, `dataproc`, `loadstore`, `multiply`, `media`, `misc`, and `shifter`. Similarly, `thumb.rs` handles 16-bit and 32-bit Thumb/Thumb-2 instructions. 

The core state struct `zakuro_cpu::Cpu` [crates/zakuro-cpu/src/lib.rs:56-82] maintains the general-purpose registers `regs`, status registers `cpsr` and `spsr`, banked registers, VFP context, and CP15 state. Interactions with memory and external devices occur via the `zakuro_cpu::Bus` trait [crates/zakuro-cpu/src/lib.rs:14-33], which defines read, write, and instruction fetch primitives.

```mermaid
graph TD
    BusTrait["zakuro_cpu::Bus"] --> CpuStruct["zakuro_cpu::Cpu"]
    CpuStruct --> ArmExec["zakuro_cpu::arm::execute"]
    ArmExec --> DataProc["zakuro_cpu::arm::dataproc"]
    ArmExec --> LoadStore["zakuro_cpu::arm::loadstore"]
    ArmExec --> Multiply["zakuro_cpu::arm::multiply"]
    ArmExec --> Misc["zakuro_cpu::arm::misc"]
    ArmExec --> Shifter["zakuro_cpu::arm::shifter"]
    CpuStruct --> ThumbExec["zakuro_cpu::thumb::execute"]
```
*Sources: [crates/zakuro-cpu/src/lib.rs:14-33](), [crates/zakuro-cpu/src/lib.rs:56-82](), [crates/zakuro-cpu/src/arm/mod.rs:1-49]()*

For deep technical details on decoding logic, shift operations, PSR modifications, and CP15 register handling, refer to [ARM & Thumb Instruction Decoding](#3.1).

---

## 3.2. VFP Floating Point

The VFP submodule (`vfp.rs`) models the Vector Floating-Point coprocessor (VFPv2) present on the ARM11 MPCore. It maintains a dedicated 32-entry register file, the Floating-Point Status and Control Register (`fpscr`), and the Floating-Point Exception Control Register (`fpexc`) [crates/zakuro-cpu/src/lib.rs:127-130]. It processes single-precision and double-precision data-processing operations, register transfers, and coprocessor load/store instructions [crates/zakuro-cpu/src/arm/mod.rs:38-45].

For information on VFP register banking, vector modes, instruction handlers, and specific floating-point test vectors, refer to [VFP Floating Point](#3.2).

*Sources: [crates/zakuro-cpu/src/lib.rs:69](), [crates/zakuro-cpu/src/lib.rs:127-130](), [crates/zakuro-cpu/src/arm/mod.rs:38-45]*

---

## 3.3. CPU Test Suite

To ensure high fidelity in instruction emulation, `zakuro-cpu` relies on an extensive test suite located under the `tests/` directory (`tests/arm.rs`, `tests/thumb.rs`). These tests validate individual instruction semantics, flag generation, and edge cases against expected CPU snapshots.

For details on the common test harness, verification procedures, and instructions on how to contribute new instruction tests, refer to [CPU Test Suite](#3.3).

*Sources: [crates/zakuro-cpu/src/lib.rs:1-8]*

---

## 3.4. AOT Recompiled Code Integration

Beyond the interpreter, `zakuro-cpu` provides the ABI boundaries and linkage structures necessary for Ahead-Of-Time (AOT) recompiled code integration (`recompiled.rs`). This allows translated guest functions to execute with direct host native performance while interfacing with the interpreter state, memory bus, and exception handling routines via the `recomp-abi`.

For details on library loading, hot-swapping recompiled modules, linked code execution, and stale-code detection mechanisms, refer to [AOT Recompiled Code Integration](#3.4).

*Sources: [crates/zakuro-cpu/src/lib.rs:1-8]*

---

# Page: ARM & Thumb Instruction Decoding

# ARM & Thumb Instruction Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-cpu/src/arm/alu.rs](crates/zakuro-cpu/src/arm/alu.rs)
- [crates/zakuro-cpu/src/arm/mod.rs](crates/zakuro-cpu/src/arm/mod.rs)
- [crates/zakuro-cpu/src/cp15.rs](crates/zakuro-cpu/src/cp15.rs)
- [crates/zakuro-cpu/src/psr.rs](crates/zakuro-cpu/src/psr.rs)
- [crates/zakuro-cpu/src/thumb.rs](crates/zakuro-cpu/src/thumb.rs)

</details>



This page details the instruction decoding, execution dispatch, arithmetic primitives, status registers, and system control coprocessor functionality implemented within the `zakuro-cpu` crate. This subsystem forms the core interpreter layer for ARM11 instruction execution.

---

## ARM Instruction Decoding Pipeline

The ARM instruction decoder processes 32-bit opcodes by inspecting the top four condition bits and slicing the primary opcode fields. The central entry point for ARM-state instructions is `arm::execute`, which handles conditional execution predicates before dispatching to specific functional modules [crates/zakuro-cpu/src/arm/mod.rs:16-49]().

```mermaid
graph TD
    A["arm::execute"] --> B{"cond == 0xF?"}
    B -- "Yes" --> C["unconditional"]
    B -- "No" --> D{"check_condition(cond, &cpu.cpsr)"}
    D -- "False" --> E["Return None"]
    D -- "True" --> F["bits(op, 25, 27)"]
    F --> G["0b000: decode_dataproc_register"]
    F --> H["0b001: decode_dataproc_immediate"]
    F --> I["0b010 / 0b011: loadstore::single"]
    F --> J["0b100: loadstore::block"]
    F --> K["0b101: misc::branch"]
    F --> L["0b110: vfp::coprocessor_load_store"]
    F --> M["0b111: coprocessor / vfp / svc"]
```
Sources: `crates/zakuro-cpu/src/arm/mod.rs:16-49`

Data-processing instructions with register operands (`0b000`) undergo secondary sub-decoding in `decode_dataproc_register` to isolate multiplications, synchronization primitives, extra load/stores, and status register transfers [crates/zakuro-cpu/src/arm/mod.rs:54-87](). Miscellaneous operations like `CLZ`, `MSR`, `MRS`, and breakpoint instructions are parsed via `decode_misc` [crates/zakuro-cpu/src/arm/mod.rs:89-115]().

Sources: `crates/zakuro-cpu/src/arm/mod.rs:16-164`

---

## Arithmetic, Shift, and ALU Primitives

Arithmetic helpers used across both ARM and Thumb decoders reside in `arm::alu`. These functions compute flag states (`N`, `Z`, `C`, `V`) according to ARM architectural specifications without mutating register files directly [crates/zakuro-cpu/src/arm/alu.rs:1-79]().

- `add_with_flags`: Performs 32-bit addition, returning `(result, carry, overflow)` [crates/zakuro-cpu/src/arm/alu.rs:4-8]()
- `adc_with_flags`: Adds with carry-in bit [crates/zakuro-cpu/src/arm/alu.rs:11-17]()
- `sub_with_flags`: Performs subtraction where the carry flag represents a non-borrow condition (`a >= b`) [crates/zakuro-cpu/src/arm/alu.rs:20-26]()
- `sbc_with_flags`: Subtracts with carry-in (`!borrow`) [crates/zakuro-cpu/src/arm/alu.rs:29-36]()
- `signed_saturate` / `unsigned_saturate`: Implements `SSAT` and `USAT` clamping logic with saturation flag tracking [crates/zakuro-cpu/src/arm/alu.rs:50-79]()

Sources: `crates/zakuro-cpu/src/arm/alu.rs:1-80`

---

## Thumb Instruction Decoding

Thumb-state 16-bit instructions are decoded in `thumb::execute`. The decoder slices bits `13` through `15` to route instructions to specific format handlers, ranging from immediate shifts and register arithmetic to block memory transfers [crates/zakuro-cpu/src/thumb.rs:9-54]().

- Format 1 (`shift_immediate`): Executes logical and arithmetic shifts by immediate value [crates/zakuro-cpu/src/thumb.rs:58-69]()
- Format 2 (`add_subtract`): Handles register/3-bit immediate additions and subtractions with flag updates [crates/zakuro-cpu/src/thumb.rs:73-95]()
- Format 3 (`immediate_ops`): Processes `MOV`, `CMP`, `ADD`, and `SUB` operations with 8-bit immediates [crates/zakuro-cpu/src/thumb.rs:99-133]()
- Format 4 (`alu_operations`): Decodes 16-bit ALU operations utilizing register banks and carry-in parameters [crates/zakuro-cpu/src/thumb.rs:137-228]()

Sources: `crates/zakuro-cpu/src/thumb.rs:9-228`

---

## Program Status Register & Condition Codes

The Program Status Register (`Psr`) encapsulates CPU flags, execution state (`thumb`), interrupt masks (`a`, `i`, `f`), and processor execution modes (`Mode`) [crates/zakuro-cpu/src/psr.rs:5-71]().

```mermaid
graph TD
    A["Psr Struct"] --> B["Flags: n, z, c, v, q"]
    A --> C["SIMD: ge (0 to 15)"]
    A --> D["Control: e, a, i, f, thumb"]
    A --> E["Mode: Mode::User / Supervisor / System / etc"]
    E --> F["Psr::to_bits / Psr::from_bits"]
    E --> G["Psr::write_masked"]
    H["check_condition"] --> I["Evaluates Condition enum against Psr flags"]
```
Sources: `crates/zakuro-cpu/src/psr.rs:5-201`

Condition checking is centralized in `check_condition`, which maps condition codes (0x0 to 0xE) to flag combinations across `n`, `z`, `c`, and `v` [crates/zakuro-cpu/src/psr.rs:183-201](). `Psr::write_masked` enforces privileged mode restrictions when updating control and extension bytes via `MSR` instructions [crates/zakuro-cpu/src/psr.rs:106-131]().

Sources: `crates/zakuro-cpu/src/psr.rs:5-201`

---

## System Control Coprocessor (CP15)

The `Cp15` structure simulates the ARM11 system control coprocessor, handling coprocessor register reads (`MRC`) and writes (`MCR`) [crates/zakuro-cpu/src/cp15.rs:3-77]().

```mermaid
graph TD
    A["CP15 Request"] --> B{"Access Mode"}
    B -- "MRC" --> C["Cp15::read"]
    B -- "MCR" --> D["Cp15::write"]
    C --> E["Match (opc1, crn, crm, opc2)"]
    E --> F["Return Main ID (0x410FB024) / Cache Type / Control / Thread IDs"]
    D --> G["Update Control / Thread ID Registers"]
    D --> H["Cache Maintenance c7: Set icache_invalidated = true"]
    H --> I["Cp15::take_invalidations"]
```
Sources: `crates/zakuro-cpu/src/cp15.rs:3-77`

Thread ID registers (`thread_id_rw`, `thread_id_ro`, `thread_id_priv`) map to coprocessor registers `c13`, while cache maintenance operations set invalidation flags consumed by the JIT or interpreter synchronization routines [crates/zakuro-cpu/src/cp15.rs:5-77]().

Sources: `crates/zakuro-cpu/src/cp15.rs:3-77`

---

# Page: VFP Floating Point

# VFP Floating Point

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-cpu/src/vfp.rs](crates/zakuro-cpu/src/vfp.rs)
- [crates/zakuro-cpu/tests/vfp.rs](crates/zakuro-cpu/tests/vfp.rs)

</details>



This page covers section 3.2 of the Zakuro emulator specification, detailing the implementation of the VFPv2 (Vector Floating Point) register file, arithmetic and data-processing instruction emulation, special floating-point modes like flush-to-zero, and the accompanying test suite located in `zakuro-cpu`.

---

## 1. Register File and State Structure

The VFPv2 subsystem is implemented in `crates/zakuro-cpu/src/vfp.rs`. The core architectural state is encapsulated within the `Vfp` struct, which maintains 32 single-precision scalar registers (`s0` through `s31`), the Floating-Point Status and Control Register (`fpscr`), and the Floating-Point Exception Register (`fpexc`) [crates/zakuro-cpu/src/vfp.rs:14-21].

Double-precision registers (`d0` through `d15`) overlap with the single-precision bank: a double-precision register `dN` occupies the low word `s(2N)` and the high word `s(2N+1)` [crates/zakuro-cpu/src/vfp.rs:16].

```mermaid
graph TD
    subgraph "Natural Language Space: VFP State & Register Aliasing"
      A["Single-Precision Bank s0..s31"] --> B["Raw Bit Array regs: [u32; 32]"]
      C["Double-Precision Bank d0..d15"] --> B
      D["Control Registers"] --> E["fpscr: u32"]
      D --> F["fpexc: u32"]
    end

    subgraph "Code Entity Space: zakuro-cpu/src/vfp.rs"
      G["Vfp struct"] --> H["regs: [u32; 32]"]
      G --> I["fpscr: u32"]
      G --> J["fpexc: u32"]
      K["Vfp::get_f32(index)"] --> H
      L["Vfp::set_f32(index, value)"] --> H
      M["Vfp::get_f64(index)"] --> H
      N["Vfp::set_f64(index, value)"] --> H
    end

    B -.-> H
    E -.-> I
    F -.-> J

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
    style K fill:none,stroke:#000,stroke-width:2px
    style L fill:none,stroke:#000,stroke-width:2px
    style M fill:none,stroke:#000,stroke-width:2px
    style N fill:none,stroke:#000,stroke-width:2px
```

The `Vfp` structure is initialized via `Vfp::new()`, which sets `fpexc` with bit 30 enabled (`EN`), signaling that the coprocessor is active for thread execution [crates/zakuro-cpu/src/vfp.rs:30-36]. Accessor functions `get_f32`, `set_f32`, `get_f64`, and `set_f64` handle bit-casting and register bank indexing [crates/zakuro-cpu/src/vfp.rs:39-61]. Register decoding helper functions `sreg` and `dreg` compute the exact indices given register numbers and extension bits [crates/zakuro-cpu/src/vfp.rs:99-107].

Sources: `crates/zakuro-cpu/src/vfp.rs:1-107`

---

## 2. Instruction Emulation & Data Processing

VFP data processing instructions (such as arithmetic operations, multiply-accumulate, and division) are routed through `data_processing(cpu: &mut Cpu, op: u32) -> Option<Exit>` [crates/zakuro-cpu/src/vfp.rs:113]. The function checks coprocessor numbers encoded in bits `8:11`; coprocessors `10` and `11` correspond to single-precision and double-precision operations respectively [crates/zakuro-cpu/src/vfp.rs:114-121].

```mermaid
graph TD
    subgraph "Natural Language Space: Instruction Execution Pipeline"
      O["Opcode Decoding"] --> P["Coprocessor Check 10/11"]
      P --> Q["Extract Operand Registers vd, vn, vm"]
      Q --> R["Select Arithmetic Operation"]
      R --> S["Execute Vector/Scalar Loop"]
      S --> T["Writeback to VFP Registers"]
    end

    subgraph "Code Entity Space: data_processing Function Flow"
      U["data_processing(cpu, op)"] --> V["bits(op, 8, 11)"]
      V --> W["Arithmetic enum match"]
      W --> X["Vector::new().registers()"]
      X --> Y["Arithmetic::apply()"]
      Y --> Z["Vfp::set_f32 / Vfp::set_f64"]
    end

    O -.-> U
    P -.-> V
    R -.-> W
    S -.-> X
    T -.-> Z

    style O fill:none,stroke:#000,stroke-width:2px
    style P fill:none,stroke:#000,stroke-width:2px
    style Q fill:none,stroke:#000,stroke-width:2px
    style R fill:none,stroke:#000,stroke-width:2px
    style S fill:none,stroke:#000,stroke-width:2px
    style T fill:none,stroke:#000,stroke-width:2px
    style U fill:none,stroke:#000,stroke-width:2px
    style V fill:none,stroke:#000,stroke-width:2px
    style W fill:none,stroke:#000,stroke-width:2px
    style X fill:none,stroke:#000,stroke-width:2px
    style Y fill:none,stroke:#000,stroke-width:2px
    style Z fill:none,stroke:#000,stroke-width:2px
```

Operations are defined in the `Arithmetic` enum, which covers multiply-accumulate, multiply-subtract, negation variants, standard multiplication, addition, subtraction, and division [crates/zakuro-cpu/src/vfp.rs:198-209]. Single-precision operations compute directly in `f32` rather than promoting to `f64`, ensuring host rounding matches guest hardware expectations [crates/zakuro-cpu/src/vfp.rs:163-164].

Sources: `crates/zakuro-cpu/src/vfp.rs:113-211`

---

## 3. Special Modes and Debug Tracing

### Flush-to-Zero (FZ)
When the Flush-to-Zero bit (`FPSCR_FZ`, bit 24) is set in `fpscr`, subnormal floating-point inputs and outputs are flushed to zero with the appropriate sign bit preserved [crates/zakuro-cpu/src/vfp.rs:9-10, 65-88]. The helper functions `flush` and `flush_f64` inspect subnormal status using `.is_subnormal()` and apply zero-flushing inline [crates/zakuro-cpu/src/vfp.rs:65-88].

### NaN Tracing
Zakuro includes a diagnostic hook (`trace_nan`) activated via `RUST_LOG=zakuro_cpu::vfp::nan=trace` [crates/zakuro-cpu/src/vfp.rs:184-195]. It logs operations that unexpectedly turn ordinary numbers into `NaN`, reporting the PC, opcode, operands, `fpscr`, and link register (`lr`) [crates/zakuro-cpu/src/vfp.rs:186-195].

Sources: `crates/zakuro-cpu/src/vfp.rs:7-13, 63-93, 184-195`

---

## 4. VFP Test Suite

Comprehensive testing for instruction emulation, flags, and register transfers is located in `crates/zakuro-cpu/tests/vfp.rs`. The suite validates correctness across multiple instruction categories:

| Test Name | Description | Source File Reference |
| :--- | :--- | :--- |
| `single_precision_arithmetic` | Validates `vadd`, `vsub`, `vmul`, and `vdiv` on `s` registers. | `[crates/zakuro-cpu/tests/vfp.rs:18-32]()` |
| `double_moves_keep_two_singles_under_flush_to_zero` | Tests double register moves under `FPSCR_FZ` configuration. | `[crates/zakuro-cpu/tests/vfp.rs:35-55]()` |
| `multiply_accumulate_variants` | Verifies `vmla`, `vmls`, and `vnmul` instructions. | `[crates/zakuro-cpu/tests/vfp.rs:74-86]()` |
| `compare_then_transfer_flags_equal` / `less_than` / `greater_than` | Checks `vcmp` and subsequent flag transfer to APSR via `vmrs APSR_nzcv, fpscr`. | `[crates/zakuro-cpu/tests/vfp.rs:108-141]()` |
| `conversions_between_integers_and_floats` | Tests `vcvt` conversions between signed/unsigned integers and floats. | `[crates/zakuro-cpu/tests/vfp.rs:168-194]()` |
| `load_and_store_single` / `double` | Verifies single/double memory transfers (`vldr`, `vstr`). | `[crates/zakuro-cpu/tests/vfp.rs:214-234]()` |
| `block_transfers_round_trip` | Validates block memory operations like `vstmia` and `vldmia`. | `[crates/zakuro-cpu/tests/vfp.rs:237-253]()` |

Sources: `crates/zakuro-cpu/tests/vfp.rs:1-253`

---

# Page: CPU Test Suite

# CPU Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-cpu/src/arm/loadstore.rs](crates/zakuro-cpu/src/arm/loadstore.rs)
- [crates/zakuro-cpu/src/arm/media.rs](crates/zakuro-cpu/src/arm/media.rs)
- [crates/zakuro-cpu/src/arm/multiply.rs](crates/zakuro-cpu/src/arm/multiply.rs)
- [crates/zakuro-cpu/tests/arm.rs](crates/zakuro-cpu/tests/arm.rs)
- [crates/zakuro-cpu/tests/common/mod.rs](crates/zakuro-cpu/tests/common/mod.rs)
- [crates/zakuro-cpu/tests/thumb.rs](crates/zakuro-cpu/tests/thumb.rs)

</details>



The CPU Test Suite verifies the correctness of the ARM11 integer, media, multiply, load/store, and Thumb instruction decoders and executors in `zakuro-cpu`. By combining real LLVM-based toolchains with a flat-memory harness (`TestBus`), the test suite executes compiled assembly directly against the emulator core (`Cpu`) and validates registers, status flags (`CPSR`), and memory states.

---

## 1. Test Harness Architecture

The test harness is implemented in `crates/zakuro-cpu/tests/common/mod.rs`. It provides an automated pipeline that takes standard ARM/Thumb assembly text, compiles it via host LLVM tools, loads the binary into a simulated address space, and executes it until a breakpoint (`bkpt` or test completion) is reached.

### Memory Layout & Test Bus

The harness defines fixed base addresses for code execution, stack growth, and data scratchpads [crates/zakuro-cpu/tests/common/mod.rs:13-17]():
- `CODE_BASE` (`0x0001_0000`): Where test instruction binaries are linked and loaded [crates/zakuro-cpu/tests/common/mod.rs:14]().
- `STACK_TOP` (`0x0008_0000`): Initial stack pointer (`sp`) location for push/pop and stack-relative tests [crates/zakuro-cpu/tests/common/mod.rs:15]().
- `DATA_BASE` (`0x0010_0000`): Scratch area used by load/store tests for reading and writing memory [crates/zakuro-cpu/tests/common/mod.rs:17]().

`TestBus` implements the `Bus` trait [crates/zakuro-cpu/tests/common/mod.rs:20-84]() over a flat `Vec<u8>` backing store [crates/zakuro-cpu/tests/common/mod.rs:21](). Out-of-bounds accesses are captured in a `faults` vector rather than panicking immediately, ensuring runaway tests produce diagnostic output [crates/zakuro-cpu/tests/common/mod.rs:22-25]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Test Scenario Definition"]
        A[TestFunction] -->|AssemblySource| B(assemble)
    end

    subgraph CodeEntitySpace ["Harness & Execution Pipeline"]
        B -->|llvm-mc| C[ObjectFile]
        C -->|ld.lld| D[BinaryBlob]
        D -->|TestBus::write_bytes| E[TestBus]
        E -->|BusTrait| F[Cpu]
        F -->|RunResult| G[assert_reg / assert_flags]
    end

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```
*Sources: `crates/zakuro-cpu/tests/common/mod.rs`*

### Assembler Pipeline

The `assemble` function checks for host toolchain availability (`llvm-mc`, `ld.lld`, `llvm-objcopy`) [crates/zakuro-cpu/tests/common/mod.rs:86-100](), writes temporary assembly files [crates/zakuro-cpu/tests/common/mod.rs:111-117](), compiles them with `-triple=armv6k-none-eabi -mattr=+vfp2` [crates/zakuro-cpu/tests/common/mod.rs:119-134](), and links them into a raw binary blob at `CODE_BASE` [crates/zakuro-cpu/tests/common/mod.rs:136-160]().

Sources: `crates/zakuro-cpu/tests/common/mod.rs`

---

## 2. ARM Instruction Test Suite (`tests/arm.rs`)

The ARM-state instruction tests (`crates/zakuro-cpu/tests/arm.rs`) validate data processing, barrel shifter behaviors, multiply extensions, and media instructions.

### Data Processing & Shifter Edges

Tests verify arithmetic edge cases such as borrow propagation, signed overflows, and special barrel shifter encodings [crates/zakuro-cpu/tests/arm.rs:13-97]():
- `sub_borrow_clears_carry`: Checks that `subs` with a borrow clears the carry flag and sets negative flags appropriately [crates/zakuro-cpu/tests/arm.rs:12-19]().
- `signed_overflow_sets_v`: Uses `run_with` to seed registers and test `adds` overflow behavior on `CPSR.V` [crates/zakuro-cpu/tests/arm.rs:31-40]().
- `lsr_zero_means_thirty_two` and `asr_zero_means_thirty_two`: Verify architectural edge cases where shift amounts of `#0` encode `#32` [crates/zakuro-cpu/tests/arm.rs:103-125]().
- `rrx_rotates_through_carry`: Validates 33-bit rotate-through-carry operations [crates/zakuro-cpu/tests/arm.rs:128-138]().
- `pc_reads_include_the_pipeline_offset`: Ensures reading `pc` accounts for the architectural pipeline offset (+8 for data processing, +12 for register shifts) [crates/zakuro-cpu/tests/arm.rs:167-178]().

### Multiplies & DSP Extensions

Multiply instructions [crates/zakuro-cpu/tests/arm.rs:184-244]() cover signed/unsigned long multiplies (`umull`, `smull`) [crates/zakuro-cpu/tests/arm.rs:184-198](), dual-accumulate instructions (`umaal`) [crates/zakuro-cpu/tests/arm.rs:200-213](), and halfword DSP operations (`smlabb`, `smultt`) implemented in `crates/zakuro-cpu/src/arm/multiply.rs` [crates/zakuro-cpu/src/arm/multiply.rs:81-135]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Instruction Categories"]
        I1[DataProcessing] --> J1[crates/zakuro-cpu/tests/arm.rs]
        I2[BarrelShifter] --> J1
        I3[DSPMultiplies] --> J2[crates/zakuro-cpu/src/arm/multiply.rs]
        I4[MediaInstructions] --> J3[crates/zakuro-cpu/src/arm/media.rs]
    end

    subgraph CodeEntitySpace ["Execution Engine"]
        J1 --> K[Cpu::execute]
        J2 --> K
        J3 --> K
        K --> L[TestBus]
    end

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```
*Sources: `crates/zakuro-cpu/tests/arm.rs`, `crates/zakuro-cpu/src/arm/multiply.rs`, `crates/zakuro-cpu/src/arm/media.rs`*

Sources: `crates/zakuro-cpu/tests/arm.rs`, `crates/zakuro-cpu/src/arm/multiply.rs`

---

## 3. Thumb Instruction Test Suite (`crates/zakuro-cpu/tests/thumb.rs`)

Thumb-state tests (`crates/zakuro-cpu/tests/thumb.rs`) validate Thumb-1 and Thumb-2 instruction decoding, register bank access rules, and interworking state transitions.

### Key Test Cases

- `shift_by_immediate_sets_carry`: Tests `lsls` in Thumb state [crates/zakuro-cpu/tests/thumb.rs:7-16]().
- `high_register_operations`: Validates operations involving high registers (`r8`-`r15`) [crates/zakuro-cpu/tests/thumb.rs:79-87]().
- `pc_relative_load_uses_the_aligned_pc`: Ensures literal pool accesses align the PC correctly [crates/zakuro-cpu/tests/thumb.rs:90-105]().
- `push_pop_with_lr_and_pc`: Verifies stack push/pop sequences and that `POP {pc}` correctly maintains Thumb state [crates/zakuro-cpu/tests/thumb.rs:187-205]().
- `blx_switches_to_arm`: Tests state switching between Thumb and ARM state [crates/zakuro-cpu/tests/thumb.rs:256-261]().

Sources: `crates/zakuro-cpu/tests/thumb.rs`

---

## 4. How to Add Instruction Tests

To add a new instruction test to either `tests/arm.rs` or `tests/thumb.rs`, follow this procedure:

1. **Choose the Target File**: Add ARM-specific tests to `crates/zakuro-cpu/tests/arm.rs` or Thumb-specific tests to `crates/zakuro-cpu/tests/thumb.rs`.
2. **Write the Test Function**: Use `run(...)` for basic assembly strings or `run_with(...)` / `run_thumb_with(...)` when registers or memory need pre-seeding [crates/zakuro-cpu/tests/common/mod.rs:197-213]().
3. **Inspect Registers and Flags**: Use assertion macros such as `assert_reg!(r, reg_index, expected_value)` and `assert_flags!(r, "NZCVQ")` [crates/zakuro-cpu/tests/arm.rs:17-18]().

### Example Test Template

```rust
#[test]
fn test_new_instruction_behavior() {
    let Some(r) = run_with("movs r0, #10\n add r0, r0, #5", |cpu, bus| {
        // Optional: pre-seed memory or extra register state
        cpu.regs[1] = DATA_BASE;
    }) else {
        return; // Skips test if llvm-mc/ld.lld are missing on host
    };
    assert_reg!(r, 0, 15);
    assert_flags!(r, "----");
}
```

Sources: `crates/zakuro-cpu/tests/arm.rs`, `crates/zakuro-cpu/tests/thumb.rs`, `crates/zakuro-cpu/tests/common/mod.rs`

---

# Page: AOT Recompiled Code Integration

# AOT Recompiled Code Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/zakuro-core/build.rs](crates/zakuro-core/build.rs)
- [crates/zakuro-core/src/loader.rs](crates/zakuro-core/src/loader.rs)
- [crates/zakuro-core/src/mods.rs](crates/zakuro-core/src/mods.rs)
- [crates/zakuro-core/src/recompiled.rs](crates/zakuro-core/src/recompiled.rs)
- [crates/zakuro-gpu/src/interpolation.rs](crates/zakuro-gpu/src/interpolation.rs)
- [crates/zakuro/build.rs](crates/zakuro/build.rs)
- [crates/zakuro/src/cli.rs](crates/zakuro/src/cli.rs)
- [crates/zakuro/src/main.rs](crates/zakuro/src/main.rs)
- [crates/zakuro/src/recompile.rs](crates/zakuro/src/recompile.rs)
- [docs/screenshots/pokemon-y.png](docs/screenshots/pokemon-y.png)

</details>



## Purpose and Scope
This page details the integration of Ahead-of-Time (AOT) recompiled code within Zakuro via the `recomp-abi` linkage layer and `crates/zakuro-core/src/recompiled.rs`. Zakuro bypasses traditional dynamic binary translation (JIT) by running native libraries produced externally by `3dsrecomp` [README.md:21-21](). The architecture manages library loading, runtime context synchronization between recompiled CPU registers and the interpreter's `Cpu` structure, host callback routing for memory access, and stale-code detection when mods or game updates modify binary segments.

Sources: [`README.md:21-22`](), [`crates/zakuro-core/src/recompiled.rs:1-6`](), [`crates/zakuro-core/src/loader.rs:1-9`]

---

## 1. Recomp-ABI Linkage and Host Context Mapping

The recompiled code interacts with Zakuro through the `recomp_abi` interface. The `Library` struct in `crates/zakuro-core/src/recompiled.rs` wraps the low-level ABI library handle, maintaining instruction fallback metrics and cached address lookup slots [crates/zakuro-core/src/recompiled.rs:24-32](). 

Execution contexts are mapped between `recomp_abi::Context` and `zakuro_cpu::Cpu`. The `load()` and `store()` functions translate CPU general-purpose registers (`ctx.r` vs `cpu.regs`), condition flags (`n`, `z`, `c`, `v`, `q`, `ge`), thumb state, exclusive access markers, and Thread Local Storage (TLS) pointers [crates/zakuro-core/src/recompiled.rs:124-148]().

```mermaid
graph TD
    subgraph "Natural Language Space: Execution Pipeline"
      A["Emulation Loop"] --> B["AOT Recompiled Library"]
      B -->| "Memory Read/Write & Fallback" | C["Host Callbacks"]
      C --> D["Interpreter Fallback"]
    end
    subgraph "Code Entity Space: Rust Structs"
      E["System::run_frame"] --> F["recompiled::Library"]
      F -->| "Host struct" | G["recompiled::Host"]
      G -->| "machine(ctx)" | H["recompiled::Machine"]
      H -->| "Reads/Writes" | I["memory::Memory"]
      H -->| "Steps" | J["zakuro_cpu::Cpu"]
    end
```

### Sources:
- `crates/zakuro-core/src/recompiled.rs:11-32`, `crates/zakuro-core/src/recompiled.rs:124-148`

---

## 2. Library Loading, Caching, and Address Lookup

When a title is loaded, Zakuro attempts to load its corresponding AOT library via `Library::open()` or `Library::linked()` [crates/zakuro-core/src/recompiled.rs:152-159](). Because recompiled functions frequently need to jump to arbitrary target addresses (such as register-based jumps), the library implements a fast-lookup cache (`Library::found`) [crates/zakuro-core/src/recompiled.rs:28-32]().

Addresses are mapped to slots using a golden ratio hashing strategy inside `slot()` to properly distribute ARM (4-byte aligned) and Thumb (2-byte aligned) addresses without biasing lower bits [crates/zakuro-core/src/recompiled.rs:44-46]():

```rust
fn slot(address: u32) -> usize {
    (address.wrapping_mul(0x9E37_79B1) >> (32 - FOUND.trailing_zeros())) as usize
}
```

The `Host` structure defines function pointers (`read8`, `read16`, `read32`, `write8`, `write16`, `write32`, `interpret`, `lookup`) passed to the recompiled library [crates/zakuro-core/src/recompiled.rs:122-122](). Through these callbacks, a `Machine` instance safely accesses `Memory` and dispatches uncompiled fragments back to the interpreter [crates/zakuro-core/src/recompiled.rs:59-122]().

### Sources:
- `crates/zakuro-core/src/recompiled.rs:24-46`, `crates/zakuro-core/src/recompiled.rs:118-160`

---

## 3. Interpreter Fallback and Context Synchronization

When recompiled code encounters an instruction it cannot execute or reaches a boundary where control flow returns, it triggers an interpreter fallback via the `interpret` callback [crates/zakuro-core/src/recompiled.rs:101-116](). 

The fallback sequence performs the following steps:
1. Increments the library fallback counter (`Library::fallbacks`) [crates/zakuro-core/src/recompiled.rs:104-104]().
2. Synchronizes context data into the interpreter's `Cpu` state using `load()` [crates/zakuro-core/src/recompiled.rs:106-106]().
3. Executes a single instruction step using `Cpu::step()` against the `Memory` subsystem [crates/zakuro-core/src/recompiled.rs:108-108]().
4. Writes the updated CPU state back to the `Context` using `store()` [crates/zakuro-core/src/recompiled.rs:109-109]().
5. Sets `ctx.exit = EXIT_UNWIND` if an execution exit or branch discrepancy occurs [crates/zakuro-core/src/recompiled.rs:111-114]().

### Sources:
- `crates/zakuro-core/src/recompiled.rs:101-116`, `crates/zakuro-core/src/recompiled.rs:124-148`

---

## 4. Stale-Code Detection and Mod Integration

Changes to a game's executable code—via mods, IPS/BPS patches, or official updates—can invalidate pre-compiled AOT libraries. During startup in `crates/zakuro-core/src/loader.rs`, Zakuro evaluates whether code modifications are present (`modded` or `updated`) [crates/zakuro-core/src/loader.rs:155-158]().

```mermaid
graph TD
    subgraph "Natural Language Space: Stale Code Flow"
      A["Game Boot & Load"] --> B{"Mods or Updates Applied?"}
      B -->| "Yes" | C{"Library checks_itself()?"}
      C -->| "No" | D["Fallback to Interpreter"]
      C -->| "Yes" | E["Run Recompiled Library with Self-Validation"]
      B -->| "No" | E
    end
    subgraph "Code Entity Space: Loader & Library Checks"
      F["loader::load"] --> G["mods::code / Title::load"]
      G --> H["recompiled::Library::linked"]
      H --> I["Library::checks_itself"]
      I --> J["Library::check(&mut system.memory)"]
    end
```

If code has been modified and the loaded library lacks self-validation (`!library.checks_itself()`), Zakuro warns the user and defaults to interpreting execution to prevent memory corruption [crates/zakuro-core/src/loader.rs:155-158](). Libraries generated with newer `3dsrecomp` generations support origin tracking (`checks_itself()`), allowing safe execution where unmodified functions continue running via AOT code while modified functions fall back to the interpreter [crates/zakuro-core/src/recompiled.rs:170-180]().

Background compilation tasks are managed asynchronously via `recompile::Job` in `crates/zakuro/src/recompile.rs`, tracking compilation stages (`Stage::Generating`, `Stage::Compiling`, `Stage::Installing`) while allowing the user to continue running the emulator [crates/zakuro/src/recompile.rs:21-120]().

### Sources:
- `crates/zakuro-core/src/loader.rs:144-161`, `crates/zakuro-core/src/recompiled.rs:170-180`, `crates/zakuro/src/recompile.rs:20-120`

---

# Page: GPU Emulation (zakuro-gpu)

# GPU Emulation (zakuro-gpu)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-gpu/src/lib.rs](crates/zakuro-gpu/src/lib.rs)

</details>



The `zakuro-gpu` crate provides a complete implementation of the Nintendo 3DS PICA200 GPU pipeline. It handles guest command lists, memory-mapped registers, software and Vulkan-accelerated hardware rasterization, PICA shader interpretation and JIT compilation via Cranelift, fixed-function stages (TEV, lighting, fog, procedural textures), frame presentation backends, and custom frame interpolation or texture packs.

As a parent page, this section outlines the high-level architecture of `zakuro-gpu`. For deep technical details, refer to the child pages linked throughout.

```mermaid
graph TD
    subcode["GPU Emulation Codebase"]
        Gpu["Gpu (crates/zakuro-gpu/src/lib.rs)"] --> GpuMemory["GpuMemory Trait"]
        Gpu --> ShaderUnit["ShaderUnit (shader.rs)"]
        Gpu --> SwRenderer["SoftwareRenderer (renderer.rs)"]
        Gpu --> VulkanHw["Hardware Rasterizer (raster/hardware.rs)"]
        Gpu --> Backends["Backends (backend/vulkan.rs, backend/gl.rs)"]
    end

    style Gpu fill:#fff,stroke:#000,stroke-width:1px
    style GpuMemory fill:#fff,stroke:#000,stroke-width:1px
    style ShaderUnit fill:#fff,stroke:#000,stroke-width:1px
    style SwRenderer fill:#fff,stroke:#000,stroke-width:1px
    style VulkanHw fill:#fff,stroke:#000,stroke-width:1px
    style Backends fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [crates/zakuro-gpu/src/lib.rs:31-177]()

---

## 4.1. Command List Processing & Registers

The PICA200 GPU is driven by command lists submitted via GX shared memory. The `Gpu` struct manages both external registers (`0x1EF00000..0x1EF04000`) and internal PICA register files [crates/zakuro-gpu/src/lib.rs:140-144](). The `GpuMemory` trait abstracts host-guest memory interactions, enabling read/write operations, direct slicing, address translation, and memory guarding for CPU-GPU synchronization [crates/zakuro-gpu/src/lib.rs:31-64]().

Command list interpretation handles register writes, memory fills, display transfers, and texture copies, orchestrating state changes before draw calls are dispatched.

For details, see [Command List Processing & Registers](#4.1).

Sources: [crates/zakuro-gpu/src/lib.rs:31-183]()

---

## 4.2. Software Rasterizer

The software rasterization pipeline (`raster.rs`) implements vertex layout processing, clipping, triangle setup, fixed-point triangle fill, and depth/stencil/alpha fragment tests, accompanied by an integrated texture cache.

### 4.2.1. Fixed-Function Units: TEV, Lighting, Fog, Proctex
The pipeline incorporates fixed-function hardware units characteristic of the PICA200:
- **TEV (Texture Environment Combiners):** Multi-stage color and alpha combiners.
- **Lighting:** Per-fragment lighting calculated using lookup tables (LUTs).
- **Fog:** Distance-based fog blending tables.
- **Procedural Textures (`proctex`):** Algorithmic texture generation units.

For details, see [Software Rasterizer](#4.2).

Sources: [crates/zakuro-gpu/src/lib.rs:14-20]()

---

## 4.3. Hardware (Vulkan) Rasterizer

For accelerated rendering, `raster/hardware.rs` implements a Vulkan-based backend using ring buffers, in-flight frame synchronization, surface/twin management, pipeline caching, asynchronous shader compilation, and GPU-to-CPU write-back mechanisms for readbacks and display copies.

For details, see [Hardware (Vulkan) Rasterizer](#4.3).

Sources: [crates/zakuro-gpu/src/lib.rs:5-6]()

---

## 4.4. Shader Translation & JIT

PICA vertex shaders are decoded from the PICA shader ISA, interpreted, or compiled at runtime. `zakuro-gpu` integrates a Cranelift-backed JIT compiler alongside GLSL and SPIR-V translation passes to batch and execute shaders efficiently on modern host hardware.

For details, see [Shader Translation & JIT](#4.4).

Sources: [crates/zakuro-gpu/src/shader.rs]()

---

## 4.5. GLSL/SPIR-V Shader Assets

The `shaders/` directory houses pre-compiled and source shader assets for rasterization, presentation, depth visualization, display transfers, upright screen blits, and UI overlays, along with build scripts for SPIR-V generation.

For details, see [GLSL/SPIR-V Shader Assets](#4.5).

Sources: [crates/zakuro-gpu/src/lib.rs:17]()

---

## 4.6. Presentation Backends & Overlay

Host presentation is handled by abstract `Presenter` and `Renderer` traits [crates/zakuro-gpu/src/renderer.rs](), with concrete implementations for Vulkan (`backend/vulkan.rs`) and OpenGL (`backend/gl.rs`). This layer manages host swapchains, stereo layouts, screen filtering, and ImGui/debug overlay rendering.

```mermaid
graph TD
    Renderer["Renderer Trait (renderer.rs)"] --> SwRen["SoftwareRenderer"]
    Renderer --> VulkanRen["Hardware Vulkan Renderer"]
    Presenter["Presenter Trait"] --> VkBack["backend/vulkan.rs"]
    Presenter --> GlBack["backend/gl.rs"]
    VkBack --> Overlay["Overlay Rendering"]
    GlBack --> Overlay

    style Renderer fill:#fff,stroke:#000,stroke-width:1px
    style SwRen fill:#fff,stroke:#000,stroke-width:1px
    style VulkanRen fill:#fff,stroke:#000,stroke-width:1px
    style Presenter fill:#fff,stroke:#000,stroke-width:1px
    style VkBack fill:#fff,stroke:#000,stroke-width:1px
    style GlBack fill:#fff,stroke:#000,stroke-width:1px
    style Overlay fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [crates/zakuro-gpu/src/backend.rs](), [crates/zakuro-gpu/src/renderer.rs]()

For details, see [Presentation Backends & Overlay](#4.6).

Sources: [crates/zakuro-gpu/src/lib.rs:25-26]()

---

## 4.7. Frame Interpolation & Texture Packs

To enhance visual quality and smoothness, `zakuro-gpu` includes uniform-based frame interpolation with jump detection and smoothness metrics (`interpolation.rs`), alongside support for loading custom high-resolution texture packs (`pack.rs`).

For details, see [Frame Interpolation & Texture Packs](#4.7).

Sources: [crates/zakuro-gpu/src/interpolation.rs](), [crates/zakuro-gpu/src/pack.rs]()

---

# Page: Command List Processing & Registers

# Command List Processing & Registers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-gpu/src/blend.rs](crates/zakuro-gpu/src/blend.rs)
- [crates/zakuro-gpu/src/lib.rs](crates/zakuro-gpu/src/lib.rs)
- [crates/zakuro-gpu/src/registers.rs](crates/zakuro-gpu/src/registers.rs)
- [crates/zakuro-gpu/src/state.rs](crates/zakuro-gpu/src/state.rs)

</details>



## Purpose and Scope

This page covers the technical implementation of command list processing, register management, memory abstractions (`GpuMemory` trait), and auxiliary GPU operations (such as memory fills, display transfers, and texture handling) within the `zakuro-gpu` crate.

Sources: `[crates/zakuro-gpu/src/lib.rs:1-64](), [crates/zakuro-gpu/src/registers.rs:1-143]()`

---

## 1. Memory Abstraction: The `GpuMemory` Trait

The emulated PICA200 GPU accesses guest memory through the `GpuMemory` trait (`[crates/zakuro-gpu/src/lib.rs:31-64]()`). This decouples the GPU execution logic from the concrete memory layout of `zakuro-core`.

```rust
pub trait GpuMemory {
    fn read(&mut self, addr: u32, out: &mut [u8]);
    fn write(&mut self, addr: u32, data: &[u8]);
    ...
}
```

Key methods provided by `GpuMemory`:
- `read` and `write`: Transfer byte slices between guest physical/virtual space and host buffers `[crates/zakuro-gpu/src/lib.rs:32-33]()`.
- `slice` and `slice_mut`: Provide direct zero-copy borrowing of contiguous memory regions when available `[crates/zakuro-gpu/src/lib.rs:35-44]()`.
- `translate`: Maps GPU physical addresses (`paddr`) to internal memory space `[crates/zakuro-gpu/src/lib.rs:52-56]()`.
- `guard` and `guard_writes`: Invalidate or synchronize cache lines when host GPU rendering overlaps with CPU readable/writable regions `[crates/zakuro-gpu/src/lib.rs:58-63]`.

### Diagram: GPU Memory Abstraction Bridge

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Conceptual Memory Ops"]
        A["Guest Memory Access"] --> B["Address Translation"]
        B --> C["Direct Slice Borrowing"]
        C --> D["Memory Cache Guarding"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        A --> E["GpuMemory::read / GpuMemory::write"]
        B --> F["GpuMemory::translate"]
        C --> G["GpuMemory::slice / GpuMemory::slice_mut"]
        D --> H["GpuMemory::guard / GpuMemory::guard_writes"]
    end
```

Sources: `[crates/zakuro-gpu/src/lib.rs:31-64]()`

---

## 2. Register Architecture & PICA Register Files

The `Gpu` struct maintains two distinct register spaces: external registers (mapped at `0x1EF00000` upwards) and internal PICA registers written via command lists `[crates/zakuro-gpu/src/lib.rs:140-144]()`.

```rust
pub struct Gpu {
    pub external: Box<[u32]>,
    pub internal: Box<[u32]>,
    ...
}
```

- **External Registers**: Tracked across `0x1000` words (`EXTERNAL_REGISTER_WORDS`), containing LCD controllers, display base addresses (`LCD_TOP_BASE`, `LCD_BOTTOM_BASE`), and transfer engines `[crates/zakuro-gpu/src/lib.rs:179-180]`, `[crates/zakuro-gpu/src/registers.rs:4-17]()`.
- **Internal Registers**: Tracked across `0x300` words (`INTERNAL_REGISTER_WORDS`), holding PICA states such as viewport transformations, face culling, texturing, TEV stages, and shader configuration `[crates/zakuro-gpu/src/lib.rs:181-182]`, `[crates/zakuro-gpu/src/registers.rs:20-143]()`.

### Framebuffer Configuration

Display outputs are managed via `FramebufferConfig`, which tracks left and right stereo display buffers (`address_a_left`, `address_b_left`, etc.), strides, and color formats `[crates/zakuro-gpu/src/lib.rs:67-108]()`:

```rust
pub struct FramebufferConfig {
    pub address_a_left: u32,
    pub address_a_right: u32,
    pub address_b_left: u32,
    pub address_b_right: u32,
    pub stride: u32,
    pub format: u32,
    pub active: u32,
}
```

Sources: `[crates/zakuro-gpu/src/lib.rs:67-183]`, `[crates/zakuro-gpu/src/registers.rs:1-143]()`

---

## 3. Command List Processing & Control Flow

Command lists submitted by guest software configure PICA internal registers and trigger draw calls or transfers. 

- **Command Buffers**: Described by `REG_CMDBUF_SIZE0`/`1` and `REG_CMDBUF_ADDR0`/`1` (`[crates/zakuro-gpu/src/registers.rs:82-83]()`).
- **Jumps**: Writing to `REG_CMDBUF_JUMP0` or `REG_CMDBUF_JUMP1` updates `pending_jump`, pointing execution to a new physical address and size once the current command block finishes (`[crates/zakuro-gpu/src/lib.rs:156-159]`, `[crates/zakuro-gpu/src/registers.rs:84-85]()`).

### Diagram: Command List Execution Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Command List Flow"]
        AA["Guest Submits Command Buffer"] --> BB["Parse Command Headers & Parameters"]
        BB --> CC{"Jump Register Written?"}
        CC -- "Yes" --> DD["Update pending_jump target"]
        CC -- "No" --> EE["Write Internal PICA Registers"]
        EE --> FF["Trigger Draw / Transfer Operation"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        BB --> GG["Gpu::external / Gpu::internal"]
        DD --> HH["Gpu::pending_jump"]
        EE --> II["REG_CMDBUF_ADDR0 / REG_CMDBUF_JUMP0"]
        FF --> JJ["REG_DRAW_ARRAYS / REG_DRAW_ELEMENTS"]
    end
```

Sources: `[crates/zakuro-gpu/src/lib.rs:140-159]`, `[crates/zakuro-gpu/src/registers.rs:79-100]()`

---

## 4. State Management & Serialization

The GPU subsystem supports full state serialization through `GpuState` and `UnitState` structures in `state.rs` (`[crates/zakuro-gpu/src/state.rs:1-131]()`). This enables save states, rollbacks, and hot-swapping.

- `save_state(&self) -> GpuState`: Captures external/internal registers, vertex/geometry shader units, fixed attributes, pending jumps, framebuffers, and lookup tables (`[crates/zakuro-gpu/src/state.rs:50-74]()`).
- `load_state(&mut self, state: &GpuState) -> Result<(), String>`: Restores register slices, validates array lengths, resets pipeline states, and calls `forget_drawing()` to invalidate host GPU caches (`[crates/zakuro-gpu/src/state.rs:78-114]()`).
- `write_back_all<M: GpuMemory>(&mut self, memory: &mut M)`: Forces synchronization of emulated GPU targets back into guest memory before state persistence (`[crates/zakuro-gpu/src/state.rs:118-120]()`).

Sources: `[crates/zakuro-gpu/src/state.rs:1-131]()`

---

# Page: Software Rasterizer

# Software Rasterizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-gpu/shaders/depth.comp](crates/zakuro-gpu/shaders/depth.comp)
- [crates/zakuro-gpu/shaders/depth.comp.spv](crates/zakuro-gpu/shaders/depth.comp.spv)
- [crates/zakuro-gpu/src/format.rs](crates/zakuro-gpu/src/format.rs)
- [crates/zakuro-gpu/src/raster.rs](crates/zakuro-gpu/src/raster.rs)
- [crates/zakuro-gpu/src/texture.rs](crates/zakuro-gpu/src/texture.rs)

</details>



The software rasterizer component, implemented primarily in `crates/zakuro-gpu/src/raster.rs`, provides a CPU-based fall-through PICA200 rasterization pipeline for Zakuro. It handles vertex attribute decoding, primitive assembly, clipping, triangle rasterization via parallel scanlines/tiles using Rayon, fragment operations (depth and stencil tests), and texture sampling over Morton-ordered layouts.

For details on texture environment combiners, fragment lighting lookup tables, fog tables, procedural textures, and blending helpers, see [Fixed-Function Units: TEV, Lighting, Fog, Proctex](#4.2.1).

---

## Vertex Layouts & Attribute Decoding

Vertex attributes are fetched from guest memory using register configurations that specify up to twelve attribute loaders. The pipeline defines `AttributeLoader` to parse stride, base offset, and component bitfields [crates/zakuro-gpu/src/raster.rs:28-52](). 

Attributes are mapped to shader input registers using `VertexLayout::read` and compiled into an `InputPlan` during draw call setup [crates/zakuro-gpu/src/raster.rs:106-189](). This avoids per-vertex parsing overhead by pre-calculating field offsets, data types (byte, ubyte, short, float), and register destinations [crates/zakuro-gpu/src/raster.rs:86-166]().

```mermaid
graph TD
    Regs["Registers"] -->|read_loaders| Loader["AttributeLoader"]
    Loader -->|read| VLayout["VertexLayout"]
    VLayout -->|new| Plan["InputPlan"]
    Plan -->|fetch_vertex| RegMap["Shader Input Registers"]

    subcode["Code Entities"]
    subcode --> A[crates/zakuro-gpu/src/raster.rs:37]
    subcode --> B[crates/zakuro-gpu/src/raster.rs:111]
    subcode --> C[crates/zakuro-gpu/src/raster.rs:174]
```
*Sources: [crates/zakuro-gpu/src/raster.rs:28-189]()*

---

## Clipping, Primitive Assembly & Triangle Fill

Once vertices are loaded and transformed, primitives are assembled and clipped against view volume boundaries. The software rasterizer uses parallelized iteration over triangle bounding boxes utilizing the `rayon` crate (`use rayon::prelude::*;`) to distribute scanline or tile fill work across available host CPU threads [crates/zakuro-gpu/src/raster.rs:7](). 

The triangle fill phase interpolates vertex attributes across the primitive surface, evaluating screen-space coordinates and preparing fragments for downstream testing stages.

```mermaid
graph LR
    Draw["Draw Call"] --> Clip["Clipping & Assembly"]
    Clip --> Rayon["Rayon Parallelizer"]
    Rayon --> Scan["Triangle Fill & Interpolation"]

    subcode["Code Entities"]
    subcode --> A[crates/zakuro-gpu/src/raster.rs:7]
```
*Sources: [crates/zakuro-gpu/src/raster.rs:1-15]()*

---

## Fragment Tests & Depth Buffer Handling

Fragment-level operations include depth and stencil testing. Depth buffers store 24-bit depth values alongside 8-bit stencil values (`d24s8`) or float representations. 

The compute shader assets in `crates/zakuro-gpu/shaders/depth.comp` handle depth/stencil unpacking, floating-point depth conversion via `d24()`, and stencil masking before writing to target images [crates/zakuro-gpu/shaders/depth.comp:34-67]().

```mermaid
graph TD
    Frag["Rasterized Fragment"] --> DepthTest["Depth & Stencil Tests"]
    DepthTest --> Comp["depth.comp Shader Execution"]
    Comp --> Write["Framebuffer Target Store"]

    subcode["Code Entities"]
    subcode --> A[crates/zakuro-gpu/shaders/depth.comp:34-67]
```
*Sources: [crates/zakuro-gpu/shaders/depth.comp:1-67]()*

---

## Texture Cache & Morton Formats

Textures are decoded from PICA200 formats defined in `TextureFormat` (`Rgba8`, `Rgb8`, `Rgba5551`, `Rgb565`, `Etc1`, etc.) [crates/zakuro-gpu/src/texture.rs:8-31](). Because the PICA200 hardware stores textures and framebuffers in tiled Morton-order layout, coordinate sampling relies on bit-interleaving functions (`morton_interleave` and `morton_offset`) to compute exact byte and nibble offsets within 8x8 blocks [crates/zakuro-gpu/src/format.rs:143-160]().

| Format Module | Key Structures / Functions | Purpose |
| --- | --- | --- |
| `texture.rs` | `TextureFormat`, `sample_texel`, `sample_uncompressed` | PICA texture format decoding and texel sampling [crates/zakuro-gpu/src/texture.rs:8-81]() |
| `format.rs` | `ColorFormat`, `morton_offset`, `morton_interleave` | Morton-order tile mapping and pixel format conversions [crates/zakuro-gpu/src/format.rs:5-160]() |

```mermaid
graph TD
    Coord["(x, y) Coordinates"] --> Morton["morton_offset"]
    Morton --> Cache["Texture Cache Lookup"]
    Cache --> Sample["sample_texel / decode_bytes"]
    Sample --> Color["RGBA8 Output"]

    subcode["Code Entities"]
    subcode --> A[crates/zakuro-gpu/src/texture.rs:76]
    subcode --> B[crates/zakuro-gpu/src/format.rs:153]
```
*Sources: [crates/zakuro-gpu/src/texture.rs:1-81](), [crates/zakuro-gpu/src/format.rs:1-160]()*

---

## Fixed-Function Pipeline Integration

The software rasterizer relies heavily on fixed-function stages for lighting computation, texture environment (TEV) color combining, fog application, and procedural texturing before fragments reach the framebuffer. 

For full technical specifications on these subsystems, see [Fixed-Function Units: TEV, Lighting, Fog, Proctex](#4.2.1).

*Sources: [crates/zakuro-gpu/src/raster.rs:1-16]*

---

# Page: Fixed-Function Units: TEV, Lighting, Fog, Proctex

# Fixed-Function Units: TEV, Lighting, Fog, Proctex

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-gpu/src/blend.rs](crates/zakuro-gpu/src/blend.rs)
- [crates/zakuro-gpu/src/fog.rs](crates/zakuro-gpu/src/fog.rs)
- [crates/zakuro-gpu/src/lighting.rs](crates/zakuro-gpu/src/lighting.rs)
- [crates/zakuro-gpu/src/pattern.rs](crates/zakuro-gpu/src/pattern.rs)
- [crates/zakuro-gpu/src/proctex.rs](crates/zakuro-gpu/src/proctex.rs)
- [crates/zakuro-gpu/src/raster/hardware/hasher.rs](crates/zakuro-gpu/src/raster/hardware/hasher.rs)
- [crates/zakuro-gpu/src/registers.rs](crates/zakuro-gpu/src/registers.rs)
- [crates/zakuro-gpu/src/tev.rs](crates/zakuro-gpu/src/tev.rs)

</details>



## Purpose and Scope
This page details the implementation of PICA200 fixed-function hardware units within the Zakuro software rasterizer pipeline (`crates/zakuro-gpu/src/`). These units handle per-fragment operations that occur after vertex and geometry shading, including the six-stage texture environment (`tev.rs`), fragment lighting lookup tables (`lighting.rs`), fog depth mixing (`fog.rs`), procedural textures (`proctex.rs`), and the output merger (`blend.rs` and `pattern.rs`).

---

## 1. Texture Environment (TEV) Combiners
The PICA200 texture environment consists of six configurable combiner stages (`crates/zakuro-gpu/src/tev.rs`). Each stage processes up to three input sources for color and alpha channels, applying operations such as `Replace`, `Modulate`, `Add`, `Lerp`, and `Dot3Rgb`.

The entire TEV block is decoded from the GPU register file once per draw call rather than per-pixel to optimize performance:
- `TexEnv::read` parses register bases from `STAGE_REGISTERS` [crates/zakuro-gpu/src/tev.rs:4-132]().
- `Source` variants include primary color, primary/secondary fragment colors, textures (0–3), previous buffer, constant, and previous stage output [crates/zakuro-gpu/src/tev.rs:16-42]().
- `Operation` variants dictate how inputs are combined, while tracking input counts via `Operation::inputs` [crates/zakuro-gpu/src/tev.rs:45-83]().

Diagram Title: TEV and Lighting Data Flow Architecture
```mermaid
graph TD
    subgraph "Code Space Entities"
        R[Registers &[u32]] -->|TexEnv::read| TE[TexEnv struct]
        TE -->|stages| S[Stage struct]
        S -->|color_sources/alpha_sources| SRC[Source enum]
        S -->|color_op/alpha_op| OP[Operation enum]
        L[lighting.rs Tables] -->|fragment lighting| FFC[Primary/Secondary Fragment Color]
        FFC -->|reads_lighting| SRC
    end
```
Sources: `crates/zakuro-gpu/src/tev.rs`, `crates/zakuro-gpu/src/lighting.rs`

Sources: `crates/zakuro-gpu/src/tev.rs`

---

## 2. Fragment Lighting Lookup Tables
Per-pixel lighting is managed in `crates/zakuro-gpu/src/lighting.rs`. Zakuro implements Citra-compatible fragment lighting where surface orientations handed over from the vertex shader as quaternions are shaded using configured lights, storing results into primary (diffuse) and secondary (specular) fragment colors.

Key structures include:
- `Tables`: Maintains 24 lookup tables containing 256 entries each, tracked by a `generation` counter to invalidate cached copies [crates/zakuro-gpu/src/lighting.rs:36-47]().
- `Tables::write`: Decodes writes to table data registers into 0.12 fixed-point values with 11-bit magnitude/sign steps [crates/zakuro-gpu/src/lighting.rs:69-84]().
- Vector utility functions (`dot`, `cross`, `normalized`, `rotate`) execute quaternion-based rotations and lighting vector math [crates/zakuro-gpu/src/lighting.rs:124-143]().

Diagram Title: Lighting Lookup Tables and Code Flow
```mermaid
graph TD
    subgraph "Code Space Entities"
        Reg[registers: &mut [u32]] -->|Tables::write| T[Tables struct]
        T -->|generation increment| Gen[generation: u64]
        T -->|entries access| Lookup[Tables::lookup]
        LightStruct[Light struct] -->|specular/diffuse/ambient| Shade[Per-Pixel Lighting Calculation]
    end
```
Sources: `crates/zakuro-gpu/src/lighting.rs`

Sources: `crates/zakuro-gpu/src/lighting.rs`

---

## 3. Fog Tables & Depth Mixing
The fog unit (`crates/zakuro-gpu/src/fog.rs`) mixes a configurable fog color into a fragment's color based on its depth value after TEV combination.

- `Table`: Manages 128 entries of fog factors and steps [crates/zakuro-gpu/src/fog.rs:14-30]().
- `Table::write`: Parses 13-bit factors and signed step values [crates/zakuro-gpu/src/fog.rs:51-60]().
- `Fog::apply`: Computes the linear/gas interpolation factor using depth (with optional flip mode) and linearly blends host color channels with the target fog color [crates/zakuro-gpu/src/fog.rs:85-95]().

Sources: `crates/zakuro-gpu/src/fog.rs`

---

## 4. Procedural Textures (Proctex)
Procedural textures are handled in `crates/zakuro-gpu/src/proctex.rs`. Instead of reading surface memory, the PICA200 generates texture patterns per fragment using noise coordinates and lookup tables.

- `Tables`: Encapsulates three map tables (`NOISE`, `COLOR_MAP`, `ALPHA_MAP`) of 128 entries each, plus `COLOR` and `COLOR_DIFF` tables containing 256 entries [crates/zakuro-gpu/src/proctex.rs:28-38]().
- `ProcTex::read`: Initializes procedural configuration from `REG_TEXTURE_CONFIG` [crates/zakuro-gpu/src/proctex.rs:146-160]().
- `ProcTex::sample`: Clamps, shifts, and perturbs input coordinates with noise amplitudes before sampling tables [crates/zakuro-gpu/src/proctex.rs:163-174]().

Diagram Title: Procedural Texture & Output Merger Architecture
```mermaid
graph TD
    subgraph "Code Space Entities"
        Regs[registers &[u32]] -->|ProcTex::read| PT[ProcTex struct]
        PT -->|sample u, v| PTTab[proctex::Tables struct]
        Bl[Blend::read] -->|Blend struct| BO[Blend::apply]
        Pat[pattern::fill] -->|bytes & pattern| FillMem[Buffer Initialization]
    end
```
Sources: `crates/zakuro-gpu/src/proctex.rs`, `crates/zakuro-gpu/src/blend.rs`, `crates/zakuro-gpu/src/pattern.rs`

Sources: `crates/zakuro-gpu/src/proctex.rs`

---

## 5. Output Merger: Blending, Logic Ops, and Pattern Helpers
The output merger handles the combination of rasterized fragments with existing frame buffer contents.

### Blending and Logic Operations (`blend.rs`)
- `Blend::read`: Inspects `REG_COLOR_OPERATION` to determine whether blending or logic-op mode is active [crates/zakuro-gpu/src/blend.rs:136-158]().
- `Equation`: Supports `Add`, `Subtract`, `ReverseSubtract`, `Min`, and `Max` [crates/zakuro-gpu/src/blend.rs:10-43]().
- `Factor`: Evaluates source, destination, and constant color/alpha factors [crates/zakuro-gpu/src/blend.rs:46-118]().
- `LogicOp`: Provides 16 bitwise boolean operations for non-blending pixel writes [crates/zakuro-gpu/src/blend.rs:183-215]().

### Pattern and Buffer Fills (`pattern.rs`)
- `pattern.rs` optimizes repeated byte fills (such as frame buffer clearing) by comparing and writing memory in pre-computed blocks (`BLOCK = 48`, `SPAN = 3072`) [crates/zakuro-gpu/src/pattern.rs:6-20]().
- `holds` verifies if a buffer region matches a repeating pattern [crates/zakuro-gpu/src/pattern.rs:34-37]().
- `fill` writes matching patterns efficiently across buffer chunks [crates/zakuro-gpu/src/pattern.rs:42-50]().

Sources: `crates/zakuro-gpu/src/blend.rs`, `crates/zakuro-gpu/src/pattern.rs`

---

# Page: Hardware (Vulkan) Rasterizer

# Hardware (Vulkan) Rasterizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-gpu/shaders/upright.comp](crates/zakuro-gpu/shaders/upright.comp)
- [crates/zakuro-gpu/shaders/upright_image.comp.spv](crates/zakuro-gpu/shaders/upright_image.comp.spv)
- [crates/zakuro-gpu/src/device.rs](crates/zakuro-gpu/src/device.rs)
- [crates/zakuro-gpu/src/lighting.rs](crates/zakuro-gpu/src/lighting.rs)
- [crates/zakuro-gpu/src/proctex.rs](crates/zakuro-gpu/src/proctex.rs)
- [crates/zakuro-gpu/src/raster/hardware.rs](crates/zakuro-gpu/src/raster/hardware.rs)
- [crates/zakuro-gpu/src/raster/hardware/hasher.rs](crates/zakuro-gpu/src/raster/hardware/hasher.rs)
- [crates/zakuro-gpu/src/tev.rs](crates/zakuro-gpu/src/tev.rs)

</details>



The hardware rasterizer implemented in `crates/zakuro-gpu/src/raster/hardware.rs` maps PICA200 command lists, vertex processing, fragment combiners, and framebuffer operations directly onto host GPUs using Vulkan [crates/zakuro-gpu/src/raster/hardware.rs:1-16](). It handles vertex shading, primitive assembly, hardware rasterization, texture environment (TEV) emulation, fragment tests, blending, and texture/framebuffer memory management [crates/zakuro-gpu/src/raster/hardware.rs:1-16]().

---

## Ring Buffers and In-Flight Frames

To minimize synchronization stalls between the CPU and the host GPU, the hardware rasterizer employs a ring buffer architecture alongside an in-flight frame tracking system [crates/zakuro-gpu/src/raster/hardware.rs:12-15]().

- **`RING_SIZE`**: Defined as 64 megabytes (`64 << 20`), this allocation pool holds vertices, uniform blocks, and staging uploads for command batches [crates/zakuro-gpu/src/raster/hardware.rs:61]().
- **`IN_FLIGHT`**: Fixed at `3` concurrent frames/batches, allowing the CPU to record command buffers for future frames while the GPU processes active frames [crates/zakuro-gpu/src/raster/hardware.rs:63-64]().
- **`RING_FLUSH`**: Triggered when half of the ring buffer (`RING_SIZE / 2`) is consumed, forcing synchronization to ensure that pending draws find available space [crates/zakuro-gpu/src/raster/hardware.rs:66-67]().

```mermaid
graph TD
    subgraph "Host CPU Recording"
        A["Draw command"] --> B["Staged into RING_SIZE buffer"]
        B --> C{"Ring usage > RING_FLUSH?"}
        C -- "Yes" --> D["Flush/Wait Batch"]
        C -- "No" --> E["Continue Recording"]
    end
    subgraph "Vulkan Subsystem"
        E --> F["IN_FLIGHT (3) Frames"]
        F --> G["Queue Submit"]
    end
    
    style A fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Diagram 1: Ring buffer management and batch submission across in-flight frames.*

Sources: [crates/zakuro-gpu/src/raster/hardware.rs:61-68]()

---

## Surfaces, Twins, and Memory Synchronization

Guest memory images persist between command lists [crates/zakuro-gpu/src/raster/hardware.rs:7-10](). When a guest buffer is targeted by a draw operation, it is uploaded to the GPU on first access unless its state matches the GPU's cached version [crates/zakuro-gpu/src/raster/hardware.rs:7-10]().

- **Twins**: Buffers and textures maintain host-side representations that mirror guest memory allocations.
- **Write-back**: Data is downloaded from GPU VRAM back to guest memory only when an external consumer (such as the CPU, a texture read, or a software fill) requires the updated contents [crates/zakuro-gpu/src/raster/hardware.rs:9-10](). Display transfers run natively on the GPU via compute pipelines such as `crates/zakuro-gpu/shaders/upright.comp` [crates/zakuro-gpu/shaders/upright.comp:1-33]().

```mermaid
graph LR
    subgraph "Guest Memory Space"
        GM["GpuMemory / Guest Buffers"]
    end
    subgraph "Vulkan Device"
        VB["Host VRAM / Twins"]
        TW["upright.comp / Display Transfer"]
    end
    
    GM -->|"First Draw Upload"| VB
    VB -->|"Write-back / CPU Read"| GM
    VB --> TW
    
    style GM fill:none,stroke:#000,stroke-width:2px
    style VB fill:none,stroke:#000,stroke-width:2px
```
*Diagram 2: Synchronization flow between guest memory blocks and Vulkan twin resources.*

Sources: [crates/zakuro-gpu/src/raster/hardware.rs:7-15](), [crates/zakuro-gpu/shaders/upright.comp:1-33]()

---

## Pipeline Cache, Shaders & Async Compilation

The rasterizer relies on pre-compiled SPIR-V shaders and manages specialized fragment pipelines depending on depth write requirements [crates/zakuro-gpu/src/raster/hardware.rs:42-52]().

- **Shader Binaries**: Includes vertex shaders (`raster.vert.spv`), fragment shaders (`raster.frag.spv`, `raster_depth.frag.spv`), transform feedback/shading (`shade.vert.spv`), and compute routines (`transfer.comp.spv`, `depth.comp.spv`, `upright.comp.spv`) [crates/zakuro-gpu/src/raster/hardware.rs:42-52]().
- **Fast Hasher (`hasher.rs`)**: Because standard hashers like SipHash introduce overhead for frequent pipeline lookups, `crates/zakuro-gpu/src/raster/hardware/hasher.rs` implements a high-speed FxHash-style hasher (`Quick`, `QuickMap`, `QuickSet`) optimized for short key structures like pipeline states and program signatures [crates/zakuro-gpu/src/raster/hardware/hasher.rs:10-26]().

Sources: [crates/zakuro-gpu/src/raster/hardware.rs:42-52](), [crates/zakuro-gpu/src/raster/hardware/hasher.rs:10-68]()

---

## Fixed-Function State, Draw Structures & Evaluators

Draw calls are encapsulated by the `Draw` struct, which aggregates register states, render targets, viewports, scissor boxes, lighting parameters, and texture environment configs [crates/zakuro-gpu/src/raster/hardware.rs:117-140]().

- **`Draw` struct**: Holds references to guest registers, target indices, color formats, scissor configurations (`[i32; 4]`), and depth maps [crates/zakuro-gpu/src/raster/hardware.rs:117-140]().
- **`Recorded` struct**: Caches state transitions and Vulkan pipeline objects after staging input uniforms, avoiding redundant re-evaluations for identical draw states [crates/zakuro-gpu/src/raster/hardware.rs:147-155]().
- **Lighting and Procedural Textures**: Interacts with `crates/zakuro-gpu/src/lighting.rs` for hardware table lookups and `crates/zakuro-gpu/src/proctex.rs` for procedural texturing generation [crates/zakuro-gpu/src/lighting.rs:36-84](), [crates/zakuro-gpu/src/proctex.rs:28-129]().

Sources: [crates/zakuro-gpu/src/raster/hardware.rs:117-155](), [crates/zakuro-gpu/src/lighting.rs:36-84](), [crates/zakuro-gpu/src/proctex.rs:28-129]()

---

# Page: Shader Translation & JIT

# Shader Translation & JIT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-gpu/Cargo.toml](crates/zakuro-gpu/Cargo.toml)
- [crates/zakuro-gpu/shaders/shade.vert](crates/zakuro-gpu/shaders/shade.vert)
- [crates/zakuro-gpu/shaders/shade.vert.spv](crates/zakuro-gpu/shaders/shade.vert.spv)
- [crates/zakuro-gpu/shaders/transfer.comp](crates/zakuro-gpu/shaders/transfer.comp)
- [crates/zakuro-gpu/shaders/transfer.comp.spv](crates/zakuro-gpu/shaders/transfer.comp.spv)
- [crates/zakuro-gpu/src/shader/batch.rs](crates/zakuro-gpu/src/shader/batch.rs)
- [crates/zakuro-gpu/src/shader/glsl.rs](crates/zakuro-gpu/src/shader/glsl.rs)
- [crates/zakuro-gpu/src/shader/isa.rs](crates/zakuro-gpu/src/shader/isa.rs)
- [crates/zakuro-gpu/src/shader/jit.rs](crates/zakuro-gpu/src/shader/jit.rs)
- [crates/zakuro-gpu/src/shader/mod.rs](crates/zakuro-gpu/src/shader/mod.rs)

</details>



The purpose and scope of this section covers the PICA200 shader translation, decoding, interpretation, Cranelift JIT compilation, GLSL/SPIR-V translation pipelines, and vector batching implemented in `zakuro-gpu`.

## Overview & Architecture

The PICA200 GPU features unified shader units capable of executing both vertex and geometry shaders. `zakuro-gpu` implements multiple execution and compilation tiers for these shaders to balance performance and compatibility.

```mermaid
graph TD
    A["PICA Shader Program"] --> B["ShaderUnit::prepare"]
    B --> C["Interpreter (Interpreter.rs)"]
    B --> D["Vector Batching (batch.rs)"]
    B --> E["Cranelift JIT (jit.rs)"]
    B --> F["GLSL / SPIR-V AOT (glsl.rs)"]
    
    subclass A process
    subclass B process
    subclass C process
    subclass D process
    subclass E process
    subclass F process
```
*Diagram: Shader Execution Tiers in zakuro-gpu*

Sources:
- `crates/zakuro-gpu/src/shader/mod.rs:1-10` [crates/zakuro-gpu/src/shader/mod.rs]()
- `crates/zakuro-gpu/src/shader/jit.rs:1-9` [crates/zakuro-gpu/src/shader/jit.rs]()
- `crates/zakuro-gpu/src/shader/glsl.rs:1-12` [crates/zakuro-gpu/src/shader/glsl.rs]()

---

## ISA Decode & `ShaderUnit`

The PICA instruction set architecture (ISA) decode parses 32-bit instruction words into strongly typed `OpCode` variants, operand descriptors, and immediate fields via `isa::Instruction`.

```mermaid
graph LR
    U["Raw u32 Word"] --> I["Instruction(u32)"]
    I --> O["OpCode::from_raw"]
    I --> D["Descriptor Index"]
    I --> S["Source Registers"]
    
    subclass U process
    subclass I process
    subclass O process
    subclass D process
    subclass S process
```
*Diagram: Instruction Decoding Flow*

`ShaderUnit` (`crates/zakuro-gpu/src/shader/mod.rs`) maintains the persistent state of a shader program, including instruction memory (`PROGRAM_SIZE`), descriptor arrays (`DESCRIPTOR_SIZE`), uniforms, and translation caches (`decoded_before`).

Sources:
- `crates/zakuro-gpu/src/shader/isa.rs:1-48` [crates/zakuro-gpu/src/shader/isa.rs]()
- `crates/zakuro-gpu/src/shader/mod.rs:38-60` [crates/zakuro-gpu/src/shader/mod.rs]()

---

## Vector Batching (`batch.rs`)

To optimize software execution paths, `batch.rs` processes multiple vertices or primitives simultaneously using wide vector registers (`f32x8`). Each lane executes identically to the interpreter, handling control flow branching by duplicating or splitting batch contexts into `Fork` records when lanes diverge.

```mermaid
graph TD
    BT["batch::run"] --> ST["start()"]
    ST --> EX["execute() (LANES = 8)"]
    EX --> BR{{"Branch Divergence?"}}
    BR -->|Yes| FK["Fork Batches"]
    BR -->|No| CN["Continue Execution"]
    FK --> MERGE["Merge Output Registers"]
    CN --> MERGE
    
    subclass BT process
    subclass ST process
    subclass EX process
    subclass BR process
    subclass FK process
    subclass CN process
    subclass MERGE process
```
*Diagram: Vector Batch Execution and Branch Forking*

Sources:
- `crates/zakuro-gpu/src/shader/batch.rs:1-118` [crates/zakuro-gpu/src/shader/batch.rs]()

---

## Cranelift JIT Compilation (`jit.rs`)

When the `jit` feature is enabled, shaders are compiled directly to host machine code using Cranelift (`crates/zakuro-gpu/src/shader/jit.rs`). 

```mermaid
graph TD
    JT["ShaderUnit::prepare"] --> CT["jit::Context"]
    CT --> CL["Cranelift JITBuilder"]
    CL --> CM["JITModule / Native Code"]
    CM --> RUN["Execute 4 Lanes in Parallel"]
    
    subclass JT process
    subclass CT process
    subclass CL process
    subclass CM process
    subclass RUN process
```
*Diagram: Cranelift JIT Compilation Pipeline*

- **`Context`**: Defined with `#[repr(C, align(16))]`, managing inputs, outputs, scratch pads, and uniform pointers [crates/zakuro-gpu/src/shader/jit.rs:46-58]().
- **Helpers**: Rare or complex operations (such as `floor`, `exp2`, `log2`, and `lit`) are called via FFI-like external functions (`extern "C"`) taking a `*mut Context` pointer [crates/zakuro-gpu/src/shader/jit.rs:144-176]().

Sources:
- `crates/zakuro-gpu/src/shader/jit.rs:1-72` [crates/zakuro-gpu/src/shader/jit.rs]()
- `crates/zakuro-gpu/Cargo.toml:7-12` [crates/zakuro-gpu/Cargo.toml]()

---

## GLSL & SPIR-V Translation (`glsl.rs`)

For hardware-accelerated Vulkan or OpenGL backends, PICA programs can be translated ahead-of-time into GLSL vertex shaders (`crates/zakuro-gpu/src/shader/glsl.rs`) and subsequently compiled to SPIR-V using the `naga` crate.

```mermaid
graph LR
    TR["Program & Entry Point"] --> TS["Translator::new()"]
    TS --> RN["Build Basic Blocks / Runs"]
    RN --> GL["generate GLSL Source"]
    GL --> NC["naga::front::glsl & Validator"]
    NC --> SPV["naga::back::spv::write_vec"]
    
    subclass TR process
    subclass TS process
    subclass RN process
    subclass GL process
    subclass NC process
    subclass SPV process
```
*Diagram: GLSL and SPIR-V Translation Pipeline*

- **`translate`**: Analyzes instruction basic block layouts, swizzles, masks, and semantics to generate clean GLSL code matching the interface defined in `crates/zakuro-gpu/shaders/shade.vert` [crates/zakuro-gpu/src/shader/glsl.rs:59-70]().
- **`compile`**: Uses `naga` to parse GLSL sources, validate instructions against capabilities, and emit SPIR-V binary words (`Vec<u32>`) safely protected via `std::panic::catch_unwind` [crates/zakuro-gpu/src/shader/glsl.rs:75-101]().

Sources:
- `crates/zakuro-gpu/src/shader/glsl.rs:1-101` [crates/zakuro-gpu/src/shader/glsl.rs]()
- `crates/zakuro-gpu/shaders/shade.vert:1-50` [crates/zakuro-gpu/shaders/shade.vert]()

---

Sources:
- `crates/zakuro-gpu/src/shader/mod.rs` [crates/zakuro-gpu/src/shader/mod.rs]()
- `crates/zakuro-gpu/src/shader/jit.rs` [crates/zakuro-gpu/src/shader/jit.rs]()
- `crates/zakuro-gpu/src/shader/glsl.rs` [crates/zakuro-gpu/src/shader/glsl.rs]()
- `crates/zakuro-gpu/src/shader/batch.rs` [crates/zakuro-gpu/src/shader/batch.rs]()
- `crates/zakuro-gpu/src/shader/isa.rs` [crates/zakuro-gpu/src/shader/isa.rs]()
- `crates/zakuro-gpu/Cargo.toml` [crates/zakuro-gpu/Cargo.toml]()

---

# Page: GLSL/SPIR-V Shader Assets

# GLSL/SPIR-V Shader Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-gpu/shaders/present.frag](crates/zakuro-gpu/shaders/present.frag)
- [crates/zakuro-gpu/shaders/present.frag.spv](crates/zakuro-gpu/shaders/present.frag.spv)
- [crates/zakuro-gpu/shaders/present_stereo.frag.spv](crates/zakuro-gpu/shaders/present_stereo.frag.spv)
- [crates/zakuro-gpu/shaders/raster.frag](crates/zakuro-gpu/shaders/raster.frag)
- [crates/zakuro-gpu/shaders/raster.frag.spv](crates/zakuro-gpu/shaders/raster.frag.spv)
- [crates/zakuro-gpu/shaders/raster.vert](crates/zakuro-gpu/shaders/raster.vert)
- [crates/zakuro-gpu/shaders/raster.vert.spv](crates/zakuro-gpu/shaders/raster.vert.spv)
- [crates/zakuro-gpu/shaders/raster_depth.frag.spv](crates/zakuro-gpu/shaders/raster_depth.frag.spv)
- [crates/zakuro-gpu/shaders/upright.comp.spv](crates/zakuro-gpu/shaders/upright.comp.spv)

</details>



The `crates/zakuro-gpu/shaders/` directory houses all GLSL source shaders and their pre-compiled SPIR-V binaries (`.spv`) used by the Vulkan backend of `zakuro-gpu`. These assets implement PICA200 rasterization stages, texture environment (TEV) combiners, fragment lighting, depth calculations, presentation post-processing, stereoscopic 3D rendering, and screen orientation correction.

---

## 1. Shader Directory Layout & Build Artifacts

The shader asset directory contains GLSL source shaders alongside their compiled binary counterparts. Shaders requiring variant compilation (such as stereoscopic presentation) utilize preprocessor definitions like `STEREO` [crates/zakuro-gpu/shaders/present.frag:1-5]().

The primary shader assets include:
- `raster.vert` & `raster.vert.spv`: Vertex shader transforming pre-shaded geometry and passing varyings [crates/zakuro-gpu/shaders/raster.vert:1-30]().
- `raster.frag` & `raster.frag.spv`: Fragment shader executing PICA200 TEV stages, texturing, alpha testing, and lighting [crates/zakuro-gpu/shaders/raster.frag:1-163]().
- `raster_depth.frag.spv`: Specialized fragment SPIR-V asset for depth-only rendering passes [crates/zakuro-gpu/shaders/raster_depth.frag.spv:1-32]().
- `present.frag`, `present.frag.spv`, & `present_stereo.frag.spv`: Presentation fragment shaders handling window scaling, filtering modes, and stereo formats [crates/zakuro-gpu/shaders/present.frag:1-90]().
- `upright.comp.spv`: Compute shader asset for display orientation correction [crates/zakuro-gpu/shaders/upright.comp.spv:1-10]().

```mermaid
graph TD
    subgraph "GLSL Source Space"
        RF["crates/zakuro-gpu/shaders/raster.frag"]
        RV["crates/zakuro-gpu/shaders/raster.vert"]
        PF["crates/zakuro-gpu/shaders/present.frag"]
    end

    subgraph "SPIR-V Build Artifacts"
        RFSV["crates/zakuro-gpu/shaders/raster.frag.spv"]
        RVSV["crates/zakuro-gpu/shaders/raster.vert.spv"]
        PFSV["crates/zakuro-gpu/shaders/present.frag.spv"]
        PSSV["crates/zakuro-gpu/shaders/present_stereo.frag.spv"]
        RDSV["crates/zakuro-gpu/shaders/raster_depth.frag.spv"]
        UPSV["crates/zakuro-gpu/shaders/upright.comp.spv"]
    end

    RF -->|"glslc"| RFSV
    RV -->|"glslc"| RVSV
    PF -->|"glslc"| PFSV
    PF -->|"glslc -DSTEREO"| PSSV
    
    style RF fill:#none,stroke:#000,stroke-width:1px
    style RV fill:#none,stroke:#000,stroke-width:1px
    style PF fill:#none,stroke:#000,stroke-width:1px
    style RFSV fill:#none,stroke:#000,stroke-width:1px
    style RVSV fill:#none,stroke:#000,stroke-width:1px
    style PFSV fill:#none,stroke:#000,stroke-width:1px
    style PSSV fill:#none,stroke:#000,stroke-width:1px
    style RDSV fill:#none,stroke:#000,stroke-width:1px
    style UPSV fill:#none,stroke:#000,stroke-width:1px
```
*Figure 1: Shader Asset Compilation Pipeline Mapping.*

Sources: `crates/zakuro-gpu/shaders/raster.frag`, `crates/zakuro-gpu/shaders/raster.vert`, `crates/zakuro-gpu/shaders/present.frag`, `crates/zakuro-gpu/shaders/raster.frag.spv`, `crates/zakuro-gpu/shaders/raster.vert.spv`, `crates/zakuro-gpu/shaders/present.frag.spv`, `crates/zakuro-gpu/shaders/present_stereo.frag.spv`, `crates/zakuro-gpu/shaders/raster_depth.frag.spv`, `crates/zakuro-gpu/shaders/upright.comp.spv`.

---

## 2. PICA200 Rasterizer Shaders

### Vertex Processing (`raster.vert`)
`raster.vert` accepts pre-shaded, clipped vertices from the host rasterizer subsystem [crates/zakuro-gpu/shaders/raster.vert:1-5](). It preserves the perspective-correct `w` component and exposes position, color, texture coordinates (`texcoords01`, `texcoord2_depth`), quaternions, and view vectors [crates/zakuro-gpu/shaders/raster.vert:5-18](). The mapped depth is output via a `noperspective` float qualifier [crates/zakuro-gpu/shaders/raster.vert:15-16]().

Sources: `crates/zakuro-gpu/shaders/raster.vert`.

### Fragment Processing & Pipeline Specialization (`raster.frag`)
`raster.frag` implements the PICA200's six TEV (Texture Environment) combiner stages, multi-texturing units, fragment lighting models, and alpha testing [crates/zakuro-gpu/shaders/raster.frag:1-50](). 

To avoid branching overhead for dynamic combiner configurations, the shader uses GLSL `constant_id` specialization constants (`SOURCE0` through `DYNAMIC`) [crates/zakuro-gpu/shaders/raster.frag:22-56](). The Vulkan backend compiles distinct pipeline variants so the driver optimizes away unused combiner paths [crates/zakuro-gpu/shaders/raster.frag:16-21]().

```mermaid
graph TD
    subgraph "Specialization & Binding Space"
        SC["constant_id (0-29)\nSOURCE0..DYNAMIC\ncrate/zakuro-gpu/shaders/raster.frag:22-56"]
        UB["std140 uniform Draw\ntev[12], misc, units[3], flags, light_config\ncrate/zakuro-gpu/shaders/raster.frag:77-104"]
        TB["std430 readonly buffer Tables\ntables[]\ncrate/zakuro-gpu/shaders/raster.frag:116-122"]
    end

    subgraph "Execution Functions"
        SR["stage_registers()\ncrate/zakuro-gpu/shaders/raster.frag:108-114"]
        SU["sample_unit()\ncrate/zakuro-gpu/shaders/raster.frag:144-163"]
        MN["main()\ncrate/zakuro-gpu/shaders/raster.frag"]
    end

    SC -->|"configures branch elimination"| MN
    UB -->|"supplies TEV/lighting state"| SR
    TB -->|"provides lookup LUTs/fog"| MN
    SR -->|"evaluates registers"| MN
    SU -->|"samples texture0..2"| MN

    style SC fill:#none,stroke:#000,stroke-width:1px
    style UB fill:#none,stroke:#000,stroke-width:1px
    style TB fill:#none,stroke:#none,stroke-width:1px
    style SR fill:#none,stroke:#000,stroke-width:1px
    style SU fill:#none,stroke:#000,stroke-width:1px
    style MN fill:#none,stroke:#000,stroke-width:1px
```
*Figure 2: PICA200 Fragment Pipeline Specialization & Uniform Data Flow.*

The fragment shader binds:
- `set = 0, binding = 0..2`: Texture samplers `texture0`, `texture1`, `texture2` [crates/zakuro-gpu/shaders/raster.frag:58-60]().
- `set = 0, binding = 3`: Uniform buffer `Draw` containing TEV stage configurations, light structures, global ambient values, and procedural texture registers [crates/zakuro-gpu/shaders/raster.frag:77-104]().
- `set = 0, binding = 4`: Read-only storage buffer `Tables` providing 24 lookup tables, noise, color maps, and fog tables [crates/zakuro-gpu/shaders/raster.frag:116-122]().

Sources: `crates/zakuro-gpu/shaders/raster.frag`.

---

## 3. Presentation and Stereo Backends (`present.frag`)

`present.frag` handles host swapchain presentation [crates/zakuro-gpu/shaders/present.frag:1-90](). It compiles under two variants depending on the presence of the `STEREO` preprocessor definition [crates/zakuro-gpu/shaders/present.frag:2-5]().

### Filtering Modes and Scaling
The `shown()` helper function computes texture derivatives via `fwidth(at) * size` to determine downscaling or upscaling coverage [crates/zakuro-gpu/shaders/present.frag:37-40](). Depending on `crop.mode`, it supports:
- `0`: Smooth interpolation over covered texels [crates/zakuro-gpu/shaders/present.frag:37-55]().
- `1`: Nearest neighbor sampling using `floor(texel) + 0.5` [crates/zakuro-gpu/shaders/present.frag:43-45]().
- `2`: Sharp bilinear blending squeezed into individual window pixels [crates/zakuro-gpu/shaders/present.frag:46-53]().

### Stereoscopic 3D Modes
When compiled with `-DSTEREO`, the shader samples both `screen` (left eye) and `right_eye` textures [crates/zakuro-gpu/shaders/present.frag:9-11,69-71](). It supports two output modes selected by `crop.stereo`:
1. **Anaglyph (Red/Cyan)**: Implements Dubois' least-squares projection matrix to minimize ghosting for host red-cyan glasses [crates/zakuro-gpu/shaders/present.frag:77-82]().
2. **Interleaved (Row-based)**: Alternates left and right eye lines based on `gl_FragCoord.y` parity [crates/zakuro-gpu/shaders/present.frag:83-86]().

Sources: `crates/zakuro-gpu/shaders/present.frag`, `crates/zakuro-gpu/shaders/present.frag.spv`, `crates/zakuro-gpu/shaders/present_stereo.frag.spv`.

---

# Page: Presentation Backends & Overlay

# Presentation Backends & Overlay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-gpu/shaders/overlay.frag](crates/zakuro-gpu/shaders/overlay.frag)
- [crates/zakuro-gpu/shaders/overlay.frag.spv](crates/zakuro-gpu/shaders/overlay.frag.spv)
- [crates/zakuro-gpu/shaders/overlay.vert](crates/zakuro-gpu/shaders/overlay.vert)
- [crates/zakuro-gpu/shaders/overlay.vert.spv](crates/zakuro-gpu/shaders/overlay.vert.spv)
- [crates/zakuro-gpu/src/backend/gl.rs](crates/zakuro-gpu/src/backend/gl.rs)
- [crates/zakuro-gpu/src/backend/mod.rs](crates/zakuro-gpu/src/backend/mod.rs)
- [crates/zakuro-gpu/src/backend/vulkan.rs](crates/zakuro-gpu/src/backend/vulkan.rs)
- [crates/zakuro-gpu/src/backend/vulkan_overlay.rs](crates/zakuro-gpu/src/backend/vulkan_overlay.rs)
- [crates/zakuro-gpu/src/renderer.rs](crates/zakuro-gpu/src/renderer.rs)
- [crates/zakuro/src/present.rs](crates/zakuro/src/present.rs)

</details>



This section covers the presentation layer of Zakuro, which maps emulated 3DS screens (top, bottom, and right/stereo eyes) and the host user interface overlay onto a native window via Vulkan or OpenGL backends, or a null software renderer [crates/zakuro-gpu/src/renderer.rs:1-67](), [crates/zakuro/src/present.rs:1-151](), [crates/zakuro-gpu/src/backend/mod.rs:1-198]().

---

## 1. Renderer Trait & `RendererKind`

The core GPU emulation communicates drawing requests and shader updates to a rendering backend through the `Renderer` trait [crates/zakuro-gpu/src/renderer.rs:31-51](). 

- `RendererKind`: An enum representing the user's choice of rendering backend (`Software`, `OpenGl`, `Vulkan`) [crates/zakuro-gpu/src/renderer.rs:10-18](). It can be parsed from a string configuration using `RendererKind::parse` [crates/zakuro-gpu/src/renderer.rs:21-29]().
- `DrawCall`: Encapsulates indexing flags and a reference to the active register file (`registers`) without copying [crates/zakuro-gpu/src/renderer.rs:4-7]().
- `Renderer`: Defines methods including `name(&self)`, `draw(&mut self, call: DrawCall<'_>)`, `upload_shader_code(&mut self, word: u32)`, `upload_shader_operand_descriptor(&mut self, word: u32)`, and `end_frame(&mut self)` [crates/zakuro-gpu/src/renderer.rs:31-51]().
- `SoftwareRenderer`: A stub implementation of `Renderer` used when software rendering is active, counting draw calls without 3D rasterization [crates/zakuro-gpu/src/renderer.rs:53-67]().

```mermaid
graph TD
    A[RendererKind] -->|Parses| B[Renderer Trait]
    B -->|Implemented by| C[SoftwareRenderer]
    B -->|Implemented by| D[HardwareRasterizer]
    E[DrawCall] -->|Passed to| B
    
    sub:Sources:crates/zakuro-gpu/src/renderer.rs:1-68
```

Sources: `crates/zakuro-gpu/src/renderer.rs` [crates/zakuro-gpu/src/renderer.rs:1-67]()

---

## 2. Host Swapchain & Window Wiring (`present.rs`)

The frontend application binds presentation backends to a window using `winit` and `glutin` via `crates/zakuro/src/present.rs` [crates/zakuro/src/present.rs:1-151](). 

- `Backend`: An enum unifying the underlying presentation mechanisms (`OpenGl`, `Vulkan`, or `None`) [crates/zakuro-gpu/src/renderer.rs:10-18](), [crates/zakuro/src/present.rs:20-30]().
- `Backend::create`: Instantiates the appropriate backend and window based on `RendererKind` [crates/zakuro-gpu/src/present.rs:33-48]().
- `Backend::present`: Dispatches screen textures (`top`, `bottom`, `right`) and UI overlays (`overlay`) to the active graphics API swapchain [crates/zakuro-gpu/src/renderer.rs:1-67]().
- Configuration wrappers (`resize`, `waits_for_display`, `shared_device`, `set_scaling`, `set_stereo`, `set_layout`, `set_top_width`) delegate state changes directly to the underlying presenter instance [crates/zakuro/src/present.rs:58-127]().

```mermaid
graph TD
    A["Backend::create"] --> B{"RendererKind"}
    B -->|OpenGl| C["create_opengl"]
    B -->|Vulkan| D["create_vulkan"]
    B -->|Software| E["Backend::None"]
    
    F["Backend::present"] --> G["GlPresenter::present"]
    F --> H["VulkanPresenter::present"]

    sub:Sources:crates/zakuro/src/present.rs:1-151
```

Sources: `crates/zakuro/src/present.rs` [crates/zakuro/src/present.rs:1-151]()

---

## 3. Layout, Viewports, and Filtering

The module `crates/zakuro-gpu/src/backend/mod.rs` manages screen geometry, arrangement layouts, and scaling filters prior to presentation [crates/zakuro-gpu/src/backend/mod.rs:1-198]().

- `ScreenImage`: Holds raw RGBA8 pixel slices or GPU-side references (`GpuScreen`) for a single emulated screen [crates/zakuro-gpu/src/backend/mod.rs:12-17]().
- `ScreenLayout`: Defines how screens are positioned relative to each other (`Stacked`, `SideBySide`, `TopOnly`, `BottomOnly`, `LargeTop`) [crates/zakuro-gpu/src/backend/mod.rs:93-106](). Its `.size()` method computes the base virtual console layout dimensions [crates/zakuro-gpu/src/backend/mod.rs:132-138]().
- `ScreenFilter`: Controls scaling interpolation mode (`Smooth`, `Sharp`, `Pixels`) [crates/zakuro-gpu/src/backend/mod.rs:109-119]().
- `layout`: Computes exact viewport offsets and dimensions within the host window given scaling parameters and integer zoom preferences [crates/zakuro-gpu/src/backend/mod.rs:163-198]().

Sources: `crates/zakuro-gpu/src/backend/mod.rs` [crates/zakuro-gpu/src/backend/mod.rs:1-198]()

---

## 4. Vulkan Presentation Backend

The Vulkan backend (`crates/zakuro-gpu/src/backend/vulkan.rs` and `vulkan_overlay.rs`) provides hardware-accelerated presentation and UI compositing using Ash [crates/zakuro-gpu/src/backend/vulkan.rs:1-183](), [crates/zakuro-gpu/src/backend/vulkan_overlay.rs:1-179]().

- `VulkanPresenter`: Manages the Vulkan instance, physical/logical device selection, swapchain image views, framebuffers, rendering passes, descriptor sets, and synchronization primitives (`image_available`, `render_finished`, `in_flight` fences) [crates/zakuro-gpu/src/backend/vulkan.rs:70-130]().
- `Screen`: Tracks Vulkan image handles, device memory, image views, staging buffers, staging memory mappings, and dirty/initialized states for individual screen buffers [crates/zakuro-gpu/src/backend/vulkan.rs:50-68]().
- `OverlayPainter`: Implemented in `vulkan_overlay.rs`, this struct manages UI geometry, vertex/index staging buffers across frames in flight (`geometry`), garbage collection of expired GPU resources (`garbage`), and font/texture cache uploads [crates/zakuro-gpu/src/backend/vulkan_overlay.rs:47-66]().

Sources: `crates/zakuro-gpu/src/backend/vulkan.rs` [crates/zakuro-gpu/src/backend/vulkan.rs:1-183](), `crates/zakuro-gpu/src/backend/vulkan_overlay.rs` [crates/zakuro-gpu/src/backend/vulkan_overlay.rs:1-179]()

---

## 5. OpenGL Presentation Backend

The OpenGL backend (`crates/zakuro-gpu/src/backend/gl.rs`) implements presentation using `glow` [crates/zakuro-gpu/src/backend/gl.rs:1-191]().

- `GlPresenter`: Initializes a `glow::Context` using a provided function loader, compiling presentation shaders (`VERTEX_SHADER`, `SAMPLE`, `SCREEN_MAIN`) and stereo layout shaders (`STEREO_MAIN`) [crates/zakuro-gpu/src/backend/gl.rs:9-90](), [crates/zakuro-gpu/src/backend/gl.rs:125-144]().
- Textures: Allocates three textures (top, bottom, right eye) with linear filtering and `CLAMP_TO_EDGE` wrapping [crates/zakuro-gpu/src/backend/gl.rs:168-191](). Pixel uploads utilize texture sizing tracking to optimize calls via `tex_sub_image_2d` when dimensions remain constant [crates/zakuro-gpu/src/backend/gl.rs:135-144]().
- `GlOverlay`: Manages UI rendering programs, VAOs, vertex/index buffers, and an overlay texture cache map [crates/zakuro-gpu/src/backend/gl.rs:117-123]().

Sources: `crates/zakuro-gpu/src/backend/gl.rs` [crates/zakuro-gpu/src/backend/gl.rs:1-191]()

---

# Page: Frame Interpolation & Texture Packs

# Frame Interpolation & Texture Packs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-core/src/loader.rs](crates/zakuro-core/src/loader.rs)
- [crates/zakuro-gpu/src/interpolation.rs](crates/zakuro-gpu/src/interpolation.rs)
- [crates/zakuro-gpu/src/pack.rs](crates/zakuro-gpu/src/pack.rs)

</details>



This section documents Zakuro's GPU enhancement subsystems implemented in `crates/zakuro-gpu/`, focusing on uniform-based frame interpolation for titles running at half-refresh rates (e.g., 30 FPS games on a 60 FPS refresh cycle) and custom texture pack loading with asynchronous disk I/O and hashing strategies.

---

## 1. Uniform-Based Frame Interpolation

For 3ds titles that output frames every other vertical refresh, Zakuro implements uniform-based frame interpolation inside `crates/zakuro-gpu/src/interpolation.rs`. Instead of blending rasterized pixels directly, Zakuro matches draw calls across consecutive frames, compares their vertex shader float uniforms, and re-executes draw calls using interpolated uniform values [crates/zakuro-gpu/src/interpolation.rs:1-10].

The core state is managed by the `Interpolation` struct, which maintains tracking maps for the previous frame (`before`), the current frame (`now`), reusable allocation buffers (`spare`), and fingerprint profiles (`placing`) [crates/zakuro-gpu/src/interpolation.rs:94-115].

```mermaid
graph TD
    subcode["Code Entity Space"]
        A["Interpolation::draw"] --> B["key() function"]
        B --> C["now: HashMap<u64, Drawn>"]
        C --> D["nearest() lookup"]
        D --> E["Matches struct"]
        E --> F["Matches::smooth()"]
    end
    subclass["Natural Language Space"]
        A:::ext
        style A fill:none,stroke:none
    end
```
*Diagram 1: Frame Interpolation pipeline and state lookup mapping natural concepts to `Interpolation` and `Drawn` structures.*

Sources: `crates/zakuro-gpu/src/interpolation.rs:1-149`

---

## 2. Jump Detection & Smoothness Metrics

To prevent visual artifacts when objects undergo discontinuous motion (e.g., camera cuts, object spawning, or sprite sheet index changes), Zakuro evaluates whether a transformation change constitutes a smooth movement or a "jump" [crates/zakuro-gpu/src/interpolation.rs:21-27].

### Jump Constants and Heuristics
- `JUMP` (`0.5`): Threshold for positional or scale shift deltas between frames [crates/zakuro-gpu/src/interpolation.rs:28].
- `JUMP_PART` (`0.25`): Sub-component movement proportionality limit [crates/zakuro-gpu/src/interpolation.rs:29].
- `NEAREST` (`32`): Maximum historical draw distance scanned for matching operations [crates/zakuro-gpu/src/interpolation.rs:41].
- `RESTLESS` (`4`): Grace-period frame count for high-frequency stepping updates (such as animated sprites) before classifying a change as a full cut [crates/zakuro-gpu/src/interpolation.rs:43-46].

The `Matches` struct records frame telemetry (`draws`, `matched`, `moved`, `jumped`, `jumping`) and provides a evaluation function `Matches::smooth()` to determine if interpolation can be safely applied [crates/zakuro-gpu/src/interpolation.rs:121-137]:

```rust
pub fn smooth(&self) -> bool {
    self.moved > 0 && self.matched * 2 >= self.draws && self.jumped * 4 <= self.matched
}
```
[crates/zakuro-gpu/src/interpolation.rs:134-136]()

Sources: `crates/zakuro-gpu/src/interpolation.rs:20-137`

---

## 3. Custom Texture Pack Loading

Zakuro supports custom texture replacement packs compatible with Citra/Azahar folder layouts via `crates/zakuro-gpu/src/pack.rs` [crates/zakuro-gpu/src/pack.rs:1-7]. A pack consists of a root folder with a `pack.json` configuration file and PNG assets named using the format `tex1_<width>x<height>_<hash>_<format>` [crates/zakuro-gpu/src/pack.rs:1-7].

### Hashing Strategies
The `Hashing` enum controls how texture hashes are computed for lookup [crates/zakuro-gpu/src/pack.rs:17-26]:
- `Hashing::Bytes`: Computes hashes directly over raw memory byte representations (`use_new_hash = true`) [crates/zakuro-gpu/src/pack.rs:19-21].
- `Hashing::Rows`: Computes hashes of textures uploaded in bottom-up row ordering with legacy decoding rules (`use_new_hash = false`) [crates/zakuro-gpu/src/pack.rs:22-26].

### Material State Machine & Asynchronous Loading
Textures are loaded lazily and managed via the `Material` struct, which transitions through disk states using a thread-safe `Mutex<State>` [crates/zakuro-gpu/src/pack.rs:36-52]:

```mermaid
graph TD
    subcode["Code Entity Space"]
        Op["Pack::open"] --> Mat["Material struct"]
        Mat --> StOnDisk["State::OnDisk"]
        StOnDisk --> StRead["State::Reading"]
        StRead --> StLoaded["State::Read(Arc<Picture>)"]
        StRead --> StBroken["State::Broken"]
        Find["Pack::find"] --> Mat
    end
```
*Diagram 2: Texture pack discovery and material loading pipeline showing state transitions in `pack.rs`.*

- `Pack::open`: Scans directories recursively, parses `pack.json`, and populates the material lookup map [crates/zakuro-gpu/src/pack.rs:77-133].
- `Pack::find`: Looks up texture bytes matching either `Hashing::Bytes` or `Hashing::Rows` strategies [crates/zakuro-gpu/src/pack.rs:140-146].
- `Material::picture`: Spawns background worker tasks via `readers()` to load high-resolution PNG assets into `Picture` and mipmap `Level` structures asynchronously [crates/zakuro-gpu/src/pack.rs:158-167].

Sources: `crates/zakuro-gpu/src/pack.rs:1-167`

---

# Page: System Services (HLE)

# System Services (HLE)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-core/src/services/apt.rs](crates/zakuro-core/src/services/apt.rs)
- [crates/zakuro-core/src/services/mod.rs](crates/zakuro-core/src/services/mod.rs)
- [crates/zakuro-core/src/services/nfc.rs](crates/zakuro-core/src/services/nfc.rs)
- [crates/zakuro-core/src/services/srv.rs](crates/zakuro-core/src/services/srv.rs)

</details>



The `services/` module in `zakuro-core` implements High-Level Emulation (HLE) for Nintendo 3DS operating system services (modules). Guest software interacts with these services via IPC (Inter-Process Communication) synchronous requests (`svcSendSyncRequest`), requesting port connections and passing serialized command buffers through Thread Local Storage (TLS) [crates/zakuro-core/src/services/mod.rs:35-92]().

---

## Service Registry and Dispatcher

The entry point for all service requests is `handle_request`, which inspects the active thread's TLS command buffer via `CommandBuffer` and dispatches requests based on the target port or service name [crates/zakuro-core/src/services/mod.rs:88-124](). The `srv:` service (`srv::handle`) acts as the central service directory, allowing titles to register clients, enable notification semaphores, and resolve named service handles via `GetServiceHandle` [crates/zakuro-core/src/services/srv.rs:16-91]().

```mermaid
graph TD
    A["GuestThread"] -->|svcSendSyncRequest| B["handle_request (crates/zakuro-core/src/services/mod.rs:88)"]
    B -->|srv:, srv:pm| C["srv::handle (crates/zakuro-core/src/services/srv.rs:16)"]
    B -->|APT:U, APT:A, APT:S| D["apt::handle (crates/zakuro-core/src/services/apt.rs:143)"]
    B -->|gsp::Gpu| E["gsp::handle"]
    B -->|fs:USER| F["fs::handle"]
    B -->|nfc:u| G["nfc::handle (crates/zakuro-core/src/services/nfc.rs:24)"]
```
*Sources: [crates/zakuro-core/src/services/mod.rs:33-133](), [crates/zakuro-core/src/services/srv.rs:16-91](), [crates/zakuro-core/src/services/apt.rs:143-171](), [crates/zakuro-core/src/services/nfc.rs:24-72]()*

---

## State Persistence and Fallback Handling

State that outlives individual IPC requests is aggregated inside the `ServiceState` struct, maintaining independent subsystems such as `srv`, `apt`, `gsp`, `hid`, `fs`, `dsp`, and others [crates/zakuro-core/src/services/mod.rs:64-85](). 

If an incoming command does not match any implemented handler, `handle_request` splits behavior: network-oriented services (such as wireless communication or friend services) receive explicit offline error codes (`NOT_CONNECTED` or `UDS_WIRELESS_OFF`), while other unrecognized service commands default to `unimplemented`, logging warnings and returning a success header with zeroed payload words [crates/zakuro-core/src/services/mod.rs:126-201]().

```mermaid
graph TD
    A["CommandBuffer"] --> B{"Handled by module?"}
    B -->|Yes| C["Execute Service Handler"]
    B -->|No| D{"is_network_service?"}
    D -->|Yes| E["offline() -> Return Error Code"]
    D -->|No| F["unimplemented() -> Return Success & Zeroes"]
```
*Sources: [crates/zakuro-core/src/services/mod.rs:126-201]()*

---

## Child Pages & Detailed Subsystems

For granular technical details regarding individual service categories, refer to the child pages:

- **Graphics & Applet Services (GSP, APT, Y2R)** — See [Graphics & Applet Services (GSP, APT, Y2R)](#5.1) for details on `gsp.rs` shared memory and thread interrupts, `apt.rs` applet lifecycle management, and `y2r.rs` hardware colour conversion.
- **Audio Services (DSP)** — See [Audio Services (DSP)](#5.2) for details on `dsp.rs` pipes, voice mixing, AAC decoding (`dsp_aac.rs`), and host audio output integration.
- **Input Services (HID, IR, Camera, Mii, Keyboard)** — See [Input Services (HID, IR, Camera, Mii, Keyboard)](#5.3) for details on `hid.rs` pad/touch shared memory, infrared routines (`ir.rs`, `ir_rst.rs`), `cam.rs` host camera mapping, mii selector, and software keyboard applet (`keyboard.rs`).
- **Filesystem & Archive Services** — See [Filesystem & Archive Services](#5.4) for details on `fs.rs` archives, save data management, system archives, host archives, shared font generation (`shared_font.rs`), and configuration (`cfg.rs`).
- **Networking & Multiplayer Services** — See [Networking & Multiplayer Services](#5.5) for details on `uds.rs` local wireless, Download Play (`dlp.rs`), room server connections, friend module (`frd.rs`), SpotPass/Boss (`boss.rs`), CECD, and NFC (`nfc.rs`).

---

# Page: Graphics & Applet Services (GSP, APT, Y2R)

# Graphics & Applet Services (GSP, APT, Y2R)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-common/src/memory_map.rs](crates/zakuro-common/src/memory_map.rs)
- [crates/zakuro-core/src/memory/physical.rs](crates/zakuro-core/src/memory/physical.rs)
- [crates/zakuro-core/src/services/apt.rs](crates/zakuro-core/src/services/apt.rs)
- [crates/zakuro-core/src/services/gsp.rs](crates/zakuro-core/src/services/gsp.rs)
- [crates/zakuro-core/src/services/mod.rs](crates/zakuro-core/src/services/mod.rs)
- [crates/zakuro-core/src/services/nfc.rs](crates/zakuro-core/src/services/nfc.rs)
- [crates/zakuro-core/src/services/y2r.rs](crates/zakuro-core/src/services/y2r.rs)
- [crates/zakuro-fs/src/ncch.rs](crates/zakuro-fs/src/ncch.rs)

</details>



This page covers the technical implementation of core Nintendo 3DS system services related to graphics, display timing, applet orchestration, and color space conversion within Zakuro (`zakuro-core`). Specifically, it details `gsp::Gpu` for command queue processing and hardware register redirection, `APT` (`APT:U`, `APT:A`, `APT:S`) for the applet lifecycle and shared font allocation, and `y2r:u` for YUV-to-RGB hardware color conversion.

---

## 1. IPC Service Routing & State Management

All high-level service requests originate from userland via `svcSendSyncRequest`, entering the service dispatcher defined in `crates/zakuro-core/src/services/mod.rs`. The dispatcher extracts IPC command headers from the current thread's Thread Local Storage (TLS) and routes requests to specific service handlers (`gsp`, `apt`, `y2r`, etc.) based on the target session or port name.

Per-service state that persists across multiple requests is stored centrally in the `ServiceState` struct, which is serialized for save-state support.

Title Diagram: IPC Service Routing Architecture
```mermaid
graph TD
    A["svcSendSyncRequest"] --> B["crates/zakuro-core/src/services/mod.rs:handle_request"]
    B --> C["CommandBuffer::new(thread.tls)"]
    C --> D{target.name()}
    D -->|"gsp::Gpu"| E["crates/zakuro-core/src/services/gsp.rs:handle"]
    D -->|"APT:U / APT:A / APT:S"| F["crates/zakuro-core/src/services/apt.rs:handle"]
    D -->|"y2r:u"| G["crates/zakuro-core/src/services/y2r.rs:handle"]
    D -->|"Other ports"| H["misc::handle / specialized handlers"]
```
Sources: [crates/zakuro-core/src/services/mod.rs:33-133]()

---

## 2. GSP GPU Service (`gsp::Gpu`)

The GSP service (`crates/zakuro-core/src/services/gsp.rs`) acts as the intermediary between userland application code and the PICA200 GPU core. It manages hardware register manipulation, display buffer swaps, command rings, and interrupt synchronization.

### 2.1 Shared Memory & GX Command Rings

GSP allocates a 4 KiB shared memory block (`SHARED_MEMORY_SIZE`) mapped into the client process space [crates/zakuro-core/src/services/gsp.rs:10-14](). Within this shared memory region sits the GX command buffer ring (`COMMAND_BUFFER_BASE`), through which applications submit command lists without incurring syscall overhead for every entry [crates/zakuro-core/src/services/gsp.rs:12-14]().

Key command categories handled by `gsp::handle` include:
- **Hardware Register Access**: Direct manipulation via `WRITE_HW_REGS`, `WRITE_HW_REGS_WITH_MASK`, `WRITE_HW_REG_REPEAT`, and `READ_HW_REGS` [crates/zakuro-core/src/services/gsp.rs:73-76]().
- **Buffer Management**: `SET_BUFFER_SWAP` configures active scanbuffers and physical addresses for top and bottom screens [crates/zakuro-core/src/services/gsp.rs:77]().
- **DMA & Cache Operations**: `REQUEST_DMA`, `FLUSH_DATA_CACHE`, and `INVALIDATE_DATA_CACHE` [crates/zakuro-core/src/services/gsp.rs:78-81]().
- **Right Acquisition**: Multiclient synchronization via `TRY_ACQUIRE_RIGHT`, `ACQUIRE_RIGHT`, and `RELEASE_RIGHT` [crates/zakuro-core/src/services/gsp.rs:93-95]().

Title Diagram: GSP Command Processing Flow
```mermaid
graph TD
    A["Userland GX Command Ring"] -->|PUSH| B["crates/zakuro-core/src/services/gsp.rs:handle"]
    B --> C{Command ID}
    C -->|WRITE_HW_REG_REPEAT| D["System::gpu_write_register"]
    C -->|SET_BUFFER_SWAP| E["Virtual to Physical Translation"]
    C -->|ACQUIRE_RIGHT| F["GspState::has_right = true"]
    D --> G["PICA200 Registers / Rasterizer"]
```
Sources: [crates/zakuro-core/src/services/gsp.rs:1-165]()

---

## 3. Applet Manager (`APT:U`, `APT:A`, `APT:S`)

The APT service (`crates/zakuro-core/src/services/apt.rs`) governs application state, background notifications, parameter passing between applets, and system font initialization.

### 3.1 Shared Font Initialization

When an application queries or maps the system shared font, `shared_font()` inspects standard system paths (`sysdata/shared_font.bin`) or generates a fallback stand-in if no dump is present [crates/zakuro-core/src/services/apt.rs:59-99]().

```rust
// Font validation and allocation check
let data = match dump {
    Some(mut data) if data.len() > 0x84 && matches!(&data[0x80..0x84], b"CFNU" | b"CFNT") => {
        data[0..4].copy_from_slice(&FONT_STATUS_LOADED.to_le_bytes());
        data
    }
    ...
}
```

The font buffer is allocated in physical FCRAM (`MemoryRegion::Base`), mapped into the process virtual memory space as shared memory, and initialized with proper CFNT headers [crates/zakuro-core/src/services/apt.rs:101-140]().

### 3.2 Applet Locks and Parameters

`AptState` tracks synchronization locks (`Mutex`), notification events, and parameter payloads passed during applet startup (`SIGNAL_WAKEUP`, `SIGNAL_REQUEST`, `SIGNAL_RESPONSE`) [crates/zakuro-core/src/services/apt.rs:8-38](). `GetLockHandle` creates or retrieves the global `APT:lock` kernel mutex handle to serialize access to shared hardware resources across applet boundaries [crates/zakuro-core/src/services/apt.rs:146-166]().

Sources: [crates/zakuro-core/src/services/apt.rs:1-171]()

---

## 4. YUV-to-RGB Colour Conversion (`y2r:u`)

The Y2R service (`crates/zakuro-core/src/services/y2r.rs`) emulates the hardware block responsible for converting YUV video streams into RGB images used during movie playback and camera capture processing.

### 4.1 Conversion States & Buffers

`Y2rState` maintains configuration parameters including input format, output format, rotation angle, tiling (`tiled` boolean for 8x8 block-linear texture formatting), line width, and standard conversion matrices (ITU-R BT.601 and BT.709) [crates/zakuro-core/src/services/y2r.rs:30-47]().

Because conversions in Zakuro execute immediately upon request configuration, methods like `IsFinishedSendingYv` always report completion (`[1]`), bypassing asynchronous wait loops while correctly populating output buffers [crates/zakuro-core/src/services/y2r.rs:183-185]().

```rust
// Example IPC Command match for Y2R format configuration
0x0001 => {
    state(system).input_format = word(system, 1) & 0xFF;
    reply(system, &[]);
}
```

Sources: [crates/zakuro-core/src/services/y2r.rs:1-190]()

---

# Page: Audio Services (DSP)

# Audio Services (DSP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-core/src/kernel/object.rs](crates/zakuro-core/src/kernel/object.rs)
- [crates/zakuro-core/src/services/dsp.rs](crates/zakuro-core/src/services/dsp.rs)
- [crates/zakuro-core/src/services/dsp_aac.rs](crates/zakuro-core/src/services/dsp_aac.rs)
- [crates/zakuro-core/src/services/dsp_mixer.rs](crates/zakuro-core/src/services/dsp_mixer.rs)
- [crates/zakuro-core/src/services/dsp_voices.rs](crates/zakuro-core/src/services/dsp_voices.rs)
- [crates/zakuro/src/audio.rs](crates/zakuro/src/audio.rs)

</details>



## Purpose and Scope

This page documents the audio subsystems in Zakuro, which emulate the Nintendo 3DS Digital Signal Processor (DSP) and manage host audio playback. The scope covers IPC command dispatching (`crates/zakuro-core/src/services/dsp.rs` [crates/zakuro-core/src/services/dsp.rs:1-182]()), voice synthesis and filtering (`crates/zakuro-core/src/services/dsp_voices.rs` [crates/zakuro-core/src/services/dsp_voices.rs:1-205]()), audio mixing and auxiliary buses (`crates/zakuro-core/src/services/dsp_mixer.rs` [crates/zakuro-core/src/services/dsp_mixer.rs:1-178]()), binary-pipe hardware AAC decoding (`crates/zakuro-core/src/services/dsp_aac.rs` [crates/zakuro-core/src/services/dsp_aac.rs:1-159]()), and host audio output handling with WSOLA time-stretching (`crates/zakuro/src/audio.rs` [crates/zakuro/src/audio.rs:1-169]()).

---

## 1. DSP Service Architecture and IPC Pipes

The DSP HLE service manages communication between guest titles and the audio firmware. State is preserved in `DspState` (`crates/zakuro-core/src/services/dsp.rs` [crates/zakuro-core/src/services/dsp.rs:70-90]()), which maintains register values, semaphore masks, interrupt events, and a set of 8 communication pipes (`pipes: [Vec<u8>; PIPE_COUNT]`). 

Guest software initializes the firmware by writing control codes (e.g., `STATE_INITIALIZE`) to the audio pipe (`PIPE_AUDIO`, index `2`), prompting the service to return shared structure offsets via `write_struct_addresses` (`crates/zakuro-core/src/services/dsp.rs` [crates/zakuro-core/src/services/dsp.rs:104-129]()). IPC command dispatching is handled through `handle` (`crates/zakuro-core/src/services/dsp.rs` [crates/zakuro-core/src/services/dsp.rs:144-182]()), processing operations such as `RECV_DATA`, `GET_SEMAPHORE`, and `CONVERT_PROCESS_ADDRESS_FROM_DSP_DRAM`.

```mermaid
graph TD
    subcode["Natural Language Space / Code Entity Space"]
        GuestApp["Guest Application"] -->|IPC Command| ServiceHandler["handle() in dsp.rs"]
        ServiceHandler -->|Audio Pipe 2| AudioPipe["DspState::pipes[PIPE_AUDIO]"]
        ServiceHandler -->|Binary Pipe 3| BinaryPipe["DspState::pipes[PIPE_BINARY]"]
        AudioPipe -->|Init Struct Addresses| StructWriter["write_struct_addresses()"]
        BinaryPipe -->|AAC Requests| AacDecoder["zakuro_core::services::dsp_aac::answer()"]
    end
```
*Sources: `crates/zakuro-core/src/services/dsp.rs` [crates/zakuro-core/src/services/dsp.rs:38-182]*

---

## 2. Voice Processing, ADPCM, and Filters

The 3DS audio architecture supports up to 24 concurrent voices (`VOICES` in `crates/zakuro-core/src/services/dsp_voices.rs` [crates/zakuro-core/src/services/dsp_voices.rs:8]()). Each voice processes a fixed number of samples per audio frame (`FRAME_SAMPLES = 160` [crates/zakuro-core/src/services/dsp_voices.rs:9]()).

Voices read sample buffers from physical memory via the `SampleMemory` trait implemented for `Memory` (`crates/zakuro-core/src/services/dsp_voices.rs` [crates/zakuro-core/src/services/dsp_voices.rs:95-103]()). Supported formats include 8-bit PCM, 16-bit PCM, and ADPCM (`Format` [crates/zakuro-core/src/services/dsp_voices.rs:105-110]()), with interpolation modes spanning polyphase, linear, and none (`Interpolation` [crates/zakuro-core/src/services/dsp_voices.rs:113-118]()).

Post-decoding samples pass through filter chains (`Filters` [crates/zakuro-core/src/services/dsp_voices.rs:177-180]()), which incorporate a first-order recursive filter (`SimpleFilter` [crates/zakuro-core/src/services/dsp_voices.rs:136-142]()) and a second-order IIR biquad filter (`BiquadFilter` [crates/zakuro-core/src/services/dsp_voices.rs:150-157]()):

```rust
value = ((f.b0 * value + f.a1 * f.y1[channel]) >> 15).clamp(-32768, 32767);
```
([crates/zakuro-core/src/services/dsp_voices.rs:188-188]())

*Sources: `crates/zakuro-core/src/services/dsp_voices.rs` [crates/zakuro-core/src/services/dsp_voices.rs:1-205]*

---

## 3. Audio Mixing and Auxiliary Buses

The final mixer stage coordinates voice outputs and auxiliary return loops (`Mixer` in `crates/zakuro-core/src/services/dsp_mixer.rs` [crates/zakuro-core/src/services/dsp_mixer.rs:48-58]()). 

During each tick (`Mixer::tick` [crates/zakuro-core/src/services/dsp_mixer.rs:69-96]()), intermediate mixes (`QuadFrame` [crates/zakuro-core/src/services/dsp_voices.rs:23-23]()) are processed. If auxiliary buses are enabled (`self.aux`), the intermediate mix data is exposed to guest memory for custom effects processing (`read_mix` / `write_mix` [crates/zakuro-core/src/services/dsp_mixer.rs:77-85]()). Master and auxiliary return volumes are parsed from configuration flags (`parse_config` [crates/zakuro-core/src/services/dsp_mixer.rs:98-130]()), after which downmixing aggregates the channels into final stereo or mono output frames (`Frame` [crates/zakuro-core/src/services/dsp_voices.rs:20-20]()).

*Sources: `crates/zakuro-core/src/services/dsp_mixer.rs` [crates/zakuro-core/src/services/dsp_mixer.rs:1-178]*

---

## 4. Hardware AAC Decoding

Titles such as Pokémon X and Y route AAC audio decoding requests through the binary pipe (`PIPE_BINARY`, index `3`) to the hardware AAC emulation layer (`crates/zakuro-core/src/services/dsp_aac.rs` [crates/zakuro-core/src/services/dsp_aac.rs:1-4]()).

Requests are intercepted by `answer` (`crates/zakuro-core/src/services/dsp_aac.rs` [crates/zakuro-core/src/services/dsp_aac.rs:40-64]()), which parses ADTS packet headers, extracts stream metadata (sample rate index and channel layout), and dispatches packets to a Symphonia-backed AAC decoder (`decoder_for` [crates/zakuro-core/src/services/dsp_aac.rs:143-159]()). Decoded PCM plane data is written back to guest physical memory addresses (`decode` [crates/zakuro-core/src/services/dsp_aac.rs:66-140]()).

```mermaid
graph TD
    subcode["Natural Language Space / Code Entity Space"]
        GuestAAC["Guest AAC Request"] -->|Binary Pipe 3| AnswerFn["zakuro_core::services::dsp_aac::answer()"]
        AnswerFn -->|Command Dispatch| DecodeFn["zakuro_core::services::dsp_aac::decode()"]
        DecodeFn -->|ADTS Header Parser| DecoderFor["zakuro_core::services::dsp_aac::decoder_for()"]
        DecoderFor -->|Symphonia Backend| SymphoniaDecoder["symphonia_codec_aac::AacDecoder"]
        SymphoniaDecoder -->|Decoded PCM Planes| GuestMemory["Memory::write_from_service()"]
    end
```
*Sources: `crates/zakuro-core/src/services/dsp_aac.rs` [crates/zakuro-core/src/services/dsp_aac.rs:1-160]*

---

## 5. Host Audio Output and WSOLA Time-Stretching

Host audio rendering is managed via `cpal` in the frontend (`crates/zakuro/src/audio.rs` [crates/zakuro/src/audio.rs:1-84]()). Console audio buffers are collected into a sample `Queue` [crates/zakuro-core/src/services/dsp.rs:86-88]() and consumed by the host audio device.

To prevent buffer underruns and manage drift when emulation pacing fluctuates, the audio subsystem implements Waveform Similarity Overlap-Add (WSOLA) time-stretching (`Stretch` [crates/zakuro-core/src/services/dsp.rs:99-111]()). The queue maintains strict threshold targets (`TARGET = 4096` [crates/zakuro/src/audio.rs:11-11](), `STRETCH_BELOW = TARGET / 2` [crates/zakuro/src/audio.rs:16-16]()), adjusting playback fraction dynamically with a small drift tolerance (`DRIFT = 0.005` [crates/zakuro/src/audio.rs:19-19]()) to prevent audible artifacts.

*Sources: `crates/zakuro/src/audio.rs` [crates/zakuro/src/audio.rs:1-169]*

---

# Page: Input Services (HID, IR, Camera, Mii, Keyboard)

# Input Services (HID, Immersive IR, Camera, Mii, Keyboard)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-core/src/camera.rs](crates/zakuro-core/src/camera.rs)
- [crates/zakuro-core/src/replay.rs](crates/zakuro-core/src/replay.rs)
- [crates/zakuro-core/src/services/cam.rs](crates/zakuro-core/src/services/cam.rs)
- [crates/zakuro-core/src/services/hid.rs](crates/zakuro-core/src/services/hid.rs)
- [crates/zakuro-core/src/services/ir.rs](crates/zakuro-core/src/services/ir.rs)
- [crates/zakuro-core/src/services/ir_rst.rs](crates/zakuro-core/src/services/ir_rst.rs)
- [crates/zakuro-core/src/services/keyboard.rs](crates/zakuro-core/src/services/keyboard.rs)
- [crates/zakuro-core/src/services/mii_selector.rs](crates/zakuro-core/src/services/mii_selector.rs)
- [crates/zakuro/src/camera.rs](crates/zakuro/src/camera.rs)
- [crates/zakuro/src/gamepad.rs](crates/zakuro/src/gamepad.rs)
- [crates/zakuro/src/input.rs](crates/zakuro/src/input.rs)

</details>



This page details the implementation of 3DS input, sensor, camera, and applet services within Zakuro's HLE architecture (`zakuro-core/src/services/` and frontend integration in `crates/zakuro/src/`). These subsystems mediate communication between host input devices (keyboards, gamepads, webcams) and guest titles via shared memory blocks, IPC command handlers, kernel synchronization events, and system applets.

---

## 1. HID Service & Frontend Input Mapping

The Human Interface Device service (`hid:USER`) exposes button states, the Circle Pad, C-Stick, touch screen, and motion/gyroscope sensors to guest applications through a shared memory block of size `0x2B0` [crates/zakuro-core/src/services/hid.rs:9](). 

### Shared Memory Layout & Ring Buffers
The HID shared memory region is allocated via `ensure_resources()` [crates/zakuro-core/src/services/hid.rs:156-181]() when a guest calls `GetIPCHandles` [crates/zakuro-core/src/services/hid.rs:110-123](). It contains four distinct ring buffer sections:
* `PAD_BASE` (`0x00`): Pad state updates [crates/zakuro-core/src/services/hid.rs:12]().
* `TOUCH_BASE` (`0xA8`): Touch screen coordinate entries [crates/zakuro-core/src/services/hid.rs:13]().
* `ACCELEROMETER_BASE` (`0x108`): Accelerometer samples (`ACCELEROMETER_SAMPLES = 8`) [crates/zakuro-core/src/services/hid.rs:14,20]().
* `GYROSCOPE_BASE` (`0x158`): Gyroscope samples (`GYROSCOPE_SAMPLES = 32`) [crates/zakuro-core/src/services/hid.rs:15,21]().

State flags are encapsulated in `PadState` [crates/zakuro-core/src/services/hid.rs:30-61](), mirroring hardware register bits for buttons (`A`, `B`, `SELECT`, `START`, `X`, `Y`, `L`, `R`, etc.) as well as Circle Pad directional thresholds (`CIRCLE_RIGHT`, `CIRCLE_LEFT`, `CIRCLE_UP`, `CIRCLE_DOWN`) [crates/zakuro-core/src/services/hid.rs:34-60](). Host polling feeds an `InputState` structure containing button bitfields, floating-point axes for the Circle Pad and C-Stick, touch coordinates, and console tilt vectors [crates/zakuro-core/src/services/hid.rs:63-79]().

```mermaid
graph TD
    subgraph Host_Space ["Host Space"]
        A["winit::Keyboard"] -->|InputState| B["zakuro::gamepad::Gamepads"]
        C["gilrs::Gilrs"] -->|InputState| B
        B -->|InputState| D["zakuro_core::services::hid::HidState"]
    end

    subgraph Guest_Memory ["Guest Memory (Shared Memory 0x2B0)"]
        D -->|Pad Ring| E["PAD_BASE (0x00)"]
        D -->|Touch Ring| F["TOUCH_BASE (0xA8)"]
        D -->|Accel Ring| G["ACCELEROMETER_BASE (0x108)"]
        D -->|Gyro Ring| H["GYROSCOPE_BASE (0x158)"]
    end

    subgraph Service_Dispatcher ["Service Dispatcher"]
        I["zakuro_core::services::hid::handle"] -->|GetIPCHandles| E
        I -->|EnableAccelerometer| G
    end
```
*Sources: `crates/zakuro-core/src/services/hid.rs:9-181](), `crates/zakuro/src/gamepad.rs:12-89](), `crates/zakuro/src/input.rs:9-105`()*

### Frontend Gamepad & Keyboard Integration
The frontend translates raw host hardware events into the core's `InputState`:
* **Keyboard (`Keyboard`)**: Accumulates key states via `winit` physical keys [crates/zakuro-src/input.rs:9-20](). Opposite directional keys cancel out to simulate analog sticks [crates/zakuro-src/input.rs:90-94]().
* **Gamepads (`Gamepads`)**: Utilizes the `gilrs` crate to poll physical gamepads [crates/zakuro-src/gamepad.rs:12-46](). Left sticks map to the Circle Pad, right sticks to the C-Stick, and buttons are remapped via user configuration [crates/zakuro-src/gamepad.rs:54-86]().
* **Input Recorder / Replay (`Recorder` / `Replay`)**: Records frame-by-frame input changes into text logs containing clocks, button bits, stick axes, touch locations, and tilt arrays [crates/zakuro-core/src/replay.rs:12-113]().

---

## 2. Infrared Link Services (`ir.rs`, `ir_rst.rs`)

Infrared and Circle Pad Pro services emulate the hardware communication channels used by peripherals on original 3DS and New 3DS systems.

### `ir:USER` & Circle Pad Pro Emulation
The `ir:USER` service implements packet transmission over a shared memory buffer [crates/zakuro-core/src/services/ir.rs:1-68](). When a title requires a connection (`RequireConnection`) for a `CIRCLE_PAD_PRO` device, the service marks the connection active (`connected = true`) [crates/zakuro-core/src/services/ir.rs:32,121-133](). Subsequent read requests return inputs mapped from the C-stick, `ZL`, and `ZR` buttons, formatted into responses simulating hardware packets (`READ_INPUT`, `INPUT`) [crates/zakuro-core/src/services/ir.rs:41-45]().

### `ir:rst` (New 3DS Controls)
The `ir:rst` service manages the New 3DS hardware extension block, reporting `ZL`, `ZR`, and C-stick updates in a layout structurally identical to the HID pad section [crates/zakuro-core/src/services/ir_rst.rs:1-34]().
* **Initialization (`0x0002`)**: Configures update intervals based on milliseconds translated to CPU cycles (`CPU_CLOCK_HZ`) [crates/zakuro-core/src/services/ir_rst.rs:52-62]().
* **Periodic Tick (`tick`)**: Evaluates elapsed cycles, extracts current button and C-stick states, and writes an entry into the shared memory ring buffer before signaling the update event object [crates/zakuro-core/src/services/ir_rst.rs:111-151]().

```mermaid
graph TD
    subgraph Code_Entities ["Code Entity Space"]
        TS["System::run_frame"] -->|Calls| TICK["zakuro_core::services::ir_rst::tick"]
        TICK -->|Reads| IS["zakuro_core::services::hid::InputState"]
        TICK -->|Writes Entry| SMB["SharedMemory (IRRST)"]
        TICK -->|Signals| EV["ObjectId (IRRST:Update Event)"]
        
        SVC["zakuro_core::services::ir_rst::handle"] -->|Command 0x0001 (GetHandles)| SMB
        SVC -->|Command 0x0002 (Initialize)| TICK
    end
```
*Sources: `crates/zakuro-core/src/services/ir.rs:54-133](), `crates/zakuro-core/src/services/ir_rst.rs:20-151`()*

---

## 3. Camera Subsystem & Host Integration (`cam.rs`, `camera.rs`)

The `cam:u` service manages stereoscopic camera capture pipelines, format conversions, effects, and vertical sync timing events [crates/zakuro-core/src/services/cam.rs:1-86]().

### Capture Pipeline & Contexts
Each of the two camera ports (`PORTS = 2`) tracks capture states, destination buffers, frame trimming parameters, and interrupt event handles (`RECEIVED`, `VSYNC`, `BUFFER_ERROR`) [crates/zakuro-core/src/services/cam.rs:16,59-80]().
* **Start/Stop Capture (`0x0001`, `0x0002`)**: Computes frame intervals via `frame_ticks()` derived from the camera's configured frame rate [crates/zakuro-core/src/services/cam.rs:104-114,135-166]().
* **Host Camera Streaming (`Webcam`)**: Spawns a dedicated thread using the `nokhwa` crate to stream frames from the host webcam [crates/zakuro-src/camera.rs:28-62](). Supported capture formats (`YUYV`, `NV12`, `MJPEG`, `RAWRGB`, `RAWBGR`, `GRAY`) are decoded into RGB buffers [crates/zakuro-src/camera.rs:71-161]().
* **Still Images (`Still`)**: Supplies static image files (such as QR codes) as unchanging picture sources [crates/zakuro-core/src/camera.rs:34-43]().
* **Scaling & Fitting (`Picture::scaled`)**: Rescales source frames using bilinear filtering to match guest-requested target resolutions, applying either `Fit::Whole` (with white borders) or `Fit::Fill` (cropping) [crates/zakuro-core/src/camera.rs:45-92]().

---

## 4. Applet Services: Software Keyboard & Mii Selector

System applets allow games to delegate high-level UI interactions (like text entry or Mii selection) to OS-level handlers.

### Software Keyboard Applet (`keyboard.rs`)
When a title starts the software keyboard applet (`APPLET_ID = 0x401`), it supplies configuration bytes specifying maximum length, input validation constraints (`Valid`), initial text, and button labels [crates/zakuro-core/src/services/keyboard.rs:1-78]().
* **Parsing & Pending State (`start`)**: Parses UTF-16 strings for hint text, initial content, and button captions, storing a `Pending` request in `system.services.apt.keyboard` [crates/zakuro-core/src/services/keyboard.rs:91-140]().
* **Frontend Interaction & Answer (`answer`)**: The frontend renders the software keyboard UI. Upon completion, `answer()` writes the resulting UTF-16 string back to the shared memory block, updates result status flags in the configuration buffer, and signals `apt` with `SIGNAL_WAKEUP_BY_EXIT` to resume the application [crates/zakuro-core/src/services/keyboard.rs:149-175]().

### Mii Selector Applet (`mii_selector.rs`)
The Mii selector applet (`APPLET_IDS = [0x202, 0x402]`) provides guest titles with user profile data [crates/zakuro-core/src/services/mii_selector.rs:1-10](). Since Zakuro bypasses full system applet menus, it immediately yields the console's built-in default Mii (`console_mii`) [crates/zakuro-core/src/services/mii_selector.rs:24-37]().
* **Mii Data Generation (`console_mii`)**: Constructs a `STORE_DATA_SIZE` (`0x60`) byte structure containing version info, console hash binding (`CONSOLE_HASH`), MAC address, facial features packed bitfields, and the name `"Zakuro"` [crates/zakuro-core/src/services/mii_selector.rs:37-85]().
* **Checksum Verification**: Computes a CRC-16/XMODEM checksum over the Mii data structure, ensuring valid validation checks when games load profile avatars [crates/zakuro-core/src/services/mii_selector.rs:82,99-106]().

```mermaid
graph TD
    subgraph Applet_Space ["Applet & Service Space"]
        KB["zakuro_core::services::keyboard::start"] -->|Parses Config| P["Pending Request"]
        P -->|Frontend UI| ANS["zakuro_core::services::keyboard::answer"]
        ANS -->|Writes UTF-16 Text| SMB["Shared Memory Block"]
        ANS -->|Signals APT Wakeup| APT["zakuro_core::services::apt"]

        MS["zakuro_core::services::mii_selector::result"] -->|Builds Data| CM["console_mii"]
        CM -->|Packs Bitfields| PK["pack / crc16"]
        PK -->|Returns Byte Vector| G["Guest Application"]
    end
```
*Sources: `crates/zakuro-core/src/services/keyboard.rs:91-175](), `crates/zakuro-core/src/services/mii_selector.rs:24-106`()*

---

# Page: Filesystem & Archive Services

# Filesystem & Archive Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-core/src/services/err.rs](crates/zakuro-core/src/services/err.rs)
- [crates/zakuro-core/src/services/frd.rs](crates/zakuro-core/src/services/frd.rs)
- [crates/zakuro-core/src/services/fs.rs](crates/zakuro-core/src/services/fs.rs)
- [crates/zakuro-core/src/services/glyphs.rs](crates/zakuro-core/src/services/glyphs.rs)
- [crates/zakuro-core/src/services/host_archive.rs](crates/zakuro-core/src/services/host_archive.rs)
- [crates/zakuro-core/src/services/jis0208.txt](crates/zakuro-core/src/services/jis0208.txt)
- [crates/zakuro-core/src/services/misc.rs](crates/zakuro-core/src/services/misc.rs)
- [crates/zakuro-core/src/services/shared_font.rs](crates/zakuro-core/src/services/shared_font.rs)
- [crates/zakuro-core/src/services/system_archives.rs](crates/zakuro-core/src/services/system_archives.rs)

</details>



This page documents the implementation of Zakuro's filesystem (`fs:USER`), archive management, host-backed storage (`host_archive.rs`), system-level archives (`system_archives.rs`), shared fonts and glyphs (`shared_font.rs`, `glyphs.rs`), and companion utility/error services (`misc.rs`, `err.rs`, `frd.rs`).

---

## 1. Filesystem Service (`fs:USER` & `fs.rs`)

The `fs:USER` service processes client sessions to manage access to ROM files, system archives, and writable storage. Archive identifiers define the storage scope targeted by a title:

```rust
pub const ARCHIVE_SELF_NCCH: u32 = 0x0000_0003;
pub const ARCHIVE_SAVEDATA: u32 = 0x0000_0004;
pub const ARCHIVE_EXTDATA: u32 = 0x0000_0006;
pub const ARCHIVE_SHARED_EXTDATA: u32 = 0x0000_0007;
pub const ARCHIVE_SYSTEM_SAVEDATA: u32 = 0x0000_0008;
pub const ARCHIVE_SDMC: u32 = 0x0000_0009;
pub const ARCHIVE_NCCH: u32 = 0x2345_678A;
```
*Cited from: [crates/zakuro-core/src/services/fs.rs:16-25]()*

### Path Decoding and Backing Storage

`NcchArchivePath` decodes binary paths specifying program IDs and media types (`MEDIA_NAND`, `MEDIA_SDMC`, `MEDIA_GAMECARD`) [crates/zakuro-core/src/services/fs.rs:44-64](). Shared system files such as Mii data or the shared font are mapped via specific high/low program ID pairs [crates/zakuro-core/src/services/fs.rs:32-41]().

Open files are tracked using `FileBacking`, which abstracts four distinct underlying data sources:
```rust
pub enum FileBacking {
    RomImage { image: std::sync::Arc<zakuro_fs::RomImage>, offset: u64, size: u64 },
    Host(PathBuf),
    Memory(Vec<u8>),
    Layered(std::sync::Arc<zakuro_fs::layered::Layered>, std::sync::Arc<zakuro_fs::RomImage>),
}
```
*Cited from: [crates/zakuro-core/src/services/fs.rs:103-113]()*

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["OpenRomFSFile"] --> B["OpenSaveDataFile"]
        B --> C["OpenSharedFontData"]
    end

    subgraph "CodeEntitySpace"
        D["FileBacking::RomImage"] --> E["zakuro_fs::RomImage"]
        F["FileBacking::Host"] --> G["HostArchive::open_file"]
        H["FileBacking::Memory"] --> I["shared_font::build"]
    end

    A --> D
    B --> F
    C --> H

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Bridging filesystem request types (`NaturalLanguageSpace`) to `FileBacking` enum variants and handler modules (`CodeEntitySpace`).*
> Sources: [crates/zakuro-core/src/services/fs.rs:103-124](), [crates/zakuro-core/src/services/host_archive.rs:139-155]()

---

## 2. Host Archives & Writable Data (`host_archive.rs`)

`HostArchive` maps 3DS virtual filesystem archives directly to directories on the host operating system. Writable storage categories include standard save data, extra data (`extdata`), system save data in NAND, and the virtual SD card (`sdmc`) [crates/zakuro-core/src/services/host_archive.rs:58-76]().

### Archive Formatting and Path Resolution

Archives must be formatted before use. `FormatInfo` tracks metadata parameters (total size, directory counts, file counts, and duplicate data flags) stored in a `.format` file alongside the root directory [crates/zakuro-core/src/services/host_archive.rs:9-36]().

The `resolve()` function ensures security by validating paths and rejecting traversal attempts (`..`):
```rust
pub fn resolve(&self, path: &str) -> Result<PathBuf, ResultCode> {
    let mut host = self.root.clone();
    for part in path.split(['/', '\\']) {
        match part {
            "" | "." => {}
            ".." => return Err(errors::FS_INVALID_PATH),
            name => host.push(name),
        }
    }
    Ok(host)
}
```
*Cited from: [crates/zakuro-core/src/services/host_archive.rs:120-131]()*

> Sources: [crates/zakuro-core/src/services/host_archive.rs:1-131]()

---

## 3. System Archives & Shared Resources (`system_archives.rs`, `shared_font.rs`, `glyphs.rs`)

Zakuro provides generated stand-ins for console system archives when physical dumps are unavailable:
* **Region Manifest:** `system_archives::region_manifest()` generates country and division tables partitioned by region codes (`CN`, `EU`, `JP`, `KR`, `TW`, `US`) wrapped in uncompressed LZ11 RomFS containers [crates/zakuro-core/src/services/system_archives.rs:25-49]().
* **Bad Word List:** `system_archives::bad_word_list()` constructs a profanity filter RomFS archive containing language-specific word files [crates/zakuro-core/src/services/system_archives.rs:55-71]().
* **Mii Data:** `system_archives::mii_data()` attempts to load dumped Mii resource files (`CFL_Res.dat`) from working directories; if absent, it falls back to an empty placeholder buffer [crates/zakuro-core/src/services/system_archives.rs:82-94]().

### Shared Font Generation

`shared_font::build()` constructs a BCFNT-compatible font block (`CFNU` header) containing character metric tables (`FINF`), texture glyph sheets (`TGLP`), character width tables (`CWDH`), and character mapping sections (`CMAP`) [crates/zakuro-core/src/services/shared_font.rs:68-160](). If a host Japanese font is unavailable, it falls back to `bitmap_face()` using built-in raster patterns [crates/zakuro-core/src/services/shared_font.rs:69-72](). `glyphs.rs` provides 8x8 bitmap definitions for printable ASCII characters (`0x20` through `0x7E`) [crates/zakuro-core/src/services/glyphs.rs:4-100]().

> Sources: [crates/zakuro-core/src/services/system_archives.rs:1-94](), [crates/zakuro-core/src/services/shared_font.rs:1-160](), [crates/zakuro-core/src/services/glyphs.rs:1-100]()

---

## 4. Miscellaneous System Services (`misc.rs`, `err.rs`, `frd.rs`)

Smaller auxiliary system services handle hardware state queries, DLC metadata, fatal error reporting, and offline friend list stubs.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["PowerAndShellState"] --> B["SSLRandomData"]
        C["InstalledDLCInfo"] --> D["FatalErrorReporter"]
        E["FriendListOffline"] --> F["FilesystemUser"]
    end

    subgraph "CodeEntitySpace"
        G["misc::handle ptmu/s/sysm/play"] --> H["misc::handle ssl:C"]
        I["misc::handle am:app"] --> J["err::handle err:f"]
        K["frd::handle frd:u"] --> L["fs::handle fs:USER"]
    end

    A --> G
    B --> H
    C --> I
    D --> J
    E --> K
    F --> L

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Bridging miscellaneous service domains (`NaturalLanguageSpace`) to service handler dispatch routines (`CodeEntitySpace`).*
> Sources: [crates/zakuro-core/src/services/misc.rs:9-148](), [crates/zakuro-core/src/services/err.rs:21-87](), [crates/zakuro-core/src/services/frd.rs:15-71]()

### Service Details

* **Power & Shell (`ptm:u`, `ptm:s`, `ptm:sysm`, `ptm:play`):** Answers battery level queries (reporting full charge = `5`), adapter connection status, and zero step-history records [crates/zakuro-core/src/services/misc.rs:18-49]().
* **SSL (`ssl:C`):** Provides initialization stubs and generates pseudo-random data streams (`GenerateRandomData`) using CPU cycle counters [crates/zakuro-core/src/services/misc.rs:52-73]().
* **Application Management (`am:app`):** Inspects installed DLC content info counts (`GetDLCContentInfoCount`) and retrieves content headers (`FindDLCContentInfos`, `ListDLCContentInfos`) from system state vectors [crates/zakuro-core/src/services/misc.rs:89-148]().
* **Fatal Error Reporter (`err:f` / `err.rs`):** Processes fatal error reports (`throw`), decoding error categories (generic, corrupted, CPU exception, result failure) and logging register states for debugging [crates/zakuro-core/src/services/err.rs:21-79]().
* **Friend List Service (`frd:u` / `frd.rs`):** Stubs friend queries for offline execution, reporting zero friends, offline status, and default profile identifiers [crates/zakuro-core/src/services/frd.rs:15-71]().

> Sources: [crates/zakuro-core/src/services/misc.rs:1-287](), [crates/zakuro-core/src/services/err.rs:1-87](), [crates/zakuro-core/src/services/frd.rs:1-71]()

---

# Page: Networking & Multiplayer Services

# Networking & Multiplayer Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-core/Cargo.toml](crates/zakuro-core/Cargo.toml)
- [crates/zakuro-core/src/download_play.rs](crates/zakuro-core/src/download_play.rs)
- [crates/zakuro-core/src/room.rs](crates/zakuro-core/src/room.rs)
- [crates/zakuro-core/src/services/boss.rs](crates/zakuro-core/src/services/boss.rs)
- [crates/zakuro-core/src/services/cecd.rs](crates/zakuro-core/src/services/cecd.rs)
- [crates/zakuro-core/src/services/cfg.rs](crates/zakuro-core/src/services/cfg.rs)
- [crates/zakuro-core/src/services/dlp.rs](crates/zakuro-core/src/services/dlp.rs)
- [crates/zakuro-core/src/services/uds.rs](crates/zakuro-core/src/services/uds.rs)
- [crates/zakuro-fs/src/dlp.rs](crates/zakuro-fs/src/dlp.rs)

</details>



The networking and multiplayer subsystem in Zakuro implements High-Level Emulation (HLE) for Nintendo 3DS network-facing services, local wireless communications (UDS/NWM), Download Play (DLP), SpotPass (BOSS), StreetPass (CECD), and room-based cross-host multiplayer routing. Because a host computer cannot rely on raw 802.11 wireless frame injection or physical local hardware matching the 3DS Wi-Fi chipsets, Zakuro encapsulates local wireless frames into TCP streams managed by a centralized or peer-hosted room server (`zakuro-core/src/room.rs`).

---

## 5.5.1 Room Architecture & Connection Server

The room server enables multiple emulator instances running on different host machines to discover each other and exchange local wireless packets as if they were adjacent physical consoles. The server operates as a non-blocking `TcpListener` that spawns a worker thread per connected member [crates/zakuro-core/src/room.rs:110-138]().

Members connect using a handshake message containing the protocol version, a player nickname, an optional password, and game identifiers [crates/zakuro-core/src/room.rs:40-40](). Messages are serialized using `postcard` with a 4-byte little-endian length prefix [crates/zakuro-core/src/room.rs:54-60]().

```mermaid
graph TD
    subgraph "Host A (zakuro)"
      A1["System::run_frame"] --> A2["services::uds"]
    end
    subgraph "Host B (zakuro)"
      B1["System::run_frame"] --> B2["services::uds"]
    end
    subgraph "Room Server"
      R1["TcpListener::bind"] --> R2["Seats::announce"]
      R2 --> R3["TcpStream"]
    end
    A2 -- "ToRoom::Packet" --> R3
    R3 -- "FromRoom::Packet" --> B2
```
*Diagram: Room Server Packet Routing Topology*

Sources: `crates/zakuro-core/src/room.rs:1-183`

---

## 5.5.2 Local Wireless Subsystem (UDS)

The `nwm::UDS` service handles local wireless network creation, scanning, connection status reporting, and data transmission over sockets [crates/zakuro-core/src/services/uds.rs:1-5](). 

Rather than processing physical radio frequency frames, the UDS service translates guest network operations into `Wireless` enum payloads routed through the active room connection [crates/zakuro-core/src/services/uds.rs:65-102](). 

### Key State Machines and Structures
- **`Status`**: Tracks connection states (`NOT_CONNECTED`, `HOST`, `CLIENT`, `SPECTATOR`) and active node bitmasks [crates/zakuro-core/src/services/uds.rs:20-28, 132-142]().
- **`Bind`**: Manages socket-like ports where titles wait for incoming packets from specific network nodes or broadcast identifiers [crates/zakuro-core/src/services/uds.rs:176-185]().
- **Beacons**: Hosts periodically broadcast network descriptors containing encrypted tag data and Nintendo OUI headers (`0x00, 0x1F, 0x32`) [crates/zakuro-core/src/services/uds.rs:37-51, 186-192]().

Sources: `crates/zakuro-core/src/services/uds.rs:1-193`

---

## 5.5.3 Download Play Host & Guest (DLP)

Download Play allows a host console running a game card to distribute a temporary child application (`.cia`) to guest consoles over local wireless [crates/zakuro-fs/src/dlp.rs:1-8](). Zakuro implements both the host-side service (`dlp:SRVR`) and the guest-side state machine (`download_play.rs`) [crates/zakuro-core/src/services/dlp.rs:1-8, crates/zakuro-core/src/download_play.rs:1-5]().

### Child Extraction and Distribution Pipeline
1. **Partition Parsing**: The file subsystem inspects partition 2 of the game card image (`Ncsd`) to locate the child CIA inside the RomFS [crates/zakuro-fs/src/dlp.rs:8-31]().
2. **SMDH & Metadata Extraction**: The loader extracts application titles, icons, and sizing information from the SMDH header [crates/zakuro-fs/src/dlp.rs:34-52]().
3. **Chunk Streaming**: The host splits the decrypted child binary into chunks of `PIECE` size (32 KB) and streams them to guests across multiple ticks (`PIECES_A_TICK`) [crates/zakuro-core/src/services/dlp.rs:100-104]().
4. **Network Reboot**: Once download completes, the host transmits a wireless reboot passphrase allowing the guest child application to launch directly into multiplayer mode [crates/zakuro-core/src/download_play.rs:1-4]().

```mermaid
graph TD
    subgraph "zakuro-fs"
      F1["Ncsd::parse"] --> F2["child_cia"]
      F2 --> F3["cia_icon"]
    end
    subgraph "services::dlp"
      D1["initialize"] --> D2["StartAccepting"]
      D2 --> D3["StartDistribution"]
    end
    subgraph "download_play"
      G1["Guest::join"] --> G2["Phase::Receiving"]
      G2 --> G3["Phase::Begun"]
    end
    F2 -- "Decrypted CIA" --> D1
    D3 -- "Wireless::DlpPiece" --> G2
```
*Diagram: Download Play Distribution Architecture*

Sources: `crates/zakuro-fs/src/dlp.rs:1-53`, `crates/zakuro-core/src/services/dlp.rs:1-184`, `crates/zakuro-core/src/download_play.rs:1-179`

---

## 5.5.4 SpotPass & StreetPass Daemons (BOSS & CECD)

Zakuro mocks background data synchronization and encounter daemons so that titles querying SpotPass or StreetPass receive valid responses rather than failing on network initialization.

### SpotPass (`boss:U` and `boss:P`)
The SpotPass service maintains task queues and storage properties [crates/zakuro-core/src/services/boss.rs:1-6](). Because Zakuro has no live backend servers, all remote downloads return `NS_DATA_NOT_FOUND` (`0xC8A0_F843`), and registered background tasks persist locally without executing network I/O [crates/zakuro-core/src/services/boss.rs:13-33](). Task completion and error events are signaled through kernel event objects (`KObject::Event`) [crates/zakuro-core/src/services/boss.rs:110-128]().

### StreetPass (`cecd:u`)
The CECD daemon reports working and idle states (`WORKING` = `0`, `IDLE` = `1`) [crates/zakuro-core/src/services/cecd.rs:9-11](). It provides persistent handles for info events (`cecd:u:InfoEvent`) and state change events (`cecd:u:ChangeStateEvent`), allowing titles to complete their initialization routines without external console encounters [crates/zakuro-core/src/services/cecd.rs:57-71]().

Sources: `crates/zakuro-core/src/services/boss.rs:1-139`, `crates/zakuro-core/src/services/cecd.rs:1-72`

---

## 5.5.5 Configuration & Console Identity Parameters

Network services and multiplayer handshakes depend on system configuration parameters exposed by `cfg:u` [crates/zakuro-core/src/services/cfg.rs:1-5](). 

- **Console Identity**: Each instance exposes a 64-bit console ID (`CONSOLE_HASH`) retrieved via configuration block `0x00090000`, used by local wireless to distinguish peers [crates/zakuro-core/src/services/cfg.rs:30-31, 85-91]().
- **Region & Language**: Region codes (`REGION_JAPAN`, `REGION_USA`, `REGION_EUROPE`) and system languages are derived from product codes via `region_for_product_code` or configuration blocks (`0x000A0002`), influencing asset loading paths in RomFS [crates/zakuro-core/src/services/cfg.rs:6-28, 108-113]().

Sources: `crates/zakuro-core/src/services/cfg.rs:1-170`

---

# Page: Filesystem & ROM Formats (zakuro-fs)

# Filesystem & ROM Formats (zakuro-fs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-fs/Cargo.toml](crates/zakuro-fs/Cargo.toml)
- [crates/zakuro-fs/src/cia.rs](crates/zakuro-fs/src/cia.rs)
- [crates/zakuro-fs/src/lib.rs](crates/zakuro-fs/src/lib.rs)
- [crates/zakuro/src/library.rs](crates/zakuro/src/library.rs)

</details>



## Purpose and Scope

The `zakuro-fs` crate provides memory-mapped ROM container parsing, archive extraction, compression handling, and a virtual layered filesystem for Nintendo 3DS titles. It handles the structural decoding of physical cartridge dumps, eShop installable archives, executable file systems, and read-only ROM file systems without eagerly reading entire multi-gigabyte images into memory, relying instead on `memmap2::Mmap` via `RomImage` [crates/zakuro-fs/src/lib.rs:85-105]().

This page provides a high-level overview of container formats and filesystem layering. For deep implementation details, see the child pages:
- [Container Formats: NCCH, NCSD, CIA, ExeFS, RomFS](#6.1)
- [Layered FS, Patching & Mods](#6.2)

Sources: [crates/zakuro-fs/src/lib.rs:1-122]()

---

## 6.1 Container Formats: NCCH, NCSD, CIA, ExeFS, RomFS

Nintendo 3DS software distribution relies on several nested container and archive formats. `zakuro-fs` defines specialized parsers for physical cartridge dumps (`Ncsd`), eShop packages (`Cia`), partition headers (`NcchHeader`), executable sections (`ExeFs`), and read-only file hierarchies (`RomFs`). Additionally, compressed executables (such as BLZ-compressed `.code` sections) are decompressed on-the-fly using LZ77 routines.

For complete details on container parsing, BLZ decompression, and diagnostic dump examples, see [Container Formats: NCCH, NCSD, CIA, ExeFS, RomFS](#6.1).

### Container Parsing Architecture

```mermaid
graph TD
    RomImage["RomImage (lib.rs)"] --> NcsdParser["Ncsd (ncsd.rs)"]
    RomImage --> CiaParser["Cia (cia.rs)"]
    NcsdParser --> NcchPart["NcchHeader (ncch.rs)"]
    CiaParser --> NcchPart
    NcchPart --> ExeFsPart["ExeFs (exefs.rs)"]
    NcchPart --> RomFsPart["RomFs (romfs.rs)"]
    ExeFsPart --> Lz77Dec["lz77.rs"]
```
*Figure 1: Relationship between memory-mapped ROM images and underlying container parsers.*

Sources: [crates/zakuro-fs/src/lib.rs:1-17(), crates/zakuro-fs/src/cia.rs:1-124]()

---

## 6.2 Layered FS, Patching & Mods

To support game modifications, custom texture packs, custom code overrides, and translation patches, `zakuro-fs` implements a virtual filesystem overlay through `layered.rs`. This subsystem merges files from a user-supplied external mods directory over the base game's `RomFs` and `ExeFs` structures at runtime. It also incorporates binary patching support via IPS/BPS routines and handles package building utilities via `romfs_build`.

For detailed information on directory layouts, overlay priority rules, and patching mechanics, see [Layered FS, Patching & Mods](#6.2).

### Layered Filesystem and Overlay Architecture

```mermaid
graph TD
    BaseTitle["Title (lib.rs)"] --> BaseRomFs["RomFs (romfs.rs)"]
    BaseTitle --> BaseExeFs["ExeFs (exefs.rs)"]
    ModsDir["External Mods Directory"] --> LayeredOverlay["Layered (layered.rs)"]
    BaseRomFs --> LayeredOverlay
    BaseExeFs --> LayeredOverlay
    PatchEngine["Patch Engine (patch.rs)"] --> LayeredOverlay
```
*Figure 2: Integration of base ROM assets with external modifications and patching structures.*

Sources: [crates/zakuro-fs/src/lib.rs:1-140(), crates/zakuro-fs/src/layered.rs:1-10]()

---

# Page: Container Formats: NCCH, NCSD, CIA, ExeFS, RomFS

# Container Formats: NCCH, NCSD, CIA, ExeFS, RomFS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-fs/examples/romdump.rs](crates/zakuro-fs/examples/romdump.rs)
- [crates/zakuro-fs/src/exefs.rs](crates/zakuro-fs/src/exefs.rs)
- [crates/zakuro-fs/src/lz77.rs](crates/zakuro-fs/src/lz77.rs)
- [crates/zakuro-fs/src/ncsd.rs](crates/zakuro-fs/src/ncsd.rs)
- [crates/zakuro-fs/src/reader.rs](crates/zakuro-fs/src/reader.rs)
- [crates/zakuro-fs/src/romfs.rs](crates/zakuro-fs/src/romfs.rs)

</details>



## Purpose and Scope
This page details the implementation of Nintendo 3DS container and filesystem parsing within the `zakuro-fs` crate. Zakuro handles various 3DS distribution formats—primarily cartridge dumps (`.3ds` / `.cci`), decrypted binaries, and installable archives (`.cia`)—by breaking them down into structured partitions, executable filesystems (`ExeFS`), read-only asset archives (`RomFS`), and compressed code segments (`.code`). We explore the core parsing abstractions, bounds-checked memory reading primitives, BLZ (backwards LZ77) decompression algorithms, and the `romdump` diagnostic utility.

Sources: `crates/zakuro-fs/examples/romdump.rs:1-12`, `crates/zakuro-fs/src/reader.rs:1-10`

---

## 1. The Reader Abstraction (`Reader`)
Container and archive parsing in `zakuro-fs` relies heavily on `Reader<'a>`, a lightweight, bounds-checked wrapper around byte slices (`&'a [u8]`). It maintains a base offset for accurate error reporting when parsing nested structures.

```rust
pub struct Reader<'a> {
    data: &'a [u8],
    base: usize,
}
```
*(Defined in `crates/zakuro-fs/src/reader.rs:5-9`)*

The `Reader` struct provides helper methods for reading little-endian and big-endian integers, checking magic values, and extracting null-terminated ASCII strings:
- `Reader::at(offset)`: Creates a sub-reader at a given offset, returning `FsError::Truncated` if bounds are exceeded (`crates/zakuro-fs/src/reader.rs:18-29`).
- `Reader::u8`, `Reader::u16`, `Reader::u32`, `Reader::u64`: Little-endian integer readers (`crates/zakuro-fs/src/reader.rs:46-65`).
- `Reader::u16_be`, `Reader::u32_be`, `Reader::u64_be`: Big-endian integer readers used for TMD/metadata fields (`crates/zakuro-fs/src/reader.rs:67-81`).
- `Reader::magic(offset, expected)`: Validates 4-byte magic identifiers (`crates/zakuro-fs/src/reader.rs:83-93`).
- `Reader::ascii(offset, len)`: Extracts fixed-size ASCII fields while trimming trailing NUL bytes (`crates/zakuro-fs/src/reader.rs:95-101`).

```
Diagram: Reader Parsing Flow
```
```mermaid
graph TD
    A["Raw Byte Slice (&[u8])"] -->| "Reader::new" | B["Reader Struct"]
    B -->| "Reader::at(offset)" | C["Sub-Reader View"]
    C -->| "u32 / u64 / ascii" | D["Checked Primitive Value"]
    C -->| "magic(expected)" | E["Validation Check"]
```
Sources: `crates/zakuro-fs/src/reader.rs:1-102`

---

## 2. Cartridge Images: NCSD & NCCH
Nintendo 3DS cartridge dumps use the **NCSD** (Nintendo Card Secure Directory) container format. An NCSD image starts with an RSA-2048 signature, followed by the `NCSD` magic string at offset `0x100` (`crates/zakuro-fs/src/ncsd.rs:33-38`).

### NCSD Structure
The `Ncsd` struct stores media size, media ID, and up to 8 partition descriptors (`crates/zakuro-fs/src/ncsd.rs:24-30`):
- All partition offsets and sizes are expressed in **media units** of `0x200` (512) bytes (`crates/zakuro-fs/src/ncsd.rs:7`).
- `Ncsd::parse` reads partition offsets, file system types, and cryptographic types (`crates/zakuro-fs/src/ncsd.rs:40-68`).
- `Ncsd::executable_partition` retrieves partition `0`, which contains the main game application (CXI) code and assets (`crates/zakuro-fs/src/ncsd.rs:70-78`).

```
Diagram: NCSD to NCCH Mapping Space
```
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Cartridge Image (.3ds)"] --> B["NCSD Header"]
        B --> C["Partition 0 (CXI)"]
        C --> D["NCCH Container"]
    end
    subgraph "Code Entity Space"
        AA["Ncsd::detect / parse"] --> BB["Ncsd Struct"]
        BB --> CC["executable_partition()"]
        CC --> DD["Title::load"]
    end
    A -.-> AA
    B -.-> BB
    C -.-> CC
    D -.-> DD
```
Sources: `crates/zakuro-fs/src/ncsd.rs:1-79`, `crates/zakuro-fs/examples/romdump.rs:14-32`

---

## 3. ExeFS and BLZ LZ77 Decompression
An **ExeFS** container is a flat archive holding up to 10 named files, most notably `.code`, banner, icon, and logo files (`crates/zakuro-fs/src/exefs.rs:1-8`).

### ExeFS Parsing
- `ExeFS::parse` reads a 0x200-byte header containing file entries (name, offset, size) and 32-byte SHA-256 hashes stored in reverse order at the end of the header (`crates/zakuro-fs/src/exefs.rs:25-46`).
- `ExeFs::find` locates specific entries such as `.code` by name (`crates/zakuro-fs/src/exefs.rs:48-50`).

### Backwards LZSS (`BLZ`) Decompression
When the Exheader specifies that code is compressed (`CompressExefsCode`), the CTR SDK compresses the `.code` binary using a backwards LZSS variant (`crates/zakuro-fs/src/lz77.rs:1-4`).
- `lz77::decompressed_size` inspects the last 4 bytes of the buffer to determine target size (`crates/zakuro-fs/src/lz77.rs:6-13`).
- `lz77::decompress` walks backwards from the end of the compressed buffer, interpreting control bits and back-references to construct the uncompressed binary (`crates/zakuro-fs/src/lz77.rs:15-81`).

```
Diagram: ExeFS and BLZ Decompression Pipeline
```
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["ExeFS Archive"] --> B["File Entry (.code)"]
        B --> C["Compressed BLZ Stream"]
        C --> D["Decompressed Binary Code"]
    end
    subgraph "Code Entity Space"
        AA["ExeFs::parse"] --> BB["ExeFsEntry"]
        BB --> CC["ExeFs::find(\".code\")"]
        CC --> DD["lz77::decompress"]
    end
    A -.-> AA
    B -.-> BB
    C -.-> CC
    D -.-> DD
```
Sources: `crates/zakuro-fs/src/exefs.rs:1-51`, `crates/zakuro-fs/src/lz77.rs:1-91`

---

## 4. RomFS Asset Filesystem
**RomFS** is the read-only filesystem used to store game assets (textures, audio, level data) (`crates/zakuro-fs/src/romfs.rs:1-4`).

### IVFC and Level 3 Metadata
RomFS images are wrapped in an **IVFC** (Initialization Verification File Container) hash tree (`crates/zakuro-fs/src/romfs.rs:53-59`).
- `RomFs::level3_offset` parses the IVFC header and block sizes to locate the Level 3 image root (`crates/zakuro-fs/src/romfs.rs:53-69`).
- `RomFs::parse_level3` extracts the `Level3Header`, directory metadata table (`dir_meta`), and file metadata table (`file_meta`) (`crates/zakuro-fs/src/romfs.rs:81-115`).

### Traversal and Lookup
- `RomFs::root` returns the root directory entry (`crates/zakuro-fs/src/romfs.rs:117-119`).
- `RomFs::subdirs` and `RomFs::files` walk linked-list pointers (`next_sibling`, `first_child`, `first_file`) to list directory contents (`crates/zakuro-fs/src/romfs.rs:146-176`).
- `RomFs::lookup` resolves slash-separated paths (e.g. `romfs:/textures/bg.tga`) to specific `FileEntry` structs (`crates/zakuro-fs/src/romfs.rs:178-210`).

Sources: `crates/zakuro-fs/src/romfs.rs:1-242`

---

## 5. Romdump Diagnostic Tool
The `romdump` example utility (`crates/zakuro-fs/examples/romdump.rs`) demonstrates how the parsing crates integrate to inspect a 3DS ROM. It loads a title via `Title::load(&path)`, prints NCCH header fields, ExHeader memory layout parameters, ExeFS file lists, and traverses RomFS directories.

```rust
let title = match Title::load(&path) {
    Ok(t) => t,
    Err(e) => { ... }
};
```
*(Cited from `crates/zakuro-fs/examples/romdump.rs:14-20`)*

When invoked with the `files` argument, it recursively traverses the RomFS metadata tree and outputs every file's path, size, and data offset (`crates/zakuro-fs/examples/romdump.rs:77-87`).

Sources: `crates/zakuro-fs/examples/romdump.rs:1-90`

---

# Page: Layered FS, Patching & Mods

# Layered FS, Patching & Mods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/zakuro-core/src/mods.rs](crates/zakuro-core/src/mods.rs)
- [crates/zakuro-fs/src/layered.rs](crates/zakuro-fs/src/layered.rs)
- [crates/zakuro-fs/src/patch.rs](crates/zakuro-fs/src/patch.rs)
- [crates/zakuro-fs/src/romfs_build.rs](crates/zakuro-fs/src/romfs_build.rs)
- [crates/zakuro-fs/src/testing.rs](crates/zakuro-fs/src/testing.rs)
- [crates/zakuro/src/recompile.rs](crates/zakuro/src/recompile.rs)
- [docs/screenshots/pokemon-y.png](docs/screenshots/pokemon-y.png)

</details>



This page details the implementation of Zakuro's layered virtual filesystem (`layered.rs`), RomFS image builder (`romfs_build.rs`), binary patching mechanisms (`patch.rs` for IPS and BPS), and the mod directory layout and code/exheader override system (`mods.rs`).

---

## 1. Mods Directory Layout & Configuration Overrides

Zakuro adopts a mod directory layout compatible with Luma3DS and Citra. Each title has a dedicated directory inside Zakuro's data path (`mods/<title_id>/`) [README.md:44-56](). The presence of mods is detected via `mods::present` [crates/zakuro-core/src/mods.rs:33-37]().

The mod directory supports the following structures:
- `romfs/`: Files that replace or add to the game's RomFS tree [README.md:44-46]().
- `romfs_ext/`: Contains `.ips`/`.bps` patches for existing RomFS files, and `.stub` files to remove specific files [README.md:47]().
- `code.bin`, `code.ips`, `code.bps`: Placed directly in the mod folder or within an `exefs/` subdirectory to alter game code [README.md:48]().
- `exheader.bin`: Replaces the game's extended header (`ExHeader`), required when a code mod expands the size of code segments [README.md:49]().
- `textures/`: Texture packs structured identically to Citra/Azahar (`load/textures/<title id>/`) [README.md:50]().

### Exheader Validation
When a mod provides an `exheader.bin`, `mods::exheader` parses and validates the header structure [crates/zakuro-core/src/mods.rs:44-67](). It ensures the text segment address matches the original title and re-applies compression flags [crates/zakuro-core/src/mods.rs:51-56]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["mods::exheader"] -->|Reads| B["exheader.bin path"]
    B -->|Parses| C["ExHeader::parse"]
    C -->|Validates text address| D{"Matches original?"}
    D -->|Yes| E["Truncate & preserve compression bit"]
    D -->|No| F["Log warning & return None"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Exheader override validation pipeline (`mods.rs`).*
Sources: `[crates/zakuro-core/src/mods.rs:44-67]()`

---

## 2. Layered Virtual Filesystem (`layered.rs`)

The `Layered` struct implements an overlay virtual filesystem. The game's original RomFS file data remains unmodified within the ROM image, while metadata for the new tree and file pieces provided by the mod are laid out dynamically [crates/zakuro-fs/src/layered.rs:1-8, 48-55]().

### Structure of `Layered`
- `meta`: The header and directory/file metadata tables up to the start of file data [crates/zakuro-fs/src/layered.rs:49]().
- `pieces`: A vector of `Piece` structs describing contiguous sections of file data backed by either the original `Source::Image`, host files (`Source::Host`), or patched buffers (`Source::Memory`) [crates/zakuro-fs/src/layered.rs:30-44, 52]().
- `changes`: Tracks statistics on replaced, added, patched, and removed files (`Changes`) [crates/zakuro-fs/src/layered.rs:15-21, 54]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["Layered::new"] -->|Reads RomFs| B["Tree::read"]
    B -->|Applies romfs/ overrides| C["Tree::lay"]
    B -->|Applies romfs_ext/ patches| D["Tree::patch"]
    C -->|Calculates delta| E["Changes struct"]
    D -->|Calculates delta| E
    E -->|If modified| F["Tree::layout"]
    F -->|Constructs| G["Layered struct with pieces"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Layered RomFS build pipeline (`layered.rs`).*
Sources: `[crates/zakuro-fs/src/layered.rs:66-82]()`

### RomFS Image Builder (`romfs_build.rs`)
The `romfs_build` module constructs level-3 RomFS image buffers [crates/zakuro-fs/src/romfs_build.rs:1-36](). Directories and files are collected, aligned to 16-byte boundaries, and serialized with hash tables and sibling pointers [crates/zakuro-fs/src/romfs_build.rs:63-115]().

---

## 3. Binary Patching (`patch.rs`)

Zakuro supports file-level and code-level modifications via standard binary patch formats: **IPS** (including `IPS32`) and **BPS** [crates/zakuro-fs/src/patch.rs:1-116]().

### IPS Patching (`patch::ips`)
The IPS parser reads 24-bit (`PATCH`) or 32-bit (`IPS32`) offset records [crates/zakuro-fs/src/patch.rs:7-12](). It supports direct data copy records as well as RLE fill records where a byte sequence is repeated [crates/zakuro-fs/src/patch.rs:31-48]().

### BPS Patching (`patch::bps`)
BPS patches include cryptographic CRC32 checksums for both the source file and the expected target output [crates/zakuro-fs/src/patch.rs:52-66](). `patch::bps` verifies these checksums before processing actions [crates/zakuro-fs/src/patch.rs:61-66]:
1. **Source Read (`0`)**: Copies bytes from the source file [crates/zakuro-fs/src/patch.rs:83-88].
2. **Patch Read (`1`)**: Copies literal bytes embedded in the patch [crates/zakuro-fs/src/patch.rs:89-93].
3. **Source Relative Copy (`2`)**: Copies bytes from a relative offset within the source [crates/zakuro-fs/src/patch.rs:94-99].
4. **Target Relative Copy (`3`)**: Copies bytes from earlier positions within the target buffer [crates/zakuro-fs/src/patch.rs:100-109].

Sources: `[crates/zakuro-fs/src/patch.rs:1-116]()`

---

## 4. Code Overrides and Recompilation Pipeline

When mods modify game code via `code.bin`, `code.ips`, or `code.bps`, `mods::code` manages the fallback and integration logic [crates/zakuro-core/src/mods.rs:78-107]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["mods::code"] -->|Loads original code| B["Title::code"]
    B -->|Checks mod directory| C["find code.bin"]
    C -->|Decompresses LZ77 if needed| D["decompressed"]
    D -->|Applies code.ips| E["patch::ips"]
    D -->|Applies code.bps| F["patch::bps"]
    E --> G["Modded Code & Flag"]
    F --> G

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Code override and patching sequence (`mods.rs`).*
Sources: `[crates/zakuro-core/src/mods.rs:78-107]()`

### Integration with `recompile.rs`
When recompiling a game with `recompile.rs`, changes detected by `Changes::read` are fed into the `recomp3ds` build pipeline [crates/zakuro/src/recompile.rs:141-163](). If code or RomFS assets are modified by mods, the ahead-of-time recompiler incorporates them into the generated C/object files [crates/zakuro/src/recompile.rs:155-162](). Unmodified or un-recompiled portions continue to run through the interpreter [README.md:52]().

Sources: `[crates/zakuro/src/recompile.rs:141-163](), [README.md:44-56]()`

---

# Page: Frontend Application (crates/zakuro)

# Frontend Application (crates/zakuro)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro/src/lib.rs](crates/zakuro/src/lib.rs)

</details>



The `crates/zakuro` crate implements the graphical frontend for the emulator using `winit` for window management and event handling, combined with `egui` for the immediate-mode graphical user interface. It manages the application lifecycle, orchestrates the main emulation loop, coordinates rendering and audio output, handles user inputs (keyboard and gamepads), and provides game library management and AOT recompilation workflows.

```mermaid
graph TD
    subgraph "Frontend Entry & Loop"
        A[crates/zakuro/src/lib.rs::run] --> B[winit::event_loop::EventLoop]
        B --> C[winit::application::ApplicationHandler]
    end
    subgraph "Submodules"
        C --> D[gui::Gui]
        C --> E[menus::Menus]
        C --> F[library::Library]
        C --> G[input::Keyboard]
        C --> H[gamepad::Gamepads]
        C --> I[recompile::Job]
    end
    subgraph "Core Integration"
        C --> J[zakuro_core::System]
        C --> K[zakuro_gpu::Backend]
    end
```
**Figure 7.1**: High-level component architecture of the `crates/zakuro` frontend crate.

Sources: `crates/zakuro/src/lib.rs:1-44`

---

## 7.1. App Event Loop & Frame Pacing

The application entry point begins at `run()`, which parses command line options, initializes persistent settings, sets up data directories, and instantiates the main application state before handing control over to the `winit` event loop [crates/zakuro/src/lib.rs:44-139](). 

For details, see [App Event Loop & Frame Pacing](#7.1).

Sources: `crates/zakuro/src/lib.rs:44-139`

---

## 7.2. GUI Menus & Actions

The graphical interface overlay rendered via `egui` handles user interaction through menus defined in `menus.rs`. User selections trigger various variants of the `Action` enum, controlling emulation states, switching between library and active game views, adjusting settings, opening cheat menus, and displaying contextual toast notifications.

For details, see [GUI Menus & Actions](#7.2).

Sources: `crates/zakuro/src/lib.rs:32-35`

---

## 7.3. Settings & Game Library

Configuration state is managed by `settings.rs`, which handles serialization, persistence, and default profile generation. The game library subsystem scans designated directories (`Library::scan`) to discover ROMs, CIAs, and associated metadata or icons for display in the launcher view.

For details, see [Settings & Game Library](#7.3).

Sources: `crates/zakuro/src/lib.rs:34-38`, `crates/zakuro/src/lib.rs:124-126`

---

## 7.4. Input: Keyboard & Gamepads

Input routing is split between keyboard handlers in `input.rs` and gamepad integration using `gilrs` in `gamepad.rs`. These systems map physical keys and buttons to emulated hardware inputs, support user re-binding, and handle replay input sources.

For details, see [Input: Keyboard & Gamepads](#7.4).

Sources: `crates/zakuro/src/lib.rs:8-10`, `crates/zakuro/src/lib.rs:72-73`

---

## 7.5. Recompilation Workflow & Toolchains

The `recompile.rs` module manages the asynchronous `Job`/`Stage` pipeline for Ahead-Of-Time (AOT) recompilation. It downloads necessary toolchains (such as Zig via `zig.rs`), detects source modifications, and dynamically hot-swaps compiled libraries into the running system.

For details, see [Recompilation Workflow & Toolchains](#7.5).

Sources: `crates/zakuro/src/lib.rs:14`, `crates/zakuro/src/lib.rs:17`, `crates/zakuro/src/lib.rs:37`

---

# Page: App Event Loop & Frame Pacing

# App Event Loop & Frame Pacing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro/src/lib.rs](crates/zakuro/src/lib.rs)
- [crates/zakuro/src/report.rs](crates/zakuro/src/report.rs)

</details>



This wiki page documents the frontend application event loop, frame pacing architecture, and fault reporting mechanisms located in the `zakuro` crate (`crates/zakuro/src/lib.rs` and `crates/zakuro/src/report.rs`). It covers initialization routines, the `winit` application lifecycle, emulation step/emulate/present phases, fast-forward and frame-skipping logic, and crash diagnostic capture.

---

## 1. Entry Point and Initialization (`run`)

The emulation lifecycle begins in `run()`, which initializes logging, parses CLI options, loads user configurations, configures save directories, and instantiates the main application structure before handing execution over to the window event loop.

```
+-----------------------------------+
| zakuro::run()                     |
| [crates/zakuro/src/lib.rs:44-139] |
+-----------------+-----------------+
                  |
                  v
+-----------------------------------+
| report::init()                    |
| [crates/zakuro/src/report.rs:77]  |
+-----------------+-----------------+
                  |
                  v
+-----------------------------------+
| cli::parse() & Settings::load()   |
| [crates/zakuro/src/lib.rs:47-54]  |
+-----------------+-----------------+
                  |
                  v
+-----------------------------------+
| EventLoop::run_app(&mut app)      |
| [crates/zakuro/src/lib.rs:136]    |
+-----------------------------------+
```

### Initialization Pipeline

1. **Logging Setup**: `report::init()` configures the logger and hooks into the panic handler to catch unexpected crashes [crates/zakuro/src/report.rs:77-103]().
2. **CLI & Settings**: `cli::parse()` interprets command line arguments [crates/zakuro/src/lib.rs:47](), and `Settings::load()` reads persistent configurations [crates/zakuro/src/lib.rs:54](). A unique console identifier (`console_id`) is generated if missing to support local wireless features [crates/zakuro/src/lib.rs:57-63]().
3. **Data Directories**: `default_data_dir()` resolves the operating system-specific path for user data, where `report::to_file(dir)` redirects log output [crates/zakuro/src/lib.rs:65-69]().
4. **Headless Execution**: If the `--headless` CLI flag is present, the app initializes the system and executes frames directly without spinning up a graphical window or event loop [crates/zakuro/src/lib.rs:116-121]().

Sources:
- `crates/zakuro/src/lib.rs:44-139`
- `crates/zakuro/src/report.rs:77-103`

---

## 2. The `ApplicationHandler` Loop & State

The graphical frontend is driven by `winit`'s event loop via the `ApplicationHandler` trait [crates/zakuro/src/lib.rs:22](). The mutable `App` structure holds all runtime states, subsystems, configuration bindings, and timing parameters.

```
+-----------------------------------+
| winit::event_loop::EventLoop      |
| [crates/zakuro/src/lib.rs:134]    |
+-----------------+-----------------+
                  |
                  v calls run_app(&mut app)
+-----------------------------------+
| App struct                        |
| [crates/zakuro/src/lib.rs:71-114] |
+-----------------+-----------------+
   |              |              |
   v              v              v
 Keyboard     Gamepads       Menus
 [crates/zakuro/src/lib.rs:72] [crates/zakuro/src/lib.rs:73] [crates/zakuro/src/lib.rs:83-87]
```

### Key State Fields in `App`

- `keyboard`: Maps host key events to 3DS hardware inputs [crates/zakuro/src/lib.rs:72]().
- `gamepads`: Manages connected host controllers through `gilrs` integration [crates/zakuro/src/lib.rs:73]().
- `linked`: Holds pre-compiled AOT linked modules (`Linked`) when running statically linked code [crates/zakuro/src/lib.rs:79]().
- `backend`: The active rendering backend (`RendererKind`, Vulkan or OpenGL) [crates/zakuro/src/lib.rs:30]().
- `audio`: The host audio output stream initialized at `zakuro_core::AUDIO_SAMPLE_RATE` [crates/zakuro/src/lib.rs:127-131]().
- Timing & Pacing: Fields such as `next_frame`, `skipped`, `shown`, `spent`, `fast_forwarding`, and `next_shown` control frame throttling and pacing [crates/zakuro/src/lib.rs:97-104]().

Sources:
- `crates/zakuro/src/lib.rs:22-139`

---

## 3. Emulation Phases: Step, Emulate, and Present

When a game is loaded, the application loop advances the 3DS system architecture frame-by-frame. The core scheduling logic evaluates cycle budgets and coordinates execution phases through `zakuro_core::System` and `FrameOutcome` [crates/zakuro/src/core:1-1]().

```
+-------------------------------------------------------------+
| App Event Loop Frame Tick                                   |
+-------------------------------------------------------------+
       |
       v
+-------------------------------------------------------------+
| System::run_frame() / Step Phase                            |
| [crates/zakuro-core/src/lib.rs:1-1]                         |
+-------------------------------------------------------------+
       |
       v
+-------------------------------------------------------------+
| Emulate Phase (CPU/GPU instruction execution & HLE dispatch)|
+-------------------------------------------------------------+
       |
       v
+-------------------------------------------------------------+
| Present Phase (Swapchain upload, UI overlay, Audio sync)    |
+-------------------------------------------------------------+
```

### Execution Phases

1. **Step Phase**: The scheduler advances CPU and GPU cycles based on the 3DS hardware clock frequencies, processing pending interrupts, synchronization primitives, and HLE service requests.
2. **Emulate Phase**: Instructions are interpreted or executed via AOT recompiled blocks (`Linked`), while PICA200 command lists are processed by the graphics subsystem.
3. **Present Phase**: Frame buffers are transferred to the host rendering backend (`Backend`), combined with UI overlays (`Gui` / `egui`), and submitted to the window surface.

Sources:
- `crates/zakuro/src/lib.rs:29-30`

---

## 4. Fast-Forward and Frame Skipping

To maintain smooth synchronization with real-world wall time or accelerate gameplay, the frontend implements frame skipping and fast-forward mechanics.

| State Flag | Variable | Description |
| :--- | :--- | :--- |
| **Fast Forward Key** | `app.fast_forward_key` [crates/zakuro/src/lib.rs:102]() | Tracks whether the user is holding down the fast-forward toggle. |
| **Fast Forwarding Active** | `app.fast_forwarding` [crates/zakuro/src/lib.rs:103]() | Bypasses frame rate limiters and synchronization delays. |
| **Skipped Frames** | `app.skipped` [crates/zakuro/src/lib.rs:98]() | Counter tracking frames dropped when emulation lags behind target speed. |
| **Shown Frames** | `app.shown` [crates/zakuro/src/lib.rs:99]() | Counter tracking rendered frames presented to the window surface. |

When fast-forwarding is active, the frame pacing delay is skipped, allowing `System` execution loops to execute multiple frames consecutively before yielding control back to the host window event loop.

Sources:
- `crates/zakuro/src/lib.rs:97-104`

---

## 5. Fault Reporting and Crash Handling

The logging and reporting subsystem (`crates/zakuro/src/report.rs`) captures runtime exceptions, unhandled panics, and system states to assist with game compatibility debugging.

```
+----------------------------------------------------------+
| Panic Occurs in Emulator Thread                          |
| [crates/zakuro/src/report.rs:85]                         |
+----------------------------+-----------------------------+
                             |
                             v
+----------------------------------------------------------+
| Custom Panic Hook Captured                               |
| [crates/zakuro/src/report.rs:85-102]                     |
+----------------------------+-----------------------------+
                             |
                             v
+----------------------------------------------------------+
| Backtrace Captured & Written to zakuro.log               |
| [crates/zakuro/src/report.rs:94-98]                      |
+----------------------------------------------------------+
```

### Diagnostic Features

- **Circular Log Buffer**: `Sink` maintains a thread-safe `VecDeque` containing the most recent log entries (`KEPT = 400`) [crates/zakuro/src/report.rs:16-35]().
- **Panic Interception**: `report::init()` replaces the default panic handler to dump formatted timestamps, thread names, and full stack backtraces (`Backtrace::force_capture()`) into the log file (`zakuro.log`) prior to process termination [crates/zakuro/src/report.rs:85-103]().
- **Report Generation**: `report::text()` aggregates system metadata, serial numbers, OS details, GPU information, and the last 40 lines of the execution log into a standardized bug report template [crates/zakuro/src/report.rs:131-158]().

Sources:
- `crates/zakuro/src/report.rs:1-186`

---

# Page: GUI Menus & Actions

# GUI Menus & Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro/Cargo.toml](crates/zakuro/Cargo.toml)
- [crates/zakuro/src/gui.rs](crates/zakuro/src/gui.rs)
- [crates/zakuro/src/menus.rs](crates/zakuro/src/menus.rs)

</details>



## Purpose and Scope
This page details the implementation of the graphical user interface (GUI) within the `zakuro` frontend crate. Zakuro uses `egui` and `egui-winit` to render an interactive overlay on top of the host graphics swapchain (OpenGL or Vulkan). The user interface manages game library browsing, emulation settings, cheat codes, multiplayer rooms, Download Play views, and runtime notifications (toasts). 

Sources: [crates/zakuro/src/menus.rs:1-1024](), [crates/zakuro/src/gui.rs:1-101]()

---

## 1. The `Action` Dispatch Enum

User interactions inside egui windows, menus, and context panels are decoupled from immediate execution by emitting variants of the `Action` enum. The application event loop polls these actions and handles state mutations accordingly.

The `Action` enum covers several functional domains:
- **Emulation Lifecycle**: `Action::Play(PathBuf)`, `Action::Resume`, `Action::Reset`, `Action::Fullscreen`, `Action::Quit`, `Action::Library` [crates/zakuro/src/menus.rs:18-50]().
- **AOT Recompilation**: `Action::Recompile(usize)`, `Action::DownloadCompiler(usize)`, `Action::CancelRecompile(u64)` [crates/zakuro/src/menus.rs:20-27]().
- **State & Storage**: `Action::SaveState`, `Action::LoadState`, `Action::ChooseFolder`, `Action::ChooseBackground`, `Action::Mods(u64)`, `Action::CheatsFolder` [crates/zakuro/src/menus.rs:28-34,61-62]().
- **Multiplayer & Download Play**: `Action::HostRoom`, `Action::JoinRoom`, `Action::LeaveRoom`, `Action::DlpJoin(usize)`, `Action::DlpLeave` [crates/zakuro/src/menus.rs:36-42]().
- **In-Game Assistance**: `Action::Cheat(usize, bool)`, `Action::AddCheat(String, String)`, `Action::ReloadCheats`, `Action::Keyboard(String, usize)`, `Action::CopyReport` [crates/zakuro/src/menus.rs:48-60]().

### Action Processing Architecture

```mermaid
graph TD
    UI["egui::Ui (crates/zakuro/src/menus.rs)"] -->|Emits| Act["Action Enum (crates/zakuro/src/menus.rs:Action)"]
    Act -->|Handled by| Loop["App Event Loop (crates/zakuro/src/lib.rs)"]
    Loop -->|Triggers| Core["Emulation System (zakuro_core)"]
    Loop -->|Triggers| Recomp["Recomp Pipeline (crates/zakuro/src/recompile.rs)"]
    Loop -->|Triggers| FS["Filesystem (zakuro_fs)"]
```
*Figure 1: Natural Language to Code Entity mapping for action dispatch.*

Sources: [crates/zakuro/src/menus.rs:16-63]()

---

## 2. Menu State Management

The central state container for user interface windows, dialogs, and pending inputs is the `Menus` struct. It tracks window visibility flags, input binding slots, background image workers, and toast notifications.

| Field Name | Type | Description |
| :--- | :--- | :--- |
| `menu_open` | `bool` | Controls visibility of the active in-game pause menu [crates/zakuro/src/menus.rs:68](). |
| `cheats_open` | `bool` | Toggles the cheat management and addition window [crates/zakuro/src/menus.rs:70](). |
| `settings_open` | `bool` | Toggles the global settings configuration window [crates/zakuro/src/menus.rs:73](). |
| `multiplayer_open` | `bool` | Toggles the multiplayer room and Download Play dashboard [crates/zakuro/src/menus.rs:87](). |
| `rebinding` | `Option<usize>` | Index of keyboard mapping being rebound in `Keys` [crates/zakuro/src/menus.rs:75](). |
| `rebinding_pad` | `Option<usize>` | Index of gamepad mapping being rebound in `PadButtons` [crates/zakuro/src/menus.rs:78](). |
| `toast` | `Option<(String, Instant)>` | Temporary notification message displayed over the game [crates/zakuro/src/menus.rs:83](). |
| `background` | `Background` | Asynchronously loaded background image worker [crates/zakuro/src/menus.rs:100](). |

### Background Loading Pipeline
The `Background` struct manages custom library background images asynchronously to avoid stalling the UI thread during disk reads or image decodes (`image::open`) [crates/zakuro/src/menus.rs:133-140](). When a background path changes, a worker thread spawns via `std::thread::spawn` to decode and resize the image down to `BACKGROUND_SIDE` (2560 pixels) [crates/zakuro/src/menus.rs:143-160](). Communication occurs over a standard multi-producer single-consumer channel (`std::sync::mpsc`) [crates/zakuro/src/menus.rs:5]().

Sources: [crates/zakuro/src/menus.rs:65-184]()

---

## 3. GUI Framework Integration (`Gui`)

The `Gui` structure coordinates `egui::Context` with `egui_winit::State` to ingest window events and tessellate UI primitives into renderable overlays [crates/zakuro/src/gui.rs:11-14]().

```mermaid
graph TD
    WinEvent["winit::event::WindowEvent (crates/zakuro/src/gui.rs)"] -->|Input| State["egui_winit::State (crates/zakuro/src/gui.rs:13)"]
    State -->|Context| Ctx["egui::Context (crates/zakuro/src/gui.rs:12)"]
    Ctx -->|UI Closure| RunUI["egui::Context::run_ui (crates/zakuro/src/gui.rs:49)"]
    RunUI -->|Tessellation| Tess["egui::Context::tessellate (crates/zakuro/src/gui.rs:71)"]
    Tess -->|Meshes & Textures| Overlay["zakuro_gpu::Overlay (crates/zakuro/src/gui.rs:47)"]
```
*Figure 2: Data flow for event translation and overlay generation.*

### Font Resolution and CJK Support
Because Nintendo 3DS game titles frequently include Japanese, Korean, or Chinese characters, standard `egui` default fonts will render missing glyphs as boxes [crates/zakuro/src/gui.rs:111-113](). `Gui::new` initializes fonts by probing the host operating system paths (`font_candidates`) for CJK-compatible fonts (e.g., `YuGothic`, `Malgun Gothic`, `PingFang`, or `Noto Sans CJK`) and registers them as fallback fonts in `egui::FontDefinitions` [crates/zakuro/src/gui.rs:17-19,126-162]().

Sources: [crates/zakuro/src/gui.rs:1-101]()

---

## 4. Specialized Views & Dialogs

Zakuro implements several specialized view structures to render complex multiplayer and software applet overlays:

- **`RoomView`**: Manages online multiplayer rooms, tracking room names, member lists (`Vec<(String, String)>`), hosting ports, and optional Download Play integration (`Option<DlpView>`) [crates/zakuro/src/menus.rs:104-112]().
- **`DlpView` & `OfferView`**: Handles Download Play offers broadcasted by hosts, containing child IDs, title strings, host names, cached RGBA icon buffers (`ICON_SIZE` square), and guest occupancy metrics [crates/zakuro/src/menus.rs:115-131]().
- **Software Keyboard Integration**: The `Menus` struct maintains a `typing` state tuple `Option<(Request, String)>` to bridge core keyboard service requests from `zakuro_core::services::keyboard::Request` with interactive text entry fields in the GUI [crates/zakuro/src/menus.rs:9,94-95]().

Sources: [crates/zakuro/src/menus.rs:103-132]()

---

# Page: Settings & Game Library

# Settings & Game Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-fs/Cargo.toml](crates/zakuro-fs/Cargo.toml)
- [crates/zakuro-fs/src/cia.rs](crates/zakuro-fs/src/cia.rs)
- [crates/zakuro-fs/src/lib.rs](crates/zakuro-fs/src/lib.rs)
- [crates/zakuro/src/library.rs](crates/zakuro/src/library.rs)
- [crates/zakuro/src/settings.rs](crates/zakuro/src/settings.rs)

</details>



This page covers the configuration persistence layer (`settings.rs`) and the background game library management engine (`library.rs`) in the `zakuro` crate, alongside container discovery via `zakuro-fs`. These components handle user-configurable emulator settings, asynchronous directory scanning for ROMs and CIAs, metadata extraction, and the pairing of updates, DLC, and Download Play files with base games.

---

## 1. Persisted Configuration (`settings.rs`)

The settings system defines user preferences for rendering backends, screen layouts, scaling filters, display shapes, stereoscopic 3D modes, and system language. Configuration state is serialized and deserialized using `serde` (`[crates/zakuro/src/settings.rs:7]()`).

### Configuration Entities

*   `Renderer`: Selects between `Vulkan` and `OpenGl` (`[crates/zakuro/src/settings.rs:12-18]()`).
*   `Screens`: Arranges the 3DS dual screens (`Stacked`, `SideBySide`, `TopOnly`, `BottomOnly`, `LargeTop`), mapping directly to `ScreenLayout` (`[crates/zakuro/src/settings.rs:21-53]`).
*   `Filter`: Pixel scaling filters (`Smooth`, `Sharp`, `Pixels`) mapped to `zakuro_gpu::ScreenFilter` (`[crates/zakuro/src/settings.rs:72-98]`).
*   `TopShape`: Aspect ratio modifiers for the top screen (`Console`, `Wide16x9`, `Wide21x9`) (`[crates/zakuro/src/settings.rs:104-131]`).
*   `Stereo3d`: Stereoscopic 3D output modes (`Off`, `Anaglyph`, `SideBySide`, `HalfSideBySide`, `Interlaced`) (`[crates/zakuro/src/settings.rs:135-169]`).
*   `Language`: System language configuration passed to `cfg:u` (`[crates/zakuro/src/settings.rs:173-190]`).

```mermaid
graph TD
    UserConfig[""User Configuration""] -->|serde| SettingsStruct[""crates/zakuro/src/settings.rs""]
    SettingsStruct -->|Renderer| VkGl[""Renderer::Vulkan / OpenGl""]
    SettingsStruct -->|Screens| Layout[""Screens enum -> ScreenLayout""]
    SettingsStruct -->|Filter| Scaler[""Filter enum -> ScreenFilter""]
    SettingsStruct -->|TopShape| Aspect[""TopShape enum -> width()""]
    SettingsStruct -->|Stereo3d| Stereo[""Stereo3d enum -> StereoMode""]
    SettingsStruct -->|Language| Lang[""Language enum -> cfg:u service""]
```
*Sources: [crates/zakuro/src/settings.rs:1-214]()*

---

## 2. Game Library Scanning & Metadata (`library.rs`)

The `Library` structure manages the discovery, parsing, and caching of titles located in user-specified game directories (`[crates/zakuro/src/library.rs:41-52]()`). 

### Background Scanning Pipeline

Library scanning runs asynchronously on a background OS thread spawned by `Library::scan` (`[crates/zakuro/src/library.rs:60-69]()`). Results are communicated back to the main GUI thread via an `mpsc` channel and integrated during the `Library::poll` cycle (`[crates/zakuro/src/library.rs:75-88]()`).

Supported file extensions are defined in `GAME_FILES` (`["3ds", "cci", "cxi", "cia"]`) (`[crates/zakuro/src/library.rs:6-7]()`).

```mermaid
graph TD
    MainThread[""Library::scan(folder)""] -->|Spawns Thread| ScanThread[""scan(folder, data_dir)""]
    ScanThread -->|std::fs::read_dir| FileIter[""Filter GAME_FILES: 3ds, cci, cxi, cia""]
    FileIter -->|addon() or read_or_list_unreadable()| Parser[""zakuro_fs::Title / Cia Parsing""]
    Parser -->|Send Results| MpscChan[""std::sync::mpsc channel""]
    MpscChan -->|Library::poll()| MainThread
```
*Sources: [crates/zakuro/src/library.rs:60-88](), [crates/zakuro/src/library.rs:99-141]()*

### Addon, Update, and DLC Association

During a scan, titles are categorized using `zakuro_fs::TitleKind` (`[crates/zakuro-fs/src/cia.rs:20-30]()`). The scan routine associates updates and DLC packages with their corresponding base games by matching the lower 32 bits of the title ID (`[crates/zakuro/src/library.rs:114-137]()`):

*   `TitleKind::Update`: Evaluated against existing games; the update with the highest version number is attached (`[crates/zakuro/src/library.rs:128-132]()`).
*   `TitleKind::Dlc`: Appended to the game's `dlc` vector (`[crates/zakuro/src/library.rs:133]()`).
*   `TitleKind::DlpChild`: Classified as a Download Play child program (`[crates/zakuro/src/library.rs:118-120]()`).

`addons_beside` provides fallback lookup for titles launched directly from the command line or outside the library folder (`[crates/zakuro/src/library.rs:147-166]()`).

*Sources: [crates/zakuro/src/library.rs:1-166](), [crates/zakuro-fs/src/cia.rs:20-46]()*

---

## 3. ROM and CIA Container Discovery (`zakuro-fs`)

File-level discovery relies on memory-mapping large ROM files via `RomImage` (`[crates/zakuro-fs/src/lib.rs:85-121]()`) without eager loading. 

### Parsing Components

*   `RomImage`: Wraps an `Mmap` over target files (`[crates/zakuro-fs/src/lib.rs:86-104]()`).
*   `Title`: Parses executable NCCH partitions, ExHeaders, ExeFS, and RomFS layers (`[crates/zakuro-fs/src/lib.rs:125-138]()`).
*   `Update`: Validates and loads update CIAs (`[crates/zakuro-fs/src/lib.rs:142-166]()`).
*   `Dlc`: Parses downloadable content containers and extracts content indices (`[crates/zakuro-fs/src/lib.rs:170-192]()`).
*   `Cia`: Handles certificate chains, tickets, TMD headers, and content records (`[crates/zakuro-fs/src/cia.rs:48-154]()`).

*Sources: [crates/zakuro-fs/src/lib.rs:85-214](), [crates/zakuro-fs/src/cia.rs:48-154]()*

---

# Page: Input: Keyboard & Gamepads

# Input: Keyboard & Gamepads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-core/src/replay.rs](crates/zakuro-core/src/replay.rs)
- [crates/zakuro-core/src/services/hid.rs](crates/zakuro-core/src/services/hid.rs)
- [crates/zakuro/src/gamepad.rs](crates/zakuro/src/gamepad.rs)
- [crates/zakuro/src/input.rs](crates/zakuro/src/input.rs)

</details>



This page details the input infrastructure for Zakuro (`7.4`), covering keyboard mapping and state accumulation (`crates/zakuro/src/input.rs`), `gilrs`-based gamepad integration and re-mapping (`crates/zakuro/src/gamepad.rs`), input replay and recording (`crates/zakuro-core/src/replay.rs`), and how inputs map down into the HLE HID services subsystem (`crates/zakuro-core/src/services/hid.rs`).

---

## 1. Scope & Architecture

The input stack bridges host physical devices (keyboards, gamepads, mice) to the Nintendo 3DS HLE HID service layer. The front-end frontend collects raw hardware events via `winit` and `gilrs`, converts them into normalized `InputState` values, and feeds them into the core emulation loop. Additionally, input replay/recording handles deterministic serialization of these states for debugging and regression testing.

```
+-----------------------------------------------------------------+
|                       Host Input Devices                        |
|   (winit::PhysicalKey)      (gilrs::Gilrs)     (Mouse / Touch)  |
+-----------------------------------------------------------------+
          |                          |                     |
          v                          v                     v
+------------------+       +-------------------+   +--------------+
|  Keyboard        |       |  Gamepads         |   | Touch & Tilt |
|  [input.rs]      |       |  [gamepad.rs]     |   | [input.rs]   |
+------------------+       +-------------------+   +--------------+
          \                          /                     /
           \                        /                     /
            v                      v                     v
+-----------------------------------------------------------------+
|                    InputState [hid.rs]                          |
|   - buttons: PadState                                           |
|   - circle_x, circle_y, c_stick_x, c_stick_y                    |
|   - touch: Option<(u16, u16)>                                   |
|   - tilt: [f32; 2]                                              |
+-----------------------------------------------------------------+
          |
          v
+-----------------------------------------------------------------+
|                    Recorder / Replay [replay.rs]                |
+-----------------------------------------------------------------+
          |
          v
+-----------------------------------------------------------------+
|               HLE HID Shared Memory [services/hid.rs]           |
+-----------------------------------------------------------------+
```
*Sources: `crates/zakuro/src/input.rs:1-106` [crates/zakuro/src/input.rs](), `crates/zakuro/src/gamepad.rs:1-89` [crates/zakuro/src/gamepad.rs](), `crates/zakuro-core/src/replay.rs:1-113` [crates/zakuro-core/src/replay.rs](), `crates/zakuro-core/src/services/hid.rs:63-79` [crates/zakuro-core/src/services/hid.rs]()*

---

## 2. Keyboard Mapping (`input.rs`)

The `Keyboard` struct accumulates key state across frames and maps physical key events (`winit::keyboard::PhysicalKey`) to 3DS buttons and virtual analog axes.

### Key Features
- **Button Mapping**: Translates `Keys` configurations to `PadState` bitflags [crates/zakuro/src/input.rs:41-62]().
- **Axis Neutralization**: Opposite analog direction bindings (e.g., left/right) cancel out mathematically when held simultaneously, simulating a physical analog stick (`axis = plus as i8 as f32 - minus as i8 as f32`) [crates/zakuro/src/input.rs:91-105]().
- **State Reset**: `Keyboard::release()` clears all active buttons, analog axes, touch coordinates, and tilt data when focus is lost or execution halts [crates/zakuro/src/input.rs:33-39]().

```
+---------------------------------------------------------+
|                  Keyboard [input.rs]                    |
|  - keys: Keys                                           |
|  - buttons: PadState                                    |
|  - circle: [bool; 4]                                    |
|  - c_stick: [bool; 4]                                   |
|  - touch: Option<(u16, u16)>                            |
|  - tilt: [f32; 2]                                       |
+---------------------------------------------------------+
       |                                       |
       v                                       v
[Keyboard::key()]                      [Keyboard::state()]
  - Matches PhysicalKey                  - Computes analog vectors
  - Sets PadState bits                   - Packages into InputState
```
*Sources: `crates/zakuro/src/input.rs:8-106` [crates/zakuro/src/input.rs]()*

---

## 3. Gamepad Integration (`gamepad.rs`)

The `Gamepads` struct wraps the `gilrs` crate to manage game controller polling, hotplug events, deadzones, and mapping to 3DS inputs.

### Mechanics & Deadzones
- **Polling Loop**: `Gamepads::poll()` drains the `gilrs` event queue to log connections/disconnections and return freshly pressed buttons [crates/zakuro/src/gamepad.rs:32-46]().
- **Deadzones**: Analog stick values ignore inputs falling inside a `DEADZONE` threshold of `0.15` to mitigate stick drift [crates/zakuro/src/gamepad.rs:8-10, 77, 82]().
- **D-Pad & Axis Mapping**: Maps hat axes (`Axis::DPadX`/`Axis::DPadY`) and stick axes (`Axis::LeftStickX`/`Y`, `Axis::RightStickX`/`Y`) onto `InputState` buttons and circle/C-sticks [crates/zakuro/src/gamepad.rs:54-88]().

```
+---------------------------------------------------------+
|                   Gamepads [gamepad.rs]                 |
|  - gilrs: Option<Gilrs>                                 |
|  - buttons: PadButtons                                  |
+---------------------------------------------------------+
       |                                       |
       v                                       v
[Gamepads::poll()]                     [Gamepads::apply()]
  - Processes EventType                  - Applies DEADZONE (0.15)
  - Handles connect/disconnect           - Maps Axis values to InputState
```
*Sources: `crates/zakuro/src/gamepad.rs:12-89` [crates/zakuro/src/gamepad.rs]()*

---

## 4. Input Replay & Recording (`replay.rs`)

For regression testing and deterministic reproductions, input states can be serialized frame-by-frame using `Recorder` and replayed using `Replay`.

### Data Format
Recordings are plain-text line-oriented streams beginning with a base clock specification, followed by delta-compressed state changes:
```
clock 1234
0 f A 0.5 -1.0 10 20 0.25 -0.5 -0.75 1.0
```

- **`Recorder`**: Serializes modifications to `InputState` when changes occur, flushing writes directly to disk to prevent data loss on crashes [crates/zakuro-core/src/replay.rs:12-49]().
- **`Replay`**: Parses line tokens, gracefully handling legacy format migrations (e.g., older recordings lacking tilt or C-stick dimensions) [crates/zakuro-core/src/replay.rs:51-113]().

```
+-----------------------------------------------------------------+
|                      Recorder [replay.rs]                       |
|   - out: BufWriter<File>                                        |
|   - last: Option<InputState>                                    |
|   - frame: u64                                                  |
+-----------------------------------------------------------------+
          | (Writes frame changes conditionally)
          v
+-----------------------------------------------------------------+
|                       Replay [replay.rs]                        |
|   - clock: u64                                                  |
|   - changes: Vec<(u64, InputState)>                             |
|   - next: usize                                                 |
+-----------------------------------------------------------------+
```
*Sources: `crates/zakuro-core/src/replay.rs:12-113` [crates/zakuro-core/src/replay.rs]()*

---

## 5. HID Service & Shared Memory (`services/hid.rs`)

The `hid:USER` service (`crates/zakuro-core/src/services/hid.rs`) exposes button states, circle pad coordinates, touch screens, and accelerometer/gyroscope motion inputs to guest titles via a mapped shared memory block of size `0x2B0` bytes [crates/zakuro-core/src/services/hid.rs:1-9]().

### PadState Bitflags
Guest software reads button states mapped across a `u32` bitfield (`PadState`) [crates/zakuro-core/src/services/hid.rs:30-61]():

| Constant | Value | Description |
| :--- | :--- | :--- |
| `PadState::A` | `1 << 0` | A button |
| `PadState::B` | `1 << 1` | B button |
| `PadState::SELECT` | `1 << 2` | Select button |
| `PadState::START` | `1 << 3` | Start button |
| `PadState::RIGHT` | `1 << 4` | D-Pad Right |
| `PadState::LEFT` | `1 << 5` | D-Pad Left |
| `PadState::UP` | `1 << 6` | D-Pad Up |
| `PadState::DOWN` | `1 << 7` | D-Pad Down |
| `PadState::R` | `1 << 8` | R bumper |
| `PadState::L` | `1 << 9` | L bumper |
| `PadState::X` | `1 << 10` | X button |
| `PadState::Y` | `1 << 11` | Y button |
| `PadState::ZL` / `ZR` | `1 << 14` / `1 << 15` | New 3DS triggers |
| `PadState::C_STICK_*` | `1 << 24..=27` | C-Stick directions |
| `PadState::CIRCLE_*` | `1 << 28..=31` | Circle pad direction triggers |

```
+-----------------------------------------------------------------+
|                    hid::USER [services/hid.rs]                  |
|   - SHARED_MEMORY_SIZE = 0x2B0                                  |
|   - PadState (Button bitflags)                                  |
|   - InputState (Normalized analog/touch/tilt inputs)            |
+-----------------------------------------------------------------+
          |
          v (IPC Command Dispatch)
+-----------------------------------------------------------------+
|   - 0x000A: GetIPCHandles (Shared memory + 5 event handles)     |
|   - 0x0011..=0x0014: Accelerometer / Gyroscope toggles          |
|   - 0x0015: GetGyroscopeLowRawToDpsCoefficient (14.375)         |
+-----------------------------------------------------------------+
```
*Sources: `crates/zakuro-core/src/services/hid.rs:1-154` [crates/zakuro-core/src/services/hid.rs]()*

Sources:
- `crates/zakuro/src/input.rs` [crates/zakuro/src/input.rs]()
- `crates/zakuro/src/gamepad.rs` [crates/zakuro/src/gamepad.rs]()
- `crates/zakuro-core/src/replay.rs` [crates/zakuro-core/src/replay.rs]()
- `crates/zakuro-core/src/services/hid.rs` [crates/zakuro-core/src/services/hid.rs]()

---

# Page: Recompilation Workflow & Toolchains

# Recompilation Workflow & Toolchains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/zakuro-core/build.rs](crates/zakuro-core/build.rs)
- [crates/zakuro-core/src/mods.rs](crates/zakuro-core/src/mods.rs)
- [crates/zakuro-core/src/recompiled.rs](crates/zakuro-core/src/recompiled.rs)
- [crates/zakuro/build.rs](crates/zakuro/build.rs)
- [crates/zakuro/src/cli.rs](crates/zakuro/src/cli.rs)
- [crates/zakuro/src/main.rs](crates/zakuro/src/main.rs)
- [crates/zakuro/src/recompile.rs](crates/zakuro/src/recompile.rs)
- [crates/zakuro/src/zig.rs](crates/zakuro/src/zig.rs)
- [docs/screenshots/pokemon-y.png](docs/screenshots/pokemon-y.png)

</details>



Zakuro employs ahead-of-time (AOT) recompilation via `3dsrecomp` to translate Nintendo 3DS ARM11 application code into native host libraries. This pipeline bypasses the performance overhead of dynamic JIT translation during gameplay. This page details the background job scheduling and state lifecycle (`recompile.rs`), automatic C toolchain provisioning (`zig.rs`), code and mod change tracking (`mods.rs`), and runtime linkage and execution fallbacks (`recompiled.rs`).

---

## The Recompilation Job & Stage Pipeline

When a user initiates recompilation from the game library interface, Zakuro spawns an asynchronous background worker thread via `Job::start`. This isolates the heavy C code generation, compilation, and linking steps from the main emulation and rendering loops.

The compilation progress is tracked through the `Stage` enumeration, which maps directly to build events emitted by the underlying `recomp3ds` library.

```mermaid
graph TD
    A["Job::start"] --> B["Stage::Downloading"]
    B --> C["Stage::Generating"]
    C --> D["Stage::Compiling"]
    D --> E["Stage::Installing"]
    E --> F["Stage::Done"]
    C --> G["Stage::Failed"]
    D --> G
    E --> G

    sub: "Code Entities"
    A --> H["recompile::Job"]
    B --> I["zig::download"]
    D --> J["recompile::recompile"]
    E --> K["recomp3ds::build"]
```
*Diagram 1: Recompilation Pipeline bridging natural language stage definitions to code entities.*

Sources: `crates/zakuro/src/recompile.rs:66-119`

The `Job` struct maintains references to cancellation tokens and thread synchronization primitives, enabling safe background operation and user-requested aborts:

```rust
// Job structure representing an active or completed recompilation task
pub struct Job {
    pub program_id: u64,
    pub name: String,
    pub announced: bool,
    started: Instant,
    state: Arc<Mutex<State>>,
    cancel: Arc<AtomicBool>,
}
```
Sources: `crates/zakuro/src/recompile.rs:66-74`

The build process transitions through distinct stages defined by `Stage`:
* `Stage::Downloading(f32)`: Tracks network fetch completion percentages when acquiring a fallback compiler.
* `Stage::Generating`: Translates guest binaries into C source files.
* `Stage::Compiling { done, total }`: Tracks object file compilation throughput.
* `Stage::Installing`: Links the compiled shared library and places it into the target data directory.
* `Stage::Done` / `Stage::Failed(String)`: Terminal states indicating success or error conditions.

Sources: `crates/zakuro/src/recompile.rs:20-31`

---

## Toolchain Selection & Automatic Download

To compile generated C code, `3dsrecomp` requires a compatible C compiler (`gcc`, `clang`, or `zig cc`). If the host system lacks a native C compiler, Zakuro offers to automatically download and configure the Zig toolchain (`zig.rs`), which includes an embedded `cc` implementation requiring no manual installation.

```mermaid
graph TD
    A["Toolchain Selection"] --> B{"Native Compiler Available?"}
    B -- Yes --> C["Toolchain::Ready(Compiler)"]
    B -- No --> D{"Can Download Zig?"}
    D -- Yes --> E["Toolchain::Download(PathBuf)"]
    D -- No --> F["Compilation Failure"]
    E --> G["zig::download()"]
    G --> H["Fetch via curl/wget"]
    H --> I["Verify SHA-256 Archive"]
    I --> J["Unpack into tools_dir()"]
    J --> K["Compiler::new()"]

    sub: "Code Entities"
    C --> L["recompile::Toolchain"]
    E --> L
    G --> M["zig::download"]
    J --> N["zig::tools_dir"]
    K --> O["zig::installed"]
```
*Diagram 2: Toolchain resolution and automated Zig acquisition flow.*

Sources: `crates/zakuro/src/zig.rs:50-159`, `crates/zakuro/src/recompile.rs:14-18`

Tools are unpacked into an isolated directory resolved by `zig::tools_dir`:
* On Windows, this points to local application data: `%LOCALAPPDATA%\zakuro\tools`.
* On POSIX systems, this resides under the shared data directory (`data_dir/tools`).

The download routine queries community mirrors (`MIRRORS`) and `ziglang.org`, enforcing SHA-256 integrity verification against known release hashes for the host architecture before unpacking.

Sources: `crates/zakuro/src/zig.rs:28-159`

---

## Change Detection & Mod Integration

Game modifications, code patches (`.ips`, `.bps`), or updated binaries (`code.bin`) alter the guest execution surface. Zakuro's recompilation workflow intercepts these assets via `Changes::read` to ensure recompiled libraries align with the active modded state.

```rust
struct Changes {
    code: Option<Vec<u8>>,
    modules: Vec<(String, Vec<u8>)>,
}
```
Sources: `crates/zakuro/src/recompile.rs:165-171`

Mod integration relies on layout routines defined in `mods.rs`:
* `mods::code()` evaluates raw binaries, decompressing LZ77 payloads if required, and applies IPS/BPS patches over the base executable image.
* `mods::exheader()` parses replacement extended headers (`exheader.bin`) to validate text and data segment boundaries against the running title ID.
* `mods::lay()` overlays RomFS file replacements, additions, and removals onto virtual filesystem mounts.

If a game's code is modified after an initial recompilation without a rebuild, the affected execution paths gracefully fall back to the CPU interpreter, ensuring stability at the cost of execution speed.

Sources: `crates/zakuro-core/src/mods.rs:44-107`, `crates/zakuro/src/recompile.rs:151-163`

---

## Runtime Linkage & Execution Interop

Once built, the recompiled shared library (`.so` / `.dll`) is loaded dynamically via `recompiled::Library::open`. The library interacts with Zakuro's core emulation subsystems through a tightly defined ABI (`recomp_abi`).

```mermaid
graph TD
    A["System Loop"] --> B["recompiled::Library"]
    B --> C["recomp_abi::Context"]
    C --> D["Machine struct"]
    D --> E["zakuro_cpu::Cpu"]
    D --> F["zakuro_core::memory::Memory"]
    
    sub: "Host Callbacks"
    B -.-> G["Host struct"]
    G -.-> H["read8 / read32"]
    G -.-> I["write8 / write32"]
    G -.-> J["interpret"]
    G -.-> K["lookup"]
```
*Diagram 3: Runtime interaction between recompiled code blocks, host callbacks, and core emulation structures.*

Sources: `crates/zakuro-core/src/recompiled.rs:24-123`

### Execution Control & Stops

Execution cycles bounce between native recompiled functions and the emulator core through the `Stop` enum:
* `Stop::Svc(u32)`: Triggered when a Supervisor Call (SVC) is encountered. The CPU state advances past the trap.
* `Stop::Exit(Exit)`: Returned when an interpreter fallback instruction finishes executing an exit condition.
* `Stop::Left`: Triggered when the execution budget runs out or control branches into uncompiled memory regions, returning control to the main system loop.

Sources: `crates/zakuro-core/src/recompiled.rs:49-57`

### Host Callbacks

The recompiled library cannot directly access host memory layout or perform privileged instructions without mediation. It communicates with the emulator state via the static `HOST` callback table:

```rust
static HOST: Host = Host { 
    read8, read16, read32, 
    write8, write16, write32, 
    interpret, 
    lookup 
};
```
Sources: `crates/zakuro-core/src/recompiled.rs:122`

* Memory reads and writes (`read32`, `write32`, etc.) delegate directly to the underlying `Memory` page table structures.
* `interpret` handles uncompiled fallback instructions by synchronizing context registers (`load` / `store`), executing a single step through the ARM11 interpreter (`zakuro_cpu::Cpu::step`), and pushing state changes back to the execution context.
* `lookup` resolves target addresses dynamically when executing register-based indirect jumps.

Sources: `crates/zakuro-core/src/recompiled.rs:76-148`

---

Sources:
* `README.md`
* `crates/zakuro-core/src/recompiled.rs`
* `crates/zakuro/src/recompile.rs`
* `crates/zakuro/src/cli.rs`
* `crates/zakuro-core/src/mods.rs`
* `crates/zakuro/src/zig.rs`

---

# Page: Developer Tooling & CI

# Developer Tooling & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



The developer tooling and continuous integration (CI) infrastructure of Zakuro ensures code quality, cross-platform compatibility, and automated release distribution across Linux and Windows environments [.github/workflows/ci.yml:1-32] [.github/workflows/release.yml:1-65]. 

This is a parent page. For detailed technical guides, see the following child pages:
- [Debug Examples & Tracing Tools](#8.1) — Detailed overview of `zakuro-core` examples (`boot`, `trace`, `watch`, `probe`, `dump_archive`) and tracing mechanics.
- [CI, Release & Build Scripts](#8.2) — In-depth breakdown of GitHub Actions workflows, `build.rs` compilation scripts, shader compilation pipelines, and binary packaging.

---

## 8.1. Debug Examples & Tracing Tools

Zakuro provides specialized debugging examples and tracing binaries within `zakuro-core` to inspect emulation health, trace SVC calls, watch memory regions, probe hardware state, and dump container archives. These utilities help developers isolate regressions, analyze guest code behavior, and record trace logs without launching the full graphical frontend.

For details, see [Debug Examples & Tracing Tools](#8.1).

Sources: 
*(None cited directly in this section overview)*

---

## 8.2. CI, Release & Build Scripts

Continuous integration and automated releases are driven by GitHub Actions workflows defined in `.github/workflows/` [.github/workflows/ci.yml:1-32] [.github/workflows/release.yml:1-65]. The CI pipeline validates PRs and pushes by building and testing the entire workspace across `ubuntu-latest` and `windows-latest` runners [.github/workflows/ci.yml:10-14]. It installs necessary Linux system dependencies (such as ALSA development libraries and fonts for test rendering) and utilizes caching via `Swatinem/rust-cache` [.github/workflows/ci.yml:17-23].

The release workflow (`.github/workflows/release.yml`) triggers on semantic version tags (`v*`) or manual dispatch, cross-compiling release binaries, packing them into platform-specific archives (`zakuro-windows-x86_64.zip` and `zakuro-linux-x86_64.tar.gz`), and publishing them as GitHub releases with auto-generated notes [.github/workflows/release.yml:1-65].

```mermaid
graph TD
    PR["Pull Request / Push"] --> CI[.github/workflows/ci.yml]
    CI --> BuildTest["cargo build --release --workspace & cargo test"]
    Tag["Version Tag v*"] --> Release[.github/workflows/release.yml]
    Release --> Pack["Compress-Archive / tar czf"]
    Pack --> Publish["GitHub Release Publish"]

    sub: "Code Entities"
    CI -.->|Runs on| OS[ubuntu-latest / windows-latest]
    Release -.->|Builds| Bin[zakuro.exe / zakuro binary]
```
*Figure 8.1: CI and Release Workflow Pipelines.*

For details, see [CI, Release & Build Scripts](#8.2).

Sources:
- [.github/workflows/ci.yml:1-31]()
- [.github/workflows/release.yml:1-64]()

---

# Page: Debug Examples & Tracing Tools

# Debug Examples & Tracing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-core/examples/boot.rs](crates/zakuro-core/examples/boot.rs)
- [crates/zakuro-core/examples/dump_archive.rs](crates/zakuro-core/examples/dump_archive.rs)
- [crates/zakuro-core/examples/probe.rs](crates/zakuro-core/examples/probe.rs)
- [crates/zakuro-core/examples/trace.rs](crates/zakuro-core/examples/trace.rs)
- [crates/zakuro-core/examples/watch.rs](crates/zakuro-core/examples/watch.rs)

</details>



`zakuro-core` includes a set of standalone command-line diagnostic utilities located in `crates/zakuro-core/examples/`. These utilities serve as testbeds, execution tracers, memory monitors, and structure validators for debugging the emulator core without launching the full `zakuro` graphical frontend.

---

### 1. The Boot and Execution Harness (`boot.rs`)

The `boot` example loads a Nintendo 3DS ROM and runs it for a specified number of frames, acting as a headless integration harness. It exposes extensive configuration options through environment variables (such as `ZAKURO_NEW3DS`, `ZAKURO_RECOMPILED`, `ZAKURO_RASTERIZER`, and `ZAKURO_ROOM`) [crates/zakuro-core/examples/boot.rs:18-67].

The script parses environment settings into a `zakuro_core::Config` struct [crates/zakuro-core/examples/boot.rs:18-67], invokes `zakuro_core::loader::load` [crates/zakuro-core/examples/boot.rs:77], configures builtin enhancements and cheat flags [crates/zakuro-core/examples/boot.rs:89-96], optionally attaches local wireless networking rooms [crates/zakuro-core/examples/boot.rs:99-117], and feeds a mock camera image if provided [crates/zakuro-core/examples/boot.rs:121-126].

```mermaid
graph TD
    Env["EnvironmentVariables"] --> Config["zakuro_core::Config"]
    Config --> Loader["zakuro_core::loader::load"]
    RomPath["ROM Path Argument"] --> Loader
    Loader --> System["zakuro_core::System"]
    System --> Cheats["system.cheats"]
    System --> Room["zakuro_core::room::Connection"]
```
*Sources: [crates/zakuro-core/examples/boot.rs:18-126]*

---

### 2. Instruction and Fault Tracing (`trace.rs`)

The `trace` example executes a ROM instruction-by-instruction while maintaining a rolling history buffer of recent program counters (`pc`) and execution states [crates/zakuro-core/examples/trace.rs:24-33]. It is designed to catch unhandled memory faults, unmapped execution jumps, and fatal emulator aborts.

#### Core Loop Mechanism
1. Records the current `pc` and `thumb` instruction set mode into a `VecDeque` of length `HISTORY` (`48` entries) [crates/zakuro-core/examples/trace.rs:7,24-33].
2. Steps the system forward via `system.step(None)` [crates/zakuro-core/examples/trace.rs:35].
3. Validates that the new `pc` resides within a valid memory mapping using `system.memory.mapping_at(pc)` [crates/zakuro-core/examples/trace.rs:45].
4. Inspects memory fault summaries (`system.memory.fault_summary()`) to detect unauthorized or unmapped data accesses [crates/zakuro-core/examples/trace.rs:57-72].

If an anomaly occurs, `trace.rs` dumps the recent instruction trace history, CPU register file state, and active memory layout [crates/zakuro-core/examples/trace.rs:79-95].

*Sources: [crates/zakuro-core/examples/trace.rs:1-96]*

---

### 3. Memory Watchpoints (`watch.rs`)

The `watch` utility monitors specific memory addresses or address ranges for modification during execution [crates/zakuro-core/examples/watch.rs:16-26]. 

Arguments are provided as hexadecimal addresses or ranges (e.g., `0x100000:16` for 16 words starting at `0x100000`) [crates/zakuro-core/examples/watch.rs:18-26]. The tool reads initial values using `system.memory.read32(addr)` [crates/zakuro-core/examples/watch.rs:34-37] and evaluates changes on every execution cycle step.

```mermaid
graph TD
    Step["zakuro_core::System::step"] --> Read["zakuro_cpu::Bus::read32"]
    Read --> Compare["Compare with previous value"]
    Compare -->|Value Mismatch| Log["Print thread name, PC, and cycle tick"]
    Log --> Update["Update previous buffer value"]
```
*Sources: [crates/zakuro-core/examples/watch.rs:49-75]*

---

### 4. Memory Probing and Archive Inspection (`probe.rs` & `dump_archive.rs`)

#### Memory Probing (`probe.rs`)
`probe.rs` loads a ROM image and dumps the entire virtual memory map [crates/zakuro-core/examples/probe.rs:1-10]. It iterates through `system.memory.mappings()` to print base addresses, sizes, physical addresses, permissions, and memory states [crates/zakuro-core/examples/probe.rs:6-8], and verifies read accessibility at specific test vectors using `system.memory.is_readable()` [crates/zakuro-core/examples/probe.rs:9].

#### System Archive Inspection (`dump_archive.rs`)
`dump_archive.rs` inspects the system archives region manifest (`zakuro_core::services::system_archives::region_manifest()`) [crates/zakuro-core/examples/dump_archive.rs:2]. It parses little-endian header fields to output structural offsets for directory hashes, metadata, file hashes, file metadata, and file data chunks [crates/zakuro-core/examples/dump_archive.rs:3-10].

*Sources: [crates/zakuro-core/examples/probe.rs:1-10], [crates/zakuro-core/examples/dump_archive.rs:1-15]*

---

# Page: CI, Release & Build Scripts

# CI, Release & Build Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [crates/zakuro-core/build.rs](crates/zakuro-core/build.rs)
- [crates/zakuro-core/src/recompiled.rs](crates/zakuro-core/src/recompiled.rs)
- [crates/zakuro/build.rs](crates/zakuro/build.rs)
- [crates/zakuro/src/cli.rs](crates/zakuro/src/cli.rs)
- [crates/zakuro/src/main.rs](crates/zakuro/src/main.rs)

</details>



This page details the continuous integration (CI) workflows, release pipelines, build-time configurations, and platform-specific link scripts for Zakuro. The project utilizes GitHub Actions for automated testing across Linux and Windows, build-time adjustments via Cargo `build.rs` scripts for stack allocation, and automated GitHub Release generation.

---

## 1. Purpose and Scope

The build and deployment infrastructure ensures that Zakuro compiles cleanly, runs regression tests across target operating systems, configures platform-specific constraints (such as thread stack sizes on Windows), and packages release artifacts (`zakuro-windows-x86_64.zip` and `zakuro-linux-x86_64.tar.gz`) for end users [.github/workflows/ci.yml:1-31](), [.github/workflows/release.yml:1-64](), [crates/zakuro/build.rs:1-13]().

---

## 2. GitHub Actions Workflows

### Continuous Integration (`ci.yml`)

The CI workflow triggers on every push and pull request [.github/workflows/ci.yml:4-7](). It runs a matrix build targeting both `ubuntu-latest` and `windows-latest` [.github/workflows/ci.yml:10-14]().

- **Linux Prerequisites**: Installs ALSA development headers (`libasound2-dev`), udev headers (`libudev-dev`), pkg-config, and CJK fonts for text-rendering tests [.github/workflows/ci.yml:17-22]().
- **Caching**: Utilizes `Swatinem/rust-cache@v2` to speed up compilation [.github/workflows/ci.yml:23]().
- **Build & Test**: Executes release workspace compilation and runs the workspace test suite [.github/workflows/ci.yml:24-25]().
- **Artifact Preservation**: Archives the Windows binary `target/release/zakuro.exe` as an artifact (`zakuro-windows`) for pull requests and pushes [.github/workflows/ci.yml:26-31]().

Sources: [.github/workflows/ci.yml:1-31]()

### Release Workflow (`release.yml`)

The Release workflow triggers automatically on version tags matching `v*` or manually via `workflow_dispatch` with a specified tag [.github/workflows/release.yml:4-13]().

- **Cross-Platform Matrix**: Builds releases for Windows (`zakuro-windows-x86_64.zip`) and Linux (`zakuro-linux-x86_64.tar.gz`) [.github/workflows/release.yml:19-25]().
- **Packaging Steps**:
  - Compiles with locked dependencies: `cargo build --release --locked -p zakuro` [.github/workflows/release.yml:34]().
  - Packs files including `README.md` and `LICENSE` using PowerShell's `Compress-Archive` on Windows and `tar czf` on Linux [.github/workflows/release.yml:35-40]().
- **Publishing Stage**: Downloads all built artifacts, generates platform-specific release notes detailing runtime prerequisites (e.g., ALSA libraries on Linux, Zig or C compiler requirements for AOT recompilation), and publishes a GitHub release via the `gh release create` CLI tool [.github/workflows/release.yml:46-64]().

Sources: [.github/workflows/release.yml:1-64]()

```mermaid
title "GitHub Actions Release Data Flow"
graph TD
    A["Push Tag v* / Dispatch"] --> B["Matrix Build job"]
    B --> C["ubuntu-latest: zakuro-linux-x86_64.tar.gz"]
    B --> D["windows-latest: zakuro-windows-x86_64.zip"]
    C --> E["release job"]
    D --> E
    E --> F["GitHub Release with Notes"]

    subgraph "Files"
        C & D --> G["README.md & LICENSE"]
    end
```
Sources: [.github/workflows/release.yml:1-64]()

---

## 3. Cargo Build Scripts (`build.rs`)

Windows defaults to a 1 MiB thread stack size, which is insufficient for the main execution thread running the game loop, kernel, and nested interpreter/recompiled call stacks. Linux typically defaults to 8 MiB. Zakuro uses Cargo build scripts (`build.rs`) to instruct the linker to expand the stack size to 8 MiB on Windows binaries and examples [crates/zakuro/build.rs:1-13](), [crates/zakuro-core/build.rs:1-14]().

### Stack Size Linker Arguments

The build scripts inspect `CARGO_CFG_TARGET_FAMILY` for `"windows"` [crates/zakuro/build.rs:5-6]() and inject flags based on the target environment (`msvc` vs GNU toolchains):

- **MSVC**: Outputs `cargo:rustc-link-arg-bins=/STACK:8388608` (or `cargo:rustc-link-arg-examples`) [crates/zakuro/build.rs:9](), [crates/zakuro-core/build.rs:10]().
- **GNU / MinGW**: Outputs `cargo:rustc-link-arg-bins=-Wl,--stack,8388608` [crates/zakuro/build.rs:10](), [crates/zakuro-core/build.rs:11]().

```mermaid
title "Build Script Stack Configuration"
graph TD
    A["cargo build"] --> B["crates/zakuro/build.rs"]
    B --> C{{"CARGO_CFG_TARGET_FAMILY == windows?"}}
    C -->|Yes| D{{"CARGO_CFG_TARGET_ENV"}}
    D -->|msvc| E["print cargo:rustc-link-arg-bins=/STACK:8388608"]
    D -->|gnu / other| F["print cargo:rustc-link-arg-bins=-Wl,--stack,8388608"]
    C -->|No| G["No extra link flags needed"]
```
Sources: [crates/zakuro/build.rs:1-13](), [crates/zakuro-core/build.rs:1-14]()

---

## 4. Code Entity Mapping & Summary

| Component | Entity / File Path | Role |
| :--- | :--- | :--- |
| **CI Workflow** | `.github/workflows/ci.yml` [.github/workflows/ci.yml:1-31]() | Matrix test suite runner for Linux and Windows |
| **Release Workflow** | `.github/workflows/release.yml` [.github/workflows/release.yml:1-64]() | Tag-triggered packaging and GitHub Release publisher |
| **Frontend Build Config** | `crates/zakuro/build.rs` [crates/zakuro/build.rs:1-13]() | Windows 8 MiB stack size linker configuration for binaries |
| **Core Examples Build Config** | `crates/zakuro-core/build.rs` [crates/zakuro-core/build.rs:1-14]() | Windows 8 MiB stack size linker configuration for examples |

Sources: [.github/workflows/ci.yml:1-31](), [.github/workflows/release.yml:1-64](), [crates/zakuro/build.rs:1-13](), [crates/zakuro-core/build.rs:1-14]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/game-report.yml](.github/ISSUE_TEMPLATE/game-report.yml)
- [.gitignore](.gitignore)
- [COMPATIBILITY.md](COMPATIBILITY.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [LICENSE](LICENSE)
- [crates/zakuro-common/Cargo.toml](crates/zakuro-common/Cargo.toml)
- [crates/zakuro-common/src/bits.rs](crates/zakuro-common/src/bits.rs)
- [crates/zakuro-common/src/lib.rs](crates/zakuro-common/src/lib.rs)
- [crates/zakuro-common/src/result.rs](crates/zakuro-common/src/result.rs)
- [crates/zakuro-core/src/kernel/mod.rs](crates/zakuro-core/src/kernel/mod.rs)
- [crates/zakuro-core/src/kernel/svc.rs](crates/zakuro-core/src/kernel/svc.rs)
- [crates/zakuro-core/src/kernel/sync.rs](crates/zakuro-core/src/kernel/sync.rs)
- [crates/zakuro-core/src/kernel/thread.rs](crates/zakuro-core/src/kernel/thread.rs)
- [crates/zakuro-gpu/src/lib.rs](crates/zakuro-gpu/src/lib.rs)

</details>



## Purpose and Scope
This page provides comprehensive technical definitions for Nintendo 3DS hardware terminology, general emulator jargon, and Zakuro-specific implementation terms. Each entry covers its functional role, architectural significance, and precise Rust code pointers within the Zakuro workspace.

---

## Core Jargon & Architectural Terms

### High-Level Emulation (HLE)
An emulation strategy where operating system services, kernel primitives, and high-level application binary interfaces (ABIs) are intercepted and re-implemented in host code (Rust) rather than emulating raw underlying hardware coprocessors or low-level firmware instructions. In Zakuro, kernel supervisor calls are handled directly by dispatch routines in `crates/zakuro-core/src/kernel/svc.rs:34-109` [crates/zakuro-core/src/kernel/svc.rs:34-109]().

### Supervisor Calls (SVC)
Kernel entry points invoked by userland applications via ARM software interrupts (`svc` instructions). Zakuro decodes and executes these calls inside `dispatch`, handling memory operations, thread lifecycle, and synchronization primitives.
- **Code Pointer:** `crates/zakuro-core/src/kernel/svc.rs:34-109` [crates/zakuro-core/src/kernel/svc.rs:34-109]()

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        SVCTerm["Supervisor Call / SVC"]
    end
    subgraph CodeSpace["Code Entity Space"]
        SVCDispatch["zakuro_core::kernel::svc::dispatch"]
    end
    SVCTerm --> SVCDispatch
```
*Sources: crates/zakuro-core/src/kernel/svc.rs:34-109*

### PICA200
The 3DS custom mobile graphics processor architecture. Zakuro implements its command processor, register files, and execution units inside `zakuro-gpu`. The central GPU state machine is managed by the `Gpu` struct.
- **Code Pointer:** `crates/zakuro-gpu/src/lib.rs:140-178` [crates/zakuro-gpu/src/lib.rs:140-178]()

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        GPUEngine["PICA200 GPU Engine"]
        GPUMem["GPU Memory Interface"]
        FBConfig["Framebuffer Configuration"]
    end
    subgraph CodeSpace["Code Entity Space"]
        GPUStruct["zakuro_gpu::Gpu"]
        GPUMemTrait["zakuro_gpu::GpuMemory"]
        FBConfigStruct["zakuro_gpu::FramebufferConfig"]
    end
    GPUEngine --> GPUStruct
    GPUMem --> GPUMemTrait
    FBConfig --> FBConfigStruct
```
*Sources: crates/zakuro-gpu/src/lib.rs:31-108, crates/zakuro-gpu/src/lib.rs:140-178*

### GSP (Graphics Signal Processor)
The system service module responsible for mediating communication between applications and the PICA200 GPU, managing command lists, and handling display interrupts.

### TEV (Texture Environment)
The fixed-function fragment blending and combining unit of the PICA200, which configures multi-stage texture operations, color combiners, and environment variables.

---

## Formats & Filesystem Concepts

### NCCH (Nintendo Cartridge Container Header)
The standard container format for 3DS executable binaries and game partitions, encapsulating the ExeFS, RomFS, and banner data.

### ExeFS (Executable Filesystem)
A sub-partition within an NCCH container containing executable code segments (`code.bin`), system headers (`exheader.bin`), and symbol/relocation files.

### RomFS (Read-Only Filesystem)
A hierarchical read-only filesystem container embedded within 3DS titles used to distribute game assets, textures, models, and audio files.

### ExHeader (Extended Header)
A 1KB binary header inside the ExeFS containing process security signatures, dependency lists, system service access permissions, and memory/stack layout rules.

### CRO (Code Relocation Object)
Dynamically loadable module format used by 3DS titles for modular libraries and plugin architectures loaded at runtime via `ldr:ro` services.

---

## Memory & System Architecture

### FCRAM (Fast Compressed RAM)
The primary 128MB (or 256MB on New 3DS) system RAM pool accessible by both the ARM11 CPU cores and the PICA200 GPU via physical memory mappings (`FCRAM_PADDR`).

### TLS (Thread Local Storage)
A 4KB per-thread memory region mapped at a fixed virtual address space (`TLS_AREA_VADDR`) storing thread-specific execution data, IPC command buffers, and synchronization parameters.
- **Code Pointer:** `crates/zakuro-core/src/kernel/thread.rs:26-34` [crates/zakuro-core/src/kernel/thread.rs:26-34]()

### Address Arbiter
The 3DS kernel's native futex-equivalent synchronization primitive, allowing threads to sleep conditionally on a shared virtual memory address (`VAddr`) and wake upon specific write operations.
- **Code Pointer:** `crates/zakuro-core/src/kernel/sync.rs:83-90` [crates/zakuro-core/src/kernel/sync.rs:83-90]()

### Morton Order
A space-filling Z-order curve swizzling algorithm utilized by the PICA200 texture subsystem to optimize cache locality during hardware rasterization and texture sampling.

### Display Transfer
A hardware graphics operation that copies pixel data from one region of memory to another while performing optional color format conversions (e.g., RGB565 to RGBA8) and vertical/horizontal mirroring.

---

## Recompilation & Execution

### AOT Recompilation (Ahead-Of-Time Recompilation)
A performance optimization pipeline where guest ARM11 machine code is translated ahead-of-time into native host code (via `3dsrecomp`) rather than relying purely on instruction interpretation.

### Linked
The status of a recompiled module successfully bound to Zakuro's runtime execution environment through the `recomp-abi` interface, allowing native host execution speeds.

### Job / Stage
The modular workflow pipeline phases utilized by the frontend recompiler manager to track source modifications, toolchain execution, and binary hot-swapping.
- **Code Pointer:** `Cargo.toml:30` [Cargo.toml:30]()

---

## Graphics & Rendering Enhancements

### Interpolation Jumps
Metrics and detection helpers used by the frame interpolation engine to recognize frame pacing irregularities and smoothly interpolate uniform frame timings.
- **Code Pointer:** `crates/zakuro-gpu/src/lib.rs:175-176` [crates/zakuro-gpu/src/lib.rs:175-176]()

### Twins / Surfaces
Internal abstractions within the Vulkan hardware rasterizer backend representing synchronized GPU resources, framebuffers, and multi-buffered frame twins.
- **Code Pointer:** `crates/zakuro-gpu/src/lib.rs:25` [crates/zakuro-gpu/src/lib.rs:25]()

### Enhancements
Built-in application patches, tweaks, and speedups applied dynamically at runtime to alter game behaviors or unlock higher frame rates.

### Texture Pack
User-supplied directory structures containing high-resolution replacement image assets mapped to original game texture hashes by the texture subsystem.

---

## Multiplayer & Miscellaneous

### Download Play (DLP)
The 3DS local wireless feature allowing a host console to transmit mini-games or temporary client payloads to un-owned guest systems over wireless channels.

### UDS (Local Wireless / User Datagram Service)
The system service implementing local ad-hoc Wi-Fi multiplayer communication protocols between multiple 3DS systems.

### Room
A logical multiplayer networking connection session container grouping connected peers together in a virtual lobby or network match.

### Title ID
A unique 64-bit identifier assigned to every 3DS application, update, and system title, used for compatibility tracking, configuration persistence, and save data directory isolation.
- **Code Pointer:** `COMPATIBILITY.md:13-49` [COMPATIBILITY.md:13-49]()

---
*Sources: Cargo.toml:30, COMPATIBILITY.md:13-49, crates/zakuro-common/src/lib.rs:9-12, crates/zakuro-core/src/kernel/sync.rs:83-90, crates/zakuro-core/src/kernel/thread.rs:26-34, crates/zakuro-core/src/kernel/svc.rs:34-109, crates/zakuro-gpu/src/lib.rs:25, crates/zakuro-gpu/src/lib.rs:31-108, crates/zakuro-gpu/src/lib.rs:140-178, crates/zakuro-gpu/src/lib.rs:175-176*