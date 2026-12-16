<!-- source: DeepWiki mcp.deepwiki.com · repo sjkim1127/Reversecore_MCP · page 7 CI/CD, Docker, and Release Pipeline · fetched 2026-11-16 -->

# CI/CD, Docker, and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/compose-validation.yml](.github/workflows/compose-validation.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/nightly-fuzz.yml](.github/workflows/nightly-fuzz.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/release-metadata.yml](.github/workflows/release-metadata.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/strict-e2e.yml](.github/workflows/strict-e2e.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.base](Dockerfile.base)
- [scripts/smoke_test.py](scripts/smoke_test.py)
- [tests/security/__init__.py](tests/security/__init__.py)
- [tests/security/test_exploit_sandbox.py](tests/security/test_exploit_sandbox.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the continuous integration (CI), containerization architecture, and automated release pipeline for the Reversecore MCP project. The infrastructure ensures that every commit, pull request, and release meets strict security boundaries, API hygiene standards, and cross-platform compatibility requirements before deployment to production registries.

For full technical details, consult the child pages:
- **CI Pipeline:** [CI Pipeline — Linting, Testing, and Security Scanning](#7.1)
- **Docker Architecture:** [Docker Architecture — Base Image, Runtime Container, and Compose](#7.2)
- **Release Process:** [Release Process — PyPI, OCI, MCP Registry, and Supply Chain Security](#7.3)

Sources: [.github/workflows/main.yml:1-32](), [Dockerfile:1-35]()

---

## High-Level CI/CD Workflow Architecture

The CI/CD pipeline is orchestrated via GitHub Actions workflows [.github/workflows/main.yml:1-183](), [.github/workflows/release.yml:1-201](), and [.github/workflows/strict-e2e.yml:1-43](). It divides verification into parallel safety gates, multi-version unit tests, secure container image builds, and automated cryptographic signing during releases.

Diagram: CI/CD Pipeline Execution Topology
```mermaid
graph TD
    PR["Pull Request / Push"] --> Lint["lint-and-security job"]
    PR --> Unit["unit-and-integration-tests job"]
    PR --> StrictE2E["strict-e2e job"]
    
    Lint -->|Ruff, Mypy, Bandit, Gitleaks| Gate1[Pass]
    Unit -->|Pytest, Coverage| Gate2[Pass]
    StrictE2E -->|Docker Compose, Smoke Tests| Gate3[Pass]
    
    Gate1 & Gate2 & Gate3 --> Release["Tag Push (v*.*.*)"]
    Release --> Build["build job (Twine & SBOM)"]
    Build --> PubPyPI["publish-pypi job"]
    Build --> PubOCI["publish-oci job"]
    Build --> PubMCP["publish-mcp-registry job"]
```
Sources: [.github/workflows/main.yml:36-140](), [.github/workflows/release.yml:20-192]()

---

## 7.1 CI Pipeline — Linting, Testing, and Security Scanning

The continuous integration pipeline (`lint-and-security`) runs fast parallel validation checks on every push and pull request [.github/workflows/main.yml:36-112](). It executes static analysis via `ruff` [.github/workflows/main.yml:71-75](), type checking via `mypy` [.github/workflows/main.yml:77-78](), and vulnerability scans via `pip-audit` [.github/workflows/main.yml:109-110]() and `bandit` [.github/workflows/main.yml:106-107](). Furthermore, custom repository hygiene scripts ensure API schema compatibility and metadata synchronization.

For detailed information regarding test matrix configurations, CodeQL integration, the exploit safety gate, ClusterFuzzLite, and nightly deep fuzzing via Hypothesis [.github/workflows/nightly-fuzz.yml:1-51](), see [CI Pipeline — Linting, Testing, and Security Scanning](#7.1).

Sources: [.github/workflows/main.yml:36-112](), [.github/workflows/nightly-fuzz.yml:43-51]()

---

## 7.2 Docker Architecture — Base Image, Runtime Container, and Compose

Containerization is split between a heavy, rarely changing base image (`Dockerfile.base`) and a lightweight application container (`Dockerfile`) [.github/Dockerfile:1-27](). `Dockerfile.base` compiles native dependencies from source—including YARA [Dockerfile.base:69-83](), radare2 [Dockerfile.base:88-101](), and r2ghidra [Dockerfile.base:106-119]()—to guarantee Debian Bookworm compatibility and eliminate runtime toolchain bloat.

Diagram: Docker Multi-Stage Build Architecture
```mermaid
graph LR
    Toolchain["compiler-toolchain stage"] --> Yara["compiler-yara stage"]
    Toolchain --> R2["compiler-r2 stage"]
    Toolchain --> Pip["compiler-pip stage"]
    R2 --> R2Ghidra["compiler-r2ghidra stage"]
    
    Yara & R2Ghidra & Pip --> BaseImage["base stage (Dockerfile.base)"]
    BaseImage --> AppContainer["runtime stage (Dockerfile)"]
    AppContainer --> SmokeTest["scripts/smoke_test.py"]
```
Sources: [Dockerfile.base:25-146](), [Dockerfile:23-27](), [scripts/smoke_test.py:1-37]()

For full details on the multi-stage compiler topology, `docker-compose.yml` profiles for `x86` and `arm64`, and 26-layer smoke test validation [scripts/smoke_test.py:3-34](), see [Docker Architecture — Base Image, Runtime Container, and Compose](#7.2).

Sources: [Dockerfile.base:1-230](), [Dockerfile:1-72](), [scripts/smoke_test.py:1-34]()

---

## 7.3 Release Process — PyPI, OCI, MCP Registry, and Supply Chain Security

The release workflow is triggered exclusively by semver version tags (`v*.*.*`) pushed to the `main` branch [.github/workflows/release.yml:3-7](). It builds Python wheel and source distributions [.github/workflows/release.yml:52-54](), publishes packages to PyPI via Trusted Publishing with build attestations [.github/workflows/release.yml:86-108](), builds multi-architecture OCI images (`linux/amd64`, `linux/arm64`) pushed to `ghcr.io` [.github/workflows/release.yml:149-164](), and registers server metadata with the official MCP Registry [.github/workflows/release.yml:165-201](). Supply chain integrity is maintained through CycloneDX/SPDX SBOM generation [.github/workflows/release.yml:66-85]() and provenance attestation.

For complete coverage of the release steps, tag verification scripts, keyless signing, and registry validation, see [Release Process — PyPI, OCI, MCP Registry, and Supply Chain Security](#7.3).

Sources: [.github/workflows/release.yml:1-201]()

---

