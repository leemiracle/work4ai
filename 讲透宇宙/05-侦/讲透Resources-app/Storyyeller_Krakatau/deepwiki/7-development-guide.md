<!-- source: DeepWiki mcp.deepwiki.com · repo Storyyeller/Krakatau · page 7 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [Cargo.toml](Cargo.toml)

</details>



## Purpose and Scope

This document provides guidance for developers contributing to the Krakatau project, including information about the build system, development environment setup, CI/CD pipeline, and project structure. It covers the technical aspects of working with the Krakatau v2 codebase, which is implemented in Rust.

For information about using Krakatau as an end user, see [Getting Started](#2). For technical details about the internal architecture and component design, see [Internal Architecture](#6). For build and release automation specifics, see [Build and Release](#7.1).

## Project Structure

Krakatau v2 is structured as a standard Rust project with Cargo as the build system. The project produces a single binary named `krak2` that serves as the command-line interface for all bytecode manipulation operations.

### Core Project Configuration

The project is configured in [Cargo.toml:1-22]() as a Rust 2021 edition package with version `2.0.0-alpha`. The main binary target is defined as `krak2` with the entry point at [src/main.rs]().

**Project Dependencies:**
- `clap` - Command-line argument parsing with derive features
- `lazy_static` - Static variable initialization
- `regex` - Regular expression support
- `zip` - Archive handling (custom fork for specific features)
- `hexf-parse` - Hexadecimal floating-point parsing
- `typed-arena` - Memory management for AST structures
- `anyhow` - Error handling

**Development Dependencies Architecture:**

```mermaid
graph TB
    subgraph "Build System"
        CARGO["Cargo.toml<br/>Package Definition"]
        BINARY["krak2 Binary<br/>src/main.rs"]
    end
    
    subgraph "Core Dependencies"
        CLAP["clap<br/>CLI Parsing"]
        REGEX["regex<br/>Pattern Matching"]
        ZIP["zip (custom)<br/>Archive Support"]
        ANYHOW["anyhow<br/>Error Handling"]
    end
    
    subgraph "Utility Dependencies"
        LAZY["lazy_static<br/>Static Initialization"]
        HEXF["hexf-parse<br/>Hex Float Parsing"]
        ARENA["typed-arena<br/>Memory Management"]
    end
    
    CARGO --> BINARY
    BINARY --> CLAP
    BINARY --> REGEX
    BINARY --> ZIP
    BINARY --> ANYHOW
    BINARY --> LAZY
    BINARY --> HEXF
    BINARY --> ARENA
```

Sources: [Cargo.toml:1-22]()

## Development Environment Setup

### Prerequisites

1. **Rust Toolchain**: Install Rust 2021 edition or later
2. **Git**: For version control and repository management
3. **Cross-compilation Support**: For building Windows binaries on Linux

### Local Development

Clone the repository and use standard Cargo commands:

```bash
cargo build          # Debug build
cargo build --release # Release build
cargo test           # Run tests
cargo test --release # Run tests in release mode
```

The project follows standard Rust conventions with source code in the `src/` directory and build artifacts in `target/`.

### IDE Configuration

The project includes standard IDE ignore patterns in [.gitignore:13-40]() for:
- IntelliJ IDEA (`.idea/`, `*.iws`, `*.iml`, `*.ipr`)
- Eclipse (`.apt_generated`, `.classpath`, `.factorypath`, etc.)
- NetBeans (`/nbproject/private/`, `/nbbuild/`, etc.)
- VS Code (`.vscode/`)

Sources: [.gitignore:1-42]()

## CI/CD Pipeline Architecture

Krakatau uses GitHub Actions for continuous integration and deployment with two primary workflows that handle different build scenarios and target platforms.

### Build Workflow

The continuous integration pipeline in [.github/workflows/build.yml]() triggers on every push and performs comprehensive cross-platform builds.

**CI/CD Pipeline Structure:**

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["git push<br/>Any Branch"]
        RELEASE["GitHub Release<br/>Created"]
    end
    
    subgraph "Build Matrix"
        subgraph "Cross-Platform Builds"
            LINUX_BUILD["x86_64-unknown-linux-musl<br/>tar.gz archive"]
            WINDOWS_BUILD["x86_64-pc-windows-gnu<br/>zip archive"]
        end
        
        subgraph "MSYS2 Native Builds"  
            MINGW64["MINGW64<br/>Native Windows"]
            UCRT64["UCRT64<br/>Universal CRT"]
            CLANG64["CLANG64<br/>LLVM Toolchain"]
        end
    end
    
    subgraph "Build Actions"
        RUST_BUILD["rust-build.action@v1.4.5<br/>Cross-compilation"]
        MSYS2_BUILD["msys2/setup-msys2@v2<br/>Native Windows Build"]
        CARGO_BUILD["cargo build --release"]
        CARGO_TEST["cargo test --release"]
    end
    
    subgraph "Outputs"
        BUILD_ARTIFACTS["Build Artifacts<br/>No Upload"]
        RELEASE_ARTIFACTS["Release Artifacts<br/>GitHub Release"]
    end
    
    PUSH --> LINUX_BUILD
    PUSH --> WINDOWS_BUILD
    PUSH --> MINGW64
    PUSH --> UCRT64
    PUSH --> CLANG64
    
    RELEASE --> LINUX_BUILD
    RELEASE --> WINDOWS_BUILD
    RELEASE --> MINGW64
    RELEASE --> UCRT64
    RELEASE --> CLANG64
    
    LINUX_BUILD --> RUST_BUILD
    WINDOWS_BUILD --> RUST_BUILD
    
    MINGW64 --> MSYS2_BUILD
    UCRT64 --> MSYS2_BUILD
    CLANG64 --> MSYS2_BUILD
    
    MSYS2_BUILD --> CARGO_BUILD
    CARGO_BUILD --> CARGO_TEST
    
    RUST_BUILD --> BUILD_ARTIFACTS
    CARGO_TEST --> RELEASE_ARTIFACTS
```

Sources: [.github/workflows/build.yml:1-51](), [.github/workflows/release.yml:1-60]()

### Build Targets and Platforms

The CI system supports multiple build configurations:

| Platform | Target Triple | Archive Format | Build Method |
|----------|---------------|----------------|--------------|
| Linux | `x86_64-unknown-linux-musl` | `tar.gz` | Cross-compilation |
| Windows | `x86_64-pc-windows-gnu` | `zip` | Cross-compilation |
| Windows (MINGW64) | Native | `exe` | MSYS2 Native |
| Windows (UCRT64) | Native | `exe` | MSYS2 Native |
| Windows (CLANG64) | Native | `exe` | MSYS2 Native |

### Testing Strategy

All builds include comprehensive testing through `cargo test --release` as specified in [.github/workflows/build.yml:47-49]() and [.github/workflows/release.yml:47-49](). Tests run in release mode to ensure performance-critical code paths are validated.

Sources: [.github/workflows/build.yml:8-51](), [.github/workflows/release.yml:8-60]()

## Release Process

### Automated Release Pipeline

Releases are triggered by creating a GitHub release, which activates the release workflow in [.github/workflows/release.yml](). This process differs from the build workflow by actually uploading artifacts to the GitHub release.

**Release Artifact Generation:**

```mermaid
graph LR
    subgraph "Release Trigger"
        CREATE_RELEASE["GitHub Release<br/>Created Event"]
    end
    
    subgraph "Build Matrix Execution"
        CROSS_COMPILE["Cross-compilation<br/>rust-build.action"]
        MSYS2_NATIVE["MSYS2 Native Builds<br/>3 Toolchain Variants"]
    end
    
    subgraph "Artifact Processing"
        RENAME["Binary Renaming<br/>Add Toolchain Suffix"]
        UPLOAD["Upload to Release<br/>softprops/action-gh-release"]
    end
    
    subgraph "Release Assets"
        LINUX_TAR["Linux Binary<br/>.tar.gz"]
        WINDOWS_ZIP["Windows Binary<br/>.zip"]
        MINGW64_EXE["MINGW64_krak2.exe"]
        UCRT64_EXE["UCRT64_krak2.exe"] 
        CLANG64_EXE["CLANG64_krak2.exe"]
    end
    
    CREATE_RELEASE --> CROSS_COMPILE
    CREATE_RELEASE --> MSYS2_NATIVE
    
    CROSS_COMPILE --> UPLOAD
    MSYS2_NATIVE --> RENAME
    RENAME --> UPLOAD
    
    UPLOAD --> LINUX_TAR
    UPLOAD --> WINDOWS_ZIP
    UPLOAD --> MINGW64_EXE
    UPLOAD --> UCRT64_EXE
    UPLOAD --> CLANG64_EXE
```

### Binary Naming Convention

MSYS2-built binaries are renamed with toolchain prefixes as specified in [.github/workflows/release.yml:50-52]():
- `MINGW64_krak2.exe`
- `UCRT64_krak2.exe` 
- `CLANG64_krak2.exe`

This naming convention allows users to select the appropriate Windows binary for their system configuration.

Sources: [.github/workflows/release.yml:28-60]()

## Development Workflow

### Local Testing

Before submitting changes, developers should run the full test suite:

```bash
cargo test --release
```

This mirrors the CI environment and ensures compatibility with the release build configuration.

### Build Verification

Verify cross-compilation compatibility by testing different target platforms locally if possible, or rely on the CI pipeline to catch platform-specific issues.

### Project Maintenance

The project maintains clean separation between development artifacts and source code through [.gitignore:1-42](), which excludes:
- Build artifacts (`/target`, `/out`, `out.*`)
- Temporary files (`temp`, `temp.*`)
- Lock files (`Cargo.lock`)
- IDE configuration files

This ensures the repository remains focused on source code and essential configuration files.

Sources: [.gitignore:1-11]()

---

