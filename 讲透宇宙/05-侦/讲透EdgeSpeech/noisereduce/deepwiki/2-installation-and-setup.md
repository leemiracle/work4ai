<!-- source: DeepWiki mcp.deepwiki.com · repo timsainb/noisereduce · page 2 Installation and Setup · fetched 2026-11-25 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [environment.yml](environment.yml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides comprehensive guidance for installing the noisereduce library and setting up your development environment. It covers basic user installation, development setup, optional dependencies, and environment configuration. For usage instructions after installation, see [User Guide](#3). For development workflows and contribution guidelines, see [Development Guide](#6).

## Installation Methods Overview

The noisereduce package supports multiple installation approaches depending on your use case and requirements. The installation process is managed through standard Python packaging tools with dependencies defined in the package configuration.

### Installation Flow Diagram

```mermaid
flowchart TD
    USER["User Installation Need"] --> METHOD{Installation Method}
    
    METHOD -->|End User| PIP["pip install noisereduce"]
    METHOD -->|Development| DEV["Development Installation"]
    METHOD -->|Conda Environment| CONDA["Conda Setup"]
    
    PIP --> CORE["Core Dependencies Installation"]
    DEV --> EDITABLE["pip install -e ."]
    CONDA --> ENV_FILE["environment.yml"]
    
    CORE --> OPTIONAL{Optional Dependencies}
    EDITABLE --> DEV_DEPS["Development Dependencies"]
    ENV_FILE --> CONDA_DEPS["Conda Dependencies"]
    
    OPTIONAL -->|PyTorch Features| TORCH["pip install noisereduce[PyTorch]"]
    OPTIONAL -->|Standard Only| COMPLETE["Installation Complete"]
    
    DEV_DEPS --> TEST_DEPS["pytest, coverage, etc."]
    TORCH --> GPU_SUPPORT["GPU Acceleration Available"]
    CONDA_DEPS --> NOTEBOOK["Jupyter Notebook Ready"]
    
    TEST_DEPS --> DEV_COMPLETE["Development Environment Ready"]
    GPU_SUPPORT --> COMPLETE
    NOTEBOOK --> COMPLETE
    DEV_COMPLETE --> COMPLETE
```

Sources: [setup.py:1-28](), [environment.yml:1-14](), [requirements.txt:1-17]()

## Basic Installation

### Standard Installation

Install noisereduce from PyPI using pip:

```bash
pip install noisereduce
```

This installs the core package with essential dependencies as specified in the package configuration.

### Installation with PyTorch Support

For GPU acceleration and neural network integration capabilities, install with PyTorch support:

```bash
pip install noisereduce[PyTorch]
```

This includes the optional PyTorch dependency with version constraints for compatibility.

Sources: [setup.py:25-27]()

## Development Installation

### Local Development Setup

For contributing to the project or modifying the source code, install in editable mode:

```bash
git clone https://github.com/timsainb/noisereduce.git
cd noisereduce
pip install -e .
```

### Development Dependencies

Install additional development and testing dependencies:

```bash
pip install -r requirements.txt
```

This includes testing frameworks, coverage tools, and development utilities.

Sources: [requirements.txt:12-17]()

## Conda Environment Setup

### Creating the Environment

Use the provided conda environment file for a complete development setup:

```bash
conda env create -f environment.yml
conda activate noisereduce
```

The conda environment includes Python 3.6 and Jupyter notebook support for interactive development.

### Environment Configuration

The conda environment specification includes:
- Python 3.6 runtime
- Jupyter notebook with version constraints
- Core scientific computing packages
- Package installation via pip

Sources: [environment.yml:1-14]()

## Dependencies Architecture

### Core Dependencies Structure

```mermaid
graph TB
    subgraph "noisereduce Package"
        MAIN["noisereduce"]
    end
    
    subgraph "Core Dependencies"
        SCIPY["scipy"]
        MATPLOTLIB["matplotlib"]  
        NUMPY["numpy"]
        TQDM["tqdm"]
        JOBLIB["joblib"]
    end
    
    subgraph "Optional Dependencies"
        TORCH["torch>=1.9.0"]
    end
    
    subgraph "Development Dependencies"
        PYTEST["pytest>=3.6"]
        COVERAGE["coverage"]
        PYTEST_COV["pytest-cov"]
        PYTEST_ORDER["pytest-ordering"]
        COVERALLS["python-coveralls"]
    end
    
    MAIN --> SCIPY
    MAIN --> MATPLOTLIB
    MAIN --> NUMPY
    MAIN --> TQDM
    MAIN --> JOBLIB
    
    MAIN -.->|extras_require| TORCH
    
    MAIN -.->|development| PYTEST
    MAIN -.->|development| COVERAGE
    MAIN -.->|development| PYTEST_COV
    MAIN -.->|development| PYTEST_ORDER
    MAIN -.->|development| COVERALLS
```

Sources: [setup.py:24](), [setup.py:25-27](), [requirements.txt:12-17]()

### Dependency Specifications

| Dependency | Purpose | Version Constraint | Required |
|------------|---------|-------------------|----------|
| `scipy` | Scientific computing, signal processing | Latest | Yes |
| `matplotlib` | Plotting and visualization | Latest | Yes |
| `numpy` | Numerical arrays and operations | Latest | Yes |
| `tqdm` | Progress bars for processing | Latest | Yes |
| `joblib` | Parallel processing utilities | Latest | Yes |
| `torch` | PyTorch for GPU acceleration | >=1.9.0 | Optional |

Sources: [setup.py:24](), [setup.py:26]()

## Installation Verification

### Testing Basic Installation

Verify the installation by importing the main module:

```python
import noisereduce as nr
print(nr.__version__)
```

### Testing PyTorch Integration

If PyTorch was installed, verify the optional components:

```python
import noisereduce as nr
# Test TorchGate availability
try:
    from noisereduce.torchgate import TorchGate
    print("PyTorch integration available")
except ImportError:
    print("PyTorch not available")
```

### Running Tests

For development installations, run the test suite to verify everything works correctly:

```bash
pytest tests/
```

Sources: [requirements.txt:14]()

## Package Configuration Details

### Setup Configuration

The package is configured with standard Python packaging metadata including:
- Package name: `noisereduce`
- Version: `3.0.3`
- License: MIT
- Python 3 compatibility
- Scientific/research classification

### Distribution Settings

The package supports:
- Automatic package discovery via `find_packages()`
- Long description from README.md
- Markdown content type for package description
- PyPI classification for discoverability

Sources: [setup.py:6-23]()

## Troubleshooting Installation

### Common Issues

1. **Missing dependencies**: Ensure pip is up to date before installation
2. **PyTorch compatibility**: Verify CUDA version compatibility if using GPU features
3. **Python version**: The conda environment specifies Python 3.6, but the package supports Python 3 generally
4. **Development tools**: Some development dependencies may require additional system libraries

### Environment Conflicts

When using conda environments, activate the correct environment before installation to avoid conflicts with system packages or other environments.

Sources: [environment.yml:6](), [setup.py:17-19]()

---

