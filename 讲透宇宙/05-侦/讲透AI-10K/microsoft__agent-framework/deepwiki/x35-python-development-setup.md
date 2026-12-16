<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-framework · extra page Python Development Setup · fetched 2026-11-19 -->

# Python Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/CHANGELOG.md](python/CHANGELOG.md)
- [python/DEV_SETUP.md](python/DEV_SETUP.md)
- [python/README.md](python/README.md)
- [python/packages/a2a/pyproject.toml](python/packages/a2a/pyproject.toml)
- [python/packages/ag-ui/pyproject.toml](python/packages/ag-ui/pyproject.toml)
- [python/packages/anthropic/pyproject.toml](python/packages/anthropic/pyproject.toml)
- [python/packages/copilotstudio/README.md](python/packages/copilotstudio/README.md)
- [python/packages/copilotstudio/pyproject.toml](python/packages/copilotstudio/pyproject.toml)
- [python/packages/core/pyproject.toml](python/packages/core/pyproject.toml)
- [python/packages/devui/pyproject.toml](python/packages/devui/pyproject.toml)
- [python/packages/lab/pyproject.toml](python/packages/lab/pyproject.toml)
- [python/packages/mem0/README.md](python/packages/mem0/README.md)
- [python/packages/mem0/agent_framework_mem0/__init__.py](python/packages/mem0/agent_framework_mem0/__init__.py)
- [python/packages/mem0/agent_framework_mem0/_context_provider.py](python/packages/mem0/agent_framework_mem0/_context_provider.py)
- [python/packages/mem0/pyproject.toml](python/packages/mem0/pyproject.toml)
- [python/packages/mem0/tests/test_mem0_context_provider.py](python/packages/mem0/tests/test_mem0_context_provider.py)
- [python/packages/purview/pyproject.toml](python/packages/purview/pyproject.toml)
- [python/packages/redis/AGENTS.md](python/packages/redis/AGENTS.md)
- [python/packages/redis/README.md](python/packages/redis/README.md)
- [python/packages/redis/agent_framework_redis/_context_provider.py](python/packages/redis/agent_framework_redis/_context_provider.py)
- [python/packages/redis/agent_framework_redis/_history_provider.py](python/packages/redis/agent_framework_redis/_history_provider.py)
- [python/packages/redis/pyproject.toml](python/packages/redis/pyproject.toml)
- [python/packages/redis/tests/test_context_provider_edges.py](python/packages/redis/tests/test_context_provider_edges.py)
- [python/packages/redis/tests/test_context_provider_integration.py](python/packages/redis/tests/test_context_provider_integration.py)
- [python/packages/redis/tests/test_context_provider_sdk.py](python/packages/redis/tests/test_context_provider_sdk.py)
- [python/packages/redis/tests/test_providers.py](python/packages/redis/tests/test_providers.py)
- [python/pyproject.toml](python/pyproject.toml)
- [python/samples/02-agents/conversations/redis_history_provider.py](python/samples/02-agents/conversations/redis_history_provider.py)
- [python/uv.lock](python/uv.lock)

</details>



This page provides technical instructions for setting up a local Python development environment for the Microsoft Agent Framework (`agent-framework`). It details the `uv`-based monorepo workspace structure, dependency management, task orchestration via `poethepoet`, testing infrastructure, and code quality validation standards.

Sources: [python/pyproject.toml:1-125]()

---

## Prerequisites and System Setup

### Python Version Requirements
The framework requires modern Python releases to guarantee runtime compatibility across platforms. Python 3.10 support has been removed; the framework now requires Python 3.11 or later [python/CHANGELOG.md:16-18]().
* **Supported Range:** Python 3.11, 3.12, 3.13, 3.14, and 3.15 [python/pyproject.toml:18-22]().
* **Environment Tooling:** The exact supported `uv` version is declared via `required-version = "==0.13.5"` in `pyproject.toml` [python/pyproject.toml:60]().

### Package Manager: `uv`
The framework uses `uv` for workspace dependency management and resolution, superseding traditional `pip`, `venv`, and `pip-tools` workflows, alongside `poethepoet` for task execution [python/pyproject.toml:29-45]().

**Installation Commands:**
* **macOS/Linux/WSL:** `curl -LsSf https://astral.sh/uv/install.sh | sh`
* **Windows (PowerShell):** `powershell -c "irm https://astral.sh/uv/install.sh | iex"`
* **macOS Homebrew:** `brew install uv`

Sources: [python/pyproject.toml:29-67]()

---

## Workspace Architecture and Package Management

