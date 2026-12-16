<!-- source: DeepWiki mcp.deepwiki.com · repo clearbluejar/ghidriff · page 9 Project Configuration · fetched 2026-11-16 -->

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [www/yarn.lock](www/yarn.lock)

</details>



This document provides a reference for the project configuration files, development settings, and build configurations that control how ghidriff is developed, tested, and deployed. This covers the high-level configuration structure and relationships between different configuration systems.

For detailed information about the repository file structure and layout, see [Repository Structure](#9.1). For specific dependency management and package requirements, see [Dependencies and Package Management](#9.2).

## Configuration File Categories

The ghidriff project uses multiple configuration systems that work together to support development, testing, and deployment workflows. These configurations are organized into several distinct categories:

| Configuration Type | Purpose | Key Files |
|-------------------|---------|-----------|
| Development Environment | VS Code, DevContainer setup | `.devcontainer/`, `.vscode/` |
| Python Package | Package metadata and dependencies | `pyproject.toml`, `setup.py` |
| Version Control | Repository exclusions and LFS | `.gitignore`, `.gitattributes` |
| CI/CD Workflows | Automated testing and deployment | `.github/workflows/` |
| Documentation | Website generation and publishing | `website/`, `docusaurus.config.js` |
| Container Images | Docker build and runtime configuration | `Dockerfile`, Docker Compose files |

## Development Environment Configuration

```mermaid
graph TB
    subgraph "DevContainer_System"
        DEVJSON[".devcontainer/devcontainer.json"]
        DOCKERFILE["Dockerfile"]
        COMPOSE[".devcontainer/docker-compose.yml"]
    end
    
    subgraph "VS_Code_Configuration"
        SETTINGS[".vscode/settings.json"]
        LAUNCH[".vscode/launch.json"]
        TASKS[".vscode/tasks.json"]
        EXTENSIONS[".vscode/extensions.json"]
    end
    
    subgraph "Python_Environment"
        PYPROJECT["pyproject.toml"]
        REQUIREMENTS["requirements files"]
        STUBDIR["ghidra-stubs/"]
    end
    
    DEVJSON --> DOCKERFILE
    DEVJSON --> COMPOSE
    SETTINGS --> PYPROJECT
    LAUNCH --> STUBDIR
    DOCKERFILE --> REQUIREMENTS
```

The development environment configuration creates a consistent setup across different machines using containerization and IDE configuration. The `.devcontainer/devcontainer.json` file defines the development container specification, while VS Code configuration files provide editor settings, debugging configurations, and recommended extensions.

Sources: [.gitignore:132-140]()

## Build and Deployment Configuration

```mermaid
graph LR
    subgraph "Package_Build"
        PYPROJECT["pyproject.toml<br/>Package Metadata"]
        SETUP["setup.py<br/>Build Script"]
        MANIFEST["MANIFEST.in<br/>File Inclusion"]
    end
    
    subgraph "Container_Build"
        DOCKER["Dockerfile<br/>Image Definition"]
        DOCKERIGNORE[".dockerignore<br/>Build Context"]
        COMPOSE_PROD["docker-compose.yml<br/>Production Stack"]
    end
    
    subgraph "CI_CD_Configuration"
        WORKFLOWS[".github/workflows/<br/>GitHub Actions"]
        PYPI_WORKFLOW["pypi-test.yml<br/>Package Testing"]
        DOCKER_WORKFLOW["docker-publish.yml<br/>Image Publishing"]
    end
    
    PYPROJECT --> WORKFLOWS
    DOCKER --> DOCKER_WORKFLOW
    SETUP --> PYPI_WORKFLOW
    WORKFLOWS --> COMPOSE_PROD
```

The build configuration orchestrates multiple packaging and deployment targets. The `pyproject.toml` file serves as the primary package configuration, defining dependencies, build settings, and metadata. Docker configuration handles containerized deployment, while GitHub Actions workflows automate the build and publishing process.

Sources: [.gitignore:9-28](), [.gitignore:131-140]()

## Testing and Quality Configuration

The testing infrastructure relies on several configuration layers that define test environments, data management, and quality gates:

| Configuration Area | Files | Purpose |
|-------------------|-------|---------|
| Test Execution | `pytest.ini`, `conftest.py` | Test discovery and fixtures |
| Coverage Reporting | `.coverage`, `coverage.xml` | Code coverage tracking |
| Quality Checks | `flake8` config, `autopep8` settings | Code linting and formatting |
| Test Data | `tests/data/` exclusion | External test data management |

```mermaid
graph TD
    subgraph "Test_Data_Management"
        GITIGNORE[".gitignore<br/>tests/data exclusion"]
        EXTERNAL_REPO["ghidriff-test-data<br/>External Repository"]
        TEST_FIXTURES["Test Fixtures<br/>Shared Resources"]
    end
    
    subgraph "Quality_Gates"
        COVERAGE[".coverage files<br/>Coverage Reports"]
        LINT_CONFIG["Linting Configuration<br/>Code Quality"]
        PYTEST_CONFIG["pytest Configuration<br/>Test Discovery"]
    end
    
    subgraph "CI_Integration"
        MATRIX_TESTS["Matrix Testing<br/>Multiple Environments"]
        FORKED_TESTS["Forked Process Tests<br/>JVM Isolation"]
        VALIDATION["Output Validation<br/>Schema Checks"]
    end
    
    GITIGNORE --> EXTERNAL_REPO
    EXTERNAL_REPO --> TEST_FIXTURES
    COVERAGE --> MATRIX_TESTS
    PYTEST_CONFIG --> FORKED_TESTS
    LINT_CONFIG --> VALIDATION
```

The testing configuration ensures comprehensive validation across multiple Python and Ghidra versions while managing large binary test data through external repositories.

Sources: [.gitignore:40-52](), [.gitignore:137-138]()

## Project-Specific Exclusions

The `.gitignore` file contains several project-specific exclusions that reflect ghidriff's unique requirements:

```
# project specific ignores
.ghidra_projects*/
.ghidra_bridge*/
.symbols*/
ghidriffs/

# pytest data (pulled from https://github.com/clearbluejar/ghidriff-test-data)
tests/data

.DS_Store
```

These exclusions serve specific purposes:

- `.ghidra_projects*/` - Excludes Ghidra project directories created during analysis
- `.ghidra_bridge*/` - Excludes temporary bridge communication files  
- `.symbols*/` - Excludes symbol file caches and downloads
- `ghidriffs/` - Excludes output directory for generated diff reports
- `tests/data` - Excludes large binary test data managed in external repository

Sources: [.gitignore:131-140]()

## Configuration Dependencies

The relationship between different configuration systems creates a dependency hierarchy that ensures consistent behavior across development, testing, and deployment environments:

```mermaid
graph TB
    subgraph "Base_Configuration"
        PYPROJECT["pyproject.toml<br/>Package Definition"]
        GITIGNORE[".gitignore<br/>Repository Rules"]
    end
    
    subgraph "Environment_Configuration"
        DEVCONTAINER[".devcontainer/<br/>Development Environment"]
        VSCODE[".vscode/<br/>Editor Configuration"]
    end
    
    subgraph "Runtime_Configuration"
        DOCKER["Dockerfile<br/>Container Runtime"]
        WORKFLOWS[".github/workflows/<br/>CI/CD Automation"]
    end
    
    subgraph "Documentation_Configuration"
        DOCUSAURUS["docusaurus.config.js<br/>Website Generation"]
        YARN_LOCK["yarn.lock<br/>Documentation Dependencies"]
    end
    
    PYPROJECT --> DEVCONTAINER
    PYPROJECT --> DOCKER
    GITIGNORE --> WORKFLOWS
    DEVCONTAINER --> VSCODE
    DOCKER --> WORKFLOWS
    DOCUSAURUS --> YARN_LOCK
    WORKFLOWS --> DOCUSAURUS
```

This configuration hierarchy ensures that package definitions drive environment setup, repository rules inform CI/CD behavior, and documentation generation aligns with the overall project structure.

Sources: [.gitignore:1-140]()

---

