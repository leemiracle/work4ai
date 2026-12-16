<!-- source: DeepWiki mcp.deepwiki.com · repo eshard/scared · page 2 Installation & Configuration · fetched 2026-11-16 -->

# Installation & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [.gitattributes](.gitattributes)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document explains how to install and configure the `scared` side-channel analysis framework. It covers installation requirements, methods, and dependencies. For information about the architectural overview of the framework, see [Architecture](#3).

## System Requirements

The `scared` framework has the following system requirements:

- **Python Version**: 3.6.0 to 3.9.x
- **Operating System**: Platform independent

## Installation Methods

There are two main methods to install the `scared` framework:

### Installation Workflow

```mermaid
graph TB
    Start["Start"] --> CheckPython["Check Python Version (3.6-3.9)"]
    CheckPython --> InstallChoice{"Choose Installation Method"}
    
    InstallChoice -->|"Via pip (recommended)"| PipInstall["pip install scared"]
    InstallChoice -->|"From source"| CloneRepo["git clone repository"]
    
    CloneRepo --> RunSetup["python setup.py install"]
    
    PipInstall --> VerifyInstall["Verify installation: import scared"]
    RunSetup --> VerifyInstall
    
    VerifyInstall --> End["End"]
```

Sources: [setup.cfg:35-35](), [setup.py:28-31]()

### Method 1: Using pip

The simplest way to install `scared` is using pip:

```bash
pip install scared
```

This command will automatically install `scared` and all its dependencies.

### Method 2: Installing from Source

To install from source:

1. Clone the repository:
   ```bash
   git clone https://github.com/eshard/scared.git
   ```

2. Navigate to the cloned directory:
   ```bash
   cd scared
   ```

3. Install the package:
   ```bash
   python setup.py install
   ```

Sources: [setup.py:1-31]()

## Dependencies

The `scared` framework requires several dependencies that are critical for its functionality.

### Dependency Structure

```mermaid
graph TD
    subgraph "scared Framework Components"
        CORE["Core Functionality"]
        ANALYSIS["Analysis Capabilities"]
        PERFORMANCE["Performance Optimization"]
    end
    
    NUMPY["numpy"] --> CORE
    ESTRACES["estraces"] --> CORE
    SCIPY["scipy"] --> ANALYSIS
    NUMBA["numba"] --> PERFORMANCE
    PSUTIL["psutil"] --> PERFORMANCE
    
    CORE --> SCARED["scared Framework"]
    ANALYSIS --> SCARED
    PERFORMANCE --> SCARED
```

### Core Dependencies

| Dependency | Purpose |
|------------|---------|
| `numpy`    | Provides numerical computation capabilities for array handling and mathematical operations |
| `estraces` | Handles trace data for side-channel analysis |
| `psutil`   | Manages system resources and monitoring |
| `numba`    | Accelerates computations through just-in-time compilation |
| `scipy`    | Provides scientific computing algorithms and statistical functions |

Sources: [setup.cfg:36-40]()

### Development Dependencies

These dependencies are only required for development and testing:

- `pytest` - For running the test suite
- `pycrypto` - Cryptographic algorithms for testing
- `pydocstyle<4` - Documentation style checking
- `flake8` - Code linting
- `pep8-naming` - Checking naming conventions
- `flake8-docstrings` - Linting documentation strings

Sources: [setup.cfg:42-48]()

## Verifying Installation

To verify that `scared` has been installed correctly, run the following in a Python interpreter:

```python
import scared
print(scared.__version__)
```

If no errors occur and a version number is displayed, the installation was successful.

## Configuration

The `scared` framework has minimal configuration requirements. Most functionality works without additional configuration after installation.

### Python Environment Configuration

For optimal performance, it's recommended to use a dedicated Python environment:

```mermaid
graph TD
    PY["Python 3.6-3.9"] --> VENV["Create Virtual Environment"]
    VENV --> ACTIVATE["Activate Environment"]
    ACTIVATE --> INSTALL["Install scared"]
    INSTALL --> CONFIGURE["Import and Use scared"]
```

### Using with Jupyter

`scared` is designed to work well with Jupyter notebooks, which is useful for interactive analysis:

```python
# In Jupyter notebook
import scared
# Now you can use scared's analysis capabilities
```

Sources: [setup.cfg:19-21]()

## Library Metadata

The `scared` framework is maintained by eshard and is released under the GNU Lesser General Public License v3 (LGPLv3).

| Metadata | Value |
|----------|-------|
| Name | scared |
| Description | Side-channel analysis framework |
| Author | eshard |
| License | GNU Lesser General Public License v3 (LGPLv3) |
| Documentation | https://eshard.gitlab.io/scared |

Sources: [setup.cfg:1-29]()

## Troubleshooting

### Common Installation Issues

1. **Python Version Compatibility**
   - Error: If you see errors about Python version incompatibility
   - Solution: Ensure you're using Python 3.6 to 3.9

2. **Dependency Conflicts**
   - Error: Conflicts with existing packages
   - Solution: Consider using a virtual environment to isolate the installation

3. **Build Errors on Installation from Source**
   - Error: Compilation errors during installation
   - Solution: Ensure you have appropriate development tools installed for your platform

Sources: [setup.cfg:35-35](), [setup.cfg:42-48]()

---