The Python implementation is structured as a monorepo managed through `uv` workspaces, allowing sub-packages (`core`, providers, extensions) to interoperate via editable local references. The root workspace workspace configuration specifies members under `packages/*`, while excluding experimental packages like `packages/lab` which maintain independent lockfiles and environments [python/pyproject.toml:74-76]().

Title: "Workspace Dependency Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserReq["ConfigureWorkspace"]
    end

    subgraph "CodeEntitySpace"
        RootConfig["pyproject.toml"]
        LockFile["uv.lock"]
        CorePkg["packages/core/pyproject.toml"]
        AgUiPkg["packages/ag-ui/pyproject.toml"]
        AnthropicPkg["packages/anthropic/pyproject.toml"]
        WorkspaceSources["tool.uv.sources"]
    end

    UserReq --> RootConfig
    RootConfig --> WorkspaceSources
    WorkspaceSources --> CorePkg
    WorkspaceSources --> AgUiPkg
    WorkspaceSources --> AnthropicPkg
    RootConfig --> LockFile
```
Sources: [python/pyproject.toml:74-122](), [python/uv.lock:24-70]()

---

## Initial Environment Setup & Commands

To set up the development environment locally using `uv` and `poe`:

```bash
# Install Python versions
uv python install 3.11 3.12 3.13 3.14 3.15

# Create a virtual environment with the desired version
PYTHON_VERSION="3.13"
uv venv --python $PYTHON_VERSION

# Install AF and all workspace dependencies
uv run poe install
```

Sources: [python/pyproject.toml:29-45]()

---

## Task Orchestration (`poethepoet`)

Task execution across workspace packages is managed by `poethepoet` (pinned to `==0.49.0`) using task definitions defined in shared task modules and individual package manifests [python/pyproject.toml:44](), [python/packages/core/pyproject.toml:140-143]().

Title: "Task Execution Workflow"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        DevTask["RunCodeChecksAndTestBed"]
    end

    subgraph "CodeEntitySpace"
        CmdCheck["poe_task_syntax"]
        CmdTest["poe_task_test"]
        CorePyproject["packages/core/pyproject.toml"]
        RuffExec["tool.ruff"]
        PytestExec["tool.pytest.ini_options"]
    end

    DevTask --> CmdCheck
    DevTask --> CmdTest
    CmdCheck --> CorePyproject
    CmdTest --> CorePyproject
    CorePyproject --> RuffExec
    CorePyproject --> PytestExec
```

### Common Poe Tasks
| Task Command | Description | Code Entity / Script |
| :--- | :--- | :--- |
| `uv run poe syntax` | Runs Ruff formatting and lint checks | `tool.ruff` in `pyproject.toml` [python/pyproject.toml:123-159]() |
| `uv run poe test` | Runs unit tests (with optional parallelization) | `pytest` runner configuration [python/packages/core/pyproject.toml:152-155]() |
| `uv run poe mypy` | Runs static type checking via MyPy | `tool.mypy` configuration [python/packages/core/pyproject.toml:121-135]() |

Sources: [python/pyproject.toml:44](), [python/packages/core/pyproject.toml:140-155]()

---

## Testing Infrastructure

All packages contain unit and integration tests located within their respective `tests/` directories [python/pyproject.toml:192](). CI enforces high line coverage thresholds and test suite execution via `pytest` [python/packages/core/pyproject.toml:152-155]().

* **Execution Modes:** Use `uv run poe test` for package-local tests, or pass `-m integration` to target external services [python/packages/core/pyproject.toml:105-107]().
* **Async Configuration:** `asyncio_mode = "auto"` is enabled, allowing native `async def` test functions without explicit marks [python/pyproject.toml:195]().

Sources: [python/pyproject.toml:191-195](), [python/packages/core/pyproject.toml:98-107]()

---

## Code Quality Standards

Code quality and formatting are strictly enforced through automated tooling, Ruff configurations, and Pyright/MyPy profiles [python/pyproject.toml:123-159](), [python/packages/core/pyproject.toml:121-135]().

* **Linting & Formatting (`ruff`):** Codebase targets Python 3.11+ syntax rules with a 120-character line length limit [python/pyproject.toml:123-125](). Every source file must contain the Microsoft copyright header check (`tool.ruff.lint.flake8-copyright`) [python/pyproject.toml:187-189]().
* **Type Checking:** Package source must pass strict MyPy and Pyright checks, enforcing complete type annotations for parameters and return values on public APIs [python/packages/core/pyproject.toml:117-135]().

Sources: [python/pyproject.toml:123-195](), [python/packages/core/pyproject.toml:114-135]()

---

