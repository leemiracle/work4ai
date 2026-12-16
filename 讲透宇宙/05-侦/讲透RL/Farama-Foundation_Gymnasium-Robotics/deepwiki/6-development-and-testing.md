<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/Gymnasium-Robotics · page 6 Development and Testing · fetched 2026-12-07 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an overview of the development workflow, quality assurance practices, and testing infrastructure for Gymnasium-Robotics. It covers the tools and processes used to maintain code quality, ensure reproducibility, and validate environment implementations.

For detailed information about specific testing procedures and environment validation, see [Testing Framework and Validation](#6.1). For build configuration and continuous integration details, see [Build System and CI/CD](#6.2). For automated documentation generation processes, see [Documentation Generation System](#6.3).

## Development Workflow Overview

The Gymnasium-Robotics project follows a structured development workflow that emphasizes code quality, automated testing, and consistent formatting. The development process integrates multiple quality assurance tools that run both locally and in continuous integration pipelines.

### Development Quality Assurance Pipeline

```mermaid
flowchart TD
    A["Developer writes code"] --> B["pre-commit hooks execute"]
    B --> C["check-symlinks<br/>check-yaml<br/>check-toml"]
    B --> D["codespell<br/>spell checking"]
    B --> E["flake8<br/>linting"]
    B --> F["pyupgrade<br/>syntax modernization"]
    B --> G["isort<br/>import sorting"]
    B --> H["black<br/>code formatting"]
    B --> I["pydocstyle<br/>docstring validation"]
    B --> J["pyright<br/>type checking"]
    
    C --> K["Code committed"]
    D --> K
    E --> K
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L["GitHub Actions triggered"]
    L --> M["Docker build<br/>py.Dockerfile"]
    M --> N["pytest execution<br/>gymnasium-robotics-docker"]
    N --> O["Tests pass/fail"]
```

Sources: [.pre-commit-config.yaml:1-74](), [.github/workflows/build.yml:1-21]()

## Code Quality Standards

The project enforces consistent code quality through multiple automated tools configured in the build system:

### Formatting and Style Tools

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `black` | Code formatting | Safe mode enabled |
| `isort` | Import organization | Black-compatible profile |
| `flake8` | Linting and style | Max line length 456, complexity 30 |
| `pydocstyle` | Docstring validation | Google convention |
| `pyright` | Type checking | Basic mode, Python 3.10+ |

### Pre-commit Hook Configuration

The `.pre-commit-config.yaml` file defines a comprehensive set of hooks that execute before each commit:

**File Integrity Checks:**
- `check-symlinks` and `destroyed-symlinks` for symbolic link validation
- `check-yaml`, `check-toml`, `check-ast` for syntax validation
- `check-added-large-files` and `detect-private-key` for security

**Code Quality Checks:**
- `codespell` with custom ignore list for robotics terminology
- `flake8` with specific per-file ignores for `__init__.py` files
- `pyupgrade` for Python 3.8+ syntax modernization

Sources: [.pre-commit-config.yaml:1-74](), [pyproject.toml:70-101]()

## Development Environment Setup

### Dependencies and Requirements

The project uses a multi-tier dependency structure defined in `pyproject.toml`:

**Core Dependencies:**
- `mujoco>=2.2.0` - Physics simulation engine
- `gymnasium` - RL environment framework (from git main)
- `PettingZoo>=1.23.0` - Multi-agent environment support
- `numpy>=1.21.0` - Numerical computing

**Testing Dependencies:**
- `pytest==7.0.1` - Test framework
- `mujoco_py_cython3` - Alternative MuJoCo bindings

**Optional Dependencies:**
- `mujoco_py` and `mujoco_py_original` for legacy support

### Package Data Management

The build system includes specific asset files required for environment operation:

```
gymnasium_robotics/
├── envs/assets/
│   ├── *.xml (MuJoCo model files)
│   ├── *.stl (3D mesh files)
│   └── *.png (texture files)
├── envs/multiagent_mujoco/assets/*.xml
└── envs/mujoco/assets/*.xml
```

Sources: [pyproject.toml:26-66]()

## Testing Infrastructure Overview

### CI/CD Pipeline Architecture

```mermaid
flowchart LR
    A["GitHub PR/Push"] --> B["build.yml workflow"]
    B --> C["Matrix Strategy"]
    C --> D["Python 3.10<br/>ubuntu-latest"]
    C --> E["Python 3.11<br/>ubuntu-latest"]
    C --> F["Python 3.12<br/>ubuntu-latest"]
    C --> G["Python 3.13<br/>ubuntu-latest"]
    
    D --> H["Docker build<br/>py.Dockerfile"]
    E --> H
    F --> H
    G --> H
    
    H --> I["gymnasium-robotics-docker<br/>container image"]
    I --> J["docker run<br/>pytest execution"]
    J --> K["Test Results"]
```

The continuous integration system uses a matrix strategy to test across multiple Python versions, ensuring compatibility and catching version-specific issues early in the development process.

### Docker-Based Testing

The CI pipeline utilizes Docker containerization to ensure consistent testing environments:

1. **Build Phase**: Creates `gymnasium-robotics-docker` image using `py.Dockerfile`
2. **Test Phase**: Executes `pytest` within the container
3. **Isolation**: Each Python version runs in a separate container instance

Sources: [.github/workflows/build.yml:8-21]()

## Type Checking and Static Analysis

The project uses `pyright` for static type analysis with the following configuration:

**Scope:**
- Includes: `gymnasium_robotics/**` and `tests/**`
- Excludes: `node_modules` and `__pycache__` directories

**Settings:**
- Type checking mode: Basic
- Target Python version: 3.10+
- Missing import reports disabled (for CI compatibility)
- General type issues reporting disabled

This configuration balances type safety with practical development needs, particularly for scientific computing dependencies that may not have complete type annotations.

Sources: [pyproject.toml:78-101]()

## Quality Metrics and Standards

### Code Complexity Limits

The development standards enforce specific complexity thresholds:

- **Maximum line length**: 456 characters (accommodating complex mathematical expressions)
- **Maximum complexity**: 30 (cyclomatic complexity via flake8)
- **Import organization**: Atomic imports with black-compatible profiles

### Documentation Standards

Documentation follows Google-style conventions with specific exclusions for certain module types:

- **Excluded from docstring validation**: Test files, utility modules, and legacy environment implementations
- **Required elements**: Function signatures, parameter descriptions, return value documentation

These standards ensure maintainable code while acknowledging the diverse nature of robotics simulation code that may require longer lines for mathematical expressions or complex environment configurations.

Sources: [.pre-commit-config.yaml:27-62](), [pyproject.toml:70-101]()

---

