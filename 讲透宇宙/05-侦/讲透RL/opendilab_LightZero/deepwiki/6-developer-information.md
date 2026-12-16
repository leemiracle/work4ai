<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/LightZero · page 6 Developer Information · fetched 2026-12-07 -->

# Developer Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/badge.yml](.github/workflows/badge.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/release_test.yml](.github/workflows/release_test.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [assets/mcts_rl_evolution_overview.png](assets/mcts_rl_evolution_overview.png)
- [lzero/config/meta.py](lzero/config/meta.py)
- [lzero/mcts/tests/test_game_buffer.py](lzero/mcts/tests/test_game_buffer.py)
- [setup.py](setup.py)
- [zoo/README.md](zoo/README.md)

</details>



This section provides comprehensive information for developers who wish to contribute to LightZero, extend its functionality, or understand its internal build and deployment processes. It covers the installation and setup procedures, the Cython-based build system, and the CI/CD pipeline that ensures code quality and automates releases.

**Scope**: This page provides an overview of the development infrastructure and workflows. For detailed information on specific topics, see:
- [Installation and Setup](#6.1) — Complete guide to setting up a development environment
- [Build System and Cython](#6.2) — In-depth explanation of the compilation process and Cython extensions
- [CI/CD Pipeline](#6.3) — Detailed documentation of automated testing and release workflows
- [Loss Landscape Visualization](#6.4) — Toolkit for analyzing neural network optimization geometry

## Development Workflow Overview

The LightZero development workflow follows a standard open-source model with automated quality checks and multi-platform builds. The following diagram illustrates the complete development lifecycle:

```mermaid
graph TB
    Dev["Developer<br/>Local Development"]
    
    subgraph "Local Environment"
        Clone["git clone<br/>LightZero"]
        Install["pip install -e .<br/>setup.py"]
        Code["Code Changes"]
        Test["make clean build unittest"]
        Commit["git commit & push"]
    end
    
    subgraph "GitHub Repository"
        MainBranch["main branch"]
        DevBranch["dev/* branches"]
        FixBranch["fix/* branches"]
        Release["Release Tag"]
    end
    
    subgraph "CI: test.yml"
        TriggerTest["Trigger on push<br/>main, dev/*, fix/*"]
        MatrixTest["Test Matrix<br/>OS: self-hosted, macos-15<br/>Python: 3.8, 3.9, 3.10"]
        RunTests["make clean build unittest"]
        Codecov["Upload to Codecov"]
    end
    
    subgraph "CD: release.yml"
        TriggerRelease["Trigger on<br/>release published"]
        SourceBuild["source_build job<br/>ubuntu-20.04, Python 3.8.17"]
        WheelBuild["wheel_build job<br/>Multi-platform matrix"]
        WheelAggregate["wheel_aggregate job"]
        Publish["wheel_publish job<br/>PyPI & GitHub Release"]
    end
    
    Dev --> Clone
    Clone --> Install
    Install --> Code
    Code --> Test
    Test --> Commit
    Commit --> MainBranch
    Commit --> DevBranch
    Commit --> FixBranch
    
    MainBranch --> TriggerTest
    DevBranch --> TriggerTest
    FixBranch --> TriggerTest
    TriggerTest --> MatrixTest
    MatrixTest --> RunTests
    RunTests --> Codecov
    
    Release --> TriggerRelease
    TriggerRelease --> SourceBuild
    TriggerRelease --> WheelBuild
    SourceBuild --> WheelAggregate
    WheelBuild --> WheelAggregate
    WheelAggregate --> Publish
```

**Development Cycle**: Developers clone the repository, install dependencies in editable mode, make changes, run local tests using `make unittest`, and push to feature branches. Automated CI testing validates the changes, and successful releases trigger the CD pipeline to build and publish packages.

Sources: [README.md:180-217](), [.github/workflows/test.yml:1-111](), [.github/workflows/release.yml:1-232]()

## Repository Structure for Developers

Understanding the repository structure is essential for contributing to LightZero. The following table outlines the key directories and files relevant to development:

| Path | Purpose | Key Files |
|------|---------|-----------|
| `lzero/` | Core framework implementation | Policy, model, MCTS, buffer implementations |
| `zoo/` | Environment implementations and configurations | Environment wrappers, configs for 20+ environments |
| `.github/workflows/` | CI/CD pipeline definitions | `test.yml`, `release.yml`, `release_test.yml`, `badge.yml` |
| `setup.py` | Build configuration | Cython extension setup, dependency management |
| `requirements.txt` | Core runtime dependencies | PyTorch, DI-engine, NumPy, etc. |
| `requirements-build.txt` | Build-time dependencies | Cython, setuptools, wheel |
| `requirements-test.txt` | Testing dependencies | pytest, coverage tools |
| `Dockerfile` | Docker image definition | Ubuntu 20.04 + Python 3.8 environment |
| `Makefile` | Build automation | `clean`, `build`, `unittest`, `zip` targets |
| `CHANGELOG.md` | Version history | Release notes for each version |

Sources: [README.md:112-136](), [setup.py:1-145](), [zoo/README.md:1-43]()

## Build System Architecture

LightZero uses a hybrid build system that combines pure Python code with Cython-compiled C++ extensions for performance-critical components. The build process is orchestrated by `setup.py` and utilizes platform-specific compilation flags.

```mermaid
graph TB
    subgraph "setup.py Build Configuration"
        EntryPoint["setup.py"]
        
        subgraph "Dependency Discovery"
            LoadReq["_load_req()<br/>Parse requirements*.txt"]
            ReqPattern["_REQ_PATTERN<br/>Match requirements-*.txt"]
            CoreReq["requirements.txt"]
            GroupReq["requirements-build.txt<br/>requirements-test.txt"]
        end
        
        subgraph "Cython Extension Discovery"
            FindPyx["find_pyx()<br/>Locate *.pyx in lzero/ and zoo/"]
            FindExt["find_cython_extensions()<br/>Create Extension objects"]
            CompileFlags["Platform-specific flags<br/>Win: /std:c++11<br/>Linux/Mac: -std=c++11"]
            IncludeDirs["include_dirs<br/>numpy, Python.h"]
        end
        
        subgraph "Cython Compilation"
            Cythonize["cythonize()<br/>language_level=3<br/>linetrace=LINETRACE"]
            ExtModules["ext_modules<br/>Compiled .so/.pyd"]
        end
        
        subgraph "Package Discovery"
            FindPackages["find_packages()<br/>lzero, lzero.*<br/>zoo, zoo.*"]
            PackageData["package_data<br/>*.yaml files"]
        end
    end
    
    EntryPoint --> LoadReq
    LoadReq --> CoreReq
    LoadReq --> GroupReq
    
    EntryPoint --> FindPyx
    FindPyx --> FindExt
    FindExt --> CompileFlags
    FindExt --> IncludeDirs
    CompileFlags --> Cythonize
    IncludeDirs --> Cythonize
    Cythonize --> ExtModules
    
    EntryPoint --> FindPackages
    FindPackages --> PackageData
    
    Setup["setup()<br/>name='LightZero'<br/>version='0.2.0'"]
    
    CoreReq --> Setup
    GroupReq --> Setup
    ExtModules --> Setup
    FindPackages --> Setup
    PackageData --> Setup
```

**Key Functions**:
- `find_pyx()` at [setup.py:62-76](): Recursively discovers all `.pyx` files in `lzero/` and `zoo/` directories.
- `find_cython_extensions()` at [setup.py:79-94](): Creates `Extension` objects for each `.pyx` file with C++11 compilation flags.
- `_load_req()` at [setup.py:36-38](): Parses dependency files like `requirements.txt`.

**Compilation Process**: The build system compiles Cython files to C++ with `language_level=3`, includes NumPy and Python headers, and applies platform-specific C++11 flags. The `LINETRACE` environment variable enables line tracing for coverage analysis during testing.

Sources: [setup.py:12-145](), [README.md:180-193]()

## CI/CD Pipeline Architecture

LightZero employs a comprehensive CI/CD pipeline that ensures code quality through automated testing and streamlines the release process with multi-platform wheel building.

```mermaid
graph TB
    subgraph "CI: test.yml Workflow"
        PushTrigger["Push Event<br/>branches: main, dev/*, fix/*"]
        
        TestMatrix["Test Matrix<br/>os: self-hosted, macos-15<br/>python: 3.8, 3.9, 3.10"]
        
        subgraph "Setup Steps"
            SetupPython["actions/setup-python"]
            InstallSystemDeps["Linux: clang, boost, opencv<br/>macOS: llvm, opencv"]
            InstallPyDeps["pip install<br/>requirements.txt<br/>requirements-build.txt<br/>requirements-test.txt"]
            InstallDIEngine["pip install DI-engine<br/>from GitHub main"]
        end
        
        RunUnittest["make clean build unittest<br/>CI=true, LINETRACE=1"]
        UploadCoverage["codecov/codecov-action<br/>MacOS only"]
    end
    
    subgraph "CD: release.yml Workflow"
        ReleaseTrigger["Release Published Event<br/>or workflow_dispatch"]
        
        subgraph "source_build Job"
            SrcOS["ubuntu-20.04<br/>python: 3.8.17"]
            MakeZip["make zip<br/>Build source distribution"]
            UploadSrc["Upload artifact<br/>build-artifacts-source"]
        end
        
        subgraph "wheel_build Job"
            WheelMatrix["Matrix<br/>os: ubuntu-20.04, macos-15<br/>python: 3.7-3.11<br/>arch: x86_64, arm64, aarch64"]
            SetupQEMU["docker/setup-qemu-action<br/>Linux cross-arch"]
            Cibuildwheel["cibuildwheel@v2.11.4<br/>CIBW_SKIP: pp* *musllinux*<br/>CIBW_ARCHS: matrix.architecture"]
            UploadWheel["Upload artifacts<br/>per OS-Python-Arch"]
        end
        
        subgraph "wheel_aggregate Job"
            DownloadAll["Download all wheel artifacts"]
            AggregateWheels["Aggregate to single dir"]
            UploadCombined["Upload unified artifact<br/>build-artifacts-wheels"]
        end
        
        subgraph "wheel_publish Job"
            DownloadUnified["Download unified wheels"]
            PublishGitHub["svenstaro/upload-release-action<br/>Upload to GitHub Release"]
            PublishPyPI["pypa/gh-action-pypi-publish<br/>Publish to PyPI"]
        end
    end
    
    PushTrigger --> TestMatrix
    TestMatrix --> SetupPython
    SetupPython --> InstallSystemDeps
    InstallSystemDeps --> InstallPyDeps
    InstallPyDeps --> InstallDIEngine
    InstallDIEngine --> RunUnittest
    RunUnittest --> UploadCoverage
    
    ReleaseTrigger --> SrcOS
    ReleaseTrigger --> WheelMatrix
    
    SrcOS --> MakeZip
    MakeZip --> UploadSrc
    
    WheelMatrix --> SetupQEMU
    SetupQEMU --> Cibuildwheel
    Cibuildwheel --> UploadWheel
    
    UploadSrc --> DownloadAll
    UploadWheel --> DownloadAll
    DownloadAll --> AggregateWheels
    AggregateWheels --> UploadCombined
    
    UploadCombined --> DownloadUnified
    DownloadUnified --> PublishGitHub
    DownloadUnified --> PublishPyPI
```

**CI Testing Workflow** ([.github/workflows/test.yml]()):
- Triggers on pushes to `main`, `dev/*`, `fix/*` branches.
- Runs on self-hosted Linux and `macos-15` runners.
- Tests Python 3.8, 3.9, and 3.10.
- Installs system dependencies: `clang`, `libboost-python-dev`, `libeigen3-dev`, `libopencv-dev` (Linux); `llvm`, `opencv` (macOS).
- Installs DI-engine from GitHub main branch at [.github/workflows/test.yml:84]().
- Executes `make clean build unittest` with coverage enabled.
- Uploads coverage to Codecov for macOS runs only.

**CD Release Workflow** ([.github/workflows/release.yml]()):
- Triggers on release publication or manual workflow dispatch.
- **source_build job**: Creates source distribution on Ubuntu 20.04 with Python 3.8.17 using `make zip`.
- **wheel_build job**: Builds binary wheels for multiple platforms using `cibuildwheel`:
  - Linux: x86_64, aarch64 (via QEMU).
  - macOS: x86_64, arm64.
  - Python versions: 3.7-3.11.
  - Skips PyPy and musllinux builds via `CIBW_SKIP` at [.github/workflows/release.yml:97]().
- **wheel_aggregate job**: Downloads all wheel artifacts and combines them into a unified artifact.
- **wheel_publish job**: Publishes to both GitHub Releases and PyPI.

Sources: [.github/workflows/test.yml:1-111](), [.github/workflows/release.yml:1-232](), [.github/workflows/release_test.yml:1-144](), [.github/workflows/badge.yml:1-49]()

## Platform Support and Compatibility

LightZero supports multiple platforms with varying levels of maturity:

| Platform | Support Status | Notes |
|----------|----------------|-------|
| **Linux** | ✅ Full Support | Primary development platform; self-hosted CI runner |
| **macOS** | ✅ Full Support | Tested on macos-15; supports both x86_64 and arm64 (M1/M2) |
| **Windows** | ⚠️ Limited | Compilation infrastructure in place but not officially supported yet |

**Platform-Specific Details**:
- **Linux**: Uses system packages for dependencies (`clang`, `libboost-python-dev`, `libeigen3-dev`, `libopencv-dev`) installed via apt at [.github/workflows/test.yml:37-42]().
- **macOS**: Uses Homebrew for dependencies (`llvm`, `opencv`) at [.github/workflows/test.yml:64-68]().
- **Cross-compilation**: QEMU is used for Linux aarch64 builds at [.github/workflows/release.yml:89-93]().

**Python Version Support**: LightZero officially supports Python 3.7 through 3.11 as specified in [setup.py:119]() and [.github/workflows/release.yml:57-62]().

Sources: [README.md:190-193](), [setup.py:48-59](), [.github/workflows/test.yml:20-68]()

## Docker-Based Development

LightZero provides a Docker image for consistent development environments. The Dockerfile creates an Ubuntu 20.04-based image with Python 3.8 and all necessary dependencies pre-installed.

**Docker Usage**:
1. Build the image: `docker build -t ubuntu-py38-lz:latest -f ./Dockerfile .`
2. Run a container: `docker run -dit --rm ubuntu-py38-lz:latest /bin/bash`
3. Execute code: `python ./LightZero/zoo/classic_control/cartpole/config/cartpole_muzero_config.py`

The Docker approach is particularly useful for developers who want to avoid platform-specific configuration issues or need a reproducible environment for testing.

Sources: [README.md:194-217]()

## Environment Variables and Build Flags

The build system and CI/CD pipeline use several environment variables to control behavior:

| Variable | Purpose | Values | Used In |
|----------|---------|--------|---------|
| `LINETRACE` | Enable line tracing for coverage | `1` or unset | [setup.py:97](), [.github/workflows/test.yml:98]() |
| `CI` | Indicate CI environment | `true` or unset | [.github/workflows/test.yml:97]() |
| `CIBW_SKIP` | Skip wheel builds | `"pp* *musllinux*"` | [.github/workflows/release.yml:97]() |
| `CIBW_ARCHS` | Target architectures | `x86_64`, `arm64`, `aarch64` | [.github/workflows/release.yml:98]() |
| `CIBW_PROJECT_REQUIRES_PYTHON` | Python version constraint | `>=3.7` | [.github/workflows/release.yml:99]() |
| `CC` | C compiler | `clang` | [.github/workflows/test.yml:71]() |
| `CXX` | C++ compiler | `clang++` | [.github/workflows/test.yml:72]() |

Sources: [setup.py:97-98](), [.github/workflows/test.yml:69-99](), [.github/workflows/release.yml:95-99]()

## Dependency Management

LightZero uses a modular dependency system with multiple requirements files:

```mermaid
graph LR
    subgraph "Dependency Files"
        ReqMain["requirements.txt<br/>Core runtime deps<br/>PyTorch, DI-engine, etc."]
        ReqBuild["requirements-build.txt<br/>Build-time deps<br/>Cython, setuptools"]
        ReqTest["requirements-test.txt<br/>Testing deps<br/>pytest, coverage"]
        ReqOther["requirements-*.txt<br/>Optional feature groups"]
    end
    
    subgraph "setup.py Processing"
        LoadReq["_load_req(file)<br/>Parse each file"]
        Pattern["_REQ_PATTERN<br/>Match requirements-*.txt"]
        CoreDeps["install_requires<br/>Core dependencies"]
        GroupDeps["extras_require<br/>Optional dependencies"]
    end
    
    ReqMain --> LoadReq
    ReqBuild --> Pattern
    ReqTest --> Pattern
    ReqOther --> Pattern
    
    LoadReq --> CoreDeps
    Pattern --> GroupDeps
    
    CoreDeps --> Setup["setup()<br/>Package configuration"]
    GroupDeps --> Setup
```

**Installation Commands**:
- Core installation: `pip install -e .` (reads `requirements.txt`)
- With build dependencies: `pip install -r requirements-build.txt`
- With test dependencies: `pip install -r requirements-test.txt`
- Optional feature groups: `pip install -e .[group_name]`

The pattern matching at [setup.py:42-46]() automatically discovers all `requirements-*.txt` files and makes them available as optional extras.

Sources: [setup.py:36-46](), [.github/workflows/test.yml:76-86]()

## Getting Started as a Developer

To begin contributing to LightZero:

1. **Set up your environment**: Follow the detailed instructions in [Installation and Setup](#6.1).
2. **Understand the build system**: Review [Build System and Cython](#6.2) to learn about Cython compilation and performance optimization.
3. **Learn the CI/CD pipeline**: Study [CI/CD Pipeline](#6.3) to understand how testing and releases work.
4. **Explore the codebase**: Start with the core modules in `lzero/` (Policy, Model, MCTS) as documented in [Core Architecture](#2).
5. **Review environment wrappers**: Understand the environment interface through wrappers used in the zoo.

**Development Commands**:
```bash
# Install in editable mode
pip install -e .

# Build Cython extensions
make build

# Run tests
make unittest

# Clean build artifacts
make clean

# Create source distribution
make zip
```

Sources: [README.md:180-217](), [.github/workflows/test.yml:95-101]()

## Version History and Releases

LightZero follows semantic versioning with major releases documented in `CHANGELOG.md`. Key milestones include:

- **v0.2.0** (2025.04.09): Added MetaDrive, Jericho, DMC environments; Sampled MuZero/UniZero; Harmony Dream loss balance; Wandb support.
- **v0.1.0** (2024.07.12): UniZero and ReZero algorithms; SumToThree environment.
- **v0.0.5** (2024.04.12): Gumbel AlphaZero; Memory environments; visualization features.
- **v0.0.4** (2024.02.08): Agent configurations; replay video support.
- **v0.0.3** (2023.12.07): MiniGrid, Bsuite environments; RND+MuZero; Multi-Agent support.
- **v0.0.2** (2023.09.21): MuJoCo, 2048, Connect4; Gumbel MuZero; Stochastic MuZero; DDP support.
- **v0.0.1** (2023.04.14): Initial release.

Each release triggers the automated CD pipeline to build and publish packages to PyPI and GitHub Releases.

Sources: [CHANGELOG.md:1-134](), [README.md:31-45](), [setup.py:101]()

---

