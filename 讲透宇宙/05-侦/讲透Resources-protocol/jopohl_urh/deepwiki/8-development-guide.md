<!-- source: DeepWiki mcp.deepwiki.com · repo jopohl/urh · page 8 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [data/release.py](data/release.py)
- [setup.py](setup.py)
- [src/urh/dev/native/ExtensionHelper.py](src/urh/dev/native/ExtensionHelper.py)
- [src/urh/dev/native/lib/csdrplay.pxd](src/urh/dev/native/lib/csdrplay.pxd)
- [src/urh/dev/native/lib/sdrplay.pyx](src/urh/dev/native/lib/sdrplay.pyx)
- [src/urh/version.py](src/urh/version.py)
- [tests/__init__.py](tests/__init__.py)

</details>



## Introduction

This guide provides technical information for developers who want to contribute to the Universal Radio Hacker (URH) project. It covers the development environment setup, build system, native extension development, testing procedures, and release process.

For general information about URH and its capabilities, see [Universal Radio Hacker Overview](#1).

## Development Environment Setup

To develop for URH, you need the following prerequisites:

| Requirement | Minimum Version | Notes |
|-------------|-----------------|-------|
| Python | 3.4+ | Python 3.4 or higher is required [setup.py:5-9]() |
| Cython | Latest | Required for building extensions [setup.py:44-51]() |
| NumPy | <2.0.0 | Required for signal processing [setup.py:145]() |
| PyQt5 | Latest | Required for the GUI [setup.py:146-152]() |
| C/C++ Compiler | Platform-specific | Required for native extensions |

### Setup Steps

1. Clone the repository
2. Install development dependencies with `pip install -e .`
3. Build native extensions with `python setup.py build_ext --inplace`

Sources: [setup.py](), [src/urh/dev/native/ExtensionHelper.py]()

## Project Structure

URH follows a modular architecture with specific directories for different components:

```mermaid
graph TB
    src["src/"] --> urh["urh/"]
    urh --> controllers["controllers/"]
    urh --> ui["ui/"]
    urh --> dev["dev/"]
    urh --> signalprocessing["signalprocessing/"]
    urh --> cythonext["cythonext/"]
    urh --> plugins["plugins/"]
    
    dev --> native["native/"]
    native --> lib["lib/"]
    
    ui --> views["views/"]
    ui --> delegates["delegates/"]
    ui --> actions["actions/"]
    
    cythonext --> perfExt["Performance-critical extensions (.pyx)"]
    lib --> deviceExt["Device extensions (.pyx/.pxd)"]
```

Sources: [setup.py:33-41](), [.gitignore:12-36]()

## Build System

URH uses setuptools and Cython to build the package, with special handling for native device extensions.

### Build Process Overview

```mermaid
flowchart TD
    setup["setup.py"] -->|"Defines build process"| getExt["get_extensions()"]
    getExt --> extHelper["ExtensionHelper"]
    extHelper -->|"Detects SDR libraries"| cythonize["cythonize()"]
    cythonize -->|"Converts .pyx to C/C++"| build["Build Extensions"]
    
    getPackages["get_packages()"] --> setup
    getPackageData["get_package_data()"] --> setup
```

The build process:
1. Detects Python environment
2. Identifies Cython extensions in `src/urh/cythonext/` [setup.py:100-105]()
3. Uses `ExtensionHelper` to detect available SDR libraries [setup.py:117-121]()
4. Compiles all extensions with appropriate compiler directives [setup.py:128-132]()
5. Packages everything for installation

Sources: [setup.py:63-132]()

## Native Extensions

URH uses two types of Cython extensions:
1. Performance-critical signal processing extensions in `src/urh/cythonext/`
2. Native device interfaces in `src/urh/dev/native/lib/`

### Device Extension Architecture

```mermaid
classDiagram
    class ExtensionHelper {
        +USE_RELATIVE_PATHS
        +COMPILER_DIRECTIVES
        +DEVICES
        +get_device_extensions_and_extras()
        +get_device_extras()
        +get_device_extension()
        +perform_health_check()
    }
    
    class setup {
        +get_extensions()
        +build_ext
    }
    
    class Device {
        +setup_device()
        +shutdown_device()
        +device_receive()
        +device_send()
    }
    
    ExtensionHelper --> setup : provides extensions
    ExtensionHelper --> Device : builds interfaces for
    
    Device <|-- RTLSDRDevice
    Device <|-- HackRFDevice
    Device <|-- BladeRFDevice
    Device <|-- AirSpyDevice
    Device <|-- SDRPlayDevice
    Device <|-- PlutoSDRDevice
```

### Developing Device Extensions

To create an extension for a new SDR device:

1. Define the device in `DEVICES` dictionary in `ExtensionHelper.py` [src/urh/dev/native/ExtensionHelper.py:22-51]()
2. Create a `.pxd` file with C function declarations (like `csdrplay.pxd`)
3. Create a `.pyx` file with Python wrapper code (like `sdrplay.pyx`)
4. The extension will be automatically detected and built if the corresponding library is found

Sources: [src/urh/dev/native/ExtensionHelper.py](), [src/urh/dev/native/lib/sdrplay.pyx](), [src/urh/dev/native/lib/csdrplay.pxd]()

## Testing

URH uses pytest for testing. The test directory is automatically included in the Python path for importing URH modules:

```python
# From tests/__init__.py
import os
import sys

f = os.readlink(__file__) if os.path.islink(__file__) else __file__
path = os.path.realpath(os.path.join(f, "..", "..", "src"))

if path not in sys.path:
    sys.path.insert(0, path)
```

### Running Tests

To run all tests:
```
pytest
```

To run specific tests:
```
pytest tests/test_specific_module.py
```

Sources: [tests/__init__.py]()

## Release Process

URH follows a systematic release process defined in `data/release.py`.

### Release Flow

```mermaid
flowchart TD
    start["Start Release"] -->|"Call cleanup()"| clean["Clean temporary files"]
    clean -->|"Call release()"| check["Check current branch"]
    check -->|"Must be master"| ver["Increment version number"]
    ver -->|"Update src/urh/version.py"| commit["Commit version change"]
    commit --> push["Push to GitHub"]
    push --> tag["Create new version tag"]
    tag --> pushTag["Push tag to GitHub"]
    pushTag --> docker["Build Docker images"]
    docker --> pushDocker["Push Docker images"]
```

The release process:
1. Cleans temporary files [data/release.py:9-24]()
2. Ensures release is from master branch [data/release.py:36-44]()
3. Creates a marker file to indicate release mode [data/release.py:46]()
4. Increments version number [data/release.py:48-62]()
5. Commits and pushes changes [data/release.py:64-69]()
6. Creates and pushes a new version tag [data/release.py:71-81]()
7. Builds and pushes Docker images [data/release.py:85-101]()

Version number format: `MAJOR.MINOR.PATCH` (e.g., `2.9.8`) [src/urh/version.py:1]()

Sources: [data/release.py](), [src/urh/version.py]()

## Native Extension Development Details

The extension development process involves working with Cython to interface with C libraries. 

### Extension Development Workflow

```mermaid
flowchart LR
    req["Identify SDR requirement"] --> detect["Add to ExtensionHelper.DEVICES"]
    detect --> header["Create .pxd for C declarations"]
    header --> wrapper["Create .pyx Python wrapper"]
    wrapper --> test["Test with perform_health_check()"]
    
    subgraph "Device Dict Configuration"
        device["DEVICES entry"] --> lib["lib: Library name"]
        device --> func["test_function: Availability function"]
        device --> extras["extras: Optional features"]
        device --> api["api_version_check_code: Version detection"]
    end
```

### Platform-Specific Considerations

URH handles different platforms with specific compiler flags:

```python
if sys.platform == "win32":
    OPEN_MP_FLAG = "/openmp"
    NO_NUMPY_WARNINGS_FLAG = ""
elif sys.platform == "darwin":
    OPEN_MP_FLAG = ""  # no OpenMP support in default Mac OSX compiler
    NO_NUMPY_WARNINGS_FLAG = "-Wno-#warnings"
else:
    OPEN_MP_FLAG = "-fopenmp"
    NO_NUMPY_WARNINGS_FLAG = "-Wno-cpp"
```

Sources: [src/urh/dev/native/ExtensionHelper.py:22-56](), [setup.py:23-31]()

## Contribution Guidelines

URH is licensed under the GNU General Public License v3.

### Contribution Process

1. Fork the repository on GitHub
2. Create a feature branch
3. Implement your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

### Coding Standards

- Follow existing code structure and style
- Document public functions and classes
- Write tests for new features
- Use type hints where appropriate

Sources: [LICENSE]()

## Extension Health Check

URH provides a function to verify the health of compiled extensions:

```python
# From ExtensionHelper.py
def perform_health_check() -> str:
    result = []
    for device in sorted(DEVICES.keys()):
        try:
            _ = import_module("urh.dev.native.lib." + device)
            result.append(device + " -- OK")
        except ImportError as e:
            result.append(device + " -- ERROR: " + str(e))

    return "\n".join(result)
```

This function can be useful for debugging extension issues on different platforms.

Sources: [src/urh/dev/native/ExtensionHelper.py:287-296]()

---

