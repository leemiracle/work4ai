<!-- source: DeepWiki mcp.deepwiki.com · repo encounter/decomp-toolkit · page 11 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [src/obj/relocations.rs](src/obj/relocations.rs)
- [src/util/diff.rs](src/util/diff.rs)

</details>



This document details the build system and CI/CD (Continuous Integration/Continuous Deployment) pipeline for the decomp-toolkit. It covers the local development build process, automated builds via GitHub Actions, testing, and the release workflow.

## Local Development Build

The decomp-toolkit is a Rust project that uses Cargo as its build system. To build the project locally, you need a Rust toolchain installed.

### Prerequisites

- Rust toolchain (stable channel recommended)
- Git

### Basic Build Commands

```
# Check code without building binary
cargo check

# Build in debug mode
cargo build

# Build with optimizations
cargo build --release

# Run tests
cargo test

# Check code style
cargo fmt --check

# Run linter
cargo clippy
```

Sources: [.github/workflows/build.yml:32-34](), [.github/workflows/build.yml:50](), [.github/workflows/build.yml:83]()

## CI/CD Pipeline Architecture

The decomp-toolkit uses GitHub Actions for its CI/CD pipeline, which automates testing, building, and releasing the software across multiple platforms.

```mermaid
flowchart TD
    subgraph "GitHub Events"
        PR["Pull Request"]
        Push["Push to Branch"]
        Tag["Push Tag"]
        Manual["Manual Trigger"]
    end

    subgraph "CI Jobs"
        Check["check - Code Quality"]
        Fmt["fmt - Code Formatting"]
        Deny["deny - Dependency Checks"]
        Test["test - Unit Tests"]
        Build["build - Multi-Platform Build"]
        Release["release - GitHub Release"]
    end

    PR --> Check
    PR --> Fmt
    PR --> Deny
    PR --> Test
    PR --> Build
    
    Push --> Check
    Push --> Fmt
    Push --> Deny
    Push --> Test
    Push --> Build
    
    Tag --> Check
    Tag --> Fmt
    Tag --> Deny
    Tag --> Test
    Tag --> Build
    Tag --> Release
    
    Manual --> Check
    Manual --> Fmt
    Manual --> Deny
    Manual --> Test
    Manual --> Build

    Build --> Release
```

Sources: [.github/workflows/build.yml:3-9](), [.github/workflows/build.yml:17-161](), [.github/workflows/build.yml:162-214]()

## Build Environments

The pipeline builds the binary (`dtk`) for multiple platforms and architectures, ensuring broad compatibility.

```mermaid
flowchart LR
    subgraph "Build Job"
        B["cargo build/zigbuild"]
    end

    subgraph "Operating Systems"
        L["Linux (musl)"]
        W["Windows"]
        M["macOS"]
    end

    subgraph "Architectures"
        X64["x86_64"]
        X86["i686"]
        ARM64["aarch64"]
    end

    B --> L
    B --> W
    B --> M

    L --> X64
    L --> X86
    L --> ARM64
    
    W --> X64
    W --> X86
    W --> ARM64
    
    M --> X64
    M --> ARM64
```

Sources: [.github/workflows/build.yml:89-123]()

## CI Job Descriptions

### Code Quality Checks

The CI pipeline includes several jobs to ensure code quality:

1. **Check Job**: Runs `cargo check` and `cargo clippy` to verify the code compiles and follows best practices.
2. **Format Job**: Uses `cargo fmt --check` on the nightly Rust toolchain to ensure consistent code formatting.
3. **Deny Job**: Employs `cargo-deny` to check for security advisories, banned dependencies, and proper licensing.

| Job | Purpose | Tool | Configuration |
|-----|---------|------|--------------|
| check | Code compilation and lint | cargo check, cargo clippy | Stable Rust toolchain |
| fmt | Code formatting | cargo fmt | Nightly Rust toolchain |
| deny | Dependency checks | cargo-deny | Advisories, bans, licenses, sources |

Sources: [.github/workflows/build.yml:17-66]()

### Testing

The `test` job runs unit tests across multiple platforms to ensure the toolkit functions correctly in different environments:

- Linux (Ubuntu)
- Windows
- macOS

Tests run using the release build profile for performance.

Sources: [.github/workflows/build.yml:68-84]()

### Multi-Platform Builds

The `build` job compiles the binary for different platform and architecture combinations:

| Platform | Architectures | Build Tool | Target |
|----------|--------------|------------|--------|
| Linux | x86_64, i686, aarch64 | cargo zigbuild | *-unknown-linux-musl |
| Windows | x86_64, i686, aarch64 | cargo build | *-pc-windows-msvc |
| macOS | x86_64, aarch64 | cargo build | *-apple-darwin |

The Linux builds use `cargo-zigbuild` and the musl target to create static binaries that can run on any Linux distribution without additional dependencies.

Sources: [.github/workflows/build.yml:85-160]()

## Build Configuration

The build process uses several environment variables to configure the build:

```
BUILD_PROFILE: release-lto  # Optimized build with Link Time Optimization
CARGO_TARGET_DIR: target    # Output directory for built artifacts
CARGO_INCREMENTAL: 0        # Disable incremental compilation
```

Sources: [.github/workflows/build.yml:11-14]()

## Release Process

```mermaid
flowchart TD
    Tag["Push Tag (v1.2.3)"]
    VersionCheck["Check Tag Matches Cargo.toml Version"]
    BuildJobs["Run All Build Jobs"]
    DownloadArtifacts["Download Build Artifacts"]
    RenameArtifacts["Rename Artifacts Consistently"]
    CreateRelease["Create GitHub Release"]
    
    Tag --> VersionCheck
    VersionCheck -->|"Version OK"| BuildJobs
    BuildJobs --> DownloadArtifacts
    DownloadArtifacts --> RenameArtifacts
    RenameArtifacts --> CreateRelease
```

The release process is triggered automatically when a new tag is pushed that matches the version in `Cargo.toml`:

1. The GitHub Actions workflow checks if the Git tag matches the version in `Cargo.toml` (e.g., tag `v1.2.3` should match version `1.2.3` in Cargo.toml).
2. All build jobs are executed to produce binaries for all supported platforms.
3. Artifacts are downloaded, renamed consistently, and attached to a new GitHub release.
4. A draft release is created with release notes automatically generated from commit messages.

Sources: [.github/workflows/build.yml:162-214]()

## Cross-Compilation

The build system uses two primary methods for cross-compilation:

1. **cargo-zigbuild**: For Linux targets, using the Zig compiler as a C/C++ toolchain for cross-compilation.
2. **Rust's built-in cross-compilation**: For Windows and macOS targets, using Rust's native cross-compilation capabilities.

This approach allows building for multiple platforms from a single CI runner, greatly simplifying the build infrastructure.

Sources: [.github/workflows/build.yml:134-141](), [.github/workflows/build.yml:150-152]()

## Build Artifacts

Each build job produces binary artifacts that are uploaded to GitHub:

1. For Linux: Statically linked executable files
2. For Windows: `.exe` files
3. For macOS: Universal binaries

When a release is created, these artifacts are renamed to a consistent format: `dtk-{platform}-{architecture}{extension}`

Examples:
- `dtk-linux-x86_64`
- `dtk-windows-x86_64.exe`
- `dtk-macos-arm64`

Sources: [.github/workflows/build.yml:153-160](), [.github/workflows/build.yml:186-209]()