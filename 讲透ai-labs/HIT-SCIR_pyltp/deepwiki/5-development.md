<!-- source: DeepWiki mcp.deepwiki.com · repo HIT-SCIR/pyltp · page 5 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE.md](.github/ISSUE_TEMPLATE.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [CHANGES.rst](CHANGES.rst)

</details>



This page provides an overview of the development environment, build processes, and contribution workflow for the pyltp project. It covers the essential information developers need to understand the project structure, build system, and CI/CD pipeline.

For detailed step-by-step instructions on building from source, see [Building from Source](#5.1). For contribution guidelines and coding standards, see [Contributing Guidelines](#5.2). For information about the automated release process, see [Release Process & CI/CD](#5.3).

## Development Environment Overview

The pyltp project uses a multi-layered development environment that combines Python packaging with C++ compilation through a sophisticated build system.

### Development Architecture

```mermaid
graph TB
    subgraph "Developer Environment"
        A["Local Repository"]
        B["Git Submodules"]
        C["CMake Build"]
        D["Python setuptools"]
    end
    
    subgraph "Source Control"
        E[".git/"]
        F["ltp submodule"]
        G["pybind11 submodule"]
        H[".gitignore"]
    end
    
    subgraph "Build Artifacts"
        I["build/ directory"]
        J["dist/ directory"]
        K["pyltp.egg-info/"]
        L["wheelhouse/"]
    end
    
    subgraph "Development Tools"
        M[".github/workflows/ci.yml"]
        N[".github/ISSUE_TEMPLATE.md"]
        O[".github/PULL_REQUEST_TEMPLATE.md"]
        P["CHANGES.rst"]
    end
    
    A --> E
    A --> F
    A --> G
    A --> H
    
    C --> I
    D --> J
    D --> K
    
    M --> L
    
    F --> C
    G --> C
    C --> D
    
    style A fill:#e1f5fe
    style I fill:#fff3e0
    style M fill:#f3e5f5
```

The development environment manages several key components:
- **Git submodules** for the core `ltp` C++ library and `pybind11` bindings framework
- **Hybrid build system** combining CMake for C++ compilation and setuptools for Python packaging
- **Artifact management** with separate directories for build outputs and distribution packages
- **GitHub integration** with templates and workflows for collaboration

Sources: [.gitignore:1-34](), [.github/workflows/ci.yml:1-136](), [.github/ISSUE_TEMPLATE.md:1-55](), [.github/PULL_REQUEST_TEMPLATE.md:1-29]()

## CI/CD Pipeline Architecture

The project uses GitHub Actions to orchestrate a comprehensive build and distribution pipeline that produces packages for multiple platforms and architectures.

### Build Pipeline Flow

```mermaid
flowchart TD
    subgraph "Trigger Events"
        A["workflow_dispatch"]
        B["pull_request"]
        C["push to master"]
        D["release published"]
    end
    
    subgraph "Build Jobs"
        E["build_sdist"]
        F["build_wheels_x64"]
        G["build_wheels_x86"]
        H["build_wheels_musl"]
    end
    
    subgraph "Platform Matrix"
        I["ubuntu-latest"]
        J["windows-latest"]
        K["macos-latest"]
    end
    
    subgraph "Build Tools"
        L["pipx run build --sdist"]
        M["pypa/cibuildwheel@v2.8.0"]
        N["pipx run twine check"]
    end
    
    subgraph "Artifacts"
        O["dist/*.tar.gz"]
        P["wheelhouse/*.whl"]
        Q["artifact uploads"]
    end
    
    subgraph "Distribution"
        R["upload_all job"]
        S["pypa/gh-action-pypi-publish@v1.5.0"]
        T["PyPI release"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> L
    F --> M
    G --> M
    H --> M
    
    F --> I
    F --> J
    F --> K
    G --> I
    H --> I
    
    L --> O
    M --> P
    N --> O
    
    O --> Q
    P --> Q
    
    Q --> R
    D --> R
    R --> S
    S --> T
    
    style E fill:#e1f5fe
    style R fill:#e8f5e8
    style T fill:#ffcdd2
```

The CI/CD pipeline executes multiple build jobs in parallel:
- **`build_sdist`** creates source distributions using `pipx run build --sdist`
- **`build_wheels_x64`** builds 64-bit wheels across `ubuntu-latest`, `windows-latest`, and `macos-latest`
- **`build_wheels_x86`** builds 32-bit wheels (currently Linux only)
- **`build_wheels_musl`** builds musl-based Linux wheels for `*-musllinux_x86_64` and `*-musllinux_i686`
- **`upload_all`** coordinates final publication to PyPI using `pypa/gh-action-pypi-publish@v1.5.0`

Sources: [.github/workflows/ci.yml:13-136]()

## Development Workflow

The project follows established GitHub-based collaboration patterns with specific templates and processes for issue tracking and pull requests.

### Contribution Process Flow

```mermaid
flowchart LR
    subgraph "Issue Management"
        A["GitHub Issues"]
        B[".github/ISSUE_TEMPLATE.md"]
        C["问题类型 identification"]
        D["Bug reports / Feature requests"]
    end
    
    subgraph "Code Contribution"
        E["Fork Repository"]
        F["Feature Branch"]
        G["submodules: true checkout"]
        H["Local Development"]
    end
    
    subgraph "Pull Request Process"
        I[".github/PULL_REQUEST_TEMPLATE.md"]
        J["Description Changes"]
        K["Motivation and Context"]
        L["Testing verification"]
        M["Types of changes checklist"]
    end
    
    subgraph "Integration"
        N["CI/CD validation"]
        O["Code review"]
        P["Merge to master"]
        Q["Release pipeline"]
    end
    
    A --> B
    B --> C
    C --> D
    
    D --> E
    E --> F
    F --> G
    G --> H
    
    H --> I
    I --> J
    I --> K
    I --> L
    I --> M
    
    M --> N
    N --> O
    O --> P
    P --> Q
    
    style B fill:#fff3e0
    style I fill:#f3e5f5
    style N fill:#e8f5e8
```

The development workflow incorporates both Chinese and English templates to accommodate the international developer community. Key process elements include:

- **Issue templates** with structured sections for `问题类型` (problem type), `出错场景` (error scenario), and environment details
- **Pull request templates** requiring description of changes, motivation, testing methodology, and change type classification
- **Submodule management** with `submodules: true` checkout requirements due to dependencies on `ltp` and `pybind11`

Sources: [.github/ISSUE_TEMPLATE.md:1-55](), [.github/PULL_REQUEST_TEMPLATE.md:1-29](), [.github/workflows/ci.yml:20-21]()

## Build System Integration

The project uses a hybrid approach combining multiple build systems and package managers to handle the complexity of Python-C++ integration.

| Component | Tool | Purpose | Configuration |
|-----------|------|---------|---------------|
| C++ Compilation | CMake | Build native libraries | `CMakeLists.txt` |
| Python Packaging | setuptools | Create Python packages | `setup.py` |
| Wheel Building | cibuildwheel | Multi-platform wheels | `CIBW_*` environment variables |
| Distribution | PyPI | Package distribution | `pypa/gh-action-pypi-publish` |
| Dependency Management | Git submodules | External dependencies | `ltp`, `pybind11` submodules |

The build system handles several architecture combinations:
- **x64 platforms**: `CIBW_ARCHS_MACOS: auto`, `CIBW_ARCHS_WINDOWS: auto64`, `CIBW_ARCHS_LINUX: auto64`
- **x86 platforms**: `CIBW_ARCHS_LINUX: auto32` (Linux only)
- **musl targets**: `*-musllinux_x86_64`, `*-musllinux_i686`

Sources: [.github/workflows/ci.yml:51-56](), [.github/workflows/ci.yml:80-84](), [.github/workflows/ci.yml:106-109]()

## Project History and Maintenance

The project has undergone significant architectural evolution to address build complexity and maintainability challenges:

```mermaid
timeline
    title "pyltp Development History"
    
    2017-12-05 : "LTP 3.4.0 Compatibility"
               : "升级更新兼容 LTP 3.4.0"
    
    2020-07-30 : "Pybind11 Migration"
               : "使用 Pybind11 生成 Python 绑定"
               : "减少维护困难"
    
    2022-07-23 : "Build System Fix"
               : "修复编译失败的问题"
```

The transition to `pybind11` in 2020 represents a significant architectural decision to reduce maintenance complexity, while the 2022 build system improvements addressed compilation issues that arose from the complex multi-platform build requirements.

Sources: [CHANGES.rst:1-3]()

## Development Environment Requirements

Developers working on pyltp need to understand several key requirements:

- **Submodule initialization** is critical due to dependencies on external repositories
- **Multi-platform testing** via GitHub Actions ensures compatibility across operating systems
- **Hybrid build knowledge** covering both CMake and Python packaging ecosystems
- **Model file separation** means development testing requires separate model downloads

The `.gitignore` configuration excludes several important development artifacts including `build/`, `dist/`, `ltp_data/`, and `pyltp.egg-info/`, indicating the separation between source code and generated build artifacts.

Sources: [.gitignore:11-32]()

---

