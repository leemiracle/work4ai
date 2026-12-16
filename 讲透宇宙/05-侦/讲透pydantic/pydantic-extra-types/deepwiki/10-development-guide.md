<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-extra-types · page 10 Development Guide · fetched 2026-11-25 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a comprehensive guide for contributors to the pydantic-extra-types project. It covers the development workflow, quality assurance processes, and continuous integration pipeline that ensures code quality and reliability.

For detailed environment setup instructions, see [Development Environment Setup](#10.1). For in-depth coverage of testing infrastructure and CI/CD pipelines, see [Testing and CI/CD](#10.2). For architectural patterns used in implementing types, see [Architecture and Design Patterns](#11).

## Development Overview

The pydantic-extra-types project uses modern Python tooling to maintain high code quality standards:

- **Package Manager**: `uv` for fast, reproducible dependency management
- **Code Quality**: `ruff` for linting and formatting, `mypy` for type checking
- **Testing**: `pytest` with `coverage.py` enforcing 85% minimum coverage
- **Automation**: `Makefile` for local development, GitHub Actions for CI/CD
- **Pre-commit Hooks**: Automated quality checks before each commit

The development workflow enforces strict quality gates through both local tooling and continuous integration.

## Local Development Workflow

### Development Task Automation

The project provides a `Makefile` with standardized commands for common development tasks:

```mermaid
graph TD
    subgraph "Local Development Commands"
        MakeInstall["make install<br/>• uv sync --all-groups --all-extras<br/>• Install pre-commit hooks"]
        MakeFormat["make format<br/>• ruff format<br/>• ruff check --fix"]
        MakeLint["make lint<br/>• ruff format --check<br/>• ruff check"]
        MakeTypecheck["make typecheck<br/>• mypy pydantic_extra_types"]
        MakeTest["make test<br/>• pytest"]
        MakeTestcov["make testcov<br/>• coverage run -m pytest<br/>• coverage report<br/>• coverage html"]
        MakeTestAllPython["make test-all-python<br/>• Test on Python 3.9-3.13<br/>• Combine coverage"]
        MakeAll["make all<br/>• format + lint + testcov"]
    end
    
    subgraph "Underlying Tools"
        UV["uv<br/>Package Manager"]
        Ruff["ruff<br/>Linter & Formatter"]
        MyPy["mypy<br/>Type Checker"]
        Pytest["pytest<br/>Test Runner"]
        Coverage["coverage.py<br/>Coverage Tracker"]
    end
    
    subgraph "Configuration Files"
        PyProject["pyproject.toml<br/>• tool.ruff config<br/>• tool.mypy config<br/>• tool.pytest.ini_options<br/>• tool.coverage.run/report"]
        UVLock["uv.lock<br/>Reproducible Builds"]
    end
    
    MakeInstall --> UV
    MakeFormat --> Ruff
    MakeLint --> Ruff
    MakeTypecheck --> MyPy
    MakeTest --> Pytest
    MakeTestcov --> Coverage
    MakeTestcov --> Pytest
    MakeTestAllPython --> Coverage
    MakeTestAllPython --> Pytest
    MakeAll --> Ruff
    MakeAll --> Coverage
    MakeAll --> Pytest
    
    Ruff --> PyProject
    MyPy --> PyProject
    Pytest --> PyProject
    Coverage --> PyProject
    UV --> UVLock
```

**Sources**: [Makefile:1-54](), [pyproject.toml:93-162]()

### Core Development Commands

| Command | Purpose | Key Actions |
|---------|---------|-------------|
| `make install` | Initial setup | Installs all dependencies and configures pre-commit hooks |
| `make format` | Auto-format code | Runs `ruff format` and `ruff check --fix` |
| `make lint` | Check code quality | Verifies formatting and runs linting checks |
| `make typecheck` | Type validation | Runs mypy on the codebase |
| `make test` | Run tests | Executes pytest test suite |
| `make testcov` | Test with coverage | Runs tests, generates coverage report and HTML |
| `make test-all-python` | Multi-version testing | Tests on Python 3.9-3.13, combines coverage |
| `make all` | Full quality check | Runs format + lint + testcov |

**Sources**: [Makefile:8-53]()

## Pre-commit Hook Integration

The project uses pre-commit hooks to enforce quality checks before code is committed:

```mermaid
graph LR
    subgraph "Git Commit Trigger"
        GitCommit["git commit"]
    end
    
    subgraph "Pre-commit Hooks Sequence"
        StandardHooks["Standard Hooks<br/>• no-commit-to-branch<br/>• check-yaml<br/>• check-toml<br/>• end-of-file-fixer<br/>• trailing-whitespace"]
        FormatHook["Format Hook<br/>make format"]
        LintHook["Lint Hook<br/>make lint"]
        TypecheckHook["Typecheck Hook<br/>make typecheck"]
    end
    
    subgraph "Hook Results"
        Pass["All Checks Pass<br/>Commit Succeeds"]
        Fail["Check Fails<br/>Commit Blocked"]
    end
    
    GitCommit --> StandardHooks
    StandardHooks --> FormatHook
    FormatHook --> LintHook
    LintHook --> TypecheckHook
    TypecheckHook --> Pass
    TypecheckHook --> Fail
```

**Sources**: [.pre-commit-config.yaml:1-34](), [Makefile:8-12]()

### Pre-commit Configuration

The hooks are defined in `.pre-commit-config.yaml`:

- **Standard Hooks**: Prevent commits to main, validate YAML/TOML, fix file endings
- **Format Hook**: Automatically formats code using `ruff`
- **Lint Hook**: Validates code style and quality
- **Typecheck Hook**: Ensures type correctness with `mypy`

All hooks run on Python files only and call `make` targets for consistency with manual development commands.

**Sources**: [.pre-commit-config.yaml:1-34]()

## Code Quality Tools Configuration

### Ruff Configuration

Ruff serves dual purposes as both linter and formatter, configured in `pyproject.toml`:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `line-length` | 120 | Maximum line length |
| `target-version` | py38 | Minimum supported Python version |
| `quote-style` | single | Use single quotes for strings |
| `extend-select` | Q, RUF100, C90, UP, I | Enable quote checks, complexity, upgrades, imports |
| `max-complexity` | 14 | McCabe complexity threshold |
| `inline-quotes` | single | Enforce single quotes |
| `multiline-quotes` | double | Enforce double quotes for docstrings |

**Sources**: [pyproject.toml:93-115]()

### MyPy Configuration

Type checking is enforced with strict mode enabled:

```toml
[tool.mypy]
strict = true
plugins = 'pydantic.mypy'
```

This ensures complete type annotation coverage and catches type inconsistencies. The Pydantic plugin provides enhanced validation for Pydantic-specific patterns.

**Sources**: [pyproject.toml:144-146]()

### Pytest Configuration

Test execution is configured with strict warning handling:

```toml
[tool.pytest.ini_options]
filterwarnings = [
    'error',  # Treat warnings as errors
    # Specific ignores for known third-party issues
]
```

This configuration treats all warnings as errors by default, forcing resolution of deprecation warnings and other issues, with specific exceptions for known third-party library warnings.

**Sources**: [pyproject.toml:148-156]()

## Continuous Integration Pipeline

The CI/CD pipeline is implemented in GitHub Actions with multiple stages:

```mermaid
graph TB
    subgraph "Triggers"
        PushMain["push to main"]
        PushTag["push tag"]
        PullRequest["pull_request"]
    end
    
    subgraph "CI Pipeline Jobs"
        LintJob["lint<br/>Job ID: lint<br/>• Setup uv<br/>• uv sync --python 3.12 --group lint<br/>• pre-commit run --all-files"]
        
        TestJob["test<br/>Job ID: test<br/>Matrix: Python 3.8-3.13<br/>• Setup uv<br/>• uv sync --extra all<br/>• coverage run -m pytest<br/>• Upload coverage artifact"]
        
        CoverageJob["coverage<br/>Job ID: coverage<br/>Needs: test<br/>• Download coverage artifacts<br/>• coverage combine<br/>• coverage report --fail-under 85"]
        
        CheckJob["check<br/>Job ID: check<br/>Needs: lint, test, coverage<br/>• alls-green gate<br/>• Required for branch protection"]
        
        ReleaseJob["release<br/>Job ID: release<br/>Needs: check<br/>Condition: startsWith tag<br/>• Validate version<br/>• uv build<br/>• Publish to PyPI"]
    end
    
    subgraph "External Services"
        PyPI["PyPI<br/>Package Registry"]
    end
    
    PushMain --> LintJob
    PushMain --> TestJob
    PushTag --> LintJob
    PushTag --> TestJob
    PullRequest --> LintJob
    PullRequest --> TestJob
    
    LintJob --> CheckJob
    TestJob --> CoverageJob
    CoverageJob --> CheckJob
    
    CheckJob -->|"Tag push only"| ReleaseJob
    ReleaseJob --> PyPI
```

**Sources**: [.github/workflows/ci.yml:1-129]()

### CI Job Breakdown

#### Lint Job

The lint job validates code quality using pre-commit hooks:

- **Runner**: `ubuntu-latest`
- **Python Version**: 3.12
- **Key Steps**:
  1. Setup uv with cache enabled
  2. Install dependencies: `uv sync --python 3.12 --group lint --all-extras`
  3. Run pre-commit: `pre-commit/action@v3.0.1` with all files
  4. Skip `no-commit-to-branch` check in CI

**Sources**: [.github/workflows/ci.yml:15-33]()

#### Test Job

The test job runs a matrix of tests across Python versions:

- **Strategy**: Matrix across Python 3.8, 3.9, 3.10, 3.11, 3.12, 3.13
- **Key Steps**:
  1. Setup uv with cache
  2. Install all extras: `uv sync --extra all`
  3. Run tests with coverage: `uv run --frozen coverage run -m pytest`
  4. Store coverage artifact per Python version

Each Python version generates a separate coverage file named `coverage/.coverage.${{ runner.os }}-py${{ matrix.python-version }}`.

**Sources**: [.github/workflows/ci.yml:35-69]()

#### Coverage Job

The coverage job aggregates results from all Python versions:

- **Depends On**: `test` job completion
- **Key Steps**:
  1. Download all coverage artifacts with `merge-multiple: true`
  2. Combine coverage files: `uv run --frozen coverage combine coverage`
  3. Enforce threshold: `uv run --frozen coverage report --fail-under 85`

This ensures at least 85% code coverage across all supported Python versions.

**Sources**: [.github/workflows/ci.yml:71-89]()

#### Check Job

The check job serves as a final gate for branch protection:

- **Depends On**: `lint`, `test`, `coverage`
- **Purpose**: Uses `alls-green` action to verify all required jobs passed
- **Always Runs**: Uses `if: always()` to run even if previous jobs fail
- **Branch Protection**: This job is configured as the required status check

This pattern allows a single status check in GitHub branch protection rules instead of maintaining multiple checks.

**Sources**: [.github/workflows/ci.yml:92-100]()

#### Release Job

The release job publishes packages to PyPI:

- **Condition**: Only runs on tag pushes after all checks pass
- **Environment**: `release` with OIDC permissions
- **Key Steps**:
  1. Validate `GITHUB_REF` matches package version in `__init__.py`
  2. Build packages: `uv build`
  3. Publish to PyPI using trusted publishing (no manual credentials)

**Sources**: [.github/workflows/ci.yml:102-129]()

## Coverage Requirements

The project maintains strict coverage standards:

```mermaid
graph TD
    subgraph "Coverage Configuration"
        RunConfig["[tool.coverage.run]<br/>• source = pydantic_extra_types<br/>• branch = true<br/>• context = env variable"]
        
        ReportConfig["[tool.coverage.report]<br/>• precision = 2<br/>• fail_under = 100 (local)<br/>• show_missing = true<br/>• skip_covered = true"]
        
        PathConfig["[tool.coverage.paths]<br/>• Map CI paths to local<br/>• Support Windows/Mac/Linux"]
        
        ExcludeLines["Exclude Lines<br/>• pragma: no cover<br/>• raise NotImplementedError<br/>• if TYPE_CHECKING:<br/>• @overload"]
    end
    
    subgraph "Coverage Targets"
        LocalTarget["Local Development<br/>100% coverage required"]
        CITarget["CI Pipeline<br/>85% coverage required"]
    end
    
    RunConfig --> LocalTarget
    RunConfig --> CITarget
    ReportConfig --> LocalTarget
    PathConfig --> CITarget
    ExcludeLines --> LocalTarget
    ExcludeLines --> CITarget
```

**Sources**: [pyproject.toml:120-142]()

### Coverage Configuration Details

- **Local Development**: Enforces 100% coverage via `fail_under = 100` in `pyproject.toml`
- **CI Pipeline**: Enforces 85% coverage via `--fail-under 85` flag in GitHub Actions
- **Branch Coverage**: Enabled to ensure all code paths are tested
- **Path Mapping**: Normalizes paths across Windows, macOS, and Linux CI runners
- **Exclusions**: Pragmatic exclusions for defensive code, type checking blocks, and overloads

The dual threshold approach allows strict local development while accommodating cross-platform variations in CI.

**Sources**: [pyproject.toml:120-142](), [.github/workflows/ci.yml:89]()

## Dependency Management

The project uses a modular dependency structure:

```mermaid
graph TB
    subgraph "Core Dependencies (Always Installed)"
        Pydantic["pydantic>=2.5.2"]
        TypingExt["typing-extensions"]
    end
    
    subgraph "Optional Dependency Groups"
        All["[all]<br/>Includes all optional deps"]
        Phone["[phonenumbers]<br/>phonenumbers>=8,<10"]
        Country["[pycountry]<br/>pycountry>=23"]
        Semver["[semver]<br/>semver>=3.0.2"]
        ULID["[python_ulid]<br/>python-ulid (version-specific)"]
        Pend["[pendulum]<br/>pendulum>=3.0.0,<4.0.0"]
        Cron["[cron]<br/>cron-converter>=1.2.2"]
    end
    
    subgraph "Development Dependency Groups"
        Dev["[dev] (dependency-groups)<br/>• coverage[toml]>=7.6.1<br/>• pytest>=8.3.2<br/>• pytest-pretty>=1.2.0<br/>• dirty-equals>=0.7.1"]
        
        Lint["[lint] (dependency-groups)<br/>• ruff>=0.7.4<br/>• mypy>=0.910<br/>• annotated-types>=0.7.0<br/>• types-pytz"]
        
        Extra["[extra] (dependency-groups)<br/>Includes dev + lint"]
    end
    
    subgraph "Build System"
        Hatchling["hatchling<br/>Build Backend"]
    end
    
    All --> Phone
    All --> Country
    All --> Semver
    All --> ULID
    All --> Pend
    All --> Cron
    
    Extra --> Dev
    Extra --> Lint
```

**Sources**: [pyproject.toml:42-85]()

### Dependency Group Types

The project uses two dependency systems:

1. **Optional Dependencies** (`[project.optional-dependencies]`): Runtime features users can install
2. **Dependency Groups** (`[dependency-groups]`): Development dependencies managed by uv

This separation ensures:
- End users only install runtime dependencies they need
- Developers get consistent development tooling
- CI can selectively install what each job requires

**Sources**: [pyproject.toml:45-85]()

## Release Process

Releases are fully automated through GitHub Actions:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Repository
    participant CI as GitHub Actions
    participant Check as Version Check
    participant Build as Build Process
    participant PyPI as PyPI Registry
    
    Dev->>Git: Update __init__.py version
    Dev->>Git: git tag v1.2.3
    Dev->>Git: git push --tags
    
    Git->>CI: Trigger release workflow
    CI->>CI: Run lint, test, coverage jobs
    CI->>CI: Run check job (alls-green)
    
    CI->>Check: samuelcolvin/check-python-version@v5
    Check->>Check: Validate GITHUB_REF matches __init__.py
    
    Check-->>CI: Version validated
    CI->>Build: uv build
    Build->>Build: Generate wheel and sdist
    
    Build-->>CI: Build artifacts ready
    CI->>PyPI: pypa/gh-action-pypi-publish
    PyPI->>PyPI: Publish packages (OIDC auth)
    
    PyPI-->>Dev: Package published
```

**Sources**: [.github/workflows/ci.yml:102-129]()

### Release Workflow Steps

1. **Version Update**: Update `__version__` in [pydantic_extra_types/__init__.py]()
2. **Tag Creation**: Create and push a git tag matching the version
3. **CI Validation**: All quality checks must pass (lint, test, coverage, check)
4. **Version Validation**: Action validates tag matches `__init__.py` version
5. **Build**: `uv build` generates wheel and source distribution
6. **Publish**: Trusted publishing (OIDC) uploads to PyPI without manual credentials

The release job only runs when:
- A tag is pushed (format: `refs/tags/*`)
- All quality checks pass (`needs: [check]`)
- The tag matches the package version

**Sources**: [.github/workflows/ci.yml:102-129]()

## Local Testing Workflow

Developers can replicate CI testing locally:

| Scenario | Command | Purpose |
|----------|---------|---------|
| Quick test | `make test` | Run pytest on current Python version |
| Test with coverage | `make testcov` | Run tests, generate coverage report and HTML |
| Multi-version test | `make test-all-python` | Test on Python 3.9-3.13 locally |
| Pre-commit simulation | `pre-commit run --all-files` | Run all pre-commit hooks manually |
| Full CI simulation | `make all` | Run format + lint + testcov |

The `make test-all-python` target creates separate virtual environments for each Python version, runs tests with coverage tracking, then combines and reports the results. This closely mirrors the CI matrix strategy.

**Sources**: [Makefile:32-50]()

## Quality Enforcement Summary

The development workflow enforces quality through multiple layers:

| Layer | Enforcement Point | Tools | Threshold |
|-------|-------------------|-------|-----------|
| Pre-commit | Before each commit | ruff, mypy, standard hooks | Must pass |
| Local Development | On-demand | make targets | 100% coverage |
| CI: Lint | On push/PR | ruff via pre-commit | Must pass |
| CI: Test Matrix | On push/PR | pytest on Python 3.8-3.13 | Must pass |
| CI: Coverage | After tests | coverage.py | ≥85% coverage |
| CI: Check | Branch protection | alls-green gate | All jobs pass |
| Release | On tag push | Version validation, build | All checks + version match |

This multi-layered approach ensures code quality, test coverage, and compatibility across Python versions before any code reaches production.

**Sources**: [.github/workflows/ci.yml:1-129](), [Makefile:1-54](), [.pre-commit-config.yaml:1-34](), [pyproject.toml:93-162]()

---

