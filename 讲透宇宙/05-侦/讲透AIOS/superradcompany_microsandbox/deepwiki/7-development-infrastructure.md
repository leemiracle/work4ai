<!-- source: DeepWiki mcp.deepwiki.com · repo superradcompany/microsandbox · page 7 Development & Infrastructure · fetched 2026-11-16 -->

# Development & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check.yml](.github/workflows/check.yml)
- [.github/workflows/release-bump.yml](.github/workflows/release-bump.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [crates/utils/lib/lib.rs](crates/utils/lib/lib.rs)
- [justfile](justfile)
- [scripts/bump-version.sh](scripts/bump-version.sh)
- [sdk/rust/lib/config/mod.rs](sdk/rust/lib/config/mod.rs)
- [sdk/rust/lib/setup/host.rs](sdk/rust/lib/setup/host.rs)

</details>



This section provides a high-level overview of the development lifecycle, build automation, and infrastructure components that support the **microsandbox** project. It serves as a guide for contributors to understand how the codebase is compiled, tested, and distributed across Linux, macOS, and Windows.

## Build System Overview

The project utilizes `just` (a command runner) to orchestrate a complex build process. Unlike a standard Rust project, microsandbox requires specific native dependencies (`libkrunfw` and `agentd`) to be compiled for specific targets before the main CLI or SDKs can be linked [justfile:84-86](), [.github/workflows/check.yml:183-185]().

### Core Build Artifacts

The build process produces several key components:
- **`msb` CLI**: The primary entry point for users, built from `crates/cli` [justfile:189-195](), [DEVELOPMENT.md:119]().
- **`agentd`**: The in-guest init binary, cross-compiled as a static Linux/musl binary. On Linux, this requires `musl-gcc` [justfile:88-96](). On macOS and Windows, this is performed via Docker-based cross-compilation [justfile:98-109](), [DEVELOPMENT.md:65-70]().
- **`libkrunfw`**: The guest kernel/firmware library, built from the `vendor/libkrunfw` submodule. It requires different linking strategies for Linux (`.so`), macOS (`.dylib`), and Windows (`.dll`) [justfile:157-188](), [crates/utils/lib/lib.rs:173-182]().

### Build & Infrastructure Entity Mapping

The following diagram maps high-level infrastructure concepts to their corresponding code entities and scripts.

```mermaid
graph TD
    subgraph "Natural Language Space"
        B["Build System"]
        L["Kernel Dependency"]
        A["Guest Agent"]
        W["Windows Support"]
        V["Version Management"]
    end

    subgraph "Code Entity Space"
        B -->|Orchestrated by| J["justfile"]
        L -->|Submodule| K["vendor/libkrunfw"]
        A -->|Binary| AG["crates/agentd"]
        W -->|Helper Script| WS["scripts/dev-windows.ps1"]
        V -->|Bump Script| BS["scripts/bump-version.sh"]
    end

    J -->|Task| T1["build-deps"]
    J -->|Task| T2["setup"]
    AG -->|Target| M["x86_64-unknown-linux-musl"]
    WS -->|Task| W1["ensure-libkrunfw"]
    BS -->|Updates| CM["Cargo.toml"]
```
**Sources**: [justfile:1-25](), [DEVELOPMENT.md:82-96](), [scripts/bump-version.sh:1-44]().

For a deep dive into `just` targets and the compilation of native dependencies, see **[Build System & libkrun Compilation](#7.1)**.

---

## CI/CD & Code Quality

Microsandbox employs GitHub Actions to ensure code quality and prevent regressions. The pipelines handle everything from linting to security audits and automated version bumping.

### Automated Checks
- **Check Workflow**: Runs `clippy`, `rustfmt`, and workspace checks across Linux and macOS runners [.github/workflows/check.yml:1-12]().
- **Testing Infrastructure**: Comprehensive tests are executed, including native builds of `agentd` and `libkrunfw` within the CI environment [.github/workflows/test.yml:118-141]().
- **Security Auditing**: The project uses `cargo-audit` and `cargo-deny` to monitor vulnerabilities and license compliance [.github/workflows/check.yml:256-268]().
- **Version Bumping**: A manual `workflow_dispatch` triggers `release-bump.yml`, which uses `scripts/bump-version.sh` to update versions across Cargo manifests, npm `package.json` files, and Go constants [.github/workflows/release-bump.yml:8-15](), [scripts/bump-version.sh:15-32]().

### CI/CD Workflow Logic
The CI pipelines use path filtering to avoid unnecessary builds when only documentation is changed, saving CI minutes [.github/workflows/check.yml:30-43]().

```mermaid
graph TD
    subgraph "GitHub Actions Workflows"
        W_CHECK["check.yml"]
        W_TEST["test.yml"]
        W_BUMP["release-bump.yml"]
        W_REL["release.yml"]
    end

    subgraph "CI Jobs & Steps"
        W_CHECK -->|Steps| J_CL["clippy"]
        W_TEST -->|Needs| J_BK["build-kernel"]
        W_TEST -->|Needs| J_BA["build-agentd-aarch64"]
        W_BUMP -->|Executes| S_BUMP["bump-version.sh"]
        J_BK -->|Artifact| ART_K["kernel-c-aarch64"]
        J_BA -->|Artifact| ART_A["agentd-aarch64-linux-musl"]
    end

    subgraph "Target Environments"
        T_L64["linux-x86_64"]
        T_LA["linux-aarch64"]
        T_DA["darwin-aarch64"]
    end

    J_CL --> T_L64
    J_CL --> T_LA
    J_CL --> T_DA
```
**Sources**: [.github/workflows/check.yml:1-135](), [.github/workflows/test.yml:1-141](), [.github/workflows/release-bump.yml:1-30]().

For details on the CI workflows and auditing policies, see **[CI/CD Pipelines & Code Quality](#7.2)**.

---

## Distribution & Packaging

The project supports multiple distribution channels, including a direct installer script, Docker images, and language-specific package managers.

### Installation & Packaging
- **Installer Script**: The `install.sh` script (hosted at `install.microsandbox.dev`) automates the download of release bundles from GitHub and configures the environment [README.md:77-82]().
- **Docker**: A Dockerfile is provided to package the `msb` binary and `libkrunfw` into an Ubuntu-based image [AGENTS.md:77-78]().
- **SDK Publishing**: The `release.yml` workflow builds and uploads platform-specific NAPI-RS nodes for TypeScript, Python wheels via `maturin`, and handles the release of other SDK artifacts [.github/workflows/release.yml:155-194]().
- **Self-Update**: The `msb` CLI includes commands for `self update` and `self downgrade` to manage local versions [README.md:109-114]().

### Deployment Flow

```mermaid
graph LR
    subgraph "Release Process"
        RT["Git Tag v*"] -->|Triggers| RW["release.yml"]
    end

    subgraph "Artifacts"
        RW -->|Uploads| GB["GitHub Release Bundles"]
        RW -->|Publishes| NP["npm (microsandbox)"]
        RW -->|Builds| DI["Docker Image (ghcr.io)"]
    end

    subgraph "User Consumption"
        U["Developer"] -->|curl install| GB
        U -->|npm install| NP
        U -->|docker pull| DI
    end
```
**Sources**: [.github/workflows/release.yml:1-204](), [README.md:74-105](), [crates/utils/lib/lib.rs:81-85]().

For details on the installer script, npm platform-specific packages, and the self-update mechanism, see **[Distribution & Packaging](#7.3)**.

---

## Child Pages
- **[Build System & libkrun Compilation](#7.1)**: Details on native compilation, `musl` cross-compilation for `agentd`, and `libkrunfw` build logic across Linux, macOS, and Windows.
- **[CI/CD Pipelines & Code Quality](#7.2)**: Comprehensive guide to GitHub Actions workflows, version bumping scripts, and dependency monitoring.
- **[Distribution & Packaging](#7.3)**: Information on the installer script, Docker packaging, and the automated SDK release process.

---

