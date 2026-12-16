<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tf-slim · page 2 Installation & Setup · fetched 2026-11-24 -->

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pip_pkg.sh](pip_pkg.sh)
- [setup.py](setup.py)
- [tests_release.sh](tests_release.sh)
- [tf_slim/data/__init__.py](tf_slim/data/__init__.py)
- [tf_slim/data/data_decoder.py](tf_slim/data/data_decoder.py)
- [tf_slim/data/data_provider.py](tf_slim/data/data_provider.py)
- [tf_slim/data/dataset.py](tf_slim/data/dataset.py)
- [tf_slim/data/dataset_data_provider.py](tf_slim/data/dataset_data_provider.py)
- [tf_slim/metrics/classification_test.py](tf_slim/metrics/classification_test.py)

</details>



This document provides comprehensive instructions for installing and setting up TF-Slim, covering standard installation methods, development environment configuration, and verification procedures. For information about the core concepts and architecture after installation, see [Core Concepts](#3).

## Prerequisites

TF-Slim requires TensorFlow to be installed as it builds upon TensorFlow's core functionality. The package supports multiple Python versions and has minimal external dependencies.

### Supported Python Versions

Based on the package specification, TF-Slim supports:
- Python 2.7
- Python 3.4, 3.5, 3.6

### Required Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `absl-py` | >= 0.2.2 | Command-line flag handling and logging utilities |
| `nose` | Any | Required for running the test suite (development only) |

**Sources:** [setup.py:29-30](), [setup.py:62-67]()

## Installation Methods

### Via pip (Recommended)

The standard installation method uses pip to install the pre-built wheel package:

```bash
pip install tf-slim
```

This installs the latest stable version from the Python Package Index (PyPI).

### From Source

To install from source, clone the repository and use the setup script:

```bash
git clone https://github.com/google-research/tf-slim.git
cd tf-slim
python setup.py install
```

**Sources:** [setup.py:37-84]()

## Package Build System

The following diagram illustrates the build and packaging system used by TF-Slim:

```mermaid
flowchart TD
    SRC["Source Code"] --> SETUP["setup.py"]
    SETUP --> WHEEL["pip_pkg.sh"]
    WHEEL --> BUILD["bdist_wheel --universal"]
    BUILD --> PKG["tf_slim-*.whl"]
    
    TEST["tests_release.sh"] --> UNITTEST["python setup.py test"]
    UNITTEST --> INSTALL["pip install wheel"]
    INSTALL --> VERIFY["import tf_slim"]
    
    DOCKER["Docker Container"] --> TEST
    PKG --> PYPI["PyPI Distribution"]
    
    subgraph "Build Components"
        SETUP
        WHEEL  
        BUILD
    end
    
    subgraph "Testing Pipeline"
        TEST
        UNITTEST
        INSTALL
        VERIFY
    end
```

**Sources:** [setup.py:37-84](), [pip_pkg.sh:41](), [tests_release.sh:47-57]()

## Development Setup

### Building Development Package

For development work, use the provided build script to create a wheel package:

```bash
./pip_pkg.sh /path/to/destination/directory
```

This script executes the following operations:
1. Creates the destination directory if it doesn't exist
2. Builds a universal wheel using `setup.py bdist_wheel --universal`
3. Outputs the wheel file to the specified destination

The build process supports additional arguments that are passed through to `setup.py`:

```bash
./pip_pkg.sh /tmp/tf_slim_pkg --release
```

**Sources:** [pip_pkg.sh:22-44]()

### Running Tests

Execute the complete test suite using the setup script:

```bash
python setup.py test
```

The test configuration uses `nose` as the test runner with the collector pattern to automatically discover and execute tests throughout the codebase.

**Sources:** [setup.py:44](), [tests_release.sh:47]()

## Docker-based Development Environment

### Testing with Different TensorFlow Versions

The project provides Docker-based testing for compatibility verification across TensorFlow versions:

#### Latest TensorFlow Version
```bash
docker run --rm -v $(pwd):/workspace \
  --workdir /workspace tensorflow/tensorflow:latest \
  bash tests_release.sh
```

#### Nightly TensorFlow Version
```bash
docker run --rm -v $(pwd):/workspace \
  --workdir /workspace tensorflow/tensorflow:nightly \
  bash tests_release.sh
```

The `tests_release.sh` script performs the following sequence:
1. Runs the complete test suite
2. Builds the wheel package
3. Installs the wheel in a clean environment
4. Verifies the installation by importing the package
5. Copies the wheel to the repository root for distribution

**Sources:** [tests_release.sh:24-33](), [tests_release.sh:42-66]()

## Installation Verification

### Basic Import Test

Verify that TF-Slim is correctly installed by importing the main module:

```bash
python -c 'import tf_slim'
```

This command should execute without errors if the installation was successful.

### Development Verification Process

The following diagram shows the verification process used in the release pipeline:

```mermaid
flowchart LR
    START["Installation Complete"] --> TEMP["mktemp -d"]
    TEMP --> MOVE["cd temp_dir"]
    MOVE --> IMPORT["python -c 'import tf_slim'"]
    IMPORT --> SUCCESS["Verification Success"]
    IMPORT --> FAIL["Import Error"]
    
    subgraph "Isolation Strategy"
        TEMP
        MOVE
    end
    
    subgraph "Test Results"
        SUCCESS
        FAIL
    end
```

The verification process moves to a temporary directory to ensure the import resolves to the installed wheel package rather than local source files.

**Sources:** [tests_release.sh:55-57]()

## Package Metadata and Distribution

The package configuration defines comprehensive metadata for distribution:

| Property | Value |
|----------|--------|
| Package Name | `tf_slim` |
| Version | `1.2.0` |
| License | Apache 2.0 |
| Development Status | Beta |
| Wheel Type | Universal (Python 2/3 compatible) |

### Target Audiences
- Developers
- Education 
- Science/Research

### Topic Classifications
- Scientific/Engineering
- Mathematics
- Artificial Intelligence
- Software Development Libraries

**Sources:** [setup.py:38-84]()

This installation and setup process integrates with TF-Slim's modular architecture, providing the foundation for using the data processing pipeline (see [Data Processing Pipeline](#3.3)), training system (see [Training & Optimization](#4)), and evaluation framework (see [Evaluation & Metrics](#5)).

---

