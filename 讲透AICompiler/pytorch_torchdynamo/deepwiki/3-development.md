<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/torchdynamo · page 3 Development · fetched 2026-11-17 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.gitignore](.gitignore)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides essential information for developers working with or contributing to TorchDynamo. It covers setting up a development environment, understanding the project structure, CI/CD processes, and troubleshooting common issues. For information about the architecture and core components, see [Overview](#1) and [Core Components](#2).

## Development Environment Setup

### Prerequisites and Installation

TorchDynamo development requires a specific environment setup to ensure compatibility and proper functionality. The diagram below illustrates the setup process and dependencies:

```mermaid
flowchart TD
    A["Git Clone Repository"] --> B["Install in Development Mode"]
    B --> C["Install Development Dependencies"]
    
    subgraph "setup.py Configuration"
        D["package_include"]
        E["install_requires"]
    end
    
    subgraph "requirements.txt"
        F["Development Tools"]
        G["Testing Tools"]
    end
    
    D --> B
    E --> B
    F --> C
    G --> C
```

To set up your development environment:

1. Clone the repository:
```bash
git clone https://github.com/pytorch/torchdynamo.git
cd torchdynamo
```

2. Install TorchDynamo in development mode:
```bash
pip install -e .
```

3. Install development dependencies:
```bash
pip install -r requirements.txt
```

Sources: [setup.py](), [requirements.txt]()

### Development Dependencies

TorchDynamo has specific version requirements for both runtime and development dependencies:

| Category | Packages | Version Constraints |
|----------|----------|---------------------|
| **Python Support** | Python | >=3.7, <3.11 |
| **Runtime Dependencies** | PyTorch | >=1.13.0 |
| | numpy, tabulate, pyyaml, dill, jinja2, networkx, sympy | Latest compatible |
| **Development Tools** | black | 24.3.0 |
| | flake8 | 5.0.4 |
| | isort | 5.10.1 |
| | mypy | 0.960 |
| **Testing** | pytest | Latest compatible |

The Python version constraint (>=3.7, <3.11) is particularly important as TorchDynamo is not yet compatible with Python 3.11+.

Sources: [setup.py:31-40](), [setup.py:53](), [requirements.txt:1-14]()

## Project Structure

TorchDynamo's package structure is defined in `setup.py`, which provides insight into the repository organization and components:

```mermaid
flowchart TD
    subgraph "TorchDynamo Repository Structure"
        A["setup.py: package_include"] --> B["torchdynamo"]
        A --> C["torchdynamo.*"]
        A --> D["torchinductor"]
        A --> E["torchinductor.*"]
        
        F["Development Mode Only"] --> G["benchmarks"]
        F --> H["benchmarks.microbenchmarks"]
        F --> I["benchmarks.microbenchmarks.*"]
        
        J["Package Data"] --> K["torchinductor.codegen: *.h, *.j2"]
    end
```

When installed in development mode (`develop` in `sys.argv`), additional benchmark packages are included to facilitate performance testing and comparison.

Sources: [setup.py:17-29](), [setup.py:56-58]()

### Package Metadata

The package metadata in `setup.py` provides important information about TorchDynamo:

| Metadata | Value |
|----------|-------|
| Name | torchdynamo |
| Version | 1.14.0.dev0 |
| URL | https://github.com/pytorch/torchdynamo |
| Description | A Python-level JIT compiler designed to make unmodified PyTorch programs faster |
| Author | Jason Ansel |
| License | BSD-3 |

This metadata helps identify the package version, purpose, and licensing for developers working with the codebase.

Sources: [setup.py:42-54]()

## CI/CD Process

TorchDynamo uses CircleCI for continuous integration and deployment, as indicated by the `.circleci/config.yml` file. The CI/CD pipeline ensures code quality and compatibility across supported environments.

```mermaid
flowchart LR
    A["GitHub Repository"] --> B[".circleci/config.yml"]
    B --> C["CircleCI Pipeline"]
    
    subgraph "CircleCI Pipeline Structure"
        D["version: 2.1"]
        E["commands"]
        F["jobs"]
        G["workflows"]
    end
    
    C --> D
    C --> E
    C --> F
    C --> G
```

A typical CI workflow involves:

1. Setting up test environments with different Python versions (3.7-3.10)
2. Installing dependencies from `requirements.txt`
3. Running code quality checks:
   - Code formatting (black)
   - Import sorting (isort)
   - Linting (flake8)
   - Type checking (mypy)
4. Executing the test suite (pytest)
5. Building packages for release

Sources: [.circleci/config.yml:1-5]()

## Troubleshooting Development Issues

### Common Development Artifacts

The `.gitignore` file provides insight into development artifacts and potential troubleshooting areas:

```mermaid
flowchart TD
    A[".gitignore Entries"] --> B["Build Artifacts"]
    A --> C["Editor/IDE Files"]
    A --> D["Debugging Tools"]
    A --> E["Environment Files"]
    
    B --> B1["*.so"]
    B --> B2["build/"]
    B --> B3["dist/"]
    B --> B4["*.egg-info"]
    
    C --> C1["*.swp, *.swo (Vim)"]
    C --> C2[".vscode/ (VS Code)"]
    C --> C3[".idea/ (PyCharm)"]
    
    D --> D1["minifier_launcher.py"]
    D --> D2["repro.py"]
    
    E --> E1[".envrc (direnv)"]
    E --> E2[".psenvrc (posh-direnv)"]
```

The presence of specialized debug files (`minifier_launcher.py` and `repro.py`) suggests tools for generating minimal reproduction cases for complex issues.

Sources: [.gitignore:1-72]()

### Resolving Common Issues

#### Python Version Incompatibility

**Issue**: Installation or import errors due to incompatible Python version.
**Solution**: Verify you're using Python ≥3.7 and <3.11. TorchDynamo explicitly doesn't support Python 3.11+ yet.

```python
import sys
print(sys.version)  # Should be 3.7.x, 3.8.x, 3.9.x, or 3.10.x
```

#### PyTorch Version Issues

**Issue**: Runtime errors or unexpected behavior due to PyTorch version mismatch.
**Solution**: Ensure you're using PyTorch ≥1.13.0 as required by TorchDynamo.

```python
import torch
print(torch.__version__)  # Should be ≥1.13.0
```

#### Build and Compilation Errors

**Issue**: Errors when compiling C extensions (typically for `.so` files).
**Solution**: Install required build tools for your platform and check for error messages indicating missing dependencies.

Sources: [setup.py:53](), [setup.py:32](), [.gitignore:1]()

## Contributing Guidelines

While not explicitly defined in the provided files, typical contribution workflow for TorchDynamo would include:

1. Setting up the development environment as described above
2. Creating a feature branch
3. Making changes with adherence to coding standards:
   - Formatting with `black`
   - Sorting imports with `isort`
   - Ensuring code passes `flake8` and `mypy` checks
4. Writing tests for new functionality
5. Submitting a pull request to the main repository

The specific code formatting and quality tools with pinned versions in `requirements.txt` indicate a strong emphasis on code quality and consistency.

Sources: [requirements.txt:1-4]()

## Summary

This document has provided the essential information needed for developing and troubleshooting TorchDynamo based on the repository's configuration files. The key aspects covered include environment setup, project structure, CI/CD processes, and common troubleshooting approaches. For more detailed information about specific components, refer to the relevant sections in [Core Components](#2).

---

