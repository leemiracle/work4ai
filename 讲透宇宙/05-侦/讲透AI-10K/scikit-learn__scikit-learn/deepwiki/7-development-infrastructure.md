<!-- source: DeepWiki mcp.deepwiki.com · repo scikit-learn/scikit-learn · page 7 Development Infrastructure · fetched 2026-11-19 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/workflows/bot-lint-comment.yml](.github/workflows/bot-lint-comment.yml)
- [.github/workflows/check-changelog.yml](.github/workflows/check-changelog.yml)
- [.github/workflows/check-sdist.yml](.github/workflows/check-sdist.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/cuda-ci.yml](.github/workflows/cuda-ci.yml)
- [.github/workflows/emscripten.yml](.github/workflows/emscripten.yml)
- [.github/workflows/labeler-title-regex.yml](.github/workflows/labeler-title-regex.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/publish_pypi.yml](.github/workflows/publish_pypi.yml)
- [.github/workflows/unit-tests.yml](.github/workflows/unit-tests.yml)
- [.github/workflows/update-lock-files.yml](.github/workflows/update-lock-files.yml)
- [.github/workflows/update_tracking_issue.yml](.github/workflows/update_tracking_issue.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.rst](README.rst)
- [build_tools/circle/build_doc.sh](build_tools/circle/build_doc.sh)
- [build_tools/circle/doc_environment.yml](build_tools/circle/doc_environment.yml)
- [build_tools/circle/doc_min_dependencies_environment.yml](build_tools/circle/doc_min_dependencies_environment.yml)
- [build_tools/update_environments_and_lock_files.py](build_tools/update_environments_and_lock_files.py)
- [doc/Makefile](doc/Makefile)
- [doc/conf.py](doc/conf.py)
- [doc/developers/contributing.rst](doc/developers/contributing.rst)
- [doc/developers/develop.rst](doc/developers/develop.rst)
- [doc/developers/maintainer.rst.template](doc/developers/maintainer.rst.template)
- [doc/developers/tips.rst](doc/developers/tips.rst)
- [doc/install.rst](doc/install.rst)
- [doc/whats_new/_contributors.rst](doc/whats_new/_contributors.rst)
- [maint_tools/bump-dependencies-versions.py](maint_tools/bump-dependencies-versions.py)
- [pyproject.toml](pyproject.toml)
- [sklearn/_min_dependencies.py](sklearn/_min_dependencies.py)

</details>



This page provides an overview of the development infrastructure that supports building, testing, and maintaining scikit-learn. It covers the build system architecture, dependency management with lock files, the CI/CD pipeline (GitHub Actions and Azure Pipelines), and the development workflow tools that ensure code quality and reproducibility.

For specific development setup instructions, see the Contributing guide [doc/developers/contributing.rst](). For details about the build system configuration, see [pyproject.toml]() and [meson.build]() files throughout the codebase.

---

## Overview of Infrastructure Components

The development infrastructure consists of several interconnected systems that work together to support development, testing, and release processes.

```mermaid
graph TB
    subgraph "Developer Environment"
        Fork["Forked Repository"]
        LocalBuild["Local Build<br/>meson-python, Cython"]
        PreCommit["pre-commit hooks<br/>ruff, mypy"]
    end
    
    subgraph "Dependency Management"
        MinDeps["sklearn/_min_dependencies.py"]
        LockFiles["Lock Files<br/>build_tools/github/*.lock"]
        UpdateScript["update_environments_and_lock_files.py"]
    end
    
    subgraph "Build System"
        PyProject["pyproject.toml"]
        Meson["meson.build files"]
        Cython["*.pyx Cython sources"]
        Compilers["C/C++ Compilers<br/>gcc, clang, MSVC"]
    end
    
    subgraph "CI/CD Pipeline"
        GHA["GitHub Actions<br/>unit-tests.yml, wheels.yml"]
        AzurePipelines["azure-pipelines.yml"]
        LintScript["build_tools/linting.sh"]
        TestScript["build_tools/github/test_script.sh"]
    end
    
    subgraph "Testing Framework"
        Pytest["pytest"]
        PytestXdist["pytest-xdist<br/>parallel execution"]
        Coverage["coverage.py / pytest-cov"]
        CheckEstimator["check_estimator tests"]
    end
    
    Fork --> LocalBuild
    LocalBuild --> PreCommit
    
    MinDeps --> UpdateScript
    UpdateScript --> LockFiles
    
    PyProject --> Meson
    Meson --> Cython
    Cython --> Compilers
    
    PreCommit -.push.-> GHA
    GHA --> LintScript
    GHA --> TestScript
    TestScript --> Pytest
    Pytest --> PytestXdist
    Pytest --> Coverage
    Pytest --> CheckEstimator
```

**Sources:** [doc/developers/contributing.rst:1-150](), [pyproject.toml:100-120](), [sklearn/_min_dependencies.py:1-62]()

---

## Build System Architecture

The build system uses `meson-python` as the build backend, replacing legacy setups. Cython is used to compile performance-critical code to C extensions.

### Build Configuration

```mermaid
graph LR
    subgraph "Build Configuration Files"
        PyProject["pyproject.toml<br/>[build-system]"]
        MesonBuild["meson.build<br/>root and subdirectories"]
    end
    
    subgraph "Build Process"
        MesonPython["mesonpy<br/>build backend"]
        Ninja["ninja<br/>build executor"]
    end
    
    subgraph "Compilation"
        CythonComp["Cython compiler<br/>.pyx → .c"]
        CCompiler["C/C++ compiler<br/>.c → .so/.dll"]
    end
    
    subgraph "Output"
        WheelFile["*.whl wheel file"]
        EditableInstall["editable install<br/>pip install -e ."]
    end
    
    PyProject --> MesonPython
    MesonPython --> Ninja
    Ninja --> CythonComp
    CythonComp --> CCompiler
    Ninja --> WheelFile
    Ninja --> EditableInstall
```

