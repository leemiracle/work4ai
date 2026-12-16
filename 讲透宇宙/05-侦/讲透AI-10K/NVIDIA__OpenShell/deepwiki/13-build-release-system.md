<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/OpenShell · page 13 Build & Release System · fetched 2026-11-19 -->

# Build & Release System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/release-captain/SKILL.md](.agents/skills/release-captain/SKILL.md)
- [.agents/skills/watch-github-actions/SKILL.md](.agents/skills/watch-github-actions/SKILL.md)
- [.github/workflows/branch-checks.yml](.github/workflows/branch-checks.yml)
- [.github/workflows/branch-e2e.yml](.github/workflows/branch-e2e.yml)
- [.github/workflows/deb-package.yml](.github/workflows/deb-package.yml)
- [.github/workflows/e2e-kubernetes-test.yml](.github/workflows/e2e-kubernetes-test.yml)
- [.github/workflows/release-dev.yml](.github/workflows/release-dev.yml)
- [.github/workflows/release-qualification.yml](.github/workflows/release-qualification.yml)
- [.github/workflows/release-vm-kernel.yml](.github/workflows/release-vm-kernel.yml)
- [CI.md](CI.md)
- [deploy/helm/openshell/ci/values-high-availability.yaml](deploy/helm/openshell/ci/values-high-availability.yaml)
- [tasks/ci.toml](tasks/ci.toml)
- [tasks/python.toml](tasks/python.toml)
- [tasks/rust.toml](tasks/rust.toml)
- [tasks/scripts/check_proto_compatibility.py](tasks/scripts/check_proto_compatibility.py)
- [tasks/scripts/generate-qualification-summary.sh](tasks/scripts/generate-qualification-summary.sh)

</details>



The build and release system automates the production, testing, and distribution of OpenShell artifacts across multiple platforms. It computes consistent version identifiers via `tasks/scripts/release.py` [.github/workflows/release-dev.yml:52](), builds Docker images, CLI binaries, and VM runtime assets for multiple architectures, runs end-to-end tests, and publishes artifacts to GHCR and GitHub Releases. The system supports multiple release channels: development builds (`:dev` tag) triggered on every `main` branch commit [.github/workflows/release-dev.yml:3-5](), pre-releases, and stable releases triggered by Git tags.

