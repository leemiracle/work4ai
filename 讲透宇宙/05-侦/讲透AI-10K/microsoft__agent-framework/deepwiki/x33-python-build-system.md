<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page Python Build System · fetched 2026-11-19 -->

# Python Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-dependency-bounds.yml](.github/workflows/python-dependency-bounds.yml)
- [.github/workflows/python-dependency-maintenance.yml](.github/workflows/python-dependency-maintenance.yml)
- [python/.github/skills/agent-framework-py-release/SKILL.md](python/.github/skills/agent-framework-py-release/SKILL.md)
- [python/CHANGELOG.md](python/CHANGELOG.md)
- [python/packages/a2a/pyproject.toml](python/packages/a2a/pyproject.toml)
- [python/packages/ag-ui/pyproject.toml](python/packages/ag-ui/pyproject.toml)
- [python/packages/anthropic/pyproject.toml](python/packages/anthropic/pyproject.toml)
- [python/packages/copilotstudio/pyproject.toml](python/packages/copilotstudio/pyproject.toml)
- [python/packages/core/pyproject.toml](python/packages/core/pyproject.toml)
- [python/packages/devui/pyproject.toml](python/packages/devui/pyproject.toml)
- [python/packages/lab/pyproject.toml](python/packages/lab/pyproject.toml)
- [python/packages/mem0/pyproject.toml](python/packages/mem0/pyproject.toml)
- [python/packages/purview/pyproject.toml](python/packages/purview/pyproject.toml)
- [python/packages/redis/pyproject.toml](python/packages/redis/pyproject.toml)
- [python/pyproject.toml](python/pyproject.toml)
- [python/scripts/dependencies/README.md](python/scripts/dependencies/README.md)
- [python/scripts/dependencies/_dependency_bounds_lower_impl.py](python/scripts/dependencies/_dependency_bounds_lower_impl.py)
- [python/scripts/dependencies/_dependency_bounds_release_impl.py](python/scripts/dependencies/_dependency_bounds_release_impl.py)
- [python/scripts/dependencies/_dependency_bounds_runtime.py](python/scripts/dependencies/_dependency_bounds_runtime.py)
- [python/scripts/dependencies/_dependency_bounds_upper_impl.py](python/scripts/dependencies/_dependency_bounds_upper_impl.py)
- [python/scripts/dependencies/detect_version_bumps.py](python/scripts/dependencies/detect_version_bumps.py)
- [python/scripts/dependencies/tests/test_dependency_bounds_release.py](python/scripts/dependencies/tests/test_dependency_bounds_release.py)
- [python/scripts/dependencies/tests/test_dependency_bounds_runtime.py](python/scripts/dependencies/tests/test_dependency_bounds_runtime.py)
- [python/scripts/dependencies/tests/test_detect_version_bumps.py](python/scripts/dependencies/tests/test_detect_version_bumps.py)
- [python/scripts/dependencies/validate_dependency_bounds.py](python/scripts/dependencies/validate_dependency_bounds.py)
- [python/scripts/prepare_release.py](python/scripts/prepare_release.py)
- [python/scripts/tests/test_prepare_release.py](python/scripts/tests/test_prepare_release.py)
- [python/shared_tasks.toml](python/shared_tasks.toml)
- [python/uv.lock](python/uv.lock)

</details>



This document describes the build system, package management, task orchestration, dependency bounds validation, testing infrastructure, and release automation for the Python implementation of the Microsoft Agent Framework. It covers the toolchain (`uv`, `flit`, `poethepoet`), workspace structure, dependency management, build processes, and validation pipelines.

For information about the .NET build system, see [7.1.5](). For information about testing infrastructure, see [9.2]().

---

## 1. Build Tool Stack & Task Orchestration (`poethepoet` and `shared_tasks.toml`)

The Python implementation uses a modern build toolchain centered on **uv** for fast, reproducible builds across Python versions 3.11 through 3.15 [python/pyproject.toml:6](). Task automation is managed via **poethepoet** (poe), which centralizes common commands like testing, type checking, and linting into shared configuration files [python/pyproject.toml:44]().

### Task Orchestration Architecture
The following diagram maps the natural language concepts of task automation and package building to their concrete code entities and configuration files (`python/pyproject.toml`, `python/packages/core/pyproject.toml`, `python/uv.lock`).

