<!-- source: DeepWiki mcp.deepwiki.com · repo mitmproxy/mitmproxy · page 6 Build and Release Process · fetched 2026-11-16 -->

# Build and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/autofix.yml](.github/workflows/autofix.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [MANIFEST.in](MANIFEST.in)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document describes mitmproxy's build, testing, packaging, and release infrastructure. It covers the development setup, testing frameworks, CI/CD pipelines, build artifact generation, automated release procedures, and distribution channels. For detailed information about individual sub-topics, see the respective child pages: [Development and Testing](#6.1), [Packaging and Distribution](#6.2), and [Frontend Build System](#6.3).

Sources: [.github/workflows/main.yml:1-60](), [pyproject.toml:1-111]()

## Overview

Mitmproxy's build and release process is fully automated through GitHub Actions, producing multiple distribution formats including Python wheels, standalone binaries, platform-specific installers, and Docker images. The system supports Python 3.12+ across Windows, macOS, and Linux [.github/workflows/main.yml:37-52]().

Key components are defined across configuration and workflow files:
- **Package Manager**: `uv` manages dependency resolution, virtual environments, and lockfile synchronization via `uv.lock` [.github/workflows/main.yml:30-31](), [.github/workflows/autofix.yml:19-21]().
- **Testing and Quality**: `pytest`, `tox`, `mypy`, and `ruff` are configured in `pyproject.toml` and orchestrated via CI workflows [.github/workflows/main.yml:21-36](), [pyproject.toml:62-93]().
- **Build and Packaging**: `PyInstaller` and platform-specific packaging scripts generate standalone executables and installers [release/build.py:120-133](), [pyproject.toml:68]().

```mermaid
graph TB
    subgraph "Configuration_Layer"
        PyProject["pyproject.toml"]
        UVLock["uv.lock"]
    end
    
    subgraph "Automation_Layer"
        MainWorkflow[".github/workflows/main.yml"]
        AutoFixWorkflow[".github/workflows/autofix.yml"]
        ReleaseWorkflow[".github/workflows/release.yml"]
    end
    
    subgraph "Execution_Scripts"
        BuildPy["release/build.py"]
        ReleasePy["release/release.py"]
    end
    
    PyProject --> MainWorkflow
    UVLock --> MainWorkflow
    AutoFixWorkflow --> UVLock
    MainWorkflow --> BuildPy
    ReleaseWorkflow --> ReleasePy
    BuildPy -.-> PyProject
```
Sources: [.github/workflows/main.yml:1-60](), [.github/workflows/autofix.yml:1-41](), [.github/workflows/release.yml:1-35](), [pyproject.toml:1-111]()

## Development Workflow

The development workflow relies on `uv` for environment management and `tox` for running isolated test environments [.github/workflows/main.yml:30-35](). Developers can execute tool entry points defined in `pyproject.toml` directly or within virtual environments [.github/workflows/main.yml:30-31](), [pyproject.toml:101-105]().

Common development tasks include syncing dependencies with `uv sync`, running code style checks with `ruff`, and executing tests via `pytest` or `tox` [.github/workflows/main.yml:30-36](), [.github/workflows/autofix.yml:23-24]().

```mermaid
graph TB
    subgraph "Environment_Setup"
        Checkout["git_checkout"]
        SetupUV["mhils/workflows/setup-uv"]
        UVSync["mhils/workflows/uv-sync"]
    end
    
    subgraph "Local_Validation"
        RuffCheck["ruff_check"]
        PyTestRun["pytest"]
        ToxEnv["tox_-e_lint"]
    end
    
    Checkout --> SetupUV --> UVSync
    UVSync --> RuffCheck
    UVSync --> PyTestRun
    UVSync --> ToxEnv
```
Sources: [.github/workflows/main.yml:30-36](), [.github/workflows/autofix.yml:16-25](), [pyproject.toml:62-93]()

## Testing Infrastructure

For detailed information on the testing setup, test helpers (`taddons`, `tflow`, `tutils`), individual coverage testing, benchmarks, and CI/CD workflows, see [Development and Testing](#6.1).

Mitmproxy utilizes `pytest` alongside `tox` to execute comprehensive test suites across multiple Python versions and environments specified in `pyproject.toml` [.github/workflows/main.yml:21-36](), [pyproject.toml:142-153]().

Sources: [.github/workflows/main.yml:21-65](), [pyproject.toml:142-208]()

## CI/CD Pipeline

The primary CI pipeline defined in `.github/workflows/main.yml` automates code linting, type checking, multi-version testing, binary builds, and distribution artifact generation [.github/workflows/main.yml:1-184]().

```mermaid
graph TB
    subgraph "CI_Triggers"
        PushEvent["push"]
        PREvent["pull_request"]
    end
    
    subgraph "Jobs_Definition"
        ToxJob["job:tox"]
        TestJob["job:test"]
        BuildJob["job:build"]
        WheelJob["job:build-wheel"]
    end
    
    PushEvent --> ToxJob
    PREvent --> ToxJob
    ToxJob --> TestJob
    TestJob --> BuildJob
    TestJob --> WheelJob
```
Sources: [.github/workflows/main.yml:1-184](), [release/build.py:1-145]()

## Packaging and Distribution

For detailed information on the release process, PyInstaller configuration, platform-specific installers (MSIX, InstallBuilder, macOS), Docker images, S3/R2 deployment, and binary self-testing, see [Packaging and Distribution](#6.2).

Distribution packages are built using `release/build.py` and `PyInstaller`, generating platform-specific standalone binaries, wheel files, and installers that undergo automated verification in containerized test environments [.github/workflows/main.yml:66-184](), [release/build.py:120-151]().

Sources: [.github/workflows/main.yml:66-184](), [release/build.py:120-232]()

## Release and Automation

Releases are managed via `.github/workflows/release.yml`, which invokes `release/release.py` to handle version bumping, changelog updates, and publishing [.github/workflows/release.yml:1-35](). Additionally, `autofix.ci` automatically enforces code formatting (`ruff`), lockfile synchronization (`uv lock`), and asset generation (`web/gen/all`) on pull requests [.github/workflows/autofix.yml:1-41]().

Sources: [.github/workflows/release.yml:1-35](), [.github/workflows/autofix.yml:1-41](), [release/release.py:1-150]()

## Frontend Build System

For detailed information on the web frontend build process, TypeScript compilation, React development, Jest testing, and asset generation (`web/gen`), see [Frontend Build System](#6.3).

The web UI (`mitmweb`) builds via Node.js and Vite, with frontend unit tests integrated into CI through the `test-web-ui` job [.github/workflows/main.yml:153-176](), [web/README.md:1-13]().

Sources: [.github/workflows/main.yml:153-176](), [web/README.md:1-13]()

---

