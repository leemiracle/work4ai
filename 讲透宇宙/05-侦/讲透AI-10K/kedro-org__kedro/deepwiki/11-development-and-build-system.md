<!-- source: DeepWiki mcp.deepwiki.com · repo kedro-org/kedro · page 11 Development and Build System · fetched 2026-11-19 -->

# Development and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [docs/api/io/kedro.io.CatalogConfigResolver.md](docs/api/io/kedro.io.CatalogConfigResolver.md)
- [docs/api/io/kedro.io.CatalogProtocol.md](docs/api/io/kedro.io.CatalogProtocol.md)
- [docs/api/io/kedro.io.SharedMemoryCatalogProtocol.md](docs/api/io/kedro.io.SharedMemoryCatalogProtocol.md)
- [docs/api/io/kedro.io.md](docs/api/io/kedro.io.md)
- [docs/build/run_a_pipeline.md](docs/build/run_a_pipeline.md)
- [docs/catalog-data/advanced_data_catalog_usage.md](docs/catalog-data/advanced_data_catalog_usage.md)
- [docs/catalog-data/data_catalog.md](docs/catalog-data/data_catalog.md)
- [docs/catalog-data/data_catalog_yaml_examples.md](docs/catalog-data/data_catalog_yaml_examples.md)
- [docs/tutorials/test_a_project.md](docs/tutorials/test_a_project.md)
- [features/environment.py](features/environment.py)
- [features/steps/sh_run.py](features/steps/sh_run.py)
- [features/windows_reqs.txt](features/windows_reqs.txt)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)

</details>



This document covers Kedro's development environment, build system, testing framework, and documentation generation infrastructure. It explains the tools and configurations that enable code quality, automated testing, and project packaging.