```mermaid
graph TB
    subgraph "Orchestration_Tools"
        Poe["poethepoet==0.49.0<br/>(Task Runner)"]
        UV["uv==0.13.5<br/>(Package Manager & Workspace Resolver)"]
        Flit["flit_core.buildapi<br/>(PEP 517 Build Backend)"]
    end
    
    subgraph "Configuration_Files"
        RootPy["python/pyproject.toml<br/>(Workspace & Global Dev Groups)"]
        PkgPy["python/packages/core/pyproject.toml<br/>(Package Metadata & Poe Tasks)"]
        UvLock["python/uv.lock<br/>(Locked Dependency Tree)"]
    end
    
    subgraph "Execution_Targets"
        Mypy["mypy --config-file $POE_ROOT/pyproject.toml<br/>(Type Checkers)"]
        Pytest["pytest -m 'not integration'<br/>(Test Suite)"]
        Ruff["tool.ruff<br/>(Linter & Formatter)"]
    end
    
    Poe -->|"executes via uv"| UV
    UV --> RootPy
    UV --> UvLock
    PkgPy -->|"defines [tool.poe.tasks]"| Poe
    Poe --> Mypy
    Poe --> Pytest
    Poe --> Ruff
    Flit --> PkgPy
```
Sources: `python/pyproject.toml`, `python/packages/core/pyproject.toml`, `python/uv.lock`

### `shared_tasks.toml` and Task Sharing
To avoid duplication across workspace packages (such as `agent-framework-core`, `agent-framework-devui`, `agent-framework-a2a`), common `poe` tasks are defined in a shared configuration file (`python/shared_tasks.toml`) and included via `include = "../../shared_tasks.toml"` in individual package manifest files [python/packages/lab/pyproject.toml:166-167]().

Packages configure `poe` to use `uv` as its execution engine for environment isolation [python/packages/core/pyproject.toml:140-143]():
```toml
[tool.poe]
executor.type = "uv"
include = "../../shared_tasks.toml"
```
Sources: `python/packages/core/pyproject.toml`, `python/packages/lab/pyproject.toml`

### Key Poe Tasks

| Task Name | Target Command | Purpose |
|-----------|----------------|---------|
| `syntax` | `ruff format` & `ruff check` | Run Ruff formatting and checks [python/pyproject.toml:123-132]() |
| `pyright` | `pyright` | Run Pyright static analysis for the package [python/packages/core/pyproject.toml:144-146]() |
| `mypy` | `mypy` | Run MyPy static type checking [python/packages/core/pyproject.toml:148-151]() |
| `test` | `pytest` | Execute package unit tests [python/packages/core/pyproject.toml:152-155]() |

Sources: `python/pyproject.toml`, `python/packages/core/pyproject.toml`

Sources: `python/pyproject.toml`, `python/packages/core/pyproject.toml`, `python/uv.lock`

---

## 2. Workspace Structure & Package Management (`uv`)

The Python implementation is structured as a **uv workspace** monorepo [python/pyproject.toml:74](). All packages under `packages/*` (excluding experimental modules like `packages/lab` which manage isolation separately) share a single lockfile (`python/uv.lock`) [python/uv.lock:24-70]().

### Workspace Dependency and Source Resolution
```mermaid
graph LR
    subgraph "Workspace_Workspace"
        Root["python/pyproject.toml<br/>[tool.uv.workspace]"]
        Lock["python/uv.lock<br/>[manifest].members"]
    end
    
    subgraph "Workspace_Members"
        Core["agent-framework-core<br/>(packages/core)"]
        OpenAI["agent-framework-openai<br/>(packages/openai)"]
        AgUI["agent-framework-ag-ui<br/>(packages/ag-ui)"]
        DevUI["agent-framework-devui<br/>(packages/devui)"]
    end
    
    Root -->|"members = packages/*"| Core
    Root -->|"sources = workspace = true"| OpenAI
    Lock --> Core
    Lock --> OpenAI
    Core -->|"dependency"| AgUI
```
Sources: `python/pyproject.toml`, `python/uv.lock`, `python/packages/core/pyproject.toml`

