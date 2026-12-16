<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pytest-examples · page 4 Development · fetched 2026-11-25 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a high-level overview of the development environment, project structure, and contribution workflows for `pytest-examples`. It introduces the foundational tools, project layout, and links to specialized child pages for deep dives into testing, continuous integration, and packaging.

For detailed information, see:
- Testing infrastructure and test suites: see [Testing](#4.1)
- Continuous integration, pre-commit hooks, and releases: see [CI/CD Pipeline](#4.2)
- Dependency management, pyproject.toml, and build system: see [Dependencies and Build](#4.3)

---

## Purpose and Scope

This document serves as an entry point for contributors working on `pytest-examples`. It covers the high-level project layout, development environment bootstrap using `uv`, common developer tasks (`format`, `lint`, `test`), and pointers to comprehensive subsystem documentation.

Sources: [pyproject.toml:1-102](), [Makefile:1-48]()

---

## Project Structure

The repository follows a standard Python project layout, separating source code under `pytest_examples/`, tests under `tests/`, and build/tool configurations at the root level.

**Repository Architecture**

```mermaid
graph TB
    ROOT["Repository Root"]
    
    ROOT --> SRC["pytest_examples/<br/>(Source Package)"]
    ROOT --> TESTS["tests/<br/>(Test Suite)"]
    ROOT --> EXAMPLE["example/<br/>(Example Usage)"]
    ROOT --> CONFIG["Configuration Files"]
    
    SRC --> FIND["find_examples.py"]
    SRC --> EVAL["eval_example.py"]
    SRC --> LINT["lint.py"]
    SRC --> RUN["run_code.py"]
    SRC --> MOD["modify_files.py"]
    SRC --> CONF["config.py"]
    
    TESTS --> UNIT["test_*.py<br/>(Unit Tests)"]
    TESTS --> CASES["cases_update/<br/>(Test Fixtures)"]
    
    CONFIG --> PYPROJ["pyproject.toml"]
    CONFIG --> MAKE["Makefile"]
    CONFIG --> PRE[".pre-commit-config.yaml"]
```

Sources: [pyproject.toml:1-102](), [Makefile:1-48]()

---

## Development Environment Setup

Development relies on `uv` for fast virtual environment management and dependency locking. The `Makefile` exposes standardized targets for setting up the environment, formatting, linting, and testing [Makefile:1-48]().

**Development Workflow**

```mermaid
flowchart LR
    CLONE["git clone"] --> INSTALL["make install"]
    INSTALL --> BRANCH["git checkout -b feature"]
    
    subgraph WORK["Development Cycle"]
        EDIT["Edit Code"] --> FORMAT["make format"]
        FORMAT --> LINT["make lint"]
        LINT --> TYPE["make typecheck"]
        TYPE --> TEST["make test"]
    end
    
    BRANCH --> WORK
    WORK --> PUSH["git push / PR"]
    
    INSTALL -.syncs dependencies via.-> UV["uv"]
    INSTALL -.installs.-> HOOKS["pre-commit"]
```

To initialize your workspace, run:
```bash
make install
```
This target verifies the `uv` toolchain, syncs project dependencies using the frozen lockfile configuration, and installs local git hooks [Makefile:8-11]().

Sources: [Makefile:1-48]()

---

## Testing

The project uses `pytest` alongside custom integration and meta-testing strategies to validate docstring and markdown examples across multiple Python versions (3.10 through 3.14) [pyproject.toml:21-25,36,48-51]().

For details on unit tests, integration tests, fixture organization in `tests/cases_update/`, and testing strategies, see [Testing](#4.1).

Sources: [pyproject.toml:48-51](), [Makefile:27-39]()

---

## CI/CD Pipeline

Continuous integration is managed via GitHub Actions workflows [ .github/workflows/ci.yml:1-122]() to enforce code quality, run test matrices across supported Python versions, measure code coverage thresholds, and automate PyPI releases. Pre-commit hooks are also integrated to catch issues locally before code is committed.

For details on the CI jobs, pre-commit configuration, coverage requirements, and release workflows, see [CI/CD Pipeline](#4.2).

Sources: [.github/workflows/ci.yml:1-121]()

---

## Dependencies and Build

The package specifies minimal core runtime dependencies (`pytest>=7`, `black>=23`, `ruff>=0.5.0`) in `pyproject.toml` [pyproject.toml:36]() and builds using the `hatchling` backend [pyproject.toml:2-3](). Dependency management is handled entirely via `uv` [Makefile:5-11]().

For details on package dependencies, `pyproject.toml` configuration, build system internals, and distribution packaging, see [Dependencies and Build](#4.3).

Sources: [pyproject.toml:1-46](), [Makefile:5-11]()

---

