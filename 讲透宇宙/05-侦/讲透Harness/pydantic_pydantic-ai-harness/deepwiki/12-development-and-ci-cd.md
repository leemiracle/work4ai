<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-harness · page 12 Development and CI/CD · fetched 2026-11-13 -->

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/branch-context/append-pr-decision.sh](.agents/skills/branch-context/append-pr-decision.sh)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.yamlfmt.yaml](.yamlfmt.yaml)
- [Makefile](Makefile)
- [agent_docs/testing-capabilities.md](agent_docs/testing-capabilities.md)
- [tests/localstack/test_ci_workflow.py](tests/localstack/test_ci_workflow.py)

</details>



This section provides an overview of the developer workflow, toolchain, and automation pipelines used in the `pydantic-ai-harness` repository. The project emphasizes strict type safety, high test coverage, and automated enforcement of coding standards to ensure the reliability of the provided AI capabilities.

## Developer Workflow Overview

The development process is centered around `uv` for dependency management and a `Makefile` for standardizing common tasks. Developers are expected to maintain `pyright` strict compliance and 100% branch coverage for all contributions.

### Toolchain and Standards
The project utilizes a modern Python toolchain to maintain high code quality:
*   **Package Management**: `uv` is used for all dependency operations, including environment synchronization and building [Makefile:11-12](), [.github/workflows/main.yml:124]().
*   **Linting & Formatting**: `ruff` handles both formatting and linting with a configured line length of 120 [.pre-commit-config.yaml:46-56]().
*   **Type Checking**: `pyright` in strict mode is mandatory for all code [Makefile:23-24](), [.pre-commit-config.yaml:57-62]().
*   **Testing**: `pytest` with `pytest-anyio` for asynchronous support and `coverage` for branch coverage tracking [Makefile:27-31](), [agent_docs/testing-capabilities.md:44-47]().

### Local Development Commands
The `Makefile` provides a unified interface for the local development loop:

| Command | Action |
| :--- | :--- |
| `make install` | Syncs dependencies with `uv` and installs pre-commit hooks [Makefile:11-13]() |
| `make format` | Runs `ruff` format and auto-fixes linting issues [Makefile:15-17]() |
| `make lint` | Checks code style and linting rules without modifying files [Makefile:19-21]() |
| `make typecheck` | Executes `pyright` for static type analysis [Makefile:23-24]() |
| `make test` | Runs `pytest` for unit and integration tests [Makefile:27-28]() |
| `make testcov` | Runs tests and reports branch coverage (100% required) [Makefile:29-31]() |
| `make integration-*` | Runs specific integration test suites (e.g., `integration-localstack`) [Makefile:33-44]() |

