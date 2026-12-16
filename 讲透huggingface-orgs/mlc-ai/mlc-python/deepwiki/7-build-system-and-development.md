<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/mlc-python · page 7 Build System and Development · fetched 2026-11-18 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page provides technical documentation for the build system and development workflow used in the MLC-Python project. It covers the CMake build configuration, Python package build process, development environment setup, and the continuous integration and deployment (CI/CD) pipeline. For detailed information about the CMake configuration specifically, see [CMake Configuration](#7.1).

## Build System Overview

MLC-Python uses a hybrid build system that combines CMake for C++ components with Python packaging tools for creating a cohesive Python package. The build process bridges Python and C++ code through Cython bindings, allowing for a Python-first development approach with high-performance C++ implementations.

```mermaid
flowchart TD
    subgraph "Build Tools"
        CMake["CMake"]
        CPM["CPM Package Manager"]
        Cython["Cython"]
        SCB["scikit-build-core"]
        CIBW["cibuildwheel"]
    end
    
    subgraph "Source Code"
        CPP["C++ Source"]
        PY["Python Source"]
        CYT["Cython Source"]
    end
    
    subgraph "Build Targets"
        LIB["mlc-shared Library"]
        STATIC["mlc-static Library (Optional)"]
        PYM["Python Extension Module"]
        WHEEL["Python Wheel Package"]
    end
    
    CMake --> CPM
    CMake --> |"Compiles"| CPP
    CMake --> |"Processes"| CYT
    SCB --> |"Invokes"| CMake
    SCB --> |"Packages"| PY
    SCB --> |"Includes"| LIB
    SCB --> |"Includes"| STATIC
    SCB --> |"Includes"| PYM
    CIBW --> |"Creates"| WHEEL
    CYT --> |"Generates C++"| PYM
    CPP --> LIB
    CPP --> STATIC
```

Sources: [CMakeLists.txt:1-190](), [pyproject.toml:40-71]()

## Core Build Targets

The build system defines several key targets:

1. **mlc_objs**: An object library containing all C++ source files
2. **mlc-shared**: A shared library built from mlc_objs
3. **mlc-static**: An optional static library (enabled with MLC_BUILD_STATIC)
4. **mlc_py**: Python extension module built with Cython (enabled with MLC_BUILD_PY)

The build process is configured through CMake options that control which components are built:

| Option | Description | Default |
|--------|-------------|---------|
| MLC_BUILD_TESTS | Build unit tests | OFF |
| MLC_BUILD_PY | Build Python bindings | OFF |
| MLC_BUILD_STATIC | Build static library | OFF |

Sources: [CMakeLists.txt:14-16](), [CMakeLists.txt:49-148]()

## Python Package Architecture

MLC-Python uses scikit-build-core to bridge between Python's packaging tools and CMake. This enables seamless integration of C++ components into the Python package.

```mermaid
classDiagram
    class "pyproject.toml" {
        +Configures build system
        +Defines package metadata
        +Sets CMake options
    }
    
    class "scikit_build_core" {
        +Invokes CMake
        +Packages Python modules
        +Creates wheel distribution
    }
    
    class "CMakeLists.txt" {
        +Defines C++ build targets
        +Processes Cython source
        +Creates libraries
    }
    
    class "Python Module" {
        +Pure Python code
        +_cython/ extension modules
        +libmlc shared library
    }
    
    "pyproject.toml" --> "scikit_build_core": configures
    "scikit_build_core" --> "CMakeLists.txt": invokes
    "CMakeLists.txt" --> "Python Module": produces
```

Sources: [pyproject.toml:40-71](), [CMakeLists.txt:153-178]()

## Development Environment Setup

For development purposes, MLC-Python supports an editable installation mode that allows for iterative development without reinstalling the package after code changes.

### Editable Build Process

To set up a development environment with an editable build:

1. Clone the repository and navigate to its root directory
2. Install the package in editable mode with development dependencies
3. Set up pre-commit hooks for code quality checks

```bash
pip install --verbose --editable ".[dev]"
pre-commit install
```

This installs the package with development dependencies listed in `pyproject.toml`, including:
- Cython (for working with C++ bindings)
- pre-commit (for Git hooks)
- pytest (for testing)
- ruff and mypy (for linting and type checking)

Sources: [README.md:170-176](), [pyproject.toml:27-38]()

## Python Wheel Building

MLC-Python uses cibuildwheel to create cross-platform Python wheels for distribution. The process is configured in both `pyproject.toml` and CI workflows.

### Local Wheel Building

For local development and testing, wheels can be built using:

```bash
export CIBW_BUILD_VERBOSITY=3
export CIBW_BUILD="cp3*-manylinux_x86_64"  # Platform specification
python -m pip install pipx
pipx run cibuildwheel==2.22.0 --output-dir wheelhouse
```

The `CIBW_BUILD` environment variable specifies which Python versions and platforms to build for. The resulting wheels are placed in the `wheelhouse` directory.

Sources: [README.md:180-187]()

## Continuous Integration and Deployment Pipeline

MLC-Python uses GitHub Actions for continuous integration and deployment. The CI/CD pipeline handles building, testing, and releasing the package for multiple platforms.

```mermaid
flowchart TD
    GithubRelease["GitHub Release Created"] --> |"Triggers"| ReleaseWorkflow["Release Workflow"]
    
    subgraph "Release Workflow"
        Windows["Build Windows Wheels"]
        MacOS["Build macOS ARM64 Wheels"]
        MacOSX86["Build macOS x86_64 Wheels"]
        LinuxX86["Build Linux x86_64 Wheels"]
        LinuxARM["Build Linux aarch64 Wheels"]
        
        Windows --> Publish["Publish Step"]
        MacOS --> Publish
        MacOSX86 --> Publish
        LinuxX86 --> Publish
        LinuxARM --> Publish
        
        Publish --> |"Upload assets to"| ReleaseAssets["GitHub Release Assets"]
        Publish --> |"Publish to"| PyPI["PyPI Repository"]
    end
```

The release workflow is triggered when a GitHub release is published and performs these steps:
1. Builds wheels for multiple platforms (Windows, macOS, Linux) and architectures (x86_64, arm64/aarch64)
2. Collects all wheels into a single directory
3. Uploads the wheels as assets to the GitHub release
4. Publishes the wheels to PyPI

Sources: [.github/workflows/release.yml:1-194]()

### Build Matrices

The CI/CD pipeline builds wheels for various platforms and Python versions:

| Platform | Architecture | Python Versions |
|----------|--------------|-----------------|
| Windows | x86_64 | 3.x |
| macOS | arm64 | 3.x |
| macOS | x86_64 | 3.x |
| Linux | x86_64 | 3.x |
| Linux | aarch64 | 3.x |

Each platform build job:
1. Checks out the repository with submodules
2. Sets up Python
3. Installs cibuildwheel
4. Builds wheels for the specific platform
5. Uploads the resulting wheels as artifacts

Sources: [.github/workflows/release.yml:20-134]()

## Version Management

MLC-Python uses Git-based versioning through setuptools-scm. The version is derived from Git tags and is used for both C++ and Python components:

1. Git version information is extracted using CMake utilities
2. Version information is embedded in C++ source through compile definitions
3. Python version is managed through setuptools-scm and written to `python/mlc/_version.py`

This ensures consistent versioning across all components of the project.

Sources: [CMakeLists.txt:3-12](), [CMakeLists.txt:26-47](), [pyproject.toml:44-46]()

---

