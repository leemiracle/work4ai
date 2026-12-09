<!-- source: DeepWiki mcp.deepwiki.com · repo hubertsiuzdak/snac · page 4 Development Guide · fetched 2026-12-09 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pypi-release.yml](.github/workflows/pypi-release.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This guide provides essential information for developers who want to contribute to or modify the SNAC (Multi-Scale Neural Audio Codec) codebase. It covers repository structure, development workflow, build processes, and distribution mechanisms. For information about using the API, refer to the [API Reference](#3), and for details about the core components, see the [Core Components](#2).

## Repository Structure

The SNAC repository follows a standard Python package structure with the core implementation residing in the `snac` directory.

```mermaid
graph TD
    subgraph "Repository Root"
        Root["GitHub Repository Root"]
        Root --> PackageDir["snac/ (Package Directory)"]
        Root --> BuildFiles["Build Configuration"]
        Root --> GitHubDir[".github/ (CI/CD)"]
        Root --> DocFiles["Documentation Files"]
    end
    
    subgraph "Core Package"
        PackageDir --> InitPy["__init__.py\n(Exports SNAC class)"]
        PackageDir --> SNACPy["snac.py\n(Main SNAC class)"]
        PackageDir --> VQPy["vq.py\n(Vector Quantization)"]
        PackageDir --> LayersPy["layers.py\n(Encoder & Decoder)"]
        PackageDir --> AttentionPy["attention.py\n(Attention Mechanism)"]
    end
    
    subgraph "Build & Configuration"
        BuildFiles --> SetupPy["setup.py\n(Package metadata & dependencies)"]
        BuildFiles --> RequirementsTxt["requirements.txt\n(Dependencies list)"]
    end
    
    subgraph "CI/CD"
        GitHubDir --> WorkflowsDir["workflows/"]
        WorkflowsDir --> PyPIRelease["pypi-release.yml\n(PyPI publishing workflow)"]
    end
    
    subgraph "Documentation"
        DocFiles --> ReadmeMd["README.md"]
        DocFiles --> LicenseTxt["LICENSE\n(MIT License)"]
    end
```

Sources: [.github/workflows/pypi-release.yml](), [.gitignore](), [LICENSE]()

### Core Module Responsibilities

| File | Primary Responsibility |
|------|------------------------|
| `snac/__init__.py` | Exports the SNAC class for user import |
| `snac/snac.py` | Main SNAC class implementation, orchestrates the encoding/decoding pipeline |
| `snac/vq.py` | Implements Vector Quantization (VQ) and Residual Vector Quantization (RVQ) |
| `snac/layers.py` | Implements encoder and decoder neural network architectures |
| `snac/attention.py` | Implements local multi-head attention (LocalMHA) mechanism |

## Development Environment Setup

### Prerequisites

- Python 3.7 or higher
- Git
- pip (Python package installer)

### Setting Up for Development

1. Clone the repository:
   ```bash
   git clone https://github.com/hubertsiuzdak/snac.git
   cd snac
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install in development mode:
   ```bash
   pip install -e .
   ```

4. Install development dependencies:
   ```bash
   pip install setuptools wheel
   ```

## Code Organization and Component Relationships

The following diagram illustrates how the core components interact within the SNAC system:

```mermaid
flowchart TD
    subgraph "SNAC Class Implementation"
        SNACClass["SNAC Class\n(snac.py)"]
    end
    
    subgraph "Neural Network Components"
        Encoder["Encoder\n(layers.py)"]
        Decoder["Decoder\n(layers.py)"]
        AttentionMech["LocalMHA\n(attention.py)"]
    end
    
    subgraph "Quantization"
        RVQ["ResidualVQ\n(vq.py)"]
    end
    
    SNACClass --> Encoder
    SNACClass --> RVQ
    SNACClass --> Decoder
    
    Encoder --> AttentionMech
    Decoder --> AttentionMech
```

Sources: [snac/snac.py](), [snac/layers.py](), [snac/vq.py](), [snac/attention.py]()

## Contribution Workflow

### Development Process

1. Fork the repository on GitHub
2. Create a feature branch from the main branch
3. Implement your changes following the existing code style
4. Test your changes thoroughly
5. Submit a pull request

### Code Style Guidelines

- Follow PEP 8 conventions
- Maintain consistent naming with the existing codebase
- Document public functions and classes with docstrings
- Keep code modular and maintainable

## Building and Distribution

SNAC uses GitHub Actions for automated building and publishing to PyPI when new releases are created.

```mermaid
sequenceDiagram
    participant Developer
    participant GitHub as GitHub Repository
    participant Actions as GitHub Actions
    participant PyPI
    
    Developer->>GitHub: Create Release (tag vX.Y.Z)
    Note over GitHub: Release event triggered
    GitHub->>Actions: Trigger pypi-release workflow
    Note over Actions: Workflow begins execution
    
    Actions->>Actions: Checkout code
    Actions->>Actions: Set up Python environment
    Actions->>Actions: Install build dependencies
    Note over Actions: python -m pip install --upgrade pip<br>pip install setuptools wheel
    
    Actions->>Actions: Build package
    Note over Actions: python setup.py sdist bdist_wheel
    
    Actions->>PyPI: Publish package
    Note over Actions,PyPI: Using pypa/gh-action-pypi-publish
    
    PyPI->>PyPI: Process upload
    PyPI-->>Developer: Package available via pip
```

Sources: [.github/workflows/pypi-release.yml:1-30]()

### PyPI Release Workflow Details

The automated publishing workflow is defined in `.github/workflows/pypi-release.yml` and executes the following steps:

1. Triggered when a new release is published on GitHub
2. Sets up a Python environment
3. Installs build dependencies (setuptools and wheel)
4. Builds the source distribution and wheel package
5. Publishes the package to PyPI using the PyPI API token stored in GitHub Secrets

### Manual Building

If you need to build the package locally:

```bash
python setup.py sdist bdist_wheel
```

This creates distribution files in the `dist/` directory:
- Source distribution (`.tar.gz`)
- Wheel distribution (`.whl`)

## License Information

SNAC is released under the MIT License, which allows for free use, modification, and distribution with minimal restrictions. The repository includes copyright notices for both Descript (2023) and Hubert Siuzdak (2024).

Sources: [LICENSE:1-22]()

## Further Resources

For more detailed information on specific aspects of the SNAC system:

- [Repository Structure](#4.1): Detailed explanation of each file and directory
- [Building and Distribution](#4.2): In-depth guide to the build and publish process
- [API Reference](#3): Comprehensive documentation of the public API
- [Core Components](#2): Detailed information about the main components and their interaction

---