For details on setting up your environment, see [Local Development Setup](#12.1).

Sources:
* [Makefile:1-46]()
* [agent_docs/testing-capabilities.md:44-47]()
* [.pre-commit-config.yaml:46-62]()

---

## Automation and Quality Gates

The project employs a multi-layered automation strategy to protect the `main` branch and ensure consistent releases.

### Pre-commit Pipeline
Local safety checks are managed via `pre-commit`. This includes standard hooks (YAML/TOML validation, whitespace fixing, large file detection) and local system hooks that trigger `ruff` for linting/formatting and `pyright` for type checking [.pre-commit-config.yaml:1-62](). A `no-commit-to-branch` hook prevents direct commits to the main branch [.pre-commit-config.yaml:5]().

### CI/CD Infrastructure
GitHub Actions workflows automate the verification of every Pull Request and handle the release process to PyPI.

```mermaid
graph TD
    subgraph "CI Pipeline (.github/workflows/main.yml)"
        changes[("Changes Detection")]
        lint["Lint Job (Python 3.14)"]
        test_matrix["Test Matrix (Python 3.10-3.14 x slim/all-extras)"]
        integration_localstack["LocalStack Integration Tests"]
        integration_mongodb["MongoDB Integration Tests"]
        integration_redis["Redis Integration Tests"]
        coverage_agg["Coverage Aggregation"]
        check_gate["Alls-Green Check Gate"]
        release["PyPI Release (Trusted Publishing)"]

        changes --> lint
        changes --> test_matrix
        changes --> integration_localstack
        changes --> integration_mongodb
        changes --> integration_redis

        lint --> check_gate
        test_matrix --> coverage_agg
        coverage_agg --> check_gate

        integration_localstack --> check_gate
        integration_mongodb --> check_gate
        integration_redis --> check_gate

        check_gate -- "If Tag v*" --> release
    end

    subgraph "Code Quality Tools"
        ruff_lint["Ruff Lint"]
        ruff_format["Ruff Format"]
        pyright_typecheck["Pyright Typecheck"]
        pytest_test["Pytest"]
        coverage_report["Coverage Report"]
    end

    lint --> ruff_lint
    lint --> ruff_format
    lint --> pyright_typecheck
    test_matrix --> pytest_test
    test_matrix --> coverage_report
```

The CI pipeline includes a `changes` job that detects modifications to specific capability paths, allowing heavy integration tests (like LocalStack, MongoDB, Redis) to run conditionally, saving CI resources [.github/workflows/main.yml:28-120](). The `test` job runs a matrix of Python versions (3.10 through 3.14) against both "slim" (minimal) and "all-extras" (full) dependency sets [.github/workflows/main.yml:159-166](). The `gh-aw_engine_version.py` script validates the pinning of the GitHub Agentic Workflows engine version against PyPI [.github/workflows/main.yml:145-153]().

For details on the automation configuration, see [CI/CD Pipeline](#12.2) and [Repository Automation and Policy](#12.3).

Sources:
* [.github/workflows/main.yml:1-179]()
* [.pre-commit-config.yaml:1-62]()
* [tests/localstack/test_ci_workflow.py:36-44]()

---

## System Architecture Mapping

The following diagram bridges the high-level development concepts to the specific files and tools that implement them.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Standard["Coding Standards"]
        Workflow["Local Workflow"]
        Automation["CI/CD Automation"]
        AgenticWorkflows["Agentic Workflows"]
    end

    subgraph "Code Entity Space"
        Standard --> YF[".yamlfmt.yaml"]
        Standard --> PC[".pre-commit-config.yaml"]
        Workflow --> MF["Makefile"]
        Workflow --> PV[".python-version"]
        Workflow --> UVT["uv.toml"]
        Automation --> MW[".github/workflows/main.yml"]
        Automation --> GHAW["scripts/gh_aw_engine_version.py"]
        AgenticWorkflows --> AGENTS_MD["AGENTS.md"]
        AgenticWorkflows --> CLAUDE_MD["CLAUDE.md"]
        AgenticWorkflows --> AGENT_DOCS["agent_docs/"]
        AgenticWorkflows --> AGENT_SKILLS[".agents/skills/"]
    end

    MF -- "calls" --> R["ruff"]
    MF -- "calls" --> P["pyright"]
    MW -- "uses" --> UV["astral-sh/setup-uv"]
    MW -- "validates" --> GHAW
    AGENT_SKILLS -- "example" --> APPEND_PR_DECISION[".agents/skills/branch-context/append-pr-decision.sh"]
```

Sources:
* [Makefile:15-31]()
* [.github/workflows/main.yml:145-153]()
* [.pre-commit-config.yaml:46-62]()
* [.agents/skills/branch-context/append-pr-decision.sh:1-126]()

---

## Child Pages

*   [Local Development Setup](#12.1) — Setting up locally: uv sync, Makefile targets (install, format, lint, typecheck, test, testcov, integration-*), pre-commit hooks, .python-version, uv.toml, pyright strict and ruff configuration, and scripts/ helpers.
*   [CI/CD Pipeline](#12.2) — The main.yml workflow: changes path detection, lint, the Python 3.10-3.14 x slim/all-extras matrix, test-floor and test-latest resolution jobs, base-import smoke test, service integration jobs, coverage aggregation, the alls-green check gate, and PyPI release via trusted publishing.
*   [Repository Automation and Policy](#12.3) — Dependency-approval and maintainer-attention workflows, PR template, CodeRabbit and .macroscope review rules, the compat-test reusable workflow invoked by pydantic-ai CI, and the gh-aw agentic-workflow engine pinning.
*   [Agent Workflows and Skills (AICA)](#12.4) — How AI coding agents work in this repo: AGENTS.md/CLAUDE.md instructions, agent_docs/ guides, the Ralph loop phases and DDD+ review protocol, and the .agents/skills tooling (branch-context, adopt-pr, pushing commits).

---

