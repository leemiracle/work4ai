<!-- source: DeepWiki mcp.deepwiki.com · repo flashinfer-ai/flashinfer · page 7 Build System and Installation · fetched 2026-11-17 -->

# Build System and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-doc.yml](.github/workflows/build-doc.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [docs/.gitignore](docs/.gitignore)
- [docs/Makefile](docs/Makefile)
- [docs/api/mhc.rst](docs/api/mhc.rst)
- [docs/build_docs.sh](docs/build_docs.sh)
- [docs/cli.rst](docs/cli.rst)
- [docs/conf.py](docs/conf.py)
- [docs/design_docs/jit_cache_provider_wheels.md](docs/design_docs/jit_cache_provider_wheels.md)
- [docs/index.rst](docs/index.rst)
- [docs/installation.rst](docs/installation.rst)
- [docs/make.bat](docs/make.bat)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/tutorials/recursive_attention.rst](docs/tutorials/recursive_attention.rst)
- [docs/wrap_run_llm.py](docs/wrap_run_llm.py)
- [flashinfer/__main__.py](flashinfer/__main__.py)
- [flashinfer/collect_env.py](flashinfer/collect_env.py)
- [flashinfer/version.py](flashinfer/version.py)
- [pyproject.toml](pyproject.toml)
- [scripts/check_cake_build_manifests.py](scripts/check_cake_build_manifests.py)
- [tests/cli/test_cli_cmds.py](tests/cli/test_cli_cmds.py)
- [version.txt](version.txt)

</details>



This page provides a high-level overview of FlashInfer's build system architecture, package structure, installation workflows, and build configuration. FlashInfer uses a layered multi-package approach and supports both Just-In-Time (JIT) and Ahead-of-Time (AOT) compilation for its high-performance GPU kernels tailored for large language model inference [README.md:18]().

