# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [RELEASE.md](RELEASE.md)
- [cliff.toml](cliff.toml)
- [website/src/components/Video.astro](website/src/components/Video.astro)

</details>



**Binsider** is a terminal-based "Swiss army knife for reverse engineers" designed for analyzing ELF (Executable and Linkable Format) binary files. It provides comprehensive analysis capabilities including static analysis, dynamic analysis, string extraction, and hexdump functionality, all within a user-friendly Terminal User Interface (TUI) [README.md:9-35]().

This document provides a high-level overview of Binsider's architecture, features, and components. For detailed installation instructions, see [Installation Guide](#1.2). For usage information, see [Usage Guide](#1.3).

## Purpose and Core Functionality

Binsider integrates the functionality of several standard Unix utilities into a single, cohesive TUI application:

*   **General Analysis**: Retrieves file metadata, ownership, and permissions (similar to `stat(1)`) and identifies linked shared libraries (similar to `ldd(1)`) [README.md:66-72]().
*   **Static Analysis**: Analyzes the ELF layout, including sections, segments, symbols, and relocations [README.md:74-80]().
*   **Dynamic Analysis**: Traces system calls, signals, and execution flow (similar to `strace(1)`) [README.md:82-88]().
*   **String Extraction**: Discovers URLs, passwords, and sensitive information within the binary (similar to `strings(1)`) [README.md:90-96]().
*   **Hexdump**: Provides a structured dashboard for analyzing raw binary content [README.md:98-104]().

Sources: [README.md:34-104](), [Cargo.toml:2-11]()

## System Architecture

Binsider follows a layered architecture that separates the user interface from the analysis engine and data structures.

### High-Level Component Interaction
The diagram below maps system components to their primary implementation files.

```mermaid
graph TD
    subgraph "User Interface Layer (ratatui)"
        TUI["Tui (src/tui/mod.rs)"]
        State["State (src/tui/state.rs)"]
        EventHandler["EventHandler (src/tui/event.rs)"]
        UIWidgets["UI Rendering (src/tui/ui.rs)"]
    end
    
    subgraph "Analysis Core"
        Analyzer["Analyzer (src/app.rs)"]
        ElfParser["ELF Parser (src/elf/mod.rs)"]
        Hexdump["Hexdump (via heh)"]
        Tracer["Tracer (src/tracer.rs)"]
    end
    
    subgraph "Data Layer"
        FileInfo["FileInfo (src/file.rs)"]
        ElfStruct["Elf (src/elf/mod.rs)"]
    end

    User -->|"Interacts"| TUI
    TUI -->|"Renders"| UIWidgets
    TUI -->|"Updates"| State
    EventHandler -->|"Dispatches Events"| State
    State -->|"Orchestrates"| Analyzer
    
    Analyzer -->|"Parses"| ElfParser
    Analyzer -->|"Traces"| Tracer
    Analyzer -->|"Reads Metadata"| FileInfo
    ElfParser -->|"Populates"| ElfStruct
```
Sources: [Cargo.toml:26-52](), [README.md:35](), [CHANGELOG.md:49-50]()

### Data Flow and Analysis Pipeline

The following diagram illustrates how a binary file is processed and represented in the `State` entity.

```mermaid
flowchart LR
    Binary["Binary File"] --> FileInfo["FileInfo (src/file.rs)"]
    FileInfo --> Analyzer["Analyzer (src/app.rs)"]
    
    subgraph "Analysis Engines"
        Analyzer --> Elf["Elf (src/elf/mod.rs)"]
        Analyzer --> Strings["rust-strings"]
        Analyzer --> Ldd["lddtree"]
        Analyzer --> Trace["Tracer (src/tracer.rs)"]
    end
    
    Elf --> State["State (src/tui/state.rs)"]
    Strings --> State
    Ldd --> State
    Trace --> State
    
    State --> TUI["Tui (src/tui/mod.rs)"]
    TUI --> UI["Terminal Display"]
```
Sources: [Cargo.toml:26-52](), [README.md:35-104]()

## Core Components

