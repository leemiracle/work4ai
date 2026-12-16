<!-- source: DeepWiki mcp.deepwiki.com · repo ProjectQ-Framework/ProjectQ · page 7 Build, CI and Release Engineering · fetched 2026-11-22 -->

# Build, CI and Release Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/format.yml](.github/workflows/format.yml)
- [.github/workflows/pull_request.yml](.github/workflows/pull_request.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/tutorials.rst](docs/tutorials.rst)
- [pyproject.toml](pyproject.toml)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page serves as the parent overview for ProjectQ's build infrastructure, packaging configuration, continuous integration (CI) pipelines, code quality tooling, release automation, and documentation generation. ProjectQ combines a Python eDSL and high-performance C++ simulator extensions [docs/tutorials.rst:32-37](), requiring a robust build system and automated testing framework across multiple operating systems and compiler toolchains [.github/workflows/ci.yml:20-34]().

For detailed technical guides, implementation specifics, and configuration files, refer to the child pages:
- [Build System and Packaging](#7.1) — Setup script compilation, pybind11 integration, OpenMP/SIMD detection, and pyproject configuration.
- [Continuous Integration and Code Quality](#7.2) — GitHub Actions matrix workflows, static analysis, formatting checks, pre-commit hooks, and coverage reporting.
- [Release Process and Changelog](#7.3) — Git-flow branching, `cibuildwheel` automation, PyPI publication, and changelog enforcement.
- [Documentation Generation](#7.4) — Sphinx configuration, package description generation, and ReadTheDocs hosting.

---

## 1. Build System and Packaging Overview

ProjectQ's build and packaging logic is rooted in `setup.py` [setup.py:38-54]() and modern Python packaging standards defined in `pyproject.toml` [pyproject.toml:1-10](). The build system manages compiling C++ simulation extensions via pybind11 [setup.py:162-179](), detecting compiler capabilities, and handling optional features (such as `braket`, `azure-quantum`, `revkit`, and `test` dependencies) [pyproject.toml:44-70]().

```mermaid
graph TD
    A["pyproject.toml"] -->|Defines metadata & deps| B["setup.py"]
    B -->|Pybind11Include| C["C++ Simulator Extension"]
    B -->|gen_reqfile command| D["requirements.txt"]
    
    subgraph "Code Entity Space"
        A
        B
        C
        D
    end
    
    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
```

*Figure 1: Relationship between project configuration, setup execution, and extension compilation.*

For detailed information on custom build steps, platform-specific compilation flags, and requirement file generation, see [Build System and Packaging](#7.1).

**Sources:**
- `setup.py` [setup.py:38-179]()
- `pyproject.toml` [pyproject.toml:1-70]()
- `docs/tutorials.rst` [docs/tutorials.rst:32-50]()

---

## 2. Continuous Integration and Code Quality

ProjectQ enforces rigorous automated testing and formatting standards using GitHub Actions workflows and local pre-commit hooks [.pre-commit-config.yaml:1-126](). The CI suite covers multi-platform testing across Linux, macOS, and Windows with multiple Python versions [.github/workflows/ci.yml:20-34](), alongside dedicated static analysis and style checks [.github/workflows/format.yml:20-28]().

```mermaid
graph TD
    PR["Pull Request / Push"] --> CI["ci.yml (Matrix Jobs)"]
    PR --> Format["format.yml (Clang-Tidy)"]
    PR --> Changelog["pull_request.yml (Changelog Enforcer)"]
    
    CI --> Test["Pytest & Coveralls"]
    Format --> Lint["setup.py clang_tidy"]
    Changelog --> Check["CHANGELOG.md verification"]
    
    subgraph "Code Entity Space"
        CI
        Format
        Changelog
    end

    style PR fill:#none,stroke:#333,stroke-width:2px
    style CI fill:#none,stroke:#333,stroke-width:2px
    style Format fill:#none,stroke:#333,stroke-width:2px
    style Changelog fill:#none,stroke:#333,stroke-width:2px
```

*Figure 2: Overview of automated CI validation steps on pull requests and pushes.*

Key quality assurance mechanisms include:
- **Matrix Testing**: Validates Python versions 3.8 through 3.12 across Linux, macOS, and Windows [.github/workflows/ci.yml:20-31]().
- **Clang-Tidy Checks**: Statically analyzes C++ sources under containerized Clang environments [.github/workflows/format.yml:20-28]().
- **Changelog Enforcement**: Verifies that every pull request updates `CHANGELOG.md` unless explicitly exempted [.github/workflows/pull_request.yml:10-21]().
- **Pre-commit Hooks**: Enforces formatting (`black`, `isort`), style (`flake8`, `pylint`), and docstring conventions locally [.pre-commit-config.yaml:47-121]().

For detailed configuration parameters, matrix setups, and linter rules, see [Continuous Integration and Code Quality](#7.2).

**Sources:**
- `.github/workflows/ci.yml` [.github/workflows/ci.yml:1-111]()
- `.github/workflows/format.yml` [.github/workflows/format.yml:1-41]()
- `.github/workflows/pull_request.yml` [.github/workflows/pull_request.yml:1-21]()
- `.pre-commit-config.yaml` [.pre-commit-config.yaml:1-126]()

---

## 3. Release Process and Changelog Automation

Release engineering in ProjectQ relies on `cibuildwheel` for cross-platform binary wheel generation [pyproject.toml:190-207](), setuptools_scm for automated versioning [pyproject.toml:184-189](), and git-flow branching strategies. Releases are triggered upon pushing version tags (e.g., `v*`) or dispatching release workflows.

| Task | Tool / Mechanism | Configuration Source |
| :--- | :--- | :--- |
| Version Management | `setuptools_scm` | `pyproject.toml` [pyproject.toml:184-189]() |
| Wheel Building | `cibuildwheel` | `pyproject.toml` [pyproject.toml:190-207]() |
| Changelog Check | `dangoslen/changelog-enforcer` | `.github/workflows/pull_request.yml` [.github/workflows/pull_request.yml:17-21]() |

For detailed steps on staging releases, publishing to PyPI, and synchronizing development branches, see [Release Process and Changelog](#7.3).

**Sources:**
- `pyproject.toml` [pyproject.toml:184-207]()
- `.github/workflows/pull_request.yml` [.github/workflows/pull_request.yml:1-21]()

---

## 4. Documentation Generation

ProjectQ builds its documentation using Sphinx [pyproject.toml:67-70]() combined with ReadTheDocs integration. Source documents (such as `docs/tutorials.rst` [docs/tutorials.rst:1-300]()) utilize custom package description scripts to extract docstrings and generate API references automatically.

For instructions on configuring Sphinx extensions, building documentation locally, and hosting settings, see [Documentation Generation](#7.4).

**Sources:**
- `pyproject.toml` [pyproject.toml:67-70]()
- `docs/tutorials.rst` [docs/tutorials.rst:1-300]()

---