For information about project configuration and runtime settings, see [Configuration System](#6). For details about CLI commands available to end users, see [Command Line Interface](#7).

## Overview

Kedro's development and build system is centered around modern Python tooling with `pyproject.toml` as the primary configuration file. The system supports multiple development workflows including local development, automated testing, documentation generation, and package distribution.

## Build System Architecture

```mermaid
graph TB
    subgraph "Project Configuration"
        A["pyproject.toml"]
        B["requirements.txt"]
        C["Makefile"]
    end
    
    subgraph "Package Management"
        D["setuptools"]
        E["build"]
        F["pip/uv"]
    end
    
    subgraph "Code Quality"
        G["ruff"]
        H["mypy"]
        I["pre-commit"]
    end
    
    subgraph "Testing"
        J["pytest"]
        K["behave"]
        L["coverage"]
    end
    
    subgraph "Documentation"
        M["mkdocs"]
        N["mkdocstrings"]
        O["material theme"]
    end
    
    A --> D
    A --> G
    A --> H
    A --> J
    A --> M
    C --> F
    C --> G
    C --> J
    C --> M
    I --> G
    I --> H
```

**Build System Configuration**

The build system is defined in [pyproject.toml:2-5]() using PEP 518 standards:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `setuptools` | Package building backend | [pyproject.toml:4]() |
| `build` | Build frontend tool | [pyproject.toml:16]() |
| Dynamic versioning | Version from `kedro.__version__` | [pyproject.toml:125]() |

**Project Metadata**

Core project information is centralized in [pyproject.toml:7-53]():
- Dependencies are specified with version constraints
- Python version requirement: `>=3.9` [pyproject.toml:13]()
- Supported Python versions: 3.9-3.13 [pyproject.toml:47-51]()

Sources: [pyproject.toml:1-126](), [Makefile:51-52]()

## Development Workflow Tools

```mermaid
graph LR
    subgraph "Developer Actions"
        A["git commit"]
        B["make install"]
        C["make test"]
        D["make lint"]
        E["make serve-docs"]
    end
    
    subgraph "Automation Layer"
        F["pre-commit hooks"]
        G["pytest execution"]
        H["ruff formatting"]
        I["mkdocs serve"]
    end
    
    subgraph "Tools"
        J["ruff"]
        K["mypy"]
        L["pytest"]
        M["mkdocs"]
        N["behave"]
    end
    
    A --> F
    B --> G
    C --> L
    C --> N
    D --> H
    D --> K
    E --> I
    F --> J
    F --> K
    G --> L
    H --> J
    I --> M
```

**Makefile Commands**

The [Makefile:1-81]() provides standardized development commands:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `make install` | Install package in development mode | `uv pip install --system -e .` |
| `make test` | Run unit tests with parallelization | `pytest --numprocesses 4 --dist loadfile` |
| `make lint` | Run code quality checks | `pre-commit run -a --hook-stage manual` |
| `make e2e-tests` | Execute end-to-end tests | `behave --tags=-skip` |
| `make serve-docs` | Start documentation server | `mkdocs serve --open` |

**Pre-commit Integration**

Code quality is enforced through pre-commit hooks defined in [.pre-commit-config.yaml:1-50]():

- **Ruff**: Linting and formatting [.pre-commit-config.yaml:7-17]()
- **Standard hooks**: Trailing whitespace, YAML validation [.pre-commit-config.yaml:19-34]()
- **Import linting**: Dependency validation [.pre-commit-config.yaml:36-42]()
- **Secret detection**: Prevents credential commits [.pre-commit-config.yaml:44-49]()

Sources: [Makefile:1-81](), [.pre-commit-config.yaml:1-50]()

## Testing Framework

```mermaid
graph TB
    subgraph "Test Types"
        A["Unit Tests"]
        B["Integration Tests"]
        C["E2E Tests"]
    end
    
    subgraph "Test Runners"
        D["pytest"]
        E["behave"]
        F["coverage"]
    end
    
    subgraph "Test Environment"
        G["features/environment.py"]
        H["test fixtures"]
        I["virtual environments"]
    end
    
    subgraph "CI/CD"
        J["GitHub Actions"]
        K["test matrix"]
        L["coverage reporting"]
    end
    
    A --> D
    B --> D
    C --> E
    D --> F
    E --> G
    G --> I
    D --> J
    E --> J
    F --> L
```

**Pytest Configuration**

Testing is configured in [pyproject.toml:151-167]() with comprehensive settings:

- **Coverage**: 100% requirement [pyproject.toml:132]()
- **Parallel execution**: `--numprocesses 4` for performance
- **Test discovery**: `testpaths = ["tests"]` [pyproject.toml:165-167]()
- **Coverage exclusions**: Templates and specific modules [pyproject.toml:134-143]()

**Behave E2E Testing**

End-to-end testing uses Behave with custom environment setup in [features/environment.py:28-135]():

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `before_all()` | Setup test environment | Install kedro and dependencies |
| `_setup_minimal_env()` | Create isolated environment | Virtual environment with clean PATH |
| `_create_new_venv()` | Fresh Python environment | Using `venv.main()` |

**Test Utilities**

Shell command execution for tests is handled by [features/steps/sh_run.py:10-106]():
- `run()`: Execute commands with output capture
- `ChildTerminatingPopen`: Process management with cleanup
- Cross-platform compatibility for Windows/Unix

Sources: [pyproject.toml:151-167](), [features/environment.py:28-135](), [features/steps/sh_run.py:10-106]()

## Documentation System

```mermaid
graph TB
    subgraph "Documentation Sources"
        A["docs/ markdown files"]
        B["API docstrings"]
        C["mkdocs.yml config"]
    end
    
    subgraph "MkDocs Plugins"
        D["mkdocstrings"]
        E["mermaid2"]
        F["autorefs"]
        G["material theme"]
    end
    
    subgraph "Generated Content"
        H["API documentation"]
        I["User guides"]
        J["LLM context file"]
    end
    
    subgraph "Deployment"
        K["GitHub Pages"]
        L["Read the Docs"]
        M["site/ directory"]
    end
    
    A --> D
    B --> D
    C --> G
    D --> H
    E --> I
    F --> H
    G --> M
    H --> K
    I --> L
    J --> L
```

**MkDocs Configuration**

Documentation is built using MkDocs with Material theme, configured in [mkdocs.yml:1-466]():

- **Theme**: Material design with custom styling [mkdocs.yml:6-49]()
- **Plugins**: API documentation generation [mkdocs.yml:51-94]()
- **Navigation**: Hierarchical structure [mkdocs.yml:293-466]()

**Key Documentation Features**

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| API docs | `mkdocstrings-python` | Auto-generate from docstrings |
| Mermaid diagrams | `mkdocs-mermaid2-plugin` | Technical diagrams |
| LLM context | `mkdocs-llmstxt` | AI assistant integration |
| Cross-references | `mkdocs-autorefs` | Link validation |

**Build Commands**

Documentation workflow through [Makefile:28-44]():
- `make serve-docs`: Development server with live reload
- `make build-docs`: Static site generation
- `make linkcheck`: Validate internal and external links

Sources: [mkdocs.yml:1-466](), [Makefile:28-44]()

## Code Quality Tools

```mermaid
graph LR
    subgraph "Linting Tools"
        A["ruff"]
        B["mypy"]
        C["import-linter"]
    end
    
    subgraph "Configuration"
        D["pyproject.toml [tool.ruff]"]
        E["pyproject.toml [tool.mypy]"]
        F["pyproject.toml [tool.importlinter]"]
    end
    
    subgraph "Checks"
        G["code formatting"]
        H["type checking"]
        I["import dependencies"]
        J["security scanning"]
    end
    
    A --> D
    B --> E
    C --> F
    D --> G
    E --> H
    F --> I
    A --> J
```

**Ruff Configuration**

Ruff handles both linting and formatting, configured in [pyproject.toml:231-254]():

- **Selected rules**: Pyflakes, pycodestyle, isort, pyupgrade, Pylint [pyproject.toml:234-245]()
- **Line length**: 88 characters [pyproject.toml:232]()
- **Import sorting**: First-party package recognition [pyproject.toml:248-249]()

**Type Checking**

MyPy configuration in [pyproject.toml:255-258]():
- Ignore missing imports for external packages
- Exclude template directories and test files
- Strict type checking enabled via Makefile

**Import Dependency Validation**

Architectural constraints enforced through [pyproject.toml:169-230]():

| Contract | Purpose | Layers |
|----------|---------|--------|
| Layer separation | Enforce architectural boundaries | CLI → Context → Library |
| Module independence | Prevent circular dependencies | Pipeline ↔ IO |
| Config isolation | Restrict config module imports | Config ⊥ Runner/IO/Pipeline |

Sources: [pyproject.toml:231-258](), [pyproject.toml:169-230]()

## Package Distribution

The build system supports multiple distribution formats:

**Package Building**

Standard package building via [Makefile:51-52]():
```bash
python -m pip install build && python -m build
```

**Databricks Integration**

Special build process for Databricks deployment [Makefile:66-68]():
- Custom build script: `tools/databricks_build.py`
- Platform-specific packaging requirements

**Dependency Groups**

Optional dependencies defined in [pyproject.toml:55-103]():

| Group | Purpose | Key Dependencies |
|-------|---------|------------------|
| `test` | Development testing | pytest, behave, mypy |
| `docs` | Documentation building | mkdocs, mkdocs-material |
| `jupyter` | Notebook integration | ipylab, notebook |
| `all` | Complete installation | All optional groups |

Sources: [pyproject.toml:55-103](), [Makefile:51-68]()

---

