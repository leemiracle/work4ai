<!-- source: DeepWiki mcp.deepwiki.com · repo Jon-Becker/heimdall-rs · page 5 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)

</details>



This document provides comprehensive guidance for developers contributing to or extending the heimdall-rs toolkit. It covers the workspace structure, build system, development workflow, quality control processes, and key architectural patterns that developers need to understand when working with the codebase.

For information about the CLI interface and user-facing commands, see [CLI Interface](#4). For details about individual analysis components, see [Core Components](#2). For installation and setup instructions for end users, see [Installation & Setup](#1.2).

## Workspace Architecture

heimdall-rs is structured as a Rust workspace containing 13 member crates with a unified build system and dependency management. The workspace uses Cargo resolver version 2 and maintains consistent versioning across all components.

### Workspace Structure Overview

```mermaid
graph TB
    subgraph "Workspace Root"
        CargoToml["Cargo.toml<br/>Workspace Definition"]
        CargoLock["Cargo.lock<br/>Dependency Resolution"]
    end
    
    subgraph "User Interface Layer"
        CLI["heimdall-cli<br/>crates/cli"]
        Examples["examples/<br/>Usage Examples"]
    end
    
    subgraph "Core Analysis Layer"
        Core["heimdall-core<br/>crates/core"]
        VM["heimdall-vm<br/>crates/vm"]
    end
    
    subgraph "Analysis Tools"
        Decompiler["heimdall-decompiler<br/>crates/decompile"]
        Disassembler["heimdall-disassembler<br/>crates/disassemble"] 
        Decoder["heimdall-decoder<br/>crates/decode"]
        CFG["heimdall-cfg<br/>crates/cfg"]
        Inspector["heimdall-inspect<br/>crates/inspect"]
        Dump["heimdall-dump<br/>crates/dump"]
    end
    
    subgraph "Infrastructure Layer"
        Common["heimdall-common<br/>crates/common"]
        Cache["heimdall-cache<br/>crates/cache"]
        Config["heimdall-config<br/>crates/config"]
        Tracing["heimdall-tracing<br/>crates/tracing"]
    end
    
    CargoToml --> CLI
    CargoToml --> Core
    CargoToml --> VM
    CargoToml --> Decompiler
    CargoToml --> Disassembler
    CargoToml --> Decoder
    CargoToml --> CFG
    CargoToml --> Inspector
    CargoToml --> Dump
    CargoToml --> Common
    CargoToml --> Cache
    CargoToml --> Config
    CargoToml --> Tracing
    
    CLI --> Core
    Core --> VM
    Core --> Common
    Decompiler --> VM
    Decompiler --> Common
    Decoder --> Common
    CFG --> VM
```

Sources: [Cargo.toml:1-16]()

### Dependency Management

The workspace defines shared dependencies and maintains version consistency through `workspace.dependencies`. Key external dependencies include:

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| **Blockchain** | `alloy`, `alloy-json-abi`, `alloy-dyn-abi` | Ethereum interaction and ABI handling |
| **CLI/UX** | `clap`, `colored`, `indicatif` | Command-line interface and user feedback |
| **Async/Concurrency** | `tokio`, `futures`, `async-trait` | Asynchronous operations |
| **Data Processing** | `serde`, `serde_json`, `bincode` | Serialization and data handling |
| **Analysis** | `petgraph`, `fancy-regex`, `hashbrown` | Graph algorithms and pattern matching |
| **AI Integration** | `async-openai` | LLM post-processing capabilities |

Sources: [Cargo.toml:109-178]()

## Build System Configuration

### Build Profiles

The workspace defines optimized build profiles for different development scenarios:

```mermaid
graph LR
    subgraph "Release Profile"
        ReleaseOpts["strip = debuginfo<br/>lto = fat<br/>codegen-units = 1<br/>incremental = false"]
    end
    
    subgraph "Development Profile" 
        DevOpts["strip = none<br/>lto = thin<br/>debug = true"]
    end
    
    Developer[Developer] --> DevBuild[cargo build]
    DevBuild --> DevOpts
    
    CI[CI Pipeline] --> ReleaseBuild[cargo build --release]
    ReleaseBuild --> ReleaseOpts
```

The release profile prioritizes maximum optimization and minimal binary size, while the development profile maintains debug information and faster compilation times.

Sources: [Cargo.toml:22-32]()

### Workspace-wide Configuration

Package metadata and linting rules are centralized in `workspace.package` and `workspace.lints`:

- **Version**: `0.9.1` across all crates
- **Edition**: Rust 2021 edition
- **MSRV**: Rust 1.87 minimum
- **License**: MIT license

Sources: [Cargo.toml:33-50]()

## Quality Control Framework

### Linting Configuration

heimdall-rs enforces strict code quality through comprehensive Clippy and Rust linting rules:

```mermaid
graph TB
    subgraph "Rust Lints"
        MissingDocs["missing_docs = warn"]
        UnusedMustUse["unused_must_use = deny"]
        Idioms["rust_2018_idioms = deny"]
    end
    
    subgraph "Clippy Lints - Enabled"
        BranchesCode["branches_sharing_code"]
        ManualClamp["manual_clamp"]
        RedundantClone["redundant_clone"]
        UnusedPeekable["unused_peekable"]
    end
    
    subgraph "Clippy Lints - Disabled"
        CognitiveComplexity["cognitive_complexity"]
        MissingConstFn["missing_const_for_fn"]
        FutureNotSend["future_not_send"]
    end
    
    Code[Source Code] --> RustLints[Rust Lints]
    Code --> ClippyEnabled[Enabled Clippy Lints]
    ClippyEnabled --> QualityGate[Quality Gate]
    RustLints --> QualityGate
```

The configuration enables experimental "nursery" lints that have proven valuable while explicitly allowing certain lints that are not yet mature or suitable for the codebase.

Sources: [Cargo.toml:43-108]()

### Pre-commit Hooks and CI Integration

The development workflow integrates quality checks at multiple stages:

```mermaid
graph LR
    LocalDev["Local Development"] --> PreCommit["Pre-commit Hooks"]
    PreCommit --> Format["Code Formatting"]
    PreCommit --> Lint["Linting Checks"]
    PreCommit --> Test["Unit Tests"]
    
    Push[Git Push] --> CI["CI Pipeline"]
    CI --> BuildCheck["Build Verification"]
    CI --> TestSuite["Full Test Suite"]
    CI --> Clippy["Clippy Analysis"]
    CI --> Release["Release Artifacts"]
```

Sources: Referenced in high-level system diagrams

## Development Environment Setup

### Prerequisites

1. **Rust Toolchain**: Minimum version 1.87
2. **System Dependencies**: Based on platform requirements for blockchain RPC connectivity
3. **Optional Tools**: For enhanced development experience

### Local Development Workflow

```mermaid
graph TB
    Clone[git clone heimdall-rs] --> Install[cargo install]
    Install --> DevBuild[cargo build]
    DevBuild --> Test[cargo test]
    Test --> Check[cargo clippy]
    Check --> Format[cargo fmt]
    
    subgraph "Development Commands"
        DevCommands["cargo run --bin heimdall<br/>cargo test --workspace<br/>cargo clippy --all-targets<br/>cargo fmt --all"]
    end
    
    Format --> DevCommands
    DevCommands --> Feature[Implement Feature]
    Feature --> Test
```

### Testing Framework Integration

The workspace supports multiple testing approaches:

- **Unit Tests**: Per-crate testing with `cargo test`
- **Integration Tests**: Cross-component testing
- **Benchmarks**: Performance testing with `criterion`
- **Examples**: Functional validation through example code

Sources: Referenced from workspace dependencies [Cargo.toml:175]()

## Key Development Patterns

### Error Handling Strategy

heimdall-rs uses a consistent error handling approach:

- **`thiserror`**: For defining custom error types
- **`eyre`**: For error context and reporting
- **Result types**: Propagated through async chains

### Async Programming Model

All major operations use Tokio's async runtime:

- **`async-trait`**: For trait objects with async methods
- **`futures`**: For stream processing and combinators
- **`tokio`**: Full feature set including filesystem, networking, and timers

### Configuration Management

The crate system provides layered configuration:

1. **`heimdall-config`**: Core configuration management
2. **`mesc`**: Ethereum endpoint configuration
3. **Environment variables**: Runtime overrides
4. **Command-line arguments**: User-specified options

Sources: [Cargo.toml:166](), workspace dependencies

## Build Artifact Generation

### Release Pipeline

```mermaid
graph LR
    Source["Source Code"] --> CargoCheck["cargo check"]
    CargoCheck --> CargoTest["cargo test --workspace"]
    CargoTest --> CargoClippy["cargo clippy"]
    CargoClippy --> CargoBuild["cargo build --release"]
    CargoBuild --> BinaryArtifacts["Release Binaries"]
    
    subgraph "Artifact Types"
        LinuxBinary["Linux x86_64"]
        MacOSBinary["macOS x86_64"] 
        MacOSArmBinary["macOS ARM64"]
    end
    
    BinaryArtifacts --> LinuxBinary
    BinaryArtifacts --> MacOSBinary
    BinaryArtifacts --> MacOSArmBinary
```

The build system generates optimized binaries for multiple platforms with full LTO optimization and debug symbol stripping for minimal size.

Sources: [Cargo.toml:22-26](), referenced in CI/CD system diagrams

This development guide provides the foundation for contributing to heimdall-rs. The modular workspace structure, comprehensive quality controls, and standardized tooling ensure maintainable and reliable development processes across all components of the analysis toolkit.

---

