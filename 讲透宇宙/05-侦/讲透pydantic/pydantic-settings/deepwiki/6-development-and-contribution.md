<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-settings · page 6 Development and Contribution · fetched 2026-11-25 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an overview of the development environment, tools, and processes for contributing to the `pydantic-settings` library. It covers the essential information needed to understand the project's development infrastructure and how to participate in its development.

For detailed setup instructions, see [Development Setup](#6.1). For information about the automated testing and release processes, see [CI/CD Pipeline](#6.2). For guidance on contributing to documentation, see [Documentation](#6.3).

## Development Environment Overview

The `pydantic-settings` project uses a modern Python development stack with comprehensive tooling for code quality, testing, and documentation. The project is configured to support Python 3.10+ and uses `uv` as the primary dependency management and task runner [[pyproject.toml:41-46]]().

### Development Toolchain Architecture

```mermaid
graph TB
    subgraph "Package Management"
        UV["uv"]
        PYPROJECT["pyproject.toml"]
        LOCKFILE["uv.lock"]
    end
    
    subgraph "Code Quality Tools"
        RUFF["ruff"]
        MYPY["mypy"] 
        PRECOMMIT["pre-commit"]
    end
    
    subgraph "Testing Framework"
        PYTEST["pytest"]
        COVERAGE["coverage"]
        PYTEST_EXAMPLES["pytest-examples"]
        PYTEST_MOCK["pytest-mock"]
        MOTO["moto[secretsmanager]"]
    end
    
    subgraph "Build System"
        HATCHLING["hatchling"]
        VERSION_PY["pydantic_settings/version.py"]
    end
    
    subgraph "Development Automation"
        MAKEFILE["Makefile"]
        HOOKY["hooky"]
    end
    
    UV --> PYPROJECT
    UV --> LOCKFILE
    PYPROJECT --> HATCHLING
    PYPROJECT --> RUFF
    PYPROJECT --> MYPY
    PYPROJECT --> PYTEST
    PYPROJECT --> COVERAGE
    
    HATCHLING --> VERSION_PY
    
    MAKEFILE --> UV
    MAKEFILE --> RUFF
    MAKEFILE --> MYPY
    MAKEFILE --> PYTEST
    MAKEFILE --> COVERAGE
    
    HOOKY --> PYPROJECT
```

Sources: [[pyproject.toml:1-182]](), [[Makefile:1-38]]()

### Project Structure and Dependencies

The project follows standard Python packaging conventions with configuration centralized in `pyproject.toml`. Key dependency categories include:

| Category | Purpose | Key Dependencies |
|----------|---------|-----------------|
| **Core Runtime** | Essential functionality | `pydantic>=2.7.0`, `python-dotenv>=0.21.0`, `typing-inspection>=0.4.0` [[pyproject.toml:42-46]]() |
| **Optional Features** | Extended functionality | `pyyaml`, `tomli`, `azure-keyvault-secrets`, `boto3`, `google-cloud-secret-manager` [[pyproject.toml:49-56]]() |
| **Development** | Code quality and linting | `ruff`, `mypy`, `pre-commit`, `black` [[pyproject.toml:65-74]]() |
| **Testing** | Test execution and coverage | `pytest`, `coverage`, `moto`, `pytest-mock`, `diff-cover` [[pyproject.toml:75-84]]() |

The project uses `hatchling` as its build backend [[pyproject.toml:1-3]]() and supports dynamic versioning through `pydantic_settings/version.py` [[pyproject.toml:5-6]]().

Sources: [[pyproject.toml:8-84]]()

## Development Tools Configuration

### Code Quality and Linting

The project uses `ruff` as the primary linter and formatter, configured with specific rules for code quality and consistency:

- **Line length**: 120 characters [[pyproject.toml:131]]()
- **Target Python version**: 3.10+ [[pyproject.toml:132]]()
- **Quote style**: Single quotes for inline, double quotes for multiline [[pyproject.toml:139]]()
- **Import sorting**: First-party packages include `pydantic_settings` and `tests` [[pyproject.toml:140]]()
- **Complexity limit**: Maximum McCabe complexity of 14 [[pyproject.toml:141]]()

Type checking is handled by `mypy` with strict configuration [[pyproject.toml:147-164]]() including:
- Strict optional checking
- No implicit re-exports
- Disallowed untyped definitions (`disallow_untyped_defs = true`)
- Warning for unused configurations and redundant casts

Sources: [[pyproject.toml:130-164]]()

### Testing Configuration

Testing uses `pytest` with comprehensive coverage reporting [[pyproject.toml:86-127]]():

- **Test directory**: `tests/` [[pyproject.toml:87]]()
- **Coverage requirements**: Branch coverage enabled [[pyproject.toml:100]]()
- **Coverage reporting**: Skip covered lines, show missing lines, and precision of 2 [[pyproject.toml:103-107]]()
- **Excluded lines**: Pragma comments, abstract methods, type checking blocks, and `ImportError` blocks [[pyproject.toml:108-123]]()

Sources: [[pyproject.toml:85-127]]()

## Development Workflows

### Core Development Commands

```mermaid
graph LR
    INSTALL["make install"]
    FORMAT["make format"] 
    LINT["make lint"]
    MYPY["make mypy"]
    TEST["make test"]
    TESTCOV["make testcov"]
    ALL["make all"]
    
    INSTALL --> FORMAT
    FORMAT --> LINT
    LINT --> MYPY
    MYPY --> TEST
    TEST --> TESTCOV
    
    ALL --> LINT
    ALL --> MYPY
    ALL --> TESTCOV
    
    subgraph "UV Commands"
        UV_SYNC["uv sync --all-extras --all-groups"]
        UV_LOCK["uv lock -U"]
        UV_RUN["uv run"]
    end
    
    INSTALL --> UV_SYNC
    FORMAT --> UV_RUN
    LINT --> UV_RUN
    MYPY --> UV_RUN
    TEST --> UV_RUN
    TESTCOV --> UV_RUN
```

Sources: [[Makefile:1-38]]()

The development workflow consists of these primary commands defined in the `Makefile`:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `make install` | Install all dependencies and extras | `uv sync --all-extras --all-groups` [[Makefile:5-6]]() |
| `make format` | Auto-format code | `uv run ruff check --fix` + `uv run ruff format` [[Makefile:14-16]]() |
| `make lint` | Check code quality | `uv run ruff check` + `uv run ruff format --check` [[Makefile:19-21]]() |
| `make mypy` | Type checking | `uv run mypy pydantic_settings` [[Makefile:24-25]]() |
| `make test` | Run tests with coverage | `uv run coverage run -m pytest` [[Makefile:28-29]]() |
| `make testcov` | Generate coverage report | `make test` + `uv run coverage html` [[Makefile:31-34]]() |
| `make all` | Complete validation pipeline | `lint` + `mypy` + `testcov` [[Makefile:36-37]]() |

Sources: [[Makefile:4-37]]()

### Repository Management

The project uses several tools for repository management and automation:

- **Git ignore patterns**: Standard Python patterns plus project-specific exclusions for `.coverage`, `.mypy_cache`, and `uv.lock` [[.gitignore:1-31]]().
- **Hooky integration**: Automated assignment and review management for maintainers like `samuelcolvin` and `hramezani` [[pyproject.toml:179-181]]().
- **CI/CD Pipeline**: Automated testing across multiple Python versions (3.10-3.14) and OS (Ubuntu, MacOS, Windows) using GitHub Actions [[.github/workflows/ci.yml:40-53]]().

Sources: [[.gitignore:1-31]](), [[pyproject.toml:179-181]](), [[.github/workflows/ci.yml:1-185]]()

## Contribution Guidelines

### Development Environment Setup

Contributors should:

1. Use `uv` for dependency management and task execution.
2. Install all development dependencies: `make install` [[Makefile:5-6]]().
3. Run the complete validation pipeline: `make all` [[Makefile:36-37]]().
4. Ensure all tests pass with a coverage report (targeting at least 98% in CI) [[.github/workflows/ci.yml:136]]().

### Code Quality Standards

All contributions must meet these standards:

- **Formatting**: Code must pass `ruff` formatting and linting checks [[Makefile:18-21]]().
- **Type checking**: Full `mypy` compliance with strict settings [[pyproject.toml:147-164]]().
- **Testing**: Maintain or improve test coverage; CI enforces failures if coverage drops below 98% [[.github/workflows/ci.yml:136]]().
- **CI Compatibility**: Code must pass on Python 3.10 through 3.14 [[.github/workflows/ci.yml:46]]().

### Supported Python Versions

The project officially supports Python 3.10 through 3.14 [[pyproject.toml:23-27]]() [[.github/workflows/ci.yml:46]]().

Sources: [[pyproject.toml:23-27]](), [[.github/workflows/ci.yml:46]](), [[pyproject.toml:147]]()

---

