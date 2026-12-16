<!-- source: DeepWiki mcp.deepwiki.com · repo cocotb/cocotb · page 9 Development and Contributing · fetched 2026-11-19 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/README.md](docs/README.md)
- [docs/source/contributing.rst](docs/source/contributing.rst)
- [docs/source/contributors.rst](docs/source/contributors.rst)
- [docs/source/maintaining.rst](docs/source/maintaining.rst)
- [noxfile.py](noxfile.py)
- [pyproject.toml](pyproject.toml)
- [src/cocotb/_deprecation.py](src/cocotb/_deprecation.py)
- [uv.lock](uv.lock)

</details>



This page provides an overview of the development and contribution process for cocotb itself. It covers the workflow for contributing code, the tools used to maintain code quality, and the infrastructure for testing and releasing cocotb.

**Scope**: This page focuses on contributing to the core cocotb project. For information about:
- Setting up a development environment, see [Development Setup](#9.1)
- Building C/C++ components, see [Build Pipeline](#9.2)
- Continuous integration details, see [Continuous Integration](#9.3)
- Creating releases, see [Release Process](#9.4)
- Writing testbenches with cocotb, see [Test Definition](#2)
- Using cocotb, see [Overview](#1)

---

## Development Workflow

The cocotb project follows a standard fork-and-pull-request workflow on GitHub. Contributors fork the repository, make changes in their fork, and submit pull requests for review.

### Development Workflow Diagram

```mermaid
graph TB
    FORK["Fork cocotb/cocotb<br/>on GitHub"]
    CLONE["git clone<br/>(your fork)"]
    INSTALL["uv sync --all-groups<br/>Install dev dependencies"]
    HOOKS["pre-commit install<br/>Setup hooks"]
    
    BRANCH["git checkout -b<br/>feature-branch"]
    CODE["Make code changes<br/>(Python, C++, docs)"]
    
    PRECOMMIT["Pre-commit hooks run<br/>ruff, clang-format, mypy"]
    NOX["nox -s dev_test<br/>Run tests locally"]
    
    PUSH["git push origin<br/>feature-branch"]
    PR["Create Pull Request<br/>to cocotb/cocotb"]
    
    CI["GitHub Actions CI<br/>runs test matrix"]
    REVIEW["Maintainer review<br/>and feedback"]
    NEWSFRAG["Add newsfragment<br/>towncrier"]
    
    MERGE["Merge to master"]
    
    FORK --> CLONE
    CLONE --> INSTALL
    INSTALL --> HOOKS
    HOOKS --> BRANCH
    BRANCH --> CODE
    
    CODE --> PRECOMMIT
    PRECOMMIT -->|Fail| CODE
    PRECOMMIT -->|Pass| NOX
    NOX -->|Fail| CODE
    NOX -->|Pass| PUSH
    
    PUSH --> PR
    PR --> CI
    CI --> REVIEW
    REVIEW -->|Changes needed| CODE
    REVIEW -->|Approved| NEWSFRAG
    NEWSFRAG --> MERGE
```

**Sources**: [CONTRIBUTING.md:1-5](), [docs/source/contributing.rst:1-127](), [noxfile.py:131-151]()

### Basic Workflow Steps

| Step | Command/Action | Configuration |
|------|----------------|---------------|
| Fork repository | GitHub web interface | - |
| Clone fork | `git clone https://github.com/YOUR_USERNAME/cocotb.git` | - |
| Install dev dependencies | `uv sync --all-groups` | [pyproject.toml:24-36](), [uv.lock:1-10]() |
| Setup pre-commit | `pre-commit install` | [.pre-commit-config.yaml:1-80]() |
| Create branch | `git checkout -b my-feature` | - |
| Run local tests | `nox -s dev_test` | [noxfile.py:131-151]() |
| Push changes | `git push origin my-feature` | - |
| Create PR | GitHub web interface | - |

**Sources**: [docs/source/contributing.rst:10-127](), [noxfile.py:131-151](), [uv.lock:1-10]()

---

## Code Quality Enforcement

cocotb uses multiple automated tools to enforce code quality standards. These tools run automatically before commits (via pre-commit hooks) and during continuous integration.

### Code Quality Pipeline Diagram

```mermaid
graph LR
    subgraph "Pre-commit Hooks"
        RUFF_LINT["ruff<br/>Python linter"]
        RUFF_FMT["ruff-format<br/>Python formatter"]
        CLANG["clang-format<br/>C++ formatter"]
        TRAIL["trailing-whitespace<br/>cleanup"]
        EOL["mixed-line-ending<br/>enforcement"]
        EOF["end-of-file-fixer"]
        MYPY["mypy<br/>Type checker"]
        SPELL["codespell<br/>Spell checker"]
        UV_LOCK["uv-lock<br/>Lockfile sync"]
    end
    
    COMMIT["git commit"]
    
    COMMIT --> RUFF_LINT
    RUFF_LINT --> RUFF_FMT
    RUFF_FMT --> CLANG
    CLANG --> TRAIL
    TRAIL --> EOL
    EOL --> EOF
    EOF --> SPELL
    SPELL --> MYPY
    MYPY --> UV_LOCK
    
    UV_LOCK -->|All pass| SUCCESS["Commit succeeds"]
    RUFF_LINT -->|Fail| REJECT["Commit rejected"]
    RUFF_FMT -->|Fail| REJECT
    CLANG -->|Fail| REJECT
    MYPY -->|Fail| REJECT
```

**Sources**: [.pre-commit-config.yaml:1-80]()

### Code Quality Tools

| Tool | Purpose | Configuration | Files Checked |
|------|---------|---------------|---------------|
| `ruff` | Python linting | [pyproject.toml:96-150]() | `src/cocotb/`, `src/pygpi/`, `noxfile.py` |
| `ruff-format` | Python formatting | [pyproject.toml:106-107]() | Same as ruff |
| `clang-format` | C++ formatting | [.pre-commit-config.yaml:19-24]() | C/C++ files, excluding vendor headers |
| `mypy` | Python type checking | [.pre-commit-config.yaml:58-71]() | `cocotb`, `pygpi` packages, `noxfile.py` |
| `codespell` | Spell checking | [.pre-commit-config.yaml:51-56]() | All files |
| `uv-lock` | Dependency locking | [.pre-commit-config.yaml:73-76]() | `uv.lock` |

**Sources**: [.pre-commit-config.yaml:1-80](), [pyproject.toml:96-160]()

### Pre-commit Hook Configuration

The pre-commit hooks are defined in [.pre-commit-config.yaml:1-80](). Key hooks include:

- **ruff** (lines 8-15): Runs the linter with `--fix` and `--exit-non-zero-on-fix` to automatically fix issues.
- **ruff-format** (line 17): Formats Python code according to project style.
- **clang-format** (lines 19-24): Formats C/C++ code, excluding vendor headers in `src/cocotb/share/include/`.
- **mypy** (lines 58-71): Type checks Python code with dependencies like `pytest` and `nox`.
- **uv-lock** (lines 73-76): Ensures `uv.lock` is up to date with `pyproject.toml`.

**Sources**: [.pre-commit-config.yaml:1-80]()

---

## Testing Infrastructure

cocotb uses `nox` with the `uv` backend to manage test environments and execute tests across different configurations.

### Nox Sessions Overview

```mermaid
graph TB
    subgraph "Development Sessions"
        DEV_TEST["dev_test<br/>Run all dev tests"]
        DEV_TEST_SIM["dev_test_sim<br/>Simulator-based tests"]
        DEV_TEST_NOSIM["dev_test_nosim<br/>Simulator-agnostic tests"]
        DEV_COV_COMBINE["dev_coverage_combine<br/>Combine coverage"]
    end
    
    subgraph "Documentation Sessions"
        DOCS["docs<br/>Build HTML docs"]
        DOCS_LINK["docs_linkcheck<br/>Check links"]
        DOCS_SPELL["docs_spelling<br/>Spell check"]
    end
    
    DEV_TEST --> DEV_TEST_SIM
    DEV_TEST --> DEV_TEST_NOSIM
    DEV_TEST --> DEV_COV_COMBINE
```

**Sources**: [noxfile.py:1-225](), [docs/README.md:14-17]()

### Test Execution Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Nox as nox (uv backend)
    participant Build as Build System
    participant Pytest as pytest
    participant Sim as Simulator
    participant Cov as coverage
    
    Dev->>Nox: nox -s dev_test
    Nox->>Build: build_cocotb_for_dev_test
    Note over Build: Aggressive CFLAGS/CXXFLAGS<br/>(-Werror, --coverage)
    Build-->>Nox: cocotb installed (non-editable)
    
    Nox->>Pytest: dev_test_nosim
    Pytest-->>Nox: Results
    
    Nox->>Sim: dev_test_sim (make test)
    Sim-->>Nox: Results
    
    Nox->>Cov: dev_coverage_combine
    Cov-->>Dev: Combined .coverage
```

**Sources**: [noxfile.py:99-151]()

### Key Nox Sessions

| Session | Purpose | Coverage | Backend |
|---------|---------|----------|---------|
| `dev_test` | Run all dev tests | Yes | `uv` |
| `dev_test_sim` | Test with simulator | Yes | `uv` |
| `dev_test_nosim` | Test without simulator | Yes | `uv` |
| `docs` | Build documentation | No | `uv` |

**Sources**: [noxfile.py:16-19](), [noxfile.py:131-151]()

### Simulator Support Matrix

The simulator support matrix is defined in [noxfile.py:26-49]():

```python
def simulator_support_matrix() -> list[tuple[str, str, str]]:
    # Returns (simulator, toplevel_lang, gpi_interface)
```

Supported configurations include:
- **Standard**: activehdl, riviera, xcelium, vcs, questa (Verilog/VPI and VHDL/VHPI).
- **Special**: cvc, dsim, ghdl, icarus, nvc, questa (VHDL/FLI), verilator.

**Sources**: [noxfile.py:26-49]()

---

## Build System Architecture

cocotb's build system uses `setuptools` with a `setuptools-git-versioning` plugin. C/C++ extensions are optimized for simulation performance.

### Build Components Diagram

```mermaid
graph TB
    subgraph "Python Layer"
        PYPROJECT["pyproject.toml<br/>Build system config"]
        VERSION["VERSION file<br/>Source of truth"]
    end
    
    subgraph "Build System"
        SETUPTOOLS["setuptools.build_meta"]
        GIT_VER["setuptools-git-versioning"]
    end
    
    subgraph "Native Extensions"
        GPI["GPI Libraries<br/>VPI/VHPI/FLI"]
        PYGPI["PyGPI<br/>Python bridge"]
    end
    
    PYPROJECT --> SETUPTOOLS
    VERSION --> GIT_VER
    GIT_VER --> SETUPTOOLS
    SETUPTOOLS --> GPI
    SETUPTOOLS --> PYGPI
```

**Sources**: [pyproject.toml:1-4]() [pyproject.toml:54-60]()

### Compiler and Optimization Flags

For release builds via `cibuildwheel`, cocotb uses optimized flags (defined in [pyproject.toml:162-187]()):

| Platform | Flags | Purpose |
|----------|-------|---------|
| Linux/macOS | `-O2 -g -flto` | Optimization, Debug info, Link Time Optimization |
| Windows | `/O2 /Z7 /Zo /LTCG` | Optimization, Debug info, Whole Program Optimization |

**Sources**: [pyproject.toml:170-174](), [pyproject.toml:185-186]()

---

## Release Process

cocotb uses `towncrier` for changelog management and `cibuildwheel` for multi-platform binary distribution.

### Changelog Management

Newsfragments are stored in `docs/source/newsfragments` and categorized by type (defined in [pyproject.toml:61-94]()):
- `feature`: New functionality.
- `bugfix`: Bug fixes.
- `doc`: Documentation improvements.
- `removal`: Deprecations and removals.
- `change`: API changes.

**Sources**: [pyproject.toml:61-94]()

### Release Artifacts

| Artifact | Tool | Platform Support |
|----------|------|------------------|
| Binary Wheels | `cibuildwheel` | manylinux_x86_64, win_amd64, macosx_x86_64, macosx_arm64 |
| Source Dist | `setuptools` | Platform independent |

**Sources**: [pyproject.toml:162-168]()

---

## Common Development Tasks

### Running Tests Locally

```bash
# Run the default development test suite
nox

# Run tests for a specific simulator configuration
nox -s dev_test --sim=icarus --toplevel_lang=verilog --gpi_interface=vpi
```

**Sources**: [noxfile.py:19](), [noxfile.py:136-142]()

### Building Documentation

```bash
# Build HTML documentation using Sphinx and Doxygen
nox -e docs

# Check for broken links
nox -e docs_linkcheck
```

**Sources**: [docs/README.md:8-17]()

---

