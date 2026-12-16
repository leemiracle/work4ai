<!-- source: DeepWiki mcp.deepwiki.com · repo hudson-and-thames/mlfinlab · page 4 Development Environment · fetched 2026-11-12 -->

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/requirements.txt](docs/source/requirements.txt)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the development environment, tools, and practices used in the MLFinLab project. It covers development dependencies, workflow, quality assurance, and version management. For information about testing specifics, see [Testing and Code Quality](#4.1), and for documentation systems, see [Documentation System](#4.2).

## Development Dependencies

MLFinLab distinguishes between production dependencies (required to use the library) and development dependencies (required to contribute to the project). The development environment includes tools for code quality, testing, documentation, and version management.

```mermaid
flowchart TD
    subgraph "Development Environment"
        direction TB
        subgraph "Code Quality"
            PYLINT["pylint"]
        end
        
        subgraph "Testing"
            COV["coverage"]
            CODECOV["codecov"]
        end
        
        subgraph "Documentation"
            SPH["sphinx"]
            THEME1["hudsonthames-sphinx-theme"]
            THEME2["sphinx-rtd-theme"]
            REL["releases"]
        end
        
        subgraph "Version Management"
            BUMP1["bump2version"]
            BUMP2["bumpversion"]
        end
    end
    
    PYLINT --> COV
    COV --> CODECOV
    COV --> SPH
    SPH --> THEME1
    SPH --> THEME2
    SPH --> REL
    THEME1 --> BUMP1
    THEME2 --> BUMP1
    REL --> BUMP2
    BUMP1 --> BUMP2
```

Sources: [docs/source/requirements.txt:22-31](), [requirements.txt:23-30]()

### Code Quality Tools

MLFinLab uses `pylint` for enforcing code quality and style standards. The development environment configuration includes:

| Tool | Version | Purpose |
|------|---------|---------|
| pylint | 2.6.0 | Code quality and style enforcement |

Sources: [docs/source/requirements.txt:27](), [requirements.txt:26]()

### Testing Tools

Testing infrastructure is built around coverage measurement and reporting:

| Tool | Version | Purpose |
|------|---------|---------|
| coverage | 5.4 | Measures code coverage during test execution |
| codecov | 2.1.11 | Reports code coverage statistics |

Sources: [docs/source/requirements.txt:25-26](), [requirements.txt:24-25]()

### Documentation Tools

Documentation is generated using Sphinx with custom themes:

| Tool | Version | Purpose |
|------|---------|---------|
| sphinx | 3.4.3 | Documentation generation |
| hudsonthames-sphinx-theme | 0.1.5 | Custom theme for documentation |
| sphinx-rtd-theme | 0.5.2 | Read the Docs theme alternative |
| releases | 1.6.3 | Manages release notes in documentation |

Sources: [docs/source/requirements.txt:28-31](), [requirements.txt:27-30]()

### Version Management

Version management is handled using bump2version/bumpversion:

| Tool | Version | Purpose |
|------|---------|---------|
| bump2version | 1.0.1 | Automates version increments |
| bumpversion | 0.6.0 | Legacy version of bump2version |

Sources: [docs/source/requirements.txt:23-24]()

## Development Workflow

The MLFinLab development process follows a structured workflow to ensure code quality, comprehensive testing, and proper documentation.

```mermaid
flowchart LR
    DEV["Developer"] --> CODE["Code Changes"]
    CODE --> LINT["Run pylint"]
    LINT --> TEST["Run Tests"]
    TEST --> COV["Check Coverage"]
    COV --> DOC["Update Documentation"]
    DOC --> VER["Bump Version"]
    VER --> PR["Pull Request"]
    PR --> REVIEW["Code Review"]
    REVIEW --> MERGE["Merge to Main"]
    MERGE --> RELEASE["Create Release"]
```

Sources: [docs/source/requirements.txt:22-31](), [requirements.txt:23-30]()

### Code Development and Quality Assurance

The development process begins with code changes followed by quality checks using `pylint`. Developers run pylint locally to identify and fix code style issues before submitting changes.

### Testing Process

Testing is a critical part of the development workflow. The process includes:

1. Writing unit tests for new functionality
2. Running tests locally to ensure passing status
3. Measuring code coverage with the `coverage` tool
4. Reporting coverage statistics with `codecov`

### Documentation Generation

Documentation updates are an integral part of development:

1. Code changes require corresponding documentation updates
2. Documentation is generated using Sphinx
3. Custom themes ensure consistent presentation
4. Release notes are managed through the `releases` extension

### Version Management and Releases

Version management follows semantic versioning principles:

```mermaid
flowchart TD
    subgraph "Version Management Workflow"
        FEATURE["Feature Change"] --> MINOR["Bump Minor Version<br>(bump2version minor)"]
        BUG["Bug Fix"] --> PATCH["Bump Patch Version<br>(bump2version patch)"] 
        BREAKING["Breaking Change"] --> MAJOR["Bump Major Version<br>(bump2version major)"]
        
        MINOR --> TAG["Create Git Tag"]
        PATCH --> TAG
        MAJOR --> TAG
        
        TAG --> RELEASE["Create GitHub Release"]
        RELEASE --> PYPI["Publish to PyPI"]
    end
```

Sources: [docs/source/requirements.txt:23-24]()

## Development Environment Setup

Setting up a development environment for MLFinLab involves installing both production and development dependencies.

### Installing Dependencies

To set up a development environment:

1. Clone the repository
2. Install production dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Install development dependencies:
   ```
   pip install -r docs/source/requirements.txt
   ```

Sources: [docs/source/requirements.txt:1-31](), [requirements.txt:1-30]()

### Development vs. Production Dependencies

The following table highlights the difference between strict version requirements in the documentation build environment and the more flexible requirements in the main package:

| Category | Production (main) | Documentation build |
|----------|------------------|---------------------|
| numpy | >=0.16.0 | ==1.18.5 |
| pandas | >=1.0.0 | ==1.1.5 |
| scikit-learn | >=0.20.0 | ==0.24.1 |
| scipy | >=1.2.0 | ==1.6.0 |
| tensorflow | >=2.0.0 | ==2.2.1 |

This distinction ensures that documentation is built with fixed versions while allowing the library to work with a range of dependency versions in production environments.

Sources: [docs/source/requirements.txt:2-16](), [requirements.txt:2-16]()

## Dependency Management Strategy

MLFinLab employs a dual approach to dependency management:

```mermaid
flowchart TD
    subgraph "Dependency Management"
        PROD["Production Requirements<br>requirements.txt"] --> FLEX["Flexible Version Constraints<br>(>=X.Y.Z)"]
        DOC["Documentation Requirements<br>docs/source/requirements.txt"] --> FIXED["Fixed Version Constraints<br>(==X.Y.Z)"]
        
        FLEX --> COMPAT["Maximize Compatibility"]
        FIXED --> REPROD["Ensure Reproducibility"]
    end
```

Sources: [docs/source/requirements.txt:1-31](), [requirements.txt:1-30]()

This strategy balances compatibility with reproducibility, allowing the library to work with various dependency versions while ensuring documentation builds remain consistent.

## Continuous Integration and Quality Control

The development environment includes tools that facilitate continuous integration and quality control processes:

1. **Code Quality**: `pylint` enforces coding standards
2. **Test Coverage**: `coverage` and `codecov` track and report test coverage
3. **Documentation**: Sphinx and related tools ensure up-to-date documentation
4. **Version Control**: `bump2version`/`bumpversion` manage version increments

These tools collectively ensure that code contributions maintain high quality standards and proper documentation.

Sources: [docs/source/requirements.txt:22-31](), [requirements.txt:23-30]()

## Summary

The MLFinLab development environment is built around a set of tools that enforce code quality, ensure comprehensive testing, maintain documentation, and manage versions. This structured approach to development helps maintain the stability and usability of the library while facilitating contributions from developers.

---

