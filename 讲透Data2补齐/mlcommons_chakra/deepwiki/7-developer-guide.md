<!-- source: DeepWiki mcp.deepwiki.com · repo mlcommons/chakra · page 7 Developer Guide · fetched 2026-11-22 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cpp_lint.yml](.github/workflows/cpp_lint.yml)
- [.github/workflows/python_lint.yml](.github/workflows/python_lint.yml)
- [README.md](README.md)
- [requirements-dev.txt](requirements-dev.txt)
- [setup.py](setup.py)
- [tests/converter/test_pytorch_tensor.py](tests/converter/test_pytorch_tensor.py)

</details>



This document provides an overview of the development environment, tooling, and processes for contributing to the Chakra framework. It covers the build system, testing infrastructure, continuous integration pipelines, and development workflows. 

For detailed information about specific components, see [Build System and Dependencies](#6.1), [Testing Framework](#6.2), and [Continuous Integration](#6.3). For API documentation of core classes, see [API Reference](#7).

## Development Architecture Overview

Chakra is implemented as a hybrid Python/C++ project with a sophisticated build and testing infrastructure. The codebase is organized into distinct layers with different tooling requirements.

### Codebase Structure

```mermaid
graph TD
    subgraph "Python Layer"
        A["src/trace_link/"]
        B["src/converter/"]  
        C["src/visualizer/"]
        D["src/generator/"]
        E["src/timeline_visualizer/"]
    end
    
    subgraph "C++ Layer"
        F["c++/ETFeeder/"]
        G["c++/tests/"]
    end
    
    subgraph "Protocol Buffers"
        H["src/trace_link/et_def.proto"]
        I["proto.lock"]
    end
    
    subgraph "Build & Config"
        J["pyproject.toml"]
        K[".clang-format"]
        L["requirements-dev.txt"]
        M["CMakeLists.txt"]
    end
    
    subgraph "CI/CD Workflows"
        N[".github/workflows/python_lint.yml"]
        O[".github/workflows/cpp_lint.yml"]
        P[".github/workflows/cla.yml"]
    end
    
    A --> H
    B --> H
    F --> H
    G --> F
    N --> A
    N --> B
    N --> C
    N --> D
    N --> E
    O --> F
    O --> G
    J --> A
    K --> F
    L --> N
```

The development environment requires coordination between Python packaging tools, C++ build systems, and protocol buffer compilation.

**Sources:** [.github/workflows/python_lint.yml:1-33](), [.github/workflows/cpp_lint.yml:1-20](), [proto.lock:1]()

## Development Workflows

### Code Quality Pipeline

Chakra enforces code quality through automated CI/CD pipelines that run on every pull request. The system uses different toolchains for Python and C++ components.

```mermaid
graph LR
    subgraph "Pull Request Triggers"
        A["pull_request event"]
    end
    
    subgraph "Python Quality Checks"
        B["python-lint job"]
        C["ruff format"]
        D["ruff check"]  
        E["pyright"]
        F["vulture"]
    end
    
    subgraph "C++ Quality Checks"
        G["cpp-lint job"]
        H["clang-format-lint-action"]
        I["DoozyX/clang-format-lint-action@v0.18.1"]
    end
    
    subgraph "Legal Compliance"
        J["cla-check job"]
        K["mlcommons/cla-bot@master"]
    end
    
    A --> B
    A --> G  
    A --> J
    B --> C
    C --> D
    D --> E
    E --> F
    G --> H
    H --> I
    J --> K
```

The workflows use Ubuntu-latest runners and specific tool versions to ensure consistent results across all contributors.

**Sources:** [.github/workflows/python_lint.yml:6-32](), [.github/workflows/cpp_lint.yml:6-19](), [.github/workflows/cla.yml:9-26]()

### Python Development Environment

The Python development environment is standardized on Python 3.10.14 with specific linting and type checking tools:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `ruff` | Code formatting and linting | Applied to entire codebase |
| `pyright` | Static type checking | Validates type annotations |
| `vulture` | Dead code detection | Scans `src/` and `tests/` directories |

The development dependencies are managed through `requirements-dev.txt` and installed automatically in CI environments.

**Sources:** [.github/workflows/python_lint.yml:18-32]()

### C++ Development Environment

C++ code follows clang-format standards with version 16 formatting rules:

- **Extensions:** `.cc`, `.cpp`, `.h`, `.hh` files are automatically formatted
- **Style:** Uses project-specific `.clang-format` configuration file
- **Enforcement:** Automated through `DoozyX/clang-format-lint-action@v0.18.1`

The C++ components primarily consist of the ETFeeder library and associated test suites for simulator integration.

**Sources:** [.github/workflows/cpp_lint.yml:14-19]()

## Contributor Legal Framework

All contributions require compliance with the MLCommons Contributor License Agreement (CLA). The automated CLA bot:

- Monitors all pull requests for signature compliance
- Stores signatures in the `mlcommons/systems` repository
- Supports recheck commands via issue comments
- Maintains signature records in `cla-bot/v1/cla.json`

Contributors must sign the CLA before their pull requests can be merged.

**Sources:** [.github/workflows/cla.yml:12-26]()

## Build System Integration

The project uses multiple build systems depending on the component:

- **Python components:** Managed through `pyproject.toml` with modern Python packaging standards
- **C++ components:** Built using CMake with `CMakeLists.txt` configuration
- **Protocol Buffers:** Compiled as part of both Python and C++ build processes

The build process generates the unified protobuf format that serves as the interface between Python trace processing and C++ simulation components.

**Sources:** [proto.lock:1]()

## Getting Started with Development

1. **Environment Setup:** Install Python 3.10.14 and development dependencies from `requirements-dev.txt`
2. **Code Style:** Configure your editor to use the project's `.clang-format` and `ruff` settings
3. **Pre-commit:** Run local linting with `ruff format .` and `ruff check .` before committing
4. **Testing:** Execute both Python and C++ test suites as documented in [Testing Framework](#6.2)
5. **CLA:** Sign the MLCommons CLA when submitting your first pull request

For detailed instructions on each of these steps, see the corresponding subsections of this Developer Guide.

---

