<!-- source: DeepWiki mcp.deepwiki.com · repo sail-sg/envpool · page 4 Development Guide · fetched 2026-11-13 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/clang-tidy.yml](.github/workflows/clang-tidy.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [docker/dev.dockerfile](docker/dev.dockerfile)
- [docker/release.dockerfile](docker/release.dockerfile)
- [docs/content/build.rst](docs/content/build.rst)
- [envpool/workspace0.bzl](envpool/workspace0.bzl)

</details>



This document provides high-level guidance for developers who want to contribute to or build EnvPool from source. It covers the setup of development environments, the build system, and the CI/CD pipeline.

## Development Environment Setup

EnvPool development is primarily supported on Ubuntu 24.04, though macOS and Windows are also supported for building and testing. The project utilizes Bazel (via Bazelisk) to manage its extensive C++ and Python dependencies.

### Docker Development Environment

The recommended way to get started is using the provided Docker environments, which come pre-configured with the necessary toolchains (CUDA, Bazel, Python, and system libraries).

*   **Standard Dev**: `docker/dev.dockerfile` uses `nvidia/cuda:13.1.1-cudnn-devel-ubuntu24.04` as a base [docker/dev.dockerfile:3]().
*   **Release Environment**: `docker/release.dockerfile` is based on `manylinux_2_28` to ensure broad compatibility for distributed wheels [docker/release.dockerfile:1-2]().

Sources: [docker/dev.dockerfile:1-32](), [docker/release.dockerfile:1-35]()

### Manual Setup

If developing locally, you must install the following core dependencies:
*   **Python**: Version 3.12 or newer [docs/content/build.rst:81]().
*   **Bazel**: Version 9.2.0 is the pinned version, managed via `bazelisk` [Makefile:19-20](), [docs/content/build.rst:87-89]().
*   **System Libraries**: Requirements include `cmake`, `ninja-build`, `swig`, and `qt6-base-dev` for rendering components like Procgen [docs/content/build.rst:99-100]().

For detailed platform-specific instructions, see **[Building EnvPool](#4.1)**.

Sources: [Makefile:18-20](), [docs/content/build.rst:79-154]()

## Development Workflow

The development process is centered around the `Makefile`, which provides shortcuts for linting, building, and testing.

```mermaid
graph TD
    subgraph "Local Development"
        Change["Code Changes"] --> L["Linting (make ruff/cpplint)"]
        L --> B["Build (make bazel-debug)"]
        B --> T["Test (make bazel-test)"]
    end

    subgraph "Code Quality Tools"
        R["ruff"]
        CF["clang-format"]
        CT["clang-tidy"]
        BD["buildifier"]
    end

    L -.-> R
    L -.-> CF
    L -.-> CT
    L -.-> BD
```

Sources: [Makefile:131-172](), [.github/workflows/lint.yml:1-54]()

## Building EnvPool

EnvPool uses Bazel to handle complex C++ dependencies without requiring them to be manually installed on the host system. Key dependencies like `pybind11`, `abseil`, `opencv`, and `ale` are fetched and built as part of the Bazel workspace.

For details on platform-specific setup (Linux, macOS, Windows) and wheel production, see **[Building EnvPool](#4.1)**.

Sources: [envpool/workspace0.bzl:1-180](), [docs/content/build.rst:16-25]()

## Testing

EnvPool maintains a rigorous testing suite to ensure performance and environment determinism.
*   **Bazel Tests**: Most C++ and Python logic is covered by `bazel test //...` [Makefile:21]().
*   **Coverage**: The CI pipeline generates LCOV reports and publishes them to GitHub Pages [.github/workflows/test.yml:66-106]().
*   **Clang-Tidy**: Static analysis is integrated into the build process to catch common C++ errors [.github/workflows/clang-tidy.yml:61-63]().

For instructions on running the test suite and writing new tests, see **[Testing](#4.2)**.

Sources: [Makefile:161-172](), [.github/workflows/test.yml:1-129](), [.github/workflows/clang-tidy.yml:1-89]()

## CI/CD Pipeline

EnvPool employs GitHub Actions to automate the verification and release process across a matrix of operating systems (Linux x64/ARM64, macOS, Windows) and Python versions (3.12–3.14).

For an explanation of the multi-platform build matrix and release process, see **[CI/CD Pipeline](#4.3)**.

Sources: [.github/workflows/release.yml:1-168](), [.github/workflows/test.yml:18-172]()

## Adding New Environments

Adding a new environment involves implementing C++ classes for the environment logic and registering them so they are accessible via the Python `envpool.make` API.

```mermaid
classDiagram
    class EnvSpec {
        <<C++>>
        +DefaultConfig()
        +StateSpec()
        +ActionSpec()
    }
    class Env {
        <<C++>>
        +Reset()
        +Step()
    }
    class AsyncEnvPool {
        <<C++>>
        +Send()
        +Recv()
    }
    class PythonRegistration {
        <<Python>>
        +register()
    }

    EnvSpec --* Env : defines spaces
    Env --* AsyncEnvPool : contained in
    AsyncEnvPool --* PythonRegistration : exposed via
```

For a step-by-step guide on implementing the `EnvSpec` and `Env` classes, see **[Adding New Environments](#4.4)**.

Sources: [envpool/workspace0.bzl:1-27](), [Makefile:1-20]()

---

