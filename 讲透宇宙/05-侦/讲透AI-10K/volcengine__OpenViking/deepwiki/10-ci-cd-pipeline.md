<!-- source: DeepWiki mcp.deepwiki.com · repo volcengine/OpenViking · page 10 CI/CD Pipeline · fetched 2026-11-19 -->

# CI/CD Pipeline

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



The OpenViking project implements a comprehensive Continuous Integration and Continuous Deployment (CI/CD) system using GitHub Actions. This system provides automated testing, building, and releasing for multiple platforms and components including Python packages, C++ vector extensions, Go-based file servers, and Docker images. The CI/CD architecture is designed with a modular, tiered approach that optimizes for fast developer feedback while ensuring production quality.

For information about the overall development workflow and contribution process, see [Development Guide](#9). For details about the build process itself, see [Building from Source](#9.2).

---

## Overview

The CI/CD system consists of three tiers of automation:

1.  **Pull Request Checks** — Fast feedback with lint checks, lite tests, and smart dependency-based build triggering. For details, see [Pull Request Workflow](#10.1).
2.  **Main Branch CI** — Comprehensive testing across all platforms and security scanning via CodeQL. For details, see [Testing Workflows](#10.3).
3.  **Release Automation** — Multi-platform builds, PyPI publishing, and multi-arch Docker image creation triggered by tags. For details, see [Release Process](#10.5).

**Sources:** [.github/workflows/release.yml:1-157](), [.github/workflows/pr.yml:1-51](), [.github/workflows/ci.yml:1-27]()

### Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["pull_request:<br/>branches: [main, develop]<br/>paths-ignore: docs/**, **.md"]
        Push["push:<br/>branches: [main]<br/>paths-ignore: docs/**, **.md"]
        Release["release:<br/>types: [published]"]
        Manual["workflow_dispatch"]
        Schedule["schedule:<br/>cron: '0 0 * * 0'"]
    end
    
    subgraph "PR Workflows (pr.yml)"
        PRCheckDeps["job: check-deps<br/>git diff origin/main<br/>PATTERN: pyproject.toml|uv.lock|..."]
        PRBuild["job: build<br/>if: deps_changed == 'true'<br/>uses: _build.yml"]
        PRPluginTests["job: plugin-tests<br/>node --test examples/..."]
        PRLiteTest["job: test-lite<br/>uses: _test_lite.yml"]
    end
    
    subgraph "Main Branch Workflows (ci.yml)"
        CICodeQL["job: security-scan<br/>uses: _codeql.yml"]
        CIFullTest["job: test-full<br/>uses: _test_full.yml"]
    end

    subgraph "Scheduled Workflows (schedule.yml)"
        ScheduleCodeQL["job: security-scan<br/>uses: _codeql.yml"]
    end
    
    subgraph "Release Workflows (release.yml)"
        ReleaseBuild["job: build<br/>if: tag startsWith 'v'<br/>uses: _build.yml"]
        ReleasePermCheck["job: permission-check<br/>github-script: collaborator check"]
        ReleasePyPI["job: publish-pypi<br/>environment: pypi"]
        ReleaseTestPyPI["job: publish-testpypi<br/>environment: testpypi"]
        ReleaseVerifyDocker["job: verify-docker<br/>Wait for build-docker-image.yml"]
    end

    subgraph "Docker Build Workflow (build-docker-image.yml)"
        DockerBuildPush["job: build-and-push-image<br/>matrix: [amd64, arm64]<br/>to GHCR & Docker Hub"]
        DockerCreateManifest["job: create-manifest<br/>Multi-arch manifest"]
    end
    
    subgraph "Artifacts"
        Wheels["python-package-distributions-*<br/>sdist (.tar.gz) + wheels (.whl)"]
        DockerImage["ghcr.io/volcengine/openviking<br/>tags: vX.Y.Z, latest"]
    end
    
    PR --> PRCheckDeps
    PRCheckDeps -->|"deps_changed=true"| PRBuild
    PRCheckDeps -->|"cuvs_changed=true"| PRLiteTest
    PR --> PRPluginTests
    PR --> PRLiteTest

    Push --> CICodeQL
    Push --> CIFullTest
    Push --> DockerBuildPush

    Schedule --> ScheduleCodeQL
    
    Release --> ReleaseBuild
    ReleaseBuild --> ReleasePermCheck
    ReleasePermCheck --> ReleasePyPI
    ReleasePermCheck --> ReleaseTestPyPI
    Release --> ReleaseVerifyDocker

    DockerBuildPush --> DockerCreateManifest
    DockerBuildPush --> DockerImage
    ReleaseBuild --> Wheels
```

**Sources:** [.github/workflows/pr.yml:1-148](), [.github/workflows/ci.yml:1-27](), [.github/workflows/release.yml:1-215](), [.github/workflows/build-docker-image.yml:1-210](), [.github/workflows/schedule.yml:1-14]()

---

## Reusable Workflow Architecture

The CI/CD system implements a DRY (Don't Repeat Yourself) architecture using GitHub Actions' `workflow_call` feature. Core functionality is encapsulated in reusable workflows prefixed with `_`:

| Workflow File | Workflow Name | Purpose |
| :--- | :--- | :--- |
| `_test_lite.yml` | 12. \_Test Suite (Lite) | Fast integration test (`test_quick_start_lite.py`) and cuVS CPU regression |
| `_test_full.yml` | 13. \_Test Suite (Full) | Multi-OS/Python version test matrix |
| `_codeql.yml` | 14. \_CodeQL Scan | Security analysis for Python and C++ |
| `_build.yml` | 15. \_Build Distribution | Multi-platform wheel builds and sdist via `uv` |
| `_publish.yml` | 16. \_Publish Distribution | OIDC-based PyPI/TestPyPI publishing |

These workflows accept JSON-formatted inputs for matrix customization:
*   `os_json`: Platform labels (e.g., `["ubuntu-24.04", "macos-14", "windows-latest"]`) [.github/workflows/_build.yml:7-10]()
*   `python_json`: Python versions (e.g., `["3.10", "3.11", "3.12", "3.13"]`) [.github/workflows/_build.yml:11-15]()

**Sources:** [.github/workflows/_build.yml:1-46](), [.github/workflows/_test_full.yml:1-26](), [.github/workflows/_publish.yml:1-31](), [.github/workflows/_test_lite.yml:1-15](), [.github/workflows/_codeql.yml:1-6]()

---

## Pull Request Workflow

The PR workflow, defined in `.github/workflows/pr.yml` [pr.yml:1-148](), implements a tiered check system. It uses a `check-deps` job to determine if heavy build processes are required by scanning for changes in `pyproject.toml`, `uv.lock`, `setup.py`, `src/CMakeLists.txt`, and `third_party/` directories [pr.yml:156-157](). Additionally, it triggers `cuvs-tests` if vector database adapter code in `openviking/storage/vectordb/` or related files are modified [pr.yml:171-175](). Paths like `docs/**` and image files are ignored to prevent unnecessary CI runs [pr.yml:7-17]().

For details, see [Pull Request Workflow](#10.1).

**Sources:** [.github/workflows/pr.yml:66-175]()

---

## Build System

OpenViking uses a multi-platform build system orchestrated by `_build.yml` [.github/workflows/_build.yml:1-46](). It handles:
*   **Linux Compatibility**: Building in an `ubuntu:20.04` container to ensure compatibility with `glibc 2.31` [.github/workflows/_build.yml:125]().
*   **Multi-Language Compilation**: Compiling C++ extensions via `setup.py build_ext` [Makefile:98]() and checking Rust workspaces like `ragfs-python` via `cargo check` [tests/misc/test_root_docker_image_packaging.py:72-86](). The build process also ensures that `maturin` is used for isolated Rust builds [Makefile:106-139]().
*   **Compiler Overrides**: Honoring environment variables like `CC=clang` and `CXX=clang++` during extension building [.github/workflows/_build.yml:152-156]().
*   **Version Management**: Using `setuptools_scm` to dynamically detect versions from Git tags and writing to `openviking/_version.py` [pyproject.toml:208-209]().

For details, see [Build System](#10.2).

**Sources:** [.github/workflows/_build.yml:114-191](), [pyproject.toml:1-9](), [Makefile:98](), [Makefile:106-139](), [pyproject.toml:208-209](), [tests/misc/test_root_docker_image_packaging.py:72-86]()

---

## Testing Workflows

The testing strategy involves "Lite" suites for fast verification and "Full" suites for main branch coverage. The `_test_lite.yml` workflow [.github/workflows/_test_lite.yml:1-90]() runs a single configuration (e.g., `ubuntu-24.04` with Python `3.10`) [.github/workflows/_test_lite.yml:10-15]() and includes cuVS CPU-only regression tests [.github/workflows/_test_lite.yml:84-90](). The `_test_full.yml` workflow [.github/workflows/_test_full.yml:1-82]() executes a comprehensive matrix of OS and Python versions [.github/workflows/_test_full.yml:34-35](). Both workflows install Python dependencies using `uv sync --frozen --extra test` [.github/workflows/_test_lite.yml:73](), build C++ extensions [.github/workflows/_test_lite.yml:82](), and check Rust workspaces [.github/workflows/_test_lite.yml:79]().

For details, see [Testing Workflows](#10.3).

**Sources:** [.github/workflows/_test_lite.yml:84-90](), [.github/workflows/_test_full.yml:28-82](), [.github/workflows/_test_lite.yml:1-90]()

---

## Dependency Management

Dependencies are defined in `pyproject.toml` [pyproject.toml:32-90]() and pinned in `uv.lock` [uv.lock:20-70](). The project uses `uv` for high-performance dependency resolution. CI verifies compatibility for the `bot` extra, ensuring that `requests` tolerates specific `chardet` versions required by other components [tests/misc/test_bot_dependency_compatibility.py:24-31](). The `check-deps` job in the PR workflow detects changes in `pyproject.toml` or `uv.lock` to trigger rebuilds [.github/workflows/pr.yml:156-157]().

For details, see [Dependency Management](#10.4).

**Sources:** [pyproject.toml:32-90](), [uv.lock:20-70](), [tests/misc/test_bot_dependency_compatibility.py:24-31](), [.github/workflows/pr.yml:156-157]()

---

## Release Process

The release pipeline, defined in `.github/workflows/release.yml` [.github/workflows/release.yml:1-215](), triggers on GitHub Release publication (tags matching `v*.*.*`) [.github/workflows/release.yml:4](). It coordinates:
1.  **Permission Checks**: Verifying actor permissions (admin, maintain, write) before publishing [.github/workflows/release.yml:56-89]().
2.  **Distribution Publishing**: Publishing wheels and sdists to PyPI/TestPyPI using OIDC [.github/workflows/release.yml:90-158](). The `_publish.yml` reusable workflow handles the actual publishing logic [.github/workflows/_publish.yml:1-157]().
3.  **Multi-Arch Docker**: Building and pushing multi-platform images (`linux/amd64`, `linux/arm64`) using separate runners (e.g., `ubuntu-24.04-arm`) [.github/workflows/build-docker-image.yml:23-28](). The `build-docker-image.yml` workflow is responsible for this [.github/workflows/build-docker-image.yml:1-210]().

For details, see [Release Process](#10.5).

**Sources:** [.github/workflows/release.yml:1-215](), [.github/workflows/_publish.yml:66-157](), [.github/workflows/build-docker-image.yml:1-210]()

---

## Docker Build and Deployment

The project utilizes a multi-stage Docker build process, defined in `Dockerfile` [Dockerfile:1-139](). The `build-docker-image.yml` workflow [.github/workflows/build-docker-image.yml:1-210]() handles:
*   **Multi-Architecture Builds**: Building images for `amd64` and `arm64` platforms using separate runners [.github/workflows/build-docker-image.yml:23-28]().
*   **Registry Login**: Logging into both GHCR and Docker Hub [.github/workflows/build-docker-image.yml:71-82]().
*   **Image Tagging**: Extracting metadata for Docker tags, including version from `setuptools_scm` for `main` branch builds, and `latest` for tags [.github/workflows/build-docker-image.yml:50-69]().
*   **Manifest Creation**: Creating multi-architecture manifests after individual images are pushed [.github/workflows/build-docker-image.yml:152-210]().
*   **Version Resolution**: The `openviking-version` step resolves the application version from workflow inputs, Git tags, or `setuptools_scm` [.github/workflows/build-docker-image.yml:50-69]().

For details, see [Docker Build and Deployment](#10.6).

**Sources:** [.github/workflows/build-docker-image.yml:1-210](), [Dockerfile:1-139]()

---

## Troubleshooting Common Issues

### Version Detection Failures
**Problem:** `setuptools_scm` fails to detect the correct version, resulting in `0.0.0`.
**Solution:** Ensure `fetch-depth: 0` is used in `actions/checkout` to provide the full Git history and tags for `setuptools_scm`.
**Sources:** [.github/workflows/_build.yml:53-56]()

### Permission Denied on PyPI
**Problem:** Manual publish fails with permission errors.
**Solution:** The `permission-check` job verifies that the actor has `admin`, `maintain`, or `write` access via `github.rest.repos.getCollaboratorPermissionLevel`.
**Sources:** [.github/workflows/release.yml:56-89](), [.github/workflows/_publish.yml:33-65]()

---

