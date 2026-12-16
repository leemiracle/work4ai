<!-- source: DeepWiki mcp.deepwiki.com · repo trailofbits/fickling · page 5 Development and Testing · fetched 2026-11-16 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [Makefile](Makefile)

</details>



This page covers the development workflow, testing framework, build system, and CI/CD processes for contributors working on the fickling codebase. It includes information about setting up the development environment, running tests, code quality tools, and the automated pipelines that maintain code quality and reliability.

For specific details about the test suite organization and individual test files, see [Testing Framework](#5.1). For build configuration and continuous integration setup, see [Build System and CI/CD](#5.2). For automated security scanning and quality checks, see [Security and Quality Assurance](#5.3).

## Development Workflow Overview

The fickling project uses a modern Python development workflow centered around a `Makefile` that provides standardized commands for common development tasks. The workflow supports virtual environment management, automated testing, code formatting, and distribution building.

### Development Environment Structure

```mermaid
graph TB
    subgraph "Development Environment"
        VENV["env/"]
        VENV_BIN["env/bin/ (Linux/Mac)<br/>env/Scripts/ (Windows)"]
        PYVENV_CFG["env/pyvenv.cfg"]
    end
    
    subgraph "Build System"
        MAKEFILE["Makefile"]
        PYPROJECT["pyproject.toml"]
        PIP_DEPS["pip install -e .[dev]"]
    end
    
    subgraph "Source Code"
        PY_MODULE["fickling/ (PY_MODULE)"]
        TEST_DIR["test/"]
        EXAMPLE_DIR["example/"]
        ALL_PY_SRCS["ALL_PY_SRCS variable"]
    end
    
    subgraph "Make Targets"
        DEV_TARGET["make dev"]
        TEST_TARGET["make test"]
        LINT_TARGET["make lint"] 
        FORMAT_TARGET["make format"]
        DIST_TARGET["make dist"]
        EDIT_TARGET["make edit"]
    end
    
    MAKEFILE --> VENV
    MAKEFILE --> PY_MODULE
    PYPROJECT --> PIP_DEPS
    PYVENV_CFG --> VENV_BIN
    
    DEV_TARGET --> VENV
    TEST_TARGET --> VENV_BIN
    LINT_TARGET --> ALL_PY_SRCS
    FORMAT_TARGET --> ALL_PY_SRCS
    
    ALL_PY_SRCS --> PY_MODULE
    ALL_PY_SRCS --> TEST_DIR
    ALL_PY_SRCS --> EXAMPLE_DIR
```

Sources: [Makefile:1-60](), [.github/workflows/tests.yml:1-44]()

## Build System and Make Targets

The `Makefile` defines several key variables and targets that standardize the development process:

### Core Variables

| Variable | Default Value | Purpose |
|----------|---------------|---------|
| `PY_MODULE` | `fickling` | Main Python module name |
| `VENV` | `env` | Virtual environment directory |
| `INSTALL_EXTRA` | `dev` | pip install extras (dev, test) |
| `ALL_PY_SRCS` | Auto-discovered | All Python source files |

### Available Make Targets

```mermaid
graph LR
    subgraph "Development Setup"
        DEV["make dev<br/>Creates venv + installs deps"]
    end
    
    subgraph "Code Quality"
        LINT["make lint<br/>ruff format --check<br/>ruff check"]
        FORMAT["make format<br/>ruff check --fix<br/>ruff format"]
    end
    
    subgraph "Testing"
        TEST["make test<br/>pytest --cov=fickling<br/>coverage report"]
    end
    
    subgraph "Distribution"
        DIST["make dist<br/>python -m build"]
    end
    
    subgraph "Utility"
        EDIT["make edit<br/>Opens all Python files"]
    end
    
    DEV --> LINT
    DEV --> FORMAT  
    DEV --> TEST
    DEV --> DIST
    
    LINT --> FORMAT
    TEST --> DIST
```

Sources: [Makefile:31-60]()

### Virtual Environment Management

The build system automatically manages Python virtual environments with cross-platform compatibility:

- **Linux/Mac**: Uses `$(VENV)/bin/` for executables
- **Windows**: Uses `$(VENV)/Scripts/` for executables  
- **Dependency Installation**: Installs fickling in editable mode with extras via `pip install -e .[$(INSTALL_EXTRA)]`

Sources: [Makefile:4-15](), [Makefile:25-29]()

## CI/CD Pipeline Architecture

The project uses GitHub Actions for continuous integration with multiple workflows that ensure code quality and compatibility across Python versions.

### GitHub Actions Workflow Structure

```mermaid
graph TB
    subgraph "GitHub Actions Workflows"
        TESTS_YML[".github/workflows/tests.yml<br/>Multi-Python Testing"]
        LINT_YML[".github/workflows/lint.yml<br/>Code Quality Checks"]
    end
    
    subgraph "Test Matrix Strategy"
        PYTHON_VERSIONS["Python 3.9, 3.10, 3.11, 3.12, 3.13"]
        UBUNTU["runs-on: ubuntu-latest"]
        TEST_COMMAND["make test INSTALL_EXTRA=test"]
    end
    
    subgraph "Quality Assurance"
        RUFF_LINT["ruff format --check"]
        RUFF_CHECK["ruff check fickling"]
        TOB_WORKFLOW["trailofbits/.github/.github/workflows/make-lint.yml@v0.1.3"]
    end
    
    subgraph "Pipeline Gates"
        ALL_TESTS_PASS["all-tests-pass job<br/>re-actors/alls-green@v1.2.2"]
        ALL_LINTS_PASS["all-lints-pass job<br/>re-actors/alls-green@v1.2.2"]
    end
    
    TESTS_YML --> PYTHON_VERSIONS
    TESTS_YML --> TEST_COMMAND
    TEST_COMMAND --> ALL_TESTS_PASS
    
    LINT_YML --> TOB_WORKFLOW
    TOB_WORKFLOW --> RUFF_LINT
    TOB_WORKFLOW --> RUFF_CHECK
    RUFF_CHECK --> ALL_LINTS_PASS
```

Sources: [.github/workflows/tests.yml:1-44](), [.github/workflows/lint.yml:1-29]()

### Test Workflow Details

The `tests.yml` workflow implements a comprehensive testing strategy:

- **Trigger Events**: Pushes to `master` branch and pull requests targeting `master`
- **Python Matrix**: Tests against Python versions 3.9 through 3.13
- **Test Execution**: Uses `make test INSTALL_EXTRA=test` to run the full test suite
- **Coverage Reporting**: Includes code coverage analysis via pytest-cov
- **Pipeline Gate**: `all-tests-pass` job ensures all matrix tests succeed before marking the build as successful

Sources: [.github/workflows/tests.yml:6-10](), [.github/workflows/tests.yml:16-17](), [.github/workflows/tests.yml:29]()

### Lint Workflow Details  

The `lint.yml` workflow leverages Trail of Bits' reusable workflow:

- **External Workflow**: Uses `trailofbits/.github/.github/workflows/make-lint.yml@v0.1.3`
- **Python Version**: Fixed to Python 3.9 for consistent linting
- **Tools**: Executes ruff-based linting and formatting checks via the Makefile
- **Pipeline Gate**: `all-lints-pass` job prevents merging if any linting issues exist

Sources: [.github/workflows/lint.yml:11-14](), [.github/workflows/lint.yml:16-28]()

## Testing and Quality Assurance Tools

The project uses modern Python tooling for code quality and testing:

### Code Quality Stack

| Tool | Purpose | Configuration |
|------|---------|---------------|  
| **ruff** | Linting and formatting | Checks `fickling/` module, formats all Python sources |
| **pytest** | Test execution | Runs tests in `test/` directory with coverage |
| **coverage** | Code coverage | Generates coverage reports for `fickling` module |

### Testing Commands

The testing workflow supports flexible dependency installation:

- **Development Testing**: `make test` (uses `INSTALL_EXTRA=dev`)  
- **CI Testing**: `make test INSTALL_EXTRA=test` (minimal test dependencies)
- **Coverage Analysis**: Automatically included via `pytest --cov=fickling test/`

Sources: [Makefile:46-50](), [.github/workflows/tests.yml:29]()

## Development Environment Setup

To set up a development environment for contributing to fickling:

1. **Create Virtual Environment**: `make dev` automatically creates `env/pyvenv.cfg` and installs dependencies
2. **Install Development Dependencies**: Uses `pip install -e .[dev]` for editable installation
3. **Verify Setup**: Run `make test` to ensure all tests pass
4. **Code Quality**: Use `make format` to format code and `make lint` to check quality

The development setup is designed to be reproducible across different operating systems and Python versions, with automatic detection of Windows vs Unix-style virtual environment structures.

Sources: [Makefile:25-32](), [Makefile:7-11]()

---