**Key Build Files:**
- **[pyproject.toml:100-110]()**: Defines build system requirements (`meson-python`, `Cython`, `numpy`, `scipy`).
- **[sklearn/_min_dependencies.py:10-30]()**: Centralized source of truth for minimum versions of build and runtime dependencies.

For details, see [Build Environments](#7.2).

**Sources:** [pyproject.toml:100-110](), [sklearn/_min_dependencies.py:1-62]()

---

## Dependency Management and Lock Files

Scikit-learn maintains precise dependency configurations using lock files to ensure reproducible builds across platforms (linux-64, win-64, osx-64, linux-aarch64) and numerical backends (MKL, OpenBLAS).

### Lock File System

The `build_tools/update_environments_and_lock_files.py` script generates lock files based on constraints defined in `sklearn/_min_dependencies.py` and `default_package_constraints` [build_tools/update_environments_and_lock_files.py:88-98]().

**Lock File Examples:**
- `build_tools/github/pylatest_conda_forge_mkl_linux-64_conda.lock`: Latest dependencies with Intel MKL.
- `build_tools/github/pymin_conda_forge_openblas_min_dependencies_linux-64_conda.lock`: Testing against minimum supported versions.

For details, see [Installation and Dependency Management](#7.1).

**Sources:** [build_tools/update_environments_and_lock_files.py:1-100](), [sklearn/_min_dependencies.py:22-62]()

---

## CI/CD Pipeline

The CI/CD infrastructure is split between **GitHub Actions** (for unit tests, linting, and wheels) and **Azure Pipelines**.

### GitHub Actions Workflow

The `unit-tests.yml` workflow manages the primary test matrix across Linux, macOS, and Windows [ .github/workflows/unit-tests.yml:113-190]().

- **Linting**: Runs `ruff`, `mypy`, and `cython-lint` via `build_tools/linting.sh` [ .github/workflows/unit-tests.yml:26-42]().
- **Wheel Building**: Nightly and release builds for multiple Python versions (3.11 to 3.14) and architectures (x86_64, aarch64, arm64) [ .github/workflows/wheels.yml:46-173]().
- **Commit Markers**: CI behavior can be controlled via commit messages, such as `[all random seeds]` to run tests with exhaustive seeding [ .github/workflows/unit-tests.yml:72-108]().

For details, see [CI/CD Pipeline](#7.3).

**Sources:** [ .github/workflows/unit-tests.yml:1-150](), [ .github/workflows/wheels.yml:1-173]()

---

## Testing Infrastructure

The testing system uses `pytest` with parallel execution via `pytest-xdist`.

### Test Execution Flow

```mermaid
graph TB
    subgraph "Test Configuration"
        PytestIni["pyproject.toml<br/>[tool.pytest.ini_options]"]
        TestEnv["Environment Variables<br/>SKLEARN_SEED"]
    end
    
    subgraph "Test Runner"
        Pytest["pytest"]
        PytestXdist["pytest-xdist"]
    end
    
    subgraph "Test Types"
        UnitTests["Unit Tests<br/>sklearn/*/tests/"]
        CommonTests["Common Tests<br/>check_estimator"]
        DocTests["Doctests<br/>--doctest-modules"]
    end
    
    PytestIni --> Pytest
    Pytest --> UnitTests
    Pytest --> CommonTests
    Pytest --> DocTests
```

**Key Features:**
- **API Compliance**: `check_estimator` validates that estimators follow scikit-learn conventions [doc/developers/develop.rst:88-100]().
- **Global Seeding**: Controlled via `SKLEARN_SEED` environment variable [README.rst:148-150]().
- **Parallel Safety**: Certain fixtures are marked as `thread_unsafe_fixtures` to prevent race conditions during parallel execution [pyproject.toml:120-125]().

For details, see [Testing Infrastructure](#7.4).

**Sources:** [pyproject.toml:112-132](), [README.rst:140-150]()

---

## Documentation System

The documentation is built using **Sphinx** and **sphinx-gallery**.

- **Sphinx Extensions**: Uses `numpydoc` for docstring formatting and `sphinx-gallery` for generating the example gallery [doc/conf.py:56-78]().
- **Build Logic**: `build_tools/circle/build_doc.sh` determines if a full build or "quick" build (skipping examples) is needed based on changed files and commit markers like `[doc quick]` [build_tools/circle/build_doc.sh:46-70]().

For details, see [Documentation System](#7.6).

**Sources:** [doc/conf.py:1-100](), [build_tools/circle/build_doc.sh:1-100]()

---

## Development Workflow

The project follows a standard GitHub fork-and-pull-request model with strict quality requirements.

- **Pre-commit Hooks**: Enforce linting (ruff) and type checking (mypy) locally before submission [pyproject.toml:134-160]().
- **Code Review**: All PRs require manual review by maintainers; AI-generated PRs are explicitly discouraged [doc/developers/contributing.rst:10-23]().

For details, see [Development Workflow & Contributing](#7.5).

**Sources:** [doc/developers/contributing.rst:1-85](), [pyproject.toml:134-160]()

---

