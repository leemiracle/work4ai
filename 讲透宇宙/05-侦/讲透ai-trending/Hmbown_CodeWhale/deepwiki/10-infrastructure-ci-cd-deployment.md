<!-- source: DeepWiki mcp.deepwiki.com · repo Hmbown/CodeWhale · page 10 Infrastructure, CI/CD & Deployment · fetched 2026-11-19 -->

# Infrastructure, CI/CD & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-tag.yml](.github/workflows/auto-tag.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [docs/INSTALL.md](docs/INSTALL.md)

</details>



This page provides a high-level overview of the CodeWhale build, release, and deployment infrastructure. The project utilizes a multi-platform strategy targeting Linux (x86_64, ARM64, Android), macOS, and Windows, with distribution via GitHub Releases, crates.io, and npm.

## CI/CD Architecture

CodeWhale's CI/CD is primarily driven by GitHub Actions, supplemented by a CNB (Cloud Native Build) mirror for heavy Linux workloads. The pipeline ensures consistency across the workspace through strict parity gates and automated versioning checks.

### Workflow Integration

The CI/CD system is divided into several functional areas:
*   **Validation Gates**: The `ci.yml` workflow runs on every push and PR to `main`, performing linting, workspace-wide testing, and version drift checks [`.github/workflows/ci.yml:1-142`](). It uses a `Change detection` job to optimize runner usage by skipping heavy tests for documentation-only changes [`.github/workflows/ci.yml:24-128`]().
*   **Release Automation**: The `release.yml` workflow handles multi-platform binary builds and GitHub Release drafting when a version tag is pushed [`.github/workflows/release.yml:1-114`](). It enforces protocol and state schema consistency via `parity_protocol` and `parity_state` tests before building [`.github/workflows/release.yml:72-75`]().
*   **Version Management**: `auto-tag.yml` reads the workspace version from the root `Cargo.toml` and allows manual creation of matching `vX.Y.Z` tags to anchor a release [`.github/workflows/auto-tag.yml:44-58`]().
*   **Drift Checks**: Specialized scripts like `check-provider-registry.py` are integrated into CI to ensure the provider registry remains accurate [`.github/workflows/ci.yml:86-87`]().
*   **Nightly Builds**: The `nightly.yml` workflow generates development artifacts for all supported platforms daily, using a faster profile without fat LTO to keep the artifact stream fresh [`.github/workflows/nightly.yml:101-106`]().

For a deep dive into specific workflow logic and triggers, see **[CI/CD Workflows](#10.1)**.

### Build and Release Entity Mapping

The following diagram maps the logical release components to their corresponding code entities and scripts.

**Diagram: Release Infrastructure Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "ReleaseProcess"["Release Process"]
        "VersionConsistency"["Version Consistency"]
        "PlatformMatrix"["Platform Matrix"]
    end

    subgraph "CodeEntitySpace"
        S1["scripts/release/publish-crates.sh"]
        S2["scripts/release/check-versions.sh"]
        S3["scripts/release/npm-wrapper-smoke.js"]
        W1[".github/workflows/release.yml"]
        W2[".github/workflows/auto-tag.yml"]
    end

    "ReleaseProcess" --> S1
    "ReleaseProcess" --> W1
    "VersionConsistency" --> S2
    "VersionConsistency" --> W2
    "PlatformMatrix" --> W1
    "PlatformMatrix" --> S3
```
Sources: [`.github/workflows/release.yml:123-180`](), [`.github/workflows/auto-tag.yml:44-58`](), [`.github/workflows/ci.yml:86-89`]().

## Release Process & Versioning

CodeWhale follows a strict "Shared Workspace Version" model where all crates in the workspace inherit their version from the root `Cargo.toml`.

### Canonical Release Order
Crate publishing to crates.io is an idempotent process performed in a specific dependency order. The sequence ensures that low-level libraries like `codewhale-protocol` are available before entrypoints like `codewhale-cli`.

The `publish-crates.sh` script automates this sequence, verifying that each crate appears on crates.io before proceeding to the next dependent crate. Before tagging, the `check-versions.sh` script verifies that there is no drift between the Rust workspace, `npm/codewhale/package.json`, and the `Cargo.lock` file [`.github/workflows/auto-tag.yml:75-82`]().

For the full step-by-step guide, see **[Release Process & Versioning](#10.2)**.

## Deployment & Packaging

CodeWhale supports several packaging formats to ensure ease of installation across diverse environments.

### Packaging Formats
*   **npm Wrapper**: A Node.js launcher that downloads matching native binaries for the user's platform, verifies them against a manifest, and installs `codewhale`, `codew`, and `codewhale-tui` [`docs/INSTALL.md:17-20`]().
*   **Static Binaries**: Linux x64 release assets are static `musl` builds with no glibc dependency, ensuring compatibility across Ubuntu, Debian, and Alpine [`docs/INSTALL.md:54-57`]().
*   **Android/Termux**: Specific archives are built for Android's Bionic libc (target `aarch64-linux-android`), as standard Linux ARM64 binaries are often incompatible with Termux [`docs/INSTALL.md:99-104`](), [`.github/workflows/release.yml:152-159`]().
*   **Nix**: The repository includes a Nix flake and `package.nix` for reproducible builds and development environments.

### System-Level Deployment
For persistent runtime instances, the project supports `systemd` service units suitable for deployment on cloud providers like Tencent Lighthouse. This is particularly relevant for the messaging bridges that connect to a local `codewhale serve` instance.

**Diagram: Deployment Flow to Code Entities**
```mermaid
graph LR
    subgraph "DeploymentTargets"
        "NPMUser"["NPM User"]
        "DockerCloud"["Docker/Cloud"]
        "RustCargo"["Rust/Cargo"]
        "TermuxUser"["Termux/Android"]
    end

    subgraph "CodeEntities"
        NPM["npm/codewhale/package.json"]
        DOCKER["Dockerfile"]
        CI_BUILD[".github/workflows/release.yml"]
        INSTALL_SH["web/public/install.sh"]
    end

    "NPMUser" --> NPM
    "DockerCloud" --> DOCKER
    "RustCargo" --> CI_BUILD
    "TermuxUser" --> INSTALL_SH
```
Sources: [`docs/INSTALL.md:120-129`](), [`.github/workflows/release.yml:152-159`](), [`.github/workflows/ci.yml:86-89`]().

For details on containerization and cloud deployment, see **[Docker, Nix & Deployment](#10.3)**.

## Infrastructure Health & Drift
The infrastructure includes specialized scripts to prevent "documentation rot" and version inconsistency.

| Script | Purpose |
| :--- | :--- |
| `check-versions.sh` | Validates consistency between Cargo, NPM, and Lockfile [`.github/workflows/ci.yml:138-139`]() |
| `check-ohos-deps.sh` | Ensures the OpenHarmony target graph remains clean of unsupported crates [`.github/workflows/ci.yml:140-141`]() |
| `npm-wrapper-smoke.js` | Cross-platform harness for verifying the npm launcher [`.github/workflows/ci.yml:86-89`]() |
| `check-provider-registry.py` | Drift check for LLM provider capabilities and endpoints [`.github/workflows/ci.yml:86-89`]() |

Sources: [`.github/workflows/ci.yml:85-142`](), [`.github/workflows/release.yml:55-77`]().

---