### Terminal User Interface (TUI)
Built on the `ratatui` library, the TUI provides an interactive, tab-based interface. It handles complex layouts, including a logo animation and a detail popup for in-depth inspection.
*   **For details, see [Architecture Overview](#1.1)**.

### Analyzer System
The `Analyzer` struct in `src/app.rs` is the central coordinator. It manages the lifecycle of analysis tasks, including asynchronous string extraction and conditional system call tracing.
*   **For details, see [Architecture Overview](#1.1)**.

### ELF Parsing
Binsider includes a custom ELF parsing module that decomposes binaries into readable structures such as `FileHeaders`, `ProgramHeaders`, `SectionHeaders`, and `Symbols`.
*   **For details, see [Architecture Overview](#1.1)**.

### Dynamic Analysis (Tracer)
When the `dynamic-analysis` feature is enabled (default), Binsider utilizes the `lurk-cli` crate and `ptrace` via `nix` to monitor program execution.
*   **For details, see [Usage Guide](#1.3)**.

## Technology Stack

Binsider is implemented in Rust (MSRV 1.88.0) and utilizes the following key dependencies:

| Category | Library | Purpose |
| :--- | :--- | :--- |
| **TUI** | `ratatui` | Terminal rendering engine [Cargo.toml:27]() |
| **CLI** | `clap` | Command-line argument parsing [Cargo.toml:28]() |
| **ELF** | `elf` | Core ELF structure parsing [Cargo.toml:30]() |
| **Hex** | `heh` | Terminal hexdump viewer [Cargo.toml:32]() |
| **Tracing** | `lurk-cli` | Dynamic analysis / syscall tracing [Cargo.toml:37]() |
| **Strings** | `rust-strings` | Printable string extraction [Cargo.toml:31]() |
| **Deps** | `lddtree` | Shared library dependency trees [Cargo.toml:50]() |

Sources: [Cargo.toml:13-52]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [src/app.rs](src/app.rs)
- [src/lib.rs](src/lib.rs)

</details>



This document provides a high-level architectural overview of **binsider**, a terminal-based ELF binary analysis tool. It describes the main components, their interactions, and the overall system architecture based on the project's design patterns.

## Core Architecture

Binsider follows a layered architecture with clear separation of concerns between the user interface, analysis components, and data representation. The system is designed around an event-driven pattern using an asynchronous event loop to handle UI rendering and background analysis tasks.

Title: System Component Interaction
```mermaid
graph TD
    subgraph "User Interface Layer"
        TUI["Tui [src/tui/mod.rs]"]
        State["State [src/tui/state.rs]"]
        EventHandler["EventHandler [src/tui/event.rs]"]
    end
    
    subgraph "Analysis Core"
        Analyzer["Analyzer [src/app.rs]"]
        ElfParser["Elf [src/elf/mod.rs]"]
        Hexdump["heh::app::Application"]
        Tracer["tracer [src/tracer.rs]"]
    end
    
    subgraph "Data Layer"
        FileInfo["FileInfo [src/file.rs]"]
        ElfStructure["ELF Properties"]
        TraceData["TraceData [src/app.rs]"]
    end

    User((User)) -->|"CLI Args"| ArgParser["Args [src/args.rs]"]
    ArgParser -->|"run()"| Analyzer
    
    TUI -->|"draws"| State
    EventHandler -->|"mpsc::Sender"| State
    State -->|"orchestrates"| Analyzer
    
    Analyzer -->|"wraps"| ElfParser
    Analyzer -->|"uses"| Hexdump
    Analyzer -->|"spawns thread"| StringExtractor["rust_strings"]
    Analyzer -->|"triggers"| Tracer
    
    Analyzer -->|"reads"| FileInfo
    Tracer -.->|"External Systems"| Ptrace["ptrace / nix"]
```
Sources: [src/lib.rs:7-30](), [src/app.rs:30-49](), [ARCHITECTURE.md:6-33]()

## Component Mapping to Code

The following diagram maps the architectural components to their corresponding code entities to bridge the gap between conceptual design and implementation.

Title: Code Entity Relationship
```mermaid
graph TD
    subgraph "TUI & State"
        TuiStruct["Tui struct [src/tui/mod.rs]"]
        StateStruct["State struct [src/tui/state.rs]"]
        EventEnum["Event enum [src/tui/event.rs]"]
        TabEnum["Tab enum [src/tui/ui.rs]"]
    end
    
    subgraph "Core Logic"
        AnalyzerStruct["Analyzer struct [src/app.rs]"]
        FileInfoStruct["FileInfo struct [src/file.rs]"]
        ElfStruct["Elf struct [src/elf/mod.rs]"]
    end
    
    subgraph "External Integrations"
        HehApp["heh::Application"]
        LddTree["lddtree::DependencyAnalyzer"]
        RustStrings["rust_strings::strings"]
    end
    
    TuiStruct -->|"owns"| EventHandler["EventHandler"]
    StateStruct -->|"owns"| AnalyzerStruct
    AnalyzerStruct -->|"contains"| ElfStruct
    AnalyzerStruct -->|"contains"| FileInfoStruct
    AnalyzerStruct -->|"manages"| HehApp
    
    AnalyzerStruct -->|"calls"| LddTree
    AnalyzerStruct -->|"calls"| RustStrings
```
Sources: [src/app.rs:30-49](), [src/lib.rs:68-81](), [src/tui/state.rs:32-75]()

## Application Flow

The execution flow starts from the CLI entry point, resolves the target binary, and initializes the TUI event loop.

Title: Execution Sequence
```mermaid
sequenceDiagram
    participant U as User
    participant M as main [src/main.rs]
    participant L as lib::run [src/lib.rs]
    participant A as Analyzer [src/app.rs]
    participant T as TUI Loop [src/lib.rs]
    
    U->>M: binsider <path>
    M->>L: run(args)
    L->>A: Analyzer::new(file_info)
    A->>A: extract_libs()
    L->>T: start_tui(analyzer, args)
    T->>A: extract_strings(event_sender)
    Note over A: Spawns background thread
    loop Event Loop
        T->>T: tui.draw(&mut state)
        T->>T: events.next()
        alt Key Event
            T->>L: state.run_command()
        else String Result
            T->>A: Update analyzer.strings
        end
    end
```
Sources: [src/lib.rs:41-65](), [src/lib.rs:84-153](), [src/app.rs:113-122]()

## Core Components

### Analyzer
The `Analyzer` is the central orchestrator. It holds the state of the binary being analyzed, including its ELF structures, dependencies, and cached strings.
- **Initialization**: Parses the ELF minimal headers using `ElfBytes` [src/app.rs:66-67]().
- **Dependency Analysis**: Uses `lddtree` to resolve shared library paths [src/app.rs:84-109]().
- **String Extraction**: Runs asynchronously in a separate thread to prevent blocking the UI [src/app.rs:113-122]().

### ELF Handler
The `Elf` struct provides a unified interface to various ELF components like Section Headers, Program Headers, and Symbol Tables.
- **Property Trait**: Implements a generic way to access ELF data via the `Info` enum [src/elf/mod.rs:102-135]().

### System Call Tracer
When the `dynamic-analysis` feature is enabled, the `tracer` module leverages `ptrace` (via the `nix` crate) to monitor system calls of the target binary.
- **Integration**: Results are returned to the UI via `Event::TraceResult` [src/lib.rs:121-133]().

## Event-Driven Design Pattern

The application uses an `mpsc` (multi-producer, single-consumer) channel to handle events. This allows background tasks (like string extraction or syscall tracing) to communicate with the main UI thread without blocking.

| Event Type | Source | Action |
| :--- | :--- | :--- |
| `Tick` | Internal Timer | Triggers UI refresh |
| `Key` | Crossterm | Updates state or switches tabs |
| `FileStrings` | String Thread | Updates `analyzer.strings` [src/lib.rs:107-113]() |
| `TraceResult` | Tracer Thread | Updates `analyzer.tracer` [src/lib.rs:121-133]() |
| `Restart` | UI/State | Reloads a new binary or returns to previous [src/lib.rs:136-151]() |

Sources: [src/tui/event.rs:11-35](), [src/lib.rs:88-152]()

## Data Flow Summary

1.  **Input**: The binary path is resolved and read into a byte slice [src/lib.rs:45-60]().
2.  **Parsing**: `FileInfo` captures metadata [src/file.rs:32-55](), and `Analyzer` initializes the ELF parser [src/app.rs:61-81]().
3.  **Processing**: Dependencies are extracted immediately; strings and system calls are processed on demand or asynchronously [src/app.rs:113-122]().
4.  **Presentation**: The `State` struct filters and formats data for the `ratatui` rendering functions [src/tui/ui.rs:78-176]().

Sources: [src/lib.rs:41-158](), [src/app.rs:30-123]()

---

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/cd.yml](.github/workflows/cd.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [Dockerfile](Dockerfile)
- [deny.toml](deny.toml)
- [website/src/content/docs/installation/alpine-linux.md](website/src/content/docs/installation/alpine-linux.md)
- [website/src/content/docs/installation/arch-linux.md](website/src/content/docs/installation/arch-linux.md)
- [website/src/content/docs/installation/binary-releases.md](website/src/content/docs/installation/binary-releases.md)
- [website/src/content/docs/installation/build-from-source.md](website/src/content/docs/installation/build-from-source.md)
- [website/src/content/docs/installation/crates-io.md](website/src/content/docs/installation/crates-io.md)
- [website/src/content/docs/installation/docker.md](website/src/content/docs/installation/docker.md)
- [website/src/content/docs/installation/other.md](website/src/content/docs/installation/other.md)

</details>



This document outlines the various methods for installing and running Binsider, a terminal-based tool for analyzing ELF binary files. It covers installation via Cargo, pre-built binary releases, Docker containers, Nix packages, and building from source.

## Installation Methods Overview

Binsider can be installed through several methods depending on your preferences and environment. The following diagram illustrates the available installation paths:

```mermaid
flowchart TD
    Start["Get Binsider"]
    Cargo["Cargo Install"]
    Binary["Binary Releases"]
    Docker["Docker Images"]
    Nix["Nix Package"]
    Source["Build from Source"]
    Other["Distribution Packages"]
    
    Start --> Cargo
    Start --> Binary
    Start --> Docker
    Start --> Nix
    Start --> Source
    Start --> Other
    
    Cargo --> CargoStable["cargo install binsider"]
    Cargo --> CargoGit["cargo install --git https://github.com/orhun/binsider"]
    
    Binary --> BinDownload["Download from GitHub Releases"]
    Binary --> BinExtract["Extract and Install"]
    
    Docker --> DockerHub["Docker Hub: orhunp/binsider"]
    Docker --> GHCR["GitHub Container Registry: ghcr.io/orhun/binsider"]
    
    Nix --> NixFlake["nix run github:orhun/binsider"]
    
    Source --> Clone["Git Clone Repository"]
    Source --> Build["Build with Cargo"]
```

Sources: [website/src/content/docs/installation/crates-io.md:1-17](), [website/src/content/docs/installation/binary-releases.md:1-22](), [website/src/content/docs/installation/docker.md:1-16](), [website/src/content/docs/installation/build-from-source.md:1-24](), [website/src/content/docs/installation/other.md:1-15]()

## Installation via Cargo

The recommended and simplest method to install Binsider is using Cargo, the Rust package manager.

### Prerequisites

- [Rust](https://www.rust-lang.org/) (minimum supported version is `1.74.1`).

### Basic Installation

Install the latest stable release from [crates.io](https://crates.io/crates/binsider):

```bash
cargo install binsider
```

### Installing Latest Development Version

To install the latest development version directly from the GitHub repository:

```bash
cargo install --git https://github.com/orhun/binsider
```

### Feature Flags

Binsider supports feature flags to customize the installation:

| Feature Flag | Description | Default |
|--------------|-------------|---------|
| `dynamic-analysis` | Enables system call tracing functionality | Enabled |

To install without the dynamic analysis feature:

```bash
cargo install binsider --no-default-features
```

Sources: [website/src/content/docs/installation/crates-io.md:1-36]()

## Binary Releases

Pre-compiled binaries are available for various operating systems and architectures. The project uses a complex CD pipeline to target 15 different environments.

### Available Architectures

```mermaid
graph TD
    subgraph "Binary Releases"
        subgraph "Linux (GNU & MUSL)"
            Linux64["x86_64-unknown-linux-gnu"]
            LinuxMusl["x86_64-unknown-linux-musl"]
            LinuxAarch64["aarch64-unknown-linux-gnu"]
            LinuxRiscv64["riscv64gc-unknown-linux-gnu"]
            LinuxI686["i686-unknown-linux-gnu"]
            LinuxMuslI686["i686-unknown-linux-musl"]
            LinuxMuslAarch64["aarch64-unknown-linux-musl"]
            LinuxArmv5["armv5te-unknown-linux-gnueabi"]
            LinuxArmv7["armv7-unknown-linux-gnueabihf"]
            LinuxArm["arm-unknown-linux-gnueabi"]
            LinuxArmhf["arm-unknown-linux-gnueabihf"]
            LinuxPPC64["powerpc64le-unknown-linux-gnu"]
        end

        subgraph "Windows"
            Win64["x86_64-pc-windows-msvc"]
        end

        subgraph "macOS"
            MacX64["x86_64-apple-darwin"]
            MacArm64["aarch64-apple-darwin"]
        end
    end
```

Sources: [.github/workflows/cd.yml:15-105]()

### Installation Steps

1. Download the appropriate binary for your system from the [GitHub Releases page](https://github.com/orhun/binsider/releases).
2. Extract the downloaded archive (e.g., `tar -xvzf binsider-*.tar.gz`).
3. Run the binary directly or move it to `/usr/local/bin/`.

### Verification

Release tarballs for Linux and macOS are signed with PGP key: `0C9E792408F77819866E47FA85EF5848473D7F88`. The CD pipeline uses GPG to sign these artifacts during the `Sign the release` step.

Sources: [website/src/content/docs/installation/binary-releases.md:7-38](), [.github/workflows/cd.yml:155-164]()

## Docker Images

Binsider is available as Docker images for containerized deployments.

### Available Registries

- **Docker Hub**: `orhunp/binsider`
- **GitHub Container Registry**: `ghcr.io/orhun/binsider`

### Usage

Run the latest version:

```bash
docker run --rm -it "orhunp/binsider:latest"
```

To analyze a custom binary via mounting a volume:

```bash
docker run --rm -it -v "$(pwd):/app/custom:rw" "orhunp/binsider:latest" custom/my_binary
```

The `Dockerfile` uses a multi-stage build: a `builder` stage based on `rust:1.88-slim-bullseye` and a `runner` stage based on `debian:bullseye-slim`.

Sources: [website/src/content/docs/installation/docker.md:1-23](), [Dockerfile:1-17]()

## Distribution Packages

Binsider is packaged for various Linux distributions.

| Distribution | Command | Repository |
|--------------|---------|------------|
| **Arch Linux** | `pacman -S binsider` | [Official Repos](https://archlinux.org/packages/extra/x86_64/binsider/) |
| **Alpine Linux** | `apk add binsider` | [Alpine Edge (testing)](https://pkgs.alpinelinux.org/packages?name=binsider&branch=edge) |

Sources: [website/src/content/docs/installation/arch-linux.md:1-11](), [website/src/content/docs/installation/alpine-linux.md:1-12]()

## Building from Source

Building from source provides the most control over the build process.

### Prerequisites

- [Cargo](https://www.rust-lang.org/) (MSRV: `1.74.1`)

### Build Steps

1. Clone the repository: `git clone https://github.com/orhun/binsider`
2. Build the project: `cargo build --release`
3. The binary is located at `target/release/binsider`.

If the build fails, you can try disabling default features (like `dynamic-analysis` which depends on specific Linux headers):
`cargo build --release --no-default-features`

Sources: [website/src/content/docs/installation/build-from-source.md:1-38]()

## CI/CD Pipeline Architecture

The following diagram maps the release process to the GitHub Actions workflow entities.

```mermaid
flowchart TD
    subgraph "CD_Workflow [.github/workflows/cd.yml]"
        Trigger["Push Tag v*.*.*"] --> PublishGH["job: publish-github"]
        PublishGH --> Matrix["strategy: matrix (15 targets)"]
        Matrix --> CargoBuild["step: Build (cargo build --release --target)"]
        CargoBuild --> PrepareAssets["step: Prepare release assets"]
        PrepareAssets --> SignRelease["step: Sign the release (gpg)"]
        SignRelease --> UploadBinary["step: Upload the binary releases"]
        UploadBinary --> PublishCrates["job: publish-crates-io"]
    end

    subgraph "Docker_Workflow [.github/workflows/docker.yml]"
        DockerTrigger["Push main/tags"] --> DockerBuild["job: docker (Build and Push)"]
        DockerBuild --> DockerHub["Registry: orhunp/binsider"]
        DockerBuild --> GHCR["Registry: ghcr.io/orhun/binsider"]
    end
```

Sources: [.github/workflows/cd.yml:1-197](), [.github/workflows/docker.yml:1-88]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/args.rs](src/args.rs)
- [src/main.rs](src/main.rs)
- [website/src/components/Hero.astro](website/src/components/Hero.astro)
- [website/src/content/docs/getting-started/index.mdx](website/src/content/docs/getting-started/index.mdx)
- [website/src/content/docs/index.mdx](website/src/content/docs/index.mdx)
- [website/src/slider.js](website/src/slider.js)

</details>



This guide provides a comprehensive overview of how to effectively use `binsider` for binary analysis. It covers command-line usage, the Terminal User Interface (TUI) navigation, and the various analysis features available.

## Command-line Usage

`binsider` is invoked from the command line to analyze ELF binary files. The entry point of the application is in `src/main.rs`, which parses arguments and initializes the execution environment [src/main.rs:9-29]().

### Quickstart

```bash
# Analyze a specific binary
binsider <binary_file>

# Analyze binsider itself (default behavior)
binsider
```

If no file is specified, the application defaults to analyzing its own binary [website/src/content/docs/getting-started/index.mdx:23-23]().

### Command-line Options

The CLI is powered by `clap` and defined in `src/args.rs` [src/args.rs:7-23]().

| Option | Environment Variable | Description | Default |
|--------|----------------------|-------------|---------|
| `FILE` | `FILE` | Binary / ELF object file(s) to analyze. | None |
| `-n, --min-len` | `MIN_STRINGS_LEN` | Minimum length of strings to extract for the Strings tab. | `15` |
| `-t, --tab` | `TAB` | The initial application tab to open (`general`, `static`, `dynamic`, `strings`, `hexdump`). | `general` |
| `--accent-color`| `ACCENT_COLOR` | Accent color of the application. | Auto-detected |

**Accent Color Detection:** If no color is provided, `binsider` attempts to detect the terminal background color using `termbg` and sets the accent to `White` for dark themes or `Black` for light themes [src/main.rs:11-21]().

Sources: [src/args.rs:23-39](), [src/main.rs:10-21](), [website/src/content/docs/getting-started/index.mdx:17-23]()

## User Interface Navigation

The TUI is built on `ratatui` and utilizes a tabbed interface to organize different analysis modes.

### TUI Component Architecture

The following diagram illustrates the relationship between the UI components and the underlying state management.

```mermaid
graph TD
    subgraph "TUI Architecture (src/tui/)"
        MainLoop["Main Loop (src/lib.rs:run)"]
        EventHandler["EventHandler (src/tui/event.rs)"]
        State["State (src/tui/state.rs)"]
        UI["UI Renderer (src/tui/ui.rs)"]
    end

    MainLoop --> EventHandler
    EventHandler -- "Key/Mouse Events" --> State
    State -- "State Update" --> UI
    UI -- "ratatui::Frame" --> Display["Terminal Display"]

    subgraph "Analysis Views"
        UI --> General["General Tab"]
        UI --> Static["Static Tab"]
        UI --> Dynamic["Dynamic Tab"]
        UI --> Strings["Strings Tab"]
        UI --> Hexdump["Hexdump Tab"]
    end
```

Sources: [src/main.rs:22-22](), [src/args.rs:32-34](), [website/src/slider.js:5-9]()

### Keyboard Shortcuts

Navigation is designed to be keyboard-centric, allowing for rapid switching between analysis modes.

| Key | Action |
|-----|--------|
| `Tab` / `Shift+Tab` | Cycle through analysis tabs (General, Static, Dynamic, Strings, Hexdump). |
| `j` / `k` or `↑` / `↓` | Scroll through lists or content. |
| `l` / `h` or `←` / `→` | Navigate between panes or adjust views. |
| `/` | Enter search mode (available in Static, Strings, and Hexdump tabs). |
| `Enter` | Expand details or select an item. |
| `Esc` | Close popups, clear search, or go back. |
| `q` | Exit `binsider`. |

Sources: [website/src/content/docs/getting-started/index.mdx:39-46](), [website/src/slider.js:12-47]()

## Analysis Modes

`binsider` provides five specialized modes for inspecting ELF binaries.

### 1. General Analysis
Provides high-level metadata about the file, including filesystem attributes (size, permissions) and linked shared libraries [website/src/slider.js:12-18](). It acts as a user-friendly alternative to `file(1)` and `ldd(1)`.

### 2. Static Analysis
Focuses on the internal structure of the ELF format. It allows users to browse:
- **ELF Headers**: Machine type, entry point, etc.
- **Section Headers**: `.text`, `.data`, `.rodata`, etc.
- **Program Headers**: Segments and memory layout.
- **Symbols**: Function names and variable symbols.

Sources: [website/src/slider.js:19-25](), [website/src/content/docs/getting-started/index.mdx:42-42]()

### 3. Dynamic Analysis
A wrapper around system call tracing (similar to `strace(1)`). It allows you to run the binary and capture system calls and signals in real-time [website/src/slider.js:27-32](). 
*Note: This feature typically requires appropriate permissions (e.g., `ptrace` capabilities).*

### 4. Strings Extraction
Scans the binary for sequences of printable characters. This is useful for finding hardcoded paths, error messages, or configuration keys [website/src/slider.js:34-39](). The results can be filtered using the search functionality (`/`).

### 5. Hexdump
Provides a raw view of the binary data in hexadecimal and ASCII formats [website/src/slider.js:41-46](). It supports navigation to specific offsets and searching for byte patterns.

## Data Flow: CLI to TUI

The transition from command-line input to the interactive TUI involves several key components.

```mermaid
sequenceDiagram
    participant CLI as "Args::parse() (src/args.rs)"
    participant Lib as "run() (src/lib.rs)"
    participant Analyzer as "Analyzer (src/app.rs)"
    participant State as "State (src/tui/state.rs)"
    participant TUI as "render() (src/tui/ui.rs)"

    CLI->>Lib: Pass Args (files, min_len, tab)
    Lib->>Analyzer: Initialize for each FILE
    Analyzer->>Analyzer: extract_libs(), extract_strings()
    Lib->>State: Create initial State(Analyzer)
    Lib->>TUI: Start rendering loop
    TUI->>State: Query current Tab/Selection
    State-->>TUI: Return display data
```

Sources: [src/main.rs:9-29](), [src/args.rs:23-39](), [website/src/content/docs/getting-started/index.mdx:17-21]()

## Integration and Customization

### Accent Colors
The UI color scheme can be overridden for better accessibility or aesthetic preference.
```bash
# Use a specific color (e.g., Cyan)
binsider --accent-color cyan <binary>
```
Sources: [src/args.rs:36-38](), [src/main.rs:11-21]()

### Custom String Length
If you are looking for short flags or long configuration strings, adjust the threshold:
```bash
# Only show strings longer than 30 characters
binsider -n 30 <binary>
```
Sources: [src/args.rs:28-30]()

---

# Page: Core Functionality

# Core Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app.rs](src/app.rs)
- [src/lib.rs](src/lib.rs)

</details>



This page documents the main binary analysis capabilities implemented in the Binsider application. It covers the essential components and processes involved in analyzing ELF (Executable and Linkable Format) binaries, including static analysis, string extraction, and system call tracing.

For information about the Terminal User Interface, see [Terminal User Interface](#3). For details on command-line arguments and application startup, see [Application Entry Point](#2.1).

## Binary Analysis Workflow

Binsider follows a systematic workflow to analyze binary files, beginning with file loading and metadata extraction, followed by detailed structural analysis of the ELF format.

```mermaid
flowchart TD
    BinaryFile["Binary File"] --> FileLoading["File Loading"]
    FileLoading --> Metadata["Metadata Extraction"]
    Metadata --> ELFParsing["ELF Structure Parsing"]
    
    ELFParsing --> Headers["Headers Analysis"]
    ELFParsing --> Symbols["Symbols Analysis"] 
    ELFParsing --> Dependencies["Dependencies Analysis"]
    
    FileLoading --> StringExtraction["String Extraction (Async)"]
    FileLoading --> HexDump["Hexdump View"]
    
    FileLoading --> |"Optional"| SystemCallTracing["System Call Tracing"]
    
    subgraph "Analysis Results"
        Headers
        Symbols
        Dependencies
        StringExtraction
        HexDump
        SystemCallTracing
    end
```

Sources: [src/lib.rs:41-65](), [src/app.rs:59-81]()

### File Loading and Metadata Extraction

The process begins by loading the binary file and extracting basic metadata:

1. **Path Resolution**: The `run` function resolves the binary path, searching the system `PATH` using the `which` crate if the file is not found directly. [src/lib.rs:53-59]()
2. **File Reading**: The file content is read into memory as a byte slice. [src/lib.rs:60-61]()
3. **FileInfo Creation**: A `FileInfo` instance is created to store the path, optional arguments, and raw bytes. [src/lib.rs:62]()
4. **Analyzer Initialization**: The `Analyzer` is instantiated, triggering immediate ELF parsing and dependency extraction. [src/lib.rs:63](), [src/app.rs:61-81]()

For details, see [Application Entry Point](#2.1) and [File Information Handling](#2.4).

### ELF Structure Analysis

The core of Binsider's functionality is its ELF binary analysis capabilities. The analyzer parses the ELF structure using the `elf` crate to extract:

- File headers (architecture, entry point, etc.)
- Program headers/segments
- Section headers
- Symbol tables and Dynamic symbols
- Relocations and Notes

Sources: [src/app.rs:66-67](), [src/elf/mod.rs:82-99]()

For details, see [ELF Parsing](#2.3).

### String Extraction

Binsider asynchronously extracts printable strings from the binary file:

1. **Configuration**: Uses a configurable minimum string length (`strings_len`) passed from CLI arguments. [src/app.rs:114]()
2. **Async Execution**: The `extract_strings` method spawns a new thread using `thread::spawn` to avoid blocking the TUI. [src/app.rs:115]()
3. **Event Propagation**: Results are sent back to the main event loop via an `mpsc::Sender` as an `Event::FileStrings` variant. [src/app.rs:116-121]()

For details, see [Analyzer System](#2.2).

### Dynamic Analysis

When enabled via the `dynamic-analysis` feature flag, Binsider can perform dynamic analysis through system call tracing:

1. **Execution**: Traces the binary using `tracer::trace_syscalls`. [src/lib.rs:118]()
2. **Data Capture**: Captures system calls and generates a summary stored in `TraceData`. [src/app.rs:21-27]()
3. **UI Feedback**: Updates the `Analyzer.tracer` field and triggers a TUI refresh once the `Event::TraceResult` is received. [src/lib.rs:121-133]()

For details, see [Dynamic Analysis](#2.5).

## Key Components

The core functionality of Binsider is implemented through several key components that work together to analyze binary files.

```mermaid
classDiagram
    class Analyzer {
        +Vec~PathBuf~ files
        +FileInfo file
        +Elf elf
        +Option~Vec~ strings
        +Heh heh
        +TraceData tracer
        +Vec~Line~ system_calls
        +Vec~Tuple~ dependencies
        +new(file_info, strings_len, files)
        +extract_libs(file_info)
        +extract_strings(event_sender)
    }
    
    class FileInfo {
        +&[u8] bytes
        +String path
        +Option~Vec~String~~ args
        +bool is_read_only
        +new(path, args, bytes)
        +open_file()
    }
    
    class Elf {
        +FileHeaders file_headers
        +ProgramHeaders program_headers
        +SectionHeaders section_headers
        +Symbols symbols
        +DynamicSymbols dynamic_symbols
        +Dynamic dynamic
        +Relocations relocations
        +Notes notes
    }
    
    class TraceData {
        +Vec~u8~ syscalls
        +Vec~u8~ summary
    }
    
    Analyzer --> FileInfo : "manages"
    Analyzer --> Elf : "contains"
    Analyzer --> TraceData : "holds results"
    Analyzer --> Heh : "integrates hexdump"
```

Sources: [src/app.rs:21-49](), [src/file.rs:10-18](), [src/elf/mod.rs:82-99]()

### Analyzer

The `Analyzer` struct is the central component of Binsider's core functionality. It orchestrates the analysis process by:

1. **Dependency Analysis**: Uses `lddtree::DependencyAnalyzer` to extract shared library dependencies. [src/app.rs:84-110]()
2. **Hexdump Integration**: Initializes a `heh::app::Application` (referred to as `heh`) for binary exploration. [src/app.rs:68-69]()
3. **State Management**: Holds the results of both static (ELF, strings) and dynamic (tracer) analysis for the TUI to consume. [src/app.rs:30-49]()

For details, see [Analyzer System](#2.2).

### ELF Parser

The ELF parser is responsible for extracting and interpreting the structure of ELF binary files. It leverages the `elf` crate for low-level parsing and then wraps the results in custom structs that implement the `Property` trait for consistent presentation.

Key ELF components parsed include:
- **FileHeaders**: Architecture and OS metadata. [src/elf/header.rs:24-108]()
- **ProgramHeaders**: Segment information for loading. [src/elf/header.rs:110-163]()
- **SectionHeaders**: Linker-view sections. [src/elf/header.rs:165-253]()
- **Symbols**: Function and variable definitions. [src/elf/symbols.rs:43-163]()

For details, see [ELF Parsing](#2.3).

### File Information

The `FileInfo` struct encapsulates the basic information about the binary file being analyzed. It is initialized in `src/lib.rs` and provides the raw data source for all other analysis modules. [src/lib.rs:62](), [src/file.rs:10-18]()

For details, see [File Information Handling](#2.4).

## Data Flow in Binary Analysis

The following diagram illustrates the data flow during the binary analysis process, showing how information moves between components:

```mermaid
flowchart LR
    subgraph "Input Space"
        BinaryFile["Binary File"]
        Args["src/args.rs (Args)"]
    end
    
    subgraph "Core Processing"
        FileInfo["src/file.rs (FileInfo)"]
        Analyzer["src/app.rs (Analyzer)"]
        ElfParser["src/elf/mod.rs (Elf)"]
        StringExtractor["rust-strings crate"]
        DependencyAnalyzer["lddtree crate"]
    end
    
    subgraph "Analysis Results"
        Headers["ELF Headers"]
        Symbols["Symbol Tables"]
        Strings["Extracted Strings"]
        Libraries["Shared Libs"]
        Syscalls["TraceData (Dynamic)"]
    end
    
    BinaryFile --> FileInfo
    Args --> Analyzer
    FileInfo --> Analyzer
    
    Analyzer --> ElfParser
    Analyzer --> StringExtractor
    Analyzer --> DependencyAnalyzer
    
    ElfParser --> Headers
    ElfParser --> Symbols
    StringExtractor --> Strings
    DependencyAnalyzer --> Libraries
    
    %% Dynamic Analysis Path
    Analyzer -- "if feature enabled" --> Syscalls
```

Sources: [src/app.rs:30-47](), [src/lib.rs:41-158](), [src/app.rs:61-81]()

## Properties Interface

Binsider uses a common interface for accessing ELF structure information through the `Property` trait. This provides a consistent way to retrieve and format data from various ELF components for display in the user interface.

```mermaid
classDiagram
    class Property {
        <<interface>>
        +items() Vec~Vec~String~~
    }
    
    class FileHeaders {
        +items()
    }
    
    class ProgramHeaders {
        +items()
    }
    
    class SectionHeaders {
        +items()
    }
    
    class Symbols {
        +items()
    }
    
    Property <|.. FileHeaders
    Property <|.. ProgramHeaders
    Property <|.. SectionHeaders
    Property <|.. Symbols
```

Sources: [src/elf/mod.rs:19-23](), [src/elf/header.rs:24-107](), [src/elf/symbols.rs:43-163]()

The `Property` trait defines a single method `items()` that returns a vector of string vectors, representing rows and columns of data. This allows the TUI to render different ELF structures using a generic table interface.

| Component | Information Presented |
|-----------|----------------------|
| `FileHeaders` | ELF header fields (class, type, architecture, etc.) |
| `ProgramHeaders` | Program header entries (segments) |
| `SectionHeaders` | Section header entries |
| `Symbols` | Symbol table entries |
| `DynamicSymbols` | Dynamic symbol table entries with version requirements |

Sources: [src/elf/mod.rs:126-139]()

---

# Page: Application Entry Point

# Application Entry Point

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/args.rs](src/args.rs)
- [src/lib.rs](src/lib.rs)
- [src/main.rs](src/main.rs)

</details>



This document describes the bootstrapping process of Binsider, detailing how the application starts up, processes command-line arguments, and initializes its core components. It covers the flow from initial invocation to the start of the main application loop, setting the stage for all binary analysis operations.

## Startup Flow Overview

Binsider's startup process follows a clear sequence from command-line invocation to user interface initialization:

Title: Application Bootstrapping Flow
```mermaid
flowchart TD
    subgraph "Entry Point [src/main.rs]"
        main["main()"]
        parse["Args::parse()"]
        theme["termbg::theme()"]
        run_call["binsider::run()"]
    end

    subgraph "Initialization [src/lib.rs]"
        check["Check args.files"]
        resolve["which::which()"]
        read["fs::read()"]
        create_info["FileInfo::new()"]
        create_analyzer["Analyzer::new()"]
        start_tui["start_tui()"]
    end

    subgraph "UI Setup [src/lib.rs]"
        create_state["State::new()"]
        set_tab["state.set_tab()"]
        init_terminal["Terminal::new()"]
        create_events["EventHandler::new()"]
        extract_strings["analyzer.extract_strings()"]
        main_loop["while state.running"]
    end

    main --> parse
    parse --> theme
    theme --> run_call
    
    run_call --> check
    check --> resolve
    resolve --> read
    read --> create_info
    create_info --> create_analyzer
    create_analyzer --> start_tui
    
    start_tui --> create_state
    create_state --> set_tab
    set_tab --> init_terminal
    init_terminal --> create_events
    create_events --> extract_strings
    extract_strings --> main_loop
```

Sources: [src/main.rs:9-29](), [src/lib.rs:41-65](), [src/lib.rs:68-82]()

## Command-line Arguments

Binsider uses the `clap` crate for command-line argument parsing. The available arguments are defined in the `Args` struct:

| Argument | Flag | Default | Description |
|----------|------|---------|-------------|
| Files | `FILE` | Current executable | Binary/ELF files to analyze |
| Minimum string length | `-n, --min-len` | 15 | Minimum length for string extraction |
| Initial tab | `-t, --tab` | "general" | Initial tab to display (general, static, dynamic, strings, hexdump) |
| Accent color | `--accent-color` | Auto-detected | UI accent color |

Title: Args Data Structure
```mermaid
classDiagram
    class "Args" {
        +Vec~PathBuf~ files
        +usize min_strings_len
        +Tab tab
        +Option~Color~ accent_color
        +parse() Args
    }
    
    class "Tab" {
        General
        Static
        Dynamic
        Strings
        Hexdump
    }
    
    "Args" --> "Tab" : "uses [src/args.rs:34]"
```

Sources: [src/args.rs:8-39](), [src/main.rs:10-21]()

## Application Entry Sequence

The application entry sequence begins in `main()` and flows through several initialization steps:

1. **Main Entry Point**: The program starts in `main()`, which parses arguments using `Args::parse()` [src/main.rs:10]().
2. **Theme Detection**: If no accent color is specified, Binsider attempts to detect the terminal theme using `termbg::theme()` [src/main.rs:12]().
3. **Running the Application**: The `binsider::run(args)` function is called to transition into the library's core logic [src/main.rs:22]().

Title: Main Execution Sequence
```mermaid
sequenceDiagram
    participant "main()" as Main
    participant "Args::parse()" as Args
    participant "termbg::theme()" as Theme
    participant "binsider::run()" as Run
    
    Main->>Args: "Parse [src/main.rs:10]"
    Main->>Theme: "Detect [src/main.rs:12]"
    Main->>Run: "Call [src/main.rs:22]"
    
    alt Success
        Run-->>Main: Ok(())
        Main-->>Main: "process::exit(0) [src/main.rs:23]"
    else Error
        Run-->>Main: Err(e)
        Main-->>Main: "eprintln! & exit(1) [src/main.rs:25]"
    end
```

Sources: [src/main.rs:9-29]()

## Path Resolution and File Processing

When `binsider::run()` is called, it performs path resolution and file metadata collection:

1. **Default File Selection**: If `args.files` is empty, it pushes the current executable path using `env::current_exe()` [src/lib.rs:43]().
2. **Path Splitting**: It handles cases where a path might contain whitespace (e.g., a command with arguments) [src/lib.rs:48-52]().
3. **Resolution**: If the path does not exist on disk, it uses `which::which()` to find the binary in the system `PATH` [src/lib.rs:54]().
4. **File Loading**: The file is read into a byte slice via `fs::read()` [src/lib.rs:60]().
5. **Handoff**: A `FileInfo` and `Analyzer` are instantiated before calling `start_tui()` [src/lib.rs:62-64]().

Title: Path Resolution Logic
```mermaid
flowchart TB
    start["run(args) [src/lib.rs:41]"] --> check{"args.files.is_empty()"}
    check -->|Yes| use_exe["env::current_exe() [src/lib.rs:43]"]
    check -->|No| process["Process path [src/lib.rs:45]"]
    
    process --> split["split_whitespace() [src/lib.rs:48]"]
    split --> exists{"path.exists() [src/lib.rs:53]"}
    
    exists -->|No| resolve["which::which() [src/lib.rs:54]"]
    exists -->|Yes| read["fs::read() [src/lib.rs:60]"]
    resolve --> update["Update args.files [src/lib.rs:56]"]
    update --> read
    
    use_exe --> read
    read --> create_info["FileInfo::new() [src/lib.rs:62]"]
    create_info --> create_analyzer["Analyzer::new() [src/lib.rs:63]"]
    create_analyzer --> start_tui["start_tui() [src/lib.rs:64]"]
```

Sources: [src/lib.rs:41-65]()

## Terminal UI Initialization

The `start_tui()` function sets up the `ratatui` environment and the application state:

1. **State Creation**: `State::new()` initializes the application state with the analyzer [src/lib.rs:70]().
2. **Terminal Setup**: `CrosstermBackend` and `Terminal` are initialized for stdout [src/lib.rs:76-77]().
3. **Event Handling**: An `EventHandler` is created with a 250ms tick rate [src/lib.rs:78]().
4. **Async Strings**: String extraction is triggered immediately in the background via `analyzer.extract_strings()` [src/lib.rs:79]().

Title: TUI Initialization Components
```mermaid
classDiagram
    class "start_tui()" {
        +Analyzer analyzer
        +Args args
    }
    
    class "State" {
        +Analyzer analyzer
        +bool running
        +Tab tab
        +new() [src/tui/state.rs]
    }
    
    class "Tui" {
        +Terminal terminal
        +EventHandler events
        +init() [src/tui/mod.rs]
    }
    
    class "EventHandler" {
        +Sender sender
        +new(ms) [src/tui/event.rs]
    }
    
    "start_tui()" --> "State" : "creates [src/lib.rs:70]"
    "start_tui()" --> "Tui" : "creates [src/lib.rs:80]"
    "Tui" *-- "EventHandler" : "contains"
```

Sources: [src/lib.rs:68-82]()

## Main Event Loop

The main loop in `start_tui()` orchestrates rendering and event dispatching [src/lib.rs:84-153]():

1. **Draw**: `tui.draw(&mut state)` renders the current frame [src/lib.rs:86]().
2. **Event Match**: `tui.events.next()` blocks until an event occurs [src/lib.rs:88]().
3. **Command Mapping**:
    - **Input Mode**: Maps keys to `InputCommand` [src/lib.rs:92]().
    - **Hehdump Mode**: Maps keys to `HexdumpCommand` [src/lib.rs:94]().
    - **Normal**: Standard `Command::from(key_event)` [src/lib.rs:99]().
4. **Execution**: `state.run_command()` updates the state based on the command [src/lib.rs:101]().
5. **Async Results**:
    - `Event::FileStrings`: Updates the analyzer with background string extraction results [src/lib.rs:107]().
    - `Event::TraceResult`: Updates system call trace data [src/lib.rs:121]().
    - `Event::Restart`: Re-runs the `run()` function with a new or modified file list [src/lib.rs:136-151]().

Title: Event Loop State Machine
```mermaid
stateDiagram-v2
    [*] --> Render: "tui.draw() [src/lib.rs:86]"
    Render --> WaitEvent: "tui.events.next() [src/lib.rs:88]"
    
    state WaitEvent {
        direction LR
        Tick --> Render
        Key --> ProcessCommand
        Mouse --> ProcessCommand
        FileStrings --> UpdateState
        TraceResult --> UpdateState
        Restart --> ReRun
    }
    
    ProcessCommand --> UpdateState: "state.run_command() [src/lib.rs:101]"
    UpdateState --> Render: "state.running == true"
    UpdateState --> Exit: "state.running == false"
    ReRun --> [*]: "run(args) [src/lib.rs:149]"
    Exit --> [*]: "tui.exit() [src/lib.rs:156]"
```

Sources: [src/lib.rs:84-158]()

---

# Page: Analyzer System

# Analyzer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [src/app.rs](src/app.rs)

</details>



The Analyzer System is the core component of binsider responsible for orchestrating the analysis of binary files, particularly ELF binaries. It connects the user interface with various analysis mechanisms, manages analysis state, and provides data to be displayed in the terminal UI.

## Architecture Overview

The Analyzer system serves as the central orchestrator in binsider's architecture, interfacing between the file data and the UI layer. It encapsulates third-party integrations like `heh` for hex viewing, `lddtree` for dependency resolution, and `rust-strings` for string extraction.

### Code-to-System Mapping
The following diagram maps high-level system components to their corresponding entities in the codebase.

```mermaid
flowchart TD
    subgraph "Analyzer System [src/app.rs]"
        Analyzer["Analyzer struct"]
        TraceData["TraceData struct"]
    end
    
    subgraph "Analysis Integrations"
        Heh["heh::app::Application"]
        DepAn["lddtree::DependencyAnalyzer"]
        RS["rust_strings::strings"]
        ElfParser["elf::ElfBytes"]
    end
    
    subgraph "Data Sources"
        FI["FileInfo [src/file.rs]"]
        Bytes["file_info.bytes"]
    end
    
    Analyzer -- "wraps" --> FI
    Analyzer -- "initializes" --> Heh
    Analyzer -- "calls" --> DepAn
    Analyzer -- "spawns thread for" --> RS
    Analyzer -- "parses" --> ElfParser
    ElfParser -- "reads" --> Bytes
    FI -- "provides" --> Bytes
```
Sources: [src/app.rs:30-49](), [src/app.rs:66-70](), [src/app.rs:85-87](), [src/app.rs:114-118]()

## Core Structure

The `Analyzer` struct is the main component of the system, holding all the data needed for binary analysis.

```mermaid
classDiagram
    class Analyzer {
        +files: Vec~PathBuf~
        +file: FileInfo
        +elf: Elf
        +strings: Option~Vec~u64, String~~
        +strings_len: usize
        +heh: Heh
        +tracer: TraceData
        +system_calls: Vec~Line~
        +dependencies: Vec~String, String~
        +new(file_info, strings_len, files) Result~Self~
        +extract_libs(file_info) Result~Vec~String, String~~
        +extract_strings(event_sender)
    }
    
    class TraceData {
        +syscalls: Vec~u8~
        +summary: Vec~u8~
    }
    
    Analyzer "1" *-- "1" TraceData : contains
    Analyzer "1" *-- "1" FileInfo : manages
```
Sources: [src/app.rs:21-27](), [src/app.rs:30-49]()

## Initialization and Setup

The `Analyzer::new` function performs the initial heavy lifting to prepare the binary for the TUI.

1. **ELF Parsing**: It uses `ElfBytes::<AnyEndian>::minimal_parse` on the raw bytes provided by `FileInfo` [src/app.rs:66-67]().
2. **Hexdump Initialization**: An instance of the `heh` application is created by opening the file associated with `FileInfo` [src/app.rs:68-69]().
3. **Dependency Resolution**: It immediately calls `extract_libs` to resolve shared library dependencies [src/app.rs:71-71]().
4. **State Defaults**: Initializes `TraceData` and `system_calls` as empty containers [src/app.rs:78-79]().

Sources: [src/app.rs:61-81]()

## Key Functionalities

### 1. Library Dependency Analysis
The `extract_libs` function utilizes the `lddtree` crate to map out the dependency graph of the target binary.

*   **Mechanism**: It calls `DependencyAnalyzer::default().analyze(file_info.path)` [src/app.rs:85-86]().
*   **Transformation**: It maps the resulting library map into a vector of tuples containing the library name and its resolved `realpath` (or fallback path) [src/app.rs:90-98]().
*   **Sorting Logic**: Libraries are sorted such that those starting with "lib" appear first, followed by an alphabetical sort [src/app.rs:100-108]().

Sources: [src/app.rs:84-110]()

### 2. Asynchronous String Extraction
String extraction is a potentially long-running operation, so the Analyzer handles it off-thread.

```mermaid
sequenceDiagram
    participant A as "Analyzer::extract_strings"
    participant T as "Worker Thread"
    participant RS as "rust-strings"
    participant M as "mpsc::Sender<Event>"

    A->>T: thread::spawn
    activate T
    T->>RS: rust_strings::strings(config)
    RS-->>T: Vec<String>
    T->>M: send(Event::FileStrings(result))
    deactivate T
    Note over A, M: TUI receives event and updates State
```
The extraction uses a `BytesConfig` built from the binary's byte vector and the user-defined `strings_len` [src/app.rs:114-115]().

Sources: [src/app.rs:113-122]()

### 3. Dynamic Analysis Integration
The `TraceData` struct stores the output of system call tracing.

*   **syscalls**: Raw byte buffer containing the trace output [src/app.rs:24-24]().
*   **summary**: Raw byte buffer containing the statistical summary of calls [src/app.rs:26-26]().
*   **system_calls**: A vector of `ratatui::text::Line` objects used for rendering the formatted trace in the TUI [src/app.rs:46-46]().

Sources: [src/app.rs:21-27](), [src/app.rs:43-46]()

## Data Structures

### Analyzer Fields Detail

| Field | Type | Purpose |
|-------|------|---------|
| `files` | `Vec<PathBuf>` | Tracks the history/list of files passed via CLI [src/app.rs:32-32](). |
| `file` | `FileInfo<'a>` | Metadata and raw bytes of the current binary [src/app.rs:34-34](). |
| `elf` | `Elf` | High-level ELF structure (headers, sections, symbols) [src/app.rs:36-36](). |
| `strings` | `Option<Vec<(u64, String)>>` | Cached results of string extraction [src/app.rs:38-38](). |
| `heh` | `heh::app::Application` | State for the embedded hex viewer [src/app.rs:42-42](). |
| `dependencies` | `Vec<(String, String)>` | List of (Name, Path) for shared libraries [src/app.rs:48-48](). |

Sources: [src/app.rs:30-49]()

## Integration with TUI Layer

The Analyzer does not render itself. Instead, it serves as the data provider for the `State` struct in the TUI layer. When the TUI needs to display strings or dependencies, it accesses the fields of the `Analyzer` instance stored within the application state.

Long-running tasks like `extract_strings` use an `mpsc::Sender<Event>` to communicate results back to the main TUI event loop [src/app.rs:113-117]().

Sources: [src/app.rs:113-122](), [src/tui/event.rs:5-5]()

---

# Page: ELF Parsing

# ELF Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/elf/dynamic.rs](src/elf/dynamic.rs)
- [src/elf/header.rs](src/elf/header.rs)
- [src/elf/mod.rs](src/elf/mod.rs)
- [src/elf/notes.rs](src/elf/notes.rs)
- [src/elf/relocations.rs](src/elf/relocations.rs)
- [src/elf/symbols.rs](src/elf/symbols.rs)

</details>



## Purpose and Scope

This document details the implementation of ELF (Executable and Linkable Format) parsing functionality in the Binsider tool. It covers how the system interprets ELF binary files, extracts their structural information, and prepares this data for display within the application's terminal user interface. The parsing logic is encapsulated within the `src/elf/` directory, providing a high-level abstraction over the raw binary data.

## ELF Parsing Architecture

The ELF parsing component provides a comprehensive abstraction over the low-level ELF file format. It utilizes the external `elf` crate for the actual binary parsing but implements its own wrapper types to organize, format, and present the parsed data via the `Property` trait.

### Code Entity Mapping: Parsing Structure
The following diagram bridges the natural language concepts of ELF structures to the specific Rust entities used in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Binary["ELF Binary File"]
        Metadata["File Metadata"]
        Segments["Segments"]
        Sections["Sections"]
        Syms["Symbol Tables"]
        Relocs["Relocations"]
    end

    subgraph "Code Entity Space (src/elf/)"
        ElfBytes["elf::ElfBytes"]
        ElfStruct["struct Elf"]
        FileHeaders["struct FileHeaders"]
        ProgramHeaders["struct ProgramHeaders"]
        SectionHeaders["struct SectionHeaders"]
        Symbols["struct Symbols"]
        DynamicSymbols["struct DynamicSymbols"]
        Relocations["struct Relocations"]
    end

    Binary -.->|"parsed by"| ElfBytes
    ElfBytes -.->|"converted to"| ElfStruct
    Metadata --- FileHeaders
    Segments --- ProgramHeaders
    Sections --- SectionHeaders
    Syms --- Symbols
    Syms --- DynamicSymbols
    Relocs --- Relocations

    ElfStruct --> FileHeaders
    ElfStruct --> ProgramHeaders
    ElfStruct --> SectionHeaders
    ElfStruct --> Symbols
    ElfStruct --> DynamicSymbols
```

Sources: [src/elf/mod.rs:83-100](), [src/elf/mod.rs:102-124]()

## Core Components

The ELF parser is organized around a central `Elf` struct that contains multiple specialized sub-modules, each responsible for a specific aspect of the ELF file format.

### Main Container and Interface

The `Elf` struct serves as the primary container for all parsed information [src/elf/mod.rs:83-100](). It provides an `info()` method that accepts an `Info` enum variant and returns a trait object implementing `Property` [src/elf/mod.rs:128-140]().

```mermaid
classDiagram
    class Elf {
        +file_headers: FileHeaders
        +program_headers: ProgramHeaders
        +section_headers: SectionHeaders
        +symbols: Symbols
        +dynamic_symbols: DynamicSymbols
        +dynamic: Dynamic
        +relocations: Relocations
        +notes: Notes
        +info(info: &Info) Box~dyn Property~
    }
    
    class Property {
        <<trait>>
        +items() Vec~Vec~String~~
    }
    
    class Info {
        <<enum>>
        FileHeaders
        ProgramHeaders
        SectionHeaders
        Symbols
        DynamicSymbols
        Dynamics
        Relocations
        Notes
        +title() &str
        +headers() &[&str]
    }
    
    Elf ..> Property : returns
    Elf ..> Info : selects data
```

Sources: [src/elf/mod.rs:19-23](), [src/elf/mod.rs:27-44](), [src/elf/mod.rs:83-100](), [src/elf/mod.rs:128-140]()

### Data Representation Protocol

Each component implements the `Property` trait, which standardizes how ELF data is returned for display as a vector of string vectors (representing rows and columns) [src/elf/mod.rs:19-23]().

## Parsing Process

### ELF File Conversion

Binsider converts from the external `ElfBytes` type to its own `Elf` container through a `TryFrom` implementation [src/elf/mod.rs:102-124]().

1.  **Headers**: `FileHeaders` are created from `elf_bytes.ehdr` [src/elf/mod.rs:106](). `ProgramHeaders` are collected from segments [src/elf/mod.rs:107-110]().
2.  **Sections**: `SectionHeaders` are parsed along with the string table (`strtab`) to resolve names [src/elf/mod.rs:111-112]().
3.  **Symbols**: Both standard `Symbols` and `DynamicSymbols` are extracted, the latter including `SymbolVersionTable` requirements [src/elf/mod.rs:113-118]().
4.  **Relocations & Notes**: These are extracted by passing a reference of the `ElfBytes` to the respective `try_from` methods [src/elf/mod.rs:120-121]().

Sources: [src/elf/mod.rs:102-124](), [src/elf/relocations.rs:18-45](), [src/elf/notes.rs:23-92]()

## Component Details

### Headers and Sections
- **FileHeaders**: Wraps `ElfFileHeader` and extracts fields like Class, Endianness, OS/ABI, and Entry point [src/elf/header.rs:11-108]().
- **ProgramHeaders**: Manages segment data. It includes a `human_readable` flag to toggle byte size formatting (e.g., using `ByteSize`) [src/elf/header.rs:112-163]().
- **SectionHeaders**: Maps section entries to their names using the ELF string table [src/elf/header.rs:167-218]().

### Symbols and Dynamic Linking
- **Symbols**: Standard symbol table parsing [src/elf/symbols.rs:10-15]().
- **DynamicSymbols**: Extends symbol parsing by checking for undefined symbols and looking up their version requirements in the `SymbolVersionTable` [src/elf/symbols.rs:68-126]().
- **Dynamic**: Parses the `_DYNAMIC` section tags (e.g., `DT_NEEDED`, `DT_INIT`) and their values [src/elf/dynamic.rs:7-37]().

### Relocations and Notes
- **Relocations**: Handles both `SHT_REL` and `SHT_RELA` (with addends) sections by flat-mapping section data into internal vectors [src/elf/relocations.rs:11-45]().
- **Notes**: Iterates through sections of type `SHT_NOTE`. It specifically handles `GnuAbiTag` (OS and ABI version) and `GnuBuildId` (formatted as hex strings), falling back to a raw hex description for unknown note types [src/elf/notes.rs:18-92]().

## Data Formatting Table

| Component | Key Data Extracted | Implementation File |
| :--- | :--- | :--- |
| **FileHeaders** | Arch, Entry Point, Header Sizes | [src/elf/header.rs]() |
| **ProgramHeaders** | Type, VirtAddr, Flags, Align | [src/elf/header.rs]() |
| **SectionHeaders** | Name, Addr, Offset, EntSiz | [src/elf/header.rs]() |
| **Symbols** | Name, Type, Bind, Visibility | [src/elf/symbols.rs]() |
| **DynamicSymbols** | Version Reqs, Type, Bind | [src/elf/symbols.rs]() |
| **Relocations** | Type, Symbol, Offset, Addend | [src/elf/relocations.rs]() |
| **Notes** | OS ABI, Build ID, Note Type | [src/elf/notes.rs]() |

Sources: [src/elf/header.rs:24-108](), [src/elf/symbols.rs:39-64](), [src/elf/relocations.rs:48-68](), [src/elf/notes.rs:50-87]()

## Readability Features

The `ProgramHeaders` and `SectionHeaders` structs provide a `toggle_readability()` method [src/elf/header.rs:121-123](), [src/elf/header.rs:178-180](). When enabled, sizes are formatted using the `bytesize` crate for easier human consumption (e.g., "1.2 MB" instead of raw bytes) [src/elf/header.rs:147-156]().

Sources: [src/elf/header.rs:112-181]()

---

# Page: File Information Handling

# File Information Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/file.rs](src/file.rs)
- [src/tracer.rs](src/tracer.rs)

</details>



This page documents how Binsider extracts, manages, and utilizes file metadata from binary files. The file information handling system serves as the foundation for both static and dynamic analysis features of Binsider by providing essential metadata about analyzed files.

## Overview

The file information handling system is responsible for extracting comprehensive metadata from binary files, making it available throughout the application. This includes file attributes such as permissions, ownership, size, timestamps, and other system-specific information. This metadata serves as a crucial starting point for binary analysis.

```mermaid
flowchart TD
    subgraph "File Information Flow"
        BinaryFile["Binary File"]
        FileInfoStruct["FileInfo Struct"]
        MetadataExtraction["Metadata Extraction"]
        PlatformSpecific["Platform-Specific Implementation"]
        
        BinaryFile -->|"input to"| MetadataExtraction
        MetadataExtraction -->|"populates"| FileInfoStruct
        PlatformSpecific -->|"controls"| MetadataExtraction
        
        subgraph "Extracted Information"
            BasicInfo["Basic Info (name, size)"]
            FileSystem["Filesystem Info (blocks, device, inode)"]
            Access["Access Info (permissions, owner)"]
            Dates["Date Info (access, modify, change)"]
        end
        
        FileInfoStruct -->|"contains"| BasicInfo
        FileInfoStruct -->|"contains"| FileSystem
        FileInfoStruct -->|"contains"| Access
        FileInfoStruct -->|"contains"| Dates
    end
    
    subgraph "Consumers"
        Analyzer["Analyzer"]
        ElfParser["Elf Struct"]
        Tracer["trace_syscalls()"]
    end
    
    FileInfoStruct -->|"used by"| Analyzer
    FileInfoStruct -->|"used by"| ElfParser
    FileInfoStruct -->|"used by"| Tracer
```

Sources: [src/file.rs:1-213](), [src/app.rs:30-49](), [src/tracer.rs:19-25]()

## FileInfo Structure

The `FileInfo` struct is the central component that encapsulates all information about a binary file. It includes both the binary data itself and extensive metadata about the file.

### Core Structure

The `FileInfo` struct contains three main categories of information:

1. **File Identity Information**: Basic file identification (path, name, bytes)
2. **File System Information**: System-level metadata (size, blocks, device ID, inode)
3. **Access & Timeline Information**: Permissions and timestamps

```mermaid
classDiagram
    class FileInfo {
        +path: &str
        +arguments: Option~Vec~&str~~
        +bytes: &[u8]
        +is_read_only: bool
        +name: String
        +size: String
        +blocks: u64
        +block_size: u64
        +device: u64
        +inode: u64
        +links: u64
        +access: FileAccessInfo
        +date: FileDateInfo
        +new(path, arguments, bytes) Result~Self~
        +open_file() Result~File~
    }
    
    class FileAccessInfo {
        +mode: String
        +uid: String
        +gid: String
    }
    
    class FileDateInfo {
        +access: String
        +modify: String
        +change: String
        +birth: String
    }
    
    FileInfo *-- FileAccessInfo
    FileInfo *-- FileDateInfo
```

Sources: [src/file.rs:18-70]()

### Metadata Structure

The following table summarizes the key metadata fields in the `FileInfo` struct:

| Field       | Description                                       | Platform Support |
|-------------|---------------------------------------------------|------------------|
| `path`        | Path to the binary file                           | All              |
| `arguments`   | Optional arguments for execution                  | All              |
| `bytes`       | Raw binary content                                | All              |
| `is_read_only`| Whether file is opened in read-only mode          | All              |
| `name`        | Filename portion of path                          | All              |
| `size`        | Human-readable file size                          | All              |
| `blocks`      | Number of allocated blocks                        | Unix-like        |
| `block_size`  | Size of each block                                | Unix-like        |
| `device`      | Device ID containing the file                     | Unix-like        |
| `inode`       | Inode number                                      | Unix-like        |
| `links`       | Number of hard links                              | Unix-like        |
| `access.mode` | File permissions (octal and symbolic)             | Unix-like        |
| `access.uid`  | User ID and name                                  | Unix-like        |
| `access.gid`  | Group ID and name                                 | Unix-like        |
| `date.access` | Last access timestamp                             | All              |
| `date.modify` | Last modification timestamp                       | All              |
| `date.change` | Last status change timestamp                      | Unix-like        |
| `date.birth`  | Creation timestamp                                | All (if supported)|

Sources: [src/file.rs:18-70](), [src/file.rs:75-153](), [src/file.rs:156-198]()

## File Information Extraction

The `FileInfo` struct extracts metadata directly from the filesystem using platform-specific APIs. The extraction process differs between Unix-like and Windows systems.

### Extraction Process

```mermaid
flowchart LR
    subgraph "File Information Extraction"
        FileInfo_new["FileInfo::new()"]
        PathArgsBytes["Path, Arguments, Bytes"]
        
        PathArgsBytes -->|"input to"| FileInfo_new
        
        subgraph "Platform Detection"
            direction TB
            PlatformCheck{"target_os?"}
            UnixImpl["Unix Implementation"]
            WindowsImpl["Windows Implementation"]
            
            PlatformCheck -->|"not windows"| UnixImpl
            PlatformCheck -->|"windows"| WindowsImpl
        end
        
        FileInfo_new --> PlatformCheck
        
        subgraph "Metadata Sources"
            FSMetadata["std::fs::metadata()"]
            SysinfoUsers["sysinfo::Users"]
            SysinfoGroups["sysinfo::Groups"]
            ChronoTime["chrono::DateTime"]
            
            UnixImpl -->|"calls"| FSMetadata
            WindowsImpl -->|"calls"| FSMetadata
            UnixImpl -->|"uses"| SysinfoUsers
            UnixImpl -->|"uses"| SysinfoGroups
            UnixImpl -->|"applies"| ChronoTime
            WindowsImpl -->|"applies"| ChronoTime
        end
        
        FileInfoResult["Populated FileInfo Struct"]
        
        UnixImpl --> FileInfoResult
        WindowsImpl --> FileInfoResult
    end
```

Sources: [src/file.rs:75-153](), [src/file.rs:156-198]()

### Platform-Specific Implementation

The `FileInfo::new()` method has two implementations based on the target platform:

1. **Unix-like Systems (`#[cfg(not(target_os = "windows"))]`)**:
   - Uses `std::os::unix::fs::MetadataExt` and `PermissionsExt` [src/file.rs:11-12]().
   - Extracts detailed permission bits and formats them into a string like `0755/rwxr-xr-x` [src/file.rs:97-109]().
   - Resolves UIDs and GIDs to usernames and group names using the `sysinfo` crate [src/file.rs:110-128]().
   - Includes Unix-specific fields like `blocks`, `blksize`, `dev`, `ino`, and `nlink` [src/file.rs:91-95]().
   - Calculates `change` time using `ctime` and `ctime_nsec` [src/file.rs:139-145]().

2. **Windows Systems (`#[cfg(target_os = "windows")]`)**:
   - Uses `std::os::windows::fs::MetadataExt` [src/file.rs:15]().
   - Marks Unix-specific fields (blocks, device, inode) as 0 or default [src/file.rs:171-175]().
   - Sets access information (mode, uid, gid) to "unsupported" [src/file.rs:176-180]().
   - Still provides common information like file size and timestamps (access, modify, birth) [src/file.rs:188-196]().

Sources: [src/file.rs:74-198]()

## File Access Handling

The `FileInfo` struct provides a method `open_file()` to obtain a `std::fs::File` handle. It attempts to open the file with write access first, falling back to read-only if necessary.

```mermaid
flowchart TD
    subgraph "File Opening Logic"
        OpenFile["FileInfo::open_file()"]
        TryReadWrite["OpenOptions::new().read(true).write(true)"]
        DecisionPoint{"Success?"}
        SetReadOnly["Set self.is_read_only = true"]
        TryReadOnly["File::open(self.path)"]
        ReturnFile["Return Result~File~"]
        
        OpenFile --> TryReadWrite
        TryReadWrite --> DecisionPoint
        DecisionPoint -->|"Ok(file)"| ReturnFile
        DecisionPoint -->|"Err"| SetReadOnly
        SetReadOnly --> TryReadOnly
        TryReadOnly --> ReturnFile
    end
```

Sources: [src/file.rs:201-212]()

## Integration with Analyzer and Tracer

The `FileInfo` struct is a core component of the `Analyzer` system and the dynamic tracer.

### Key Integration Points

1. **Analyzer Initialization**:
   - The `Analyzer` struct holds a `FileInfo` instance [src/app.rs:35]().
   - It uses `FileInfo.bytes` to initialize the ELF parser [src/app.rs:69]().

2. **Library Dependency Analysis**:
   - The `Analyzer::extract_libs` method uses `FileInfo.path` to determine the binary's dynamic library dependencies via `lddtree` [src/app.rs:84-110]().

3. **System Call Tracing**:
   - The function `trace_syscalls` takes a reference to `FileInfo` [src/tracer.rs:19]().
   - It extracts `file.path` and `file.arguments` to construct the command for the child process [src/tracer.rs:21-24]().
   - It uses `lurk_cli::run_tracee` to execute the binary defined in `FileInfo` [src/tracer.rs:29]().

```mermaid
flowchart TD
    subgraph "System Integration"
        FI["FileInfo Struct"]
        Analyzer["Analyzer Struct"]
        Tracer["trace_syscalls()"]
        
        FI -->|"path & bytes"| Analyzer
        FI -->|"path & arguments"| Tracer
        
        Analyzer -->|"uses bytes"| Elf["Elf Parser"]
        Analyzer -->|"uses path"| Ldd["lddtree (Dependencies)"]
        Tracer -->|"fork & exec"| Run["lurk_cli::run_tracee"]
    end
```

Sources: [src/app.rs:30-49](), [src/app.rs:60-81](), [src/tracer.rs:19-34]()

## Conclusion

The file information handling system in Binsider provides a platform-agnostic interface for accessing low-level filesystem metadata. By encapsulating raw bytes, execution arguments, and OS-specific attributes into the `FileInfo` struct, Binsider ensures that both static analysis (ELF parsing) and dynamic analysis (tracing) have a consistent source of truth regarding the target file.

---

# Page: Dynamic Analysis

# Dynamic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [src/file.rs](src/file.rs)
- [src/tracer.rs](src/tracer.rs)
- [website/src/content/docs/usage/dynamic-analysis.md](website/src/content/docs/usage/dynamic-analysis.md)

</details>



Dynamic analysis in `binsider` provides real-time visibility into a binary's execution by intercepting and recording system calls. This functionality is analogous to the `strace` utility, allowing users to observe how a program interacts with the kernel, filesystem, and network.

## Feature Configuration

The dynamic analysis subsystem is an optional component controlled by the `dynamic-analysis` feature flag.

- **Feature Flag**: `dynamic-analysis` [Cargo.toml:23-24]()
- **Dependency**: It relies on the `lurk-cli` crate for the underlying tracing engine [Cargo.toml:37]().
- **Platform Support**: Due to the reliance on `ptrace` and `fork`, this feature is primarily targeted at Linux systems. The `nix` crate is used to interface with these low-level Unix primitives [Cargo.toml:40]().

Sources: [Cargo.toml:22-40]()

## Core Architecture

The tracing logic is encapsulated in `src/tracer.rs`. It operates by spawning a dedicated thread to manage the lifecycle of the traced process, ensuring the TUI remains responsive during execution.

### Execution Flow

The following diagram maps the logical flow of a trace session to the specific code entities involved:

```mermaid
flowchart TD
    subgraph "src/tracer.rs"
        EntryPoint["trace_syscalls()"] --> Thread["thread::spawn"]
        Thread --> ForkCall["nix::unistd::fork()"]
        
        ForkCall --> |"Child Process"| RunTracee["lurk_cli::run_tracee()"]
        ForkCall --> |"Parent Process"| InitTracer["lurk_cli::Tracer::new()"]
        
        InitTracer --> RunTracer["tracer.run_tracer()"]
        RunTracer --> Summary["tracer.report_summary()"]
        Summary --> SendResult["event_sender.send(Event::TraceResult)"]
    end

    subgraph "src/tui/event.rs"
        EventEnum["Event::TraceResult(Result&lt;TraceData&gt;)"]
    end

    SendResult --> EventEnum
```

1. **Initialization**: `trace_syscalls` prepares the command arguments from `FileInfo` [src/tracer.rs:19-24]().
2. **Process Forking**: The system uses `nix::unistd::fork` to split the execution [src/tracer.rs:27]().
3. **Tracee (Child)**: Executes the target binary using `lurk_cli::run_tracee` [src/tracer.rs:29-31]().
4. **Tracer (Parent)**: 
    - Initializes a `lurk_cli::Tracer` with the child's PID [src/tracer.rs:36-49]().
    - Uses a `std::io::Cursor` to capture the output into memory buffers [src/tracer.rs:39]().
    - Executes the trace and generates a summary [src/tracer.rs:50-58]().
5. **Communication**: Results are wrapped in a `TraceData` struct and sent back to the main TUI loop via an `mpsc::Sender<Event>` [src/tracer.rs:61-63]().

Sources: [src/tracer.rs:19-72](), [src/file.rs:19-46]()

## Data Structures

The system relies on the `TraceData` structure to transport results from the background thread to the UI state.

| Structure | Location | Description |
| :--- | :--- | :--- |
| `TraceData` | `src/lib.rs` | Holds raw `Vec<u8>` buffers for `syscalls` (the log) and `summary` (statistics) [src/tracer.rs:14](). |
| `FileInfo` | `src/file.rs` | Provides the `path` and `arguments` required to launch the process [src/file.rs:21-23](). |
| `Event` | `src/tui/event.rs` | An enum variant `TraceResult` conveys the final `TraceData` or an `Error` [src/tracer.rs:13](). |

### Implementation Detail: `TraceData` and `Tracer`

The relationship between the analysis orchestrator and the tracing data is shown below:

```mermaid
classDiagram
    class TraceData {
        +Vec~u8~ syscalls
        +Vec~u8~ summary
    }

    class Tracer {
        +run_tracer()
        +report_summary()
        +set_output(writer)
    }

    class FileInfo {
        +String path
        +Option~Vec~ arguments
    }

    Tracer ..> TraceData : populates
    FileInfo <-- trace_syscalls : reads
    trace_syscalls ..> TraceData : produces
```

Sources: [src/tracer.rs:1-15](), [src/file.rs:19-46]()

## Integration with the TUI

The dynamic analysis results are fed back into the application's state management system.

1. **Async Execution**: The `trace_syscalls` function returns immediately after spawning the thread [src/tracer.rs:25]().
2. **Event Handling**: When the trace finishes, an `Event::TraceResult` is dispatched [src/tracer.rs:62]().
3. **State Update**: The TUI receives the event, extracts the `TraceData`, and updates the "Dynamic" tab view.
4. **Formatting**: The tracer uses `lurk_cli::StyleConfig` to apply ANSI colors to the output (PID in cyan, syscalls in bold white, etc.), which are later rendered in the TUI using `ansi-to-tui` [src/tracer.rs:40-47](), [Cargo.toml:41]().

### Summary Generation
After the primary execution finishes, the tracer is re-configured to output a summary report [src/tracer.rs:54-58](). This summary typically includes:
- Percentage of time spent per syscall.
- Total microseconds and seconds.
- Calls per second and error counts.

Sources: [src/tracer.rs:35-64](), [Cargo.toml:41]()

## Error Handling

Errors during the tracing process (e.g., failed `fork`, binary not found, or `ptrace` attachment failures) are captured as `Error::TraceError` [src/tracer.rs:30-33](). These errors are sent through the same `mpsc` channel as successful results, allowing the TUI to display an error popup to the user instead of crashing the background thread silently [src/tracer.rs:66-70]().

Sources: [src/tracer.rs:66-72](), [src/error.rs]()

---

# Page: Terminal User Interface

# Terminal User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tui/event.rs](src/tui/event.rs)
- [src/tui/mod.rs](src/tui/mod.rs)
- [src/tui/ui.rs](src/tui/ui.rs)

</details>



This document covers the terminal user interface (TUI) system used in binsider. It explains how the application's interface is structured, rendered, and how it processes user interactions. For information about the underlying binary analysis functionality, see [Core Functionality](#2) and [Analyzer System](#2.2).

## Overview

Binsider implements a terminal-based user interface using the [ratatui](https://ratatui.rs/) library. The TUI system provides a rich, interactive experience for analyzing binary files through multiple views including general information, static analysis, dynamic analysis, string extraction, and hexdump capabilities.

The TUI system is responsible for:
1. Setting up and managing the terminal environment.
2. Handling user input events (keyboard and mouse) and internal async events.
3. Maintaining application state via the `State` struct.
4. Rendering the interface based on current state using the `render` function.
5. Processing commands from user input.

Sources: [src/tui/mod.rs:26-38](), [src/tui/ui.rs:73-91](), [src/tui/state.rs:18-56]()

## TUI Architecture

The Terminal User Interface is built around several key components that work together:

### System Architecture Diagram

```mermaid
classDiagram
    class "Tui<B: Backend>" {
        +terminal: Terminal<B>
        +events: EventHandler
        +paused: bool
        +init()
        +draw(state: State)
        +toggle_pause()
        +exit()
    }
    
    class "State" {
        +analyzer: Analyzer
        +tab: Tab
        +list: SelectableList
        +input: Input
        +logo: Logo
        +run_command(command: Command)
        +handle_tab(tab: Tab)
    }
    
    class "EventHandler" {
        +sender: mpsc::Sender<Event>
        +receiver: mpsc::Receiver<Event>
        +key_input_disabled: Arc<AtomicBool>
        +next()
        +stop()
    }
    
    class "ui.rs" {
        +render(state, frame)
        +render_general_info()
        +render_static_analysis()
        +render_dynamic_analysis()
    }
    
    class "Command" {
        <<enumeration>>
        OpenRepo
        ShowDetails
        Next/Previous
        RunDynamicAnalysis
        Exit
    }
    
    "Tui<B: Backend>" *-- "EventHandler" : owns
    "Tui<B: Backend>" ..> "ui.rs" : calls render()
    "EventHandler" ..> "Event" : produces
    "State" ..> "Command" : processes
    "ui.rs" ..> "State" : reads
```

Sources: [src/tui/mod.rs:31-38](), [src/tui/state.rs:18-56](), [src/tui/event.rs:36-47](), [src/tui/command.rs:20-50]()

### Terminal Interface (`Tui`)

The `Tui` struct is the main entry point for the terminal interface. It handles terminal setup, drawing, and cleanup:

- **Initialization**: Enables raw mode and the alternate screen using `crossterm` [src/tui/mod.rs:57-71]().
- **Drawing**: The `draw` method calls `ui::render` to paint the current `State` onto the terminal frame [src/tui/mod.rs:77-80]().
- **Lifecycle**: Manages pausing (e.g., for external commands) and clean exit [src/tui/mod.rs:88-121]().

For details, see [UI Rendering](#3.1).

### State Management

The `State` struct maintains the application's data model and UI context:

- **Navigation**: Tracks the active `Tab` (General, Static, Dynamic, Strings, Hexdump) [src/tui/ui.rs:38-51]().
- **Data**: Holds the `Analyzer` instance which contains the parsed binary data [src/tui/state.rs:21-22]().
- **Logic**: The `run_command` method updates the state and triggers any necessary operations like filtering or tab switching [src/tui/state.rs:86-373]().

For details, see [State Management](#3.2).

### Event Handling

The `EventHandler` manages an asynchronous event loop in a separate thread:

- **Input**: Captures keyboard, mouse, and resize events via `crossterm` [src/tui/event.rs:69-77]().
- **Async Results**: Receives results from background tasks, such as `FileStrings` or `TraceResult` [src/tui/event.rs:24-28]().
- **Ticks**: Sends periodic `Tick` events to drive UI animations (like the logo) [src/tui/event.rs:79-82]().

For details, see [Event Handling](#3.3).

## User Interface Components

The UI is organized into tabs, each focusing on a different aspect of binary analysis.

### Functional Decomposition

```mermaid
graph TD
    subgraph "src/tui/ui.rs"
        Render["render()"] --> TabSwitch{state.tab}
        TabSwitch -->|"Tab::General"| General["render_general_info()"]
        TabSwitch -->|"Tab::StaticAnalysis"| Static["render_static_analysis()"]
        TabSwitch -->|"Tab::DynamicAnalysis"| Dynamic["render_dynamic_analysis()"]
        TabSwitch -->|"Tab::Strings"| Strings["render_strings()"]
        TabSwitch -->|"Tab::Hexdump"| Hex["heh.render_frame()"]
    end

    subgraph "src/tui/widgets/"
        General --> SelectableList["SelectableList"]
        Static --> SelectableList
        Strings --> Table["ratatui::Table"]
    end
```

Sources: [src/tui/ui.rs:148-169](), [src/tui/ui.rs:38-51]()

### Main Tabs

1.  **General Tab**: Displays file metadata (size, permissions) and library dependencies extracted via `lddtree` [src/tui/ui.rs:203-256]().
2.  **Static Analysis Tab**: Provides deep-dives into ELF structures including Program Headers, Section Headers, and Symbol Tables [src/tui/ui.rs:258-283]().
3.  **Dynamic Analysis Tab**: Displays system call traces if the binary is executed via the tracer [src/tui/ui.rs:817-930]().
4.  **Strings Tab**: Lists extracted strings with search and filtering capabilities [src/tui/ui.rs:1018-1104]().
5.  **Hexdump Tab**: Integrates the `heh` crate for a full hexadecimal view of the binary [src/tui/ui.rs:161-168]().

### Custom Widgets

Binsider uses specialized widgets for its unique requirements:
- **Logo**: An animated ASCII art logo using `tui-big-text` shown during startup [src/tui/ui.rs:75-91]().
- **SelectableList**: A custom widget for handling lists with descriptions and selection state [src/tui/widgets/list.rs]().

For details, see [Custom Widgets](#3.4).

## Interaction Flow

The interaction follows a cycle: `Event` -> `Command` -> `State Change` -> `Render`.

| Component | Role | File Reference |
| :--- | :--- | :--- |
| **EventHandler** | Listens for raw `CrosstermEvent` and wraps them in `Event`. | [src/tui/event.rs:60-85]() |
| **State::handle_event** | Maps `Event::Key` to a `Command` based on current context. | [src/tui/state.rs:375-446]() |
| **State::run_command** | Executes the logic for a `Command` (e.g., `Command::NextTab`). | [src/tui/state.rs:86-373]() |
| **ui::render** | Consumes the updated `State` to produce the next UI frame. | [src/tui/ui.rs:74-171]() |

Sources: [src/tui/mod.rs:77-80](), [src/tui/state.rs:86-446]()

---

# Page: UI Rendering

# UI Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tui/ui.rs](src/tui/ui.rs)
- [src/tui/widgets/list.rs](src/tui/widgets/list.rs)
- [src/tui/widgets/logo.rs](src/tui/widgets/logo.rs)
- [src/tui/widgets/mod.rs](src/tui/widgets/mod.rs)

</details>



This document describes the Terminal User Interface (TUI) rendering system in binsider. It covers how the application draws its interface components, manages layouts, and implements the various specialized display screens for binary analysis using the `ratatui` crate.

## Overview

Binsider uses the [ratatui](https://github.com/ratatui-org/ratatui) crate to create its terminal interface. The UI rendering system is responsible for creating the layout structure, drawing the main application components, and rendering specialized tabs for different analysis views.

The rendering process is driven by the application state, which contains all the data that needs to be displayed.

```mermaid
flowchart TD
    subgraph "UI Rendering Process"
        render["render(state, frame)"] --> checkLogo["state.logo.is_rendered?"]
        checkLogo -->|"False & 1 file"| renderLogo["frame.render_widget(&state.logo)"]
        checkLogo -->|"True"| layoutMain["Layout::new(Vertical)"]
        renderLogo --> endRender
        
        layoutMain --> renderHeader["Render Block with CARGO_PKG_NAME"]
        renderHeader --> renderTabs["Tabs::new(MAIN_TABS)"]
        renderTabs --> checkTab["match state.tab"]
        
        checkTab -->|"Tab::General"| renderGeneral["render_general_info()"]
        checkTab -->|"Tab::StaticAnalysis"| renderStatic["render_static_analysis()"]
        checkTab -->|"Tab::DynamicAnalysis"| renderDynamic["render_dynamic_analysis()"]
        checkTab -->|"Tab::Strings"| renderStrings["render_strings()"]
        checkTab -->|"Tab::Hexdump"| renderHex["state.analyzer.heh.render_frame()"]
        
        renderGeneral --> renderKeyBindings["render_key_bindings()"]
        renderStatic --> renderKeyBindings
        renderDynamic --> renderKeyBindings
        renderStrings --> renderKeyBindings
        renderHex --> renderKeyBindings
        
        renderKeyBindings --> endRender["End render"]
    end
```

Sources: [src/tui/ui.rs:74-171]()

## UI Components

Binsider's UI consists of several main components:

1.  **Main Tabs**: Navigation between different analysis modes defined in the `Tab` enum. [src/tui/ui.rs:39-51]()
2.  **Title Bar**: Shows application name, version, and the currently analyzed file path. [src/tui/ui.rs:101-147]()
3.  **Content Area**: Displays tab-specific content based on the selected `Tab`. [src/tui/ui.rs:148-169]()
4.  **Key Bindings**: A footer showing available keyboard shortcuts dynamically based on the current state. [src/tui/ui.rs:174-200]()

```mermaid
graph TD
    subgraph "Code Entity Space"
        UI_RS["src/tui/ui.rs"]
        STATE_STRUCT["State (src/tui/state.rs)"]
        TAB_ENUM["Tab (Enum)"]
        LOGO_WIDGET["Logo (src/tui/widgets/logo.rs)"]
        LIST_WIDGET["SelectableList (src/tui/widgets/list.rs)"]
    end

    subgraph "Visual Components"
        Header["Application Header"]
        TabNav["Tab Navigation (General, Static, etc.)"]
        MainArea["Main Content Area"]
        Footer["Key Bindings Footer"]
    end

    UI_RS -->|"calls"| render["render()"]
    render -->|"uses"| STATE_STRUCT
    render -->|"checks"| TAB_ENUM
    render -->|"draws"| Header
    render -->|"draws"| TabNav
    render -->|"delegates to"| MainArea
    render -->|"calls"| Footer
    STATE_STRUCT -->|"contains"| LOGO_WIDGET
    STATE_STRUCT -->|"contains"| LIST_WIDGET
```

Sources: [src/tui/ui.rs:18-71](), [src/tui/state.rs:24-65](), [src/tui/widgets/list.rs:5-10]()

### Tab System

The application uses a tab-based navigation system defined by the `Tab` enum:

| Tab | Index | Header | Purpose |
| :--- | :--- | :--- | :--- |
| `General` | 0 | "General" | File metadata and library dependencies. |
| `StaticAnalysis` | 1 | "Static" | ELF structure details (headers, symbols, etc.). |
| `DynamicAnalysis` | 2 | "Dynamic" | System call traces via `lurk`. |
| `Strings` | 3 | "Strings" | Extracted strings from the binary. |
| `Hexdump` | 4 | "Hexdump" | Hexadecimal view via the `heh` crate. |

Sources: [src/tui/ui.rs:39-57](), [src/tui/ui.rs:60-71]()

## Main Rendering Function

The core of the UI system is the `render` function in `src/tui/ui.rs`. It orchestrates the entire rendering process:

1.  **Logo Animation**: If `state.logo.is_rendered` is false and only one file is loaded, it renders the `Logo` widget. The logo is considered "rendered" after 500ms. [src/tui/ui.rs:75-91]()
2.  **Main Layout**: Divides the frame into a header (length 3) and a content area (remaining space). [src/tui/ui.rs:92-98]()
3.  **Header Rendering**: Draws the application name, version, and the path of the analyzed file(s). [src/tui/ui.rs:101-147]()
4.  **Tab Delegation**: Based on `state.tab`, it calls specialized functions like `render_general_info`, `render_static_analysis`, etc. [src/tui/ui.rs:148-169]()
5.  **Key Bindings**: Always renders the key bindings footer unless there is a conflict with the input line width. [src/tui/ui.rs:170-171]()

Sources: [src/tui/ui.rs:74-171]()

## Layout Management

Binsider uses `ratatui::layout::Layout` to divide the screen. Constraints like `Constraint::Percentage`, `Constraint::Length`, and `Constraint::Min` are used to define the proportions of UI elements.

Example of the primary vertical split:
```rust
let chunks = Layout::new(
    Direction::Vertical,
    [Constraint::Length(3), Constraint::Min(0)],
)
.margin(1)
.split(frame.area());
```
Sources: [src/tui/ui.rs:92-98]()

## Tab-Specific Rendering

### General Information Tab
The `render_general_info` function displays:
*   A large ASCII-style logo (using `tui_big_text`). [src/tui/ui.rs:240-256]()
*   File metadata (size, permissions, timestamps) extracted into `state.list`. [src/tui/ui.rs:260-295]()
*   Library dependencies in a table. [src/tui/ui.rs:341-395]()

### Static Analysis Tab
The `render_static_analysis` function manages a complex layout showing:
*   **ELF File Headers**: Top-left block. [src/tui/ui.rs:619-661]()
*   **Notes**: Top-right block. [src/tui/ui.rs:662-710]()
*   **ELF Info Sub-tabs**: A bottom block showing Program Headers, Section Headers, Symbols, etc., selectable via `ELF_INFO_TABS`. [src/tui/ui.rs:711-814]()

### Strings Tab
The `render_strings` function displays a table of extracted strings. It handles:
*   **Loading State**: Shows a "Loading..." message if `state.analyzer.strings` is empty. [src/tui/ui.rs:820-835]()
*   **Search Highlighting**: Uses `highlight_search_result` to colorize matches within the strings. [src/tui/ui.rs:895-912]()

### Dynamic Analysis Tab
The `render_dynamic_analysis` function displays system call traces. If the `dynamic-analysis` feature is disabled, it shows a "not compiled with dynamic analysis" message. [src/tui/ui.rs:1018-1124]()

## Special UI Elements

### Logo Widget
The `Logo` struct in `src/tui/widgets/logo.rs` implements the `Widget` trait. It uses `ansi_to_tui` to parse a hardcoded ANSI string representing the binsider mascot.

Sources: [src/tui/widgets/logo.rs:29-55]()

### SelectableList
A custom wrapper around `ratatui::widgets::TableState` that facilitates navigation (next, previous, first, last) through a vector of items.

Sources: [src/tui/widgets/list.rs:5-10](), [src/tui/widgets/list.rs:46-73]()

### Details Popup
When a user interacts with a list item (e.g., a symbol or section), a popup can be rendered using the `tui_popup` crate. This is managed within specific tab renderers when `state.show_popup` is true.

Sources: [src/tui/ui.rs:957-1016]()

### Search Highlighting
The `highlight_search_result` function takes a string and a query, returning a `Line` containing `Span`s where the query matches are highlighted with a specific color (usually yellow).

Sources: [src/tui/ui.rs:1128-1156]()

## Summary Table of Rendering Logic

| Feature | Code Entity | File |
| :--- | :--- | :--- |
| **Entry Point** | `render()` | `src/tui/ui.rs` |
| **Main Tabs** | `MAIN_TABS` / `Tab` | `src/tui/ui.rs` |
| **ELF Tabs** | `ELF_INFO_TABS` | `src/tui/ui.rs` |
| **Logo** | `Logo` struct | `src/tui/widgets/logo.rs` |
| **Stateful List** | `SelectableList` | `src/tui/widgets/list.rs` |
| **Search Highlighting** | `highlight_search_result()` | `src/tui/ui.rs` |

Sources: [src/tui/ui.rs:19-51](), [src/tui/ui.rs:74-74](), [src/tui/widgets/logo.rs:29-32](), [src/tui/widgets/list.rs:5-10]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tui/command.rs](src/tui/command.rs)
- [src/tui/state.rs](src/tui/state.rs)

</details>



This page explains how the application state is managed and updated in the `binsider` terminal UI. It covers the central state structure, command processing, and how state changes affect the UI rendering.

## Overview of State Management

The state management system in Binsider follows a unidirectional data flow pattern. User inputs generate events, which are converted to commands, which update the application state, which then determines what is displayed in the UI.

Title: Unidirectional Data Flow
```mermaid
flowchart LR
    subgraph "InputSpace"["Input Space"]
        UserInput["User Input"] --> Events["Event (src/tui/event.rs)"]
        Events --> Commands["Command (src/tui/command.rs)"]
    end
    
    subgraph "LogicSpace"["Logic Space"]
        Commands --> StateUpdates["State::run_command()"]
        StateUpdates --> InternalState["State (src/tui/state.rs)"]
    end
    
    subgraph "OutputSpace"["Output Space"]
        InternalState --> UIRendering["render() (src/tui/ui.rs)"]
        UIRendering --> Display["Terminal Display"]
    end
    
    Display --> UserInput
```

Sources: [src/tui/state.rs:86-90](), [src/tui/command.rs:21-50](), [src/tui/event.rs:13-34]()

## State Structure

The application state is encapsulated in the `State` struct, which holds all the data needed to render the UI and respond to user interactions.

Title: State Entity Relationship
```mermaid
classDiagram
    class State {
        +bool running
        +Analyzer analyzer
        +Tab tab
        +usize info_index
        +usize block_index
        +SelectableList list
        +bool show_heh
        +bool show_details
        +Input input
        +bool input_mode
        +bool strings_loaded
        +bool system_calls_loaded
        +usize dynamic_scroll_index
        +usize general_scroll_index
        +usize notes_scroll_index
        +usize headers_scroll_index
        +Color accent_color
        +Logo logo
    }
    
    class Tab {
        <<enumeration>>
        General
        StaticAnalysis
        DynamicAnalysis
        Strings
        Hexdump
    }
    
    class Command {
        <<enumeration>>
        Input(InputCommand)
        Hexdump(HexdumpCommand)
        Next(ScrollType, usize)
        Previous(ScrollType, usize)
        HumanReadable
    }
    
    State --> Tab : "tab field"
    State ..> Command : "processed by run_command"
```

The `State` struct manages:

1.  **UI Control Flow**:
    *   `running`: Determines if the application loop should continue [src/tui/state.rs:21]().
    *   `tab`: Currently selected `Tab` (General, StaticAnalysis, DynamicAnalysis, Strings, Hexdump) [src/tui/state.rs:25]().
    *   `input_mode`: Whether input mode is active for search/filtering [src/tui/state.rs:39]().
    *   `show_details`: Whether to show detailed information popups [src/tui/state.rs:35]().
    *   `show_heh`: Controls the visibility of the hexdump editor integration [src/tui/state.rs:33]().

2.  **Analysis Data**:
    *   `analyzer`: The core `Analyzer` instance providing the underlying binary data [src/tui/state.rs:23]().
    *   `strings_loaded`: Flag indicating string extraction completion [src/tui/state.rs:41]().
    *   `system_calls_loaded`: Flag indicating system call tracing completion [src/tui/state.rs:43]().

3.  **View State**:
    *   `list`: A `SelectableList` containing the currently displayed items (e.g., dependencies or ELF symbols) [src/tui/state.rs:31]().
    *   `dynamic_scroll_index`, `general_scroll_index`, etc.: Dedicated scroll positions for different UI panes [src/tui/state.rs:45-51]().
    *   `info_index`: Index for sub-tabs in ELF info [src/tui/state.rs:27]().
    *   `block_index`: Index for static analysis blocks [src/tui/state.rs:29]().

4.  **UI Appearance**:
    *   `accent_color`: The primary color used for UI highlights [src/tui/state.rs:53]().
    *   `logo`: The `Logo` widget state for the home screen [src/tui/state.rs:55]().

Sources: [src/tui/state.rs:19-56](), [src/tui/ui.rs:153-174]()

## Command Processing System

The `Command` enum defines all possible actions that can update the state. Commands are processed by the `run_command` method.

Title: Command to State Flow
```mermaid
flowchart TD
    subgraph "Event Conversion"
        Key["KeyEvent"] -->|"From trait"| Cmd["Command"]
        Mouse["MouseEvent"] -->|"From trait"| Cmd
    end
    
    subgraph "State::run_command()"
        Cmd --> MatchCmd{Match Command}
        MatchCmd -->|"Input"| HandleInput["Update input field / mode"]
        MatchCmd -->|"Hexdump"| HandleHex["analyzer.heh.handle_input()"]
        MatchCmd -->|"Next/Previous"| HandleNav["Update scroll/index"]
        MatchCmd -->|"HumanReadable"| HandleReadable["Toggle human_readable"]
    end
    
    HandleInput --> TabSync["handle_tab()"]
    HandleNav --> TabSync
    HandleReadable --> TabSync
    
    subgraph "State::handle_tab()"
        TabSync --> Filter["Apply search filter"]
        Filter --> Populate["Populate state.list"]
    end
```

The command system handles:

1.  **Navigation**: `Command::Next` and `Command::Previous` update indices based on `ScrollType` (Tab, Table, List, or Block) [src/tui/command.rs:27-29]().
2.  **Input Handling**: `InputCommand` handles focus, confirmation, and text entry for search functionality [src/tui/command.rs:121-132]().
3.  **Hexdump Controls**: `HexdumpCommand` wraps input for the integrated `heh` editor, including custom overrides for search and jump-to-byte windows [src/tui/command.rs:151-164]().
4.  **Readability Toggles**: `Command::HumanReadable` toggles the format of data (e.g., sizes in bytes vs. KB/MB) [src/tui/command.rs:49]().

Sources: [src/tui/command.rs:21-50](), [src/tui/state.rs:86-126](), [src/tui/state.rs:127-194]()

## Tab-Specific State Management

The `handle_tab` method is the central logic for synchronizing state with the currently active view. It ensures that `state.list` contains the correct data for the active tab.

| Tab | State Logic (`handle_tab`) |
| :--- | :--- |
| **General** | Extracts file info and shared libraries via `analyzer.extract_libs()` [src/tui/state.rs:379-385](). |
| **Static Analysis** | Switches between ELF components (Headers, Sections, Symbols) based on `info_index` and applies search filters [src/tui/state.rs:392-416](). |
| **Dynamic Analysis** | Filters the list of system calls based on the search `input` [src/tui/state.rs:417-427](). |
| **Strings** | Extracts binary strings and filters them by the current search query [src/tui/state.rs:428-442](). |
| **Hexdump** | Switches to hexdump mode by setting `show_heh = true` [src/tui/state.rs:443-447](). |

Sources: [src/tui/state.rs:376-449]()

## Hexdump Integration

Hexdump management is unique because it delegates control to the `heh` library. When the `Hexdump` tab is active, `State` passes events through `HexdumpCommand` to `analyzer.heh`.

*   **Focus Management**: The state checks if `heh` is focusing specific sub-windows like `Window::Search` or `Window::JumpToByte` to decide how to route input [src/tui/state.rs:138-144]().
*   **Read-Only Protection**: If the file is read-only, `HexdumpCommand::parse` intercepts save attempts and issues a warning instead of passing the command to the editor [src/tui/command.rs:173-181]().

Sources: [src/tui/state.rs:127-151](), [src/tui/command.rs:168-193]()

## State Initialization and Lifecycle

1.  **Creation**: `State::new` initializes all indices to 0, sets the default tab, and performs the first `handle_tab()` call to populate data [src/tui/state.rs:60-83]().
2.  **Execution**: The main loop calls `run_command` for every event [src/tui/state.rs:86]().
3.  **Termination**: Setting `running = false` (triggered by `Command::Exit`) causes the application to break the main loop [src/tui/state.rs:200]().

Sources: [src/tui/state.rs:59-83](), [src/tui/command.rs:77]()

---

# Page: Event Handling

# Event Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib.rs](src/lib.rs)
- [src/tui/event.rs](src/tui/event.rs)
- [src/tui/mod.rs](src/tui/mod.rs)

</details>



This document details the event handling system in Binsider, focusing on how user inputs and system events are processed to drive the terminal user interface (TUI). The event handling subsystem is responsible for capturing keyboard and mouse inputs, processing timer ticks, and managing asynchronous operations like string extraction and system call tracing.

For information about the state management that consumes these events, see [State Management](#3.2). For details about UI rendering that displays the results of these events, see [UI Rendering](#3.1).

## Event System Architecture

The event handling system in Binsider consists of three main components:

1.  **EventHandler**: Captures raw terminal events in a dedicated thread.
2.  **Event Types**: Defines the various events that can occur in the application.
3.  **Command System**: Translates raw events into semantic application commands.
4.  **State Event Processing**: Executes commands to update application state.

### Event Propagation Flow
The following diagram illustrates how raw inputs and signals transition from the "Natural Language Space" (user actions) into "Code Entity Space" (enums and structs).

```mermaid
flowchart TD
    subgraph "Natural Language Space (User/System Actions)"
        UserKeyPress["User presses a Key"]
        UserMouse["User scrolls/clicks Mouse"]
        TimePasses["Time interval elapsed"]
        AsyncDone["Background Task finishes"]
    end

    subgraph "Code Entity Space (src/tui/event.rs)"
        EventHandler["EventHandler::new()"]
        EventEnum["Event (Enum)"]
        Sender["mpsc::Sender<Event>"]
        Receiver["mpsc::Receiver<Event>"]
    end

    subgraph "Code Entity Space (src/tui/state.rs & src/tui/command.rs)"
        CommandEnum["Command (Enum)"]
        RunCmd["State::run_command()"]
    end

    UserKeyPress -->|"crossterm::event::read()"| EventHandler
    UserMouse -->|"crossterm::event::read()"| EventHandler
    TimePasses -->|"tick_rate duration"| EventHandler
    AsyncDone -->|"sender.send()"| Sender

    EventHandler -->|"sender.send()"| EventEnum
    EventEnum -->|"EventHandler::next()"| Receiver
    Receiver -->|"match Event"| CommandEnum
    CommandEnum -->|"Command::from(key_event)"| RunCmd
```
Sources: [src/tui/event.rs:14-31](), [src/tui/event.rs:49-93](), [src/tui/state.rs:85-102]()

## Event Types

The event system defines several types of events that can occur in the application via the `Event` enum.

```mermaid
classDiagram
    class Event {
        <<enumeration>>
        Tick
        Key(KeyEvent)
        Mouse(MouseEvent)
        Resize(u16, u16)
        FileStrings(Result<Vec<(String, u64)>>)
        Trace
        TraceResult(Result<TraceData>)
        Restart(Option<PathBuf>)
    }

    class EventHandler {
        +sender: mpsc::Sender~Event~
        +receiver: mpsc::Receiver~Event~
        +key_input_disabled: Arc~AtomicBool~
        +new(tick_rate: u64)
        +next() Result~Event~
        +stop()
    }

    EventHandler ..> Event : manages
```

| Event Type | Description | Origin |
|------------|-------------|--------|
| `Tick` | Regular time interval event (default 250ms) | `EventHandler` thread loop [src/tui/event.rs:79-82]() |
| `Key(KeyEvent)` | Keyboard input event | `crossterm::event::read()` [src/tui/event.rs:71]() |
| `Mouse(MouseEvent)` | Mouse input event | `crossterm::event::read()` [src/tui/event.rs:72]() |
| `Resize(u16, u16)` | Terminal resize event | `crossterm::event::read()` [src/tui/event.rs:73]() |
| `FileStrings` | Result of asynchronous string extraction | `Analyzer::extract_strings` [src/lib.rs:79]() |
| `Trace` | Request to begin system call tracing | `state.run_command` [src/lib.rs:115]() |
| `TraceResult` | Result of asynchronous system call tracing | `tracer::trace_syscalls` [src/lib.rs:121]() |
| `Restart` | Request to restart TUI with a new file path | Navigation to new binary [src/lib.rs:136]() |

Sources: [src/tui/event.rs:14-31](), [src/lib.rs:88-152]()

## EventHandler Component

The `EventHandler` is responsible for capturing terminal events in a separate thread and making them available to the application through an `mpsc` channel.

### Thread Loop Implementation
The `EventHandler` initializes a background thread that uses `crossterm::event::poll` to wait for inputs. If no input is received within the `timeout` (calculated from the `tick_rate`), it sends an `Event::Tick`.

Key logic includes:
- **Input Disabling**: If `key_input_disabled` is true, the thread sleeps and ignores terminal events [src/tui/event.rs:66-68]().
- **Polling**: Uses `event::poll(timeout)` to check for available events [src/tui/event.rs:69]().
- **Sending**: Sends wrapped `CrosstermEvent` variants into the `mpsc::Sender` [src/tui/event.rs:71-75]().

Sources: [src/tui/event.rs:36-107]()

## Command System Integration

The main loop in `src/lib.rs` receives events from `EventHandler` and translates them into semantic commands before updating the application state.

### Input Modes and Context
The translation of `Event::Key` to `Command` depends on the current state of the TUI:
1.  **Input Mode**: If `state.input_mode` is active (e.g., searching), keys are parsed as `InputCommand` [src/lib.rs:91-92]().
2.  **Hexdump Mode**: If `state.show_heh` is active, keys are parsed as `HexdumpCommand` [src/lib.rs:93-97]().
3.  **Normal Mode**: Otherwise, keys are converted directly to standard `Command` variants [src/lib.rs:99]().

Sources: [src/lib.rs:88-102]()

## Complete Event Flow

This diagram illustrates the lifecycle of an event from a user action to a state change and UI re-render.

```mermaid
sequenceDiagram
    participant User
    participant Terminal as "crossterm"
    participant EH as "EventHandler (Thread)"
    participant Main as "src/lib.rs (Main Loop)"
    participant State as "State (src/tui/state.rs)"
    participant Tui as "Tui (src/tui/mod.rs)"

    User->>Terminal: Presses Key 'j'
    Terminal->>EH: event::read() -> Key(j)
    EH->>Main: mpsc::Sender::send(Event::Key(j))
    Main->>Main: tui.events.next() -> Event::Key(j)
    Main->>State: run_command(Command::Next(List, 1))
    State->>State: Increment list index
    Main->>Tui: tui.draw(&mut state)
    Tui->>User: Render updated selection
```

### Asynchronous Event Handling
Binsider uses the event channel to handle long-running tasks without freezing the UI:
- **String Extraction**: `Analyzer::extract_strings` takes the `sender` and sends `Event::FileStrings` when done [src/lib.rs:79]().
- **Tracing**: When `Event::Trace` is received, the TUI is paused (`tui.toggle_pause()`), and `tracer::trace_syscalls` is called with the `sender` [src/lib.rs:115-118](). Once tracing completes, `Event::TraceResult` is sent back to resume the UI [src/lib.rs:121-133]().

Sources: [src/lib.rs:78-81](), [src/lib.rs:114-133](), [src/tui/mod.rs:88-99]()

## Key Components Reference

| Component | File | Description |
|-----------|------|-------------|
| `Event` | [src/tui/event.rs:14-31]() | Enum defining all TUI and background task events. |
| `EventHandler` | [src/tui/event.rs:36-47]() | Struct managing the background thread and mpsc channels. |
| `Tui::toggle_pause` | [src/tui/mod.rs:88-99]() | Disables `key_input_disabled` and resets terminal for external processes (like tracer). |
| `start_tui` | [src/lib.rs:68-158]() | The main application loop that orchestrates event reception and state updates. |

The event handling system ensures that Binsider remains responsive by offloading input polling to a background thread and using a unified channel for both user inputs and asynchronous analysis results.

---

# Page: Custom Widgets

# Custom Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tui/command.rs](src/tui/command.rs)
- [src/tui/state.rs](src/tui/state.rs)
- [src/tui/widgets/list.rs](src/tui/widgets/list.rs)
- [src/tui/widgets/logo.rs](src/tui/widgets/logo.rs)
- [src/tui/widgets/mod.rs](src/tui/widgets/mod.rs)

</details>



## Purpose and Scope

This document details the custom UI widgets implemented in `binsider` for its Terminal User Interface (TUI). These widgets extend the standard components provided by the `ratatui` library, offering specialized functionality tailored to binary analysis, such as ANSI-encoded branding and stateful navigation logic. This page covers the implementation, data flow, and integration of these widgets within the `ratatui` rendering pipeline.

## Widget System Overview

Binsider's custom widgets are located in `src/tui/widgets/` and are designed to work within the standard `ratatui` frame-based rendering loop. They bridge the gap between raw binary analysis data and interactive terminal elements.

### Code Entity Mapping

The following diagram maps the logical UI components to their specific implementation structs and traits within the codebase.

**UI Component to Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Branding["Startup Logo"]
        Navigation["Interactive Lists"]
        HexView["Hexadecimal Viewer"]
    end

    subgraph "Code Entity Space"
        LogoStruct["Logo Struct [src/tui/widgets/logo.rs]"]
        ListStruct["SelectableList Struct [src/tui/widgets/list.rs]"]
        HehWindow["heh::windows::Window [src/tui/state.rs]"]
    end

    Branding --> LogoStruct
    Navigation --> ListStruct
    HexView --> HehWindow

    LogoStruct -- "implements" --> RatatuiWidget["ratatui::widgets::Widget"]
    ListStruct -- "wraps" --> TableState["ratatui::widgets::TableState"]
```
Sources: [src/tui/widgets/mod.rs:1-6](), [src/tui/widgets/logo.rs:43-44](), [src/tui/widgets/list.rs:5-10](), [src/tui/state.rs:12-12]()

## Custom Widget Types

### Logo Widget

The `Logo` widget handles the display of the `binsider` brand identity. Unlike standard text widgets, it processes raw ANSI escape codes to render high-fidelity block art.

#### Implementation Details
- **Data Source**: The logo is stored as a raw string constant containing ANSI color and block character sequences [src/tui/widgets/logo.rs:12-24]().
- **Rendering**: It implements the `Widget` trait for `&Logo` [src/tui/widgets/logo.rs:43-44](). It uses the `ansi-to-tui` crate via the `IntoText` trait to convert raw ANSI into a renderable `ratatui::text::Text` object [src/tui/widgets/logo.rs:45-46]().
- **State**: It tracks `init_time` and `is_rendered` to manage startup transitions [src/tui/widgets/logo.rs:29-32]().

#### Layout Logic
The widget occupies a fixed area defined by `WIDTH` (20) and `HEIGHT` (12) [src/tui/widgets/logo.rs:25-26](). It also appends a "Loading..." message centered horizontally below the logo [src/tui/widgets/logo.rs:47-53]().

Sources: [src/tui/widgets/logo.rs:1-62]()

### SelectableList Widget

`SelectableList<T>` is a generic, stateful wrapper around `ratatui::widgets::TableState`. It is used for every interactive list in the application, including ELF sections, symbols, and strings.

#### Data Flow and Navigation
The widget encapsulates the logic for scrolling and selection, providing a higher-level API than raw `TableState`.

**List Navigation Data Flow**
```mermaid
sequenceDiagram
    participant Command as "Command [src/tui/command.rs]"
    participant State as "State [src/tui/state.rs]"
    participant SList as "SelectableList [src/tui/widgets/list.rs]"
    participant TState as "ratatui::widgets::TableState"

    Command->>State: Command::Next(ScrollType::List, amount)
    State->>SList: next(amount)
    Note over SList: Calculate index with wraparound
    SList->>TState: select(Some(new_index))
    State->>SList: selected()
    SList-->>State: Return Option<&T>
```

#### Key Methods
- `next(amount)` / `previous(amount)`: Handles index calculation with saturating arithmetic and wraparound logic (e.g., jumping from the last item back to the first) [src/tui/widgets/list.rs:46-73]().
- `first()` / `last()`: Quickly jumps to the boundaries of the `items` vector [src/tui/widgets/list.rs:35-43]().
- `selected()`: Safely retrieves a reference to the currently highlighted item [src/tui/widgets/list.rs:31-33]().

Sources: [src/tui/widgets/list.rs:5-74](), [src/tui/command.rs:59-62](), [src/tui/state.rs:31-31]()

## Integration with the TUI Pipeline

Custom widgets are integrated into the `State` struct, which acts as the single source of truth for the UI [src/tui/state.rs:19-56]().

| Widget | State Field | Purpose |
| :--- | :--- | :--- |
| `Logo` | `state.logo` | Displayed during the initial load or "General" tab [src/tui/state.rs:55-55](). |
| `SelectableList` | `state.list` | Stores the items for the currently active tab (e.g., ELF Sections) [src/tui/state.rs:31-31](). |

### Input Handling Integration
The TUI translates raw `KeyEvent` and `MouseEvent` into `Command` variants [src/tui/command.rs:52-117](). These commands are then dispatched to the widgets via the `State::run_command` function [src/tui/state.rs:86-90]().

For example, pressing `j` or `Down` triggers `Command::Next(ScrollType::List, 1)` [src/tui/command.rs:59-59](), which ultimately calls the `next()` method on the `SelectableList` stored in the application state.

Sources: [src/tui/state.rs:19-90](), [src/tui/command.rs:19-117]()

## Summary

The `binsider` custom widget system provides:
1.  **Visual Identity**: Via the ANSI-based `Logo` widget.
2.  **Interactive Navigation**: Via the generic `SelectableList` which abstracts `TableState` management.
3.  **Extensibility**: The modular structure in `src/tui/widgets/` allows for new specialized binary visualization components to be added without disrupting the core rendering loop.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This guide provides essential information for developers who want to contribute to or extend the `binsider` project. It covers the development environment setup, project structure, build system, and coding standards.

## Development Environment Setup

To contribute to `binsider`, you'll need to set up a development environment with the following prerequisites:

1.  **Rust Toolchain**: Binsider requires Rust 1.74.1 or later. [Cargo.toml:13-13]()
2.  **Git**: For version control.
3.  **Optional: Nix**: For reproducible builds using the provided `flake.nix`. [flake.nix:1-42]()

### Setting Up the Development Environment

```bash
# Clone the repository
git clone https://github.com/orhun/binsider
cd binsider

# Build the project
cargo build

# Run tests
cargo test
```

Sources: [CONTRIBUTING.md:53-61]()

## Project Structure

Binsider follows a modular architecture organized into several key components. The logic is split between the core analysis engine and the TUI layer.

### Codebase Organization

The following diagram maps high-level system components to their corresponding code entities:

**System Component to Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Entry["Application Entry"]
        Analysis["Binary Analysis Engine"]
        UI["Terminal User Interface"]
        ErrorSys["Error Handling"]
    end

    subgraph "Code Entity Space"
        Entry --> Main["src/main.rs"]
        Entry --> Lib["src/lib.rs"]
        
        Analysis --> AnalyzerStruct["src/app.rs: Analyzer"]
        Analysis --> ELFHandler["src/elf/"]
        Analysis --> TracerMod["src/tracer.rs"]
        
        UI --> TuiStruct["src/tui/mod.rs: Tui"]
        UI --> StateStruct["src/tui/state.rs: State"]
        UI --> EventLoop["src/tui/event.rs: EventHandler"]
        
        ErrorSys --> ErrorEnum["src/error.rs: Error"]
    end
```
Sources: [ARCHITECTURE.md:10-33](), [src/app.rs:26-40](), [src/tui/mod.rs:30-36](), [src/error.rs:4-39]()

For a detailed breakdown of directories and file responsibilities, see [Project Structure](#4.3).

## Build System and Configuration

`binsider` uses Cargo as its primary build tool, with additional support for Nix through flakes. It utilizes feature flags to manage platform-specific functionality like dynamic analysis.

### Feature Flags and Profiles

| Feature | Description | Default |
|---------|-------------|---------|
| `dynamic-analysis` | Enables system call tracing via `lurk-cli` | Enabled |

The project defines optimized release profiles to ensure a small binary size, using `lto = true`, `codegen-units = 1`, and `strip = true`. [Cargo.toml:64-69]()

For details, see [Build System](#4.1).

Sources: [Cargo.toml:22-24](), [Cargo.toml:62-74]()

## CI/CD Pipeline

The project employs a robust CI/CD pipeline via GitHub Actions to ensure code quality across 15 different build targets.

**CI/CD Workflow Overview**
```mermaid
flowchart LR
    Trigger["Push / PR"] --> CI["ci.yml"]
    
    subgraph "Verification"
        CI --> Format["rustfmt"]
        CI --> Lints["clippy"]
        CI --> Tests["cargo test"]
        CI --> MSRV["MSRV Check"]
    end
    
    subgraph "Deployment"
        CI --> CD["cd.yml"]
        CD --> Release["GitHub Release"]
        CD --> Crates["Crates.io"]
    end
```
Sources: [.github/workflows/ci.yml:1-320](), [.github/workflows/cd.yml:1-135]()

For details, see [CI/CD Pipeline](#4.2).

## Error Handling

`binsider` uses a centralized error handling approach with a custom `Error` enum. It leverages the `thiserror` crate to provide descriptive error messages and easy conversion from standard library errors.

```rust
pub enum Error {
    IoError(std::io::Error),
    ElfError(elf::Error),
    StringsError(rust_strings::Error),
    // ...
}
```

For details, see [Error Handling](#4.4).

Sources: [src/error.rs:4-39]()

## Library Usage

While primarily a CLI tool, `binsider` exposes its core analysis engine as a library. Developers can use the `Analyzer` and `FileInfo` structs to programmatically inspect binaries.

```rust
use binsider::prelude::*;

let analyzer = Analyzer::new(file_info)?;
```

For details, see [Library Usage](#4.5).

Sources: [src/prelude.rs:1-10](), [examples/demo.rs:1-20]()

## Development Workflow

Contributors should adhere to the following standards:

1.  **Commit Messages**: Follow [Conventional Commits](https://www.conventionalcommits.org/). [CONTRIBUTING.md:19-35]()
2.  **Formatting**: Run `cargo fmt --all` before submitting. [CONTRIBUTING.md:83-87]()
3.  **Lints**: Ensure `cargo clippy` passes with no warnings. [CONTRIBUTING.md:65-69]()
4.  **Tests**: Add tests for new features in `tests/` or as unit tests. [CONTRIBUTING.md:71-75]()

Sources: [CONTRIBUTING.md:1-88]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/workflows/flake-update.yml](.github/workflows/flake-update.yml)
- [.gitignore](.gitignore)
- [Cargo.toml](Cargo.toml)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [rustfmt.toml](rustfmt.toml)

</details>



This document describes the build system and configuration options for the `binsider` project. It covers the different build methods, how to customize compilation, and how to create distributable packages. For information about the continuous integration and deployment processes, see [CI/CD Pipeline](#4.2).

## Cargo-based Build

The primary build system for `binsider` uses Cargo, Rust's package manager and build tool. The project targets Rust edition 2021 with a Minimum Supported Rust Version (MSRV) of 1.88.0 [Cargo.toml:12-13]().

### Build Configuration Data Flow

The following diagram illustrates how `Cargo.toml` configuration translates into build artifacts.

**Diagram: Cargo Build Configuration Flow**
```mermaid
graph TD
    subgraph "Cargo.toml [Project Manifest]"
        Manifest["Cargo.toml"] 
        Profiles["Build Profiles"]
        Feats["Feature Flags"]
    end
    
    subgraph "Code Entities"
        Lurk["lurk-cli dependency"]
        Nix["nix (ptrace/signal)"]
        Ratatui["ratatui 0.30.0"]
    end

    Manifest -->|defines| Profiles
    Manifest -->|defines| Feats
    
    Feats -->|"dynamic-analysis"| Lurk
    Feats -->|"default"| Feats
    
    Profiles -->|"release"| ReleaseBinary["binsider (optimized/stripped)"]
    Profiles -->|"dev"| DevBinary["binsider (debug/unoptimized)"]
    
    Lurk -->|used in| Tracer["src/tracer.rs"]
    Nix -->|used in| Tracer
    Ratatui -->|used in| UI["src/tui/ui.rs"]
```
Sources: [Cargo.toml:1-77](), [src/tracer.rs:1-10](), [src/tui/ui.rs:1-10]()

### Project Metadata
The project defines standard metadata used by `crates.io` and for binary identification:
- **Version**: 0.3.2 [Cargo.toml:3]()
- **License**: MIT OR Apache-2.0 [Cargo.toml:6]()
- **Repository**: https://github.com/orhun/binsider [Cargo.toml:9]()

### Features
`binsider` uses Cargo features to manage heavy or platform-specific dependencies:

| Feature | Default | Description | Required Dependencies |
|---------|---------|-------------|----------------------|
| `dynamic-analysis` | Yes | Enables system call tracing via `ptrace` | `lurk-cli` [Cargo.toml:23-24]() |

To build without dynamic analysis (e.g., for environments where `ptrace` is restricted):
```bash
cargo build --no-default-features
```
Sources: [Cargo.toml:22-24]()

### Dependencies
The project relies on a specific set of crates for its TUI and analysis capabilities:
- **TUI**: `ratatui` (0.30.0) [Cargo.toml:27](), `tui-big-text` [Cargo.toml:45](), and `ansi-to-tui` [Cargo.toml:41]().
- **Analysis**: `elf` (0.8.0) [Cargo.toml:30](), `rust-strings` [Cargo.toml:31](), and `lddtree` [Cargo.toml:50]().
- **System**: `nix` (0.30.1) with `ptrace` and `signal` features [Cargo.toml:40]().

### Build Profiles
The project heavily optimizes the release profile to ensure high performance during binary analysis.

| Profile | `opt-level` | `debug` | `lto` | `codegen-units` | `strip` | `panic` |
|---------|-------------|---------|-------|-----------------|---------|---------|
| `dev` | 0 | true | - | - | - | abort [Cargo.toml:57-60]() |
| `release` | 3 | false | true | 1 | true | unwind [Cargo.toml:66-72]() |

The `release` profile uses Link Time Optimization (`lto = true`) and restricts `codegen-units` to 1 to maximize optimization across the entire crate, while `strip = true` removes symbol information to reduce binary size [Cargo.toml:70-72]().

## Nix-based Build

`binsider` provides a `flake.nix` for reproducible builds and development environments.

**Diagram: Nix Flake Build Logic**
```mermaid
graph TD
    subgraph "flake.nix [Nix Logic]"
        Naersk["naersk'.buildPackage"]
        Inputs["Inputs: nixpkgs, naersk, flake-utils"]
    end

    subgraph "Nix Packages"
        PkgDefault["packages.default"]
        PkgRelease["packages.binsider"]
        PkgDebug["packages.binsider-debug"]
    end

    Inputs --> Naersk
    Naersk -->|"release = true"| PkgRelease
    Naersk -->|"release = false"| PkgDebug
    PkgRelease --> PkgDefault
```
Sources: [flake.nix:1-36]()

The Nix build system:
- Utilizes the `naersk` library to handle Cargo builds within the Nix sandbox [flake.nix:4-7]().
- Provides a `default` package which maps to the optimized release build [flake.nix:31]().
- Includes a `checks.check` output that validates the debug build during CI [flake.nix:33]().
- Maintains pinned dependencies via `flake.lock` [flake.lock:1-121]().

Automated updates to the Nix environment are handled weekly via the `Update Nix flake` GitHub Action [flake-update.yml:1-5]().

## Development Configuration

### Formatting and Linting
- **rustfmt**: Configured via `rustfmt.toml`. It uses Rust edition 2021, a `max_width` of 100, and enables shorthand for field initialization and `try` patterns [rustfmt.toml:1-7]().
- **EditorConfig**: Standardizes indentation (4 spaces for `.rs`, 2 spaces for `.yml`) across different IDEs [.editorconfig:1-15]().

### Local Build Commands
For local development, use the following commands:
```bash
# Standard debug build
cargo build

# Optimized release build
cargo build --release

# Build using Nix
nix build .#binsider
```

The build artifacts are generated in the `/target/` directory (for Cargo) or `/result` (for Nix), both of which are ignored by version control [.gitignore:2, 8]().

Sources: [rustfmt.toml:1-7](), [.editorconfig:1-15](), [.gitignore:1-9]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/cd.yml](.github/workflows/cd.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/website.yml](.github/workflows/website.yml)
- [codecov.yml](codecov.yml)
- [committed.toml](committed.toml)
- [typos.toml](typos.toml)
- [website/src/content/docs/installation/binary-releases.md](website/src/content/docs/installation/binary-releases.md)
- [website/src/content/docs/installation/build-from-source.md](website/src/content/docs/installation/build-from-source.md)
- [website/src/content/docs/installation/crates-io.md](website/src/content/docs/installation/crates-io.md)

</details>



This document describes the Continuous Integration and Continuous Deployment pipeline implemented in the binsider project. It covers how code changes are validated, tested, built, and deployed to various distribution channels. For information about the build system itself, see [Build System](#4.1).

## Overview

The binsider project implements a comprehensive CI/CD pipeline using GitHub Actions to automate testing, code quality checks, binary building, and deployment processes. This ensures that code contributions maintain quality standards while providing automated releases to multiple distribution channels.

```mermaid
flowchart LR
    subgraph "Source Control"
        Commit["Git Commit"] --> PullRequest["Pull Request"]
        PullRequest --> Merge["Merge to Main"]
        Merge --> Release["Tag Release"]
    end

    subgraph "Continuous Integration (ci.yml)"
        PullRequest --> BuildTest["Build & Test"]
        PullRequest --> CodeChecks["Code Quality Checks"]
        
        CodeChecks --> CommitFormat["Commit Format (committed.toml)"]
        CodeChecks --> CodeFormat["Code Formatting (rustfmt)"]
        CodeChecks --> Clippy["Clippy Lints"]
        CodeChecks --> Dependencies["Dependency Check (deny.toml)"]
        CodeChecks --> Typos["Typo Detection (typos.toml)"]
    end

    subgraph "Continuous Deployment (cd.yml)"
        Release --> BinaryBuilds["Binary Builds (cross)"]
        Release --> CratesIO["Crates.io Publish (cargo publish)"]
        
        BinaryBuilds --> LinuxBuilds["Linux Builds"]
        BinaryBuilds --> MacOSBuilds["macOS Builds"]
        BinaryBuilds --> WindowsBuilds["Windows Builds"]
        
        LinuxBuilds --> GitHubRelease["GitHub Release (upload-release-action)"]
        MacOSBuilds --> GitHubRelease
        WindowsBuilds --> GitHubRelease
    end

    subgraph "Website Deployment (website.yml)"
        Merge --> WebsiteBuild["Build Website (withastro/action)"]
        WebsiteBuild --> WebsiteDeploy["Deploy to GitHub Pages"]
    end
```

Sources: [.github/workflows/ci.yml:1-13](), [.github/workflows/cd.yml:1-7](), [.github/workflows/website.yml:1-12]()

## Continuous Integration Workflow

The CI workflow runs on every pull request targeting the `main` branch, every push to the `main` branch, and on a weekly schedule (cron) to ensure dependencies remain up to date [.github/workflows/ci.yml:3-11]().

### Build Matrix

The project is built for 15 different targets across Linux, Windows, and macOS to ensure cross-platform compatibility [.github/workflows/ci.yml:15-110]().

| OS | Target | All Features |
|----|--------|--------------|
| Ubuntu 22.04 | x86_64-unknown-linux-gnu | true |
| Ubuntu 22.04 | x86_64-unknown-linux-musl | true |
| Ubuntu 22.04 | aarch64-unknown-linux-gnu | true |
| Ubuntu 22.04 | riscv64gc-unknown-linux-gnu | true |
| Ubuntu 22.04 | i686-unknown-linux-gnu | false |
| Ubuntu 22.04 | i686-unknown-linux-musl | false |
| Ubuntu 22.04 | aarch64-unknown-linux-musl | false |
| Windows 2022 | x86_64-pc-windows-msvc | false |
| macOS 14 | aarch64-apple-darwin | false |

Sources: [.github/workflows/ci.yml:21-110]()

### Testing and Code Coverage

The `test` job runs on `ubuntu-latest` and uses `cargo-llvm-cov` to generate code coverage reports in LCOV format [.github/workflows/ci.yml:175-193](). These reports are then uploaded to Codecov [.github/workflows/ci.yml:197-206](). Coverage targets and thresholds (50-75% range) are defined in `codecov.yml` [codecov.yml:1-14]().

Sources: [.github/workflows/ci.yml:174-206](), [codecov.yml:1-14]()

### Code Quality Checks

The pipeline enforces several quality gates:

- **Commit Format**: Uses `crate-ci/committed` to enforce conventional commits [.github/workflows/ci.yml:222-226](), configured in `committed.toml` [committed.toml:1-17]().
- **Code Format**: Validates `rustfmt` compliance [.github/workflows/ci.yml:239-240]().
- **Clippy**: Runs `cargo clippy` to catch common mistakes and enforce idiomatic Rust [.github/workflows/ci.yml:257-268]().
- **MSRV**: Verifies that the code builds on the Minimum Supported Rust Version (1.74.1) [.github/workflows/ci.yml:284-297]().
- **Cargo Deny**: Checks for security vulnerabilities, license compliance, and duplicate dependencies [.github/workflows/ci.yml:311-319]().
- **Typos**: Scans the codebase for spelling errors using `typos.toml` to handle false positives like "ratatui" [.github/workflows/ci.yml:251-252](), [typos.toml:1-8]().

Sources: [.github/workflows/ci.yml:207-319](), [committed.toml:1-17](), [typos.toml:1-8]()

## Continuous Deployment Workflow

The CD workflow is triggered when a new version tag (e.g., `v*.*.*`) is pushed [.github/workflows/cd.yml:3-6]().

### Release Pipeline

```mermaid
flowchart TB
    Tag["Push v*.*.* Tag"] --> Build["Cargo Build --release"]
    Build --> Cross["Cross-Compilation (use-cross)"]
    Cross --> Package["Prepare Release Assets"]
    Package --> Sign["GPG Sign (Linux/macOS)"]
    Sign --> Cliff["Generate Changelog (git-cliff)"]
    Cliff --> Upload["Upload to GitHub Releases"]
    Upload --> Crates["Publish to crates.io"]

    subgraph "Asset Preparation"
        Asset1["binsider binary"]
        Asset2["LICENSE/README"]
        Asset3["SHA512 Sums"]
    end
```

Sources: [.github/workflows/cd.yml:9-197]()

### Release Signing and Assets

For non-Windows platforms, releases are signed using a GPG key provided via secrets [.github/workflows/cd.yml:155-164](). Linux/macOS releases are packaged as `.tar.gz` with accompanying `.sha512` checksums, while Windows releases are packaged as `.zip` files [.github/workflows/cd.yml:144-153]().

The release body is automatically generated by `git-cliff-action`, which parses the commit history to create a changelog [.github/workflows/cd.yml:165-182]().

Sources: [.github/workflows/cd.yml:144-182](), [website/src/content/docs/installation/binary-releases.md:9-14]()

## Website Deployment

The website workflow handles the documentation portal at `binsider.dev`.

1. **Link Checking**: Uses `lychee-action` to verify all documentation links in `website/src/content/docs/` [.github/workflows/website.yml:24-36]().
2. **Build**: Uses `withastro/action` to build the Astro-based site [.github/workflows/website.yml:37-47]().
3. **Deploy**: Deploys the built assets to GitHub Pages on every push to `main` or new version tag [.github/workflows/website.yml:48-60]().

Sources: [.github/workflows/website.yml:1-60]()

## Dependency Management

The project uses GitHub Dependabot to keep dependencies up to date. It is configured to check for updates weekly across three ecosystems:
- `github-actions` for CI/CD workflows [.github/dependabot.yml:3-6]().
- `npm` for the website frontend [.github/dependabot.yml:7-13]().
- `cargo` for the Rust core application [.github/dependabot.yml:14-20]().

Sources: [.github/dependabot.yml:1-21]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [examples/demo.rs](examples/demo.rs)
- [src/lib.rs](src/lib.rs)
- [src/prelude.rs](src/prelude.rs)
- [website/src/content/docs/extras/library.md](website/src/content/docs/extras/library.md)

</details>



This document provides a technical overview of the `binsider` project's file and directory organization. It explains how the codebase is structured into logical modules and how data flows between them.

## Overview

The `binsider` project is organized as a Rust library with a binary entry point. The core logic is decoupled from the user interface, allowing the analysis engine to be used independently.

```mermaid
graph TD
    subgraph "Repository Root"
        Cargo["Cargo.toml"]
        Src["src/ (Source)"]
        Tests["tests/ (Integration)"]
        Examples["examples/"]
        Website["website/ (Astro)"]
    end
    
    Src --> Main["main.rs (Binary)"]
    Src --> Lib["lib.rs (Library)"]
    Src --> App["app.rs (Core)"]
    Src --> TUI["tui/ (UI)"]
    Src --> ELF["elf/ (Parsers)"]
```

Sources: [src/lib.rs:7-30](), [Cargo.toml:1-25]()

## Source Directory Layout (`src/`)

The `src/` directory contains the primary implementation of the application. The project follows a modular design where `lib.rs` serves as the central hub for module declarations.

| File/Directory | Responsibility | Code Entities |
| :--- | :--- | :--- |
| `main.rs` | Entry point | Calls `run()` in `lib.rs` |
| `lib.rs` | Orchestration | `run()`, `start_tui()` |
| `app.rs` | Analysis Engine | `Analyzer`, `extract_libs()`, `extract_strings()` |
| `args.rs` | CLI Parsing | `Args` struct (using `clap`) |
| `file.rs` | File Handling | `FileInfo` struct, metadata collection |
| `error.rs` | Error System | `Error` enum, `Result` alias |
| `tracer.rs` | Dynamic Analysis | `trace_syscalls()`, `TraceData` |
| `prelude.rs` | Internal API | Re-exports common types for internal use |
| `elf/` | ELF Specifics | Parsing headers, sections, symbols |
| `tui/` | UI Layer | `Tui`, `State`, `EventHandler`, `render()` |

Sources: [src/lib.rs:7-30](), [src/app.rs:1-10](), [src/error.rs:1-40]()

### Core Logic and Data Flow

The following diagram maps high-level system operations to specific code entities within the `src/` directory.

```mermaid
sequenceDiagram
    participant CLI as "args.rs (Args)"
    participant Lib as "lib.rs (run/start_tui)"
    participant Core as "app.rs (Analyzer)"
    participant ELF as "elf/ (Elf)"
    participant TUI as "tui/state.rs (State)"

    CLI->>Lib: Parses CLI arguments
    Lib->>Core: Initializes Analyzer with FileInfo
    Core->>ELF: Parses binary headers/sections
    Lib->>TUI: Creates State(Analyzer)
    TUI->>Core: Calls extract_strings() / extract_libs()
    Core-->>TUI: Returns Analysis Results via Events
```

Sources: [src/lib.rs:41-65](), [src/lib.rs:68-81](), [src/app.rs:20-50]()

## Analysis Components

### Analyzer and File Handling
The `Analyzer` struct in `src/app.rs` is the central coordinator for all binary analysis tasks. It consumes a `FileInfo` object from `src/file.rs`, which contains the raw bytes and filesystem metadata of the target binary.

Sources: [src/app.rs:25-45](), [src/file.rs:10-25]()

### ELF Parsing (`src/elf/`)
This subdirectory contains specialized modules for deep inspection of the ELF format. It implements the `Property` trait and various `Info` enums to standardize how headers, symbols, and relocations are represented in the TUI.

Sources: [src/lib.rs:14](), [src/app.rs:32-35]()

### Dynamic Analysis (`src/tracer.rs`)
Dynamic analysis is feature-gated via the `dynamic-analysis` flag. It integrates with `lurk-cli` to perform system call tracing.

- **Trigger**: `Event::Trace` in the main loop [src/lib.rs:115-119]().
- **Execution**: `tracer::trace_syscalls` runs the binary and captures output [src/lib.rs:118]().
- **Feedback**: Results are sent back via `Event::TraceResult` [src/lib.rs:121-133]().

Sources: [src/lib.rs:23-24](), [src/lib.rs:114-135]()

## TUI Architecture (`src/tui/`)

The TUI is built using `ratatui` and follows an event-driven state machine pattern.

```mermaid
graph LR
    subgraph "Code Entities: TUI"
        Handler["EventHandler (event.rs)"]
        State["State (state.rs)"]
        UI["render (ui.rs)"]
        Cmd["Command (command.rs)"]
    end

    Handler -- "Event::Key" --> Cmd
    Cmd -- "run_command()" --> State
    State -- "mutates" --> State
    UI -- "reads" --> State
    State -- "draw()" --> UI
```

Sources: [src/lib.rs:80-105](), [src/tui/state.rs:1-50](), [src/tui/ui.rs:1-20]()

## Examples and Library Usage

The `examples/` directory demonstrates how to use `binsider` as a library. Specifically, `examples/demo.rs` shows how to:
1. Initialize an `Analyzer` [examples/demo.rs:21]().
2. Create a `State` object [examples/demo.rs:22]().
3. Integrate the `binsider::tui::ui::render` function into a custom `ratatui` loop [examples/demo.rs:29-31]().

Sources: [examples/demo.rs:1-56](), [website/src/content/docs/extras/library.md:18-43]()

## Website Structure (`website/`)

The documentation and landing page are located in the `website/` directory, built using the Astro framework.
- **Content**: Markdown files in `src/content/docs/` provide the prose for the online documentation.
- **Layouts**: Define the visual structure for blog posts and guides.
- **Integration**: The website provides a bridge between the GitHub repository and the user-facing `binsider.dev` site.

Sources: [website/src/content/docs/extras/library.md:1-16]()

## Error Handling (`src/error.rs`)

The project uses a centralized `Error` enum to wrap various failure modes:
- `IoError`: Filesystem or terminal IO issues.
- `ElfError`: Failures in parsing binary structures.
- `TraceError`: Issues during dynamic analysis.
- `LddError`: Failures when resolving shared library dependencies.

Sources: [src/error.rs:1-39]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [src/error.rs](src/error.rs)

</details>



This document provides an overview of the error handling system in Binsider, explaining how errors are defined, propagated, and managed throughout the codebase. Understanding this error handling approach is essential for both using Binsider effectively and contributing to its development.

## Error System Overview

Binsider implements a centralized error handling system using Rust's `thiserror` crate. This provides a consistent approach to error management across the application, allowing for better error reporting and handling. The project also integrates `better-panic` to provide more informative panic backtraces during development and crashes.

```mermaid
flowchart TD
    subgraph "Error Propagation Flow"
        OriginalErrors["Original Errors"] --> |"#[from] attribute conversion"| CentralError["Error Enum (src/error.rs)"]
        CentralError --> |"Result&lt;T&gt; type alias"| FunctionResults["Function Results"]
        FunctionResults --> |"? operator usage"| ErrorPropagation["Error Propagation"]
        ErrorPropagation --> |"pattern matching"| ErrorHandling["Error Handling (TUI/Logic)"]
    end
```

Sources: [src/error.rs:1-40](), [Cargo.toml:29-44]()

## Error Type Definition

The core of Binsider's error handling is the `Error` enum defined in `src/error.rs`. This enum centralizes all possible error types that can occur in the application, from low-level I/O to domain-specific ELF parsing errors:

```rust
#[derive(Debug, ThisError)]
pub enum Error {
    #[error("IO error: `{0}`")]
    IoError(#[from] std::io::Error),
    
    #[error("Unable to locate binary: `{0}`")]
    WhichError(#[from] which::Error),
    
    #[error("Channel receive error: `{0}`")]
    ChannelReceiveError(#[from] std::sync::mpsc::RecvError),
    
    #[error("Channel send error: `{0}`")]
    ChannelSendError(String),
    
    // ...
}
```

The enum leverages the `thiserror` crate's `#[error]` attribute to provide formatted error messages and the `#[from]` attribute to enable automatic conversion from standard library and third-party error types.

A custom `Result` type alias is also defined to simplify error handling throughout the codebase:

```rust
pub type Result<T> = std::result::Result<T, Error>;
```

Sources: [src/error.rs:1-40]()

## Error Types Hierarchy

The following diagram illustrates the relationship between Binsider's custom error types and the external error types they wrap. It bridges the natural language error categories to the specific `Error` variants and their underlying crate types.

```mermaid
classDiagram
    class Error {
        <<enumeration>>
        IoError(std::io::Error)
        WhichError(which::Error)
        ChannelReceiveError(RecvError)
        ChannelSendError(String)
        ElfError(ParseError)
        StringsError(String)
        HexdumpError(String)
        TraceError(String)
        IntParseError(TryFromIntError)
        LddError(lddtree::Error)
    }
    
    class "std::io::Error" {
        +kind() ErrorKind
    }
    
    class "which::Error" {
        +CannotFindBinaryPath
    }
    
    class "elf::parse::ParseError" {
        +InvalidMagic
    }
    
    class "lddtree::Error" {
        +Io(std::io::Error)
    }
    
    Error *-- "std::io::Error" : "from std::io"
    Error *-- "which::Error" : "from which crate"
    Error *-- "elf::parse::ParseError" : "from elf crate"
    Error *-- "lddtree::Error" : "from lddtree crate"
```

Sources: [src/error.rs:5-36](), [Cargo.toml:29-50]()

## Error Propagation and Recovery

Binsider uses the `?` operator for standard propagation, but also employs specific strategies for recovery in the TUI to prevent the entire application from crashing when a single analysis component fails.

### Pattern Matching for Recovery

In the TUI event loop, errors from asynchronous tasks (like system call tracing) are captured and transformed into displayable state rather than being propagated to a panic.

```mermaid
flowchart TD
    subgraph "Event Handling (src/tui/event.rs)"
        E["Event::TraceResult(Result)"] --> M{"Match Result"}
        M -->|Ok| S["Update State with Data"]
        M -->|Err| R["Format Error as Red String"]
        R --> D["Display Error in Trace Tab"]
    end
```

### Automatic Conversion Flow

The use of `#[from]` in `src/error.rs` allows the following flow when interacting with external libraries:

1.  **ELF Parsing**: `elf::parse::ParseError` is automatically converted to `Error::ElfError` via the `?` operator [src/error.rs:19-20]().
2.  **Binary Discovery**: `which::Error` is converted to `Error::WhichError` when searching for executable paths [src/error.rs:10-11]().
3.  **Dependency Analysis**: `lddtree::Error` is converted to `Error::LddError` [src/error.rs:34-35]().

Sources: [src/error.rs:1-36]()

## Panic Handling

Binsider integrates `better-panic` to improve the developer experience during unrecoverable errors. This is typically initialized at the application entry point to ensure that any `panic!` calls result in a human-readable backtrace rather than a standard cryptic dump.

In `Cargo.toml`, the panic strategy is configured differently based on the profile:
- **Dev Profile**: `panic = "abort"` for immediate termination [Cargo.toml:60]().
- **Release Profile**: `panic = "unwind"` to allow for potential cleanup [Cargo.toml:69]().

Sources: [Cargo.toml:44](), [Cargo.toml:57-72]()

## Error Testing

The codebase includes unit tests to ensure that error formatting and conversion logic remain correct.

```rust
#[cfg(test)]
mod tests {
    use super::*;
    use pretty_assertions::assert_eq;
    use std::io::Error as IoError;

    #[test]
    fn test_error() {
        let message = "your computer is on fire!";
        let error = Error::from(IoError::other(message));
        assert_eq!(format!("IO error: `{message}`"), error.to_string());
        // ...
    }
}
```

Sources: [src/error.rs:41-57]()

## Common Error Scenarios

| Error Variant | Cause | Source Code Entity |
| :--- | :--- | :--- |
| `IoError` | Filesystem access failure | `std::io::Error` |
| `ElfError` | Malformed or non-ELF binary | `elf::parse::ParseError` |
| `WhichError` | Target binary not in PATH | `which::Error` |
| `StringsError` | Failed to extract UTF-8/UTF-16 strings | `src/error.rs:23` |
| `LddError` | Shared library resolution failure | `lddtree::Error` |
| `TraceError` | `ptrace` or `lurk` failure | `src/error.rs:29` |

Sources: [src/error.rs:5-36]()

---

# Page: Library Usage

# Library Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/demo.rs](examples/demo.rs)
- [src/lib.rs](src/lib.rs)
- [src/prelude.rs](src/prelude.rs)
- [website/src/content/docs/extras/library.md](website/src/content/docs/extras/library.md)

</details>



## Introduction

This document explains how to use `binsider` as a library in other Rust projects. While primarily a standalone binary analysis tool, its core logic and TUI components are exported to allow integration into other applications, specifically those built with the [ratatui](https://ratatui.rs) framework.

Sources: [website/src/content/docs/extras/library.md:1-7](), [src/lib.rs:1-11]()

## Library Architecture

The library is structured to separate the analysis engine (`Analyzer`) from the UI state management (`State`) and the actual rendering logic.

```mermaid
graph TD
    subgraph "Client Application"
        Main["main.rs"]
        Ratatui["ratatui::Terminal"]
    end
    
    subgraph "binsider Library Space"
        direction TB
        Prelude["binsider::prelude"]
        Analyzer["Analyzer (src/app.rs)"]
        State["State (src/tui/state.rs)"]
        Render["render() (src/tui/ui.rs)"]
        Event["Event (src/tui/event.rs)"]
        FileInfo["FileInfo (src/file.rs)"]
    end

    Main -->|"imports"| Prelude
    Main -->|"initializes"| FileInfo
    FileInfo -->|"passed to"| Analyzer
    Analyzer -->|"held by"| State
    Main -->|"calls"| Render
    Render -->|"reads"| State
    State -->|"receives"| Event
    Ratatui -->|"provides frame to"| Render
```

Sources: [src/lib.rs:7-31](), [src/prelude.rs:1-8](), [examples/demo.rs:5-31]()

## Getting Started

To use `binsider` as a library, add it to your `Cargo.toml` along with `ratatui`:

```toml
[dependencies]
binsider = "0.1"
ratatui = "0.28"
```

### The Prelude Module

The `binsider::prelude` module provides a convenient way to import the core types required for integration.

| Re-exported Module | Purpose |
| :--- | :--- |
| `super::app::*` | Access to `Analyzer` and analysis logic. |
| `super::error::*` | Access to `Result` and `Error` types. |
| `super::file::*` | Access to `FileInfo` for binary loading. |
| `super::tui::state::*` | Access to `State` for UI management. |
| `super::tui::command::*` | Access to `Command` for input processing. |
| `super::tui::ui::*` | Access to `render()` and UI tabs. |

Sources: [src/prelude.rs:1-8](), [website/src/content/docs/extras/library.md:9-21]()

## Integration Workflow

The following sequence diagram illustrates the lifecycle of a `binsider` library integration, based on the `examples/demo.rs` implementation.

```mermaid
sequenceDiagram
    participant App as "Client Application"
    participant FI as "FileInfo (src/file.rs)"
    participant AZ as "Analyzer (src/app.rs)"
    participant ST as "State (src/tui/state.rs)"
    participant UI as "render() (src/tui/ui.rs)"

    App->>FI: FileInfo::new(path, args, bytes)
    FI-->>App: file_info
    App->>AZ: Analyzer::new(file_info, min_len, files)
    AZ-->>App: analyzer
    App->>ST: State::new(analyzer, accent_color)
    ST-->>App: state
    
    loop Main Loop
        App->>UI: render(&mut state, frame)
        Note right of UI: Draws TUI widgets based on State
        App->>ST: run_command(command, sender)
        Note right of ST: Updates internal state/tab
    end
```

Sources: [src/lib.rs:60-70](), [examples/demo.rs:12-31]()

## Implementation Details

### 1. Data Preparation
The library requires binary data to be wrapped in a `FileInfo` struct before being passed to the `Analyzer`.

```rust
let file_data = fs::read(&path)?;
let file_info = FileInfo::new(
    path.to_str().unwrap_or_default(),
    None, // Optional CLI arguments for dynamic analysis
    file_data.as_slice(),
)?;
let analyzer = Analyzer::new(file_info, 15, vec![])?;
```

Sources: [src/lib.rs:60-63](), [examples/demo.rs:15-21]()

### 2. State Management
The `State` struct is the central hub for the UI. It tracks the active tab, search queries, and filtering.

```rust
let mut state = State::new(analyzer, None)?; // None uses default accent color
```

Sources: [src/lib.rs:70](), [examples/demo.rs:22]()

### 3. Rendering Integration
The library does not own the terminal loop. You must call `binsider::tui::ui::render` inside a `ratatui` terminal draw closure.

```rust
terminal.draw(|frame: &mut Frame| {
    binsider::tui::ui::render(&mut state, frame);
})?;
```

Sources: [examples/demo.rs:29-31](), [website/src/content/docs/extras/library.md:30-32]()

### 4. Event and Command Handling
User inputs (like key presses) must be converted into `Command` enums and passed to the `State`. Asynchronous results (like string extraction) are handled via a channel.

```rust
// In the event loop
let command = Command::from(key_event);
state.run_command(command, sender.clone())?;

// Handling background string extraction results
if let Ok(Event::FileStrings(strings)) = receiver.try_recv() {
    state.strings_loaded = true;
    state.analyzer.strings = Some(strings?.into_iter().map(|(v, l)| (l, v)).collect());
}
```

Sources: [src/lib.rs:88-113](), [examples/demo.rs:39-51]()

## Advanced Usage

### Dynamic Analysis
If the `dynamic-analysis` feature is enabled, the library can trigger system call tracing. This requires passing an event sender to `tracer::trace_syscalls`.

```rust
#[cfg(feature = "dynamic-analysis")]
{
    state.system_calls_loaded = false;
    tracer::trace_syscalls(&state.analyzer.file, sender.clone());
}
```

Sources: [src/lib.rs:114-119]()

### Tab Control
The active view can be controlled programmatically using `State::set_tab`.

```rust
state.set_tab(Tab::Strings); // Switch to the strings extraction view
```

Sources: [src/lib.rs:73](), [examples/demo.rs:48-50]()

## Demo Reference
For a complete, working example of library usage, refer to `examples/demo.rs`. It demonstrates a minimal `ratatui` application that embeds the `binsider` analyzer and UI.

Sources: [examples/demo.rs:1-56]()

---

# Page: Website

# Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/astro.config.mjs](website/astro.config.mjs)
- [website/public/apple-touch-icon.png](website/public/apple-touch-icon.png)
- [website/src/content/docs/index.mdx](website/src/content/docs/index.mdx)

</details>



The Binsider website (https://binsider.dev) serves as the primary technical documentation hub and landing page for the project. Built using the **Astro** framework with the **Starlight** documentation engine, it provides a centralized location for installation guides, usage manuals, and project updates.

## Website Architecture

The site architecture leverages a modern static site generator (SSG) approach. It integrates **Tailwind CSS** for styling and uses custom Astro components to override default Starlight behaviors.

```mermaid
graph TD
    subgraph "Astro Framework [astro.config.mjs]"
        ST["starlight() Integration"] --> COMP["Custom Components"]
        ST --> SIDE["Sidebar Configuration"]
        TW["@astrojs/tailwind"] --> CSS["Tailwind Styles"]
    end

    subgraph "Component Mapping [src/components/]"
        COMP --> H1["Head.astro"]
        COMP --> H2["Header.astro"]
        COMP --> H3["Hero.astro"]
        COMP --> H4["Footer.astro"]
    end

    subgraph "Styling [src/styles/]"
        CSS --> C1["custom.css"]
        CSS --> C2["tailwind.css"]
    end
```

For a detailed breakdown of the framework setup and component hierarchy, see [Website Structure](#5.1).

Sources: [website/astro.config.mjs:1-43](), [website/astro.config.mjs:83-86]()

## Content Management

Content is managed via Markdown and MDX files located in the `website/src/content/docs/` directory. The project utilizes Astro's content collections to maintain a structured documentation hierarchy.

| Collection | Purpose | Autogenerate Directory |
| :--- | :--- | :--- |
| **Getting Started** | Onboarding and quickstart | `getting-started` |
| **Installation** | Platform-specific guides | `installation` |
| **Usage** | Detailed analysis mode docs | `usage` |
| **Blog** | Project updates and news | `blog` |
| **Extras** | Supplemental information | `extras` |

The homepage (`index.mdx`) utilizes a `splash` template and defines primary actions for users to start hacking or view source code.

```mermaid
graph LR
    subgraph "Content Config [astro.config.mjs]"
        direction TB
        C1["'Getting Started'"] -- "directory" --> D1["getting-started/"]
        C2["'Installation'"] -- "directory" --> D2["installation/"]
        C3["'Usage'"] -- "directory" --> D3["usage/"]
        C4["'Blog'"] -- "directory" --> D4["blog/"]
    end
```

For details on updating documentation or adding blog posts, see [Content Management](#5.2).

Sources: [website/astro.config.mjs:44-79](), [website/src/content/docs/index.mdx:1-22]()

## Website Deployment

The website is deployed via a CI/CD pipeline hosted on GitHub Actions. The process ensures that documentation remains up-to-date with the main branch and that all internal/external links remain valid.

*   **Automation**: Triggered by pushes to the `main` branch or manual dispatch.
*   **Validation**: Uses the `lychee` tool to check for broken links before deployment.
*   **Hosting**: Deployed to GitHub Pages using the `withastro/action`.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub Actions [.github/workflows/website.yml]
    participant GP as GitHub Pages [binsider.dev]

    Dev->>GH: Push to main
    activate GH
    GH->>GH: Run Lychee Link Checker
    GH->>GH: Build Astro Site
    GH->>GP: Deploy Assets
    deactivate GH
    Note over GP: Site live at binsider.dev
```

For details on the deployment workflow and environment configuration, see [Website Deployment](#5.3).

Sources: [website/astro.config.mjs:7-8](), [website/astro.config.mjs:80-82]()

## Branding and Assets

The website maintains visual consistency through specific brand assets and social integrations:
*   **Logos**: Responsive dark and light mode logos (`binsider-logo-dark.png`, `binsider-logo-light.png`).
*   **Icons**: Apple touch icon and site-wide metadata configured in the `Head` component.
*   **Social**: Direct links to GitHub, Mastodon, Discord, and LinkedIn are integrated into the `starlight` configuration.

Sources: [website/astro.config.mjs:11-22](), [website/astro.config.mjs:23-31](), [website/public/apple-touch-icon.png:1-10]()

---

# Page: Website Structure

# Website Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/astro.config.mjs](website/astro.config.mjs)
- [website/public/apple-touch-icon.png](website/public/apple-touch-icon.png)
- [website/src/components/Footer.astro](website/src/components/Footer.astro)
- [website/src/components/Footer/Stat.astro](website/src/components/Footer/Stat.astro)
- [website/src/components/Header.astro](website/src/components/Header.astro)
- [website/src/components/Logo.astro](website/src/components/Logo.astro)
- [website/src/styles/custom.css](website/src/styles/custom.css)
- [website/tailwind.config.mjs](website/tailwind.config.mjs)
- [website/yarn.lock](website/yarn.lock)

</details>



This page documents the architecture and components of the Binsider website. It provides an overview of how the website is structured, which frameworks it uses, and how the different components interact with each other. For information about how content is managed, see [Content Management](5.2), and for details on the deployment process, see [Website Deployment](5.3).

## Technology Stack

The Binsider website is built using modern web technologies focused on documentation and developer experience:

- **[Astro](https://astro.build)**: The primary web framework [website/astro.config.mjs:1-6]().
- **[Starlight](https://starlight.astro.build)**: Astro's documentation theme, configured as the primary integration [website/astro.config.mjs:9-83]().
- **[Tailwind CSS](https://tailwindcss.com)**: For styling and responsive design, integrated via `@astrojs/tailwind` [website/astro.config.mjs:84]().

The website serves as the main documentation and information hub for the Binsider tool, featuring documentation, installation guides, usage examples, and blog content.

Sources: [website/astro.config.mjs:1-86](), [website/src/styles/custom.css:1-101]()

## Website Architecture

The architecture centers around the `defineConfig` block in `astro.config.mjs`, which orchestrates the Starlight theme and component overrides.

```mermaid
flowchart TD
    subgraph "Configuration Space"
        AC["website/astro.config.mjs"]
        TWC["website/tailwind.config.mjs"]
        TS["website/tsconfig.json"]
    end

    subgraph "Code Entity Space (Components)"
        HC["website/src/components/Head.astro"]
        HDR["website/src/components/Header.astro"]
        HERO["website/src/components/Hero.astro"]
        FOOT["website/src/components/Footer.astro"]
        LOGO["website/src/components/Logo.astro"]
    end

    subgraph "Asset Space"
        IMGS["website/src/assets/*.png"]
        CSS["website/src/styles/custom.css"]
        TW_CSS["website/src/tailwind.css"]
    end

    subgraph "Content Space"
        GS["getting-started/"]
        INST["installation/"]
        USAGE["usage/"]
        BLOG["blog/"]
    end

    AC -->|defines components| HC
    AC -->|defines components| HDR
    AC -->|defines components| HERO
    AC -->|defines components| FOOT
    
    HDR -->|imports| LOGO
    LOGO -->|references| IMGS
    
    AC -->|customCss| CSS
    AC -->|customCss| TW_CSS
    
    AC -->|sidebar| GS
    AC -->|sidebar| INST
    AC -->|sidebar| USAGE
    AC -->|sidebar| BLOG
```

Sources: [website/astro.config.mjs:1-86](), [website/tailwind.config.mjs:1-11](), [website/src/components/Header.astro:1-30]()

## Component Structure

The Binsider website uses several custom components to create a cohesive and branded user experience. These components extend or replace the default Starlight components via the `components` property in the configuration [website/astro.config.mjs:32-38]().

### Component Hierarchy and Overrides

| Component | Path | Role |
| :--- | :--- | :--- |
| `Head` | `website/src/components/Head.astro` | Extends metadata, icons, and analytics. |
| `Header` | `website/src/components/Header.astro` | Custom navigation layout with `Logo` and `Search`. |
| `Hero` | `website/src/components/Hero.astro` | Custom homepage landing section with feature showcase. |
| `Footer` | `website/src/components/Footer.astro` | Custom footer with GitHub stats and site metadata. |
| `Logo` | `website/src/components/Logo.astro` | Handles light/dark mode text logo switching. |

Sources: [website/astro.config.mjs:32-38](), [website/src/components/Header.astro:1-30](), [website/src/components/Logo.astro:1-27]()

## Component Details

### Head Component
The `Head.astro` component is injected into the HTML `<head>` section. It is used to define global assets like the Apple touch icon [website/astro.config.mjs:23-31]() and other metadata defined in the `starlight` configuration.

### Header Component
The `Header.astro` component uses Tailwind CSS for its layout [website/src/components/Header.astro:13](). It orchestrates several Starlight sub-components:
- `Search`: The documentation search bar [website/src/components/Header.astro:17]().
- `ThemeSelect`: Dark/Light mode toggle [website/src/components/Header.astro:25]().
- `SocialIcons`: Links to GitHub, Mastodon, etc., as defined in `astro.config.mjs` [website/src/components/Header.astro:22]().
- `Logo`: A custom component that displays the Binsider brand [website/src/components/Header.astro:14]().

### Logo Component
The `Logo.astro` component provides a reactive branding experience. It uses the `SiteTitle` from Starlight and adds image-based text logos [website/src/components/Logo.astro:3-5](). It utilizes CSS classes like `light:sl-hidden` and `dark:sl-hidden` to toggle visibility between `binsider-text-dark.png` and `binsider-text-light.png` based on the active theme [website/src/components/Logo.astro:14-23]().

### Footer Component
The `Footer.astro` component provides a custom experience for the homepage while falling back to the default Starlight footer for documentation pages [website/src/components/Footer.astro:9-35]().
- On the homepage, it displays a "Built with Rust & Ratatui" message [website/src/components/Footer.astro:15-16]().
- It includes a `Stat.astro` component that fetches and displays real-time GitHub repository data like stars and version tags [website/src/components/Footer/Stat.astro:7-11]().

Sources: [website/src/components/Header.astro:1-30](), [website/src/components/Logo.astro:1-27](), [website/src/components/Footer.astro:1-76](), [website/src/components/Footer/Stat.astro:1-28]()

## Theme and Styling

The website's visual identity is managed through a combination of Tailwind CSS and custom CSS variables.

### CSS Variables and Theming
`website/src/styles/custom.css` defines the core color palette for both light and dark modes, overriding Starlight's default variables (prefixed with `--sl-color-*`) [website/src/styles/custom.css:1-29]().

| Variable | Dark Value | Light Value | Purpose |
| :--- | :--- | :--- | :--- |
| `--sl-color-accent` | `#7aa89f` | `#4f7166` | Primary brand color. |
| `--sl-color-accent-high`| `#e6c384` | `#b58f5e` | Highlights and links. |
| `--sl-color-black` | `#161616` | `#ededed` | Background color. |
| `--sl-font` | `DejaVu Sans` | `DejaVu Sans` | Primary typeface. |

Sources: [website/src/styles/custom.css:1-29]()

### Tailwind Configuration
Tailwind is integrated as an Astro plugin [website/astro.config.mjs:84](). The configuration in `website/tailwind.config.mjs` includes the `starlightPlugin` to ensure compatibility between Tailwind utility classes and Starlight's UI components [website/tailwind.config.mjs:1-10]().

## Website Configuration (astro.config.mjs)

The `astro.config.mjs` file serves as the central manifest for the site structure.

- **Social Links**: Defines the community presence on platforms like GitHub, Mastodon, and Discord [website/astro.config.mjs:11-17]().
- **Sidebar**: Explicitly maps documentation directories to sidebar labels [website/astro.config.mjs:44-79]().
  - `getting-started`: Autogenerated from the directory [website/astro.config.mjs:46-50]().
  - `installation`: Autogenerated and collapsed by default [website/astro.config.mjs:51-57]().
  - `usage`: Autogenerated from the directory [website/astro.config.mjs:59-63]().
- **Assets**: Specifies the path for dark/light mode logos used in the sidebar and favicon [website/astro.config.mjs:18-22]().

Sources: [website/astro.config.mjs:1-86]()

---

# Page: Content Management

# Content Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/src/content/assets/blog/0.2.0-libs.png](website/src/content/assets/blog/0.2.0-libs.png)
- [website/src/content/assets/blog/0.2.0-static.gif](website/src/content/assets/blog/0.2.0-static.gif)
- [website/src/content/assets/blog/20240917_122011.jpg](website/src/content/assets/blog/20240917_122011.jpg)
- [website/src/content/assets/blog/umami-2024927.png](website/src/content/assets/blog/umami-2024927.png)
- [website/src/content/config.ts](website/src/content/config.ts)
- [website/src/content/docs/blog/v0.2.0.md](website/src/content/docs/blog/v0.2.0.md)
- [website/src/content/docs/index.mdx](website/src/content/docs/index.mdx)
- [website/src/content/docs/usage/dynamic-analysis.md](website/src/content/docs/usage/dynamic-analysis.md)
- [website/src/content/docs/usage/general-analysis.md](website/src/content/docs/usage/general-analysis.md)
- [website/src/content/docs/usage/hexdump.md](website/src/content/docs/usage/hexdump.md)
- [website/src/content/docs/usage/static-analysis.md](website/src/content/docs/usage/static-analysis.md)
- [website/src/content/docs/usage/strings.md](website/src/content/docs/usage/strings.md)

</details>



This document explains how content for the Binsider website is organized, authored, and updated. It covers the content collection structure, documentation pages for analysis modes, the blog system, and the configuration that binds them together.

## Content Collections Structure

Binsider uses Astro's **Content Collections** to manage structured content. This system provides type-safety for frontmatter and organizes documentation, blog posts, and assets.

```mermaid
graph TD
    subgraph "website/src/content/"
        config["config.ts (defineCollection)"]
        subgraph "docs/"
            index["index.mdx (Splash)"]
            subgraph "usage/"
                general["general-analysis.md"]
                static["static-analysis.md"]
                dynamic["dynamic-analysis.md"]
                strings["strings.md"]
                hexdump["hexdump.md"]
            end
            subgraph "blog/"
                v020["v0.2.0.md"]
            end
        end
        subgraph "assets/"
            blog_assets["blog/ (Images/GIFs)"]
        end
    end

    config --> docs
    index --> usage
    index --> blog
```

Sources: [website/src/content/config.ts:1-7](), [website/src/content/docs/index.mdx:1-22](), [website/src/content/docs/usage/general-analysis.md:1-5]()

## Content Configuration

The site's content schema is defined in `config.ts`. It utilizes the `starlight` schema to ensure documentation pages adhere to the required metadata structure.

| Collection | Schema | Description |
| :--- | :--- | :--- |
| `docs` | `docsSchema()` | Covers the main documentation, usage guides, and the blog section. |

Sources: [website/src/content/config.ts:4-6]()

## Analysis Mode Documentation

Each analysis mode in `binsider` is documented with detailed usage instructions, keyboard shortcuts, and visual aids (GIFs/Images).

### Usage Data Flow

```mermaid
sequenceDiagram
    participant U as User
    participant W as Website (Astro)
    participant C as Content Collection (Markdown)
    participant A as Assets (GIFs/JPGs)

    U->>W: Navigates to /usage/dynamic-analysis
    W->>C: Queries usage/dynamic-analysis.md
    C-->>W: Returns Frontmatter + Markdown
    W->>A: Fetches dynamic-analysis.gif
    W-->>U: Renders interactive guide
```

Sources: [website/src/content/docs/usage/dynamic-analysis.md:1-15](), [website/src/content/docs/usage/hexdump.md:1-15]()

### Content Highlights
*   **General Analysis**: Explains file metadata collection and the shared library navigation feature, where users can press `enter` to analyze linked libraries [website/src/content/docs/usage/general-analysis.md:26-34]().
*   **Static Analysis**: Maps ELF structures (Sections, Segments, Headers) to TUI views. It explains how `binsider` mimics `readelf` output [website/src/content/docs/usage/static-analysis.md:29-45]().
*   **Dynamic Analysis**: Documents system call tracing powered by the `lurk` project. It includes a visual breakdown of the system call line format (PID, Name, Args, Return Value) [website/src/content/docs/usage/dynamic-analysis.md:17-35]().
*   **Hexdump**: Details the editing capabilities, warning users that the binary must be opened in read-write mode to save changes with `s` [website/src/content/docs/usage/hexdump.md:19-37]().

## Blog System

The blog is integrated into the documentation structure under `docs/blog/`. This allows blog posts to benefit from the same sidebar and layout features as the technical documentation.

### Blog Post Structure
Posts like `v0.2.0.md` include:
*   **Stats**: Visualized via external tools like Star History and Umami [website/src/content/docs/blog/v0.2.0.md:16-33]().
*   **Feature Updates**: Technical summaries of new releases, such as the `dynamic-analysis` feature flag and Nix flake support [website/src/content/docs/blog/v0.2.0.md:48-74]().
*   **Contributor Tables**: A list of "Help Needed" issues to encourage community involvement [website/src/content/docs/blog/v0.2.0.md:118-146]().

### Asset Management
Blog assets (images and animated GIFs) are stored in `website/src/content/assets/blog/`. These are referenced using relative paths within the Markdown files to ensure Astro can optimize them during the build process.

Sources: [website/src/content/docs/blog/v0.2.0.md:101-107](), [website/src/content/assets/blog/0.2.0-libs.png]() (binary)

## Home Page Management

The home page is a special "splash" template defined in `index.mdx`. It manages the primary "Call to Action" (CTA) buttons and the hero section.

```yaml
hero:
  tagline: Analyze ELF binaries <i>like a boss</i>.
  actions:
    - text: Start hacking
      link: /getting-started/
      icon: right-arrow
      variant: primary
    - text: Learn more
      link: /usage/general-analysis/
      icon: open-book
```

Sources: [website/src/content/docs/index.mdx:9-21]()

---

# Page: Website Deployment

# Website Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/flake-update.yml](.github/workflows/flake-update.yml)
- [.github/workflows/website.yml](.github/workflows/website.yml)
- [.gitignore](.gitignore)
- [committed.toml](committed.toml)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [typos.toml](typos.toml)
- [website/.gitignore](website/.gitignore)
- [website/README.md](website/README.md)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/public/CNAME](website/public/CNAME)

</details>



This page documents how the `binsider` website is built and deployed to [binsider.dev](https://binsider.dev). It covers the GitHub Actions workflows, the Node.js/Astro build environment, and the automated maintenance of the Nix flake system.

## Technology Stack

The website is a static site generated from the `website/` directory using the following stack:

- **Astro**: The core web framework [website/package.json:18]().
- **Starlight**: A documentation theme for Astro that powers the guide and API sections [website/package.json:14]().
- **Tailwind CSS**: Used for utility-first styling [website/package.json:21]().
- **GitHub Pages**: The final hosting destination [ .github/workflows/website.yml:57-59]().

Sources: [website/package.json:1-24](), [.github/workflows/website.yml:1-60]()

## Build Environment

The website project is managed via `npm` (or `yarn`) as defined in `website/package.json`.

### Dependency Management
Key dependencies include:
- `@astrojs/starlight`: Provides the documentation structure [website/package.json:14]().
- `typescript`: Ensures type safety for Astro components [website/package.json:22]().
- `sharp`: Used for image optimization during the build process [website/package.json:20]().

### Build Scripts
The following scripts are defined for local development and CI:
- `dev`: Starts the Astro development server [website/package.json:6]().
- `build`: Runs `astro check` followed by `astro build` to generate the static files in the `dist/` directory [website/package.json:8]().

Sources: [website/package.json:5-11](), [website/package.json:12-23]()

## Deployment Workflows

### GitHub Actions: Website Deployment
The workflow `.github/workflows/website.yml` automates the validation, build, and deployment process.

| Job | Purpose | Tooling |
| :--- | :--- | :--- |
| `links` | Validates that all internal and external links in the documentation are valid | `lycheeverse/lychee-action` [ .github/workflows/website.yml:31-33]() |
| `build` | Compiles the Astro project into static assets | `withastro/action` [ .github/workflows/website.yml:44-46]() |
| `deploy` | Pushes the build artifacts to GitHub Pages | `actions/deploy-pages` [ .github/workflows/website.yml:57-59]() |

**Deployment Constraints:**
- The `deploy` job only executes if the event is not a `pull_request` [ .github/workflows/website.yml:50]().
- It requires the `build` job to complete successfully [ .github/workflows/website.yml:51]().
- It uses the `github-pages` environment for deployment [ .github/workflows/website.yml:54]().

Sources: [.github/workflows/website.yml:23-60]()

### Domain and CNAME
The website is served from `binsider.dev`. This is configured via a `CNAME` file located in the `website/public/` directory, which ensures GitHub Pages routes the custom domain correctly.

Sources: [website/public/CNAME:1]()

## Automated Maintenance

### Nix Flake Updates
Because `binsider` provides a Nix flake for installation, the repository includes an automated workflow to keep `flake.lock` up to date.

The `Update Nix flake` workflow:
1. Runs weekly via a cron schedule (`0 0 * * 0`) [ .github/workflows/flake-update.yml:5]().
2. Uses `nixbuild/nix-quick-install-action` to set up the Nix environment [ .github/workflows/flake-update.yml:17]().
3. Uses `DeterminateSystems/update-flake-lock` to create a Pull Request with updated dependencies [ .github/workflows/flake-update.yml:20-27]().

Sources: [.github/workflows/flake-update.yml:1-27](), [flake.nix:1-36]()

## Data Flow: Deployment Pipeline

The following diagram maps the flow from code changes to the live website, associating GitHub Action jobs with the underlying configuration.

```mermaid
graph TD
    subgraph "Source Control"
        "git_push"[Push to main/tags]
        "website_dir"["/website directory"]
        "cname_file"["website/public/CNAME"]
    end

    subgraph "GitHub Actions (.github/workflows/website.yml)"
        "lychee_job"["links Job (lychee)"]
        "astro_build"["build Job (withastro/action)"]
        "gh_deploy"["deploy Job (actions/deploy-pages)"]
    end

    subgraph "Build Artifacts"
        "package_json"["package.json scripts"]
        "dist_folder"["dist/ (Static Files)"]
    end

    "git_push" --> "lychee_job"
    "website_dir" --> "astro_build"
    "package_json" -- "npm run build" --> "astro_build"
    "astro_build" --> "dist_folder"
    "dist_folder" --> "gh_deploy"
    "cname_file" --> "gh_deploy"
    "gh_deploy" --> "live_site"["https://binsider.dev"]
```

Sources: [.github/workflows/website.yml:1-60](), [website/package.json:5-11](), [website/public/CNAME:1]()

## System Integration: Nix and Flakes

The website documentation often refers to Nix installation. The `flake.nix` and `flake.lock` files are central to this ecosystem.

```mermaid
graph LR
    subgraph "Nix Infrastructure"
        "flake_nix"["flake.nix"]
        "flake_lock"["flake.lock"]
        "naersk"["naersk (Build Tool)"]
    end

    subgraph "Automation (.github/workflows/flake-update.yml)"
        "cron_trigger"["Weekly Cron"]
        "update_step"["update-flake-lock Action"]
    end

    "cron_trigger" --> "update_step"
    "update_step" --> "flake_lock"
    "flake_nix" --> "naersk"
    "naersk" --> "binsider_pkg"["packages.binsider"]
    "flake_lock" -- "pinned versions" --> "flake_nix"
```

Sources: [flake.nix:1-16](), [flake.lock:1-121](), [.github/workflows/flake-update.yml:1-27]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [src/app.rs](src/app.rs)
- [src/elf/header.rs](src/elf/header.rs)
- [src/elf/mod.rs](src/elf/mod.rs)
- [src/error.rs](src/error.rs)
- [src/tui/command.rs](src/tui/command.rs)
- [src/tui/state.rs](src/tui/state.rs)
- [src/tui/ui.rs](src/tui/ui.rs)

</details>



This page provides definitions for codebase-specific terminology, ELF (Executable and Linkable Format) structures, and internal architectural concepts used within the `binsider` project. It serves as a reference for onboarding engineers to understand the jargon and implementation details of the binary analysis engine and TUI.

## Analysis Modes and Concepts

`binsider` organizes binary analysis into several logical "Tabs" or modes, each handled by specific components within the `Analyzer` and `State` structures.

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **General Info** | Displays high-level file metadata such as size, hashes, and basic ELF identification. | [src/tui/ui.rs:149-151]() |
| **Static Analysis** | Detailed inspection of ELF internal structures like Section Headers and Symbol Tables. | [src/tui/ui.rs:152-154]() |
| **Dynamic Analysis** | Real-time tracing of system calls using `ptrace` or external tools like `lurk`. | [src/tui/ui.rs:155-157]() |
| **Strings Extraction**| Scanning the binary for sequences of printable characters. | [src/tui/ui.rs:158-160]() |
| **Hexdump** | Low-level byte view of the file, integrated via the `heh` crate. | [src/tui/ui.rs:161-169]() |

**Sources:** [src/tui/ui.rs:38-51](), [src/tui/ui.rs:148-169]()

## Internal Architectural Terms

### Analyzer
The `Analyzer` is the central orchestrator for data extraction. It holds the raw bytes of the binary, the parsed ELF structure, and handles the invocation of external analysis logic (like `lddtree` for dependencies).
*   **Implementation:** [src/app.rs:30-49]()
*   **Key Function:** `Analyzer::new` initializes the `elf` crate's parser and the `heh` hexdump application. [src/app.rs:61-81]()

### State
The `State` struct manages the TUI lifecycle, including navigation, user input modes, and whether background analysis tasks (like string extraction) have completed.
*   **Implementation:** [src/tui/state.rs:19-56]()
*   **Command Handling:** `State::run_command` processes `Command` enums to update the UI or trigger actions. [src/tui/state.rs:86-91]()

### Data Flow: Analysis to UI
The following diagram illustrates how the system transitions from raw binary data to a rendered TUI view.

**Analysis Data Flow Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Action"
        "Binary File"
        "UI View"
    end

    subgraph "Code Entity Space"
        "User Action" -->|"KeyEvent"| "Command::from()"
        "Command::from()" -->|"Command"| "State::run_command()"
        "Binary File" -->|"FileInfo"| "Analyzer::new()"
        "Analyzer::new()" -->|"ElfBytes"| "Elf::try_from()"
        "State::run_command()" -->|"updates"| "State"
        "State" -->|"&mut State"| "render()"
        "render()" -->|"Tab::StaticAnalysis"| "render_static_analysis()"
        "render_static_analysis()" -->|"Info"| "Elf::info()"
    end
```
**Sources:** [src/tui/command.rs:52-107](), [src/tui/state.rs:86-91](), [src/app.rs:61-81](), [src/tui/ui.rs:74-171]()

## ELF Structures (Code-Specific)

The `elf` module wraps the underlying `elf` crate structures to provide a uniform `Property` trait for table rendering.

*   **`Property` Trait**: A common interface for ELF components to return data as a 2D vector of strings (`Vec<Vec<String>>`) for the TUI tables. [src/elf/mod.rs:20-23]()
*   **`FileHeaders`**: High-level ELF identity (Class, Endianness, OS/ABI). [src/elf/header.rs:12-16]()
*   **`ProgramHeaders`**: Also known as Segments; describes how to create a process image. [src/elf/header.rs:111-117]()
*   **`SectionHeaders`**: Information about the file's sections (e.g., `.text`, `.data`, `.rodata`). [src/elf/header.rs:166-174]()
*   **`Symbols` / `DynamicSymbols`**: Tables mapping identifiers to locations or values. [src/elf/mod.rs:17-17]()

**Sources:** [src/elf/mod.rs:82-100](), [src/elf/header.rs:24-108]()

## Third-Party Crates Jargon

| Crate | Role in Binsider | Code Pointer |
| :--- | :--- | :--- |
| **`ratatui`** | The core TUI framework used for rendering and layout. | [Cargo.toml:27]() |
| **`heh`** | A terminal hex editor used for the "Hexdump" tab. | [src/app.rs:8](), [src/app.rs:42]() |
| **`lurk-cli`** | Used for the `dynamic-analysis` feature to trace syscalls. | [Cargo.toml:37]() |
| **`lddtree`** | Analyzes and mimics `ldd` behavior to find library dependencies. | [src/app.rs:10](), [src/app.rs:84-110]() |
| **`rust-strings`** | Provides the logic for extracting printable strings from binary data. | [src/app.rs:113-122]() |

**Sources:** [Cargo.toml:26-53](), [src/app.rs:1-15]()

## Event and Command Mapping

`binsider` uses an internal command system to decouple input handling from state mutation.

**Command Mapping Diagram**
```mermaid
graph LR
    subgraph "Input Events"
        "KeyEvent_j"["KeyCode::Char('j')"]
        "KeyEvent_Tab"["KeyCode::Tab"]
        "KeyEvent_Slash"["KeyCode::Char('/')"]
    end

    subgraph "Internal Commands"
        "CmdNextList"["Command::Next(ScrollType::List, 1)"]
        "CmdNextTab"["Command::Next(ScrollType::Tab, 1)"]
        "CmdInputEnter"["Command::Input(InputCommand::Enter)"]
    end

    subgraph "State Mutations"
        "State_list"["State.list.next()"]
        "State_tab"["State.tab = next_tab"]
        "State_mode"["State.input_mode = true"]
    end

    "KeyEvent_j" --> "CmdNextList"
    "KeyEvent_Tab" --> "CmdNextTab"
    "KeyEvent_Slash" --> "CmdInputEnter"

    "CmdNextList" --> "State_list"
    "CmdNextTab" --> "State_tab"
    "CmdInputEnter" --> "State_mode"
```
**Sources:** [src/tui/command.rs:52-107](), [src/tui/state.rs:86-126]()