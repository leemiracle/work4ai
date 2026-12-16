<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-desktop · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [apps/docs/public/desktop/diagrams/architecture/index.html](apps/docs/public/desktop/diagrams/architecture/index.html)
- [docs/install.md](docs/install.md)
- [npm/package.json](npm/package.json)
- [scripts/checkout-release-source.sh](scripts/checkout-release-source.sh)
- [skills/agent-desktop-ffi/references/build-and-link.md](skills/agent-desktop-ffi/references/build-and-link.md)
- [tests/native-install/homebrew.sh](tests/native-install/homebrew.sh)
- [tests/release/prepare.test.js](tests/release/prepare.test.js)

</details>



## Purpose and Scope

`agent-desktop` is a native Rust command-line interface (CLI) and C Foreign Function Interface (FFI) library designed to let AI agents observe and operate desktop applications through native operating system accessibility trees [README.md:1-3] [CONTRIBUTING.md:3]. It abstracts macOS (Accessibility AX), Windows (UI Automation UIA), and Linux (AT-SPI) into a unified JSON-based query and action contract [README.md:14] [AGENTS.md:87-91]. 

This wiki page provides a high-level architectural overview of the repository, its directory layout, and its core subsystems. For detailed technical specifications, refer to the child pages linked below.

- **Getting Started & Installation:** For package managers, native binaries, permissions setup, and initial workflows, see [Getting Started & Installation](#1.1).
- **Core Concepts:** For snapshots, element references (`RefStore`), skeleton views, surfaces, sessions, and JSON envelopes, see [Core Concepts](#1.2).
- **Contributing & Engineering Standards:** For Cargo workspace scoping (`HOST_PKGS`), layering rules, MSRV, and pre-commit requirements, see [Contributing & Engineering Standards](#1.3).

Sources: [README.md:1-15](), [CONTRIBUTING.md:3-10](), [AGENTS.md:87-95]()

---

## High-Level Architecture

The system relies on a platform-agnostic core crate (`agent-desktop-core`) that defines the abstract `PlatformAdapter` trait and data models [AGENTS.md:87]. Platform-specific crates implement this trait using native OS APIs: macOS uses CoreAccessibility (`agent-desktop-macos`), Windows uses UI Automation (`agent-desktop-windows`), and Linux uses AT-SPI (`agent-desktop-linux`) [AGENTS.md:89-91]. The CLI binary (`src/`) and the FFI library (`crates/ffi/`) wire these adapters together into executable interfaces [AGENTS.md:105].

```mermaid
graph TD
    User[""AI Agent / CLI User""] --> CLI[""Binary entrypoint src/""]
    User --> FFI[""C FFI library crates/ffi/""]
    CLI --> Core[""agent-desktop-core crates/core/""]
    FFI --> Core
    Core --> Adapter[""PlatformAdapter trait crates/core/src/adapter/""]
    Adapter --> Mac[""agent-desktop-macos crates/macos/""]
    Adapter --> Win[""agent-desktop-windows crates/windows/""]
    Adapter --> Lin[""agent-desktop-linux crates/linux/""]
```
Sources: [AGENTS.md:87-105](), [Cargo.toml:1-3]()

---

## Repository Layout and Workspace Structure

The repository is structured as a Cargo workspace containing the core engine, platform adapters, binary interface, FFI bindings, and documentation tools [Cargo.toml:1-4] [AGENTS.md:87-99]. 

```mermaid
graph LR
    Root[""Cargo.toml workspace""] --> Core[""crates/core (agent-desktop-core)""]
    Root --> Macos[""crates/macos (agent-desktop-macos)""]
    Root --> Windows[""crates/windows (agent-desktop-windows)""]
    Root --> Linux[""crates/linux (agent-desktop-linux)""]
    Root --> Ffi[""crates/ffi (agent-desktop-ffi)""]
    Root --> Bin[""src/ (agent-desktop CLI)""]
```
Sources: [Cargo.toml:1-4](), [AGENTS.md:87-95]()

The key workspace directories and their responsibilities include:
- `crates/core/`: Platform-agnostic domain logic, commands, reference tracking, and the `PlatformAdapter` trait definition [AGENTS.md:87].
- `crates/macos/`: macOS native implementation utilizing the Accessibility (AX) framework [AGENTS.md:89].
- `crates/windows/`: Windows implementation utilizing UI Automation (UIA) [AGENTS.md:90].
- `crates/linux/`: Linux implementation utilizing AT-SPI and D-Bus [AGENTS.md:91].
- `crates/ffi/`: C ABI dynamic library (`cdylib`) and generated header `include/agent_desktop.h` [AGENTS.md:92].
- `src/`: Binary application source, argument routing (`cli/`), dispatch logic, and private command host processes [AGENTS.md:93].
- `skills/`: Embedded agent skills and command references [AGENTS.md:95].

Sources: [Cargo.toml:1-4](), [AGENTS.md:87-95]()

---

## Child Pages & Detailed Topics

For deeper technical dives into specific areas of the codebase, navigate to the following child pages:

- **1.1. Getting Started & Installation** — Covers global npm installation, package verification, release archives, permission setup on macOS/Windows/Linux, and the initial snapshot/click workflow [README.md:20-41] [docs/install.md:1-79].
- **1.2. Core Concepts** — Covers snapshot structures, `RefStore` reference mechanics, element drill-down, sessions, error recovery, and JSON envelope contracts [README.md:44-109].
- **1.3. Contributing & Engineering Standards** — Covers `HOST_PKGS` cargo scoping arrays, pre-commit hooks, file-size limits, the 1.89 MSRV policy, and strict dependency inversion rules between core and platform crates [CONTRIBUTING.md:19-112] [AGENTS.md:101-105].

Sources: [README.md:20-109](), [CONTRIBUTING.md:19-112](), [docs/install.md:1-79](), [AGENTS.md:101-105]()

---

