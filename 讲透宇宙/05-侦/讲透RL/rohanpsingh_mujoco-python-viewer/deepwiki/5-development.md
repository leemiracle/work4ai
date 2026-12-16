<!-- source: DeepWiki mcp.deepwiki.com · repo rohanpsingh/mujoco-python-viewer · page 5 Development · fetched 2026-12-07 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [setup.py](setup.py)

</details>



This document provides an overview of the development infrastructure for the mujoco-python-viewer project, covering the build system, dependency management, and development workflows. It serves as an entry point for contributors and maintainers working on the project itself.

For detailed setup instructions, see [Project Setup](#5.1). For information about automated workflows, see [CI/CD Pipeline](#5.2). For contribution guidelines and best practices, see [Contributing Guidelines](#5.3).

## Development Overview

The mujoco-python-viewer project is structured as a Python package with a standard setuptools-based build system. The development infrastructure focuses on maintaining code quality through automated formatting and providing a streamlined package distribution pipeline.

The project follows Python packaging best practices with clear dependency specification, version management, and build artifact handling. Development workflows are designed to minimize manual overhead while ensuring consistent code formatting and reliable releases.

## Package Architecture and Dependencies

The package is built using setuptools with a straightforward dependency tree that minimizes external requirements while providing full MuJoCo visualization capabilities.

### Package Dependency Structure

```mermaid
graph TB
    subgraph "Core Package"
        A[setup.py] --> B["mujoco-python-viewer"]
        B --> C["find_packages()"]
    end
    
    subgraph "Runtime Dependencies"
        D["mujoco >= 2.1.5"] --> E["Physics Engine"]
        F["glfw >= 2.5.0"] --> G["Window Management"]
        H["imageio"] --> I["Image I/O"]
        J["pyyaml"] --> K["Configuration"]
    end
    
    subgraph "Python Requirements"
        L["python >= 3.6"] --> M["Python 3.6+"]
        M --> N["Python 3.7+"]
        M --> O["Python 3 Only"]
    end
    
    B --> D
    B --> F
    B --> H
    B --> J
    B --> L
    
    subgraph "Package Metadata"
        P["VERSION = '0.1.4'"]
        Q["author = 'Rohan P. Singh'"]
        R["url = 'github.com/rohanpsingh/mujoco-python-viewer'"]
    end
    
    A --> P
    A --> Q
    A --> R
```

Sources: [setup.py:1-33]()

### Build System Configuration

The build system configuration in `setup.py` defines the package structure and metadata required for distribution:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| Package Discovery | `find_packages()` | Automatically discovers package modules |
| Version Management | `VERSION = '0.1.4'` | Centralized version definition |
| Dependency Specification | `INSTALL_REQUIRES` tuple | Runtime dependency declarations |
| Python Compatibility | `python_requires='>=3.6'` | Minimum Python version enforcement |
| Package Metadata | Classifiers | PyPI categorization and compatibility |

The package uses a minimal configuration approach, with `zip_safe=False` to ensure proper installation and `packages=find_packages()` for automatic module discovery.

Sources: [setup.py:5-32]()

## Development Artifact Management

The project uses standard Python development practices for managing build artifacts and development files through version control exclusions.

### Build Artifact Exclusion Strategy

```mermaid
graph LR
    subgraph "Version Control"
        A[".gitignore"] --> B["Exclusion Rules"]
    end
    
    subgraph "Build Artifacts"
        C["build/"] --> D["setuptools build output"]
        E["dist/"] --> F["Distribution packages"]
        G["*.egg-info"] --> H["Package metadata"]
    end
    
    subgraph "Runtime Artifacts"
        I["__pycache__"] --> J["Compiled Python bytecode"]
        K["MUJOCO_LOG.TXT"] --> L["MuJoCo runtime logs"]
        M["*~"] --> N["Temporary editor files"]
    end
    
    B --> C
    B --> E
    B --> G
    B --> I
    B --> K
    B --> M
```

Sources: [.gitignore:1-7]()

The `.gitignore` configuration ensures that development and build artifacts are excluded from version control:

- **Build Artifacts**: `build/`, `dist/`, `*.egg-info` directories created during package building
- **Runtime Cache**: `mujoco_viewer/__pycache__` Python bytecode cache specific to the package
- **Application Logs**: `mujoco_viewer/MUJOCO_LOG.TXT` MuJoCo runtime log files
- **Editor Files**: `*~` temporary files created by text editors

This exclusion strategy keeps the repository clean while allowing local development artifacts to exist without interference.

Sources: [.gitignore:2-6]()

## Development Infrastructure Components

The development infrastructure consists of several key components that work together to support the development lifecycle:

### Development Environment Setup

The project requires a Python 3.6+ environment with the ability to install OpenGL-dependent packages. The dependency on `mujoco >= 2.1.5` requires proper MuJoCo installation, while `glfw >= 2.5.0` needs system-level OpenGL support.

### Package Distribution Pipeline

The `setup.py` configuration supports standard Python packaging workflows:

- **Local Development**: `pip install -e .` for editable installs
- **Package Building**: `python setup.py sdist bdist_wheel` for distribution packages  
- **PyPI Distribution**: Compatible with standard upload tools like `twine`

### Code Quality Management

The project structure supports automated code quality tools through the standardized package layout discovered by `find_packages()`. This enables consistent application of formatting, linting, and testing tools across the codebase.

Sources: [setup.py:14-32]()

## Related Development Topics

This overview provides the foundation for understanding the mujoco-python-viewer development infrastructure. For specific development tasks:

- **[Project Setup](#5.1)**: Detailed instructions for setting up a development environment
- **[CI/CD Pipeline](#5.2)**: Documentation of automated workflows for testing and deployment  
- **[Contributing Guidelines](#5.3)**: Best practices and requirements for contributing to the project

The development infrastructure is designed to be straightforward and follow Python community standards, making it accessible for contributors while maintaining code quality and reliable distribution capabilities.

---

