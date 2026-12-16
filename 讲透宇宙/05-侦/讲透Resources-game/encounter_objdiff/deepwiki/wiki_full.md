# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [objdiff-core/README.md](objdiff-core/README.md)

</details>



objdiff is a local diffing tool designed specifically for decompilation projects. It enables developers to compare relocatable object files (.o) to validate decompilation accuracy by showing differences between target ("expected") and base ("actual") objects. The tool is inspired by [decomp.me](https://decomp.me) and [asm-differ](https://github.com/simonlindholm/asm-differ) but offers expanded functionality as a standalone application that can work across entire projects.

For detailed development and build instructions, see [Development and Build Process](#1.2).

## System Purpose

objdiff helps decompilation projects by:

1. Comparing entire object files - both functions (code) and data
2. Supporting automated builds and rebuilds on source changes
3. Providing immediate visual feedback on match accuracy
4. Organizing and tracking progress across multiple object files within a project
5. Offering multiple interfaces (GUI, CLI, and web) to suit different workflows

## Architecture Overview

objdiff is structured as a Rust workspace with a core library and multiple interface implementations:

```mermaid
graph TD
    subgraph "Core Library"
        ObjdiffCore["objdiff-core"]
        CoreParsing["Object Parsing"]
        CoreDiff["Diff Engine"]
        CoreArch["Architecture Modules"]
        CoreConfig["Configuration"]
        
        ObjdiffCore --> CoreParsing
        ObjdiffCore --> CoreDiff
        ObjdiffCore --> CoreArch
        ObjdiffCore --> CoreConfig
        
        CoreArch --> MIPS["MIPS"]
        CoreArch --> ARM["ARM"]
        CoreArch --> X86["x86"]
        CoreArch --> PPC["PowerPC"]
        CoreArch --> SH["SuperH"]
        CoreArch --> ARM64["ARM64"]
    end
    
    subgraph "User Interfaces"
        CLI["objdiff-cli"]
        GUI["objdiff-gui"]
        WASM["objdiff-wasm"]
    end
    
    CLI --> ObjdiffCore
    GUI --> ObjdiffCore
    WASM --> ObjdiffCore
    
    subgraph "Project Files"
        ProjConfig["objdiff.json"]
        SourceFiles["Source Code"]
        ObjFiles["Object Files"]
    end
    
    ProjConfig --> CoreConfig
    SourceFiles --> CLI
    SourceFiles --> GUI
    ObjFiles --> CoreParsing
```

Sources: [Cargo.toml:1-23](), [README.md:6-25](), [objdiff-core/README.md:1-17]()

## Key Features

objdiff offers a comprehensive set of features for decompilation projects:

| Feature | Description |
|---------|-------------|
| Object Comparison | Compares entire object files, both functions and data |
| Symbol Demangling | Built-in demangling for C++ (CodeWarrior, Itanium & MSVC) |
| Auto Rebuild | Automatically rebuilds objects when source files change |
| Project Integration | Configurable via JSON configuration file |
| Search & Filter | Quickly search through objects and functions |
| Visual Highlighting | Click to highlight all instances of values and registers |
| Multiple Interfaces | GUI, CLI, and Web interfaces for different workflows |

Sources: [README.md:8-16]()

## Supported Architectures

objdiff supports multiple CPU architectures commonly found in decompilation projects:

```mermaid
graph LR
    objdiff["objdiff"] --> MIPS["MIPS<br>(N64, PS1, PS2, PSP)"]
    objdiff --> ARM["ARM<br>(GBA, DS, 3DS)"]
    objdiff --> ARM64["ARM64<br>(Switch)"]
    objdiff --> PPC["PowerPC<br>(GameCube, Wii)"]
    objdiff --> SH["SuperH<br>(Saturn, Dreamcast)"]
    objdiff --> X86["x86<br>(COFF only)"]
```

Sources: [README.md:17-25](), [objdiff-core/README.md:11-16]()

## System Components

The objdiff system consists of the following main components:

1. **objdiff-core**: The central library implementing object parsing, diffing, and architecture support.
2. **objdiff-cli**: Command-line interface for integrating into scripts and CI/CD pipelines.
3. **objdiff-gui**: Graphical interface for interactive diffing and project navigation.
4. **objdiff-wasm**: WebAssembly module enabling web-based usage.

```mermaid
flowchart TD
    subgraph "Object Diffing Process"
        Start["Start Diff"] --> LoadObjects["Load Object Files"]
        LoadObjects --> ParseObjs["Parse Objects"]
        ParseObjs --> DetectArch["Detect Architecture"]
        DetectArch --> DisasmCode["Disassemble Code"]
        DisasmCode --> CompareSymbols["Compare Symbols"]
        CompareSymbols --> ShowResults["Display Results"]
    end
    
    subgraph "Building Process"
        WatchFiles["Watch Source Files"] --> DetectChange["Detect Changes"]
        DetectChange --> RunBuild["Run Build Command"]
        RunBuild --> LoadObjects
    end
    
    subgraph "Configuration"
        ReadConfig["Read objdiff.json"] --> GetBuildConfig["Get Build Settings"]
        ReadConfig --> GetPaths["Get Object Paths"]
        ReadConfig --> GetWatchPatt["Get Watch Patterns"]
        GetBuildConfig --> RunBuild
        GetPaths --> LoadObjects
        GetWatchPatt --> WatchFiles
    end
```

Sources: [README.md:52-71](), [Cargo.toml:1-9]()

## Project Structure

The objdiff project is organized as a Rust workspace containing multiple crates:

```mermaid
classDiagram
    class Workspace {
        objdiff-core
        objdiff-cli
        objdiff-gui
        objdiff-wasm
    }
    
    class ObjdiffCore {
        +parser module
        +diff module
        +architecture modules
        +config module
    }
    
    class ObjdiffCLI {
        +diff command
        +report command
        +watch mode
    }
    
    class ObjdiffGUI {
        +function diff view
        +symbol list view
        +data diff view
        +configuration UI
    }
    
    class ObjdiffWASM {
        +JavaScript API
        +web bindings
    }
    
    Workspace *-- ObjdiffCore
    Workspace *-- ObjdiffCLI
    Workspace *-- ObjdiffGUI
    Workspace *-- ObjdiffWASM
    
    ObjdiffCore <-- ObjdiffCLI
    ObjdiffCore <-- ObjdiffGUI
    ObjdiffCore <-- ObjdiffWASM
```

Sources: [Cargo.toml:1-9](), [.github/workflows/build.yaml:97-268]()

## Build and Release Process

objdiff uses GitHub Actions for CI/CD, building across multiple platforms including:

- Linux (x86_64, i686, aarch64)
- Windows (x86_64, i686, aarch64)
- macOS (x86_64, aarch64)

The project builds three main components:
1. The CLI tool (`objdiff-cli`)
2. The GUI application (`objdiff`)
3. The WebAssembly module (`objdiff-wasm`)

This ensures that objdiff is available on all major platforms and in multiple forms to suit various usage scenarios.

Sources: [.github/workflows/build.yaml:97-268]()

## Configuration System

Projects can use an `objdiff.json` configuration file to automate the diffing process. The configuration specifies:

- Build system settings (make, ninja, etc.)
- Objects to compare
- File watch patterns
- Project-specific metadata

```mermaid
graph TD
    ConfigFile["objdiff.json"] --> |"Defines"| BuildSettings["Build Settings<br>custom_make, custom_args"]
    ConfigFile --> |"Defines"| BuildFlags["Build Flags<br>build_target, build_base"]
    ConfigFile --> |"Defines"| WatchPatterns["Watch Patterns<br>*.c, *.h, etc."]
    ConfigFile --> |"Defines"| Units["Comparison Units<br>target_path, base_path"]
    
    BuildSettings --> BuildCmd["Build Command"]
    BuildFlags --> BuildCmd
    WatchPatterns --> FileWatcher["File Watcher"]
    Units --> ObjectList["Object List in UI"]
    
    BuildCmd --> |"Builds"| ObjectFiles["Object Files"]
    FileWatcher --> |"Triggers"| BuildCmd
    ObjectFiles --> |"Analyzed by"| DiffEngine["Diff Engine"]
    DiffEngine --> |"Creates"| Results["Diff Results"]
    Results --> |"Displayed in"| UI["User Interface"]
    ObjectList --> |"Selects"| BuildCmd
```

Sources: [README.md:74-158]()

## Using objdiff

objdiff operates by comparing two relocatable object files:

1. A **target object** (expected output) usually generated from assembly
2. A **base object** (actual output) compiled from your source code

The tool helps verify that the decompiled source code, when compiled, produces an object file that matches the original binary. This validation is critical for ensuring the accuracy of decompilation efforts.

Sources: [README.md:52-71]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)

</details>



This document provides an overview of the objdiff repository's organization, explaining how the codebase is structured and how different components relate to each other. For information about how the project is built and developed, see [Development and Build Process](#1.2).

## Workspace Components

The objdiff project is organized as a Rust workspace that consists of four main crates, each serving a distinct purpose in the overall architecture.

```mermaid
graph TD
    subgraph "Workspace"
        Root["Cargo.toml"] --> Core["objdiff-core"]
        Root --> CLI["objdiff-cli"]
        Root --> GUI["objdiff-gui"]
        Root --> WASM["objdiff-wasm"]
    end
```

Sources: [Cargo.toml:1-7]()

| Crate | Purpose |
|-------|---------|
| `objdiff-core` | Core library implementing the diffing engine and architecture support |
| `objdiff-cli` | Command-line interface for terminal usage |
| `objdiff-gui` | Graphical user interface built using egui/eframe |
| `objdiff-wasm` | WebAssembly interface for web browsers |

## Architectural Overview

The project follows a modular architecture with a central core library and multiple interface implementations:

```mermaid
graph TD
    subgraph "Core Library"
        ObjdiffCore["objdiff-core"]
        CoreDiff["Diff Engine"]
        ObjParsing["Object Parsing"]
        ArchModules["Architecture Modules"]
        
        ObjdiffCore --> CoreDiff
        ObjdiffCore --> ObjParsing
        ObjdiffCore --> ArchModules
        
        ArchModules --> MIPS["MIPS (rabbitizer)"]
        ArchModules --> ARM["ARM (unarm)"]
        ArchModules --> X86["x86 (iced-x86)"]
        ArchModules --> PPC["PowerPC (ppc750cl)"]
        ArchModules --> SH["SuperH (integrated)"]
        ArchModules --> ARM64["ARM64 (yaxpeax-arm)"]
    end
    
    subgraph "Interface Implementations"
        CLI["objdiff-cli"]
        GUI["objdiff-gui"]
        WASM["objdiff-wasm"]
    end
    
    CLI --> ObjdiffCore
    GUI --> ObjdiffCore
    WASM --> ObjdiffCore
```

Sources: [Cargo.toml:1-7](), [objdiff-core/Cargo.toml]()

### Core Library (objdiff-core)

The `objdiff-core` crate is the central component that provides the fundamental functionality for object file diffing:

1. **Object File Parsing**: Handles various object file formats (ELF, DOL, REL, etc.)
2. **Diffing Engine**: Implements algorithms for comparing object files
3. **Architecture Support**: Provides CPU-specific analysis through integration with specialized disassemblers

### Interface Implementations

The project provides three different ways to access the core functionality:

1. **CLI (objdiff-cli)**: Terminal-based interface for command-line usage
2. **GUI (objdiff-gui)**: Visual desktop application with interactive diffing views
3. **WASM (objdiff-wasm)**: Web interface exposing functionality to browsers via WebAssembly

## Interface Features

Each interface crate implements specific features tailored to its interaction model:

```mermaid
graph TD
    subgraph "CLI Features"
        CLI["objdiff-cli"] --> CliDiff["diff command"]
        CLI --> CliReport["report command"]
        CliDiff --> CLIViews["Terminal UI Views"]
    end
    
    subgraph "GUI Features"
        GUI["objdiff-gui"] --> FunctionDiff["Function Diff View"]
        GUI --> SymbolDiff["Symbol List View"]
        GUI --> DataDiff["Data Diff View"]
        GUI --> ConfigUI["Configuration Interface"]
    end
    
    subgraph "WASM Features"
        WASM["objdiff-wasm"] --> WasmAPI["JavaScript API"]
        WASM --> WITBindings["WIT Component Bindings"]
    end
    
    Core["objdiff-core"]
    CLI --> Core
    GUI --> Core
    WASM --> Core
```

Sources: [objdiff-cli/Cargo.toml](), [objdiff-gui/Cargo.toml](), [objdiff-wasm/Cargo.toml]()

### CLI Interface

The command-line interface provides:

- `diff` command for comparing object files directly
- `report` command for generating structured reports
- Terminal-based views for examining differences
- Configuration through command-line options and project files

### GUI Interface

The graphical interface features:

- Function Diff View for side-by-side code comparison
- Symbol List View for analyzing symbol differences
- Data Diff View for comparing binary data
- Project configuration interface
- File browsing and selection dialogs

### WebAssembly Interface

The WASM module provides:

- JavaScript API for browser-based applications
- WIT (WebAssembly Interface Types) bindings for type-safe interaction
- Core diffing functionality accessible from web environments

## Project Configuration System

The project uses a structured configuration system across interfaces:

```mermaid
graph TD
    subgraph "Configuration Components"
        ProjectConfig["ProjectConfig"] --> ProjectObjects["ProjectObjects"]
        ProjectConfig --> WatchPatterns["Watch Patterns"]
        ProjectConfig --> BuildSettings["Build Settings"]
        ProjectConfig --> DiffObjConfig["DiffObjConfig"]
    end
    
    subgraph "Architecture-Specific Settings"
        DiffObjConfig --> MIPSSettings["MIPS Settings"]
        DiffObjConfig --> X86Settings["x86 Settings"]
        DiffObjConfig --> ARMSettings["ARM Settings"]
    end
    
    subgraph "Symbol Mapping"
        MappingConfig["MappingConfig"] --> SymbolMappings["Target/Base Symbol Mappings"]
    end
```

Sources: System architecture diagrams

The configuration system consists of:

- `ProjectConfig`: Defines project structure, object files, and build settings
- `DiffObjConfig`: Controls diffing options and architecture-specific settings
- `MappingConfig`: Manages symbol mappings between target and base objects

## Build Configuration

The project includes specialized build profiles in the workspace configuration:

```toml
[profile.release-lto]
inherits = "release"
lto = "fat"
strip = "debuginfo"
codegen-units = 1
```

This special release profile with Link-Time Optimization (LTO) is used for creating optimized production builds.

Sources: [Cargo.toml:10-14]()

## Package Metadata

The project maintains consistent version information and metadata across all workspace members:

```toml
[workspace.package]
version = "3.0.0-beta.8"
authors = ["Luke Street <luke@street.dev>"]
edition = "2024"
license = "MIT OR Apache-2.0"
repository = "https://github.com/encounter/objdiff"
rust-version = "1.85"
```

Sources: [Cargo.toml:16-22]()

This ensures all components share the same version number and attribution information.

---

# Page: Development and Build Process

# Development and Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [README.md](README.md)
- [deny.toml](deny.toml)
- [objdiff-cli/Cargo.toml](objdiff-cli/Cargo.toml)
- [objdiff-cli/src/main.rs](objdiff-cli/src/main.rs)
- [objdiff-core/README.md](objdiff-core/README.md)

</details>



This document explains how the objdiff project is built, tested, and released. It covers the local development environment setup, continuous integration pipeline, and release process. For information about the project structure, see [Project Structure](#1.1).

## Development Environment Setup

To contribute to objdiff, you'll need to set up a local development environment with the following tools:

1. [Rust](https://www.rust-lang.org/) via [rustup](https://rustup.rs/)
2. Git for version control
3. Optional: pre-commit for code quality checks

### Prerequisites

The minimum required tools to build objdiff are:

- Rust (stable channel)
- Cargo (Rust's package manager, included with rustup)
- Git

For Linux GUI development, you'll also need GTK3 development libraries:

```bash
# Ubuntu/Debian
sudo apt-get install libgtk-3-dev
```

### Building from Source

To build objdiff locally:

```bash
git clone https://github.com/encounter/objdiff.git
cd objdiff
cargo run --release
```

This builds and runs the GUI application. To build the CLI or specific components:

```bash
# Build the CLI
cargo build --release --bin objdiff-cli

# Build with specific features
cargo build --release --features mips,arm
```

Sources: [README.md:159-167]()

### Development Tools

For development, it's recommended to install pre-commit hooks to automatically run linters and formatters before each commit:

```bash
cargo install --locked cargo-deny
rustup toolchain install nightly
uv tool install pre-commit
pre-commit install
```

The pre-commit configuration ensures:
- Code is properly formatted using `cargo +nightly fmt`
- Linting passes with `cargo +nightly clippy`
- Dependency checks pass with `cargo-deny`

Sources: [README.md:177-190]()

## Project Architecture and Build System

```mermaid
flowchart TD
    subgraph "Project Components"
        Core["objdiff-core"]
        CLI["objdiff-cli"]
        GUI["objdiff-gui (objdiff)"]
        WASM["objdiff-wasm"]
    end
    
    subgraph "Build System"
        Cargo["Cargo"]
        NPM["npm (WASM only)"]
    end
    
    subgraph "Feature Flags"
        All["all"]
        Bindings["bindings"]
        Config["config"]
        DWARF["dwarf"]
        ArchFlags["Architecture Support"]
    end
    
    ArchFlags --> MIPS["mips"]
    ArchFlags --> ARM["arm"]
    ArchFlags --> ARM64["arm64"]
    ArchFlags --> PPC["ppc"]
    ArchFlags --> SuperH["superh"]
    ArchFlags --> X86["x86"]
    
    Core --> All
    Core --> Bindings
    Core --> Config
    Core --> DWARF
    Core --> ArchFlags
    
    Cargo --> Core
    Cargo --> CLI
    Cargo --> GUI
    Cargo --> WASM
    NPM --> WASM
```

The build system is centered around Cargo, Rust's package manager. The project is organized as a workspace with multiple crates:

- **objdiff-core**: Contains the core functionality with feature flags for different architectures
- **objdiff-cli**: Command-line interface
- **objdiff-gui**: Desktop GUI application (the binary is named `objdiff`)
- **objdiff-wasm**: WebAssembly bindings for web use

Feature flags control which architectures and functionality are included in the build. The main feature flags include:

| Feature Flag | Description |
|--------------|-------------|
| `all` | Enables all main features |
| `bindings` | Enables serialization/deserialization of data structures |
| `config` | Enables configuration file support |
| `dwarf` | Enables extraction of debug info from DWARF sections |
| `arm` | Enables ARM architecture support |
| `arm64` | Enables ARM64 architecture support |
| `mips` | Enables MIPS architecture support |
| `ppc` | Enables PowerPC architecture support |
| `superh` | Enables SuperH architecture support |
| `x86` | Enables x86 architecture support |

Sources: [objdiff-core/README.md:6-16]()

## Continuous Integration and Testing

The project uses GitHub Actions for continuous integration with jobs running on each pull request and push to the repository.

```mermaid
flowchart TD
    subgraph "CI Pipeline"
        PR["Pull Request/Push"]
        
        subgraph "Quality Checks"
            Check["Code Check"]
            Format["Code Format"]
            Deny["Dependency Check"]
        end
        
        subgraph "Tests"
            TestUbuntu["Test (Ubuntu)"]
            TestWindows["Test (Windows)"]
            TestMacOS["Test (macOS)"]
        end
        
        subgraph "Builds"
            BuildCLI["Build CLI"]
            BuildGUI["Build GUI"]
            BuildWASM["Build WASM"]
        end
    end
    
    PR --> Check
    PR --> Format
    PR --> Deny
    
    PR --> TestUbuntu
    PR --> TestWindows
    PR --> TestMacOS
    
    TestUbuntu --> BuildCLI
    TestWindows --> BuildCLI
    TestMacOS --> BuildCLI
    
    TestUbuntu --> BuildGUI
    TestWindows --> BuildGUI
    TestMacOS --> BuildGUI
    
    TestUbuntu --> BuildWASM
```

### Code Quality Checks

Three jobs run to ensure code quality:

1. **Check**: Runs `cargo check` and `cargo clippy` to verify code compiles and follows best practices
2. **Format**: Runs `cargo fmt` with nightly Rust to ensure consistent code style
3. **Deny**: Uses cargo-deny to check for problematic dependencies, license compliance, etc.

Sources: [.github/workflows/build.yaml:20-73]()

### Testing

Tests run on three platforms:
- Ubuntu Linux
- Windows
- macOS

The test job builds the project with the `--release` flag and the `all` feature flag to test all components:

```bash
cargo test --release --features all
```

Sources: [.github/workflows/build.yaml:75-95]()

## Build Process

The CI workflow builds three different interfaces:

### CLI Build

The CLI is built for multiple platforms and architectures:
- Linux: x86_64, i686, aarch64 (using cargo-zigbuild for cross-compilation)
- Windows: x86, x86_64, arm64
- macOS: x86_64, arm64

The build uses a custom profile `release-lto` which enables Link Time Optimization for better performance.

Sources: [.github/workflows/build.yaml:97-176]()

### GUI Build

The GUI is built for:
- Linux: x86_64 (with GTK3 dependencies)
- Windows: x86_64
- macOS: x86_64, arm64

Each build produces a standalone binary named `objdiff` (or `objdiff.exe` on Windows).

Sources: [.github/workflows/build.yaml:177-242]()

### WebAssembly Build

The WASM build uses:
- Rust nightly with the `rust-src` component
- npm for package management
- A custom build script in the `objdiff-wasm` directory

The resulting output is placed in `objdiff-wasm/dist/` and can be used in web applications.

Sources: [.github/workflows/build.yaml:244-269]()

## Release Process

The release process is triggered when a tag is pushed to the repository. The workflow includes:

```mermaid
flowchart TD
    subgraph "Release Process"
        Tag["Git Tag (vX.Y.Z)"]
        CheckVersion["Version Check"]
        
        subgraph "Releases"
            GitHub["GitHub Release"]
            NPM["npm Release"]
            Cargo["Cargo Release (disabled)"]
        end
    end
    
    Tag --> CheckVersion
    CheckVersion --> GitHub
    CheckVersion --> NPM
    CheckVersion --> Cargo
    
    GitHub --> Assets["Build Artifacts"]
    NPM --> Package["WASM Package"]
    Cargo --> CratesIo["crates.io (future)"]
```

1. **Version Check**: Ensures the Git tag matches the version in `Cargo.toml` and `package.json`
2. **GitHub Release**: Creates a draft GitHub release with build artifacts
3. **npm Release**: Publishes the WebAssembly package to npm
4. **Cargo Release**: Currently disabled but intended to publish to crates.io in the future

The version check ensures consistency across all components of the project:
- The Git tag must match the format `vX.Y.Z`
- The version in `Cargo.toml` must match the tag (without the 'v' prefix)
- The version in `objdiff-wasm/package.json` must match the tag (without the 'v' prefix)

Sources: [.github/workflows/build.yaml:271-387]()

## Dependency Management

The project uses cargo-deny to manage dependencies, enforcing:

1. License compliance (allowed licenses include MIT, Apache-2.0, etc.)
2. Security advisories
3. Ban checking for problematic dependencies
4. Source verification

The configuration is defined in the `deny.toml` file and is run as part of the CI process.

Sources: [deny.toml:1-251]()

## Platform-Specific Considerations

### Linux Builds

Linux builds use musl libc for better portability and use a custom memory allocator (mimalloc) for improved performance:

```rust
#[cfg(target_env = "musl")]
#[global_allocator]
static ALLOC: mimalloc::MiMalloc = mimalloc::MiMalloc;
```

Sources: [objdiff-cli/src/main.rs:8-12](), [objdiff-cli/Cargo.toml:33-34]()

### Windows Builds

Windows builds include ANSI terminal support for colored output:

```rust
// Try to enable ANSI support on Windows.
let _ = enable_ansi_support();
```

Sources: [objdiff-cli/src/main.rs:106]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objdiff-core/Cargo.toml](objdiff-core/Cargo.toml)
- [objdiff-core/src/diff/data.rs](objdiff-core/src/diff/data.rs)
- [objdiff-core/src/diff/mod.rs](objdiff-core/src/diff/mod.rs)

</details>



This document describes the internal architecture of the `objdiff-core` library that powers all objdiff interfaces. The core provides the fundamental functionality for object file parsing, diffing operations, architecture-specific processing, and result generation. For information about the user interfaces that leverage this core, see [User Interfaces](#4).

## System Overview

The `objdiff-core` serves as the central engine of the objdiff system, providing a modular foundation that can be used across different interfaces and with support for multiple CPU architectures. It handles the parsing of object files, matching of symbols, architecture-specific code disassembly, and generation of detailed difference reports.

```mermaid
graph TD
    subgraph "objdiff-core"
        Parser["Object Parser"]
        Diff["Diffing Engine"]
        Arch["Architecture Support"]
        Config["Configuration"]
        Report["Report Generation"]
        
        Parser --> Diff
        Arch --> Diff
        Config --> Diff
        Diff --> Report
    end
    
    subgraph "External Interfaces"
        CLI["objdiff-cli"]
        GUI["objdiff-gui"]
        WASM["objdiff-wasm"]
    end
    
    objdiff-core --> CLI
    objdiff-core --> GUI
    objdiff-core --> WASM
    
    subgraph "Architecture Modules"
        MIPS["MIPS Module"]
        X86["x86 Module"]
        ARM["ARM Module"]
        PPC["PowerPC Module"]
        SUPERH["SuperH Module"]
        ARM64["ARM64 Module"]
    end
    
    Arch --> MIPS
    Arch --> X86
    Arch --> ARM
    Arch --> PPC
    Arch --> SUPERH
    Arch --> ARM64
```

Sources: [objdiff-core/Cargo.toml:15-117]()

## Component Architecture

The core library is organized into several key functional components that work together to provide the complete diffing functionality. Each component handles a specific aspect of the diffing process.

```mermaid
classDiagram
    class DiffObjs{
        +diff_objs(left, right, prev, diff_config, mapping_config)
    }
    
    class ObjectDiff{
        +symbols: Vec~SymbolDiff~
        +sections: Vec~SectionDiff~
        +mapping_symbols: Vec~MappingSymbolDiff~
    }
    
    class SymbolDiff{
        +target_symbol: Option~usize~
        +match_percent: Option~f32~
        +diff_score: Option~(u64, u64)~
        +instruction_rows: Vec~InstructionDiffRow~
    }
    
    class SectionDiff{
        +match_percent: Option~f32~
        +data_diff: Vec~DataDiff~
        +reloc_diff: Vec~DataRelocationDiff~
    }
    
    class MappingConfig{
        +mappings: BTreeMap~String, String~
        +selecting_left: Option~String~
        +selecting_right: Option~String~
    }
    
    class DiffObjConfig{
        +space_between_args: bool
        +show_flags: bool
        +...other config options
    }
    
    DiffObjs --> ObjectDiff: produces
    DiffObjs --> MappingConfig: uses
    DiffObjs --> DiffObjConfig: uses
    ObjectDiff --> SymbolDiff: contains
    ObjectDiff --> SectionDiff: contains
    ObjectDiff --> MappingSymbolDiff: contains
```

Sources: [objdiff-core/src/diff/mod.rs:32-194]()

### Object Model

The core operates on a structured representation of object files, with the main components being:

1. **Object** - The top-level representation of a parsed object file
2. **Symbol** - Functions, variables, and other named entities within the object file
3. **Section** - Code, data, and BSS areas of the object file
4. **Relocation** - References to addresses that need to be resolved

When diffing objects, the system creates specialized diff structures for each of these components, tracking changes at multiple levels of granularity.

Sources: [objdiff-core/src/diff/mod.rs:32-152]()

## Diffing Process

The diffing engine follows a structured process to compare object files and generate detailed difference reports.

```mermaid
flowchart TD
    Start("Diff Objects") --> LoadObjects["Load Left, Right, and Prev Objects"]
    LoadObjects --> MatchSymbols["Match Symbols Between Objects"]
    MatchSymbols --> MatchSections["Match Sections Between Objects"]
    MatchSections --> InitializeDiffs["Initialize Diff Structures"]
    InitializeDiffs --> ProcessSymbols["Process Symbol Pairs"]
    
    ProcessSymbols --> |"Section Kind = Code"| DiffCode["Diff Code Symbols"]
    ProcessSymbols --> |"Section Kind = Data"| DiffData["Diff Data Symbols"]
    ProcessSymbols --> |"Section Kind = BSS/Common"| DiffBSS["Diff BSS Symbols"]
    
    DiffCode --> ProcessSections["Process Section Pairs"]
    DiffData --> ProcessSections
    DiffBSS --> ProcessSections
    
    ProcessSections --> |"Section Kind = Code"| DiffCodeSections["Diff Code Sections"]
    ProcessSections --> |"Section Kind = Data"| DiffDataSections["Diff Data Sections"]
    ProcessSections --> |"Section Kind = BSS/Common"| DiffBSSSections["Diff BSS Sections"]
    
    DiffCodeSections --> GenerateMappings["Generate Mapping Symbols (if needed)"]
    DiffDataSections --> GenerateMappings
    DiffBSSSections --> GenerateMappings
    
    GenerateMappings --> ReturnResult["Return DiffObjsResult"]
```

Sources: [objdiff-core/src/diff/mod.rs:188-371]()

### Symbol Matching Algorithm

One of the core components of the diffing process is the symbol matching algorithm, which determines which symbols from the left object should be compared with symbols from the right object.

```mermaid
flowchart TD
    Start["matching_symbols()"] --> ApplyMappings["Apply Manual Symbol Mappings"]
    ApplyMappings --> ProcessLeftSymbols["Process Left Object Symbols"]
    ProcessLeftSymbols --> |"For each symbol"| CheckSize["Check Symbol Size > 0"]
    CheckSize --> |"Yes"| CheckIgnored["Check Not Ignored"]
    CheckIgnored --> |"Yes"| FindMatch["Find Matching Symbol in Right Object"]
    FindMatch --> |"Exact Name Match"| AddMatch["Add to Symbol Matches"]
    FindMatch --> |"Compiler-Generated Match (@prefix)"| AddMatch
    FindMatch --> |"Metrowerks Symbol Match (name$number)"| AddMatch
    
    AddMatch --> NextSymbol["Next Symbol"]
    NextSymbol --> CheckSize
    
    CheckSize --> |"No"| NextSymbol
    CheckIgnored --> |"No"| NextSymbol
    
    ProcessLeftSymbols --> ProcessRightSymbols["Process Right Object Symbols"]
    ProcessRightSymbols --> |"For unmatched symbols"| AddRightOnly["Add Right-Only Symbols to Matches"]
    AddRightOnly --> ReturnMatches["Return Symbol Matches"]
```

Sources: [objdiff-core/src/diff/mod.rs:460-594](), [objdiff-core/src/diff/mod.rs:628-676]()

### Data Diffing

For data sections and symbols, the diffing process compares both the raw byte values and any relocations within the data.

```mermaid
flowchart TD
    Start["diff_data_symbol()"] --> GetSections["Get Symbol Sections"]
    GetSections --> CalculateRanges["Calculate Data Ranges"]
    CalculateRanges --> DiffRelocations["Diff Relocations in Ranges"]
    DiffRelocations --> DiffBytes["Diff Raw Bytes with Patience Algorithm"]
    DiffBytes --> CalculateByteMatchRatio["Calculate Byte Match Ratio"]
    
    CalculateByteMatchRatio --> AdjustForRelocations["Adjust Ratio for Relocation Matches"]
    AdjustForRelocations --> CalculatePercentage["Calculate Match Percentage"]
    CalculatePercentage --> CreateSymbolDiffs["Create Symbol Diff Results"]
    CreateSymbolDiffs --> Return["Return Left and Right SymbolDiffs"]
```

Sources: [objdiff-core/src/diff/data.rs:282-388]()

## Configuration System

The core library uses a configuration system that allows for customization of the diffing process through two main configuration structures:

1. **DiffObjConfig** - Controls diffing behavior such as display options and architecture-specific settings
2. **MappingConfig** - Manages manual symbol mappings and symbol selection for comparison

The configuration system allows for adaptability across different project requirements and architectures.

```mermaid
classDiagram
    class DiffObjConfig{
        +space_between_args: bool
        +show_flags: bool
        +mips_settings: MipsArchSettings
        +x86_settings: X86ArchSettings
        +separator() string
    }
    
    class MappingConfig{
        +mappings: BTreeMap~String, String~
        +selecting_left: Option~String~
        +selecting_right: Option~String~
    }
    
    class ProjectConfig{
        +diff_obj_config: DiffObjConfig
        +mapping_config: MappingConfig
    }
    
    ProjectConfig --> DiffObjConfig: contains
    ProjectConfig --> MappingConfig: contains
```

Sources: [objdiff-core/src/diff/mod.rs:26-30](), [objdiff-core/src/diff/mod.rs:449-458]()

## Result Generation

After processing all symbols and sections, the diffing engine produces a structured result that contains detailed information about the differences between the compared objects.

```mermaid
classDiagram
    class DiffObjsResult{
        +left: Option~ObjectDiff~
        +right: Option~ObjectDiff~
        +prev: Option~ObjectDiff~
    }
    
    class ObjectDiff{
        +symbols: Vec~SymbolDiff~
        +sections: Vec~SectionDiff~
        +mapping_symbols: Vec~MappingSymbolDiff~
    }
    
    class SymbolDiff{
        +target_symbol: Option~usize~
        +match_percent: Option~f32~
        +diff_score: Option~(u64, u64)~
        +instruction_rows: Vec~InstructionDiffRow~
    }
    
    class InstructionDiffRow{
        +ins_ref: Option~InstructionRef~
        +kind: InstructionDiffKind
        +branch_from: Option~InstructionBranchFrom~
        +branch_to: Option~InstructionBranchTo~
        +arg_diff: Vec~InstructionArgDiffIndex~
    }
    
    class SectionDiff{
        +match_percent: Option~f32~
        +data_diff: Vec~DataDiff~
        +reloc_diff: Vec~DataRelocationDiff~
    }
    
    DiffObjsResult --> ObjectDiff: contains
    ObjectDiff --> SymbolDiff: contains
    ObjectDiff --> SectionDiff: contains
    SymbolDiff --> InstructionDiffRow: contains
```

Sources: [objdiff-core/src/diff/mod.rs:154-186]()

## Feature System

The core library uses Cargo features to enable modular compilation, particularly for architecture-specific support. This allows users to include only the architectures they need, reducing binary size and compilation time.

| Feature Category | Available Features |
|-----------------|-------------------|
| Architectures   | mips, x86, arm, arm64, ppc, superh |
| Functionality   | bindings, build, config, dwarf, serde |
| Dependencies    | std (standard library support) |

Each architecture feature pulls in the necessary dependencies for parsing and disassembling code for that specific architecture, such as `rabbitizer` for MIPS, `iced-x86` for x86, and `unarm` for ARM.

Sources: [objdiff-core/Cargo.toml:15-117]()

## Extensibility

The architecture of objdiff-core is designed to be extensible in several ways:

1. **New Architectures** - Additional CPU architectures can be supported by implementing the `Arch` trait and integrating with a disassembler
2. **Custom Diffing Algorithms** - The diffing logic can be customized for specific project needs
3. **New Object Formats** - Support for additional object file formats can be added

This extensibility allows the system to adapt to various decompilation projects across different platforms and architectures.

Sources: [objdiff-core/Cargo.toml:84-117]()

## Integration with Interfaces

The `objdiff-core` library is designed to be a portable component that can be used by different user interfaces. It provides a clean API that is consumed by:

1. **objdiff-cli** - Command-line interface
2. **objdiff-gui** - Desktop graphical interface
3. **objdiff-wasm** - WebAssembly module for web use

Each interface presents the same diffing functionality with UI-specific adaptations, using the core library to handle the actual diffing work.

For more details about the specific interfaces, see [User Interfaces](#4).

---

# Page: Object File Parsing

# Object File Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objdiff-core/src/arch/arm.rs](objdiff-core/src/arch/arm.rs)
- [objdiff-core/src/arch/mod.rs](objdiff-core/src/arch/mod.rs)
- [objdiff-core/src/obj/mod.rs](objdiff-core/src/obj/mod.rs)
- [objdiff-core/src/obj/read.rs](objdiff-core/src/obj/read.rs)

</details>



## Purpose and Scope

This document details the object file parsing system within objdiff, which is responsible for reading, interpreting, and converting binary object files into objdiff's internal representation. This system forms the foundation for all subsequent diffing operations, as it extracts the necessary code, data, symbols, and relocations from object files. For information about how the actual diffing process works after parsing, see [Diffing Engine](#2.2).

## Object File Parsing Architecture

The object file parsing system is designed to handle multiple object file formats (ELF, COFF) and CPU architectures (MIPS, ARM, x86, PowerPC, SuperH, ARM64) through a flexible, extensible architecture.

```mermaid
graph TD
    subgraph "Object File Input"
        ObjFile["Object File\n(.o, .elf, etc.)"]
    end

    subgraph "Parsing Process"
        Parser["parse() function"]
        SectionMapping["map_sections()"]
        SymbolMapping["map_symbols()"]
        RelocationMapping["map_relocations()"]
        LineInfoParsing["parse_line_info()"]
        Combination["combine_sections()"]
    end

    subgraph "Architecture Support"
        ArchDetect["new_arch()"]
        ArchMips["ArchMips"]
        ArchX86["ArchX86"]
        ArchArm["ArchArm"]
        ArchPpc["ArchPpc"]
        ArchSuperH["ArchSuperH"]
        ArchArm64["ArchArm64"]
    end

    subgraph "Output"
        ObjdiffObject["Object struct"]
        Sections["Sections"]
        Symbols["Symbols"]
        Relocations["Relocations"]
    end

    ObjFile --> Parser
    Parser --> ArchDetect
    ArchDetect --> |"Creates appropriate implementation"| ArchImplementation
    
    ArchImplementation --> |"Architecture-specific processing"| Parser
    
    Parser --> SectionMapping
    Parser --> SymbolMapping
    Parser --> RelocationMapping
    Parser --> LineInfoParsing
    Parser --> Combination
    
    SectionMapping --> Sections
    SymbolMapping --> Symbols
    RelocationMapping --> Relocations
    
    Sections --> ObjdiffObject
    Symbols --> ObjdiffObject
    Relocations --> ObjdiffObject

    class ArchImplementation["Architecture\nImplementation"]
    ArchMips -.-> ArchImplementation
    ArchX86 -.-> ArchImplementation
    ArchArm -.-> ArchImplementation
    ArchPpc -.-> ArchImplementation
    ArchSuperH -.-> ArchImplementation
    ArchArm64 -.-> ArchImplementation
```

Sources: [objdiff-core/src/obj/read.rs:858-887](), [objdiff-core/src/arch/mod.rs:388-407]()

## Parsing Process

The object file parsing process follows these key steps:

1. **File Reading**: The object file is read from disk or memory
2. **Architecture Detection**: The appropriate architecture implementation is created based on the object file's architecture
3. **Section Mapping**: Sections from the object file are mapped to objdiff's internal representation
4. **Symbol Mapping**: Symbols are extracted and mapped to objdiff's symbol representation
5. **Relocation Processing**: Relocations are processed and linked to symbols
6. **Size Inference**: For symbols with unknown sizes, sizes are inferred based on adjacent symbols
7. **Line Information Parsing**: Debug line information is extracted if available
8. **Section Combination** (optional): Related sections can be combined for better analysis
9. **Post-initialization**: Architecture-specific post-processing is performed

```mermaid
flowchart TD
    Start["Start Parsing"] --> ReadFile["Read Object File"]
    ReadFile --> CreateArch["Create Architecture\nImplementation"]
    CreateArch --> ParseSplitMeta["Parse Split Metadata\n(if present)"]
    
    ParseSplitMeta --> MapSections["Map Sections\nfrom object file to internal format"]
    MapSections --> MapSymbols["Map Symbols\nfrom object file to internal format"]
    
    MapSymbols --> InferSymbolSizes["Infer Symbol Sizes\nfor 0-size symbols"]
    InferSymbolSizes --> MapRelocations["Map Relocations\nbetween sections and symbols"]
    
    MapRelocations --> CalculatePooledRelocs["Calculate Pooled Relocations\n(for architectures like PowerPC)"]
    CalculatePooledRelocs --> ParseLineInfo["Parse Line Information\nfrom debug sections"]
    
    ParseLineInfo --> CombineSections["Combine Sections\n(if configured)"]
    CombineSections --> ArchPostInit["Architecture Post-Initialization"]
    
    ArchPostInit --> CreateObject["Create Final Object\nwith parsed data"]
    CreateObject --> End["End Parsing"]
```

Sources: [objdiff-core/src/obj/read.rs:858-887]()

### Key Parsing Components

#### Section Mapping

The `map_sections` function translates sections from the object file into objdiff's `Section` structure:

```mermaid
graph TD
    ObjectSection["object::Section"] --> SectionMapping["map_sections()"]
    SectionMapping --> ParseName["Extract section name"]
    ParseName --> DetermineKind["Determine section kind\n(Code, Data, Bss)"]
    DetermineKind --> ReadData["Read section data\n(if relevant)"]
    ReadData --> CreateSection["Create Section structure"]
    CreateSection --> SectionResult["Vec<Section>"]
```

Sources: [objdiff-core/src/obj/read.rs:225-277]()

#### Symbol Mapping

The `map_symbols` function extracts symbols from the object file and creates objdiff's internal `Symbol` representation:

```mermaid
graph TD
    ObjectSymbols["object::Symbol collection"] --> SymbolMapping["map_symbols()"]
    SymbolMapping --> ExtractName["Extract symbol name"]
    ExtractName --> DetermineSize["Determine symbol size"]
    DetermineSize --> ExtractFlags["Extract symbol flags\n(Global, Local, etc.)"]
    ExtractFlags --> DetermineKind["Determine symbol kind\n(Function, Object, Section)"]
    DetermineKind --> ArchSymbolAddress["Apply arch-specific\nsymbol address handling"]
    ArchSymbolAddress --> Demangle["Demangle name\n(if applicable)"]
    Demangle --> CreateSymbol["Create Symbol structure"]
    CreateSymbol --> InferSizes["Infer missing symbol sizes"]
    InferSizes --> SymbolResult["Vec<Symbol>"]
```

Sources: [objdiff-core/src/obj/read.rs:32-97](), [objdiff-core/src/obj/read.rs:99-122](), [objdiff-core/src/obj/read.rs:126-223]()

#### Relocation Processing

The `map_relocations` function processes relocations from the object file and links them to symbols:

```mermaid
graph TD
    ObjectRelocations["object::Relocation collection"] --> RelocationMapping["map_relocations()"]
    RelocationMapping --> GroupSymbols["Group symbols by section"]
    GroupSymbols --> ForEachSection["Process each section"]
    ForEachSection --> ForEachRelocation["Process each relocation"]
    ForEachRelocation --> ExtractRelocationInfo["Extract address, flags, target"]
    ExtractRelocationInfo --> ResolveTargetSymbol["Resolve target symbol"]
    ResolveTargetSymbol --> CalculateAddend["Calculate relocation addend"]
    CalculateAddend --> CreateRelocation["Create Relocation structure"]
    CreateRelocation --> RelocationResult["Updated Section.relocations"]
```

Sources: [objdiff-core/src/obj/read.rs:322-390](), [objdiff-core/src/obj/read.rs:392-433]()

## Architecture Support

The system supports multiple CPU architectures through the `Arch` trait, which defines the interface for architecture-specific operations. Each supported architecture implements this trait.

```mermaid
classDiagram
    class Arch {
        <<trait>>
        +scan_instructions_internal()
        +display_instruction()
        +implcit_addend()
        +demangle()
        +reloc_name()
        +data_reloc_size()
        +symbol_address()
        +extra_symbol_flags()
        +post_init()
    }
    
    Arch <|-- ArchMips
    Arch <|-- ArchX86 
    Arch <|-- ArchArm
    Arch <|-- ArchPpc
    Arch <|-- ArchSuperH
    Arch <|-- ArchArm64
    
    class ArchMips {
        -endianness
        -abi
        -ri_gp_value
        -paired_relocations
    }
    
    class ArchX86 {
        -arch: X86/X86_64
        -endianness
    }
    
    class ArchArm {
        -disasm_modes
        -endianness
        -detected_version
    }
    
    class ArchPpc {
        -endianness
        -exception_info
    }
    
    class ArchSuperH {
        -endianness
    }
    
    class ArchArm64 {
        -endianness
    }
```

The `new_arch` function creates the appropriate architecture implementation based on the object file's architecture:

```rust
pub fn new_arch(object: &object::File) -> Result<Box<dyn Arch>> {
    use object::Object as _;
    Ok(match object.architecture() {
        #[cfg(feature = "ppc")]
        object::Architecture::PowerPc => Box::new(ppc::ArchPpc::new(object)?),
        #[cfg(feature = "mips")]
        object::Architecture::Mips => Box::new(mips::ArchMips::new(object)?),
        #[cfg(feature = "x86")]
        object::Architecture::I386 | object::Architecture::X86_64 => {
            Box::new(x86::ArchX86::new(object)?)
        }
        #[cfg(feature = "arm")]
        object::Architecture::Arm => Box::new(arm::ArchArm::new(object)?),
        #[cfg(feature = "arm64")]
        object::Architecture::Aarch64 => Box::new(arm64::ArchArm64::new(object)?),
        #[cfg(feature = "superh")]
        object::Architecture::SuperH => Box::new(superh::ArchSuperH::new(object)?),
        arch => bail!("Unsupported architecture: {arch:?}"),
    })
}
```

Sources: [objdiff-core/src/arch/mod.rs:388-407]()

### Architecture-Specific Operations

Each architecture implementation provides these key capabilities:

1. **Instruction Scanning**: Converts raw binary code into a list of instruction references
2. **Instruction Display**: Formats instructions for display in the diff view
3. **Relocation Handling**: Processes architecture-specific relocations
4. **Symbol Processing**: Handles architecture-specific symbol attributes

For example, ARM architecture support:

```mermaid
graph TD
    subgraph "ARM Architecture Implementation"
        ArchArm["ArchArm struct"]
        DetectVersion["Detect ARM version\n(v4t, v5te, v6k)"]
        ParseFlags["Parse ARM-specific flags"]
        DisasmModes["Track disassembly modes\n(ARM, Thumb, Data)"]
        ProcessInstructions["Process ARM/Thumb instructions"]
    end
    
    Object --> ArchArm
    ArchArm --> DetectVersion
    ArchArm --> ParseFlags
    ArchArm --> DisasmModes
    ArchArm --> ProcessInstructions
    
    ProcessInstructions --> ParsedInstructions["Parsed Instructions"]
```

Sources: [objdiff-core/src/arch/arm.rs:22-183](), [objdiff-core/src/arch/arm.rs:185-457]()

## Key Data Structures

The object file parsing system builds and populates these primary data structures:

### Object

The `Object` struct is the main container for all parsed object file data:

```rust
pub struct Object {
    pub arch: Box<dyn Arch>,
    pub endianness: object::Endianness,
    pub symbols: Vec<Symbol>,
    pub sections: Vec<Section>,
    pub split_meta: Option<SplitMeta>,
    #[cfg(feature = "std")]
    pub path: Option<std::path::PathBuf>,
    #[cfg(feature = "std")]
    pub timestamp: Option<filetime::FileTime>,
}
```

Sources: [objdiff-core/src/obj/mod.rs:251-263]()

### Section

The `Section` struct represents a section from an object file:

```rust
pub struct Section {
    /// Unique section ID
    pub id: String,
    pub name: String,
    pub address: u64,
    pub size: u64,
    pub kind: SectionKind,
    pub data: SectionData,
    pub flags: SectionFlagSet,
    pub align: Option<NonZeroU64>,
    pub relocations: Vec<Relocation>,
    /// Line number info (.line or .debug_line section)
    pub line_info: BTreeMap<u64, u32>,
    /// Original virtual address (from .note.split section)
    pub virtual_address: Option<u64>,
}
```

Sections have one of these kinds:

```rust
pub enum SectionKind {
    Unknown = -1,
    Code,
    Data,
    Bss,
    Common,
}
```

Sources: [objdiff-core/src/obj/mod.rs:65-81](), [objdiff-core/src/obj/mod.rs:25-33]()

### Symbol

The `Symbol` struct represents a symbol from an object file:

```rust
pub struct Symbol {
    pub name: String,
    pub demangled_name: Option<String>,
    pub address: u64,
    pub size: u64,
    pub kind: SymbolKind,
    pub section: Option<usize>,
    pub flags: SymbolFlagSet,
    /// Alignment (from Metrowerks .comment section)
    pub align: Option<NonZeroU32>,
    /// Original virtual address (from .note.split section)
    pub virtual_address: Option<u64>,
}
```

Symbols have one of these kinds:

```rust
pub enum SymbolKind {
    Unknown,
    Function,
    Object,
    Section,
}
```

Sources: [objdiff-core/src/obj/mod.rs:236-249](), [objdiff-core/src/obj/mod.rs:227-234]()

### Relocation

The `Relocation` struct represents a relocation from an object file:

```rust
pub struct Relocation {
    pub flags: RelocationFlags,
    pub address: u64,
    pub target_symbol: usize,
    pub addend: i64,
}
```

Sources: [objdiff-core/src/obj/mod.rs:317-323]()

## Section and Symbol Size Inference

A notable feature of the object file parsing system is its ability to infer symbol sizes when they're not explicitly provided in the object file. This is important for accurate diffing.

```mermaid
flowchart TD
    Start["Start Size Inference"] --> SortSymbols["Sort symbols by section\nand address"]
    SortSymbols --> ProcessSymbols["Process each symbol"]
    
    ProcessSymbols --> HasSize{"Symbol size > 0?"}
    HasSize -->|"Yes"| NextSymbol["Continue to next symbol"]
    
    HasSize -->|"No"| FindNextInSection["Find next symbol\nin same section"]
    FindNextInSection --> FoundNext{"Found next symbol?"}
    
    FoundNext -->|"Yes"| CalculateSize["Calculate size as\ndifference between addresses"]
    FoundNext -->|"No"| UseSection["Use section end\nto calculate size"]
    
    CalculateSize --> SetSize["Set symbol size"]
    UseSection --> SetSize
    
    SetSize --> SetFlag["Set SizeInferred flag"]
    SetFlag --> InferKind["Infer symbol kind\nbased on section"]
    InferKind --> NextSymbol
    
    NextSymbol --> AllDone{"All symbols\nprocessed?"}
    AllDone -->|"No"| ProcessSymbols
    AllDone -->|"Yes"| End["End Size Inference"]
```

Sources: [objdiff-core/src/obj/read.rs:126-132](), [objdiff-core/src/obj/read.rs:133-223]()

## Section Combination

The object file parsing system can optionally combine related sections for more coherent analysis, particularly useful for object files with many small sections (like COFF files).

```mermaid
flowchart TD
    Start["Start Section Combination"] --> GroupSections["Group sections by type\n(Code, Data)"]
    GroupSections --> CheckConfig{"Configuration enables\nsection combining?"}
    
    CheckConfig -->|"Yes"| ProcessGroups["Process each section group"]
    CheckConfig -->|"No"| End["End (no combination)"]
    
    ProcessGroups --> SingleSection{"Group has\nmultiple sections?"}
    SingleSection -->|"No"| NextGroup["Continue to next group"]
    SingleSection -->|"Yes"| SortSections["Sort sections\n(for COFF section groups)"]
    
    SortSections --> CalculateOffsets["Calculate new offsets\nfor each section"]
    CalculateOffsets --> CombineData["Combine section data"]
    CombineData --> AdjustRelocations["Adjust relocations\nwith new offsets"]
    
    AdjustRelocations --> UpdateSymbols["Update symbol addresses\nand section references"]
    UpdateSymbols --> AdjustSectionSymbols["Adjust section symbols"]
    AdjustSectionSymbols --> NextGroup
    
    NextGroup --> AllDone{"All groups\nprocessed?"}
    AllDone -->|"No"| ProcessGroups
    AllDone -->|"Yes"| End2["End Section Combination"]
```

Sources: [objdiff-core/src/obj/read.rs:684-716](), [objdiff-core/src/obj/read.rs:718-844]()

## Summary

The object file parsing system in objdiff provides a comprehensive, flexible framework for reading and interpreting object files across different formats and architectures. It forms the foundation of the diffing process by extracting all the necessary information about code, data, symbols, and relocations. The system's architecture-aware design ensures accurate handling of platform-specific details, while features like size inference and section combination enhance the quality of the parsed data for subsequent diffing operations.

---

# Page: Diffing Engine

# Diffing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objdiff-cli/src/cmd/diff.rs](objdiff-cli/src/cmd/diff.rs)
- [objdiff-cli/src/cmd/report.rs](objdiff-cli/src/cmd/report.rs)
- [objdiff-core/src/diff/code.rs](objdiff-core/src/diff/code.rs)
- [objdiff-core/src/diff/data.rs](objdiff-core/src/diff/data.rs)
- [objdiff-core/src/diff/display.rs](objdiff-core/src/diff/display.rs)
- [objdiff-core/src/diff/mod.rs](objdiff-core/src/diff/mod.rs)

</details>



The Diffing Engine is the core component of objdiff responsible for comparing object files and computing their differences. It handles diffing between various types of sections (code, data, BSS) and generates match percentages to indicate how similar the objects are. This document explains the architecture and algorithms behind the diffing process.

## Core Architecture

The Diffing Engine processes pairs of object files to determine similarities and differences, working at both the section and symbol level. The results are used by user interfaces to display meaningful comparisons.

```mermaid
flowchart TD
    subgraph "Diffing Engine"
        diffObjs["diff_objs()"] --> symbolMatching["matching_symbols()"]
        diffObjs --> sectionMatching["matching_sections()"]
        
        symbolMatching --> |"Code symbols"| diffCode["diff_code()"]
        symbolMatching --> |"Data symbols"| diffData["diff_data_symbol()"]
        symbolMatching --> |"BSS symbols"| diffBss["diff_bss_symbol()"]
        
        sectionMatching --> |"Code sections"| genericSection["diff_generic_section()"]
        sectionMatching --> |"Data sections"| dataSection["diff_data_section()"]
        sectionMatching --> |"BSS sections"| bssSection["diff_bss_section()"]
        
        diffCode --> diffInstructions["diff_instructions()"]
        diffInstructions --> diffInstruction["diff_instruction()"]
        
        diffData --> dataRelocs["diff_data_relocs_for_range()"]
    end
    
    Object["Object Files"] --> diffObjs
    DiffConfig["Diff Configuration"] --> diffObjs
    MappingConfig["Symbol Mappings"] --> diffObjs
    
    diffObjs --> DiffResult["DiffObjsResult"]
```

Sources: [objdiff-core/src/diff/mod.rs:188-371](), [objdiff-core/src/diff/code.rs:52-158](), [objdiff-core/src/diff/data.rs:282-388]()

## Diffing Process

### Symbol and Section Matching

The diffing process begins by matching symbols and sections between the target and base objects:

```mermaid
flowchart TD
    subgraph "Symbol Matching Process"
        startMatch["Start Symbol Matching"] --> manualMap["Apply Manual Mappings"]
        manualMap --> iterLeft["Iterate Left Object Symbols"]
        iterLeft --> findMatch["Find Matching Symbol in Right"]
        findMatch --> |"Match Found"| addMatch["Add to Matches"]
        findMatch --> |"No Match"| noMatch["Add with no Right Match"]
        iterLeft --> iterRight["Iterate Remaining Right Symbols"]
        iterRight --> addRight["Add with no Left Match"]
    end
    
    subgraph "Finding Match Strategies"
        findMatch --> exactName["Try Exact Name Match"]
        exactName --> compilerGen["Try Compiler-Generated Match (@123)"]
        compilerGen --> metrowerks["Try Metrowerks Symbol Match (name$123)"]
    end
```

Sources: [objdiff-core/src/diff/mod.rs:530-594](), [objdiff-core/src/diff/mod.rs:628-676](), [objdiff-core/src/diff/mod.rs:679-713]()

### Core Diffing Workflow

After matching, the engine diffs each matched pair of symbols and sections:

```mermaid
sequenceDiagram
    participant D as diff_objs()
    participant SM as Symbol Matching
    participant SC as Section Matching
    participant CD as Code Diffing
    participant DD as Data Diffing
    participant BD as BSS Diffing
    
    D->>SM: matching_symbols()
    D->>SC: matching_sections()
    
    loop For each matched symbol
        D->>D: Check section kind
        alt Code Section
            D->>CD: diff_code()
        else Data Section
            D->>DD: diff_data_symbol()
        else BSS/Common Section
            D->>BD: diff_bss_symbol()
        end
    end
    
    loop For each matched section
        D->>D: Check section kind
        alt Code Section
            D->>CD: diff_generic_section()
        else Data Section
            D->>DD: diff_data_section()
        else BSS/Common Section
            D->>BD: diff_bss_section()
        end
    end
```

Sources: [objdiff-core/src/diff/mod.rs:188-371]()

## Code Diffing

Code diffing is one of the most complex parts of the diffing engine, as it needs to account for different instruction formats, relocations, and branch destinations.

### Instruction Diffing Process

```mermaid
flowchart TD
    diffCode["diff_code()"] --> extractInsts["Extract Instructions"]
    extractInsts --> diffInsts["diff_instructions()"]
    diffInsts --> resolveB["resolve_branches()"]
    
    subgraph "Per Instruction"
        diffInst["diff_instruction()"] --> checkOpcodes["Compare Opcodes"]
        checkOpcodes --> |"Match"| checkCode["Compare Raw Code Bytes"]
        checkOpcodes --> |"Mismatch"| replace["Mark as Replace"]
        
        checkCode --> |"Match"| same["Mark as Same"]
        checkCode --> |"Mismatch"| checkArgs["Compare Instruction Args"]
        
        checkArgs --> |"All Match"| same
        checkArgs --> |"Opcode Mismatch"| opMismatch["Mark as OpMismatch"]
        checkArgs --> |"Args Mismatch"| argMismatch["Mark as ArgMismatch"]
    end
    
    resolveB --> diffEachInst["For each instruction pair"]
    diffEachInst --> diffInst
    
    diffCode --> calcScore["Calculate Match Score"]
```

The match percentage is calculated based on a penalty system:

| Difference Type | Penalty |
|-----------------|---------|
| Immediate Value Diff | 1 |
| Register/Other Arg Diff | 5 |
| Instruction Replacement | 60 |
| Instruction Insert/Delete | 100 |

The final match percentage: `(1.0 - (diff_score / max_score)) * 100.0`

Sources: [objdiff-core/src/diff/code.rs:52-158](), [objdiff-core/src/diff/code.rs:160-213](), [objdiff-core/src/diff/code.rs:397-504]()

## Data Diffing

Data diffing handles both raw binary data and relocations within data sections.

### Data Symbol Diffing

```mermaid
flowchart TD
    diffData["diff_data_symbol()"] --> extractData["Extract Symbol Data"]
    extractData --> diffBytes["Diff Raw Bytes"]
    diffBytes --> diffRelocs["diff_data_relocs_for_range()"]
    
    diffBytes --> bytesMatchRatio["Calculate Bytes Match Ratio"]
    diffRelocs --> relocMatchRatio["Calculate Reloc Match Ratio"]
    
    bytesMatchRatio --> weightedAvg["Calculate Weighted Average"]
    relocMatchRatio --> weightedAvg
    
    weightedAvg --> percentage["Final Match Percentage"]
```

Data sections may contain relocations (references to other symbols). The engine compares both the raw bytes and the relocation information to determine the overall match percentage.

Sources: [objdiff-core/src/diff/data.rs:282-388](), [objdiff-core/src/diff/data.rs:132-280]()

## BSS Diffing

BSS (Block Started by Symbol) sections contain uninitialized data. Since there's no actual data to compare, the diffing is based on symbol sizes and layout.

### BSS Symbol Diffing

```mermaid
flowchart TD
    diffBss["diff_bss_symbol()"] --> compareSizes["Compare Symbol Sizes"]
    compareSizes --> |"Sizes Match"| match100["100% Match"]
    compareSizes --> |"Sizes Differ"| match50["50% Match"]
```

### BSS Section Diffing

```mermaid
flowchart TD
    diffBssSection["diff_bss_section()"] --> extractSymbols["Extract Symbol Addresses and Sizes"]
    extractSymbols --> diffLayout["Diff Symbol Layout"]
    diffLayout --> layoutMatch["Calculate Layout Match Percentage"]
    
    extractSymbols --> diffByName["diff_generic_section() (by name)"]
    diffByName --> nameMatch["Calculate Name Match Percentage"]
    
    layoutMatch --> |"Compare"| chooseBetter["Choose Higher Percentage"]
    nameMatch --> |"Compare"| chooseBetter
```

Sources: [objdiff-core/src/diff/data.rs:13-36](), [objdiff-core/src/diff/data.rs:420-458]()

## Configuration

The diffing engine can be configured with two main configuration structs:

### DiffObjConfig

Controls various aspects of the diffing process, including:

- How function relocations are compared (`FunctionRelocDiffs`)
- Whether to combine data and text sections
- Architecture-specific settings (PowerPC pool relocations, etc.)
- Formatting options (space between arguments)

### MappingConfig

Controls symbol mappings between objects:

- Manual symbol mappings (from target to base)
- Selection mode for comparisons

Sources: [objdiff-core/src/diff/mod.rs:449-458](), [objdiff-cli/src/cmd/diff.rs:181-195]()

## Data Structures

The diffing engine uses several key data structures to represent diffing results:

### DiffObjsResult

Contains the overall diffing result with left and right object diffs:

```mermaid
classDiagram
    class DiffObjsResult {
        +left: Option<ObjectDiff>
        +right: Option<ObjectDiff>
        +prev: Option<ObjectDiff>
    }
    
    class ObjectDiff {
        +symbols: Vec<SymbolDiff>
        +sections: Vec<SectionDiff>
        +mapping_symbols: Vec<MappingSymbolDiff>
    }
    
    class SymbolDiff {
        +target_symbol: Option<usize>
        +match_percent: Option<f32>
        +diff_score: Option<(u64, u64)>
        +instruction_rows: Vec<InstructionDiffRow>
    }
    
    class SectionDiff {
        +match_percent: Option<f32>
        +data_diff: Vec<DataDiff>
        +reloc_diff: Vec<DataRelocationDiff>
    }
    
    DiffObjsResult --> "0..1" ObjectDiff: left
    DiffObjsResult --> "0..1" ObjectDiff: right
    DiffObjsResult --> "0..1" ObjectDiff: prev
    ObjectDiff --> "*" SymbolDiff: symbols
    ObjectDiff --> "*" SectionDiff: sections
```

### InstructionDiffRow

Represents a single row in a code diffing result:

```mermaid
classDiagram
    class InstructionDiffRow {
        +ins_ref: Option<InstructionRef>
        +kind: InstructionDiffKind
        +branch_from: Option<InstructionBranchFrom>
        +branch_to: Option<InstructionBranchTo>
        +arg_diff: Vec<InstructionArgDiffIndex>
    }
    
    class InstructionDiffKind {
        <<enum>>
        None
        OpMismatch
        ArgMismatch
        Replace
        Delete
        Insert
    }
```

Sources: [objdiff-core/src/diff/mod.rs:32-181]()

## Integration with UI Components

The diffing engine integrates with both the CLI and GUI interfaces through the `display` module:

```mermaid
flowchart TD
    subgraph "Diffing Engine"
        diffEngine["Core Diffing Logic"]
        display["Display Module"]
    end
    
    subgraph "User Interfaces"
        cli["CLI Interface"]
        gui["GUI Interface"]
        wasm["WebAssembly Interface"]
    end
    
    diffEngine --> |"DiffObjsResult"| display
    display --> |"display_row()"| cli
    display --> |"display_row()"| gui
    display --> |"display_row()"| wasm
    
    cli --> |"run_oneshot()"| userCLI["Command Line Output"]
    gui --> |"FunctionDiffUi"| userGUI["GUI Display"]
    wasm --> |"JavaScript API"| userWeb["Web Display"]
```

The `display_row` function in the display module is responsible for rendering individual instruction diff rows with appropriate colors and formatting for the various user interfaces.

Sources: [objdiff-core/src/diff/display.rs:151-289](), [objdiff-cli/src/cmd/diff.rs:197-221]()

## Relationship to Other Components

The diffing engine is a central component that depends on the object parsing system (see [Object File Parsing](#2.1)) and feeds into the report generation system (see [Report Generation](#2.4)).

For architecture-specific handling of instructions, the diffing engine relies on the architecture support modules (see [Architecture Support](#3)), which implement the `Arch` trait to provide specialized disassembly and instruction comparison logic for each CPU architecture.

Sources: [objdiff-cli/src/cmd/report.rs:77-157]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objdiff-core/src/config/mod.rs](objdiff-core/src/config/mod.rs)
- [objdiff-gui/src/app.rs](objdiff-gui/src/app.rs)
- [objdiff-gui/src/app_config.rs](objdiff-gui/src/app_config.rs)
- [objdiff-gui/src/config.rs](objdiff-gui/src/config.rs)
- [objdiff-gui/src/views/config.rs](objdiff-gui/src/views/config.rs)

</details>



The Configuration System in objdiff provides a comprehensive framework for managing project settings, object file configurations, and diffing preferences. This system enables users to control how the diffing process works, configure build settings, and organize project objects in a structured manner.

For information about report generation, see [Report Generation](#2.4). For details on how to configure a project as a user, see [Project Configuration](#5.1).

## Configuration System Overview

The objdiff configuration system consists of several distinct but interconnected components:

```mermaid
classDiagram
    class ProjectConfig {
        +min_version: Option~String~
        +custom_make: Option~String~
        +target_dir: Option~Path~
        +base_dir: Option~Path~
        +build_base: Option~bool~
        +build_target: Option~bool~
        +watch_patterns: Option~Vec~
        +units: Option~Vec~ProjectObject~~
        +units() Vec~ProjectObject~
        +build_watch_patterns() Vec~Glob~
    }
    
    class ProjectObject {
        +name: Option~String~
        +path: Option~Path~
        +target_path: Option~Path~
        +base_path: Option~Path~
        +metadata: Option~ProjectObjectMetadata~
        +symbol_mappings: Option~BTreeMap~
        +name() String
        +complete() Option~bool~
        +reverse_fn_order() Option~bool~
        +hidden() bool
        +source_path() Option~Path~
    }
    
    class ProjectObjectMetadata {
        +complete: Option~bool~
        +reverse_fn_order: Option~bool~
        +source_path: Option~Path~
        +progress_categories: Option~Vec~String~~
        +auto_generated: Option~bool~
    }
    
    class AppConfig {
        +version: u32
        +custom_make: Option~String~
        +project_dir: Option~Path~
        +target_obj_dir: Option~Path~
        +base_obj_dir: Option~Path~
        +selected_obj: Option~ObjectConfig~
        +rebuild_on_changes: bool
        +watch_patterns: Vec~Glob~
        +diff_obj_config: DiffObjConfig
    }
    
    class ObjectConfig {
        +name: String
        +target_path: Option~Path~
        +base_path: Option~Path~
        +reverse_fn_order: Option~bool~
        +complete: Option~bool~
        +hidden: bool
        +symbol_mappings: BTreeMap~String,String~
    }
    
    class DiffObjConfig {
        +function_reloc_diffs: FunctionRelocDiffs
        +space_between_args: bool
        +combine_data_sections: bool
        +architecture_specific_settings()
    }
    
    ProjectConfig "1" --> "*" ProjectObject: contains
    ProjectObject "1" --> "0..1" ProjectObjectMetadata: has
    AppConfig "1" --> "0..1" ObjectConfig: selected
    AppConfig "1" --> "1" DiffObjConfig: has
```

Sources: [objdiff-core/src/config/mod.rs:14-169](). [objdiff-gui/src/app.rs:93-146](). [objdiff-gui/src/app.rs:191-245]().

## Configuration Files and Storage

The configuration system operates with two main storage mechanisms:

1. **Project Configuration Files**: JSON/YAML files stored in the project root directory
2. **Application Configuration**: Settings stored in the application's persistent storage

```mermaid
flowchart TD
    subgraph "Project Directory"
        ProjectConfigFile["objdiff.json/yml/yaml"]
    end
    
    subgraph "Application Storage"
        AppStorage["eframe::Storage"]
    end
    
    subgraph "Configuration Components"
        ProjectConfig["ProjectConfig"]
        AppConfig["AppConfig"]
        DiffObjConfig["DiffObjConfig"]
        ObjectConfig["ObjectConfig"]
    end
    
    ProjectConfigFile --> |"try_project_config()"| ProjectConfig
    AppStorage --> |"deserialize_config()"| AppConfig
    
    ProjectConfig --> |"load_project_config()"| AppConfig
    AppConfig --> |"save()"| AppStorage
    ProjectConfig --> |"save_project_config()"| ProjectConfigFile
    
    AppConfig --> DiffObjConfig
    AppConfig --> ObjectConfig
```

Sources: [objdiff-core/src/config/mod.rs:191-264](). [objdiff-gui/src/app_config.rs:26-57](). [objdiff-gui/src/config.rs:74-131]().

### Project Configuration Files

The system looks for project configuration files in the project directory in the following order:

1. `objdiff.json`
2. `objdiff.yml`
3. `objdiff.yaml`

The project configuration contains build settings, object file definitions, and project-specific preferences. This allows projects to version-control their diffing configurations and share them among team members.

### Persistent Application Configuration

When project files aren't available or for user-specific preferences, the application stores settings in its persistent storage. This includes:

- Recent projects list
- UI preferences
- Architecture-specific diffing options
- Selected objects and their configuration

## ProjectConfig Structure

The `ProjectConfig` structure is the cornerstone of project-level configuration:

```
ProjectConfig
├── min_version: Option<String>        # Minimum objdiff version required
├── custom_make: Option<String>        # Custom build program (e.g., "ninja")
├── custom_args: Option<Vec<String>>   # Build program arguments
├── target_dir: Option<Path>           # Directory for target objects
├── base_dir: Option<Path>             # Directory for base objects
├── build_base: Option<bool>           # Whether to build base objects
├── build_target: Option<bool>         # Whether to build target objects
├── watch_patterns: Option<Vec<String>> # Patterns for file watching
├── units: Option<Vec<ProjectObject>>  # Object files in the project
└── progress_categories: Option<Vec<ProjectProgressCategory>> # Progress tracking
```

Sources: [objdiff-core/src/config/mod.rs:14-46](). [objdiff-core/src/config/mod.rs:191-201]().

### ProjectObject Structure

Each object in the project is defined by a `ProjectObject` structure:

```
ProjectObject
├── name: Option<String>               # Object name
├── path: Option<Path>                 # Relative path to the object
├── target_path: Option<Path>          # Custom target path 
├── base_path: Option<Path>            # Custom base path
├── metadata: Option<ProjectObjectMetadata> # Additional metadata
├── scratch: Option<ScratchConfig>     # Scratch build configuration
└── symbol_mappings: Option<BTreeMap<String, String>> # Symbol name mappings
```

Sources: [objdiff-core/src/config/mod.rs:74-106](). [objdiff-core/src/config/mod.rs:134-169]().

## Application Configuration

The `AppConfig` structure manages application-level settings:

```
AppConfig
├── version: u32                       # Configuration version
├── custom_make: Option<String>        # Custom build program
├── custom_args: Option<Vec<String>>   # Build program arguments
├── project_dir: Option<Path>          # Project directory
├── target_obj_dir: Option<Path>       # Target objects directory
├── base_obj_dir: Option<Path>         # Base objects directory
├── selected_obj: Option<ObjectConfig> # Currently selected object
├── build_base: bool                   # Whether to build base objects
├── build_target: bool                 # Whether to build target objects
├── rebuild_on_changes: bool           # Auto-rebuild on file changes
├── auto_update_check: bool            # Check for updates automatically
├── watch_patterns: Vec<Glob>          # File patterns to watch
├── recent_projects: Vec<String>       # List of recent projects
└── diff_obj_config: DiffObjConfig     # Diffing configuration
```

Sources: [objdiff-gui/src/app.rs:191-245](). [objdiff-gui/src/app.rs:227-245]().

### Object Configuration

The `ObjectConfig` structure represents a selected object for diffing:

```
ObjectConfig
├── name: String                       # Object name
├── target_path: Option<Path>          # Path to target object
├── base_path: Option<Path>            # Path to base object
├── reverse_fn_order: Option<bool>     # Reverse function order
├── complete: Option<bool>             # Whether object is complete
├── hidden: bool                       # Whether object is hidden
├── scratch: Option<ScratchConfig>     # Scratch build configuration
├── source_path: Option<Path>          # Path to source file
└── symbol_mappings: BTreeMap<String, String> # Symbol name mappings
```

Sources: [objdiff-gui/src/app.rs:93-146](). [objdiff-gui/src/app.rs:112-145]().

## Configuration Loading Flow

The system loads configuration through a multi-step process:

```mermaid
sequenceDiagram
    participant App as Application
    participant Storage as App Storage
    participant ProjectDir as Project Directory
    participant AppConfig as AppConfig
    participant ProjectConfig as ProjectConfig
    
    App->>Storage: Load previous app state
    Storage-->>App: Return stored AppConfig
    
    App->>AppConfig: Initialize with stored config
    
    alt Project directory exists
        App->>ProjectDir: Search for config file
        ProjectDir-->>App: Find objdiff.json/yml/yaml
        App->>ProjectConfig: Parse project config 
        
        App->>AppConfig: Update with project settings
        Note over App,AppConfig: Override paths, build settings
        
        ProjectConfig-->>AppConfig: Load object configurations
        Note over ProjectConfig,AppConfig: Create ObjectConfig for each ProjectObject
    end
    
    App->>AppConfig: Update with user changes
    App->>Storage: Save updated configuration
    
    alt User modifies project config
        App->>ProjectDir: Save updated project config
    end
```

Sources: [objdiff-gui/src/app.rs:427-484](). [objdiff-gui/src/config.rs:74-131](). [objdiff-gui/src/app_config.rs:26-57]().

## Configuration Versioning

The configuration system includes version management to handle upgrades between different app versions:

```mermaid
flowchart TD
    Storage["App Storage"] --> |"Load configuration"| VersionCheck["Check version"]
    
    VersionCheck --> |"Version 0"| UpgradeV0["Upgrade from V0"]
    VersionCheck --> |"Version 1"| UpgradeV1["Upgrade from V1"]
    VersionCheck --> |"Version 2"| UpgradeV2["Upgrade from V2"]
    VersionCheck --> |"Version 3 (current)"| CurrentConfig["Use current format"]
    
    UpgradeV0 --> CurrentConfig
    UpgradeV1 --> CurrentConfig
    UpgradeV2 --> CurrentConfig
    
    CurrentConfig --> AppConfig["AppConfig"]
```

Sources: [objdiff-gui/src/app_config.rs:16-57](). [objdiff-gui/src/app_config.rs:57-399]().

## Configuration UI Components

The GUI provides several interfaces for managing configuration:

### Project Configuration Window

The project configuration window allows users to set:
- Project directory
- Build program and arguments
- Target and base object directories
- File watch patterns for automatic rebuilds

Sources: [objdiff-gui/src/views/config.rs:544-846](). [objdiff-gui/src/views/config.rs:161-339]().

### Architecture Configuration Window

The architecture configuration window provides access to architecture-specific diffing options:

```mermaid
flowchart TD
    ArchConfig["Architecture Configuration"]
    
    ArchConfig --> MIPS["MIPS Settings"]
    ArchConfig --> ARM["ARM Settings"]
    ArchConfig --> X86["x86 Settings"]
    ArchConfig --> PPC["PowerPC Settings"]
    
    MIPS --> MipsABI["ABI (o32, n32, n64)"]
    MIPS --> MipsCategories["Instruction Categories"]
    
    ARM --> ArmVersion["Architecture Version"]
    ARM --> ArmSyntax["Unified Syntax"]
    ARM --> ArmRegisters["Register Usage"]
    
    X86 --> X86Formatter["Formatter Options"]
```

Sources: [objdiff-gui/src/views/config.rs:848-958](). [objdiff-gui/src/views/config.rs:859-947]().

### Object Selection and Filtering

The object selection interface in the side panel provides:
- Hierarchical file tree of project objects
- Search/filtering capabilities
- Visual indicators for object completion status
- Context menus for object actions

Sources: [objdiff-gui/src/views/config.rs:161-339](). [objdiff-gui/src/views/config.rs:340-451]().

## File Watching System

The configuration system integrates with a file watching mechanism to automatically detect changes and trigger rebuilds:

```mermaid
flowchart TD
    WatchPatterns["Watch Patterns\n(*.c, *.h, *.s, etc.)"] --> GlobSet["GlobSet\nbuild_globset()"]
    
    GlobSet --> Watcher["File Watcher\ncreate_watcher()"]
    
    ProjectDir["Project Directory"] --> Watcher
    
    Watcher --> |"File changed"| ModifiedFlag["Modified Flag\n(AtomicBool)"]
    
    ModifiedFlag --> |"Check in update loop"| RebuildTrigger["rebuild_on_changes check"]
    
    RebuildTrigger --> |"true"| QueueBuild["Queue build\nstart_build()"]
```

Sources: [objdiff-gui/src/app.rs:529-570](). [objdiff-core/src/config/mod.rs:286-292]().

## Symbol Mapping Management

The configuration system allows mapping symbols between base and target objects when names differ:

```mermaid
flowchart TD
    ObjectConfig["ObjectConfig"] --> SymbolMappings["symbol_mappings\nBTreeMap<String, String>"]
    
    UI["User Interface"] --> |"set_selecting_left()"| SelectingLeft["selecting_left\nOption<String>"]
    UI --> |"set_selecting_right()"| SelectingRight["selecting_right\nOption<String>"]
    
    SelectingLeft --> |"Select matching symbol"| SetMapping["set_symbol_mapping()"]
    SelectingRight --> |"Select matching symbol"| SetMapping
    
    SetMapping --> SymbolMappings
    SetMapping --> |"queue_reload = true"| Reload["Reload diff"]
    
    SaveConfig["save_config()"] --> |"Update project configuration"| ProjectFile["Project config file"]
```

Sources: [objdiff-gui/src/app.rs:321-370](). [objdiff-gui/src/app.rs:376-405]().

## Integration with Other Subsystems

The configuration system integrates with several other components of objdiff:

1. **Build System**: Settings for build programs, arguments, and targets
2. **Diff Engine**: Architecture-specific options and symbol mappings
3. **UI Components**: Project settings, object selection, and configuration windows
4. **File Watcher**: Patterns for monitoring file changes

This integration allows for a cohesive user experience where configuration changes affect the behavior of the entire application.

## Configuration Default Values

The system includes sensible defaults for various configuration options:

| Setting | Default Value |
|---------|---------------|
| `build_base` | `true` |
| `build_target` | `false` |
| `rebuild_on_changes` | `true` |
| `auto_update_check` | `false` |
| `watch_patterns` | `["*.c", "*.h", "*.s", "*.inc", ...]` |

Sources: [objdiff-core/src/config/mod.rs:193-196](). [objdiff-gui/src/app.rs:227-245]().

## Configuration Persistence

The system persists configuration in two ways:

1. **Application Settings**: Saved to the application's storage during shutdown
2. **Project Settings**: Saved to the project configuration file when modified

This dual approach allows for both user-specific preferences and project-specific settings that can be shared among team members.

Sources: [objdiff-gui/src/app.rs:801-806](). [objdiff-core/src/config/mod.rs:239-264]().

---

# Page: Report Generation

# Report Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objdiff-cli/src/cmd/diff.rs](objdiff-cli/src/cmd/diff.rs)
- [objdiff-cli/src/cmd/report.rs](objdiff-cli/src/cmd/report.rs)
- [objdiff-core/build.rs](objdiff-core/build.rs)
- [objdiff-core/protos/changes.proto](objdiff-core/protos/changes.proto)
- [objdiff-core/protos/proto_descriptor.bin](objdiff-core/protos/proto_descriptor.bin)
- [objdiff-core/protos/report.proto](objdiff-core/protos/report.proto)
- [objdiff-core/src/bindings/mod.rs](objdiff-core/src/bindings/mod.rs)
- [objdiff-core/src/bindings/report.rs](objdiff-core/src/bindings/report.rs)
- [objdiff-core/src/diff/display.rs](objdiff-core/src/diff/display.rs)
- [objdiff-core/src/lib.rs](objdiff-core/src/lib.rs)

</details>



This document details the Report Generation system in objdiff, which creates standardized reports about object file differences. The system allows users to track progress in decompilation projects and analyze changes over time. For information about configuration settings, see [Configuration System](#2.3).

## Report Data Structure

Reports in objdiff follow a hierarchical structure defined through Protocol Buffers. The structure is designed to effectively organize metrics at multiple levels from overall project statistics down to individual functions.

```mermaid
classDiagram
    class Report {
        Measures measures
        ReportUnit[] units
        uint32 version
        ReportCategory[] categories
    }
    
    class Measures {
        float fuzzy_match_percent
        uint64 total_code
        uint64 matched_code
        float matched_code_percent
        uint64 total_data
        float matched_functions_percent
        uint32 total_units
        uint32 complete_units
    }
    
    class ReportUnit {
        string name
        Measures measures
        ReportItem[] sections
        ReportItem[] functions
        ReportUnitMetadata metadata
    }
    
    class ReportItem {
        string name
        uint64 size
        float fuzzy_match_percent
        ReportItemMetadata metadata
        uint64 address
    }
    
    Report "1" --> "1" Measures : contains
    Report "1" --> "*" ReportUnit : units
    Report "1" --> "*" ReportCategory : categories
    ReportUnit "1" --> "1" Measures : contains
    ReportUnit "1" --> "*" ReportItem : sections
    ReportUnit "1" --> "*" ReportItem : functions
    ReportCategory "1" --> "1" Measures : contains
```

Sources: [objdiff-core/protos/report.proto:5-112](), [objdiff-core/src/bindings/report.rs:18-241]()

The key components of the report structure are:

- **Report**: The top-level container for all project metrics and units
- **Measures**: Stores numerical metrics including match percentages, code/data sizes, and function counts
- **ReportUnit**: Represents a single unit (typically a translation unit) with its own metrics and lists of sections and functions
- **ReportItem**: Represents either a section or function, with its name, size, and match percentage
- **ReportCategory**: Groups related units (e.g., by module) and provides aggregate measures

## Report Generation Process

The report generation process analyzes object files to create a comprehensive progress report:

```mermaid
flowchart TD
    A["load_project"] --> B["identify_objects"]
    B --> C["process_objects"]
    
    subgraph "process_objects"
        D["report_object"] --> E["read_object_files"]
        E --> F["diff_objs"]
        F --> G["collect_metrics"]
        G --> H["process_sections"]
        H --> I["process_functions"]
        I --> J["build_ReportUnit"]
    end
    
    C --> K["aggregate_metrics"]
    K --> L["calculate_progress_categories"]
    L --> M["write_output"]
```

Sources: [objdiff-cli/src/cmd/report.rs:85-156](), [objdiff-cli/src/cmd/report.rs:159-311]()

The report generation workflow:

1. **Load project configuration** from the specified directory
2. **Identify object files** to analyze based on project units
3. **Process each object file** either in parallel or sequentially:
   - Read the target and base object files
   - Perform diffing using the `diff_objs` function
   - Extract metrics for sections and functions
   - Calculate match percentages and sizes
4. **Aggregate metrics** across all units
5. **Calculate progress categories** based on unit metadata
6. **Output the report** in the requested format (JSON or Protocol Buffers)

### Key Metrics Calculation

The system calculates several key metrics:

| Metric | Description |
|--------|-------------|
| `fuzzy_match_percent` | Overall match percentage weighted by code size |
| `matched_code_percent` | Percentage of code bytes that exactly match |
| `matched_data_percent` | Percentage of data bytes that exactly match |
| `matched_functions_percent` | Percentage of functions that exactly match |
| `complete_code_percent` | Percentage of code marked as completed or linked |
| `complete_data_percent` | Percentage of data marked as completed or linked |

Sources: [objdiff-core/src/bindings/report.rs:243-281]()

## Report Versioning

The Report Generation system includes version management to handle evolving report formats:

```mermaid
flowchart TD
    A["parse_report"] --> B{Version?}
    B -->|V0| C["migrate_v0"]
    B -->|V1| D["migrate_v1"]
    B -->|V2| E["Current version"]
    C --> D
    D --> E
```

Sources: [objdiff-core/src/bindings/report.rs:62-114]()

- **Current version**: 2
- **Version migrations**:
  - V0 to V1: Adds completion metrics and progress categories
  - V1 to V2: Adds unit counting support

## Report Commands

The objdiff CLI provides two main commands for working with reports:

### Generate Command

```
objdiff report generate -p <project_dir> -o <output_file> [-f <format>] [-d]
```

Options:
- `-p`: Project directory
- `-o`: Output file
- `-f`: Output format (json, json-pretty, proto)
- `-d`: Deduplicate global and weak symbols (single-threaded mode)

Sources: [objdiff-cli/src/cmd/report.rs:40-58](), [objdiff-cli/src/cmd/report.rs:85-157]()

### Changes Command

```
objdiff report changes <previous_report> <current_report> -o <output_file> [-f <format>]
```

Options:
- `previous_report`: Path to the earlier report file
- `current_report`: Path to the newer report file
- `-o`: Output file for changes report
- `-f`: Output format (json, json-pretty, proto)

Sources: [objdiff-cli/src/cmd/report.rs:60-76](), [objdiff-cli/src/cmd/report.rs:313-362]()

## Changes Detection System

The Changes Detection system compares two reports to identify what has changed between them:

```mermaid
flowchart TD
    A["read_previous_report"] --> C["create_Changes"]
    B["read_current_report"] --> C
    
    C --> D["process_units"]
    D --> E["find_matching_unit"]
    E --> F{"Found?"}
    F -->|"Yes"| G["process_items"]
    F -->|"No"| H["mark_as_removed"]
    
    G --> I["compare_sections"]
    G --> J["compare_functions"]
    G --> K["compare_measures"]
    
    I --> L["create_ChangeUnit"]
    J --> L
    K --> L
    H --> L
    
    L --> M["write_output"]
```

Sources: [objdiff-cli/src/cmd/report.rs:313-362](), [objdiff-cli/src/cmd/report.rs:364-428]()

The changes detection process:

1. **Read both reports** from the specified paths
2. **Create a Changes object** to store the comparison results
3. **For each unit in the previous report**:
   - Find the matching unit in the current report (if any)
   - Compare sections, functions, and metrics
   - Record any differences in a `ChangeUnit` object
4. **For each unit in the current report not in the previous report**:
   - Create a `ChangeUnit` object marked as new
5. **Output the changes report** in the requested format

### Changes Data Structure

```mermaid
classDiagram
    class Changes {
        Measures from
        Measures to
        ChangeUnit[] units
    }
    
    class ChangeUnit {
        string name
        Measures from
        Measures to
        ChangeItem[] sections
        ChangeItem[] functions
        ReportUnitMetadata metadata
    }
    
    class ChangeItem {
        string name
        ChangeItemInfo from
        ChangeItemInfo to
        ReportItemMetadata metadata
    }
    
    class ChangeItemInfo {
        float fuzzy_match_percent
        uint64 size
    }
    
    Changes "1" --> "*" ChangeUnit : contains
    ChangeUnit "1" --> "*" ChangeItem : sections
    ChangeUnit "1" --> "*" ChangeItem : functions
    ChangeItem "1" --> "0..1" ChangeItemInfo : from
    ChangeItem "1" --> "0..1" ChangeItemInfo : to
```

Sources: [objdiff-core/protos/changes.proto:6-59]()

## Example Use Cases

The Report Generation system supports several key use cases for decompilation projects:

1. **Progress Tracking**: Generate reports regularly to monitor overall project progress
2. **Change Analysis**: Compare reports from different times to see what's changed
3. **Module Progress**: Track progress within specific modules or categories
4. **Completion Verification**: Identify which units are fully completed or linked

---

# Page: Architecture Support

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objdiff-core/Cargo.toml](objdiff-core/Cargo.toml)
- [objdiff-core/src/arch/arm.rs](objdiff-core/src/arch/arm.rs)
- [objdiff-core/src/arch/mod.rs](objdiff-core/src/arch/mod.rs)

</details>



This page documents the architecture support system in objdiff-core, which enables the tool to handle multiple CPU architectures when diffing object files. This component is responsible for architecture-specific operations such as instruction decoding, disassembly, relocation handling, and symbol demangling. For information about how specific architectures are implemented, see the corresponding pages for [MIPS Architecture](#3.1), [x86 Architecture](#3.2), and other supported architectures.

## Overview

The architecture support system is designed with a trait-based interface that abstracts the common operations needed across all CPU architectures. Each supported architecture implements this interface, integrating with specialized disassemblers and providing architecture-specific functionality.

```mermaid
classDiagram
    class Arch {
        <<trait>>
        +scan_instructions_internal()
        +display_instruction()
        +implcit_addend()
        +demangle()
        +reloc_name()
        +data_reloc_size()
        +symbol_address()
        +extra_symbol_flags()
        +post_init()
        +guess_data_type()
    }
    
    class ArchMips {
        -endianness
        -abi
    }
    
    class ArchX86 {
        -arch: X86/X86_64
        -endianness
    }
    
    class ArchArm {
        -disasm_modes
        -detected_version
        -endianness
    }
    
    class ArchPpc {
        -endianness
        -exception_info
    }
    
    class ArchSuperH {
        -endianness
    }
    
    class ArchArm64 {
        -endianness
    }
    
    Arch <|-- ArchMips
    Arch <|-- ArchX86 
    Arch <|-- ArchArm
    Arch <|-- ArchPpc
    Arch <|-- ArchSuperH
    Arch <|-- ArchArm64
```

Sources: [objdiff-core/src/arch/mod.rs:296-386]()

## Architecture Interface

The `Arch` trait defines the common interface that all architecture implementations must provide:

| Method | Description |
|--------|-------------|
| `scan_instructions_internal` | Parses binary code into instruction references |
| `display_instruction` | Formats an instruction for display |
| `implcit_addend` | Extracts implicit addends from relocations |
| `demangle` | Decodes mangled symbol names |
| `reloc_name` | Returns human-readable relocation type names |
| `data_reloc_size` | Returns the size of a data relocation |
| `symbol_address` | Adjusts symbol addresses as needed |
| `extra_symbol_flags` | Provides architecture-specific symbol flags |
| `post_init` | Performs initialization after sections are loaded |
| `guess_data_type` | Attempts to determine data types for data references |

Sources: [objdiff-core/src/arch/mod.rs:297-385]()

## Architecture Selection

When loading an object file, objdiff detects the architecture from the file's metadata and instantiates the appropriate implementation:

```mermaid
flowchart TD
    Start["Load Object File"] --> DetectArch["Detect Architecture\nnew_arch()"]
    DetectArch --> Decision{Architecture?}
    Decision -->|"MIPS"| InitMips["Initialize ArchMips"]
    Decision -->|"ARM"| InitArm["Initialize ArchArm"]
    Decision -->|"x86/x86_64"| InitX86["Initialize ArchX86"]
    Decision -->|"PowerPC"| InitPPC["Initialize ArchPpc"]
    Decision -->|"SuperH"| InitSH["Initialize ArchSuperH"]
    Decision -->|"ARM64"| InitARM64["Initialize ArchArm64"]
    Decision -->|"Unsupported"| Error["Error: Unsupported architecture"]
    
    InitMips --> Complete["Return Arch implementation"]
    InitArm --> Complete
    InitX86 --> Complete
    InitPPC --> Complete
    InitSH --> Complete
    InitARM64 --> Complete
```

Sources: [objdiff-core/src/arch/mod.rs:388-407]()

## Disassembler Integration

Each architecture implementation integrates with specialized third-party disassemblers to handle the complexities of instruction decoding:

```mermaid
graph TD
    subgraph "Architecture Implementations"
        ArchMips["ArchMips"]
        ArchX86["ArchX86"]
        ArchArm["ArchArm"]
        ArchPpc["ArchPpc"]
        ArchSuperH["ArchSuperH"]
        ArchArm64["ArchArm64"]
    end
    
    subgraph "External Disassemblers"
        Rabbitizer["rabbitizer\n(MIPS)"]
        IcedX86["iced-x86\n(x86/x86_64)"]
        Unarm["unarm\n(ARM)"]
        PPC750cl["ppc750cl\n(PowerPC)"]
        YaxpeaxArm["yaxpeax-arm\n(ARM64)"]
        InternalSH["Internal Implementation\n(SuperH)"]
    end
    
    ArchMips --> Rabbitizer
    ArchX86 --> IcedX86
    ArchArm --> Unarm
    ArchPpc --> PPC750cl
    ArchArm64 --> YaxpeaxArm
    ArchSuperH --> InternalSH
```

Sources: [objdiff-core/Cargo.toml:84-117]()

## Supported Architectures

The architecture support is implemented as optional features in the codebase, allowing users to include only the architectures they need:

| Architecture | Feature Flag | Disassembler | Demangler |
|--------------|--------------|--------------|-----------|
| MIPS | `mips` | rabbitizer | cpp_demangle, cwdemangle |
| PowerPC | `ppc` | ppc750cl | cwdemangle |
| x86/x86_64 | `x86` | iced-x86 | cpp_demangle, msvc-demangler |
| ARM | `arm` | unarm | cpp_demangle |
| ARM64 | `arm64` | yaxpeax-arm | cpp_demangle |
| SuperH | `superh` | (internal) | - |

Sources: [objdiff-core/Cargo.toml:84-117](), [objdiff-core/src/arch/mod.rs:20-31]()

## Instruction Processing Workflow

The architecture system uses a two-phase approach to process instructions - first a lightweight scan to identify basic instruction properties, then a more detailed parsing only when needed:

```mermaid
sequenceDiagram
    participant User as "Diff Process"
    participant Core as "objdiff-core"
    participant Arch as "Architecture Implementation"
    participant Disasm as "Disassembler"
    
    User->>Core: scan_instructions()
    Core->>Arch: scan_instructions_internal()
    Arch->>Disasm: Decode instructions
    Disasm-->>Arch: Instruction opcodes, sizes, branch targets
    Arch-->>Core: InstructionRef objects
    Core-->>User: Instruction references
    
    Note over User,Disasm: Later, when detailed comparison is needed:
    
    User->>Core: process_instruction()
    Core->>Arch: display_instruction()
    Arch->>Disasm: Parse instruction details
    Disasm-->>Arch: Detailed instruction information
    Arch-->>Core: Formatted instruction parts
    Core-->>User: ParsedInstruction with mnemonic and args
```

Sources: [objdiff-core/src/arch/mod.rs:185-255](), [objdiff-core/src/arch/mod.rs:258-295]()

## Example: ARM Architecture Implementation

To illustrate how architecture support works in practice, here's a closer look at the ARM implementation:

```mermaid
classDiagram
    class ArchArm {
        -disasm_modes: BTreeMap<usize, Vec<DisasmMode>>
        -detected_version: Option<unarm::ArmVersion>
        -endianness: object::Endianness
        +new(file: &object::File) -> Result<Self>
        +elf_detect_arm_version() -> Result<Option<unarm::ArmVersion>>
        +get_mapping_symbols() -> BTreeMap<usize, Vec<DisasmMode>>
        +parse_flags() -> unarm::ParseFlags
        +display_options() -> unarm::DisplayOptions
        +parse_ins_ref() -> (unarm::Ins, unarm::ParsedIns)
    }
    
    class DisasmMode {
        +address: u32
        +mapping: unarm::ParseMode
        +from_object_symbol()
        +from_symbol()
    }
    
    ArchArm --> DisasmMode : uses
    
    class ParseMode {
        <<enumeration>>
        Arm
        Thumb
        Data
    }
    
    DisasmMode --> ParseMode : contains
```

The ARM implementation handles:

1. Detecting ARM version from ELF attributes
2. Processing mapping symbols (`$a` for ARM code, `$t` for Thumb code, `$d` for data)
3. Configuring the disassembler based on user preferences
4. Parsing both ARM and Thumb instructions
5. Handling special cases like combined Thumb BL instructions

Sources: [objdiff-core/src/arch/arm.rs:22-182](), [objdiff-core/src/arch/arm.rs:185-457]()

## Data Type Support

The architecture system includes a `DataType` enum that helps interpret and display data referenced by instructions:

```mermaid
classDiagram
    class DataType {
        <<enumeration>>
        Int8
        Int16
        Int32
        Int64
        Float
        Double
        Bytes
        String
        +display_labels()
        +display_literals()
        +required_len()
    }
    
    class Arch {
        <<trait>>
        +guess_data_type()
    }
    
    Arch --> DataType : uses
```

This system allows objdiff to provide more meaningful displays of data values, showing them in appropriate formats based on how they're accessed by code.

Sources: [objdiff-core/src/arch/mod.rs:34-183]()

## Usage in the Diffing Process

The architecture support system is central to the diffing process, powering the following capabilities:

1. Disassembling and displaying executable code in architecture-specific syntax
2. Detecting branch destinations for better visualization of control flow
3. Understanding architecture-specific relocation types
4. Providing proper symbol demangling for ABI-specific name mangling schemes
5. Determining data types for data references based on instruction usage patterns

These capabilities enable objdiff to provide meaningful comparisons of object files across a wide range of architectures, making it a versatile tool for cross-platform decompilation projects.

Sources: [objdiff-core/src/arch/mod.rs:185-254]()

---

# Page: MIPS Architecture

# MIPS Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objdiff-core/src/arch/mips.rs](objdiff-core/src/arch/mips.rs)
- [objdiff-core/src/arch/x86.rs](objdiff-core/src/arch/x86.rs)
- [objdiff-core/tests/arch_mips.rs](objdiff-core/tests/arch_mips.rs)
- [objdiff-core/tests/data/mips/code_be.o](objdiff-core/tests/data/mips/code_be.o)
- [objdiff-core/tests/data/mips/code_le.o](objdiff-core/tests/data/mips/code_le.o)
- [objdiff-core/tests/snapshots/arch_mips__read_mips.snap](objdiff-core/tests/snapshots/arch_mips__read_mips.snap)

</details>



## Purpose and Scope

This document details the MIPS architecture support in objdiff, focusing on how the system parses MIPS object files, disassembles instructions, and handles MIPS-specific relocations. The implementation supports various MIPS ABI formats and ISA extensions, making it suitable for analyzing object files from a wide range of MIPS platforms, including Nintendo 64, PlayStation 1, PlayStation 2, PSP, and others. For information about other supported architectures, see [Architecture Support](#3).

## MIPS Architecture Implementation

The MIPS architecture support in objdiff is implemented through the `ArchMips` struct, which implements the common `Arch` trait used across all architecture modules.

```mermaid
classDiagram
    class Arch {
        <<trait>>
        +scan_instructions_internal()
        +display_instruction()
        +implcit_addend()
        +demangle()
        +reloc_name()
        +data_reloc_size()
        +extra_symbol_flags()
    }
    
    class ArchMips {
        -endianness: object::Endianness
        -abi: rabbitizer::abi::Abi
        -isa_extension: Option<IsaExtension>
        -ri_gp_value: i32
        -paired_relocations: Vec<BTreeMap<u64, i64>>
        -ignored_symbols: BTreeSet<usize>
        +new()
        +instruction_flags()
        +instruction_display_flags()
        +parse_ins_ref()
    }
    
    Arch <|-- ArchMips
    
    class rabbitizer {
        +Instruction
        +InstructionFlags
        +InstructionDisplayFlags
        +IsaExtension
        +Abi
    }
    
    ArchMips --> rabbitizer : "uses for disassembly"
```

Sources: [objdiff-core/src/arch/mips.rs:25-33](), [objdiff-core/src/arch/mips.rs:190-323]()

### Key Components

The `ArchMips` struct contains several key components that enable its functionality:

- **endianness**: Stores whether the MIPS object file uses big-endian or little-endian format
- **abi**: Stores the detected ABI format (O32, N32, N64)
- **isa_extension**: Optional ISA extension for specialized MIPS variants (e.g., PlayStation 2's R5900)
- **ri_gp_value**: Value from the `.reginfo` section used for calculating GPREL16 relocations
- **paired_relocations**: Mapping of addresses to addends for paired HI16/LO16 relocations
- **ignored_symbols**: Set of symbols to ignore in diffing (e.g., those marked with `.NON_MATCHING`)

Sources: [objdiff-core/src/arch/mips.rs:25-33]()

## MIPS ABI and ISA Extension Detection

When parsing a MIPS object file, objdiff automatically detects the ABI format and ISA extension by examining the ELF file header flags.

```mermaid
flowchart TD
    Start["Parse MIPS Object"] --> ReadElfFlags["Read ELF e_flags"]
    ReadElfFlags --> ABIDetection["Detect ABI"]
    ReadElfFlags --> ISADetection["Detect ISA Extension"]
    
    ABIDetection --> CheckMask["Check EF_MIPS_ABI bits"]
    CheckMask --> |"EF_MIPS_ABI_O32/O64"| O32["Set ABI to O32"]
    CheckMask --> |"EF_MIPS_ABI_EABI32/EABI64"| N32["Set ABI to N32"]
    CheckMask --> |"EF_MIPS_ABI2 set"| N32_2["Set ABI to N32"]
    CheckMask --> |"Default"| DefaultO32["Set ABI to O32"]
    
    ISADetection --> |"EF_MIPS_MACH_ALLEGREX"| Allegrex["Set ISA to R4000ALLEGREX (PSP)"]
    ISADetection --> |"EF_MIPS_MACH_5900"| R5900["Set ISA to R5900EE (PS2)"]
    ISADetection --> |"Default"| NoExtension["No specific extension (standard MIPS)"]
```

Sources: [objdiff-core/src/arch/mips.rs:44-68]()

### Supported MIPS ABIs

| ABI Type | Description | Typical Platform |
|----------|-------------|-----------------|
| O32      | Original 32-bit ABI | Most MIPS systems, N64 |
| N32      | New 32-bit ABI (uses 64-bit registers) | SGI systems, some embedded |
| N64      | 64-bit ABI | MIPS 64-bit systems |

### Supported ISA Extensions

| ISA Extension | Description | Platform |
|--------------|-------------|----------|
| MIPS_III     | Standard MIPS III ISA | Most MIPS platforms |
| R4000ALLEGREX | Sony's PSP processor | PlayStation Portable |
| R5900EE      | Sony's Emotion Engine | PlayStation 2 |
| RSP          | Reality Signal Processor | Nintendo 64 |
| R3000GTE     | MIPS R3000 with GTE | PlayStation 1 |

Sources: [objdiff-core/src/arch/mips.rs:146-158]()

## MIPS Relocation Handling

MIPS relocations have specific complexities, especially with paired HI16/LO16 relocations that split 32-bit values across two 16-bit fields.

```mermaid
flowchart TD
    Start["Process MIPS Relocations"] --> ParseReginfo["Parse .reginfo section for GP value"]
    ParseReginfo --> ScanRelocations["Scan all relocations"]
    ScanRelocations --> ProcessHI16["Process R_MIPS_HI16"]
    ScanRelocations --> ProcessLO16["Process R_MIPS_LO16"]
    
    ProcessHI16 --> ExtractHI16["Extract addend from instruction"]
    ProcessHI16 --> StoreHI16["Store address and addend of HI16"]
    
    ProcessLO16 --> ExtractLO16["Extract addend from instruction"]
    ProcessLO16 --> FindPairedHI16["Find paired HI16 relocation"]
    
    FindPairedHI16 --> |"Found"| CombineAddends["Combine HI16 and LO16 addends"]
    FindPairedHI16 --> |"Not Found"| UsePreviousHI16["Use last seen HI16 addend"]
    
    CombineAddends --> StoreFullAddend["Store full 32-bit addend for both relocations"]
    UsePreviousHI16 --> StoreFullAddend
    
    StoreFullAddend --> UseInDisassembly["Use during instruction disassembly"]
```

Sources: [objdiff-core/src/arch/mips.rs:72-123](), [objdiff-core/src/arch/mips.rs:238-275]()

### Key MIPS Relocation Types

| Relocation Type | Description | Handling in objdiff |
|-----------------|-------------|---------------------|
| R_MIPS_HI16     | High 16 bits of 32-bit value | Paired with LO16, displayed as %hi(...) |
| R_MIPS_LO16     | Low 16 bits of 32-bit value | Paired with HI16, displayed as %lo(...) |
| R_MIPS_GPREL16  | GP-relative 16-bit reference | Uses ri_gp_value from .reginfo |
| R_MIPS_26       | 26-bit jump target | Shifted left by 2 bits |
| R_MIPS_32       | Full 32-bit address | Direct value |
| R_MIPS_GOT16    | Global Offset Table 16-bit entry | Displayed as %got(...) |
| R_MIPS_CALL16   | Procedure Linkage Table entry | Displayed as %call16(...) |

Sources: [objdiff-core/src/arch/mips.rs:284-302](), [objdiff-core/src/arch/mips.rs:399-441]()

### Relocation Display Format

When displaying instructions with relocations, objdiff formats them using standard MIPS assembler macros:

```
%hi(symbol)   # For R_MIPS_HI16
%lo(symbol)   # For R_MIPS_LO16
%got(symbol)  # For R_MIPS_GOT16
%call16(symbol) # For R_MIPS_CALL16
%gp_rel(symbol) # For R_MIPS_GPREL16
```

Sources: [objdiff-core/src/arch/mips.rs:399-441]()

## MIPS Instruction Processing

objdiff uses the rabbitizer library to disassemble MIPS instructions. The processing flow is:

```mermaid
flowchart TD
    Start["Process MIPS Instructions"] --> ScanInstructions["scan_instructions_internal()"]
    ScanInstructions --> ChunksOf4["Process code in 4-byte chunks"]
    ChunksOf4 --> CreateInst["Create rabbitizer::Instruction"]
    CreateInst --> GetOpcode["Get instruction opcode"]
    CreateInst --> GetBranchDest["Get branch destination (if applicable)"]
    GetOpcode --> CreateInsRef["Create InstructionRef"]
    GetBranchDest --> CreateInsRef
    CreateInsRef --> Return["Return instruction references"]
    
    SubgraphDisplay["Display Instruction Flow"]
    DisplayInst["display_instruction()"] --> ParseInsRef["parse_ins_ref()"]
    ParseInsRef --> GetValuedOperands["Get instruction operands"]
    GetValuedOperands --> ProcessOperands["Process each operand"]
    ProcessOperands --> CheckRelocation["Check for relocation at operand"]
    CheckRelocation --> |"Relocation found"| FormatReloc["Format with relocation"]
    CheckRelocation --> |"No relocation"| FormatNormal["Format normal operand"]
    FormatReloc --> OutputParts["Output instruction parts"]
    FormatNormal --> OutputParts
```

Sources: [objdiff-core/src/arch/mips.rs:190-212](), [objdiff-core/src/arch/mips.rs:213-226](), [objdiff-core/src/arch/mips.rs:325-397]()

## Configuration Options

objdiff provides several configuration options specific to MIPS architecture:

| Option | Description | Values | Default |
|--------|-------------|--------|---------|
| mips_instr_category | Instruction category | Auto, Cpu, Rsp, R3000gte, R4000allegrex, R5900 | Auto |
| mips_abi | ABI format | Auto, O32, N32, N64 | Auto |
| mips_register_prefix | Use $ prefix for register names | true/false | true |

The configuration options affect how instructions are disassembled:

```mermaid
flowchart TD
    Config["DiffObjConfig"] --> MipsFlags["MIPS-specific flags"]
    MipsFlags --> InstrCategory["mips_instr_category"]
    MipsFlags --> AbiSetting["mips_abi"]
    MipsFlags --> RegPrefix["mips_register_prefix"]
    
    InstrCategory --> |"Affects"| IsaSelection["ISA Extension selection"]
    AbiSetting --> |"Affects"| AbiMode["Register naming conventions"]
    RegPrefix --> |"Affects"| RegisterFormat["Register formatting ($ or not)"]
    
    IsaSelection --> InstructionFlags["rabbitizer::InstructionFlags"]
    AbiMode --> InstructionFlags
    RegisterFormat --> DisplayFlags["rabbitizer::InstructionDisplayFlags"]
    
    InstructionFlags --> Disassembly["Instruction Disassembly"]
    DisplayFlags --> Disassembly
```

Sources: [objdiff-core/src/arch/mips.rs:146-174]()

## Special Handling

### NON_MATCHING Symbols

objdiff provides special handling for symbols that end with `.NON_MATCHING`, which are ignored during the diffing process along with their corresponding base symbols. This feature is useful for decompilation projects to mark functions that don't match the original binary.

```
// Example of a NON_MATCHING symbol pair
func_A           // Original function
func_A.NON_MATCHING // Non-matching implementation
```

Sources: [objdiff-core/src/arch/mips.rs:125-134](), [objdiff-core/src/arch/mips.rs:316-323]()

### Cross-Endian Support

objdiff can compare MIPS binaries across different endianness (big-endian vs little-endian). The system automatically handles the byte order conversion, allowing for comparison between binaries compiled for different MIPS platforms.

Sources: [objdiff-core/tests/arch_mips.rs:18-39]()

## Integration with objdiff

The MIPS architecture module is one part of objdiff's architecture support system. It's integrated into the core system and used whenever a MIPS object file is detected. The architecture implementation determines how instructions are disassembled, how relocations are processed, and how symbols are handled during the diffing process.

```mermaid
flowchart TD
    ObjectFile["Object File"] --> DetectArch["Detect Architecture"]
    DetectArch --> |"MIPS detected"| CreateArchMips["Create ArchMips instance"]
    CreateArchMips --> ReadHeaders["Read ELF headers"]
    ReadHeaders --> ProcessReginfo["Process .reginfo section"]
    ProcessReginfo --> PairRelocations["Process and pair relocations"]
    PairRelocations --> ScanSymbols["Scan for NON_MATCHING symbols"]
    ScanSymbols --> ReadyForDiff["Ready for diffing operations"]
    
    ReadyForDiff --> ScanInstructions["Scan instructions"]
    ReadyForDiff --> DisplayInstructions["Display instructions"]
    ReadyForDiff --> HandleRelocations["Handle relocations"]
    
    ScanInstructions --> DiffEngine["objdiff Diff Engine"]
    DisplayInstructions --> DiffEngine
    HandleRelocations --> DiffEngine
```

Sources: [objdiff-core/src/arch/mips.rs:44-144]()

---

# Page: x86 Architecture

# x86 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objdiff-core/src/arch/mips.rs](objdiff-core/src/arch/mips.rs)
- [objdiff-core/src/arch/x86.rs](objdiff-core/src/arch/x86.rs)
- [objdiff-core/tests/arch_x86.rs](objdiff-core/tests/arch_x86.rs)
- [objdiff-core/tests/data/x86/basenode.obj](objdiff-core/tests/data/x86/basenode.obj)
- [objdiff-core/tests/data/x86/local_labels.obj](objdiff-core/tests/data/x86/local_labels.obj)
- [objdiff-core/tests/snapshots/arch_x86__display_section_ordering.snap](objdiff-core/tests/snapshots/arch_x86__display_section_ordering.snap)
- [objdiff-core/tests/snapshots/arch_x86__read_x86_local_labels.snap](objdiff-core/tests/snapshots/arch_x86__read_x86_local_labels.snap)

</details>



This page documents the x86 architecture module in objdiff, which provides support for analyzing and diffing x86 (32-bit) and x86_64 (64-bit) object files. This module is responsible for disassembling instructions, handling relocations, and formatting assembly code for display.

## Architecture Overview

The x86 architecture support is implemented through the `ArchX86` struct which implements the common `Arch` trait. This allows objdiff to handle x86-specific features while maintaining a consistent interface across all supported architectures.

### Architecture Structure

```mermaid
classDiagram
    class Arch {
        <<trait>>
        +scan_instructions_internal()
        +display_instruction()
        +implcit_addend()
        +demangle()
        +reloc_name()
        +data_reloc_size()
    }
    
    class ArchX86 {
        -arch: "Architecture"
        -endianness: "object::Endianness"
        +new()
        -decoder()
        -formatter()
        -reloc_size()
    }
    
    class Architecture {
        <<enum>>
        "X86"
        "X86_64"
    }
    
    Arch <|-- ArchX86
    ArchX86 *-- Architecture
```

Sources: [objdiff-core/src/arch/x86.rs:17-21](), [objdiff-core/src/arch/x86.rs:24-27]()

Key components:
- `Architecture` enum: Distinguishes between 32-bit (X86) and 64-bit (X86_64) variants
- `ArchX86` struct: Stores architecture-specific state and implements the Arch trait
- `Arch` trait: Provides the common interface that all architecture implementations must follow

## Initialization and Detection

The architecture module automatically detects whether an object file uses x86 or x86_64 architecture:

```mermaid
flowchart TD
    A["ArchX86::new(object)"] --> B{"Detect architecture"}
    B -->|"I386"| C["Architecture::X86"]
    B -->|"X86_64"| D["Architecture::X86_64"]
    B -->|"Other"| E["Error: Unsupported architecture"]
    C --> F["Initialize ArchX86 with arch and endianness"]
    D --> F
```

Sources: [objdiff-core/src/arch/x86.rs:30-37]()

The detection happens by examining the architecture field in the object file header:

```rust
match object.architecture() {
    object::Architecture::I386 => Architecture::X86,
    object::Architecture::X86_64 => Architecture::X86_64,
    _ => bail!("Unsupported architecture for ArchX86"),
}
```

## Integration with iced-x86

The x86 architecture module integrates with the iced-x86 library for instruction decoding and formatting. This integration provides:

- Accurate disassembly of x86/x86_64 instructions
- Multiple instruction formatting styles
- Detailed instruction metadata (operands, immediates, etc.)

### Decoder Creation

```mermaid
flowchart LR
    A["ArchX86::decoder"] --> B{"Architecture type?"}
    B -->|"X86"| C["Create 32-bit decoder"]
    B -->|"X86_64"| D["Create 64-bit decoder"]
    C & D --> E["Initialize with code and address"]
```

Sources: [objdiff-core/src/arch/x86.rs:39-49]()

The decoder is created with the appropriate bit width (32 or 64) based on the detected architecture:

```rust
Decoder::with_ip(
    match self.arch {
        Architecture::X86 => 32,
        Architecture::X86_64 => 64,
    },
    code,
    address,
    DecoderOptions::NONE,
)
```

### Formatter Selection

The module supports four different assembly syntax styles:

```mermaid
flowchart TD
    A["ArchX86::formatter"] --> B{"Which formatter?"}
    B -->|"Intel"| C["IntelFormatter"]
    B -->|"Gas"| D["GasFormatter"]
    B -->|"Nasm"| E["NasmFormatter"]
    B -->|"Masm"| F["MasmFormatter"]
    C & D & E & F --> G["Configure spacing options"]
```

Sources: [objdiff-core/src/arch/x86.rs:51-60]()

| Formatter | Example Syntax | Description |
|-----------|---------------|-------------|
| Intel | `mov eax, [ebx+4]` | Intel's standard assembly syntax |
| Gas | `movl (%ebx,%eax,4), %ecx` | GNU Assembler syntax (AT&T style) |
| NASM | `mov eax, [ebx+4]` | Netwide Assembler syntax |
| MASM | `mov eax, [ebx+4]` | Microsoft Assembler syntax |

The formatter choice is configurable through the `x86_formatter` option in `DiffObjConfig`.

## Instruction Processing

The instruction processing flow for x86 objects involves:

```mermaid
flowchart TD
    A["scan_instructions_internal"] --> B["Create decoder"]
    B --> C["For each position in code"]
    C --> D{"Relocation at current position?"}
    D -->|"Yes"| E["Create DATA instruction"]
    D -->|"No"| F["Decode instruction"]
    F --> G["Extract branch destination and opcode"]
    E --> H["Add to instruction list"]
    G --> H
    H --> I{"More code?"}
    I -->|"Yes"| C
    I -->|"No"| J["Return instruction list"]
```

Sources: [objdiff-core/src/arch/x86.rs:87-141]()

For each instruction or data value, the module:
1. Checks if there's a relocation at the current position
2. If a relocation exists, treats it as inline data (e.g., a constant or address)
3. Otherwise, decodes it as a normal instruction
4. Extracts metadata such as the opcode and possible branch destination
5. Adds the instruction to the result list

## Display and Formatting

When displaying instructions, the module has specific handling for different cases:

```mermaid
flowchart TD
    A["display_instruction"] --> B{"Is DATA instruction?"}
    B -->|"Yes"| C["Format as .word/.dword directive"]
    B -->|"No"| D["Decode instruction"]
    D --> E["Create formatter based on config"]
    E --> F{"Has relocation?"}
    F -->|"Yes"| G["Replace value with placeholder"]
    F -->|"No"| H["Format as-is"]
    G --> I["Format with custom FormatterOutput"]
    H --> I
    I --> J["Replace placeholder with relocation symbol"]
    C --> K["Return formatted instruction"]
    J --> K
```

Sources: [objdiff-core/src/arch/x86.rs:143-218](), [objdiff-core/src/arch/x86.rs:290-440]()

The display process includes special handling for:
- DATA instructions (inline constants): Formatted as `.word` or `.dword` directives
- Instructions with relocations: The target values are replaced with relocation symbols
- Branch instructions: Targets are displayed as addresses

## Relocation Handling

The x86 architecture module supports various relocation types for both x86 and x86_64:

### Supported Relocation Types

| Architecture | Relocation Type | Size | Description |
|--------------|-----------------|------|-------------|
| x86 (32-bit) | IMAGE_REL_I386_DIR32 | 4 | 32-bit direct addressing |
| x86 (32-bit) | IMAGE_REL_I386_REL32 | 4 | 32-bit relative addressing |
| x86 (32-bit) | IMAGE_REL_I386_DIR16 | 2 | 16-bit direct addressing |
| x86 (32-bit) | IMAGE_REL_I386_REL16 | 2 | 16-bit relative addressing |
| x86_64 (64-bit) | IMAGE_REL_AMD64_ADDR64 | 8 | 64-bit direct addressing |
| x86_64 (64-bit) | IMAGE_REL_AMD64_ADDR32NB | 4 | 32-bit direct addressing (no base) |
| x86_64 (64-bit) | IMAGE_REL_AMD64_REL32 | 4 | 32-bit relative addressing |

Sources: [objdiff-core/src/arch/x86.rs:62-81](), [objdiff-core/src/arch/x86.rs:220-251](), [objdiff-core/src/arch/x86.rs:263-283]()

### Relocation Process

```mermaid
flowchart TD
    A["Find relocation in instruction"] --> B["Determine type (displacement or immediate)"]
    B --> C{"Where is the relocation?"}
    C -->|"Displacement"| D["Replace displacement with placeholder"]
    C -->|"Immediate"| E["Replace immediate with placeholder"]
    D & E --> F["Format with custom formatter"]
    F --> G["Replace placeholder with relocation symbol"]
```

Sources: [objdiff-core/src/arch/x86.rs:173-207]()

The module determines whether a relocation refers to an immediate value or a memory displacement, and replaces the corresponding part of the instruction with a relocation symbol.

## Symbol Demangling

The x86 architecture module supports demangling of both MSVC and Itanium C++ ABI symbols:

```mermaid
flowchart TD
    A["demangle(name)"] --> B{"Does name start with '?'?"}
    B -->|"Yes"| C["MSVC symbol"]
    B -->|"No"| D["C++ Itanium ABI symbol"]
    C --> E["Use msvc_demangler"]
    D --> F["Use cpp_demangle"]
    E & F --> G["Return demangled name if successful"]
```

Sources: [objdiff-core/src/arch/x86.rs:253-261]()

- MSVC symbols (starting with `?`) are demangled using the `msvc_demangler` crate
- Other C++ symbols are demangled using the `cpp_demangle` crate

## Custom Formatter Output

To handle the specialized formatting needs, the module uses a custom `InstructionFormatterOutput` implementation:

```mermaid
classDiagram
    class FormatterOutput {
        <<trait>>
        +write()
        +write_mnemonic()
        +write_number()
        +write_decorator()
        +write_register()
    }
    
    class InstructionFormatterOutput {
        -cb: "FnMut(InstructionPart) -> Result<()>"
        -reloc_replace: "Option<(OpKind, usize, u64)>"
        -error: "Option<anyhow::Error>"
        -skip_next: "bool"
        +push_signed()
    }
    
    FormatterOutput <|-- InstructionFormatterOutput
```

Sources: [objdiff-core/src/arch/x86.rs:290-440]()

This custom formatter:
1. Transforms iced-x86's output into objdiff's internal `InstructionPart` format
2. Handles relocations by replacing placeholder values with relocation symbols
3. Processes different parts of an instruction (mnemonic, operands, etc.) separately

## Example: Instruction Display

Here are examples of how instructions are displayed for both x86 and x86_64:

### x86 (32-bit) Example

```
mov dword ptr [ebp-152], 0       // Plain instruction
mov dword ptr [ebp-152], <reloc>  // With relocation
call <reloc>                     // Function call with relocation
```

### x86_64 (64-bit) Example

```
mov rax, [<reloc>]               // Memory access with relocation
call <reloc>                     // Function call with relocation
```

Sources: [objdiff-core/tests/arch_x86.rs:5-16](), [objdiff-core/tests/arch_x86.rs:30-42]()

## Integration with Diffing Engine

This architecture module is used by objdiff's core diffing engine to:
1. Parse x86/x86_64 object files
2. Disassemble code sections
3. Match and diff instructions between base and target objects
4. Display formatted instructions in different interfaces

For information about how the core diffing engine works, see [Core Architecture](#2).

---

# Page: PowerPC Architecture

# PowerPC Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objdiff-core/src/arch/ppc.rs](objdiff-core/src/arch/ppc.rs)
- [objdiff-gui/src/main.rs](objdiff-gui/src/main.rs)
- [objdiff-gui/src/views/debug.rs](objdiff-gui/src/views/debug.rs)
- [objdiff-gui/src/views/extab_diff.rs](objdiff-gui/src/views/extab_diff.rs)
- [objdiff-gui/src/views/graphics.rs](objdiff-gui/src/views/graphics.rs)

</details>



This page documents the implementation of PowerPC architecture support in objdiff. The PowerPC module enables objdiff to parse, analyze, and display PowerPC assembly instructions and related data structures. For information about other supported architectures, see [Architecture Support](#3) and its related pages.

## 1. Overview

The PowerPC architecture support in objdiff enables diffing of PowerPC assembly code commonly found in GameCube, Wii, and other PowerPC-based platforms. It provides specialized handling for PowerPC instructions, relocations, and exception tables, allowing for accurate comparisons and visualization of PowerPC binaries.

```mermaid
graph TD
    subgraph "objdiff-core"
        PPC["ArchPpc Implementation"]
        Arch["Arch Trait"]
        Disasm["ppc750cl Disassembler"]
        ExcTable["Exception Table Support"]

        Arch -->|"implements"| PPC
        PPC -->|"uses"| Disasm
        PPC -->|"includes"| ExcTable
    end
    
    subgraph "External Libraries"
        PPC750CL["ppc750cl"]
        CWEXTAB["cwextab"]
        CWDEMANGLE["cwdemangle"]
    end
    
    PPC -->|"integrates"| PPC750CL
    ExcTable -->|"uses"| CWEXTAB
    PPC -->|"uses for symbol names"| CWDEMANGLE
    
    subgraph "Features"
        InsParsing["Instruction Parsing"]
        InsDisplay["Instruction Display"]
        Relocations["Relocation Handling"]
        PoolRelocations["Pooled Relocations"]
        DataTypes["Data Type Inference"]
    end
    
    PPC -->|"provides"| InsParsing
    PPC -->|"provides"| InsDisplay
    PPC -->|"provides"| Relocations
    PPC -->|"provides"| PoolRelocations
    PPC -->|"provides"| DataTypes
```

Sources: [objdiff-core/src/arch/ppc.rs:46-320](). Diagram shows high-level structure of the PowerPC architecture implementation.

## 2. Implementation Details

### 2.1 ArchPpc Structure

The PowerPC architecture is implemented through the `ArchPpc` struct, which provides the core functionality for PowerPC support by implementing the `Arch` trait.

```mermaid
classDiagram
    class Arch {
        <<trait>>
        +scan_instructions_internal()
        +display_instruction()
        +implcit_addend()
        +demangle()
        +reloc_name()
        +data_reloc_size()
        +symbol_address()
        +extra_symbol_flags()
        +guess_data_type()
        +symbol_hover()
        +symbol_context()
        +instruction_hover()
        +instruction_context()
    }

    class ArchPpc {
        +extab: Option~BTreeMap~usize, ExceptionInfo~~
        +new()
        +parse_ins_ref()
        +find_reloc_arg()
        +extab_for_symbol()
    }

    class ExceptionInfo {
        +eti_symbol: ExtabSymbolRef
        +etb_symbol: ExtabSymbolRef
        +data: ExceptionTableData
        +dtors: Vec~ExtabSymbolRef~
    }

    class ExtabSymbolRef {
        +original_index: usize
        +name: String
        +demangled_name: Option~String~
    }

    Arch <|-- ArchPpc
    ArchPpc --> ExceptionInfo : contains
    ExceptionInfo --> ExtabSymbolRef : contains
```

Sources: [objdiff-core/src/arch/ppc.rs:46-55](), [objdiff-core/src/arch/ppc.rs:84-314](), [objdiff-core/src/arch/ppc.rs:372-385]()

The `ArchPpc` struct primarily contains:
- Optional exception information (`extab`) stored as a mapping from symbol indices to `ExceptionInfo`
- Methods for parsing PowerPC instructions and handling relocations
- Implementation of all required `Arch` trait methods

### 2.2 Instruction Parsing and Display

PowerPC instructions are parsed using the `ppc750cl` crate, which provides functionality for decoding raw PowerPC instructions. The `ArchPpc` implementation focuses on:

1. Scanning raw binary data to identify instructions
2. Parsing and simplifying instructions for display
3. Handling instruction-specific features like branch destinations and register usage

```mermaid
flowchart TD
    Start["scan_instructions_internal()"] --> CheckCode["Ensure code length is\nmultiple of 4"]
    CheckCode --> CreateInsIter["Create InsIter from code"]
    CreateInsIter --> LoopThroughInstructions["Process each instruction"]
    LoopThroughInstructions --> CreateInstructionRef["Create InstructionRef with:\n- address\n- size (4 bytes)\n- opcode\n- branch_dest"]
    CreateInstructionRef --> ReturnInstructions["Return instruction vector"]
    
    Display["display_instruction()"] --> ParseIns["Parse instruction using\nparse_ins_ref()"]
    ParseIns --> Simplify["Simplify instruction"]
    Simplify --> DisplayOpcode["Display opcode/mnemonic"]
    DisplayOpcode --> FindRelocArg["Find relocation argument position"]
    FindRelocArg --> DisplayArgs["Display instruction arguments"]
    DisplayArgs --> HandleReloc["Handle relocations if present"]
```

Sources: [objdiff-core/src/arch/ppc.rs:84-105](), [objdiff-core/src/arch/ppc.rs:107-158](), [objdiff-core/src/arch/ppc.rs:57-81]()

The instruction parsing process handles PowerPC-specific complexities:
- Instruction size is fixed at 4 bytes
- Opcodes are mapped to their symbolic representations
- Branch destinations are calculated from the current address plus the branch offset
- Simplified instructions have human-readable mnemonics with appropriate arguments
- Special handling for relocations embedded in instructions

### 2.3 Relocation Support

The system supports various PowerPC-specific ELF relocations, including:

| Relocation Type | Description | Display Format |
|-----------------|-------------|----------------|
| R_PPC_ADDR16_LO | Low 16 bits of address | symbol@l |
| R_PPC_ADDR16_HI | High 16 bits of address | symbol@h |
| R_PPC_ADDR16_HA | Adjusted high 16 bits | symbol@ha |
| R_PPC_EMB_SDA21 | Small data area | symbol@sda21 |
| R_PPC_REL24 | 24-bit PC-relative | symbol |
| R_PPC_REL14 | 14-bit PC-relative | symbol |
| R_PPC_ADDR32 | 32-bit absolute address | symbol |
| R_PPC_UADDR32 | Unsigned 32-bit address | symbol |
| R_PPC_NONE | Used for fake pool relocations | <symbol> |

Sources: [objdiff-core/src/arch/ppc.rs:186-201](), [objdiff-core/src/arch/ppc.rs:334-370]()

Relocations are processed both for displaying instructions correctly and for resolving addresses in the diffing process. The system zero-masks appropriate bits in instructions when relocations are present, ensuring that only the instruction's operation is compared during diffing, not the relocation-specific data.

### 2.4 Pooled Data References

A unique feature of the PowerPC implementation is the handling of pooled data references. In PowerPC code, literal values (like strings or constants) are often stored in a separate data pool and accessed via register-based addressing. The `generate_fake_pool_relocations_for_function` function analyzes the instruction flow to:

1. Identify where pool addresses are loaded into registers
2. Track which registers contain pool addresses 
3. Find instructions that access data via these registers
4. Generate synthetic relocations that point to the actual data

```mermaid
flowchart TD
    Start["generate_fake_pool_relocations_for_function()"] --> Initialize["Initialize state tracking"]
    Initialize --> ProcessFunction["Process function instructions"]
    
    subgraph "Instruction Processing"
        ProcessFunction --> CheckRealRelocation["Check for real relocation"]
        CheckRealRelocation -->|"Found"| TrackPoolLoad["Track pool address loaded into register"]
        CheckRealRelocation -->|"Not found"| CheckPoolReference["Check if instruction references pooled data"]
        CheckPoolReference -->|"Yes"| CreateFakeReloc["Create fake relocation for data access"]
        CheckPoolReference -->|"No"| ClearRegisters["Clear overwritten registers"]
        TrackPoolLoad --> NextInstruction["Process next instruction"]
        CreateFakeReloc --> NextInstruction
        ClearRegisters --> NextInstruction
    end
    
    ProcessFunction --> FollowBranches["Follow conditional/unconditional branches"]
    FollowBranches --> ProcessMissedCode["Process potentially missed switch cases"]
    ProcessMissedCode --> ReturnRelocations["Return all fake relocations"]
```

Sources: [objdiff-core/src/arch/ppc.rs:522-855]()

This complex analysis enables objdiff to show direct references to symbols even when the compiled code accesses them indirectly through a data pool, making the diffing output more readable and useful.

## 3. Exception Table Support

The PowerPC implementation includes specialized support for exception tables, which are used for C++ exception handling. These are stored in the `extab` and `extabindex` sections of ELF files.

### 3.1 Exception Table Structure

```mermaid
graph TD
    subgraph "Exception Table System"
        EXTAB["extab section"]
        EXTABINDEX["extabindex section"]
        Functions["Function symbols"]
        
        EXTABINDEX -->|"references"| Functions
        EXTABINDEX -->|"references"| EXTAB
        EXTAB -->|"references"| Destructors["Destructors (dtors)"]
    end
    
    subgraph "Data Structures"
        ExceptionInfo["ExceptionInfo:\n- eti_symbol\n- etb_symbol\n- data\n- dtors"]
        ExtabSymbolRef["ExtabSymbolRef:\n- original_index\n- name\n- demangled_name"]
        
        ExceptionInfo -->|"contains"| ExtabSymbolRef
    end
    
    EXTAB -->|"decoded into"| ExceptionInfo
    EXTABINDEX -->|"decoded into"| ExceptionInfo
    Destructors -->|"stored as"| ExtabSymbolRef
```

Sources: [objdiff-core/src/arch/ppc.rs:372-385](), [objdiff-core/src/arch/ppc.rs:387-502]()

The exception table decoding process:
1. Locates the `extab` and `extabindex` sections in the ELF file
2. For each entry in `extabindex`:
   - Finds the associated function through relocation
   - Finds the associated `extab` entry through relocation
   - Collects any destructors referenced by the `extab` entry
   - Decodes the exception table data using the `cwextab` crate
3. Stores the decoded information in an `ExceptionInfo` structure
4. Makes the information available for display in the UI

### 3.2 GUI Integration for Exception Tables

Exception table information is displayed in the GUI, providing developers with valuable information about exception handling mechanisms. The implementation includes:

- Special hover information for symbols with exception tables
- A dedicated view for displaying decoded exception tables
- Context menu options for navigating to exception table information

Sources: [objdiff-core/src/arch/ppc.rs:239-266](), [objdiff-gui/src/views/extab_diff.rs:1-68]()

## 4. Data Type Inference

The PowerPC implementation includes logic to infer data types from instructions, which improves the display of data in diffing results:

```mermaid
flowchart TD
    GuessDataType["guess_data_type()"] --> CheckPooledString["Check for pooled string"]
    CheckPooledString -->|"Yes"| ReturnString["Return DataType::String"]
    CheckPooledString -->|"No"| CheckLoadStore["Check load/store instruction type"]
    
    CheckLoadStore --> |"Load/Store found"| InferFromOpcode["Infer type from opcode"]
    CheckLoadStore --> |"Not load/store"| CheckNullTerminated["Check for null-terminated"]
    
    InferFromOpcode --> ReturnNumeric["Return numeric data type\n(Int8/16/32, Float, Double)"]
    CheckNullTerminated -->|"Yes"| ReturnString2["Return DataType::String"]
    CheckNullTerminated -->|"No"| ReturnNone["Return None (unknown type)"]
```

Sources: [objdiff-core/src/arch/ppc.rs:222-236](), [objdiff-core/src/arch/ppc.rs:504-521]()

The data type inference system:
1. First checks if a reference is to a pooled string
2. Then tries to determine the type based on the load/store instruction opcode:
   - Integer loads/stores indicate Int8, Int16, or Int32 types
   - Floating point loads/stores indicate Float or Double types
3. Finally, checks if the data might be a string by looking for null termination

## 5. User Experience Enhancements

The PowerPC implementation includes several features to enhance user experience:

1. **Instruction simplification**: Complex instructions are displayed in a simplified form while preserving the original for reference
2. **Special instruction decoding**: For instructions like `rlwinm`, additional decoded explanations are provided in hover text
3. **Symbol demangling**: C++ symbol names are demangled using the `cwdemangle` crate
4. **Contextual operations**: Right-click context menus provide relevant operations for PowerPC-specific elements

Sources: [objdiff-core/src/arch/ppc.rs:268-312](), [objdiff-core/src/arch/ppc.rs:181-184]()

These enhancements make the diffing output more readable and useful for engineers working with PowerPC code, especially those familiar with specific PowerPC-based platforms like GameCube and Wii.

## 6. Integration with objdiff Core

The PowerPC architecture module integrates with the rest of objdiff through the `Arch` trait. This trait defines the interface that all architecture implementations must provide, allowing the core diffing engine to work with different architectures in a consistent way.

Key integration points include:
- Instruction scanning and display
- Symbol flag handling
- Data type inference
- User interface elements like hover information and context menus

Sources: [objdiff-core/src/arch/ppc.rs:84-314]()

---

# Page: Other Architectures

# Other Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objdiff-core/src/arch/arm.rs](objdiff-core/src/arch/arm.rs)
- [objdiff-core/src/arch/mod.rs](objdiff-core/src/arch/mod.rs)
- [objdiff-core/src/arch/superh/disasm.rs](objdiff-core/src/arch/superh/disasm.rs)
- [objdiff-core/src/arch/superh/mod.rs](objdiff-core/src/arch/superh/mod.rs)
- [objdiff-core/src/util.rs](objdiff-core/src/util.rs)

</details>



This page documents the implementation of ARM, ARM64, and SuperH architectures within the objdiff system. These architectures complement the main CPU architectures (MIPS, x86, and PowerPC) to provide a comprehensive cross-platform diffing solution. For information about other supported architectures, see [MIPS Architecture](#3.1), [x86 Architecture](#3.2), and [PowerPC Architecture](#3.3).

## Architecture Implementation Overview

objdiff implements support for multiple CPU architectures through the `Arch` trait defined in the core module. Each architecture implements this trait to provide architecture-specific behaviors for parsing, disassembling, and displaying code.

```mermaid
classDiagram
    class Arch {
        <<trait>>
        +scan_instructions_internal()
        +display_instruction()
        +implcit_addend()
        +demangle()
        +reloc_name()
        +data_reloc_size()
        +symbol_address()
        +extra_symbol_flags()
    }
    
    class ArchArm {
        -disasm_modes: BTreeMap
        -detected_version: Option~ArmVersion~
        -endianness
        +new()
        +parse_flags()
        +display_options()
    }
    
    class ArchArm64 {
        -endianness
        +new()
    }
    
    class ArchSuperH {
        +new()
    }
    
    Arch <|-- ArchArm
    Arch <|-- ArchArm64
    Arch <|-- ArchSuperH
    
    class DisassemblerIntegration {
        -unarm (ARM)
        -yaxpeax-arm (ARM64)
        -integrated (SuperH)
    }
    
    ArchArm --> DisassemblerIntegration
    ArchArm64 --> DisassemblerIntegration
    ArchSuperH --> DisassemblerIntegration
```

Sources: [objdiff-core/src/arch/mod.rs:20-31](), [objdiff-core/src/arch/arm.rs:22-29](), [objdiff-core/src/arch/superh/mod.rs:14-16]()

## ARM Architecture Support

The ARM architecture implementation handles both traditional ARM (32-bit) instructions and Thumb instructions, providing robust support for diffing ARM binaries.

### Implementation Details

The ARM architecture support is implemented in the `ArchArm` struct, which integrates with the `unarm` crate for disassembly. The implementation handles:

- Detection of ARM architecture versions (v4T, v5TE, v6K)
- Support for both ARM and Thumb instruction sets
- Mapping symbols ($a, $t, $d) for determining code/data regions
- Relocation processing for various ARM-specific relocation types

```mermaid
flowchart TB
    subgraph "ARM Architecture Flow"
        Init["Initialize ArchArm"] --> Detect["Detect ARM version\nfrom ELF attributes"]
        Detect --> LoadMappings["Load mapping symbols\n($a for ARM, $t for Thumb,\n$d for data)"]
        LoadMappings --> Instructions["Parse instructions\nbased on mapping mode"]
        Instructions --> Display["Format and display\ninstructions"]
    end
    
    subgraph "ARM Mapping Types"
        ARMMode["ARM Mode ($a)"]
        ThumbMode["Thumb Mode ($t)"]
        DataMode["Data Mode ($d)"]
    end
    
    LoadMappings --> ARMMode
    LoadMappings --> ThumbMode
    LoadMappings --> DataMode
```

Sources: [objdiff-core/src/arch/arm.rs:30-75](), [objdiff-core/src/arch/arm.rs:77-95]()

### ARM Disassembly Process

The ARM implementation uses a complex disassembly process that handles both ARM and Thumb instruction sets:

1. Identifies code sections by detecting mapping symbols
2. Determines the correct instruction set (ARM or Thumb) for each region
3. Disassembles instructions and handles branch destinations
4. Processes relocations specific to ARM architecture
5. Formats instructions for display with proper register naming conventions

ARM mode instructions are 4 bytes while Thumb instructions are typically 2 bytes, with special handling for Thumb BL instructions that combine two separate instructions.

```mermaid
flowchart TB
    Start["Begin Scan"] --> LoadSection["Load Code Section"]
    LoadSection --> IdMappings["Identify Mapping Symbols\n($a, $t, $d)"]
    IdMappings --> ParseMode["Determine Parse Mode\n(ARM, Thumb, Data)"]
    
    ParseMode --> ArmInst["ARM Instruction Processing\n(4 bytes)"]
    ParseMode --> ThumbInst["Thumb Instruction Processing\n(2 bytes)"]
    ParseMode --> DataProcess["Data Processing"]
    
    ArmInst --> DetectBranch["Detect Branch Instructions"]
    ThumbInst --> DetectBranch
    ThumbInst --> SpecialCase["Special Case: BL Instruction\n(combines two Thumb instructions)"]
    
    DetectBranch --> GenerateRef["Generate InstructionRef"]
    SpecialCase --> GenerateRef
    DataProcess --> GenerateRef
```

Sources: [objdiff-core/src/arch/arm.rs:190-254](), [objdiff-core/src/arch/arm.rs:268-323]()

### ARM Relocation Handling

ARM architecture support includes handling for several relocation types:

| Relocation Type | Description | Size |
|-----------------|-------------|------|
| R_ARM_ABS32 | 32-bit absolute address | 4 |
| R_ARM_REL32 | 32-bit PC-relative address | 4 |
| R_ARM_PC24 | 24-bit PC-relative word-aligned call | 4 |
| R_ARM_CALL | ARM call | 4 |
| R_ARM_THM_PC22 | Thumb BL/BLX instruction | 4 |
| R_ARM_THM_XPC22 | Thumb BLX instruction with immediate | 4 |
| R_ARM_ABS16 | 16-bit absolute address | 2 |
| R_ARM_ABS8 | 8-bit absolute address | 1 |

Sources: [objdiff-core/src/arch/arm.rs:408-444]()

### ARM Configuration Options

ARM support provides several configuration options for proper disassembly:

1. ARM architecture version selection: auto-detect, v4t, v5te, or v6k
2. Register naming conventions (r9 can be used as general purpose, SB, or TR)
3. Stack limit register usage
4. Frame pointer register usage
5. Unified Assembly Language (UAL) syntax

Sources: [objdiff-core/src/arch/arm.rs:97-123]()

## ARM64 Architecture Support

The ARM64 (AArch64) architecture implementation provides support for 64-bit ARM binaries. This implementation is more minimal compared to the 32-bit ARM support, reflecting the simpler instruction set architecture of ARM64.

Based on references in the code, ARM64 support uses the `yaxpeax-arm` crate for disassembly. The implementation includes:

- Basic instruction parsing and display
- Relocation handling for 64-bit ARM architecture
- Endianness handling (supporting both little and big endian)

Sources: [objdiff-core/src/arch/mod.rs:22-23](), [objdiff-core/src/arch/mod.rs:402-403]()

## SuperH Architecture Support

The SuperH (SH) architecture implementation supports diffing binaries for Hitachi's SuperH processors. Unlike other architectures that rely on external crates for disassembly, SuperH uses an integrated custom disassembler.

### Implementation Details

The SuperH architecture support is implemented in the `ArchSuperH` struct, with a dedicated disassembler in the `disasm` module. Key features include:

- Support for SH-2 instruction set
- Custom disassembler implementation
- Support for all SH instruction formats
- Branch and jump instruction handling
- Data reference detection and display

```mermaid
flowchart TB
    Start["Begin Disassembly"] --> Parse["Parse 16-bit Opcode"]
    Parse --> MatchPattern["Match Instruction Pattern"]
    
    MatchPattern --> Basic["Basic Instructions\n(clrt, nop, rts, etc.)"]
    MatchPattern --> F0FF["F0FF Pattern\n(register operations)"]
    MatchPattern --> F00F["F00F Pattern\n(two-register operations)"]
    MatchPattern --> DataMov["Data Movement\n(mov instructions)"]
    MatchPattern --> Branch["Branch Instructions\n(bra, bsr, bt, bf)"]
    
    Basic --> Format["Format Instruction"]
    F0FF --> Format
    F00F --> Format
    DataMov --> Format
    Branch --> Format
    
    Format --> AddDataRef["Add Data References\n(for mov.w, mov.l)"]
```

Sources: [objdiff-core/src/arch/superh/mod.rs:27-59](), [objdiff-core/src/arch/superh/disasm.rs:1351-1372]()

### SuperH Instruction Patterns

The SuperH disassembler uses a pattern-matching approach based on opcode bit patterns:

| Pattern | Description | Example Instructions |
|---------|-------------|---------------------|
| Basic (direct match) | Simple operations | clrt, nop, rts, sleep |
| F0FF pattern | Single register operations | dt, rotl, shll, tas.b |
| F00F pattern | Two register operations | add, and, cmp/eq, mov |
| ni_f pattern | Immediate operations | add #imm, mov #imm |
| d_f pattern | Displacement operations | mov.l @(disp,gbr) |
| nd8_f pattern | PC-relative operations | mov.w @(disp,pc) |
| d12_f pattern | Branch operations | bra, bsr |

The disassembler also adds special handling for data references, showing the actual data values referenced by certain instructions (particularly `mov.w` and `mov.l` instructions that reference PC-relative data).

Sources: [objdiff-core/src/arch/superh/disasm.rs:10-170](), [objdiff-core/src/arch/superh/mod.rs:63-132]()

### SuperH Relocation Support

SuperH implementation supports various ELF relocation types for the architecture:

| Relocation Type | Description |
|-----------------|-------------|
| R_SH_DIR32 | 32-bit direct address |
| R_SH_REL32 | 32-bit PC-relative address |
| R_SH_DIR8WPN | 8-bit PC-relative word address |
| R_SH_IND12W | 12-bit PC-relative address |
| R_SH_DIR8WPL | 8-bit PC-relative long address |

Sources: [objdiff-core/src/arch/superh/mod.rs:152-204]()

## Architecture Integration

The architecture implementations integrate with objdiff's core through the `Arch` trait. This trait defines the interface that each architecture must implement to participate in the diffing process.

```mermaid
flowchart TB
    Start["Object File"] --> DetectArch["Detect Architecture"]
    DetectArch --> CreateImpl["Create Architecture Implementation"]
    
    subgraph "Architecture Factory"
        CreateImpl --> ARM["Create ARM Implementation\nif architecture = ARM"]
        CreateImpl --> ARM64["Create ARM64 Implementation\nif architecture = AArch64"]
        CreateImpl --> SH["Create SuperH Implementation\nif architecture = SuperH"]
    end
    
    ARM --> Configure["Configure Architecture Instance"]
    ARM64 --> Configure
    SH --> Configure
    
    Configure --> Parse["Begin Parsing and Diffing"]
```

The key integration point occurs in the `new_arch` function, which examines the object file's architecture and creates the appropriate implementation.

Sources: [objdiff-core/src/arch/mod.rs:388-407]()

### Common Architecture Interface

All architecture implementations share a common interface through the `Arch` trait, with key methods including:

1. `scan_instructions_internal` - Identifies individual instructions
2. `display_instruction` - Formats instructions for display
3. `implcit_addend` - Extracts implicit relocation addends
4. `data_reloc_size` - Determines size of data relocations
5. `reloc_name` - Provides human-readable relocation names

This shared interface allows the diffing engine to work with multiple architectures while respecting their specific instruction formats, relocation handling, and display preferences.

Sources: [objdiff-core/src/arch/mod.rs:297-386]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [deny.toml](deny.toml)
- [objdiff-cli/Cargo.toml](objdiff-cli/Cargo.toml)
- [objdiff-cli/src/main.rs](objdiff-cli/src/main.rs)
- [objdiff-gui/Cargo.toml](objdiff-gui/Cargo.toml)
- [objdiff-wasm/Cargo.toml](objdiff-wasm/Cargo.toml)
- [objdiff-wasm/package-lock.json](objdiff-wasm/package-lock.json)
- [objdiff-wasm/package.json](objdiff-wasm/package.json)

</details>



This document provides an overview of the three user interfaces available in objdiff: the command-line interface (CLI), graphical user interface (GUI), and WebAssembly interface (WASM). For information about the core architecture that powers these interfaces, see [Core Architecture](#2).

## Interface Overview

objdiff provides three distinct interfaces, all powered by the same core library (`objdiff-core`), which allows users to interact with the diffing engine in different environments:

1. **CLI Interface** (`objdiff-cli`) - A terminal-based interface for command-line operations
2. **GUI Interface** (`objdiff-gui`) - A desktop application with a graphical interface 
3. **WASM Interface** (`objdiff-wasm`) - A WebAssembly module for browser-based integration

```mermaid
graph TD
    subgraph "Interface Layer"
        CLI["objdiff-cli"]
        GUI["objdiff-gui"]
        WASM["objdiff-wasm"]
    end
    
    subgraph "Core Library"
        Core["objdiff-core"]
        Diffing["Diff Engine"]
        Parsing["Object Parsing"]
        ArchModules["Architecture Modules"]
        
        Core --> Diffing
        Core --> Parsing
        Core --> ArchModules
    end
    
    CLI --> Core
    GUI --> Core
    WASM --> Core
    
    User1["Command Line Users"] -.-> CLI
    User2["Desktop App Users"] -.-> GUI
    User3["Web Users"] -.-> WASM
```

Sources: [Cargo.toml:1-23](), [objdiff-cli/Cargo.toml:1-32](), [objdiff-gui/Cargo.toml:1-86](), [objdiff-wasm/Cargo.toml:1-41]()

## CLI Interface

The command-line interface enables users to perform diffing operations directly from a terminal. It's implemented in the `objdiff-cli` package and provides commands for diffing object files and generating reports.

### Command Structure

The CLI interface has two main commands:

- `diff` - Performs a comparison between object files
- `report` - Generates formatted reports from diff results

```mermaid
flowchart LR
    Start["objdiff-cli"] --> Options["Global Options"]
    Start --> Commands["Commands"]
    
    Options --> ChangeDir["--chdir/-C: 
    Change working directory"]
    Options --> LogLevel["--log-level/-L:
    Set minimum log level"]
    Options --> Version["--version/-V:
    Print version info"]
    Options --> NoColor["--no-color:
    Disable colored output"]
    
    Commands --> Diff["diff"]
    Commands --> Report["report"]
    
    Diff --> DiffOptions["Diff command options"]
    Report --> ReportOptions["Report command options"]
```

The CLI supports several global options:

| Option | Short | Description |
|--------|-------|-------------|
| `--chdir` | `-C` | Change working directory |
| `--log-level` | `-L` | Set minimum log level (error, warn, info, debug, trace) |
| `--version` | `-V` | Print version information and exit |
| `--no-color` | - | Disable color output |

Sources: [objdiff-cli/src/main.rs:65-82](), [objdiff-cli/src/main.rs:85-90]()

### CLI Implementation

The CLI is built using the `argp` crate for argument parsing and uses the `tracing-subscriber` crate for logging. The main entry point initializes the environment, processes global options, and dispatches to the appropriate command implementation.

```mermaid
flowchart TB
    subgraph "objdiff-cli"
        Main["main()"] --> ArgParse["Parse Arguments"]
        ArgParse --> SetupLogging["Configure Logging"]
        SetupLogging --> CommandDispatch["Dispatch Command"]
        
        CommandDispatch --> Diff["cmd::diff::run()"]
        CommandDispatch --> Report["cmd::report::run()"]
        
        Diff --> DiffViews["TUI Views"]
        Report --> ReportOutput["Report Generation"]
    end
    
    Diff --> CoreDiff["objdiff-core Diff Engine"]
    Report --> CoreReport["objdiff-core Report System"]
```

The CLI interface uses a TUI (Text-based User Interface) powered by the `ratatui` and `crossterm` libraries to display interactive views for viewing diff results.

Sources: [objdiff-cli/src/main.rs:85-150](), [objdiff-cli/Cargo.toml:15-31]()

## GUI Interface

The graphical user interface provides a desktop application with interactive views for comparing object files. It's implemented in the `objdiff-gui` package using the egui/eframe framework.

### GUI Architecture

The GUI application is built with the `eframe` framework, which supports multiple rendering backends:

- WGPU (WebGPU) backend
- OpenGL (glow) backend

```mermaid
graph TD
    subgraph "objdiff-gui"
        App["Application State"]
        Views["UI Views"]
        Config["Configuration System"]
    end
    
    subgraph "Rendering"
        EFrame["eframe"]
        Egui["egui"]
        Backends["Rendering Backends"]
        
        EFrame --> Egui
        EFrame --> Backends
        Backends --> WGPU["WGPU Backend"]
        Backends --> Glow["OpenGL (glow) Backend"]
    end
    
    App --> Core["objdiff-core"]
    App --> Views
    App --> Config
    Views --> EFrame
```

Sources: [objdiff-gui/Cargo.toml:20-74]()

### Main GUI Components

The GUI provides several view modes and components:

1. **Function Diff View** - Compare assembly code between functions
2. **Symbol List View** - Browse and search for symbols in the object files
3. **Data Diff View** - Visualize differences in data sections
4. **Configuration UI** - Configure project settings and diff options

```mermaid
flowchart TD
    subgraph "GUI Components"
        MainWindow["Main Window"] --> NavBar["Navigation Bar"]
        MainWindow --> Workspace["Workspace Area"]
        MainWindow --> StatusBar["Status Bar"]
        
        NavBar --> SymbolList["Symbol List View"]
        NavBar --> ProjectExplorer["Project Explorer"]
        
        Workspace --> FunctionView["Function Diff View"]
        Workspace --> DataView["Data Diff View"]
        Workspace --> ConfigView["Configuration View"]
    end
    
    FunctionView --> CodeCompare["Code Comparison"]
    FunctionView --> AssemblyHighlighting["Assembly Syntax Highlighting"]
    
    DataView --> HexView["Hex View"]
    DataView --> BinaryDiff["Binary Difference Highlighting"]
    
    ConfigView --> ProjectSettings["Project Settings"]
    ConfigView --> DiffSettings["Diff Settings"]
    ConfigView --> ArchSettings["Architecture-specific Settings"]
```

Sources: [objdiff-gui/Cargo.toml:20-74]()

## WebAssembly Interface

The WebAssembly interface allows objdiff to be used in web browsers and JavaScript applications. It's implemented in the `objdiff-wasm` package and exposes the core functionality through a JavaScript API.

### WASM Architecture

The WASM interface is built using WebAssembly and the WIT (WebAssembly Interface Types) specification. It uses the `wit-bindgen` crate to generate JavaScript bindings.

```mermaid
flowchart TD
    subgraph "objdiff-wasm"
        WasmModule["WASM Module"]
        WitBindings["WIT Bindings"]
        JsInterop["JS Interop Layer"]
    end
    
    subgraph "JavaScript Environment"
        JsAPI["JavaScript API"]
        NPMPackage["NPM Package"]
    end
    
    WasmModule --> Core["objdiff-core"]
    WasmModule --> WitBindings
    WitBindings --> JsInterop
    JsInterop --> JsAPI
    JsAPI --> NPMPackage
    
    User["Web Application"] --> NPMPackage
```

Sources: [objdiff-wasm/Cargo.toml:15-41](), [objdiff-wasm/package.json:1-32]()

### Building and Distribution

The WASM interface is built using specific tools:

- Uses `cargo` with the `wasm32-wasip2` target to build the WebAssembly module
- Uses `jco transpile` (from @bytecodealliance/jco) to generate optimized JavaScript bindings
- Publishes to NPM with TypeScript type definitions

```mermaid
flowchart LR
    subgraph "Build Process"
        RustCode["Rust Code"]
        WasmBuild["Build WASM"]
        Transpile["JCO Transpile"]
        LibBuild["Build JS Library"]
        NPMPackage["NPM Package"]
        
        RustCode --> WasmBuild
        WasmBuild --> Transpile
        Transpile --> LibBuild
        LibBuild --> NPMPackage
    end
```

Sources: [objdiff-wasm/package.json:20-25]()

## Interface Comparison

The following table summarizes the key differences between the three interfaces:

| Feature | CLI (objdiff-cli) | GUI (objdiff-gui) | WASM (objdiff-wasm) |
|---------|------------------|-------------------|---------------------|
| **Primary Use Case** | Command-line automation | Interactive exploration | Web integration |
| **UI Framework** | ratatui/crossterm | egui/eframe | JavaScript/Browser |
| **Input Method** | Command arguments | File dialogs & UI | JavaScript API calls |
| **View Capabilities** | Text-based, limited interactivity | Rich interactive views | Host application dependent |
| **Platform Support** | All platforms with terminal | Desktop platforms | Web browsers |
| **Dependencies** | Minimal | GUI framework | Web runtime |

Sources: [objdiff-cli/Cargo.toml:15-31](), [objdiff-gui/Cargo.toml:26-74](), [objdiff-wasm/package.json:10-31]()

## Integration Between Interfaces

All three interfaces share the same core library, ensuring consistent diffing results across platforms. Project configurations are compatible between the CLI and GUI interfaces, allowing workflows to be shared between them.

```mermaid
graph TD
    subgraph "Shared Components"
        Core["objdiff-core"]
        ConfigFormat["Project Configuration Format"]
        DiffResults["Diff Result Format"]
    end
    
    subgraph "Interfaces"
        CLI["objdiff-cli"]
        GUI["objdiff-gui"]
        WASM["objdiff-wasm"]
    end
    
    Core --> CLI
    Core --> GUI
    Core --> WASM
    
    ConfigFormat --> CLI
    ConfigFormat --> GUI
    
    CLI --> DiffResults
    GUI --> DiffResults
    WASM --> DiffResults
```

Sources: [Cargo.toml:1-23](), [objdiff-cli/Cargo.toml:21](), [objdiff-gui/Cargo.toml:39](), [objdiff-wasm/Cargo.toml:28-31]()

---

# Page: CLI Interface

# CLI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deny.toml](deny.toml)
- [objdiff-cli/Cargo.toml](objdiff-cli/Cargo.toml)
- [objdiff-cli/src/cmd/diff.rs](objdiff-cli/src/cmd/diff.rs)
- [objdiff-cli/src/cmd/report.rs](objdiff-cli/src/cmd/report.rs)
- [objdiff-cli/src/main.rs](objdiff-cli/src/main.rs)
- [objdiff-core/src/diff/display.rs](objdiff-core/src/diff/display.rs)

</details>



The objdiff Command Line Interface (CLI) provides terminal-based access to objdiff's core functionality for comparing object files and generating progress reports. This page documents the CLI structure, commands, and usage. For information about the GUI interface, see [GUI Interface](#4.2).

## Overview

The CLI interface is implemented as a standalone binary that interacts with the objdiff-core library to perform object file comparisons. It offers two primary commands:

- `diff`: Compare object files and display differences (interactive or one-shot mode)
- `report`: Generate and analyze project progress reports

```mermaid
flowchart TD
    Start["objdiff-cli"] --> TopLevel["Parse Top-Level Arguments"]
    TopLevel --> Commands["Command Selection"]
    
    Commands --> |"diff"| DiffCmd["Diff Command"]
    Commands --> |"report"| ReportCmd["Report Command"]
    
    DiffCmd --> |"--output specified"| OneShot["One-Shot Mode"]
    DiffCmd --> |"--output not specified"| Interactive["Interactive Mode"]
    
    ReportCmd --> ReportSubcmd["Subcommand Selection"]
    ReportSubcmd --> |"generate"| Generate["Generate Report"]
    ReportSubcmd --> |"changes"| Changes["Compare Reports"]
    
    OneShot --> CoreDiff["objdiff-core Diff Engine"]
    Interactive --> CoreDiff
    Generate --> CoreDiff
    Changes --> ChangesOutput["Process Report Changes"]
```

Sources: [objdiff-cli/src/main.rs:84-90](), [objdiff-cli/src/cmd/diff.rs:50-87](), [objdiff-cli/src/cmd/report.rs:24-76]()

## Command Structure and Entry Point

The CLI application is structured using the `argp` crate for argument parsing. The command hierarchy starts with a top-level command followed by subcommands.

```mermaid
classDiagram
    class TopLevel {
        +command: SubCommand
        +chdir: Option~PathBuf~
        +log_level: Option~LogLevel~
        +version: bool
        +no_color: bool
    }
    
    class SubCommand {
        <<enum>>
        +Diff(Args)
        +Report(Args)
    }
    
    class DiffArgs {
        +target: Option~PathBuf~
        +base: Option~PathBuf~
        +project: Option~PathBuf~
        +unit: Option~String~
        +output: Option~PathBuf~
        +format: Option~String~
        +symbol: Option~String~
        +config: Vec~String~
        +mapping: Vec~String~
    }
    
    class ReportArgs {
        +command: SubCommand
    }
    
    class ReportSubCommand {
        <<enum>>
        +Generate(GenerateArgs)
        +Changes(ChangesArgs)
    }
    
    TopLevel --> SubCommand
    SubCommand --> DiffArgs : "Diff variant"
    SubCommand --> ReportArgs : "Report variant"
    ReportArgs --> ReportSubCommand
```

Sources: [objdiff-cli/src/main.rs:65-83](), [objdiff-cli/src/main.rs:85-90](), [objdiff-cli/src/cmd/diff.rs:50-87](), [objdiff-cli/src/cmd/report.rs:24-38]()

The main entry point processes global options, configures logging, and dispatches to the appropriate command handler.

Sources: [objdiff-cli/src/main.rs:100-150]()

## Common Options

The CLI provides several global options that apply to all commands:

| Option | Short | Description |
|--------|-------|-------------|
| `--chdir` | `-C` | Change working directory |
| `--log-level` | `-L` | Set minimum logging level (error, warn, info, debug, trace) |
| `--version` | `-V` | Print version information and exit |
| `--no-color` | | Disable colored output |

Sources: [objdiff-cli/src/main.rs:65-83]()

## Diff Command

The `diff` command compares two object files and can operate in two modes:

1. **One-shot mode**: Performs comparison and writes results to a file
2. **Interactive mode**: Opens a TUI (Terminal User Interface) for interactive exploration of differences

### Diff Command Options

| Option | Short | Description |
|--------|-------|-------------|
| `--target` | `-1` | Target object file path |
| `--base` | `-2` | Base object file path |
| `--project` | `-p` | Project directory |
| `--unit` | `-u` | Unit name within project |
| `--output` | `-o` | Output file (one-shot mode) |
| `--format` | | Output format (json, json-pretty, proto) |
| `--config` | `-c` | Configuration property (key=value) |
| `--mapping` | `-m` | Symbol mapping (target=base) |
| `--selecting-left` | | Left symbol name for selection |
| `--selecting-right` | | Right symbol name for selection |

The command also accepts a positional argument for the function symbol to diff.

Sources: [objdiff-cli/src/cmd/diff.rs:50-87]()

### Diff Command Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "objdiff diff"
    participant Core as "objdiff-core"
    participant Term as "Terminal UI"
    
    User->>CLI: "objdiff diff [options]"
    CLI->>CLI: "Parse arguments"
    
    alt Output specified (one-shot mode)
        CLI->>Core: "build_config_from_args()"
        CLI->>Core: "obj::read::read(target_path)"
        CLI->>Core: "obj::read::read(base_path)"
        CLI->>Core: "diff::diff_objs()"
        CLI->>User: "Write output to file"
    else Interactive mode
        CLI->>Core: "build_config_from_args()"
        CLI->>CLI: "Create AppState"
        CLI->>Term: "Setup terminal UI"
        CLI->>Core: "reload()"
        
        loop Until exit
            Term->>User: "Display diff UI"
            User->>Term: "User input"
            Term->>CLI: "Handle event"
            CLI->>Core: "Check jobs"
            Core-->>CLI: "Job results"
            CLI->>Term: "Update UI state"
        end
        
        CLI->>Term: "Reset terminal"
    end
```

Sources: [objdiff-cli/src/cmd/diff.rs:89-179](), [objdiff-cli/src/cmd/diff.rs:197-221](), [objdiff-cli/src/cmd/diff.rs:354-453]()

### Interactive Mode

In interactive mode, the diff command starts a terminal UI that allows for real-time exploration of differences between object files. This mode is initiated when no `--output` option is specified and requires a symbol name to be provided.

The interactive mode includes features such as:
- Real-time file watching and reloading
- Navigation between symbols
- Syntax highlighting for differences
- Context menus and detailed information

Sources: [objdiff-cli/src/cmd/diff.rs:354-453]()

## Report Command

The `report` command provides functionality for generating and comparing progress reports. It has two subcommands:

1. **`generate`**: Creates a progress report for a project
2. **`changes`**: Lists changes between two reports

### Report Generate Options

| Option | Short | Description |
|--------|-------|-------------|
| `--project` | `-p` | Project directory |
| `--output` | `-o` | Output file |
| `--deduplicate` | `-d` | Deduplicate global and weak symbols |
| `--format` | `-f` | Output format (json, json-pretty, proto) |
| `--config` | `-c` | Configuration property (key=value) |

Sources: [objdiff-cli/src/cmd/report.rs:40-58]()

### Report Changes Options

| Option | Short | Description |
|--------|-------|-------------|
| `previous` | | Previous report file (positional) |
| `current` | | Current report file (positional) |
| `--output` | `-o` | Output file |
| `--format` | `-f` | Output format (json, json-pretty, proto) |

Sources: [objdiff-cli/src/cmd/report.rs:60-76]()

### Report Command Flow

```mermaid
flowchart TD
    Start["objdiff report"] --> SubCmd["Parse Subcommand"]
    
    SubCmd --> |"generate"| Generate["Report Generate"]
    SubCmd --> |"changes"| Changes["Report Changes"]
    
    Generate --> LoadProject["Load Project Config"]
    LoadProject --> ProcessUnits["Process Project Units"]
    
    ProcessUnits --> |"For each unit"| LoadObjects["Load Objects"]
    LoadObjects --> DiffObjects["Diff Objects"]
    DiffObjects --> ReportObject["Create Unit Report"]
    
    ReportObject --> |"All units complete"| Combine["Combine Unit Reports"]
    Combine --> WriteOutput["Write Output"]
    
    Changes --> ReadPrev["Read Previous Report"]
    Changes --> ReadCurr["Read Current Report"]
    ReadPrev --> CompareReports["Compare Reports"]
    ReadCurr --> CompareReports
    CompareReports --> ProcessDiff["Process Differences"]
    ProcessDiff --> WriteChanges["Write Changes Output"]
```

Sources: [objdiff-cli/src/cmd/report.rs:78-83](), [objdiff-cli/src/cmd/report.rs:85-157](), [objdiff-cli/src/cmd/report.rs:313-362]()

## Integration with objdiff-core

The CLI interface serves as a thin wrapper around the objdiff-core library, which provides the core functionality for diffing and reporting. The following diagram illustrates the key interactions between the CLI and core components:

```mermaid
classDiagram
    class CLI {
        +parse_args()
        +run_diff()
        +run_report()
    }
    
    class ObjdiffCore {
        +diff::diff_objs()
        +obj::read()
        +config::try_project_config()
    }
    
    class DiffDisplay {
        +display_row()
        +symbol_context()
        +relocation_context()
    }
    
    class FunctionDiffUI {
        +draw()
        +handle_event()
        +reload()
    }
    
    class ReportSystem {
        +report_object()
        +generate()
        +changes()
    }
    
    CLI --> ObjdiffCore : "Uses"
    CLI --> DiffDisplay : "Uses for TUI"
    CLI --> FunctionDiffUI : "Uses for interactive mode"
    CLI --> ReportSystem : "Uses for report commands"
    FunctionDiffUI --> DiffDisplay : "Uses for rendering"
```

Sources: [objdiff-cli/src/cmd/diff.rs:196-221](), [objdiff-cli/src/cmd/report.rs:85-157](), [objdiff-core/src/diff/display.rs:151-289]()

## Usage Examples

### Basic Object Comparison

Compare two object files and write the diff to a file:

```
objdiff diff --target path/to/target.o --base path/to/base.o --output diff.json
```

### Interactive Diffing

Open an interactive TUI to explore differences for a specific function:

```
objdiff diff --target path/to/target.o --base path/to/base.o my_function
```

### Project-Based Diffing

Diff a specific unit in a project:

```
objdiff diff --project /path/to/project --unit module_name
```

### Generate Project Report

Generate a progress report for a project:

```
objdiff report generate --project /path/to/project --output report.json
```

### Compare Reports

Compare two reports to identify changes:

```
objdiff report changes previous_report.json current_report.json --output changes.json
```

Sources: [objdiff-cli/src/cmd/diff.rs:89-179](), [objdiff-cli/src/cmd/report.rs:78-83]()

---

# Page: GUI Interface

# GUI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objdiff-gui/Cargo.toml](objdiff-gui/Cargo.toml)
- [objdiff-gui/src/app.rs](objdiff-gui/src/app.rs)
- [objdiff-gui/src/views/config.rs](objdiff-gui/src/views/config.rs)

</details>



This page documents the graphical user interface of objdiff, which provides a user-friendly way to interact with the diffing engine. The GUI interface is implemented as a desktop application using Rust's egui framework. This page focuses on the structure and components of the GUI interface specifically; for information about the command-line interface, see [CLI Interface](#4.1), and for the web interface, see [WebAssembly Interface](#4.3).

## Overview

The objdiff GUI provides a desktop application that allows users to:

- Configure and manage diffing projects
- Select and compare object files
- Visualize differences between compiled objects
- Configure architecture-specific settings
- View both code and data differences
- Manage symbol mappings between objects

The interface is built on the [eframe](https://github.com/emilk/egui) immediate mode GUI toolkit, with support for multiple rendering backends.

```mermaid
flowchart TD
    subgraph "objdiff-gui"
        App["App"]
        AppState["AppState"]
        ViewState["ViewState"]
        
        App --> AppState
        App --> ViewState
        
        ViewState --> DiffViewState["DiffViewState"]
        ViewState --> ConfigViewState["ConfigViewState"]
        ViewState --> GraphicsState["GraphicsViewState"]

        AppState --> AppConfig["AppConfig"]
        AppState --> ObjectConfig["ObjectConfig"]
        AppState --> ProjectConfig["ProjectConfig"]
    end
    
    objdiff-core["objdiff-core"]
    
    App --> objdiff-core
    
    subgraph "UI Rendering"
        eframe["eframe/egui"]
        glow["OpenGL (glow)"]
        wgpu["WGPU"]
    end
    
    App --> eframe
    eframe --> glow
    eframe --> wgpu
```

Sources: [objdiff-gui/src/app.rs:1-817](), [objdiff-gui/Cargo.toml:1-86]()

## Application Structure

The GUI application follows a structure that separates the application logic from the UI rendering. The main components are:

1. **App** - The main application entry point that manages the lifecycle and UI rendering
2. **AppState** - Manages the application state including configuration, object selection, and project settings
3. **ViewState** - Manages the UI view state including panels, windows, and user interaction state
4. **Various view components** - Specialized view components for different parts of the UI

```mermaid
classDiagram
    class App {
        appearance: Appearance
        view_state: ViewState
        state: AppStateRef
        modified: Arc~AtomicBool~
        watcher: Option~Watcher~
        pre_update()
        post_update()
        update()
        save()
    }
    
    class AppState {
        config: AppConfig
        objects: Vec~ObjectConfig~
        object_nodes: Vec~ProjectObjectNode~
        current_project_config: Option~ProjectConfig~
        set_project_dir()
        set_target_obj_dir()
        set_base_obj_dir()
        set_selected_obj()
        set_symbol_mapping()
        save_config()
    }
    
    class ViewState {
        jobs: JobQueue
        config_state: ConfigViewState
        diff_state: DiffViewState
        graphics_state: GraphicsViewState
        frame_history: FrameHistory
        show_appearance_config: bool
        show_project_config: bool
        show_side_panel: bool
    }
    
    class AppConfig {
        project_dir: Option~Utf8PlatformPathBuf~
        target_obj_dir: Option~Utf8PlatformPathBuf~
        base_obj_dir: Option~Utf8PlatformPathBuf~
        selected_obj: Option~ObjectConfig~
        build_base: bool
        build_target: bool
        rebuild_on_changes: bool
        watch_patterns: Vec~Glob~
        diff_obj_config: DiffObjConfig
    }
    
    App *-- ViewState
    App *-- "1" AppState
    AppState *-- "1" AppConfig
    AppState *-- "*" ObjectConfig
```

Sources: [objdiff-gui/src/app.rs:50-89](), [objdiff-gui/src/app.rs:151-188](), [objdiff-gui/src/app.rs:191-246]()

## Main User Interface

The GUI provides multiple panels and windows for interacting with the application:

- **Top Panel** - Contains the main menu for file operations, tools, diff options, and job status
- **Side Panel** - Project selection, object file navigation, and configuration
- **Central Panel** - Main diff view showing function or data differences
- **Modal Windows** - Configuration windows, tools, and other overlays

The layout of the GUI is designed to facilitate quick navigation between different components of the app while maintaining focus on the diff view.

```mermaid
graph TD
    subgraph "Main Window"
        TopPanel["Top Panel (Menus)"]
        SidePanel["Side Panel (Project/Objects)"]
        CentralPanel["Central Panel (Diff View)"]
        
        TopPanel --> SidePanel
        TopPanel --> CentralPanel
        SidePanel --> CentralPanel
    end
    
    subgraph "Modal Windows"
        ProjectConfig["Project Configuration"]
        AppearanceConfig["Appearance Configuration"]
        ArchConfig["Architecture Settings"]
        DebugWindow["Debug Window"]
        GraphicsWindow["Graphics Settings"]
        JobsWindow["Jobs Window"]
    end
    
    TopPanel --> ProjectConfig
    TopPanel --> AppearanceConfig
    TopPanel --> ArchConfig
    TopPanel --> JobsWindow
    TopPanel --> GraphicsWindow
```

Sources: [objdiff-gui/src/app.rs:632-807]()

## Application State Management

The `App` struct is the main entry point for the GUI application, implementing the `eframe::App` trait. It manages the lifecycle of the application, including initialization, updating, and saving state.

### State Components

1. **AppState** - Manages the core application state:
   - Project configuration
   - Selected objects
   - Symbol mappings
   - Build queue

2. **ViewState** - Manages UI state:
   - Panel visibility
   - Window visibility
   - Current view selection
   - Job queue state

3. **AppConfig** - Stores persistent configuration:
   - Project paths
   - Build settings
   - Watch patterns
   - Diff configuration

The application state is stored in a thread-safe manner using `Arc<RwLock<AppState>>`, allowing for concurrent access from different parts of the application, including background jobs.

### State Flow

```mermaid
sequenceDiagram
    participant App
    participant AppState
    participant DiffState
    participant JobQueue
    participant objdiff_core
    
    App->>AppState: pre_update()
    AppState->>DiffState: pre_update()
    App->>App: render UI
    App->>AppState: post_update()
    
    alt queue_build is true
        AppState->>JobQueue: create_objdiff_config()
        JobQueue->>objdiff_core: start_build()
    end
    
    alt file changed
        AppState->>AppState: queue_reload = true
        AppState->>JobQueue: create_objdiff_config()
        JobQueue->>objdiff_core: start_build(reload_only)
    end
```

Sources: [objdiff-gui/src/app.rs:486-629]()

## Project and Object Management

The GUI interface provides robust project management capabilities, allowing users to organize and navigate object files efficiently.

### Project Configuration

Projects in objdiff can be configured with:

- Project directory
- Target build directory
- Base build directory
- Build settings
- Watch patterns for automatic rebuilding

The project configuration is managed through the project window and persisted across sessions.

### Object Selection and Navigation

Objects are organized in a hierarchical structure, supporting folders and filtering:

- Objects can be filtered by name, status, or other criteria
- Hierarchical view allows navigation through complex projects
- Support for hidden objects
- Configurable display options

```mermaid
graph TD
    subgraph "Object Navigation"
        SearchFilter["Search/Filter"]
        TreeView["Hierarchical Tree View"]
        Context["Context Menu"]
        
        SearchFilter --> TreeView
        TreeView --> Context
        
        TreeView --> FolderNodes["Folder Nodes"]
        TreeView --> ObjectNodes["Object Nodes"]
        FolderNodes --> ObjectNodes
    end
    
    subgraph "Selection Actions"
        SelectObject["Select Object"]
        OpenSource["Open Source File"]
        ConfigureObject["Configure Object"]
        
        SelectObject --> BuildAndDiff["Build & Diff"]
    end
    
    ObjectNodes --> SelectObject
    Context --> OpenSource
    Context --> ConfigureObject
```

Sources: [objdiff-gui/src/views/config.rs:161-331](), [objdiff-gui/src/views/config.rs:401-495]()

## Configuration Interface

The configuration interface allows users to customize various aspects of the application:

### Project Settings

- Project directory selection
- Build program configuration (make, ninja, etc.)
- Target and base directory configuration
- Build options
- File watching patterns

### Architecture Settings

The architecture settings window provides access to architecture-specific configuration options:

- MIPS settings
- x86 settings
- PowerPC settings
- ARM settings
- General disassembly settings

These settings are grouped by architecture and presented in a user-friendly interface with descriptive tooltips.

### Visual Configuration

- Appearance settings (fonts, colors, etc.)
- Graphics backend selection (OpenGL, WGPU)
- UI scaling options

Sources: [objdiff-gui/src/views/config.rs:544-846](), [objdiff-gui/src/views/config.rs:848-958]()

## Job System Integration

The GUI interfaces with the job system to perform background tasks such as building, diffing, and updating:

| Job Type | Description | UI Integration |
|----------|-------------|----------------|
| ObjDiff | Building and diffing objects | Progress shown in status bar, results displayed in diff view |
| CheckUpdate | Checking for application updates | Update button state, update notifications |
| Update | Performing application update | Update progress, automatic restart |

The job system allows these operations to run asynchronously, keeping the UI responsive while performing potentially time-consuming tasks.

Sources: [objdiff-gui/src/app.rs:489-504](), [objdiff-gui/src/views/config.rs:53-66]()

## File Watching and Auto-Rebuilding

The GUI can monitor source files for changes and automatically trigger rebuilds:

1. A file watcher is created based on the configured watch patterns
2. When a file change is detected, the `modified` flag is set
3. The main update loop checks this flag and queues a rebuild if needed
4. The diff view is automatically updated with the new results

This feature allows for a smoother workflow when actively developing and comparing objects.

Sources: [objdiff-gui/src/app.rs:549-570](), [objdiff-gui/src/app.rs:580-592]()

## Integration with objdiff-core

The GUI acts as a frontend to the core diffing engine provided by `objdiff-core`. The integration happens primarily through:

1. **Configuration** - The GUI creates a `DiffObjConfig` instance that is passed to the core
2. **Job System** - Background jobs are used to invoke the core functionality
3. **Result Display** - Results from the core are displayed in the various view components

```mermaid
graph TD
    subgraph "objdiff-gui"
        App["App"]
        AppState["AppState"]
        ViewState["ViewState"]
        DiffState["DiffViewState"]
        JobQueue["JobQueue"]
    end
    
    subgraph "objdiff-core"
        DiffEngine["Diff Engine"]
        ObjParsing["Object Parsing"]
        ArchModules["Architecture Modules"]
    end
    
    App --> AppState
    App --> ViewState
    ViewState --> DiffState
    ViewState --> JobQueue
    
    JobQueue --> DiffEngine
    DiffEngine --> ObjParsing
    DiffEngine --> ArchModules
    
    DiffEngine --> DiffResult["Diff Result"]
    DiffResult --> DiffState
```

Sources: [objdiff-gui/src/app.rs:602-619]()

## Rendering and Graphics

The GUI supports multiple rendering backends through the eframe library:

- **OpenGL (glow)** - Default renderer, widely compatible
- **WGPU** - Modern GPU-accelerated rendering (DirectX, Vulkan, Metal)

The application detects the available backends and selects the most appropriate one, with the ability to configure or switch backends through the graphics settings window.

Sources: [objdiff-gui/Cargo.toml:20-73](), [objdiff-gui/src/app.rs:458-482]()

## Conclusion

The objdiff GUI provides a comprehensive interface for working with the diffing engine, making it accessible to users who prefer a graphical interface over the command line. Its modular design allows for flexible configuration while maintaining a clean and efficient workflow. The integration with the core library ensures that all the powerful features of objdiff are available through the GUI.

For more detailed information on specific views within the GUI interface, see:
- [Function Diff View](#4.2.1) - Details on how function differences are visualized
- [Data Diff View](#4.2.2) - Information on how data differences are displayed
- [Configuration UI](#4.2.3) - Detailed documentation on the configuration interface

---

# Page: Function Diff View

# Function Diff View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objdiff-cli/src/cmd/diff.rs](objdiff-cli/src/cmd/diff.rs)
- [objdiff-cli/src/cmd/report.rs](objdiff-cli/src/cmd/report.rs)
- [objdiff-core/src/diff/display.rs](objdiff-core/src/diff/display.rs)
- [objdiff-gui/src/views/function_diff.rs](objdiff-gui/src/views/function_diff.rs)
- [objdiff-gui/src/views/symbol_diff.rs](objdiff-gui/src/views/symbol_diff.rs)

</details>



The Function Diff View is a core component of objdiff's GUI interface that visualizes assembly-level differences between corresponding functions from two object files. This view provides a detailed side-by-side comparison of instructions, highlighting differences in opcodes, arguments, and control flow. For information about visualizing data differences, see [Data Diff View](#4.2.2).

## Overview and Key Components

The Function Diff View presents assembly instructions in a two-column format - target code on the left and base code on the right. It employs color-coding and specialized formatting to help users quickly identify various types of differences between function implementations.

```mermaid
graph TD
    subgraph "Function Diff View Components"
        InstrTable["Instruction Table"]
        LeftColumn["Left Column (Target)"]
        RightColumn["Right Column (Base)"]
        
        InstrTable --> LeftColumn
        InstrTable --> RightColumn
        
        LeftColumn --> LineNumbers1["Line Numbers"]
        LeftColumn --> Addresses1["Instruction Addresses"]
        LeftColumn --> Opcodes1["Opcodes"]
        LeftColumn --> Arguments1["Arguments"]
        LeftColumn --> Branches1["Branch Indicators"]

        RightColumn --> LineNumbers2["Line Numbers"]
        RightColumn --> Addresses2["Instruction Addresses"]
        RightColumn --> Opcodes2["Opcodes"]
        RightColumn --> Arguments2["Arguments"]
        RightColumn --> Branches2["Branch Indicators"]
    end

    subgraph "Interactive Features"
        Highlight["Cross-Column Highlighting"]
        Tooltips["Instruction Tooltips"]
        ContextMenus["Context Menus"]
        
        Highlight --> |"Links matching elements"| LeftColumn
        Highlight --> |"Links matching elements"| RightColumn
        Tooltips --> |"Shows details on hover"| InstrTable
        ContextMenus --> |"Provides actions"| InstrTable
    end
```

Sources: [objdiff-gui/src/views/function_diff.rs:22-134](). [objdiff-core/src/diff/display.rs:22-71]().

## Diff Visualization and Color Coding

The Function Diff View uses a sophisticated color-coding system to represent different types of changes between the target and base functions.

```mermaid
classDiagram
    class DiffTextColor {
        <<enum>>
        Normal
        Dim
        Bright
        Replace
        Delete
        Insert
        Rotating(u8)
    }
    
    class InstructionDiffKind {
        <<enum>>
        None
        Normal
        Replace
        Delete
        Insert
        OpMismatch
    }
    
    class DisplaySystem {
        Maps DiffTextColor to UI colors
        Renders instruction differences
        Visualizes branches and relocations
    }
    
    DiffTextColor <-- DisplaySystem
    InstructionDiffKind <-- DisplaySystem
    
    note for DisplaySystem "Instruction rows are color coded:\n- Green: Added instructions\n- Red: Deleted instructions\n- Blue: Modified instructions\n- Normal: Unchanged\n\nArguments use rotating colors to match pairs"
```

Sources: [objdiff-core/src/diff/display.rs:46-56](). [objdiff-gui/src/views/function_diff.rs:173-182]().

### Color Mapping

The system maps logical difference types to visual colors:

| Difference Type | Color | Purpose |
|----------------|-------|---------|
| Normal | Gray | Unchanged content |
| Dim | Dark gray | Secondary information (line numbers) |
| Bright | White | Emphasized content (symbols) |
| Replace | Blue | Modified instructions or arguments |
| Delete | Red | Instructions present only in target |
| Insert | Green | Instructions present only in base |
| Rotating | Various | Matching arguments across columns |

The GUI uses the `match` statement in [objdiff-gui/src/views/function_diff.rs:173-182]() to map these logical colors to actual display colors defined in the application's appearance settings.

## Highlighting System

The Function Diff View implements a sophisticated highlighting system that allows users to identify related elements across both columns.

```mermaid
flowchart TD
    Click["User clicks element"] --> Highlight["Element gets highlighted"]
    Highlight --> MatchFind["Find matching elements"]
    MatchFind --> CrossHighlight["Cross-highlight in other column"]
    
    subgraph "Highlight Types"
        OpcodeHL["Opcode Highlighting"]
        ArgumentHL["Argument Highlighting"]
        SymbolHL["Symbol Highlighting"]
        AddressHL["Address Highlighting"]
    end
    
    Highlight --> OpcodeHL
    Highlight --> ArgumentHL
    Highlight --> SymbolHL
    Highlight --> AddressHL
    
    FunctionViewState["FunctionViewState\nManages highlight state"] --> OpcodeHL
    FunctionViewState --> ArgumentHL
    FunctionViewState --> SymbolHL
    FunctionViewState --> AddressHL
```

Sources: [objdiff-gui/src/views/function_diff.rs:22-71](). [objdiff-core/src/diff/display.rs:80-89]().

The highlighting state is managed by `FunctionViewState`, which maintains separate highlight information for the left and right columns. When a user clicks on an element, the system identifies its type (opcode, argument, symbol, or address) and applies appropriate highlighting to matching elements in both columns.

## Interaction Features

### Hover Tooltips

When hovering over elements in the Function Diff View, detailed contextual information is displayed in tooltips.

```mermaid
sequenceDiagram
    participant User
    participant UI as "Function Diff UI"
    participant Display as "Display System"
    participant Object as "Object Data"
    
    User->>UI: Hover over instruction
    UI->>Display: Request hover data
    Display->>Object: Resolve instruction reference
    Object-->>Display: Return resolved instruction
    Display->>Object: Get instruction info
    Object-->>Display: Return info (bytes, address, etc.)
    Display-->>UI: Format hover items
    UI-->>User: Show tooltip with instruction details
```

Sources: [objdiff-gui/src/views/function_diff.rs:74-102](). [objdiff-core/src/diff/display.rs:539-599]().

Tooltips provide information like:
- Raw instruction bytes
- Virtual addresses (if available)
- Numeric values of arguments
- Symbol information for references
- Additional architecture-specific details

### Context Menus

Right-clicking on elements provides context menus with relevant actions:

```mermaid
flowchart TD
    RightClick["Right click on element"] --> ContextMenu["Show context menu"]
    ContextMenu --> CopyAction["Copy instruction bytes/symbol name"]
    ContextMenu --> NavAction["Navigate to symbol/reference"]
    ContextMenu --> FindAction["Find uses of symbol"]
    
    InstructionContext["instruction_context()"] --> ContextMenu
    SymbolContext["symbol_context()"] --> ContextMenu
    RelocContext["relocation_context()"] --> ContextMenu
```

Sources: [objdiff-gui/src/views/function_diff.rs:104-133](). [objdiff-core/src/diff/display.rs:331-537]().

## Rendering Pipeline

The Function Diff View's rendering process transforms low-level diff information into visually meaningful UI elements:

```mermaid
flowchart LR
    subgraph "Core Library"
        InsDiffRows["InstructionDiffRow"]
        DiffText["DiffText/DiffTextSegment"]
        DisplayRow["display_row()"]
    end
    
    subgraph "GUI Implementation"
        AsmRowUI["asm_row_ui()"]
        AsmColUI["asm_col_ui()"]
        DiffTextUI["diff_text_ui()"]
    end
    
    InsDiffRows --> DisplayRow
    DisplayRow --> DiffText
    DiffText --> DiffTextUI
    DiffTextUI --> AsmRowUI
    AsmRowUI --> AsmColUI
    
    style InsDiffRows fill:#f9f9f9
    style DiffText fill:#f9f9f9
    style DisplayRow fill:#f9f9f9
    style AsmRowUI fill:#f9f9f9
    style AsmColUI fill:#f9f9f9
    style DiffTextUI fill:#f9f9f9
```

Sources: [objdiff-gui/src/views/function_diff.rs:135-273](). [objdiff-core/src/diff/display.rs:151-289]().

The rendering process flows as follows:

1. `InstructionDiffRow` objects contain the core difference information for each instruction
2. `display_row()` translates this into a sequence of `DiffTextSegment` objects
3. `diff_text_ui()` renders each segment as a UI element with appropriate formatting
4. `asm_row_ui()` composes these segments into complete instruction rows
5. `asm_col_ui()` organizes rows into columns and adds interactive features

## Integration with Symbol Navigation

The Function Diff View is tightly integrated with the Symbol List View for navigation. When a user selects a symbol in the Symbol List View, the Function Diff View displays the corresponding function. Conversely, when following references in the Function Diff View, the user is navigated to the appropriate symbol.

```mermaid
sequenceDiagram
    participant SymbolView as "Symbol List View"
    participant FunctionView as "Function Diff View"
    participant DiffViewState as "DiffViewState"
    participant Navigation as "DiffViewNavigation"
    
    SymbolView->>DiffViewState: Navigate to symbol
    DiffViewState->>Navigation: Create navigation request
    Navigation->>DiffViewState: Resolve symbol references
    DiffViewState->>FunctionView: Update view with symbols
    FunctionView->>DiffViewState: User clicks symbol reference 
    DiffViewState->>Navigation: Navigate to referenced symbol
    Navigation->>SymbolView: Update highlighted symbol
```

Sources: [objdiff-gui/src/views/symbol_diff.rs:32-105](). [objdiff-gui/src/views/function_diff.rs:232-280]().

This integration allows for seamless navigation between the high-level symbol overview and detailed function implementations.

## Implementation Details

### Core Data Types

The Function Diff View relies on several core data types to represent and display differences:

| Type | Purpose |
|------|---------|
| `DiffText` | Represents different elements of a diff (opcodes, addresses, symbols) |
| `DiffTextSegment` | Combines text content with color and padding information |
| `DiffTextColor` | Defines the logical color scheme for diff elements |
| `HighlightKind` | Identifies what type of element is highlighted |
| `InstructionDiffRow` | Represents a row in the diff view with change information |
| `FunctionViewState` | Maintains highlighting state for the view |

Sources: [objdiff-core/src/diff/display.rs:22-63](). [objdiff-gui/src/views/function_diff.rs:22-72]().

### Performance Considerations

The Function Diff View efficiently handles large functions through:

1. On-demand rendering using table rows
2. Efficient highlighting by matching only necessary elements
3. Caching of processed instruction information
4. Reuse of layout and formatting objects where possible

When a user selects a function to diff, the view requests only the necessary diff information and renders it incrementally as needed.

---

# Page: Data Diff View

# Data Diff View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objdiff-cli/src/views/function_diff.rs](objdiff-cli/src/views/function_diff.rs)
- [objdiff-gui/src/views/data_diff.rs](objdiff-gui/src/views/data_diff.rs)
- [objdiff-gui/src/views/diff.rs](objdiff-gui/src/views/diff.rs)
- [objdiff-gui/src/views/function_diff.rs](objdiff-gui/src/views/function_diff.rs)
- [objdiff-gui/src/views/symbol_diff.rs](objdiff-gui/src/views/symbol_diff.rs)

</details>



The Data Diff View component of objdiff provides a specialized interface for comparing binary data sections between target and base objects. Unlike the Function Diff View ([Function Diff View](#4.2.1)) which focuses on assembly code comparison, the Data Diff View presents a hexadecimal and ASCII representation of data, highlighting differences at the byte level to aid in reverse engineering efforts.

## Overview and Purpose

The Data Diff View serves several key purposes:

- Visualizing byte-level differences in data sections
- Displaying both hexadecimal and ASCII representations of binary data
- Highlighting relocations (references to symbols) within data sections
- Providing contextual information about data through hover tooltips and context menus

Sources: [objdiff-gui/src/views/data_diff.rs:1-20](), [objdiff-gui/src/views/diff.rs:492-517]()

## User Interface Layout

The Data Diff View is organized into a side-by-side comparison format, with the target object on the left and the base object on the right. Each side displays:

- Address column (showing the byte offset from the section start)
- Hexadecimal representation of data (with 16 bytes per row by default)
- ASCII representation of data (showing printable characters)

The view automatically highlights differences between the two sides using distinct visual styling, making it easy to spot changes, insertions, and deletions in the data.

```mermaid
graph TD
    subgraph "Data Diff View UI"
        LeftPanel["Target Object Panel"]
        RightPanel["Base Object Panel"]
        
        LeftPanel --> LeftAddr["Address column"]
        LeftPanel --> LeftHex["Hex representation"]
        LeftPanel --> LeftAscii["ASCII representation"]
        
        RightPanel --> RightAddr["Address column"]
        RightPanel --> RightHex["Hex representation"]
        RightPanel --> RightAscii["ASCII representation"]
    end
    
    Interactions["User Interactions"] --> |"Hover over byte"| ShowRelocation["Show relocation info"]
    Interactions --> |"Right-click"| ContextMenu["Context menu options"]
    Interactions --> |"Scrolling"| Navigation["Navigate through data"]
```

Sources: [objdiff-gui/src/views/data_diff.rs:115-209](), [objdiff-gui/src/views/diff.rs:492-550]()

## Data Representation and Processing

### Hexadecimal Display Format

Each row in the Data Diff View displays 16 bytes (defined by `BYTES_PER_ROW`). The line starts with the address offset shown in hexadecimal format, followed by hex values of each byte, and ending with an ASCII representation of those bytes.

For example:
```
00000000: 01 23 45 67 89 ab cd ef 01 23 45 67 89 ab cd ef  .#Eg.....#Eg....
```

When bytes are associated with a relocation but have a value of zero, they are displayed as `??` instead of `00` to indicate they're meaningful references rather than just zero values.

Sources: [objdiff-gui/src/views/data_diff.rs:16-16](), [objdiff-gui/src/views/data_diff.rs:150-165]()

### Difference Highlighting

The Data Diff View uses visual styling to highlight differences between the target and base objects:

- **None** - Unchanged bytes (displayed normally)
- **Replace** - Bytes that have been changed
- **Delete** - Bytes that exist in the base but not in the target
- **Insert** - Bytes that exist in the target but not in the base

Both the hexadecimal and ASCII representations use this highlighting to make differences easily visible.

Sources: [objdiff-gui/src/views/data_diff.rs:97-104](), [objdiff-gui/src/views/data_diff.rs:182-201]()

### Relocation Handling

Relocations (references to symbols) within the data are specially processed and displayed. When hovering over bytes that contain relocations:

1. The relocation information is displayed, including the symbol name and address
2. Special styling indicates the kind of difference in the relocation (if any)
3. Right-clicking provides context menu options related to the relocation

```mermaid
flowchart TD
    DataSection["Section Data"] --> ProcessData["Process Data Diff"]
    Relocations["Section Relocations"] --> ProcessRelocations["Process Relocation Diff"]
    
    ProcessData --> |"DataDiff objects"| SplitDiffs["split_diffs()"]
    ProcessRelocations --> |"DataRelocationDiff objects"| SplitDiffs
    
    SplitDiffs --> |"Rows of data"| RenderRows["Render Data Rows"]
    
    RenderRows --> |"For each row"| DisplayRow["data_row_ui()"]
    
    DisplayRow --> Address["Display Address"]
    DisplayRow --> HexBytes["Display Hex Bytes"]
    DisplayRow --> AsciiChars["Display ASCII Characters"]
    
    HexBytes --> |"Check for relocations"| ApplyRelocation["Apply relocation styling"]
    HexBytes --> |"Check diff type"| ApplyDiffStyle["Apply diff styling"]
```

Sources: [objdiff-gui/src/views/data_diff.rs:18-45](), [objdiff-gui/src/views/data_diff.rs:152-165]()

## Key Components

### Data Splitting and Processing

The `split_diffs()` function is a core component that:

1. Takes the data diffs and relocation diffs for a section
2. Splits them into rows, with `BYTES_PER_ROW` bytes per row
3. Associates relocations with the appropriate bytes in each row
4. Returns a structure that can be efficiently rendered row by row

This preprocessing step is essential for correctly displaying the data with proper alignment and ensuring relocations are correctly mapped to their corresponding bytes.

Sources: [objdiff-gui/src/views/data_diff.rs:211-271]()

### Interactive Elements

The Data Diff View provides several interactive features:

1. **Hover Information**: Displays details about relocations and symbols when hovering over data bytes
2. **Context Menus**: Provides options like copying data values or navigating to related symbols
3. **Scrolling**: Allows navigation through large data sections with both vertical and horizontal scrolling

```mermaid
sequenceDiagram
    participant User
    participant DataView as "Data Diff View"
    participant DataDiff as "Data Processing"
    participant UI as "UI Components"
    
    User->>DataView: "Select data section for comparison"
    DataView->>DataDiff: "Request section data processing"
    DataDiff->>DataDiff: "split_diffs()"
    DataDiff-->>DataView: "Return processed row data"
    DataView->>UI: "Render data rows"
    
    User->>DataView: "Hover over byte with relocation"
    DataView->>UI: "data_row_hover_ui()"
    UI-->>User: "Show relocation information"
    
    User->>DataView: "Right-click on byte"
    DataView->>UI: "data_row_context_menu()"
    UI-->>User: "Show context menu options"
    
    User->>DataView: "Scroll through data"
    DataView->>UI: "Update scroll position"
    UI-->>User: "Display new data rows"
```

Sources: [objdiff-gui/src/views/data_diff.rs:70-95](), [objdiff-gui/src/views/diff.rs:532-546]()

## Integration with the Objdiff Architecture

The Data Diff View is integrated into the broader objdiff GUI architecture:

1. It's activated when the current view in `DiffViewState` is set to `View::DataDiff`
2. It's rendered as part of the `diff_view_ui()` function in the diff view
3. It receives section data from the ObjectDiff structure generated during the diff process
4. It interacts with the user and updates the application state through the `DiffViewAction` system

```mermaid
graph TD
    subgraph "objdiff-core"
        ObjectDiff["ObjectDiff"]
        SectionDiff["SectionDiff"]
        DataDiff["DataDiff"]
        DataRelocationDiff["DataRelocationDiff"]
        
        ObjectDiff --> SectionDiff
        SectionDiff --> DataDiff
        SectionDiff --> DataRelocationDiff
    end
    
    subgraph "objdiff-gui"
        DiffViewState["DiffViewState"]
        AppState["AppState"]
        DiffUI["diff_view_ui()"]
        DataDiffView["Data Diff View"]
        
        DiffViewState --> |"current_view = View::DataDiff"| DiffUI
        AppState --> DiffViewState
        DiffUI --> |"Render data diff"| DataDiffView
        DataDiffView --> |"DiffViewAction"| DiffViewState
    end
    
    ObjectDiff --> DiffViewState
```

Sources: [objdiff-gui/src/views/symbol_diff.rs:46-52](), [objdiff-gui/src/views/diff.rs:493-549]()

## Technical Implementation Details

### Row Generation and Rendering

The Data Diff View uses a multi-step process to render data:

1. The `split_diffs()` function separates data into rows of 16 bytes
2. For each row, the data is processed to identify and handle:
   - Differences between target and base objects
   - Relocations within the data
   - Special formatting needs (like zero bytes in relocations)
3. The `data_row_ui()` function renders each row with:
   - Address column
   - Hexadecimal representation with appropriate highlighting
   - ASCII representation with appropriate highlighting
4. This is done for both the left (target) and right (base) panels

### Handling Data Relocations

Relocations in binary data often represent important references to other parts of the program. The Data Diff View provides special handling for these:

1. The `data_row_hover()` function generates detailed information about relocations
2. The `data_row_context()` function creates context menu options for relocations
3. The actual rendering handles relocations by:
   - Displaying `??` for zero bytes in relocations
   - Using different styling for relocated bytes
   - Providing rich hover information about the target of the relocation

Sources: [objdiff-gui/src/views/data_diff.rs:18-68](), [objdiff-gui/src/views/data_diff.rs:150-165]()

## Summary

The Data Diff View is a specialized component of the objdiff GUI that provides a byte-level comparison of data sections. It offers a highly visual representation of data differences with both hexadecimal and ASCII views, special handling for relocations, and interactive features like hover information and context menus. This makes it an essential tool for reverse engineers and decompilation projects working with binary data.

Sources: [objdiff-gui/src/views/data_diff.rs:1-271](), [objdiff-gui/src/views/diff.rs:492-550]()

---

# Page: Configuration UI

# Configuration UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objdiff-core/src/config/mod.rs](objdiff-core/src/config/mod.rs)
- [objdiff-gui/src/app.rs](objdiff-gui/src/app.rs)
- [objdiff-gui/src/app_config.rs](objdiff-gui/src/app_config.rs)
- [objdiff-gui/src/config.rs](objdiff-gui/src/config.rs)
- [objdiff-gui/src/views/config.rs](objdiff-gui/src/views/config.rs)

</details>



This page details the configuration interface components of the objdiff GUI application. The configuration UI allows users to customize settings for the diff tool, manage project properties, and configure architecture-specific options. For information about project configuration files, see [Project Configuration](#5.1).

## Overview

The Configuration UI in objdiff consists of several components that provide access to different types of settings:

1. **Side Panel** - Contains project selection, object filtering, and update checking
2. **Project Settings Window** - Configures project directories and build options
3. **Architecture Settings Window** - Adjusts architecture-specific diffing behaviors
4. **Configuration Menu Options** - Additional settings in dropdown menus

```mermaid
flowchart TD
    subgraph "Configuration UI Components"
        SidePanel["Side Panel"]
        ProjectWindow["Project Settings Window"]
        ArchWindow["Architecture Settings Window"]
        ConfigMenu["Configuration Menu Options"]
    end

    subgraph "Configuration Data Models"
        AppConfig["AppConfig"]
        ProjectConfig["ProjectConfig"]
        DiffObjConfig["DiffObjConfig"]
        ObjectConfig["ObjectConfig"]
    end

    SidePanel --> |"Updates/Displays"| AppConfig
    ProjectWindow --> |"Updates"| AppConfig
    ProjectWindow --> |"Reads/Writes"| ProjectConfig
    ArchWindow --> |"Updates"| DiffObjConfig
    ConfigMenu --> |"Updates"| AppConfig
    ConfigMenu --> |"Updates"| DiffObjConfig
    
    AppConfig --> |"Contains"| DiffObjConfig
    AppConfig --> |"References"| ObjectConfig
```

Sources: [objdiff-gui/src/app.rs:91-146](), [objdiff-gui/src/views/config.rs:161-339](), [objdiff-gui/src/views/config.rs:848-857]()

## Configuration Data Models

The configuration UI interacts with several core data structures that store user preferences and project settings.

### AppConfig

The `AppConfig` structure is the central repository for all application settings, containing:

- Project and object directory paths
- Build options (make command, build targets)
- Selected object information
- Watch patterns for file changes
- Architecture-specific diffing options

```mermaid
classDiagram
    class AppConfig {
        +version: u32
        +custom_make: Option~String~
        +custom_args: Option~Vec~String~~
        +selected_wsl_distro: Option~String~
        +project_dir: Option~PathBuf~
        +target_obj_dir: Option~PathBuf~
        +base_obj_dir: Option~PathBuf~
        +selected_obj: Option~ObjectConfig~
        +build_base: bool
        +build_target: bool
        +rebuild_on_changes: bool
        +auto_update_check: bool
        +watch_patterns: Vec~Glob~
        +recent_projects: Vec~String~
        +diff_obj_config: DiffObjConfig
    }

    class ObjectConfig {
        +name: String
        +target_path: Option~PathBuf~
        +base_path: Option~PathBuf~
        +reverse_fn_order: Option~bool~
        +complete: Option~bool~
        +hidden: bool
        +scratch: Option~ScratchConfig~
        +source_path: Option~PathBuf~
        +symbol_mappings: BTreeMap~String,String~
    }

    class DiffObjConfig {
        +function_reloc_diffs: FunctionRelocDiffs
        +space_between_args: bool
        +combine_data_sections: bool
        +x86_formatter: X86Formatter
        +mips_abi: MipsAbi
        +arm_arch_version: ArmArchVersion
        +arm_unified_syntax: bool
    }

    AppConfig --> "1" DiffObjConfig: contains
    AppConfig --> "0..1" ObjectConfig: references
```

Sources: [objdiff-gui/src/app.rs:191-246](), [objdiff-gui/src/app.rs:92-109]()

### ProjectConfig

The `ProjectConfig` structure represents the persisted project configuration file (objdiff.json/yaml) and contains:

- Build settings (custom make, args)
- Path configurations (target/base directories)
- Object unit definitions
- Watch patterns for file monitoring

When a project configuration file exists, it takes precedence over the application configuration for project-specific settings.

Sources: [objdiff-core/src/config/mod.rs:14-66]()

## Side Panel Configuration

The side panel provides quick access to updates and object selection:

### Updates Section

- Displays current and available version information
- Allows checking for updates manually
- Provides options for automatic or manual updating

### Object Selection

- Tree view of available objects in the project
- Filtering options based on name, status, or visibility
- Selection of which object to diff

```mermaid
flowchart TD
    subgraph "Side Panel Configuration"
        Updates["Updates Section"]
        Objects["Object Selection Tree"]
        Filters["Filter Controls"]
        
        Updates --> VersionCheck["Check For Updates"]
        Updates --> UpdateOptions["Update Methods"]
        
        Objects --> ObjectNodes["Object Tree Nodes"]
        Objects --> Selection["Object Selection"]
        
        Filters --> SearchFilter["Name Filter"]
        Filters --> StatusFilters["Status Filters"]
        Filters --> VisibilityFilter["Hidden Objects Toggle"]
    end
    
    VersionCheck --> JobQueue["JobQueue (CheckUpdate)"]
    UpdateOptions --> JobQueue
    Selection --> AppState["AppState.config.selected_obj"]
    ObjectNodes --> ProjectObjectNode["ProjectObjectNode Tree"]
```

The side panel configuration interface allows filtering objects based on multiple criteria:
- Text search filtering
- Visibility filters (show/hide objects marked as hidden)
- Status filters (diffable objects, incomplete objects)

It uses a tree-based view to organize objects by directory structure, with collapsible folders and object entries.

Sources: [objdiff-gui/src/views/config.rs:161-339](), [objdiff-gui/src/config.rs:8-12](), [objdiff-gui/src/app.rs:246-262]()

## Project Settings Window

The project settings window provides a dedicated interface for configuring core project properties:

### Project Directory Configuration

- Setting the root project directory
- Configuring target and base object directories
- Build options for both target and base objects

### Build Configuration

- Custom build command specification
- WSL integration options (on Windows)
- Build trigger options

### File Watching Configuration

- Toggle for automatic rebuilding on file changes
- File pattern configuration for what files to watch

```mermaid
flowchart TD
    subgraph "Project Settings Window"
        ProjectDir["Project Directory Config"]
        BuildConfig["Build Configuration"]
        WatchConfig["Watch Configuration"]
        
        ProjectDir --> RootDir["Root Project Directory"]
        ProjectDir --> TargetDir["Target Objects Directory"]
        ProjectDir --> BaseDir["Base Objects Directory"]
        
        BuildConfig --> BuildCommand["Custom Build Command"]
        BuildConfig --> WSLOptions["WSL Integration"]
        BuildConfig --> BuildToggles["Build Target/Base Options"]
        
        WatchConfig --> RebuildToggle["Rebuild on Changes"]
        WatchConfig --> Patterns["File Watch Patterns"]
    end
    
    RootDir --> LoadConfig["Load ProjectConfig"]
    TargetDir --> ObjConfig["Update ObjectConfig"]
    BaseDir --> ObjConfig
    BuildCommand --> ConfigUpdate["Update AppConfig"]
    WSLOptions --> ConfigUpdate
    BuildToggles --> ConfigUpdate
    RebuildToggle --> ConfigUpdate
    Patterns --> WatcherChange["Update File Watcher"]
```

The project settings window also provides contextual help for each option, explaining its purpose and impact on the diffing process.

Sources: [objdiff-gui/src/views/config.rs:544-846](), [objdiff-gui/src/views/config.rs:574-605](), [objdiff-gui/src/views/config.rs:779-845]()

## Architecture Settings Window

The architecture settings window allows configuration of CPU architecture-specific diffing behaviors:

### Architecture-Specific Options

Each supported architecture (MIPS, ARM, x86, etc.) has its own set of configurable options that control how assembly code is displayed and compared:

- **MIPS options**: ABI conventions, instruction categorization
- **ARM options**: Architecture version, register naming, syntax style
- **x86 options**: Instruction formatting styles
- **General options**: Relocation handling, formatting preferences

```mermaid
flowchart TD
    subgraph "Architecture Settings Window"
        ArchConfig["Architecture Config"]
        
        ArchConfig --> MIPSConfig["MIPS Settings"]
        ArchConfig --> ARMConfig["ARM Settings"]
        ArchConfig --> X86Config["x86 Settings"]
        ArchConfig --> GeneralConfig["General Settings"]
        
        MIPSConfig --> MIPSAbi["MIPS ABI"]
        MIPSConfig --> InstrCategory["Instruction Categories"]
        
        ARMConfig --> ARMVersion["Architecture Version"]
        ARMConfig --> ARMSyntax["Unified/Split Syntax"]
        ARMConfig --> RegisterNaming["Register Naming"]
        
        X86Config --> X86Formatter["Instruction Formatter"]
        
        GeneralConfig --> RelocDiffs["Relocation Differences"]
        GeneralConfig --> FormatOptions["Formatting Options"]
    end
    
    ArchConfig --> DiffObjConfig["Update DiffObjConfig"]
    DiffObjConfig --> QueueReload["Queue Reload"]
```

The architecture settings window organizes options into groups by architecture type, with each option providing contextual help explaining its purpose.

Sources: [objdiff-gui/src/views/config.rs:848-947](), [objdiff-gui/src/views/config.rs:927-947]()

## Configuration Workflow

The configuration UI integrates with several key workflows in the application:

```mermaid
sequenceDiagram
    participant User
    participant ConfigUI as "Configuration UI"
    participant AppState as "App State"
    participant FileSystem
    participant JobQueue
    
    User->>ConfigUI: Change setting
    ConfigUI->>AppState: Update configuration
    AppState->>AppState: Mark appropriate change flags
    
    alt Project settings changed
        AppState->>FileSystem: Load/Save project config
        AppState->>AppState: Update project objects
    else Build settings changed
        AppState->>AppState: Set queue_build flag
    else Watch settings changed
        AppState->>AppState: Set watcher_change flag
    else Arch settings changed
        AppState->>AppState: Set queue_reload flag
    end
    
    AppState->>JobQueue: Schedule necessary jobs
    JobQueue-->>User: UI updates with results
```

### Configuration Loading

When the application starts, it:
1. Loads saved application configuration from persistent storage
2. If a project directory is configured, attempts to load project configuration
3. Updates UI state to reflect the loaded configuration

### Configuration Changes

When a setting is changed:
1. The UI updates the appropriate state in the `AppState`
2. Change flags are set to trigger necessary actions
3. Actions like rebuilding, reloading objects, or updating the file watcher may be triggered

### Configuration Saving

Configuration is saved:
1. When the application closes (application settings)
2. When specific project settings are changed (project configuration file)

Sources: [objdiff-gui/src/app.rs:376-405](), [objdiff-gui/src/app.rs:798-806](), [objdiff-gui/src/config.rs:75-131]()

## Integration with Project Configuration Files

The configuration UI provides seamless integration with project configuration files:

### Loading Project Configuration

When a project directory is selected, the system:
1. Searches for configuration files (`objdiff.json`, `objdiff.yml`, etc.)
2. Parses the file if found and updates the application state
3. Disables UI controls for settings specified in the project file
4. Builds object trees based on the configuration

### Overriding UI Settings

When a project configuration file exists:
1. Certain UI controls are disabled to prevent conflicts
2. Disabled controls display a message explaining they're set by the config file
3. Settings from the file take precedence over application settings

### Saving Project Changes

When supported settings are changed through the UI:
1. The project configuration file is updated
2. File timestamps are checked to prevent overwriting external changes
3. Error handling provides feedback if saving fails

Sources: [objdiff-gui/src/views/config.rs:545-567](), [objdiff-gui/src/config.rs:75-131](), [objdiff-core/src/config/mod.rs:238-264]()

## Configuration UI State Management

The configuration UI maintains several state objects to track UI interaction:

### ConfigViewState

The `ConfigViewState` structure tracks:
- Update checking and results
- Running jobs
- Filter and search state
- File dialog state

### File Dialog Integration

The configuration UI includes file dialog integration for:
- Selecting project directories
- Choosing object directories
- Picking individual object files

```mermaid
classDiagram
    class ConfigViewState {
        +check_update: Option~CheckUpdateResult~
        +check_update_running: bool
        +queue_check_update: bool
        +update_running: bool
        +queue_update: Option~String~
        +build_running: bool
        +queue_build: bool
        +watch_pattern_text: String
        +object_search: String
        +filter_diffable: bool
        +filter_incomplete: bool
        +show_hidden: bool
        +file_dialog_state: FileDialogState
        +pre_update(jobs, state)
        +post_update(ctx, jobs, state)
    }

    class FileDialogState {
        +poll(): FileDialogResult
        +queue(dialog_fn, result_type)
    }

    class FileDialogResult {
        <<enumeration>>
        None
        ProjectDir
        TargetDir
        BaseDir
        Object
    }

    ConfigViewState --> "1" FileDialogState: contains
    FileDialogState --> FileDialogResult: produces
```

The UI state management handles asynchronous operations like file dialogs and update checking, ensuring the UI remains responsive during these operations.

Sources: [objdiff-gui/src/views/config.rs:34-51](), [objdiff-gui/src/views/config.rs:53-126]()

## Summary

The Configuration UI in objdiff provides a comprehensive interface for managing application, project, and architecture-specific settings. It seamlessly integrates with project configuration files while providing immediate feedback and contextual help for users.

Key features of the Configuration UI include:
- Project directory and build configuration
- Object selection and filtering
- Architecture-specific diffing options
- File watching for automatic rebuilds
- Update checking and management

This interface serves as the control center for configuring how objdiff operates, allowing users to customize the diffing experience to their specific needs and project requirements.

---

# Page: WebAssembly Interface

# WebAssembly Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objdiff-wasm/Cargo.toml](objdiff-wasm/Cargo.toml)
- [objdiff-wasm/package-lock.json](objdiff-wasm/package-lock.json)
- [objdiff-wasm/package.json](objdiff-wasm/package.json)
- [objdiff-wasm/src/api.rs](objdiff-wasm/src/api.rs)
- [objdiff-wasm/src/cabi_realloc.rs](objdiff-wasm/src/cabi_realloc.rs)
- [objdiff-wasm/wit/objdiff.wit](objdiff-wasm/wit/objdiff.wit)

</details>



This page documents the WebAssembly interface for objdiff, which enables the usage of objdiff's core functionality in web browsers. The interface allows web applications to parse, diff, and display object files without requiring a server-side component, leveraging WebAssembly to run the Rust-based diffing engine directly in the browser.

For information about the CLI interface, see [CLI Interface](#4.1). For details on the GUI interface, see [GUI Interface](#4.2).

## 1. Architecture Overview

The WebAssembly interface is implemented as a separate crate (`objdiff-wasm`) that compiles the core functionality of objdiff to WebAssembly, exposing a JavaScript API that web applications can consume.

```mermaid
flowchart TB
    subgraph "objdiff-wasm"
        WASM["WebAssembly Module"]
        WIT["WebAssembly Interface Types (WIT)"]
        API["API Implementation"]
        
        WIT --- API
        API --- WASM
    end
    
    subgraph "JavaScript Environment"
        JS["JavaScript Application"]
        JSBinding["Generated JavaScript Bindings"]
    end
    
    subgraph "objdiff-core"
        Core["Core Library"]
        DiffEngine["Diff Engine"]
        ObjParsing["Object Parsing"]
        Display["Display Functionality"]
    end
    
    WASM --> JSBinding
    JSBinding --> JS
    
    API --> Core
    Core --> DiffEngine
    Core --> ObjParsing
    Core --> Display
```

Sources: [objdiff-wasm/Cargo.toml:15-31](), [objdiff-wasm/package.json:1-32]()

## 2. Interface Definition

The WebAssembly interface is defined using the WebAssembly Interface Types (WIT) format, which provides a language-agnostic way to describe the module's API. The interface is organized into two main components: `diff` and `display`.

### 2.1 WIT Interface

The WIT definition specifies all the types, resources, and functions exported by the module:

```mermaid
classDiagram
    class "api" {
        <<world>>
        +init(level: logging.level)
        +version() string
    }
    
    class "diff" {
        <<interface>>
        +run_diff(left, right, config) DiffResult
    }
    
    class "display" {
        <<interface>>
        +display_sections(diff, filter, config) list~SectionDisplay~
        +display_symbol(diff, symbol) SymbolDisplay
        +display_instruction_row(diff, symbol, row_index, config) InstructionDiffRow
        +symbol_context(diff, symbol) list~ContextItem~
        +instruction_context(diff, symbol, row_index, config) list~ContextItem~
        +symbol_hover(diff, symbol) list~HoverItem~
        +instruction_hover(diff, symbol, row_index, config) list~HoverItem~
    }
    
    class "diff-config" {
        <<resource>>
        +constructor()
        +set_property(id, value) result
        +get_property(id) result
    }
    
    class "object" {
        <<resource>>
        +parse(data, config) result~object~
        +hash() u64
    }
    
    class "object-diff" {
        <<resource>>
        +find_symbol(name, section_name) option~u32~
    }
    
    api --> diff : exports
    api --> display : exports
    diff --> "diff-config" : defines
    diff --> "object" : defines
    diff --> "object-diff" : defines
```

Sources: [objdiff-wasm/wit/objdiff.wit:1-279]()

### 2.2 Resource Types

The interface defines several resource types that are managed by the WebAssembly module:

| Resource | Description |
|----------|-------------|
| `diff-config` | Configuration for the diffing process |
| `object` | Represents a parsed object file |
| `object-diff` | Contains the diff results for an object file |

Sources: [objdiff-wasm/wit/objdiff.wit:6-32]()

### 2.3 Core Data Types

The interface also defines various data types for transferring information between JavaScript and Rust:

| Type | Description |
|------|-------------|
| `section-display` | Information about a section and its symbols |
| `symbol-display` | Detailed information about a symbol |
| `instruction-diff-row` | Represents a row in the instruction diff view |
| `diff-text-segment` | A segment of text with color and padding information |
| `context-item` | An item in the context menu |
| `hover-item` | An item in the hover popup |

Sources: [objdiff-wasm/wit/objdiff.wit:71-225]()

## 3. Implementation

The WebAssembly interface is implemented in Rust and compiled to WebAssembly using the component model.

### 3.1 API Implementation

The Rust implementation of the interface maps WIT types to their Rust equivalents and implements the required functionality:

```mermaid
flowchart TD
    subgraph "API Implementation"
        Component["Component"]
        ResourceObject["ResourceObject"]
        ResourceObjectDiff["ResourceObjectDiff"]
        ResourceDiffConfig["ResourceDiffConfig"]
        ObjectCache["ObjectCache"]
    end
    
    subgraph "WIT Bindings"
        GuestDiff["GuestDiff Trait"]
        GuestDisplay["GuestDisplay Trait"]
        GuestObject["GuestObject Trait"]
        GuestObjectDiff["GuestObjectDiff Trait"]
        GuestDiffConfig["GuestDiffConfig Trait"]
    end
    
    Component --> GuestDiff : implements
    Component --> GuestDisplay : implements
    ResourceObject --> GuestObject : implements
    ResourceObjectDiff --> GuestObjectDiff : implements
    ResourceDiffConfig --> GuestDiffConfig : implements
    
    GuestDiff --- ResourceObject
    GuestDiff --- ResourceObjectDiff
    GuestDiff --- ResourceDiffConfig
    
    ResourceObject --- ObjectCache : uses
```

Sources: [objdiff-wasm/src/api.rs:38-601]()

### 3.2 Resource Management

The implementation manages resources carefully to ensure memory efficiency:

1. **Object Caching**: Parsed objects are cached to avoid re-parsing the same data.
2. **Reference Counting**: Objects are wrapped in `Rc` (Reference Counted) pointers to avoid unnecessary duplication.
3. **Memory Reallocation**: A custom memory allocator is used for efficient memory management in the WebAssembly environment.

Sources: [objdiff-wasm/src/api.rs:454-496](), [objdiff-wasm/src/cabi_realloc.rs:1-72]()

## 4. JavaScript API

The JavaScript API is generated from the WIT definitions and provides a clean interface for web applications to use.

### 4.1 Core API Functions

```mermaid
flowchart LR
    subgraph "JavaScript API"
        Init["init(level)"]
        Version["version()"]
        Parse["object.parse(data, config)"]
        RunDiff["run_diff(left, right, config)"]
        DisplaySections["display_sections(diff, filter, config)"]
        DisplaySymbol["display_symbol(diff, symbol)"]
        DisplayInstructionRow["display_instruction_row(diff, symbol, rowIndex, config)"]
    end
    
    Client["Web Client"] --> Init
    Client --> Version
    Client --> Parse
    Client --> RunDiff
    Client --> DisplaySections
    Client --> DisplaySymbol
    Client --> DisplayInstructionRow
```

Sources: [objdiff-wasm/wit/objdiff.wit:270-279](), [objdiff-wasm/wit/objdiff.wit:39-44](), [objdiff-wasm/wit/objdiff.wit:227-267]()

### 4.2 Diffing Workflow

The typical workflow for using the WebAssembly interface involves the following steps:

1. **Initialize**: Call `init()` to set up the WebAssembly module.
2. **Create Configuration**: Create and configure a `diff-config` resource.
3. **Parse Objects**: Use `object.parse()` to load and parse object files.
4. **Run Diff**: Call `run_diff()` to compare the objects.
5. **Display Results**: Use the display functions to visualize the diff results.

```mermaid
sequenceDiagram
    participant Client as "JavaScript Client"
    participant WASM as "WebAssembly Module"
    participant Core as "objdiff-core"
    
    Client->>WASM: init(logLevel)
    Client->>WASM: const config = new DiffConfig()
    Client->>WASM: config.setProperty("arch", "mips")
    
    Client->>WASM: const leftObj = object.parse(leftData, config)
    WASM->>Core: parse object file
    Core-->>WASM: parsed object
    WASM-->>Client: object resource
    
    Client->>WASM: const rightObj = object.parse(rightData, config)
    WASM->>Core: parse object file
    Core-->>WASM: parsed object
    WASM-->>Client: object resource
    
    Client->>WASM: const result = runDiff(leftObj, rightObj, config)
    WASM->>Core: diff_objs(left, right, config)
    Core-->>WASM: diff result
    WASM-->>Client: DiffResult
    
    Client->>WASM: const sections = displaySections(result.left, filter, displayConfig)
    WASM->>Core: display_sections(...)
    Core-->>WASM: section data
    WASM-->>Client: array of SectionDisplay
    
    Client->>WASM: const symbol = displaySymbol(result.left, sections[0].symbols[0])
    WASM->>Core: get symbol details
    Core-->>WASM: symbol data
    WASM-->>Client: SymbolDisplay
    
    Client->>WASM: const row = displayInstructionRow(result.left, sections[0].symbols[0], 0, config)
    WASM->>Core: get instruction row
    Core-->>WASM: instruction data
    WASM-->>Client: InstructionDiffRow
```

Sources: [objdiff-wasm/src/api.rs:53-87](), [objdiff-wasm/src/api.rs:108-148](), [objdiff-wasm/src/api.rs:149-184](), [objdiff-wasm/src/api.rs:185-217]()

## 5. Build Process

The WebAssembly module is built using a combination of Rust's WebAssembly target and specialized tooling for the component model.

### 5.1 Build Steps

1. **Compile to WebAssembly**: The Rust code is compiled to WebAssembly using the `wasm32-wasip2` target.
2. **Transpile**: The JCO (JavaScript Component Orchestrator) tool is used to convert the WebAssembly module to a component and generate JavaScript bindings.
3. **Package**: The resulting JavaScript and WebAssembly files are packaged for distribution.

```mermaid
flowchart TD
    RustCode["Rust Source Code"] --> |"cargo build"| WasmModule["Raw WASM Module"]
    WasmModule --> |"jco transpile"| WasmComponent["WASM Component"]
    WasmComponent --> |"rslib build"| JSBindings["JavaScript Bindings"]
    JSBindings --> NPMPackage["NPM Package"]
```

Sources: [objdiff-wasm/package.json:20-25](), [objdiff-wasm/Cargo.toml:16-40]()

### 5.2 Dependencies

The WebAssembly interface has several key dependencies:

| Dependency | Purpose |
|------------|---------|
| `wit-bindgen` | Generates Rust code from WIT definitions |
| `talc` | Provides memory allocation support for WebAssembly |
| `jco` | Transpiles WebAssembly to the component model |
| `rslib` | Builds TypeScript definitions and bundles the package |
| `xxhash-rust` | Used for object hashing and caching |

Sources: [objdiff-wasm/Cargo.toml:23-40](), [objdiff-wasm/package.json:26-30]()

## 6. Practical Considerations

### 6.1 Performance Optimizations

The WebAssembly interface includes several optimizations to ensure good performance in the browser:

1. **Object Caching**: Parsed objects are cached by hash to avoid redundant parsing.
2. **Lazy Loading**: Display functions only load the data that is needed for the current view.
3. **Memory Management**: Custom allocation strategies are used to minimize memory usage.

Sources: [objdiff-wasm/src/api.rs:454-496](), [objdiff-wasm/src/cabi_realloc.rs:35-72]()

### 6.2 Limitations

The WebAssembly interface has some limitations compared to the native interfaces:

1. **Memory Constraints**: Browser memory limits can restrict the size of object files that can be processed.
2. **Performance Overhead**: The WebAssembly runtime adds some overhead compared to native execution.
3. **Feature Parity**: Some advanced features may be limited in the WebAssembly version.

Sources: [objdiff-wasm/src/cabi_realloc.rs:1-14](), [objdiff-wasm/Cargo.toml:19-21]()

## 7. Integration Example

Here's a simplified example of how to integrate the objdiff WebAssembly module into a web application:

```javascript
// Import the objdiff module
import * as objdiff from 'objdiff-wasm';

// Initialize the module with desired log level
objdiff.init(objdiff.logging.Level.Info);

// Create a configuration
const config = new objdiff.diff.DiffConfig();
config.setProperty('arch', 'mips');
config.setProperty('endian', 'big');

// Parse object files
const leftObj = await objdiff.diff.Object.parse(leftFileData, config);
const rightObj = await objdiff.diff.Object.parse(rightFileData, config);

// Run diff
const result = await objdiff.diff.runDiff(leftObj, rightObj, config);

// Display sections
const displayConfig = {
  showHiddenSymbols: false,
  showMappedSymbols: true,
  reverseFnOrder: false
};

const filter = {
  regex: null,
  mapping: null
};

const sections = objdiff.display.displaySections(result.left, filter, displayConfig);

// Display a symbol
const symbolDisplay = objdiff.display.displaySymbol(result.left, sections[0].symbols[0]);

// Display instruction rows
for (let i = 0; i < symbolDisplay.rowCount; i++) {
  const row = objdiff.display.displayInstructionRow(
    result.left,
    sections[0].symbols[0],
    i,
    config
  );
  
  // Process and display the instruction row...
}
```

Sources: [objdiff-wasm/wit/objdiff.wit:227-267](), [objdiff-wasm/src/api.rs:53-87]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [README.md](README.md)
- [objdiff-cli/src/cmd/diff.rs](objdiff-cli/src/cmd/diff.rs)
- [objdiff-cli/src/cmd/report.rs](objdiff-cli/src/cmd/report.rs)
- [objdiff-core/README.md](objdiff-core/README.md)
- [objdiff-core/src/diff/display.rs](objdiff-core/src/diff/display.rs)

</details>



This guide explains how to effectively use objdiff for comparing object files in decompilation projects. It covers basic and advanced usage patterns for both the CLI and GUI interfaces. For project configuration details, see [Project Configuration](#5.1), and for specific workflow examples, see [Workflow Examples](#5.2).

## Basic Usage Concepts

objdiff is designed to compare two versions of an object file:

1. **Target object** (expected/reference) - typically from an assembly build or original binary
2. **Base object** (actual/current) - built from your source code

This comparison helps you determine how closely your decompiled code matches the original binary.

```mermaid
flowchart LR
    subgraph "Input"
        Target["Target Object\n(Expected result)"]
        Base["Base Object\n(Current source code)"]
    end
    
    subgraph "objdiff"
        Diff["Diffing Engine"]
    end
    
    subgraph "Output"
        Results["Diff Results\n- Function matches\n- Data matches\n- Match percentages"]
    end
    
    Target --> Diff
    Base --> Diff
    Diff --> Results
```

Sources: [README.md:52-67]()

## Command-Line Interface

The CLI offers two main commands: `diff` and `report`.

### Diff Command

The `diff` command compares two object files and can operate in two modes:

1. **Interactive mode**: Launches a terminal UI for exploring differences
2. **One-shot mode**: Generates a JSON/Protobuf output file

Basic syntax:

```
objdiff-cli diff [OPTIONS] [SYMBOL]
```

Key options:

- `-1, --target <PATH>`: Path to target (expected) object
- `-2, --base <PATH>`: Path to base (actual) object
- `-p, --project <PATH>`: Project directory containing objdiff.json
- `-u, --unit <NAME>`: Unit name within project
- `-o, --output <PATH>`: Output file for one-shot mode (use "-" for stdout)
- `-f, --format <FORMAT>`: Output format (json, json-pretty, proto)
- `-c, --config <KEY=VALUE>`: Configuration property
- `-m, --mapping <TARGET=BASE>`: Symbol mapping

Example (interactive mode):
```
objdiff-cli diff -1 build/asm/MetroTRK/mslsupp.o -2 build/src/MetroTRK/mslsupp.o __init_uart
```

Example (one-shot mode):
```
objdiff-cli diff -1 build/asm/MetroTRK/mslsupp.o -2 build/src/MetroTRK/mslsupp.o -o diff.json __init_uart
```

Sources: [objdiff-cli/src/cmd/diff.rs:24-87](), [objdiff-cli/src/cmd/diff.rs:89-178]()

### Report Command

The `report` command generates progress reports for a project:

```
objdiff-cli report generate [OPTIONS]
objdiff-cli report changes [OPTIONS] <PREVIOUS> <CURRENT>
```

Key options for `generate`:
- `-p, --project <PATH>`: Project directory
- `-o, --output <PATH>`: Output file
- `-d, --deduplicate`: Deduplicate global and weak symbols
- `-f, --format <FORMAT>`: Output format (json, json-pretty, proto)

Key options for `changes`:
- `<PREVIOUS>`: Previous report file
- `<CURRENT>`: Current report file
- `-o, --output <PATH>`: Output file
- `-f, --format <FORMAT>`: Output format

Example (generate):
```
objdiff-cli report generate -p ~/my-project -o report.json
```

Example (changes):
```
objdiff-cli report changes previous-report.json current-report.json -o changes.json
```

Sources: [objdiff-cli/src/cmd/report.rs:24-76](), [objdiff-cli/src/cmd/report.rs:78-157]()

## Graphical User Interface

The GUI provides a more user-friendly interface for navigating diffs. Launch it by running `objdiff` without command-line arguments. You'll then need to open a project or select object files to compare.

```mermaid
flowchart TD
    Start["Start objdiff GUI"] --> OpenProject["Open Project\n(objdiff.json)"]
    Start --> SelectFiles["Select Target and Base Files"]
    
    OpenProject --> ViewSymbols["View Symbol List"]
    SelectFiles --> ViewSymbols
    
    ViewSymbols --> SelectSymbol["Select Symbol to Diff"]
    SelectSymbol --> FunctionDiff["Function Diff View"]
    
    FunctionDiff --> Highlighting["Highlight Arguments/\nRegisters/Values"]
    FunctionDiff --> Navigation["Navigate to Other Functions"]
    FunctionDiff --> Search["Search for Symbols"]

    subgraph "Project Workflow"
        Rebuild["Automatic Rebuild\non Source Changes"]
        Rebuild --> RefreshDiff["Refresh Diff"]
        RefreshDiff --> FunctionDiff
    end
```

Sources: [README.md:9-16](), [README.md:68-71]()

## Understanding Diff Results

When comparing objects, objdiff analyzes:

1. **Symbols**: Functions and data symbols are compared for matching
2. **Code**: Assembly instructions are compared for exact/fuzzy matching
3. **Data**: Data sections are compared for exact matching

The diff display shows:

- Line numbers (if available)
- Instruction addresses
- Assembly opcodes and arguments
- Highlighting for mismatches
- Color coding for inserted/deleted/replaced content
- Branch indicators

### Diff Color Coding

In the output:
- Normal: Matching content
- Red: Deleted content (in target but not base)
- Green: Inserted content (in base but not target)
- Blue: Replaced content (different between target and base)

Sources: [objdiff-core/src/diff/display.rs:22-44](), [objdiff-core/src/diff/display.rs:45-56]()

## Diffing Modes and Configuration

objdiff offers several configuration options to customize how diffs are displayed and analyzed:

### Common Configuration Options

You can pass these options using the `-c` flag or in `objdiff.json`:

- `separator`: Character to use between instruction operands
- `combine_data_sections`: Combine data sections with the same name
- `combine_text_sections`: Combine text sections with the same name
- `ppc_calculate_pool_relocations`: Calculate pool relocations (PPC)
- `function_reloc_diffs`: How to handle relocations in functions

```
objdiff-cli diff -c separator="," -c combine_data_sections=false ...
```

Sources: [objdiff-cli/src/cmd/diff.rs:181-195](), [objdiff-cli/src/cmd/report.rs:85-93]()

## Interactive Mode Navigation

In interactive mode (TUI), objdiff provides:

- Function name and overall match percentage
- Side-by-side assembly comparison
- Highlighting of differences
- Navigation between functions
- Ability to search for symbols
- Context menus with additional information

The typical interaction flow is:

1. Navigate to a function in the symbol list
2. View the function diff
3. Examine differences between implementation
4. Make changes to source code
5. Rebuild (automatic if using watch patterns)
6. View updated diff

### Keyboard Shortcuts

- Arrow keys: Navigate function list/diff view
- Enter: Select item
- `/`: Search
- F5: Reload/rebuild
- Esc: Go back/exit

Sources: [objdiff-cli/src/cmd/diff.rs:354-453]()

## Generating Reports

For tracking progress, objdiff can generate reports showing:

1. Match percentages for each function
2. Overall project completion status
3. Data section matches
4. Comparison between reports to track changes

Reports can be used to:
- Track decompilation progress over time
- Identify functions that need work
- Generate statistics for project status

```mermaid
flowchart LR
    subgraph "Project"
        Objects["Object Files"]
    end
    
    subgraph "objdiff"
        ReportGenerator["Report Generator"]
    end
    
    subgraph "Output"
        ReportFile["Report File\n- Per-function metrics\n- Overall completion\n- Data metrics"]
    end
    
    Objects --> ReportGenerator
    ReportGenerator --> ReportFile
    
    OldReport["Previous Report"] --> ChangeDetector["Change Detector"]
    ReportFile --> ChangeDetector
    ChangeDetector --> ChangeReport["Change Report\n- Added functions\n- Removed functions\n- Modified functions"]
```

Sources: [objdiff-cli/src/cmd/report.rs:157-311](), [objdiff-cli/src/cmd/report.rs:312-440]()

## Practical Workflow

A typical decompilation workflow with objdiff:

1. **Setup**: Configure objdiff.json with object paths and build settings
2. **Initial Comparison**: Compare original object with current implementation
3. **Iterative Development**:
   - Edit source code
   - objdiff automatically rebuilds on file changes
   - View updated diff in real-time
4. **Progress Tracking**: Generate reports periodically

### Automatic Rebuilding

objdiff can watch source files for changes and automatically trigger rebuilds:

```
# Example trigger sequence
1. Edit source file (e.g., mslsupp.c)
2. Save file
3. objdiff detects change in watched file
4. objdiff executes: make build/src/MetroTRK/mslsupp.o
5. objdiff reloads the diff
```

Sources: [objdiff-cli/src/cmd/diff.rs:354-395](), [README.md:133-142]()

## Cross-Platform Support

objdiff works on multiple platforms:

- Windows
- Linux
- macOS

And supports multiple CPU architectures:

- ARM (GBA, DS, 3DS)
- ARM64 (Switch)
- MIPS (N64, PS1, PS2, PSP)
- PowerPC (GameCube, Wii)
- SuperH (Saturn, Dreamcast)
- x86 (COFF only)

Sources: [.github/workflows/build.yaml:97-143](), [README.md:17-25]()

## Output Formats

When using one-shot mode or the report command, objdiff can output in various formats:

- **JSON**: Compact JSON output
- **JSON-pretty**: Formatted JSON for readability
- **Protobuf**: Binary protocol buffer format

These formats are useful for:
- Integration with other tools
- Saving diff results for later analysis
- Automating decompilation workflows

Sources: [objdiff-cli/src/cmd/diff.rs:196-221](), [objdiff-cli/src/cmd/report.rs:154-156]()

## Conclusion

objdiff provides powerful tools for comparing object files, which is essential for decompilation projects. By leveraging the approaches detailed in this guide, you can efficiently track your progress, identify differences between your implementation and the target, and streamline your decompilation workflow.

For more detailed information on configuring objdiff projects, see [Project Configuration](#5.1), and for specific decompilation workflow examples, refer to [Workflow Examples](#5.2).

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [README.md](README.md)
- [objdiff-core/README.md](objdiff-core/README.md)
- [objdiff-core/src/config/mod.rs](objdiff-core/src/config/mod.rs)
- [objdiff-gui/src/app_config.rs](objdiff-gui/src/app_config.rs)
- [objdiff-gui/src/config.rs](objdiff-gui/src/config.rs)

</details>



This document explains how to configure objdiff projects to manage and track decompilation progress. Project configuration enables objdiff to locate, build, and compare object files automatically, providing a streamlined workflow for decompilation projects.

## Configuration File Overview

While objdiff can be used without a configuration file (with most settings specified through the user interface), adding an `objdiff.json` configuration file to your project root directory allows for advanced automation and project-wide settings.

```mermaid
flowchart TD
    subgraph "Project Directory"
        ConfigFile["objdiff.json"]
        SourceCode["Source Files (.c, .cpp, .h)"]
        AsmCode["Assembly Files (.s, .asm)"]
        BuildSystem["Build System (Makefile, Ninja)"]
    end
    
    ConfigFile --> |"Defines"| BuildSettings["Build Settings"]
    ConfigFile --> |"Defines"| WatchPatterns["File Watch Patterns"]
    ConfigFile --> |"Defines"| ObjectList["Object List"]
    
    BuildSettings --> |"Configures"| BuildCommand["Build Command"]
    BuildCommand --> |"Builds"| ObjectFiles["Object Files (.o)"]
    
    WatchPatterns --> |"Monitors"| SourceCode
    WatchPatterns --> |"Monitors"| AsmCode
    
    ObjectList --> |"Specifies"| DiffPairs["Target/Base Object Pairs"]
    DiffPairs --> |"Used for"| Comparison["Object Comparison"]
    
    SourceCode --> |"Compiled to"| ObjectFiles
    AsmCode --> |"Assembled to"| ObjectFiles
    BuildSystem --> |"Manages"| ObjectFiles
```

Sources: [README.md:73-143](), [objdiff-core/src/config/mod.rs:14-20]()

## Configuration File Location

The objdiff configuration file must be located in the root project directory. It can be named:

- `objdiff.json` (Recommended)
- `objdiff.yml`
- `objdiff.yaml`

For projects using generators or configuration scripts, it's recommended to generate the objdiff configuration file as part of the build setup. You can add `objdiff.json` to your `.gitignore` file to prevent it from being committed to your repository.

Sources: [README.md:75-79](), [objdiff-core/src/config/mod.rs:191]()

## Core Configuration Structure

The `ProjectConfig` structure defines the top-level configuration for an objdiff project:

```mermaid
classDiagram
    class ProjectConfig {
        min_version: Optional~String~
        custom_make: Optional~String~
        custom_args: Optional~Vec~String~~
        target_dir: Optional~Utf8UnixPathBuf~
        base_dir: Optional~Utf8UnixPathBuf~
        build_base: Optional~bool~
        build_target: Optional~bool~
        watch_patterns: Optional~Vec~String~~
        units: Optional~Vec~ProjectObject~~
        progress_categories: Optional~Vec~ProjectProgressCategory~~
    }
    
    class ProjectObject {
        name: Optional~String~
        path: Optional~Utf8UnixPathBuf~
        target_path: Optional~Utf8UnixPathBuf~
        base_path: Optional~Utf8UnixPathBuf~
        scratch: Optional~ScratchConfig~
        metadata: Optional~ProjectObjectMetadata~
        symbol_mappings: Optional~BTreeMap~String,String~~
    }
    
    class ProjectObjectMetadata {
        complete: Optional~bool~
        reverse_fn_order: Optional~bool~
        source_path: Optional~Utf8UnixPathBuf~
        progress_categories: Optional~Vec~String~~
        auto_generated: Optional~bool~
    }
    
    class ProjectProgressCategory {
        id: String
        name: String
    }
    
    class ScratchConfig {
        platform: Optional~String~
        compiler: Optional~String~
        c_flags: Optional~String~
        ctx_path: Optional~Utf8UnixPathBuf~
        build_ctx: Optional~bool~
        preset_id: Optional~u32~
    }
    
    ProjectConfig "1" --> "*" ProjectObject: contains
    ProjectConfig "1" --> "*" ProjectProgressCategory: defines
    ProjectObject "1" --> "0..1" ProjectObjectMetadata: has
    ProjectObject "1" --> "0..1" ScratchConfig: configures
```

Sources: [objdiff-core/src/config/mod.rs:14-132]()

## Build System Configuration

### Custom Build Commands

By default, objdiff uses `make` to build objects. You can customize the build system with:

| Configuration | Description |
|---------------|-------------|
| `custom_make` | Specifies alternative build tool (e.g., `ninja`) |
| `custom_args` | Additional arguments to pass to the build command |

When building an object, objdiff will execute:
```
[custom_make] [custom_args] path/to/object.o
```

### Build Behavior

Control when objects are rebuilt:

| Configuration | Default | Description |
|---------------|---------|-------------|
| `build_base`  | `true`  | Whether to build base objects before diffing |
| `build_target`| `false` | Whether to build target objects before diffing |

Target objects are typically pre-built assembly objects that should match your decompiled code. Base objects are built from your source code.

Sources: [README.md:124-138](), [objdiff-core/src/config/mod.rs:19-36]()

## File Watching

The `watch_patterns` configuration defines which file types to monitor for changes. When files matching these patterns change, objdiff automatically rebuilds and re-compares the objects.

Default watch patterns include:
```
*.c, *.cp, *.cpp, *.cxx, *.h, *.hp, *.hpp, *.hxx, *.s, *.S, *.asm, 
*.inc, *.py, *.yml, *.txt, *.json
```

You can customize these patterns in your configuration file:

```json
"watch_patterns": [
  "*.c",
  "*.h",
  "*.s",
  "*.inc"
]
```

The watch patterns use [globset syntax](https://docs.rs/globset/latest/globset/#syntax).

Sources: [README.md:139-142](), [objdiff-core/src/config/mod.rs:38-70](), [objdiff-core/src/config/mod.rs:193-200]()

## Unit Configuration

The `units` array defines the object files to compare. Each entry in the array represents a comparison between a target (expected) object and a base (actual) object.

### Essential Unit Properties

| Property | Description |
|----------|-------------|
| `name` | Display name for the object in the UI (optional, defaults to path) |
| `target_path` | Path to the "target" or "expected" object from project root |
| `base_path` | Path to the "base" or "actual" object from project root |

### Unit Metadata

Each unit can have additional metadata properties:

| Metadata Property | Description |
|-------------------|-------------|
| `auto_generated` | If `true`, hides the object from the UI list but includes it in reports |
| `complete` | Marks the object as "complete" (`true`) or "incomplete" (`false`) |
| `source_path` | Path to the source file associated with this object |
| `progress_categories` | List of category IDs that this object belongs to |
| `reverse_fn_order` | If `true`, displays functions in reverse order in the UI |

### Symbol Mappings

The `symbol_mappings` property allows you to define custom mappings between symbols in the target and base objects:

```json
"symbol_mappings": {
  "target_symbol_name": "base_symbol_name"
}
```

Sources: [README.md:144-157](), [objdiff-core/src/config/mod.rs:74-169]()

## Progress Tracking

The `progress_categories` array allows you to define categories for tracking decompilation progress:

```json
"progress_categories": [
  {
    "id": "graphics",
    "name": "Graphics Subsystem"
  },
  {
    "id": "audio",
    "name": "Audio Engine"
  }
]
```

Each object can be assigned to one or more categories in its metadata:

```json
"metadata": {
  "progress_categories": ["graphics", "audio"]
}
```

Sources: [objdiff-core/src/config/mod.rs:45-60](), [objdiff-core/src/config/mod.rs:126-131]()

## Complete Configuration Example

Here's a complete example of an `objdiff.json` file:

```json
{
  "$schema": "https://raw.githubusercontent.com/encounter/objdiff/main/config.schema.json",
  "min_version": "0.1.0",
  "custom_make": "ninja",
  "custom_args": ["-d", "keeprsp"],
  "build_target": false,
  "build_base": true,
  "watch_patterns": [
    "*.c", "*.h", "*.s", "*.inc", "*.py"
  ],
  "progress_categories": [
    {
      "id": "core",
      "name": "Core System"
    },
    {
      "id": "graphics",
      "name": "Graphics Engine"
    }
  ],
  "units": [
    {
      "name": "Core/Memory Manager",
      "target_path": "build/asm/Core/MemoryMgr.o",
      "base_path": "build/src/Core/MemoryMgr.o",
      "metadata": {
        "complete": true,
        "progress_categories": ["core"]
      }
    },
    {
      "name": "Graphics/Renderer",
      "target_path": "build/asm/Graphics/Renderer.o", 
      "base_path": "build/src/Graphics/Renderer.o",
      "metadata": {
        "complete": false,
        "progress_categories": ["graphics"],
        "source_path": "src/Graphics/Renderer.c"
      },
      "symbol_mappings": {
        "render_frame": "gfx_render_frame"
      }
    }
  ]
}
```

Sources: [README.md:81-117]()

## Configuration Loading Process

When you open a project in objdiff, it searches for a configuration file in the following sequence:

```mermaid
flowchart TD
    Start["Open Project"] --> FindConfig["Check for config files in project root"]
    FindConfig --> CheckJSON["Check for objdiff.json"]
    FindConfig --> CheckYML["Check for objdiff.yml"]
    FindConfig --> CheckYAML["Check for objdiff.yaml"]
    
    CheckJSON --> FileFound{Found?}
    CheckYML --> FileFound
    CheckYAML --> FileFound
    
    FileFound -->|Yes| LoadConfig["Load configuration file"]
    FileFound -->|No| DefaultConfig["Use default configuration"]
    
    LoadConfig --> ValidVersion{Valid version?}
    ValidVersion -->|Yes| ApplyConfig["Apply configuration"]
    ValidVersion -->|No| VersionError["Display version error"]
    
    DefaultConfig --> UseDefaults["Use UI settings"]
    
    ApplyConfig --> BuildObjectList["Build object list"]
    BuildObjectList --> WatchFiles["Set up file watchers"]
    WatchFiles --> Ready["Ready for diffing"]
    
    UseDefaults --> Ready
```

Sources: [objdiff-core/src/config/mod.rs:209-236](), [objdiff-gui/src/config.rs:75-131]()

## GUI Configuration Integration

In the graphical interface, the configuration file is used to:

1. Set the build system settings (`custom_make`, `custom_args`)
2. Configure object directories (`target_dir`, `base_dir`)
3. Set build behavior (`build_base`, `build_target`)
4. Define file watch patterns
5. Build the object hierarchy displayed in the sidebar

The GUI represents object hierarchy in a tree structure based on the unit names, automatically organizing them into directories for easier navigation.

Sources: [objdiff-gui/src/config.rs:8-73](), [objdiff-gui/src/app_config.rs:16-399]()

## Versioning and Compatibility

The `min_version` field in the configuration file specifies the minimum objdiff version required to use the configuration. This prevents compatibility issues when using advanced features with older versions of the tool.

Sources: [objdiff-core/src/config/mod.rs:17-18](), [objdiff-core/src/config/mod.rs:266-278]()

By properly configuring your project, you can maximize objdiff's ability to streamline your decompilation workflow, automatically tracking progress and facilitating easy comparison between target and base objects.

---

# Page: Workflow Examples

# Workflow Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [README.md](README.md)
- [objdiff-core/README.md](objdiff-core/README.md)
- [objdiff-gui/src/app.rs](objdiff-gui/src/app.rs)
- [objdiff-gui/src/views/config.rs](objdiff-gui/src/views/config.rs)

</details>



This page provides practical examples of common objdiff workflows for decompilation projects. It demonstrates how to set up and use objdiff effectively in various scenarios. For information about configuring projects, see [Project Configuration](#5.1).

## Common Workflow Concepts

Before diving into specific examples, let's establish the fundamental concepts that apply to all objdiff workflows:

```mermaid
flowchart TD
    Start["Start objdiff"]
    ProjectSetup["Set Up Project"]
    ConfigureObj["Configure Object Files"]
    BuildObj["Build Objects"]
    DiffResults["View Diff Results"]
    Iterate["Iterative Improvements"]
    
    Start --> ProjectSetup
    ProjectSetup --> ConfigureObj
    ConfigureObj --> BuildObj
    BuildObj --> DiffResults
    DiffResults --> Iterate
    Iterate -->|"Make code changes"| BuildObj
```

In all workflows, objdiff compares two versions of object files:
- **Target Objects**: The "expected" or "reference" objects, typically assembled or officially built
- **Base Objects**: The objects built from your source code (the "actual" result)

The goal is to make your base objects match the target objects as closely as possible.

Sources: [README.md:52-71]()

## Basic GUI Workflow

The simplest way to use objdiff is through its GUI interface:

```mermaid
flowchart LR
    subgraph "Input"
        ProjectDir["Project Directory"]
        TargetDir["Target Build Directory"]
        BaseDir["Base Build Directory"]
        ObjFile["Object File Selection"]
    end
    
    subgraph "Process"
        Config["Configure Build Options"]
        Build["Build Objects"]
        Compare["Compare Objects"]
    end
    
    subgraph "Output"
        SymbolList["Symbol List View"]
        FunctionDiff["Function Diff View"]
        DataDiff["Data Diff View"]
    end
    
    ProjectDir --> Config
    TargetDir --> Config
    BaseDir --> Config
    Config --> ObjFile
    ObjFile --> Build
    Build --> Compare
    Compare --> SymbolList
    SymbolList --> FunctionDiff
    SymbolList --> DataDiff
```

### Step-by-Step Example:

1. **Launch objdiff GUI**: Start the objdiff application
2. **Set project directory**: Open File → Project or use File → Recent Projects 
3. **Configure build directories**:
   - Set the Target build directory (contains reference objects)
   - Set the Base build directory (contains your compiled objects)
4. **Select an object to compare**: Choose from the objects list in the sidebar
5. **Review differences**: The main panel shows differences between functions
6. **Make changes to your code**: Edit your source files to match the target
7. **Automatic rebuild**: When files change, objdiff rebuilds and updates the diff

Sources: [objdiff-gui/src/app.rs:662-786](), [README.md:52-71]()

## Project Configuration Workflow

For more complex projects, you can create an `objdiff.json` configuration file to streamline your workflow:

```mermaid
flowchart TD
    CreateConfig["Create objdiff.json"]
    DefineUnits["Define Units (Objects)"]
    ConfigBuild["Configure Build Settings"]
    SetWatchPatterns["Set Watch Patterns"]
    LaunchObj["Launch objdiff"]
    AutoConfig["Auto-loaded Configuration"]
    WorkWithObjects["Work with Objects"]
    
    CreateConfig --> DefineUnits
    DefineUnits --> ConfigBuild
    ConfigBuild --> SetWatchPatterns
    SetWatchPatterns --> LaunchObj
    LaunchObj --> AutoConfig
    AutoConfig --> WorkWithObjects
```

### Configuration Example Workflow:

1. **Create `objdiff.json`** in your project root:
   ```json
   {
     "$schema": "https://raw.githubusercontent.com/encounter/objdiff/main/config.schema.json",
     "custom_make": "ninja",
     "build_target": false,
     "build_base": true,
     "watch_patterns": ["*.c", "*.h", "*.s"],
     "units": [
       {
         "name": "MyGame/player",
         "target_path": "build/asm/MyGame/player.o",
         "base_path": "build/src/MyGame/player.o"
       }
     ]
   }
   ```

2. **Launch objdiff** and navigate to your project directory
3. **Select objects** from the pre-configured list
4. **Make changes** to your source files
5. **Automatic rebuilds** happen based on your watch patterns
6. **Track progress** using the symbols list view

This workflow eliminates manual configuration steps each time you use objdiff with this project.

Sources: [README.md:74-118]()

## Continuous Development Workflow

For active decompilation projects, the workflow focuses on iterative improvements:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Objdiff as "objdiff"
    participant Build as "Build System"
    participant Files as "Source Files"
    
    Dev->>Objdiff: Launch application
    Objdiff->>Objdiff: Load project config
    
    loop For each object to decompile
        Dev->>Objdiff: Select object
        Objdiff->>Build: Request builds
        Build->>Files: Compile source
        Build->>Objdiff: Return build results
        Objdiff->>Objdiff: Compare objects
        Objdiff->>Dev: Display differences
        
        loop Until match is perfect
            Dev->>Files: Edit source code
            Files-->>Objdiff: File change detected
            Objdiff->>Build: Rebuild base object
            Build->>Objdiff: Return build result
            Objdiff->>Objdiff: Compare objects
            Objdiff->>Dev: Update differences
        end
    end
```

### Example Continuous Development Steps:

1. **Configure automatic rebuilds**:
   - Enable "Rebuild on changes" option
   - Set appropriate watch patterns for your file types

2. **Work through object list**:
   - Focus on one object at a time
   - Filter objects by completion status
   - Track progress with object coloring (red for incomplete, green for complete)

3. **Use context menu features**:
   - Right-click on an object to open source files
   - Use filtering to focus on specific objects

4. **Monitor real-time feedback**:
   - Watch the symbol match percentage increase
   - Check differences in assembly instructions
   - Use highlighting to track specific values

This workflow maximizes productivity by providing immediate feedback on your changes.

Sources: [objdiff-gui/src/app.rs:574-600](), [objdiff-gui/src/views/config.rs:371-390]()

## Symbol Mapping Workflow

For objects with mismatched symbol names, you can create custom mappings:

```mermaid
flowchart TD
    LoadObj["Load Object Files"]
    DetectSymbols["Detect Symbol Mismatches"]
    SelectRight["Select Right Symbol"]
    SelectLeft["Select Left Symbol"]
    MapSymbols["Create Symbol Mapping"]
    SaveConfig["Save Configuration"]
    Rebuild["Rebuild and Compare"]
    
    LoadObj --> DetectSymbols
    DetectSymbols --> SelectRight
    SelectRight --> SelectLeft
    SelectLeft --> MapSymbols
    MapSymbols --> SaveConfig
    SaveConfig --> Rebuild
```

### Symbol Mapping Steps:

1. **Identify mismatched symbols**:
   - Look for functions that should match but have different names
   
2. **Create mappings**:
   - Use "Set selecting left" option on the right symbol
   - Select the matching left symbol
   - The mapping is saved automatically
   
3. **Review mappings**:
   - Custom mappings are stored in your config
   - They persist between sessions
   - Clear mappings with "Clear custom symbol mappings" option

4. **See improved matches**:
   - Functions with mapped symbols now correctly match
   - Match percentage improves

This workflow is especially helpful for compiler-renamed symbols or C++ name mangling differences.

Sources: [objdiff-gui/src/app.rs:321-370]()

## CLI Workflow Example

For automation or headless environments, the CLI workflow offers similar capabilities:

```mermaid
flowchart LR
    subgraph "CLI Commands"
        DiffCmd["objdiff-cli diff"]
        ReportCmd["objdiff-cli report"]
    end
    
    subgraph "Options"
        TargetFile["--target TARGET.o"]
        BaseFile["--base BASE.o"]
        Config["--config CONFIG.json"]
        Output["--output report.txt"]
    end
    
    subgraph "Output"
        ConsoleDiff["Console Diff"]
        Report["Text Report"]
    end
    
    DiffCmd --> TargetFile
    DiffCmd --> BaseFile
    DiffCmd --> Config
    DiffCmd --> ConsoleDiff
    
    ReportCmd --> TargetFile
    ReportCmd --> BaseFile
    ReportCmd --> Config
    ReportCmd --> Output
    Output --> Report
```

### CLI Example Steps:

1. **Compare individual objects**:
   ```bash
   objdiff-cli diff --target build/asm/player.o --base build/src/player.o
   ```

2. **Use project configuration**:
   ```bash
   objdiff-cli diff --config objdiff.json --unit MyGame/player
   ```

3. **Generate reports**:
   ```bash
   objdiff-cli report --config objdiff.json --output project_status.txt
   ```

4. **Integrate with build scripts**:
   - Add objdiff commands to your build pipeline
   - Generate reports for CI/CD systems
   - Track decompilation progress over time

This workflow is ideal for automation, continuous integration, or working in environments without a GUI.

Sources: [.github/workflows/build.yaml:97-175]()

## Multi-Platform Workflow

objdiff supports multiple platforms and architectures, with workflow considerations for each:

```mermaid
flowchart TD
    Start["Start objdiff"]
    
    subgraph "Platform Selection"
        MIPSConfig["MIPS (N64, PS1, PS2)"]
        PPCConfig["PowerPC (GameCube, Wii)"]
        ARMConfig["ARM (GBA, DS, 3DS)"]
        ARM64Config["ARM64 (Switch)"]
        X86Config["x86 (COFF)"]
        SHConfig["SuperH (Saturn, Dreamcast)"]
    end
    
    subgraph "Architecture Settings"
        ArchSettings["Configure Architecture Settings"]
        FormatConfig["Select Disassembly Format"]
        EndianConfig["Set Endianness"]
        ABIConfig["Set ABI"]
    end
    
    Start --> MIPSConfig & PPCConfig & ARMConfig & ARM64Config & X86Config & SHConfig
    MIPSConfig & PPCConfig & ARMConfig & ARM64Config & X86Config & SHConfig --> ArchSettings
    ArchSettings --> FormatConfig
    ArchSettings --> EndianConfig
    ArchSettings --> ABIConfig
```

### Platform-Specific Workflows:

1. **MIPS platforms** (N64, PlayStation):
   - Configure MIPS settings in Diff Options → Arch Settings
   - Set appropriate ABI (N64, O32, etc.)
   - Configure endianness (big-endian for N64)

2. **PowerPC platforms** (GameCube, Wii):
   - Set PowerPC-specific settings
   - Configure Gekko/Broadway features
   - Set big-endian mode

3. **ARM platforms** (GBA, DS, 3DS):
   - Configure ARM mode (ARM/Thumb)
   - Set appropriate instruction set version

4. **Cross-platform projects**:
   - Create separate configuration for each platform
   - Organize objects by platform in project structure
   - Use platform-specific watch patterns

Access architecture-specific settings through the Diff Options → Arch Settings menu.

Sources: [objdiff-gui/src/views/config.rs:847-958](), [README.md:16-25]()

## WSL Integration Workflow (Windows)

For Windows users working with projects that require Linux build tools, WSL integration provides a seamless workflow:

```mermaid
flowchart TD
    Start["Start objdiff on Windows"]
    ConfigWSL["Configure WSL Integration"]
    SelectDistro["Select WSL2 Distro"]
    SetBuildTool["Set Build Program"]
    ConfigProject["Configure Project"]
    BuildViaWSL["Build Objects via WSL"]
    ViewDiff["View Diff Results"]
    
    Start --> ConfigWSL
    ConfigWSL --> SelectDistro
    SelectDistro --> SetBuildTool
    SetBuildTool --> ConfigProject
    ConfigProject --> BuildViaWSL
    BuildViaWSL --> ViewDiff
```

### WSL Workflow Steps:

1. **Enable WSL integration**:
   - Open Project Settings
   - Select your WSL2 distro from the dropdown
   - Configure the build program (make, ninja, etc.)

2. **Set up project as normal**:
   - Set project directory (uses WSL path)
   - Configure target and base directories
   - Select objects to compare

3. **Build and diff**:
   - objdiff automatically routes build commands through WSL
   - Files are watched for changes through the WSL filesystem
   - Results display normally in the Windows UI

This workflow allows Windows users to work with Linux-based build systems without maintaining separate environments.

Sources: [objdiff-gui/src/views/config.rs:129-159]()

## Progress Tracking Workflow

For large decompilation projects, tracking progress is important:

```mermaid
flowchart TD
    Start["Project Setup"]
    MarkStatus["Mark Object Status"]
    FilterObjects["Filter Objects by Status"]
    FocusIncomplete["Focus on Incomplete Objects"]
    TrackMetrics["Track Completion Metrics"]
    GenerateReport["Generate Progress Report"]
    
    Start --> MarkStatus
    MarkStatus --> FilterObjects
    FilterObjects --> FocusIncomplete
    FocusIncomplete --> TrackMetrics
    TrackMetrics --> GenerateReport
```

### Progress Tracking Steps:

1. **Mark object completion status**:
   - Objects can be marked as complete in configuration
   - Complete objects appear green in the objects list
   - Incomplete objects appear red

2. **Filter objects by status**:
   - Use the "Filter" dropdown in the objects list
   - Select "Incomplete" to focus on unfinished objects
   - Select "Diffable" to show only objects with source files

3. **Sort and organize**:
   - Use search to find specific objects
   - Organize related objects using directory structure
   - Focus on one section of the project at a time

4. **Generate reports**:
   - Use CLI reporting for formal progress tracking
   - Track match percentages over time
   - Identify challenging areas for focus

This workflow helps maintain momentum in large projects and provides visibility into overall progress.

Sources: [objdiff-gui/src/views/config.rs:252-288]()

## Advanced Automation Workflow

For experienced users, advanced automation can streamline the decompilation process:

```mermaid
flowchart LR
    subgraph "External Tools"
        Editor["Code Editor/IDE"]
        BuildSystem["Build System"]
        VersionControl["Version Control"]
        CI["CI/CD System"]
    end
    
    subgraph "objdiff Integration"
        ObjdiffCLI["objdiff-cli"]
        ObjdiffGUI["objdiff GUI"]
        Config["objdiff.json"]
        Reports["Progress Reports"]
    end
    
    Editor -->|"Edit files"| BuildSystem
    BuildSystem -->|"Trigger builds"| ObjdiffCLI
    ObjdiffCLI -->|"Generate reports"| Reports
    ObjdiffGUI -->|"Interactive analysis"| Editor
    Config -->|"Configure"| ObjdiffCLI & ObjdiffGUI
    Reports -->|"Track progress"| VersionControl
    VersionControl -->|"Commit changes"| CI
    CI -->|"Run automated diffs"| ObjdiffCLI
```

### Advanced Automation Steps:

1. **Editor integration**:
   - Configure your IDE to highlight files with differences
   - Set up shortcuts to open files in objdiff

2. **Generate configuration programmatically**:
   - Add objdiff configuration to your build scripts
   - Dynamically generate and update `objdiff.json`

3. **Automated reporting**:
   - Schedule regular reports on decompilation progress
   - Track changes over time with version control

4. **CI/CD integration**:
   - Run objdiff in CI pipelines
   - Block PRs that decrease match quality
   - Generate automated reports for review

This workflow is ideal for large teams or projects with extensive automation requirements.

Sources: [README.md:129-143](), [.github/workflows/build.yaml:75-95]()

## Summary

These workflow examples demonstrate the versatility of objdiff for decompilation projects of all sizes. From simple comparisons to advanced automation, objdiff provides tools to streamline your workflow and maximize productivity.

Choose the workflow that best fits your project's needs, or combine elements from multiple workflows to create a custom approach. The key to success is establishing a consistent process that provides immediate feedback on your decompilation efforts.