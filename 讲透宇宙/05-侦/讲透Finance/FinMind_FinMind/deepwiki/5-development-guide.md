<!-- source: DeepWiki mcp.deepwiki.com · repo FinMind/FinMind · page 5 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [.github/workflows/test-wheel.yml](.github/workflows/test-wheel.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [Pipfile](Pipfile)
- [Pipfile.lock](Pipfile.lock)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This guide provides technical information for developers contributing to the FinMind project. It covers local development environment setup, testing procedures, code quality standards, and the automated CI/CD pipeline that builds and publishes releases.

For installation and usage of FinMind as a library, see [Installation and Quick Start](#1.1). For details on specific development tasks, refer to the subsections: [Development Setup](#5.1), [CI/CD and Testing](#5.2), [Project Structure and Conventions](#5.3), and [Package Distribution](#5.4).

## Overview

FinMind uses a standardized development workflow centered on `pipenv` for dependency isolation, `pytest` for testing, `black` for code formatting, and GitHub Actions for continuous integration. All code contributions must pass automated checks including multi-version Python testing, code formatting validation, and wheel build verification before merging.

## Development Workflow

```mermaid
graph TB
    subgraph "Local Development Environment"
        CLONE["git clone<br/>FinMind/FinMind"]
        PIPENV_INSTALL["pipenv --python /usr/bin/python3<br/>pipenv sync<br/>pipenv sync -d"]
        CODE["Edit source code<br/>FinMind/*"]
        FORMAT["pipenv run black -l 80<br/>FinMind tests"]
        TEST["pipenv run pytest<br/>--cov=./ tests/"]
    end
    
    subgraph "Version Control"
        COMMIT["git commit"]
        PUSH["git push origin feature-branch"]
        PR["Create Pull Request<br/>to master"]
    end
    
    subgraph "GitHub Actions Triggers"
        PR_TRIGGER["on: pull_request<br/>branches: master"]
        TAG_TRIGGER["on: push tags"]
    end
    
    subgraph "Automated Checks"
        BUILD_JOB["build job<br/>python-package.yml<br/>matrix: 3.7-3.10"]
        LINT_JOB["lint job<br/>python-package.yml<br/>black --check"]
        WHEEL_JOB["build job<br/>test-wheel.yml<br/>pip wheel"]
    end
    
    subgraph "Merge and Release"
        MERGE["Merge to master"]
        TAG["git tag vX.Y.Z<br/>git push --tags"]
        PUBLISH["publish job<br/>python-publish.yml<br/>twine upload"]
    end
    
    CLONE --> PIPENV_INSTALL
    PIPENV_INSTALL --> CODE
    CODE --> FORMAT
    FORMAT --> TEST
    TEST --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    
    PR --> PR_TRIGGER
    PR_TRIGGER --> BUILD_JOB
    PR_TRIGGER --> LINT_JOB
    PR_TRIGGER --> WHEEL_JOB
    
    BUILD_JOB --> MERGE
    LINT_JOB --> MERGE
    WHEEL_JOB --> MERGE
    
    MERGE --> TAG
    TAG --> TAG_TRIGGER
    TAG_TRIGGER --> PUBLISH
```

**Sources**: [.github/workflows/python-package.yml:1-54](), [.github/workflows/python-publish.yml:1-40](), [.github/workflows/test-wheel.yml:1-32](), [Pipfile:1-32]()

## Dependency Management

The project uses `pipenv` for dependency isolation and reproducibility. Two primary dependency files exist:

| File | Purpose | Usage |
|------|---------|-------|
| `Pipfile` | Human-readable dependency specifications | Defines package requirements and version constraints |
| `Pipfile.lock` | Exact dependency resolution with hashes | Ensures reproducible builds across environments |
| `requirements.txt` | Alternative pip-compatible format | Fallback for environments without pipenv |

### Core Dependencies

The runtime dependencies are specified in the `[packages]` section:

- **pandas** `>=1.1.5, <2.0.0` - DataFrame operations
- **numpy** `>=1.19.5, <2.0.0` - Numerical computing
- **requests** `>=2.23.0, <3.0.0` - HTTP client for API calls
- **pydantic** `>=1.6.1, <2.0.0` - Data validation schemas
- **ta** `~=0.5.25, <1.0.0` - Technical analysis indicators
- **lxml** `>=4.6.3, <5.0.0` - XML/HTML parsing for crawlers
- **pyecharts** `>=1.9.0, <2.0.0` - Visualization library
- **aiohttp** `>=3.7.4.post0, <4.0.0` - Async HTTP client
- **loguru** `>=0.5.3, <1.0.0` - Logging framework

### Development Dependencies

The `[dev-packages]` section specifies development-only tools:

- **pytest** `==6.2.5` - Testing framework
- **pytest-mock** `==3.6.1` - Mock objects for testing
- **pytest-cov** `==3.0.0` - Coverage reporting
- **black** `==24.8.0` - Code formatter

**Sources**: [Pipfile:1-32](), [requirements.txt:1-18]()

## CI/CD Pipeline Architecture

```mermaid
graph LR
    subgraph "Pull Request Workflows"
        PR["Pull Request<br/>to master"]
        
        subgraph "python-package.yml"
            BUILD["build job<br/>runs-on: ubuntu-22.04"]
            BUILD_MATRIX["strategy.matrix<br/>python: 3.7,3.8,3.9,3.10"]
            BUILD_STEPS["pipenv sync<br/>pytest --cov"]
            BUILD_ENV["env.FINMIND_USER<br/>env.FINMIND_PASSWORD<br/>env.FINMIND_API_TOKEN"]
        end
        
        subgraph "python-package.yml"
            LINT["lint job<br/>runs-on: ubuntu-22.04"]
            LINT_PYTHON["python: 3.8"]
            LINT_STEP["black -l 80 --check<br/>FinMind tests"]
        end
        
        subgraph "test-wheel.yml"
            WHEEL["build job<br/>runs-on: ubuntu-22.04"]
            WHEEL_PYTHON["python: 3.7"]
            WHEEL_CMD["pip wheel ./ --no-deps<br/>-w wheelhouse/"]
        end
    end
    
    subgraph "Tag Push Workflow"
        TAG["git push --tags"]
        
        subgraph "python-publish.yml"
            PUBLISH["publish job<br/>runs-on: ubuntu-22.04"]
            PUBLISH_PYTHON["python: 3.7"]
            VERSION["CI_COMMIT_TAG<br/>from GITHUB_REF"]
            BUILD_WHEEL["pip wheel ./<br/>--no-deps -w wheelhouse/"]
            TWINE["twine upload<br/>wheelhouse/*.whl"]
            TWINE_ENV["TWINE_USERNAME: __token__<br/>TWINE_PASSWORD: secrets.PYPI_TOKEN"]
        end
    end
    
    PR --> BUILD
    BUILD --> BUILD_MATRIX
    BUILD_MATRIX --> BUILD_STEPS
    BUILD_STEPS -.uses.-> BUILD_ENV
    
    PR --> LINT
    LINT --> LINT_PYTHON
    LINT_PYTHON --> LINT_STEP
    
    PR --> WHEEL
    WHEEL --> WHEEL_PYTHON
    WHEEL_PYTHON --> WHEEL_CMD
    
    TAG --> PUBLISH
    PUBLISH --> PUBLISH_PYTHON
    PUBLISH_PYTHON --> VERSION
    VERSION --> BUILD_WHEEL
    BUILD_WHEEL --> TWINE
    TWINE -.uses.-> TWINE_ENV
```

**Sources**: [.github/workflows/python-package.yml:1-54](), [.github/workflows/python-publish.yml:1-40](), [.github/workflows/test-wheel.yml:1-32]()

## Testing Strategy

### Matrix Testing

The `build` job in `python-package.yml` runs tests across four Python versions to ensure compatibility:

| Python Version | Purpose |
|----------------|---------|
| 3.7 | Minimum supported version, used for wheel building |
| 3.8 | Primary development version, used for linting |
| 3.9 | Compatibility verification |
| 3.10 | Latest supported version |

### Test Execution

Tests are executed using `pytest` with coverage reporting enabled:

```bash
pipenv run pytest --cov-report term-missing --cov-config=.coveragerc --cov=./ tests/
```

The test suite requires API credentials stored as GitHub secrets (`FINMIND_USER`, `FINMIND_PASSWORD`, `FINMIND_API_TOKEN`) to perform integration tests against the FinMind API. A helper script `genenv.py` generates the environment configuration.

**Sources**: [.github/workflows/python-package.yml:32-39]()

## Code Quality Standards

### Formatting with Black

All Python code must be formatted with `black` using an 80-character line length limit. The `lint` job enforces this standard:

```bash
black -l 80 --check FinMind tests
```

The `--check` flag causes the job to fail if any files are not properly formatted. Developers should run `black -l 80 FinMind tests` locally before committing to automatically fix formatting issues.

**Sources**: [.github/workflows/python-package.yml:52-54](), [Pipfile:28]()

## Version Control and Ignored Files

The `.gitignore` file excludes standard Python artifacts and development files:

- Bytecode: `__pycache__/`, `*.pyc`, `*.pyo`
- Distribution: `build/`, `dist/`, `*.egg-info/`
- Testing: `.pytest_cache/`, `.coverage`, `htmlcov/`
- Virtual environments: `.env`, `venv/`, `ENV/`
- IDE settings: `.vscode`, `.idea*`

**Sources**: [.gitignore:1-111]()

## Build System Configuration

The `pyproject.toml` file specifies the build system using `setuptools`:

```toml
[build-system]
requires = ["setuptools", "wheel"]
build-backend = "setuptools.build_meta:__legacy__"
```

This configuration is read by modern Python build tools (`pip`, `build`) to construct wheel distributions. The legacy backend is used for compatibility with the existing `setup.py` configuration.

**Sources**: [pyproject.toml:1-3]()

## License

The project is licensed under Apache License 2.0, which permits commercial use, modification, distribution, and patent use with minimal restrictions. Contributors must ensure their contributions comply with this license.

**Sources**: [LICENSE:1-202]()

## Quick Reference: Common Development Tasks

| Task | Command |
|------|---------|
| Install dependencies | `pipenv sync && pipenv sync -d` |
| Run tests | `pipenv run pytest --cov=./ tests/` |
| Format code | `pipenv run black -l 80 FinMind tests` |
| Check formatting | `pipenv run black -l 80 --check FinMind tests` |
| Build wheel locally | `CI_COMMIT_TAG=1.0.0 pip wheel ./ --no-deps -w wheelhouse/` |
| Activate shell | `pipenv shell` |

## Next Steps

For detailed information on specific development topics, refer to:

- **[Development Setup](#5.1)**: Installing pipenv, configuring the environment, running tests
- **[CI/CD and Testing](#5.2)**: GitHub Actions workflow details, secret management, deployment
- **[Project Structure and Conventions](#5.3)**: Package layout, module organization, naming conventions
- **[Package Distribution](#5.4)**: Version management, wheel building, PyPI publishing process

---