Workspace packages declare themselves using workspace sources in the root `pyproject.toml` [python/pyproject.toml:78-121]():
```toml
[tool.uv.sources]
agent-framework = { workspace = true }
agent-framework-core = { workspace = true }
agent-framework-openai = { workspace = true }
```
Sources: `python/pyproject.toml`

---

## 3. Dependency Bounds Validation

To ensure runtime compatibility across minimum and maximum supported versions of third-party libraries (such as `pydantic`, `fastapi`, `mcp`, and provider SDKs), the repository uses automated dependency bounds validation scripts located in `python/scripts/dependencies/` [python/pyproject.toml:62-67]().

### Dependency Validation Flow & Script Mapping
The following diagram maps dependency bounds validation workflows to their implementing Python modules.

```mermaid
graph TD
    subgraph "Validation_Scripts"
        ValidateScript["python/scripts/dependencies/validate_dependency_bounds.py"]
        LowerImpl["python/scripts/dependencies/_dependency_bounds_lower_impl.py"]
        UpperImpl["python/scripts/dependencies/_dependency_bounds_upper_impl.py"]
        Runtime["python/scripts/dependencies/_dependency_bounds_runtime.py"]
    end
    
    subgraph "CI_Pipeline"
        Workflow[".github/workflows/python-dependency-maintenance.yml"]
    end
    
    Workflow -->|"triggers"| ValidateScript
    ValidateScript --> LowerImpl
    ValidateScript --> UpperImpl
    LowerImpl -->|"resolves minimum versions"| Runtime
    UpperImpl -->|"resolves maximum versions"| Runtime
```
Sources: `python/scripts/dependencies/validate_dependency_bounds.py`, `python/scripts/dependencies/_dependency_bounds_lower_impl.py`, `python/scripts/dependencies/_dependency_bounds_upper_impl.py`, `.github/workflows/python-dependency-maintenance.yml`

- **`validate_dependency_bounds.py`**: Orchestrates bounds checking across all workspace packages.
- **`_dependency_bounds_lower_impl.py`**: Pins all package dependencies to their lower declared bounds to verify backward compatibility.
- **`_dependency_bounds_upper_impl.py`**: Resolves against upper bounds or prerelease versions to verify forward compatibility.
- **`.github/workflows/python-dependency-maintenance.yml`**: Automatically schedules regular checks to catch breaking changes in transitive or direct dependencies early.

Sources: `python/scripts/dependencies/validate_dependency_bounds.py`, `.github/workflows/python-dependency-maintenance.yml`

---

## 4. Testing Infrastructure

Testing across all Python packages is powered by `pytest` with specialized concurrency and retry plugins configured in each package's `pyproject.toml` and the root configuration [python/pyproject.toml:30-37]().

### Test Framework Stack
- **`pytest`**: Core test runner [python/pyproject.toml:32]().
- **`pytest-asyncio`**: Handles asynchronous test cases natively [python/pyproject.toml:33]().
- **`pytest-xdist`**: Distributes test execution across multi-core CPUs [python/pyproject.toml:35]().
- **`pytest-timeout`**: Terminates hanging tests [python/pyproject.toml:36]().
- **`pytest-retry`**: Automatically retries intermittent network or service failures in integration runs [python/pyproject.toml:37]().

### Test Execution with Poe
Developers run tests utilizing `poe` which invokes `pytest` within the managed `uv` virtual environment [python/packages/core/pyproject.toml:140-155]():
```bash
uv run poe test
```
Sources: `python/pyproject.toml`, `python/packages/core/pyproject.toml`

---

## 5. Release Automation

Releases for Python packages follow Semantic Versioning and are managed through GitHub Actions and specialized release scripts [python/CHANGELOG.md:1-10]().

### Release Pipeline & Changelog Maintenance
- **`prepare_release.py`**: Discovers version bumps, parses changelog entries, and validates package release manifests [python/CHANGELOG.md:10-15]().
- **Changelog-Driven Bumps**: Only packages with active entries in the cycle's changelog section receive version bumps, preventing unnecessary lockstep releases [python/CHANGELOG.md:10-20]().
- **Publishing Workflows**: Verified via GitHub Actions workflows that run release tooling tests and check tag contracts before publication [python/CHANGELOG.md:10-35]().

Sources: `python/CHANGELOG.md`, `python/scripts/prepare_release.py`

---

