<!-- source: DeepWiki mcp.deepwiki.com · repo orhun/binsider · page 4 Development Guide · fetched 2026-11-16 -->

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

