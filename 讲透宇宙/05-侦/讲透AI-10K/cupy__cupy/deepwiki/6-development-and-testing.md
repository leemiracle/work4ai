<!-- source: DeepWiki mcp.deepwiki.com · repo cupy/cupy · page 6 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-cc.yml](.github/workflows/auto-cc.yml)
- [.github/workflows/backport.yml](.github/workflows/backport.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/flexci.yml](.github/workflows/flexci.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/scripts/flexci_dispatcher.py](.github/workflows/scripts/flexci_dispatcher.py)
- [.github/workflows/scripts/pretest-rocm-test.sh](.github/workflows/scripts/pretest-rocm-test.sh)
- [.pfnci/BRANCH](.pfnci/BRANCH)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [cupy/_version.py](cupy/_version.py)
- [cupy/cuda/cupy_cufilt.c](cupy/cuda/cupy_cufilt.c)
- [docker/python3/Dockerfile](docker/python3/Dockerfile)
- [docker/rocm/Dockerfile](docker/rocm/Dockerfile)
- [docker/rocm/README.md](docker/rocm/README.md)
- [docs/source/contribution.rst](docs/source/contribution.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [install/cupy_builder/__init__.py](install/cupy_builder/__init__.py)
- [install/cupy_builder/_command.py](install/cupy_builder/_command.py)
- [install/cupy_builder/_compiler.py](install/cupy_builder/_compiler.py)
- [install/cupy_builder/_context.py](install/cupy_builder/_context.py)
- [install/cupy_builder/_features.py](install/cupy_builder/_features.py)
- [install/cupy_builder/_preflight.py](install/cupy_builder/_preflight.py)
- [install/cupy_builder/cupy_setup_build.py](install/cupy_builder/cupy_setup_build.py)
- [install/cupy_builder/install_build.py](install/cupy_builder/install_build.py)
- [install/cupy_builder/install_utils.py](install/cupy_builder/install_utils.py)
- [setup.py](setup.py)

</details>



This page provides an overview of the infrastructure supporting CuPy's development, including the build system, testing framework, and continuous integration (CI) pipelines. CuPy maintains a rigorous quality assurance process to ensure compatibility across a vast matrix of CUDA/ROCm versions, operating systems, and Python configurations.

## Build System Architecture

CuPy uses a sophisticated build system managed by the internal `cupy_builder` package to handle the complexities of compiling Cython extensions and CUDA C++ code.

### Build Process Overview
The build system is initialized via `setup.py`, which leverages `cupy_builder` to detect the environment and configure the compiler [setup.py:13-19](). It identifies CUDA installations using `cuda-pathfinder` [setup.py:82]() or ROCm installations via `ROCM_HOME` [install/cupy_builder/install_build.py:54-55]().

The core of the build orchestration resides in `cupy_builder.Context`, which maintains the state of the build environment [install/cupy_builder/_context.py:1-50]().

### Build Pipeline Diagram
The following diagram maps the high-level build stages to the specific code entities in `cupy_builder` that execute them.

```mermaid
graph TD
    subgraph "Build Orchestration"
        Setup["setup.py"]
        Ctx["cupy_builder.Context"]
        Feat["cupy_builder._features.get_features"]
    end

    subgraph "Compiler Logic"
        Cmd["cupy_builder._command.custom_build_ext"]
        DevComp["cupy_builder._compiler.DeviceCompilerBase"]
        InstBuild["cupy_builder.install_build.get_compiler_setting"]
    end

    Setup --> Ctx
    Ctx --> Feat
    Feat --> InstBuild
    InstBuild --> Cmd
    Cmd --> DevComp
    DevComp --> Binary["cupy.ndarray & Extensions"]
```

For detailed information on the build internals, platform detection, and wheel packaging, see **[Installation and Build System](#6.1)**.

Sources: [setup.py:10-100](), [install/cupy_builder/cupy_setup_build.py:94-170](), [install/cupy_builder/_command.py:96-155](), [install/cupy_builder/install_build.py:133-223]()

## Testing Framework

CuPy's testing infrastructure is built on `pytest` and provides extensive utilities to validate GPU kernels against NumPy reference implementations.

### Testing Utilities and Patterns
The framework emphasizes "NumPy-CuPy consistency." Developers use decorators to automatically run a test function twice—once with NumPy and once with CuPy—and compare the results.

| Tool | Purpose | Code Entity |
|:---|:---|:---|
| **Dtype Loops** | Parameterize tests over all supported dtypes | `for_all_dtypes` |
| **Consistency** | Compare CuPy output to NumPy | `numpy_cupy_allclose` |
| **CI Acceleration** | Cache compiled kernels | `DiskKernelCacheBackend` |
| **Platform Checks** | Skip tests based on CUDA/ROCm version | `cupy.testing._condition` |

The `cupy_builder` also provides preflight checks to ensure the development environment is sane before compilation begins [install/cupy_builder/_preflight.py:1-20]().

For details on writing tests, using decorators, and the hypothesis integration, see **[Testing Framework](#6.2)**.

Sources: [setup.py:74-80](), [install/cupy_builder/cupy_setup_build.py:59-77](), [docs/source/contribution.rst:110-111]()

## CI/CD Infrastructure

CuPy employs a matrix-driven CI system to validate every commit across dozens of hardware and software combinations, including NVIDIA CUDA and AMD ROCm platforms.

### Matrix Generation and Execution
The CI configuration defines a vast matrix of supported versions. For example, CuPy v14 is tested against NumPy 2.0-2.3 and SciPy 1.14-1.16 [docs/source/install.rst:26-30]().

```mermaid
graph LR
    subgraph "CI Definition"
        GHA["GitHub Actions (.github/workflows/)"]
        Flex["FlexCI Dispatcher (flexci_dispatcher.py)"]
    end

    subgraph "Environment Space"
        CUDADocker["docker/python3/Dockerfile"]
        ROCmDocker["docker/rocm/Dockerfile"]
    end

    subgraph "Automated Tasks"
        Pub["publish.yml"]
        Back["backport.yml"]
        Dock["docker.yml"]
    end

    GHA --> Pub
    GHA --> Back
    Flex --> CUDADocker
    Flex --> ROCmDocker
    Dock --> CUDADocker
```

### Coverage and Platforms
The CI system handles:
*   **Linux**: Docker-based testing for various CUDA and ROCm versions [docker/python3/Dockerfile:1-11](), [docker/rocm/Dockerfile:1-11]().
*   **Automation**: Automated backporting of PRs [docs/source/contribution.rst:104-121]() and automated release publishing [.github/workflows/publish.yml:1-50]().
*   **Cross-Platform**: Support for Windows Server 2016+ and various Linux distributions (Ubuntu, CentOS) [docs/source/install.rst:19-21]().

For details on the CI matrix, FlexCI integration, and GitHub Actions workflows, see **[CI/CD System](#6.3)**.

Sources: [docs/source/install.rst:7-30](), [docker/python3/Dockerfile:1-11](), [docker/rocm/Dockerfile:1-11](), [.github/workflows/backport.yml:1-30]()

## Development Workflow

Contributors are expected to follow the release cycle and branching strategy:
*   **Versioning**: Follows PEP 440 and Semantic Versioning [docs/source/contribution.rst:31-37]().
*   **`main` branch**: Used for development of the next major version (pre-releases like `15.0.0a1`) [docs/source/contribution.rst:84-87](), [cupy/_version.py:3-3]().
*   **`vN` branches**: Versioned branches (e.g., `v13`) for stable maintenance and revision updates [docs/source/contribution.rst:88-90]().
*   **Backports**: Bug fixes are typically merged to `main` and then backported to the current stable branch using the `[backport]` prefix [docs/source/contribution.rst:104-121]().

Sources: [docs/source/contribution.rst:31-121](), [cupy/_version.py:1-3](), [README.md:80-82]()

---

