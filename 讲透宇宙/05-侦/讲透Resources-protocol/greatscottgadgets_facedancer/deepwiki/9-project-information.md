<!-- source: DeepWiki mcp.deepwiki.com · repo greatscottgadgets/facedancer · page 9 Project Information · fetched 2026-11-16 -->

# Project Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [Release.make](Release.make)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/conf.py](docs/source/conf.py)

</details>



This document covers the Facedancer project's documentation system, release management processes, and project structure. It provides information for contributors and maintainers about how the project is organized, documented, and released.

For information about installation and setup, see [Installation and Quick Start](#1.1). For development guidance on creating custom devices, see [Development Guide](#6).

## Documentation System

Facedancer uses Sphinx to generate comprehensive documentation with automatic API reference generation. The documentation system is configured to build both narrative documentation and auto-generated API documentation from the source code.

### Documentation Architecture

```mermaid
graph TD
    subgraph "Documentation Sources"
        A["Source RST Files"]
        B["Python Docstrings"]
        C["Example Code"]
    end
    
    subgraph "Sphinx Build System"
        D["conf.py Configuration"]
        E["sphinx.ext.autodoc"]
        F["sphinxcontrib.apidoc"]
        G["sphinx.ext.napoleon"]
        H["sphinx.ext.viewcode"]
    end
    
    subgraph "Build Process"
        I["Auto-discovery"]
        J["API Generation"]
        K["Theme Application"]
        L["Cross-reference Resolution"]
    end
    
    subgraph "Output"
        M["HTML Documentation"]
        N["API Reference"]
        O["Source Code Links"]
    end
    
    A --> D
    B --> E
    C --> F
    
    D --> I
    E --> J
    F --> J
    G --> J
    H --> O
    
    I --> K
    J --> N
    K --> M
    L --> M
    
    N --> M
    O --> M
```

The documentation system automatically discovers Python modules and generates comprehensive API documentation. The `apidoc_module_dir` configuration points to the main facedancer package, while `apidoc_excluded_paths` prevents test files from being included in the generated documentation.

Sources: [docs/source/conf.py:31-44]()

### Sphinx Configuration

The documentation system is configured with several key extensions and settings:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `project` | "Facedancer" | Project name |
| `theme` | "sphinx_rtd_theme" | Read the Docs theme |
| `apidoc_module_dir` | "../../facedancer" | Source code location |
| `apidoc_separate_modules` | `True` | Generate separate module pages |
| `napoleon_google_docstring` | `True` | Google-style docstring support |

The configuration includes external link templates for easy referencing:
- `repo`: Links to GitHub repository files
- `example`: Links to example code files

Sources: [docs/source/conf.py:11-49]()

### Documentation Dependencies

The documentation build requires specific package versions to ensure consistent output:

```
setuptools
sphinx==7.2.6
sphinx_rtd_theme==2.0.0
sphinxcontrib-apidoc
readthedocs-sphinx-search==0.3.2
jinja2==3.1.5
facedancer @ git+https://github.com/greatscottgadgets/facedancer
```

The system requires the facedancer package itself to be installed for API documentation generation, which is handled by referencing the GitHub repository directly.

Sources: [docs/requirements.txt:1-10]()

## Release Management

Facedancer uses a systematic release process managed through a Makefile that handles version tagging, package building, and archive creation.

### Release Process Workflow

```mermaid
graph TD
    subgraph "Release Preparation"
        A["make prepare_release VERSION=x.y.z"]
        B["mkdir -p release-files/"]
        C["git tag -a vVERSION"]
        D["echo VERSION > VERSION"]
    end
    
    subgraph "Package Building"
        E["python setup.py sdist bdist_wheel"]
        F["mkdir -p host-packages"]
        G["Build Distribution Archives"]
    end
    
    subgraph "Archive Creation"
        H["git-archive-all"]
        I["Create .tar.xz Archive"]
        J["Create .zip Archive"]
        K["Include Host Packages"]
    end
    
    subgraph "Distribution"
        L["Push Git Tag"]
        M["Upload to PyPI"]
        N["Release Files Ready"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    E --> F
    F --> G
    G --> H
    
    H --> I
    H --> J
    H --> K
    
    I --> N
    J --> N
    K --> N
    
    N --> L
    N --> M
```

The release process is initiated with the `VERSION` parameter and handles all aspects of creating a distributable release.

Sources: [Release.make:14-54]()

### Release Commands and Targets

The release system provides the following key functionality:

| Target | Command | Purpose |
|--------|---------|---------|
| `prepare_release` | `make prepare_release VERSION=x.y.z` | Complete release preparation |
| Tag Creation | `git tag -a v$(VERSION)` | Version control tagging |
| Package Build | `python setup.py sdist bdist_wheel` | Python package creation |
| Archive Creation | `git-archive-all` | Source distribution archives |

The `ARCHIVE_FLAGS` variable controls archive generation with `--extra` flags for including build artifacts and `--prefix` for proper directory structure in the archive.

Sources: [Release.make:16-46]()

## Project Structure and Licensing

Facedancer is licensed under the BSD 3-Clause License with multiple copyright holders representing the project's evolution and contributor base.

### Copyright and Licensing

The project uses a permissive BSD 3-Clause license with the following copyright holders:

- Katherine J. Temkin <k@ktemkin.com> (2019)
- Dominic Spill <dominicgs@gmail.com> (2018)  
- Travis Goodspeed <travis@radiantmachines.com> (2018)

The license permits redistribution and use in both source and binary forms with minimal restrictions, requiring only attribution and disclaimer preservation.

Sources: [LICENSE:1-28]()

### Repository Configuration

The project uses comprehensive `.gitignore` patterns to exclude build artifacts and development files:

| Pattern Category | Examples | Purpose |
|------------------|----------|---------|
| Python artifacts | `__pycache__/`, `*.pyc`, `*.egg-info/` | Compiled Python files |
| Build outputs | `build/`, `dist/`, `release-files/` | Distribution artifacts |
| Documentation | `docs/build/` | Generated documentation |
| Development tools | `.idea/`, `.venv/`, `tags` | IDE and environment files |

The configuration ensures that only source code and essential project files are tracked in version control.

Sources: [.gitignore:1-101]()

## Development Workflow

The project structure supports both development and distribution workflows through careful separation of source code, build artifacts, and documentation.

### Build Artifact Management

```mermaid
graph LR
    subgraph "Source Control"
        A["facedancer/ Source"]
        B["docs/ Documentation"]
        C["examples/ Sample Code"]
    end
    
    subgraph "Generated Content"
        D["build/ Directory"]
        E["dist/ Directory"]
        F["release-files/ Directory"]
        G["host-packages/ Directory"]
    end
    
    subgraph "Version Control Exclusion"
        H[".gitignore Rules"]
        I["Temporary Files"]
        J["Build Outputs"]
        K["IDE Configuration"]
    end
    
    A --> D
    B --> E
    C --> D
    
    D --> F
    E --> F
    
    H --> I
    H --> J
    H --> K
    
    F -.-> G
    G -.-> PyPI["PyPI Distribution"]
```

The workflow ensures clean separation between tracked source code and generated artifacts, with the release system automatically managing the creation and packaging of distribution files.

Sources: [.gitignore:64-100](), [Release.make:29-46]()