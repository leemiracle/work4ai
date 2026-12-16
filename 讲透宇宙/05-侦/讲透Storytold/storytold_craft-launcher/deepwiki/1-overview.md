<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/craft-launcher · page 1 Overview · fetched 2026-11-16 -->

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

