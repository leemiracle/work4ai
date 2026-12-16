<!-- source: DeepWiki mcp.deepwiki.com · repo bokeh/bokeh · page 7 Project Configuration · fetched 2026-11-19 -->

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conda/environment-release-build.yml](conda/environment-release-build.yml)
- [conda/environment-test-3.10.yml](conda/environment-test-3.10.yml)
- [conda/environment-test-3.11.yml](conda/environment-test-3.11.yml)
- [conda/environment-test-3.12.yml](conda/environment-test-3.12.yml)
- [conda/environment-test-3.13.yml](conda/environment-test-3.13.yml)
- [conda/environment-test-3.14.yml](conda/environment-test-3.14.yml)
- [conda/environment-test-core.yml](conda/environment-test-core.yml)
- [conda/environment-test-downstream.yml](conda/environment-test-downstream.yml)
- [conda/environment-test-minimal-deps.yml](conda/environment-test-minimal-deps.yml)
- [pyproject.toml](pyproject.toml)
- [src/bokeh/server/util.py](src/bokeh/server/util.py)
- [src/bokeh/server/views/ws.py](src/bokeh/server/views/ws.py)
- [tests/unit/bokeh/server/test_util.py](tests/unit/bokeh/server/test_util.py)
- [tests/unit/bokeh/server/views/test_ws.py](tests/unit/bokeh/server/views/test_ws.py)

</details>



This document describes the configuration files that define the Bokeh project's metadata, build requirements, development environments, and code quality tools. These configurations centralize settings used by the build system, testing infrastructure, and CI/CD workflows.

