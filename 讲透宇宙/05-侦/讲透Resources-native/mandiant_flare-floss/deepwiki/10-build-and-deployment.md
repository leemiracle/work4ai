<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-floss · page 10 Build and Deployment · fetched 2026-11-16 -->

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pyinstaller/floss.spec](.github/pyinstaller/floss.spec)
- [.github/pyinstaller/hooks/hook-vivisect.py](.github/pyinstaller/hooks/hook-vivisect.py)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [floss/version.py](floss/version.py)
- [tests/test_buf_filled_with.py](tests/test_buf_filled_with.py)
- [tests/test_memdiff.py](tests/test_memdiff.py)

</details>



This document describes how FLARE-FLOSS is built, packaged, and deployed across different platforms. It covers the build system, continuous integration/continuous deployment (CI/CD) pipeline, and release process. For information about installing FLOSS, see [Installation and Setup](#2).

## Overview

FLARE-FLOSS uses GitHub Actions for its CI/CD pipeline, with separate workflows for testing, building standalone executables, and publishing to PyPI. The project produces two main types of artifacts:

1. **Standalone Executables** - Self-contained binary files for Windows, Linux, and macOS
2. **Python Package** - Published to PyPI for installation via pip

```mermaid
flowchart TD
    subgraph "Build and Deployment System"
        code["Source Code"]
        gh_actions["GitHub Actions"]
        pyinstaller["PyInstaller"]
        build_pkg["Python Build"]
        
        code --> gh_actions
        gh_actions --> pyinstaller
        gh_actions --> build_pkg
        
        pyinstaller --> standalone["Standalone Executables"]
        build_pkg --> pypi_pkg["Python Package"]
        
        standalone --> gh_release["GitHub Releases"]
        pypi_pkg --> pypi["PyPI"]
    end
```

Sources: [.github/workflows/build.yml](), [.github/workflows/publish.yml]()

## CI/CD Workflows

The project uses three main GitHub Actions workflows:

### Build Workflow

The build workflow creates standalone executables for multiple platforms:

```mermaid
flowchart TD
    trigger["Trigger: 
    - Pull request to master
    - Release published"]
    
    trigger --> matrix["Build Matrix"]
    
    subgraph matrix["Platform Matrix"]
        linux["Ubuntu 20.04"]
        windows["Windows 2019"]
        macos["macOS 13"]
    end
    
    matrix --> checkout["Checkout Code"]
    checkout --> setup_py["Setup Python 3.10"]
    setup_py --> install["Install Dependencies"]
    install --> pyinstaller["Run PyInstaller"]
    pyinstaller --> artifact["Upload Artifacts"]
    
    artifact --> test_run["Test Run on Multiple OSes"]
    
    subgraph "Release Process"
        condition{"Is Release?"}
        artifact --> condition
        condition -->|"Yes"| zip["Zip Binaries"]
        zip --> upload["Upload to GitHub Release"]
    end
```

Sources: [.github/workflows/build.yml:9-118]()

### Test Workflow

The test workflow validates code style and runs tests on multiple platforms and Python versions:

```mermaid
flowchart TD
    trigger["Trigger:
    - Push to master
    - Pull request to master"]
    
    trigger --> parallel["Parallel Jobs"]
    
    subgraph parallel["Jobs"]
        style["Code Style Checks"]
        tests["Test Matrix"]
    end
    
    style --> isort["isort"]
    style --> black["black"]
    style --> mypy["mypy"]
    
    tests --> matrix["Platform/Python Matrix"]
    
    subgraph matrix["Test Matrix"]
        linux310["Ubuntu + Python 3.10"]
        linux311["Ubuntu + Python 3.11"]
        linux312["Ubuntu + Python 3.12"]
        win310["Windows + Python 3.10"]
        win311["Windows + Python 3.11"]
        mac310["macOS + Python 3.10"]
        mac311["macOS + Python 3.11"]
    end
    
    matrix --> checkout["Checkout Code"]
    checkout --> setup["Setup Python"]
    setup --> deps["Install Dependencies"]
    deps --> pytest["Run pytest"]
```

Sources: [.github/workflows/tests.yml:1-66]()

### Publish Workflow

The publish workflow builds and publishes the Python package to PyPI:

```mermaid
flowchart TD
    trigger["Trigger:
    - Release published"]
    
    trigger --> checkout["Checkout Code"]
    checkout --> setup["Setup Python 3.10"]
    setup --> deps["Install Dependencies"]
    deps --> build["Build Python Package"]
    build --> artifact["Upload Artifact"]
    artifact --> publish["Publish to PyPI"]
```

Sources: [.github/workflows/publish.yml:1-43]()

## Building Standalone Executables

FLARE-FLOSS uses PyInstaller to create standalone executables for Windows, Linux, and macOS. The process is configured through a PyInstaller specification file.

### PyInstaller Configuration

The PyInstaller spec file includes:
- Version extraction from Git
- File paths and data files to include
- Dependencies to exclude for smaller binaries
- Application metadata

```mermaid
flowchart TD
    spec["PyInstaller Spec"]
    
    subgraph "Key Components"
        version["Version Extraction
        from Git"]
        analysis["Analysis of Dependencies"]
        excluded["Excluded Libraries"]
        icon["Application Icon"]
    end
    
    spec --> version
    spec --> analysis
    spec --> excluded
    spec --> icon
    
    excluded --> unused["Unused GUI Libraries
    - tkinter
    - PyQt5
    - vqt"]
    excluded --> heavy["Heavy Dependencies
    - numpy
    - scipy
    - matplotlib"]
    
    analysis --> pyz["Create PYZ Archive"]
    pyz --> exe["Create EXE"]
```

Sources: [.github/pyinstaller/floss.spec:1-118]()

The PyInstaller spec excludes several libraries to keep the executable size manageable:
- GUI libraries (tkinter, PyQt5)
- Heavy scientific libraries (numpy, scipy, matplotlib)
- Other unused dependencies

### Version Management

The version of FLOSS is managed in `floss/version.py`, but this file is overwritten during the build process with a version derived from Git:

```
__version__ = '3.1.1'  # Base version
```

When building with PyInstaller, the version is dynamically determined from Git tags using:

```
git describe --always --tags --long
```

This produces version strings like `v1.0.0-0-g3af38dc` where:
- `v1.0.0` is the tag
- `0` is the number of commits since the tag
- `g3af38dc` is a Git hash fragment

Sources: [floss/version.py:1-16](), [.github/pyinstaller/floss.spec:17-34]()

## Deployment Process

### GitHub Releases

When a new release is created on GitHub:

1. The build workflow is triggered
2. Standalone executables are built for all platforms
3. Executables are zipped with names like `floss-v1.0.0-windows.zip`
4. Zipped executables are uploaded to the GitHub Release page

### PyPI Publishing

Publishing to PyPI happens through a separate workflow:

1. The publish workflow is triggered by a new release
2. The Python package is built
3. The package is published to PyPI using PyPI's trusted publishing

FLARE-FLOSS uses PyPI's trusted publishing mechanism for enhanced security, which verifies the identity of the GitHub workflow before allowing package uploads.

Sources: [.github/workflows/build.yml:87-118](), [.github/workflows/publish.yml:1-43]()

## Building From Source

To build FLARE-FLOSS from source:

1. Clone the repository
2. Install dependencies:
   ```
   pip install -r requirements.txt
   pip install -e .[build]
   ```
3. Build standalone executable:
   ```
   pyinstaller .github/pyinstaller/floss.spec
   ```

The resulting executable will be in the `dist/` directory.

Sources: [.github/workflows/build.yml:37-41]()

## Build Artifacts

### Standalone Executables

Standalone executables are built for:
- Windows: `floss.exe`
- Linux: `floss`
- macOS: `floss`

Each executable is completely self-contained and requires no additional dependencies to run.

### Python Package

The Python package includes:
- Core FLOSS functionality
- Dependencies specified in `setup.py`
- Signature files required for operation

Sources: [.github/workflows/build.yml:9-46](), [.github/workflows/publish.yml:1-43]()

## Testing Framework Integration

The build and deployment system includes testing to ensure the built artifacts work correctly:

1. Code style checks using isort, black, and mypy
2. Unit tests using pytest
3. Functional tests of the built executables

The executable testing involves:
- Running the executable with `-h` to check the help message
- Running the executable on a test file to verify basic functionality

Sources: [.github/workflows/tests.yml:1-66](), [.github/workflows/build.yml:47-86]()

## Platform Matrix

FLARE-FLOSS is built and tested on the following platforms:

| Platform | Build OS | Test OS | Python Versions |
|----------|----------|---------|-----------------|
| Linux    | Ubuntu 20.04 | Ubuntu 20.04, 22.04 | 3.10, 3.11, 3.12 |
| Windows  | Windows 2019 | Windows 2019, 2022 | 3.10, 3.11 |
| macOS    | macOS 13 | macOS 13 | 3.10, 3.11 |

This matrix ensures widespread compatibility across operating systems and Python versions.

Sources: [.github/workflows/build.yml:14-25](), [.github/workflows/build.yml:51-68](), [.github/workflows/tests.yml:38-48]()