For detailed, focused information, please refer to the child pages:
- [Package Structure and Dependencies](#7.1) — Multi-package architecture (`flashinfer-python`, `flashinfer-cubin`, `flashinfer-jit-cache`), `pyproject.toml`, submodules, and licenses.
- [Installation Guide](#7.2) — Detailed installation instructions (`pip`, source, editable, devcontainer), CUDA requirements, and environment setup.
- [CI/CD and Release Workflows](#7.3) — CI pipeline, Docker image building, CUDA version matrix, and release automation.
- [Native Build with CMake](#7.4) — CMake and `build_backend.py` configuration, build flags, native compilation, and third-party dependencies.

---

## Build System Overview

FlashInfer’s build system supports two primary compilation modes:
- **JIT Compilation:** Kernels are compiled dynamically at runtime using Ninja [flashinfer/__main__.py:46]() and Jinja templates based on the target GPU architecture and workload specifics.
- **AOT Compilation:** Kernels are pre-compiled and distributed as binary `.cubin` files or pre-built shared libraries (`flashinfer-cubin` and `flashinfer-jit-cache`) for fast startup and offline use [README.md:95-100]().

### Core Components and Code Entities

The build and installation architecture connects user-facing package management with backend compilation scripts and metadata registries.

Title: FlashInfer Build System Code Entity Mapping

```mermaid
graph TD
    subgraph "Python Interface Space"
        CLI["flashinfer.__main__.cli"]
        MAIN_PY["flashinfer/__main__.py"]
    end

    subgraph "Build Backend & Configuration"
        BUILD_BACKEND["build_backend.py"]
        PYPROJECT["pyproject.toml"]
        VERSION["flashinfer.version.__version__"]
    end

    subgraph "Artifact & JIT Core"
        ARTIFACTS["flashinfer.artifacts.download_artifacts"]
        JIT_REGISTRY["flashinfer.jit.jit_spec_registry"]
        CUBIN_LOADER["flashinfer.jit.cubin_loader"]
    end

    CLI -->|"Invokes"| MAIN_PY
    MAIN_PY -->|"Triggers"| ARTIFACTS
    MAIN_PY -->|"Queries"| JIT_REGISTRY
    BUILD_BACKEND -->|"Reads metadata"| PYPROJECT
    BUILD_BACKEND -->|"Embeds version"| VERSION
    CUBIN_LOADER -->|"Loads binaries"| ARTIFACTS
```

Sources: [pyproject.toml:15-53](), [flashinfer/__main__.py:40-68](), [flashinfer/version.py:1-1]()

---

## Package Structure

FlashInfer distributes its codebase and artifacts across multiple interdependent Python packages defined in `pyproject.toml` [pyproject.toml:15-53]() and managed via the CLI [flashinfer/__main__.py:40-48]():

- **`flashinfer-python`**: Core package providing Python APIs, JIT engine, source headers (`csrc`), and vendored third-party libraries (`cutlass`, `cccl`, `spdlog`) [pyproject.toml:16-28,78-85]().
- **`flashinfer-cubin`**: Contains pre-compiled CUDA binary kernels (`.cubin` files) for all supported architectures [README.md:98-99]().
- **`flashinfer-jit-cache`**: CUDA-specific shim package installing architecture-specific pre-built kernel provider wheels [README.md:99-100]().

For a full description of the multi-package architecture, third-party submodules, and dependencies, see [Package Structure and Dependencies](#7.1).

Sources: [pyproject.toml:15-85](), [README.md:95-100]()

---

## Installation and CLI Workflows

FlashInfer provides flexible installation methods ranging from quick PyPI installs to source builds [docs/installation.rst:25-149](). The command-line interface (`flashinfer`) manages pre-compiled binaries, JIT cache wheels, and configuration verification [docs/cli.rst:3-202]().

### Installation Workflow Mapping

Title: CLI Installation Workflow Entity Mapping

```mermaid
graph TD
    subgraph "CLI Commands (flashinfer.__main__.py)"
        CMD_SHOW["flashinfer show-config"]
        CMD_DOWNLOAD["flashinfer download-kernels"]
        CMD_CUBIN["flashinfer install-cubin-wheel"]
        CMD_JIT["flashinfer install-jit-cache-wheel"]
    end

    subgraph "Runtime Implementation"
        GET_STATUS["flashinfer.artifacts.get_artifacts_status"]
        DL_ART["flashinfer.artifacts.download_artifacts"]
        DETECT_CUDA["flashinfer.__main__._detect_cuda_version"]
        RESOLVE_JIT["flashinfer.__main__._resolve_jit_cache_cuda_version"]
    end

    CMD_SHOW -->|"Calls"| GET_STATUS
    CMD_DOWNLOAD -->|"Executes"| DL_ART
    CMD_CUBIN -->|"Calls pip helper"| DL_ART
    CMD_JIT -->|"Uses"| DETECT_CUDA
    CMD_JIT -->|"Resolves"| RESOLVE_JIT
```

For detailed installation instructions, CUDA version matrices, Docker container setup, and editable installs, see [Installation Guide](#7.2).

Sources: [flashinfer/__main__.py:40-138](), [docs/cli.rst:60-202](), [docs/installation.rst:25-149]()

---

## CI/CD and Release Workflows

FlashInfer utilizes continuous integration pipelines to validate correctness across multiple GPU architectures (SM 7.5 to SM 12.x) [README.md:63-73](), build multi-architecture wheels, and publish PEP 503 compliant package repositories [scripts/update_whl_index.py:1-205](). Workflows include automated testing on GitHub Actions and release tag verification against `version.txt` [.github/workflows/build-doc.yml:48-70]().

For comprehensive documentation on the CI pipeline, Docker image building, and CUDA version matrices under `ci/`, see [CI/CD and Release Workflows](#7.3).

Sources: [.github/workflows/build-doc.yml:36-90](), [scripts/update_whl_index.py:1-205](), [version.txt:1-1]()

---

## Native Build with CMake

Native compilation and packaging are orchestrated via `build_backend.py` [pyproject.toml:51]() alongside CMake configurations. This mechanism builds custom kernels, manages third-party submodules (`CUTLASS`, `cccl`, `nixl`) [3rdparty/]() and configures compute capability targets for specialized environments.

For exact build flags, native compilation steps, and container build scripts, see [Native Build with CMake](#7.4).

Sources: [pyproject.toml:49-53](), [build_backend.py:1-50]()

---

# Summary

This section has provided an overview of the FlashInfer build system and installation framework, highlighting package structure, CLI management utilities, CI/CD pipelines, and native CMake builds. For in-depth instructions, refer to the child pages linked throughout this document.

---

# References

- README.md:18, 63-100
- pyproject.toml:15-85
- flashinfer/__main__.py:40-138
- docs/installation.rst:25-149
- docs/cli.rst:3-202
- .github/workflows/build-doc.yml:36-90
- version.txt:1-1

Sources: [README.md](), [pyproject.toml](), [flashinfer/__main__.py](), [docs/installation.rst](), [docs/cli.rst](), [.github/workflows/build-doc.yml](), [version.txt]()

---