For information about the build system that consumes these configurations, see [Build Integration](#4). For details on how CI/CD workflows use these settings, see [CI/CD and Deployment](#5). For developer setup procedures, see [Setup and Development](#1.2).

## Overview

Bokeh's project configuration is distributed across several files:

- **`pyproject.toml`**: Main Python project metadata and tool configuration (PEP 621 compliant)
- **`conda/*.yml`**: Environment specifications for different testing and build scenarios
- **`.pre-commit-config.yaml`**: Pre-commit hook definitions for code quality checks
- **`conda/recipe/meta.yaml`**: Conda package recipe for distribution

## pyproject.toml Structure

The `pyproject.toml` file serves as the central configuration for the Python project, defining build system requirements, project metadata, dependencies, and tool settings.

### High-Level Organization

```mermaid
graph TB
    PYPROJECT["pyproject.toml"]
    
    subgraph "Build Configuration"
        BUILD["[build-system]"]
        VERSIONING["[tool.setuptools-git-versioning]"]
        PACKAGES["[tool.setuptools.packages.find]"]
    end
    
    subgraph "Project Metadata"
        PROJECT["[project]"]
        DEPS["dependencies"]
        URLS["urls"]
        SCRIPTS["scripts"]
    end
    
    subgraph "Testing Tools"
        PYTEST["[tool.pytest.ini_options]"]
        COVERAGE["[tool.coverage.*]"]
    end
    
    subgraph "Type Checking"
        MYPY["[tool.mypy]"]
        MYPY_OVER["[[tool.mypy.overrides]]"]
    end
    
    subgraph "Linting"
        RUFF["[tool.ruff]"]
        RUFF_LINT["lint.select / lint.ignore"]
    end
    
    PYPROJECT --> BUILD
    PYPROJECT --> PROJECT
    PYPROJECT --> PYTEST
    PYPROJECT --> MYPY
    PYPROJECT --> RUFF
    PYPROJECT --> COVERAGE
    
    BUILD --> VERSIONING
    BUILD --> PACKAGES
    PROJECT --> DEPS
    PROJECT --> URLS
    PROJECT --> SCRIPTS
    MYPY --> MYPY_OVER
    RUFF --> RUFF_LINT
```

**Sources:** [pyproject.toml:1-180]()

### Build System Configuration

The `[build-system]` section defines the build backend and dependencies:

[pyproject.toml:1-3]()

| Setting | Value | Purpose |
|---------|-------|---------|
| `requires` | `setuptools>=77, setuptools-git-versioning, colorama` | Build-time dependencies |
| `build-backend` | `setuptools.build_meta` | PEP 517 build backend |

The `setuptools-git-versioning` plugin automatically generates version numbers from git tags:

[pyproject.toml:70-73]()

| Setting | Template | Description |
|---------|----------|-------------|
| `dev_template` | `{tag}+{ccount}.g{sha}` | Development version format |
| `dirty_template` | `{tag}+{ccount}.g{sha}.dirty` | Dirty working tree format |

**Sources:** [pyproject.toml:1-73]()

### Project Metadata

The `[project]` section defines core metadata:

[pyproject.toml:5-57]()

**Key fields:**

| Field | Value | Notes |
|-------|-------|-------|
| `name` | `"bokeh"` | Package name |
| `requires-python` | `">=3.10"` | Minimum Python version |
| `dynamic` | `["version"]` | Version determined by git |
| `license` | `"BSD-3-Clause"` | License identifier |

**Runtime dependencies** include:

[pyproject.toml:11-22]()

```
Jinja2 >=2.9
contourpy >=1.2
narwhals>=1.13
numpy >=1.16
packaging >=16.8
pandas >=1.2
pillow >=7.1.0
PyYAML >=3.10
tornado >=6.2; sys_platform != 'emscripten'
xyzservices >=2021.09.1
```

**Entry points** define the command-line interface:

[pyproject.toml:64-65]()

The `bokeh` command maps to `bokeh.__main__:main`.

**Sources:** [pyproject.toml:5-65]()

### pytest Configuration

The `[tool.pytest.ini_options]` section configures test execution:

[pyproject.toml:75-113]()

**Key settings:**

| Setting | Value | Purpose |
|---------|-------|---------|
| `timeout` | `300` | Test timeout in seconds |
| `asyncio_mode` | `"strict"` | Asyncio test mode |
| `norecursedirs` | `"build _build node_modules tests/support"` | Directories to skip |
| `python_files` | `"*_tests.py *_test.py test_*.py"` | Test file patterns |

**Custom markers:**

[pyproject.toml:80-83]()

- `sampledata`: Tests requiring `bokeh.sampledata`
- `selenium`: Tests requiring Selenium browser automation

**Filter warnings:** The configuration includes extensive warning filters to suppress known deprecations from third-party libraries and expected warnings in test scenarios.

**Sources:** [pyproject.toml:75-113]()

### mypy Configuration

The `[tool.mypy]` section configures static type checking:

[pyproject.toml:119-136]()

**Core settings:**

| Setting | Value | Purpose |
|---------|-------|---------|
| `python_version` | `"3.13"` | Target Python version |
| `mypy_path` | `"src/typings/"` | Custom type stubs location |
| `files` | `["src/typings", "src/bokeh", "release", "tests"]` | Paths to check |
| `strict` | `true` | Enable all strict checks |

**Overrides:** The configuration includes module-specific overrides to incrementally enable type checking:

[pyproject.toml:182-279]()

Most modules initially have `ignore_errors = true`, with specific modules explicitly enabled for type checking, including:
- `bokeh.colors.*`
- `bokeh.command.*`
- `bokeh.core.property.*` (many submodules)
- `bokeh.document.*`
- `bokeh.util.*`
- Selected test modules

**Sources:** [pyproject.toml:119-279]()

### ruff Configuration

The `[tool.ruff]` section configures the Ruff linter:

[pyproject.toml:143-179]()

**Basic settings:**

| Setting | Value | Purpose |
|---------|-------|---------|
| `line-length` | `165` | Maximum line length |
| `target-version` | `"py310"` | Target Python version |

**Lint rules enabled:**

[pyproject.toml:150]()

```
["B", "COM", "E", "F", "NPY", "RUF", "TID", "UP", "W"]
```

These correspond to:
- `B`: flake8-bugbear
- `COM`: flake8-commas
- `E`: pycodestyle errors
- `F`: Pyflakes
- `NPY`: NumPy-specific rules
- `RUF`: Ruff-specific rules
- `TID`: flake8-tidy-imports
- `UP`: pyupgrade
- `W`: pycodestyle warnings

**Ignored rules:** Specific rules are disabled to accommodate existing code style:

[pyproject.toml:151-177]()

Notable exceptions include `B006` (mutable argument defaults), `E731` (lambda assignments), and `RUF012` (mutable class attributes).

**Sources:** [pyproject.toml:143-179]()

### coverage Configuration

Code coverage configuration appears in two sections:

[pyproject.toml:115-117]()

```toml
[tool.coverage.run]
source = ["src/bokeh"]
omit = ["*/sampledata/*", "*/sphinxext/*", "*/tmp/tmp*.py"]
```

[pyproject.toml:137-141]()

```toml
[tool.coverage.report]
exclude_also = [
    "if TYPE_CHECKING:",
    "@overload",
]
```

These settings ensure coverage measurement focuses on core library code while excluding type checking blocks and overload definitions.

**Sources:** [pyproject.toml:115-141]()

## Conda Environment Files

Bokeh maintains multiple conda environment specifications to support different testing scenarios, Python versions, and build/release workflows.

### Environment File Structure

```mermaid
graph TB
    subgraph "Test Environments - Python Versions"
        TEST310["environment-test-3.10.yml"]
        TEST311["environment-test-3.11.yml"]
        TEST312["environment-test-3.12.yml"]
        TEST313["environment-test-3.13.yml"]
    end
    
    subgraph "Special Test Environments"
        MINIMAL["environment-test-minimal-deps.yml"]
        DOWNSTREAM["environment-test-downstream.yml"]
    end
    
    subgraph "Build and Release"
        BUILD["environment-build.yml"]
        REL_BUILD["environment-release-build.yml"]
        REL_DEPLOY["environment-release-deploy.yml"]
    end
    
    subgraph "Dependency Categories"
        RUNTIME["Runtime Dependencies"]
        TESTS["Test Tools"]
        EXAMPLES["Example Dependencies"]
        DOCS["Documentation Tools"]
        BUILD_TOOLS["Build Tools"]
    end
    
    TEST310 --> RUNTIME
    TEST310 --> TESTS
    TEST310 --> EXAMPLES
    TEST310 --> DOCS
    
    TEST311 --> RUNTIME
    TEST311 --> TESTS
    TEST311 --> EXAMPLES
    TEST311 --> DOCS
    
    TEST312 --> RUNTIME
    TEST312 --> TESTS
    TEST312 --> EXAMPLES
    TEST312 --> DOCS
    
    TEST313 --> RUNTIME
    TEST313 --> TESTS
    
    MINIMAL --> RUNTIME
    MINIMAL --> TESTS
    
    DOWNSTREAM --> RUNTIME
    DOWNSTREAM --> TESTS
    
    BUILD --> BUILD_TOOLS
    REL_BUILD --> BUILD_TOOLS
    REL_BUILD --> DOCS
    REL_DEPLOY --> BUILD_TOOLS
```

**Sources:** [conda/environment-test-3.10.yml:1-90](), [conda/environment-test-3.11.yml:1-90](), [conda/environment-test-3.12.yml:1-92](), [conda/environment-test-3.13.yml:1-93](), [conda/environment-test-minimal-deps.yml:1-75](), [conda/environment-test-downstream.yml:1-24](), [conda/environment-build.yml:1-15](), [conda/environment-release-build.yml:1-46](), [conda/environment-release-deploy.yml:1-16]()

### Standard Test Environments

The four main test environment files (`environment-test-3.10.yml` through `environment-test-3.13.yml`) share a common structure with version-specific variations:

[conda/environment-test-3.10.yml:1-90]()

**Common dependency categories:**

| Category | Key Packages | Purpose |
|----------|-------------|---------|
| **Runtime** | `numpy`, `pandas`, `jinja2`, `tornado`, `narwhals` | Core library dependencies |
| **Tests** | `pytest`, `selenium`, `firefox`, `geckodriver` | Test execution and browser automation |
| **Examples** | `flask`, `scikit-learn`, `sympy` | Running example code |
| **Documentation** | `sphinx`, `pydata_sphinx_theme` | Building documentation |

**Version-specific notes:**

- **Python 3.13** ([conda/environment-test-3.13.yml:1-93]()): Uses `conda-forge/label/python_rc` channel and omits packages not yet available (`channels`, `nbconvert`, `h5py`, `notebook`)
- **Python 3.12** ([conda/environment-test-3.12.yml:1-92]()): Some packages like `squarify` installed via pip instead of conda
- **Python 3.10-3.11** ([conda/environment-test-3.10.yml:1-90](), [conda/environment-test-3.11.yml:1-90]()): Full package availability

**Node.js version:** All test environments pin Node.js to version 20:

```yaml
- nodejs 20.*
```

This ensures consistent BokehJS compilation across environments.

**Sources:** [conda/environment-test-3.10.yml:1-90](), [conda/environment-test-3.11.yml:1-90](), [conda/environment-test-3.12.yml:1-92](), [conda/environment-test-3.13.yml:1-93]()

### Minimal Dependencies Environment

The `environment-test-minimal-deps.yml` file tests compatibility with minimum supported dependency versions:

[conda/environment-test-minimal-deps.yml:1-75]()

**Key constraints:**

| Package | Constraint | Purpose |
|---------|-----------|---------|
| `narwhals` | `<1.14` | Test lower bound compatibility |
| `numpy` | `<1.25` | Test lower bound compatibility |
| `pandas` | `1*,>=1.2` | Pin to pandas 1.x series |
| `tornado` | `6.2.*` | Pin to specific version |

This environment omits optional dependencies like `networkx`, `scipy`, and `bokeh_sampledata` to verify the library works with minimal requirements.

**Sources:** [conda/environment-test-minimal-deps.yml:1-75]()

### Downstream Testing Environment

The `environment-test-downstream.yml` file defines a lightweight environment for testing downstream compatibility:

[conda/environment-test-downstream.yml:1-24]()

This minimal environment includes only runtime dependencies and pytest, enabling fast validation that API changes don't break downstream consumers.

**Sources:** [conda/environment-test-downstream.yml:1-24]()

### Build Environments

Three specialized environments support building and releasing:

**`environment-build.yml`**: Basic build environment

[conda/environment-build.yml:1-15]()

Contains `conda-build`, `setuptools`, `nodejs`, and `ripgrep` for package building.

**`environment-release-build.yml`**: Full release build environment

[conda/environment-release-build.yml:1-46]()

Extends the basic build environment with documentation dependencies (`sphinx`, `bokeh_sampledata`) and example dependencies needed for building release documentation.

**`environment-release-deploy.yml`**: Deployment environment

[conda/environment-release-deploy.yml:1-16]()

Contains `anaconda-client`, `twine`, and `boto3` for uploading packages to PyPI, Anaconda Cloud, and CDN.

**Sources:** [conda/environment-build.yml:1-15](), [conda/environment-release-build.yml:1-46](), [conda/environment-release-deploy.yml:1-16]()

## Pre-commit Configuration

The `.pre-commit-config.yaml` file defines automated code quality checks that run before commits are pushed to the repository.

### Hook Execution Flow

```mermaid
graph LR
    DEVELOPER["Developer runs<br/>git push"]
    
    subgraph "Pre-commit Framework"
        RUFF_PRE["ruff<br/>(pre-commit stage)"]
        VALIDATE["validate-pyproject"]
        CHECK_YAML["check-yaml"]
        CHECK_JSON["check-json"]
    end
    
    subgraph "Local Hooks (conda)"
        CODE_QUAL["run-code-quality<br/>tests/codebase/test_code_quality.py"]
        ESLINT["run-eslint<br/>tests/codebase/test_eslint.py"]
        ISORT["run-isort<br/>tests/codebase/test_isort.py"]
        RUFF_CHECK["run-ruff<br/>tests/codebase/test_ruff.py"]
        VERMIN["run-vermin<br/>tests/codebase/test_vermin.py"]
        LICENSE["validate-license<br/>tests/codebase/test_license.py"]
        EXCLUSIONS["check-exclusions<br/>tests/codebase -k test_no"]
        OPTIMIZED["check-optimized<br/>test_python_execution_with_OO.py"]
        WINDOWS["check-windows-filenames<br/>test_windows_reserved_filenames.py"]
        PROTECT["protect-branches<br/>scripts/hooks/protect_branches.py"]
    end
    
    DEVELOPER --> RUFF_PRE
    RUFF_PRE --> VALIDATE
    VALIDATE --> CHECK_YAML
    CHECK_YAML --> CHECK_JSON
    CHECK_JSON --> CODE_QUAL
    CODE_QUAL --> ESLINT
    ESLINT --> ISORT
    ISORT --> RUFF_CHECK
    RUFF_CHECK --> VERMIN
    VERMIN --> LICENSE
    LICENSE --> EXCLUSIONS
    EXCLUSIONS --> OPTIMIZED
    OPTIMIZED --> WINDOWS
    WINDOWS --> PROTECT
    
    PROTECT --> SUCCESS["Push allowed"]
```

**Sources:** [.pre-commit-config.yaml:1-90]()

### Hook Configuration

The configuration uses `default_stages: [pre-push]` to run checks before pushing rather than before each commit:

[.pre-commit-config.yaml:5]()

**External hooks:**

[.pre-commit-config.yaml:8-27]()

| Hook | Repository | Purpose |
|------|-----------|---------|
| `ruff` | `astral-sh/ruff-pre-commit` | Fast Python linting (runs at pre-commit stage) |
| `validate-pyproject` | `abravalheri/validate-pyproject` | Validates `pyproject.toml` structure |
| `check-yaml` | `pre-commit/pre-commit-hooks` | YAML syntax validation |
| `check-json` | `pre-commit/pre-commit-hooks` | JSON syntax validation |

**Local hooks:** These hooks run pytest tests from the codebase test suite:

[.pre-commit-config.yaml:29-90]()

| Hook ID | Entry Point | Purpose |
|---------|-------------|---------|
| `run-code-quality` | `pytest tests/codebase/test_code_quality.py` | General code quality checks |
| `run-eslint` | `pytest tests/codebase/test_eslint.py` | JavaScript/TypeScript linting |
| `run-isort` | `pytest tests/codebase/test_isort.py` | Import sorting verification |
| `run-ruff` | `pytest tests/codebase/test_ruff.py` | Ruff configuration validation |
| `run-vermin` | `pytest tests/codebase/test_vermin.py` | Python version compatibility check |
| `validate-license` | `pytest tests/codebase/test_license.py` | License header validation |
| `check-exclusions` | `pytest tests/codebase -k test_no` | Package exclusion verification |
| `check-optimized` | `pytest tests/codebase/test_python_execution_with_OO.py` | Python -OO mode compatibility |
| `check-windows-filenames` | `pytest tests/codebase/test_windows_reserved_filenames.py` | Windows filename validation |
| `protect-branches` | `python scripts/hooks/protect_branches.py` | Branch protection |

All local hooks use `language: conda` to run in the project's conda environment and `pass_filenames: false` since they operate on the entire codebase.

**Sources:** [.pre-commit-config.yaml:1-90]()

## Conda Package Recipe

The `conda/recipe/meta.yaml` file defines the conda package structure:

[conda/recipe/meta.yaml:1-52]()

### Recipe Structure

```mermaid
graph TB
    META["meta.yaml"]
    
    subgraph "Dynamic Loading"
        LOAD["load_file_data<br/>'../../pyproject.toml'"]
    end
    
    subgraph "Package Definition"
        PKG_NAME["package.name: bokeh"]
        PKG_VER["package.version: {{ VERSION }}"]
    end
    
    subgraph "Source"
        SOURCE["url: ../../dist/bokeh-{{ VERSION }}-py3-none-any.whl"]
    end
    
    subgraph "Build"
        NOARCH["noarch: python"]
        SCRIPT["script: pip install wheel"]
        ENTRY["entry_points: bokeh command"]
    end
    
    subgraph "Requirements"
        BUILD_REQ["build: jinja2, setuptools, etc."]
        HOST_REQ["host: python >=3.10"]
        RUN_REQ["run: dependencies from pyproject.toml"]
    end
    
    subgraph "Metadata"
        LICENSE["license: BSD-3-Clause"]
        URLS["home/doc/dev URLs"]
    end
    
    META --> LOAD
    LOAD --> PKG_NAME
    LOAD --> PKG_VER
    
    META --> SOURCE
    META --> NOARCH
    META --> SCRIPT
    META --> ENTRY
    META --> BUILD_REQ
    META --> HOST_REQ
    META --> RUN_REQ
    META --> LICENSE
    META --> URLS
    
    LOAD -.->|"data['project']['dependencies']"| RUN_REQ
```

**Sources:** [conda/recipe/meta.yaml:1-52]()

### Key Features

**Dynamic data loading:**

[conda/recipe/meta.yaml:1]()

The recipe loads `pyproject.toml` at build time using Jinja2 templating to extract dependencies and metadata.

**Version injection:**

[conda/recipe/meta.yaml:5]()

The `VERSION` environment variable is set by the build workflow and injected into the recipe.

**Noarch build:**

[conda/recipe/meta.yaml:11]()

The package is marked as `noarch: python`, meaning it's platform-independent (pure Python with bundled JavaScript).

**Dependency extraction:**

[conda/recipe/meta.yaml:41-43]()

```yaml
{% for dep in data['project']['dependencies'] %}
- {{ dep.lower().split(";")[0] }}
{% endfor %}
```

Runtime dependencies are automatically extracted from `pyproject.toml`, with environment markers (`;`) stripped for conda compatibility.

**Sources:** [conda/recipe/meta.yaml:1-52]()

## Integration with Build and CI/CD

The configuration files work together to support the complete development lifecycle:

```mermaid
graph TB
    subgraph "Developer Workstation"
        DEV["Developer"]
        GIT["git push"]
    end
    
    subgraph "Pre-commit Hooks"
        HOOKS[".pre-commit-config.yaml"]
        CHECKS["Code quality checks"]
    end
    
    subgraph "Configuration Sources"
        PYPROJECT["pyproject.toml"]
        CONDA_TEST["conda/environment-test-*.yml"]
        CONDA_BUILD["conda/environment-release-build.yml"]
        RECIPE["conda/recipe/meta.yaml"]
    end
    
    subgraph "Build System"
        SETUPPY["setup.py"]
        NODE_BUILD["node make build"]
        PIP_BUILD["python -m build"]
    end
    
    subgraph "Testing"
        PYTEST["pytest"]
        MYPY["mypy"]
        RUFF["ruff"]
    end
    
    subgraph "CI Workflows"
        GH_CI["GitHub Actions<br/>bokeh-ci.yml"]
        GH_JS["GitHub Actions<br/>bokehjs-ci.yml"]
    end
    
    subgraph "Release"
        CONDA_BUILD_PKG["conda-build"]
        PYPI["PyPI"]
        ANACONDA["Anaconda Cloud"]
    end
    
    DEV --> GIT
    GIT --> HOOKS
    HOOKS --> CHECKS
    
    CHECKS --> GH_CI
    CHECKS --> GH_JS
    
    PYPROJECT --> SETUPPY
    PYPROJECT --> PYTEST
    PYPROJECT --> MYPY
    PYPROJECT --> RUFF
    
    CONDA_TEST --> GH_CI
    CONDA_TEST --> GH_JS
    
    PYPROJECT --> SETUPPY
    SETUPPY --> NODE_BUILD
    NODE_BUILD --> PIP_BUILD
    
    GH_CI --> PYTEST
    GH_CI --> MYPY
    GH_CI --> RUFF
    
    CONDA_BUILD --> CONDA_BUILD_PKG
    RECIPE --> CONDA_BUILD_PKG
    PYPROJECT --> RECIPE
    
    PIP_BUILD --> PYPI
    CONDA_BUILD_PKG --> ANACONDA
```

**Sources:** [pyproject.toml:1-180](), [.pre-commit-config.yaml:1-90](), [conda/environment-test-3.10.yml:1-90](), [conda/environment-release-build.yml:1-46](), [conda/recipe/meta.yaml:1-52]()

### Configuration Flow

1. **Development**: Developers work in conda environments defined by `environment-test-*.yml` files
2. **Pre-commit**: Before pushing, `.pre-commit-config.yaml` runs quality checks that read configuration from `pyproject.toml`
3. **CI Testing**: GitHub Actions workflows create conda environments and run tests using `pytest`, `mypy`, and `ruff` settings from `pyproject.toml`
4. **Building**: `setup.py` reads metadata from `pyproject.toml` to build the Python package
5. **Release**: `conda/recipe/meta.yaml` loads `pyproject.toml` to generate conda packages

This centralized configuration approach ensures consistency across all development, testing, and release processes.