For information about development workflows and contributor setup, see [Development & Contributing](#11). For deployment topologies that consume these artifacts, see [Gateway Architecture & Deployment](#5).

---

## Release Pipeline Overview

```mermaid
graph TB
    subgraph "Triggers"
        PUSH_MAIN["Push to main<br/>.github/workflows/release-dev.yml"]
        PUSH_TAG["Push v*.*.* tag<br/>.github/workflows/release-tag.yml"]
        DISPATCH["workflow_dispatch<br/>.github/workflows/release-auto-tag.yml"]
    end
    
    subgraph "Code Entity Space"
        RELEASE_PY["tasks/scripts/release.py"]
        GEN_SUMMARY["tasks/scripts/generate-qualification-summary.sh"]
        RUST_TOML["tasks/rust.toml"]
        PYTHON_TOML["tasks/python.toml"]
    end
    
    subgraph "Build & Qualification Phase"
        COMP_VER["compute-versions"]
        BUILD_BIN["build-binaries.yml"]
        BUILD_VM["build-vm-driver.yml"]
        SECURITY["security-scan.yml"]
        INTEG["integration-runner.yml"]
    end
    
    subgraph "Publish Phase"
        TAG_DEV["tag-ghcr-dev"]
        GH_REL["GitHub Release"]
    end
    
    PUSH_MAIN --> COMP_VER
    PUSH_TAG --> COMP_VER
    DISPATCH --> COMP_VER
    
    COMP_VER --> RELEASE_PY
    RELEASE_PY --> BUILD_BIN
    RELEASE_PY --> BUILD_VM
    
    BUILD_BIN --> SECURITY
    BUILD_BIN --> INTEG
    INTEG --> GEN_SUMMARY
    
    BUILD_BIN --> TAG_DEV
    BUILD_VM --> GH_REL
```
**Pipeline Execution Flow**

The release pipeline executes in several phases: version computation, build, qualification/test, and publish. Version computation runs once at workflow start using `tasks/scripts/release.py` to avoid race conditions [.github/workflows/release-dev.yml:20-35](). Build jobs run in parallel, producing binaries, VM drivers, and Docker images [.github/workflows/release-dev.yml:62-103](). The qualification and test phase includes security scans and various integration and E2E tests, which gate the release process. Finally, artifacts are published to GHCR, GitHub Releases, and package repositories.

Sources: [.github/workflows/release-dev.yml:1-198](), [.github/workflows/release-tag.yml:1-181](), [tasks/scripts/release.py]()

---

## Version Computation and Release Workflows

OpenShell uses a unified version computation system. The `tasks/scripts/release.py` script derives versions from Git metadata and transforms them for different toolchains. This script is central to ensuring consistent versioning across all artifacts. It handles stable releases, pre-releases, and development builds, adapting the version string to the specific requirements of Python, Cargo, npm, Debian, and RPM ecosystems.

### Version Formats

| Target | Flag | Example | Purpose |
|--------|------|---------|---------|
| Python | `--python` | `0.1.0.dev3` | PEP 440 compliant for `uv` and wheels |
| Cargo | `--cargo` | `0.1.0-dev.3` | SemVer for Rust crate manifests |
| npm | `--npm` | `0.1.0-dev.3.gabcdef` | SemVer 2.0 for TypeScript SDK |
| Debian | `--deb` | `0.1.0~dev3` | Apt-compatible versioning |
| RPM Version | `--rpm-version` | `0.1.0` | RedHat package versioning |
| RPM Release | `--rpm-release` | `0.dev.108.g152d05940` | RedHat package release identifier |

OpenShell maintains primary release workflows for continuous development and stable versioning. These workflows are defined as GitHub Actions and manage the entire lifecycle from code commit to artifact publication. They include `release-dev.yml` for `main` branch builds [.github/workflows/release-dev.yml:3-5](), `release-tag.yml` for official versioned releases, `release-auto-tag.yml`, and `release-canary.yml`.

For details on version formats, release-tag, release-dev, release-auto-tag, and release-canary workflows with qualification gating, see [Version Computation and Release Workflows](#13.1).

Sources: [.github/workflows/release-tag.yml:41-52](), [.github/workflows/release-dev.yml:30-61](), [tasks/scripts/release.py]()

---

## Binary, Container and Package Builds

The build system produces a comprehensive suite of artifacts. Rust binaries are compiled natively or via `cargo zigbuild` for the target architecture, then staged in `deploy/docker/.build/prebuilt-binaries/` before being copied into minimal distroless or Alpine images. This approach ensures small, secure, and reproducible container images. The system leverages Buildx for multi-platform builds, allowing a single workflow to produce images for both `amd64` and `arm64` architectures.

```mermaid
graph LR
    subgraph "Code Entity Space"
        CARGO["cargo build / cargo zigbuild"]
        VM_BUILD["tasks/scripts/vm/build-libkrun.sh"]
        PKG_SNAP["tasks/rust.toml [build:rust:snap]"]
    end
    
    subgraph "Artifact Staging"
        BINS["Static Binaries & Wheels"]
        VM_KERN["VM Runtime & kernel.c"]
        DOCKER_IMG["Docker Images (GHCR)"]
    end
    
    CARGO --> BINS
    VM_BUILD --> VM_KERN
    PKG_SNAP --> DOCKER_IMG
```
**Build Entity Mappings**

- **Binaries**: Static `openshell` CLI (musl), GNU-linked `openshell-gateway` (glibc 2.28), `openshell-conformance-cli`, and `openshell-driver-vm` built via `tasks/rust.toml` [.github/workflows/release-tag.yml:90-131]().
- **Containers**: Gateway, Sandbox, and Supervisor images for `amd64` and `arm64`.
- **VM Assets**: Bundled `libkrun`, `gvproxy`, and kernel firmware for the VM runtime compiled via `.github/workflows/release-vm-kernel.yml` [.github/workflows/release-vm-kernel.yml:55-56]().
- **CI Images**: Specialized Docker images used for running CI jobs, defined in `ghcr.io/nvidia/openshell/ci` [.github/workflows/release-dev.yml:25]().

For details on rust binary builds, docker image builds, prebuilt binary staging, VM driver/kernel builds, and CI image creation, see [Binary, Container and Package Builds](#13.2).

Sources: [.github/workflows/release-tag.yml:90-131](), [.github/workflows/release-dev.yml:62-103](), [.github/workflows/release-vm-kernel.yml:55-64](), [tasks/rust.toml:30-36]()

---

## Packaging and Distribution

Artifacts are distributed through multiple channels to ensure broad availability and ease of consumption.

- **GHCR**: Multi-arch container images are published to `ghcr.io/nvidia/openshell` with appropriate tags (e.g., `:dev`, `:latest`, `X.Y.Z`).
- **GitHub Releases**: Stable and development release assets, including CLI binaries, Python wheels, and VM runtimes, are attached to GitHub Releases.
- **Packaging**: Debian (`.deb`), RPM (`.rpm` via `openshell.spec` and Packit), Snap (`.snap`), and Python Wheels (`.whl`) packages are built and published. Helm OCI charts are also packaged.
- **SDK Packages**: SDKs for Python (`tasks/python.toml`), Go, TypeScript, and Rust are packaged and published to their respective package managers.

For details on deb, rpm, snap, Homebrew, man pages, Helm OCI charts, GHCR publishing, and SDK package publishing, see [Packaging and Distribution](#13.3).

Sources: [.github/workflows/release-tag.yml:175-177](), [.github/workflows/release-dev.yml:175-197](), [tasks/python.toml:13-31]()

---

## CI Gates and Security Scanning

OpenShell's CI/CD pipeline incorporates robust gating mechanisms and security scanning to ensure code quality and integrity.

### CI Gates

- **Branch Checks**: Automatically run on mirrored pull request commits to internal `pull-request/<N>` branches [.github/workflows/branch-checks.yml:6-9]().
- **Required CI Gates**: Posts PR-head statuses to verify the mirror exists, is current, and ran expected push-based workflows [CI.md:16]().
- **E2E Label Gating**: End-to-end test suites are opt-in, triggered by labels like `test:e2e`, `test:e2e-gpu`, and `test:e2e-kubernetes` [.github/workflows/branch-e2e.yml:46-49]().
- **Protobuf Compatibility Checks**: Ensures backward and forward compatibility of Protobuf API definitions using `buf` tooling and `tasks/scripts/check_proto_compatibility.py` [CI.md:20-35]().

### Security Scanning

- **CodeQL**: Static analysis for code vulnerabilities.
- **Trivy**: Scans container images for known vulnerabilities.
- **cargo-deny**: Enforces Rust dependency policies, including license compliance and vulnerability checks via `tasks/rust.toml` [tasks/rust.toml:83-96]().
- **zizmor**: A custom tool for security analysis.
- **Codex Security**: An external security scanning service.

For details on branch checks, required CI gates, E2E label gating, protobuf compatibility checks, and security scans (CodeQL, Trivy, cargo-deny, zizmor, Codex Security), see [CI Gates and Security Scanning](#13.4).

Sources: [CI.md:1-99](), [.github/workflows/branch-checks.yml:1-120](), [.github/workflows/branch-e2e.yml:35-50](), [tasks/rust.toml:83-96]()

---

