<!-- source: DeepWiki mcp.deepwiki.com · repo volcengine/OpenViking · page 9 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/_build.yml](.github/workflows/_build.yml)
- [.github/workflows/_codeql.yml](.github/workflows/_codeql.yml)
- [.github/workflows/_publish.yml](.github/workflows/_publish.yml)
- [.github/workflows/_test_full.yml](.github/workflows/_test_full.yml)
- [.github/workflows/_test_lite.yml](.github/workflows/_test_lite.yml)
- [.github/workflows/build-docker-image.yml](.github/workflows/build-docker-image.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/schedule.yml](.github/workflows/schedule.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [crates/ragfs-python/Cargo.toml](crates/ragfs-python/Cargo.toml)
- [openviking/pyagfs/__init__.py](openviking/pyagfs/__init__.py)
- [openviking/pyagfs/exceptions.py](openviking/pyagfs/exceptions.py)
- [openviking/storage/vectordb/utils/str_to_uint64.py](openviking/storage/vectordb/utils/str_to_uint64.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [tests/misc/test_abi3_packaging_config.py](tests/misc/test_abi3_packaging_config.py)
- [tests/misc/test_bot_dependency_compatibility.py](tests/misc/test_bot_dependency_compatibility.py)
- [tests/misc/test_docker_workflow_native_multiarch.py](tests/misc/test_docker_workflow_native_multiarch.py)
- [tests/misc/test_pyagfs_loader.py](tests/misc/test_pyagfs_loader.py)
- [tests/misc/test_root_docker_image_packaging.py](tests/misc/test_root_docker_image_packaging.py)
- [tests/parse/test_ast_extractor.py](tests/parse/test_ast_extractor.py)
- [tests/vectordb/test_str_to_uint64.py](tests/vectordb/test_str_to_uint64.py)
- [uv.lock](uv.lock)

</details>



This guide provides a comprehensive overview for developers contributing to or extending OpenViking. It covers the environment requirements, the multi-language build system (Python, C++, Rust), and the standards for testing and code quality.

**Related pages:**
- [Development Environment Setup](#9.1) — Detailed toolchain installation and IDE configuration.
- [Building from Source](#9.2) — Deep dive into the `setup.py` orchestration and artifact generation.
- [Testing Strategy](#9.3) — Test organization, fixtures, and coverage requirements.
- [Code Quality and Documentation Site](#9.4) — Linting, formatting, and type-checking rules.

---

## Development Environment Overview

OpenViking's hybrid architecture requires a multi-language toolchain. While pre-compiled wheels are provided for common platforms (Windows x86_64, macOS x86_64/arm64, and Linux x86_64/arm64), developers modifying core components need the following:

| Language/Tool | Minimum Version | Purpose |
| :--- | :--- | :--- |
| **Python** | 3.10+ | Core SDK, service layer, and orchestration [pyproject.toml:15-15]() |
| **Rust** | 1.91.1+ | High-performance CLI and `ragfs-python` bridge [Dockerfile:5-5]() |
| **C++** | GCC 9+ / Clang 11+ | Native vector extensions (C++17) [Makefile:76-88]() |
| **Go** | 1.22+ | Only for development under `sdk/go` |
| **CMake** | 3.15+ | Build system for C++ extensions [pyproject.toml:5-5]() |
| **Node.js** | 24+ | Building the Web Studio and plugin testing [Dockerfile:8-8]() |

For a step-by-step setup guide using `uv`, see [Development Environment Setup](#9.1).

**Sources:** [pyproject.toml:1-15](), [Dockerfile:5-8](), [Makefile:76-88]()

---

## Build System Architecture

OpenViking uses a custom build process to orchestrate the compilation of native artifacts across different languages. The Python package bundles these artifacts to provide a seamless installation experience.

### Build Orchestration Flow

The following diagram bridges the high-level build stages to the specific code entities and the resulting filesystem artifacts packaged into the Python distribution.

```mermaid
graph TD
    subgraph "Orchestration (Build System)"
        PJT[("pyproject.toml")]
        SPY[("setup.py")]
        OVBE[("OpenVikingBuildExt")]
        PJT --> SPY
        SPY --> OVBE
    end

    subgraph "Native Build Stages"
        BOA[("build_ov_cli_artifact")]
        BRPA[("build_ragfs_python_artifact")]
        BEC[("build_extension (C++)")]
        OVBE --> BOA
        OVBE --> BRPA
        OVBE --> BEC
    end

    subgraph "Toolchains & Code Entities"
        SRC_CPP["src/ (C++ Engine)"]
        CR_RAGFS_PY["crates/ragfs-python"]
        CR_OV_CLI["crates/ov_cli"]
        BEC -- "CMake/C++17" --> SRC_CPP
        BRPA -- "Maturin/Cargo" --> CR_RAGFS_PY
        BOA -- "Cargo" --> CR_OV_CLI
    end

    subgraph "Packaged Artifacts (openviking/)"
        OV_VEC_SO["openviking/storage/vectordb/engine/*.so"]
        OV_LIB_RAGFS_SO["openviking/lib/ragfs_python*.so"]
        OV_BIN_OV["openviking/bin/ov"]
        SRC_CPP --> OV_VEC_SO
        CR_RAGFS_PY --> OV_LIB_RAGFS_SO
        CR_OV_CLI --> OV_BIN_OV
    end

    OV_VEC_SO --> PW[("Python Wheel")]
    OV_LIB_RAGFS_SO --> PW
    OV_BIN_OV --> PW
```

**Sources:** [pyproject.toml:1-9](), [pyproject.toml:220-231](), [setup.py:106-116]()

### Build Controls
The build system supports selective compilation. Developers modifying the **RAGFS Rust binding**, the bundled **Rust CLI**, or the **C++ extensions** should use the force-reinstall command to trigger native rebuilds: `uv pip install -e . --force-reinstall` [Makefile:101-104](). The `setup.py` script orchestrates these builds, including the `ov` CLI binary and the `ragfs_python` native extension [setup.py:110-112](). For details on handling build artifacts and troubleshooting, see [Building from Source](#9.2).

**Sources:** [Makefile:101-104](), [setup.py:110-112](), [pyproject.toml:1-9]()

---

## Testing and Quality Assurance

OpenViking maintains a rigorous testing and code quality pipeline to ensure reliability across its multi-language components.

### Testing Tiers
The test suite is organized within the `tests/` directory.
*   **Unit Tests:** Validate individual services, parsers, and storage backends.
*   **Integration Tests:** End-to-end workflows, including `test_quick_start_lite.py` and `oc2ov_test` scenarios.
*   **API Tests:** Scenarios for the HTTP API, located in `tests/api_test/`.
*   **Coverage:** Automated coverage reporting via `pytest-cov` targeting the `openviking` package [pyproject.toml:97-97]().

For details on running tests and using fixtures, see [Testing Strategy](#9.3).

### Code Quality Tools
OpenViking enforces standards through automated tooling:
*   **Ruff:** Handles linting, formatting, and import sorting with a 100-character line limit [pyproject.toml:111-111]().
*   **Mypy:** Performs static type checking for the Python codebase, targeting Python 3.10 [pyproject.toml:240-240]().
*   **Pre-commit:** Automated checks integrated into the CI pipeline.

For contribution guidelines and linting rules, see [Code Quality and Documentation Site](#9.4).

**Sources:** [pyproject.toml:97-97](), [pyproject.toml:111-111](), [pyproject.toml:240-240]()

---

## Development Data Flow

The following diagram illustrates how a developer's code changes flow from the local environment through the automated CI/CD pipeline to distribution.

```mermaid
graph LR
    subgraph "Local Workspace"
        SC[("Source Code")]
        RF[("ruff")]
        MP[("mypy")]
        PT[("pytest")]
        US[("uv sync")]

        SC --> RF
        SC --> MP
        SC --> PT
        SC --> US
    end

    subgraph "GitHub Actions CI"
        PR[("Pull Request")]
        CDJ[("Check-Deps Job")]
        BJ[("Build Job")]
        TLJ[("Test-Lite Job")]

        PR --> CDJ
        CDJ -- "if changed" --> BJ
        BJ --> TLJ
    end

    subgraph "Distribution"
        RW[("Release Workflow")]
        PYPI[("PyPI / TestPyPI")]
        GHCR[("GitHub Container Registry")]

        TLJ -- "Merge & Tag" --> RW
        RW --> PYPI
        RW --> GHCR
    end

    PT -- "git push" --> PR
```

**Sources:** [pyproject.toml:110-111](), [pyproject.toml:240-240](), [pyproject.toml:92-103]()

---

## Quick Reference: Common Commands

| Task | Command |
| :--- | :--- |
| **Install Dependencies** | `uv sync --all-extras` |
| **Native Rebuild** | `uv pip install -e . --force-reinstall` [Makefile:101-104]() |
| **Run All Tests** | `pytest` |
| **Format Code** | `ruff format openviking/` |
| **Type Check** | `mypy openviking/` [pyproject.toml:240-240]() |
| **Build Rust CLI** | `cargo build --release --manifest-path crates/ov_cli/Cargo.toml` [setup.py:190-190]() |

**Sources:** [Makefile:101-104](), [pyproject.toml:240-240](), [setup.py:190-190]()

---

