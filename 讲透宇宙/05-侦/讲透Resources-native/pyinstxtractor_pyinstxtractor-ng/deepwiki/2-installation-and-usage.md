<!-- source: DeepWiki mcp.deepwiki.com · repo pyinstxtractor/pyinstxtractor-ng · page 2 Installation and Usage · fetched 2026-11-16 -->

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive instructions for installing and using PyInstxtractor-NG, a tool designed to extract the contents of PyInstaller-generated executable files. For information about the core extraction process and how the tool handles encrypted executables, see [Core Functionality](#3).

## Installation Methods

PyInstxtractor-NG can be installed through multiple methods, depending on your requirements and environment.

### Precompiled Binaries

The simplest way to use PyInstxtractor-NG is through precompiled binaries available for both Linux and Windows platforms.

1. Download the appropriate binary for your platform from the [GitHub releases page](https://github.com/pyinstxtractor/pyinstxtractor-ng/releases)
2. No additional installation or Python environment is required
3. The binary can be executed directly from your file system

```mermaid
flowchart LR
    A["Download Binary"] --> B["Execute Binary"]
    B --> C["Extract PyInstaller Executables"]
```

Sources: [README.md:12-14]()

### PyPI Package Installation

For users who prefer to install PyInstxtractor-NG as a Python package:

```bash
pip install pyinstxtractor-ng
```

This will install the tool along with its dependencies (xdis and PyCryptoDome).

```mermaid
flowchart LR
    A["pip install pyinstxtractor-ng"] --> B["Install Dependencies"]
    B --> C["xdis v6.1.3"]
    B --> D["PyCryptoDome v3.17"]
    B --> E["Create Command Line Entry Point"]
```

Sources: [pyproject.toml:1-14](), [requirements.txt:1-2]()

## Command-Line Usage

PyInstxtractor-NG operates as a command-line tool with a straightforward interface.

### Basic Usage

```bash
# Linux
./pyinstxtractor-ng <filename>

# Windows
pyinstxtractor-ng <filename>
```

On Windows, you can also drag and drop the PyInstaller executable file onto the PyInstxtractor-NG icon.

Sources: [README.md:26-31]()

### Command-Line Options

PyInstxtractor-NG accepts the following command-line arguments:

| Argument | Description |
|----------|-------------|
| `filename` | Path to the PyInstaller executable to extract (required) |
| `-h, --help` | Show help message and exit |
| `-d, --one-dir` | One directory mode, extracts the PYZ to the same directory |

Sources: [README.md:16-25]()

### Usage Workflow

The general workflow for using PyInstxtractor-NG is illustrated below:

```mermaid
flowchart TD
    A["Input: PyInstaller Executable"] --> B["pyinstxtractor-ng"]
    B --> C{"Extract Files"}
    C -->|Default Mode| D["Create directory: <filename>_extracted"]
    C -->|One-Dir Mode| E["Extract PYZ to same directory"]
    D --> F["Extracted Files"]
    E --> F
```

Sources: [README.md:11-39]()

## One-Dir Mode Feature

The `--one-dir` mode is a useful feature for directly running extracted files without additional configuration.

### Using One-Dir Mode

```bash
# Example of using one-dir mode
pyinstxtractor-ng --one-dir main.exe
cd main.exe_extracted
python main.py
```

This mode extracts the PYZ archive into the same directory as the executable, preserving the original directory structure that the PyInstaller executable expects. This allows you to run the extracted Python files directly.

```mermaid
flowchart LR
    A["PyInstaller Executable"] --> B["pyinstxtractor-ng --one-dir"]
    B --> C["Extract to <filename>_extracted"]
    C --> D["Run Python Files Directly"]
    D --> E["python main.py"]
```

Sources: [README.md:33-39]()

## Installation Options Comparison

The table below compares the different installation methods:

| Method | Python Required | Advantages | Best For |
|--------|----------------|------------|----------|
| Precompiled Binaries | No | No dependencies needed, ready to use | Quick usage without setup |
| PyPI Package | Yes (≥3.8) | Integrated with Python ecosystem | Users already working with Python |

Sources: [README.md:12-14](), [pyproject.toml:10]()

## System Requirements

PyInstxtractor-NG has the following system requirements:

1. When using as a Python package:
   - Python 3.8 or newer
   - Dependencies: xdis 6.1.3 and PyCryptoDome 3.17

2. When using precompiled binaries:
   - No specific requirements (binaries are self-contained)

```mermaid
flowchart TD
    subgraph "Package Dependencies"
        A["pyinstxtractor-ng"] --> B["xdis==6.1.3"]
        A --> C["PyCryptoDome==3.17"]
    end
    
    subgraph "Python Requirements"
        D["Python >= 3.8"]
    end
    
    A -.-> D
```

Sources: [pyproject.toml:9-10](), [requirements.txt:1-2]()

## Supported File Types

PyInstxtractor-NG supports extraction of:

- Linux ELF executables created with PyInstaller
- Windows PE executables created with PyInstaller
- Both encrypted and non-encrypted PyInstaller archives

Sources: [README.md:3-9]()

---

