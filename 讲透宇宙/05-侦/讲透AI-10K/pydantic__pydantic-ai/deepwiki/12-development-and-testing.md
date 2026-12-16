<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai · page 12 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug.yaml](.github/ISSUE_TEMPLATE/bug.yaml)
- [.github/ISSUE_TEMPLATE/feature-request.yaml](.github/ISSUE_TEMPLATE/feature-request.yaml)
- [.github/ISSUE_TEMPLATE/question.yaml](.github/ISSUE_TEMPLATE/question.yaml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/scripts/feature_digest.py](.github/scripts/feature_digest.py)
- [.github/scripts/pydantic-ai-runner.lock](.github/scripts/pydantic-ai-runner.lock)
- [.github/scripts/pyrightconfig.json](.github/scripts/pyrightconfig.json)
- [.github/scripts/test_feature_digest.py](.github/scripts/test_feature_digest.py)
- [.github/scripts/test_protect_github_dir.py](.github/scripts/test_protect_github_dir.py)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/protect-github-dir.yml](.github/workflows/protect-github-dir.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [clai/pyproject.toml](clai/pyproject.toml)
- [docs/contributing.md](docs/contributing.md)
- [docs/extensibility.md](docs/extensibility.md)
- [examples/pyproject.toml](examples/pyproject.toml)
- [pydantic_ai_slim/pyproject.toml](pydantic_ai_slim/pyproject.toml)
- [pydantic_evals/pyproject.toml](pydantic_evals/pyproject.toml)
- [pydantic_graph/pyproject.toml](pydantic_graph/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [scripts/test_typecheck_changed.py](scripts/test_typecheck_changed.py)
- [scripts/typecheck_changed.py](scripts/typecheck_changed.py)
- [tests/conftest.py](tests/conftest.py)
- [uv.lock](uv.lock)

</details>



This document provides a high-level overview of the development workflow, continuous integration and deployment (CI/CD) pipeline, testing infrastructure, and AI-assisted development practices for the Pydantic AI project. These systems work together to ensure high-quality, maintainable, and reliably tested releases across multiple supported Python versions.

For related foundational information such as package structure and dependency management, see [Package Structure and Organization](#1.1).

---

## Development Workflow

The Pydantic AI development workflow centers on a `Makefile` [Makefile:1-122]() and the [uv](https://docs.astral.sh/uv/) tool, which collectively manage efficient package installation, dependency syncing, code formatting, linting, type checking, and test execution. The workflow supports Python versions 3.11 through 3.15, emphasizing type safety and reproducible environments.

### Key Tools and Commands

| Tool / Command         | Purpose                                     | Reference Configuration / Location                |
|-----------------------|---------------------------------------------|--------------------------------------------------|
| `uv`                  | Fast Python package manager and resolver    | Verified via `.uv` Makefile target [Makefile:4-5]() |
| `pre-commit`          | Manages Git pre-commit hooks                 | Installed as part of `make install` [Makefile:8-19]() |
| `ruff`                | Code formatter and linter                     | Invoked by `make format` and `make lint` [Makefile:29-39]() |
| `pyright`             | Principal static type checker                 | Run via `make typecheck-pyright` [Makefile:47-54]() |
| `mypy`                | Complementary static type checker            | Run via `make typecheck-mypy` [Makefile:63-66]() |
| `pytest`              | Test runner                                   | Entrypoint includes `make test` and variants [Makefile:73-87]() |
| `coverage`            | Test coverage measurement and reporting      | Used in `make testcov` to generate HTML reports [Makefile:88-96]() |

### Makefile Core Targets Overview

```bash
make install          # Install packages, dependencies, and set up pre-commit hooks for local development
make sync             # Update local package dependencies and synchronize `uv.lock`
make format           # Format source code using `ruff`
make lint             # Run lint checks and formatting validation with `ruff`
make typecheck        # Run static type checking primarily with Pyright
make typecheck-both   # Run static type checking with Pyright and Mypy both
make test             # Run tests without coverage (optimized for local dev)
make testcov          # Run tests with coverage and generate an HTML coverage report
make install-all-python # Install and sync dependencies across all supported Python versions 3.11 to 3.15
```

The installation process first verifies `uv` presence [Makefile:4-6](), then synchronizes dependencies with constraints frozen for reproducibility [Makefile:8-11](). Finally, the pre-commit hooks are installed to automate code quality checks on commits [Makefile:12-16]().

### Development Installation Flow

```mermaid
graph TD
    A["make install"] --> B["Verify uv is installed via .uv target"]
    B --> C["Run 'uv sync' with frozen deps, all extras and packages"]
    C --> D["Install and configure pre-commit Git hooks"]
    D --> E["Development environment ready"]
```
Sources: [Makefile:4-29](), [.pre-commit-config.yaml:1-92]()

---

### Code Entity Space: Development Tooling Map

The following diagram bridges natural language tool concepts to concrete code entities, scripts, and configuration files in the repository:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PkgManager["Package Management"]
        TypeChecker["Type Checking"]
        CodeLinting["Linting & Formatting"]
        PreCommit["Commit Guards"]
    end

    subgraph "CodeEntitySpace"
        uvLock["uv.lock"]
        MakefileTarget["Makefile:install"]
        PyrightConfig["scripts/typecheck_changed.py"]
        RuffConfig["pyproject.toml"]
        PreCommitYaml[".pre-commit-config.yaml"]
    end

    PkgManager --> uvLock
    PkgManager --> MakefileTarget
    TypeChecker --> PyrightConfig
    CodeLinting --> RuffConfig
    PreCommit --> PreCommitYaml
```
Sources: [Makefile:1-122](), [.pre-commit-config.yaml:1-102](), [scripts/typecheck_changed.py:1-61]()

For details, see [Development Workflow](#12.1).

---

## CI/CD Pipeline

The repository's CI/CD is implemented using GitHub Actions, with automated workflows managing tasks such as pull request sizing, labeling, and after-CI telemetry collection [.github/workflows/bots.yml:1-136](), [.github/workflows/after-ci.yml:1-48]().

### General Pipeline Structure

```mermaid
graph TB
    subgraph "CI Workflows"
        bots["PR Bots Workflow (bots.yml)"]
        after_ci["After CI Workflow (after-ci.yml)"]
        manual_docs["Manual Docs Deploy (manually-deploy-docs.yml)"]
    end

    bots --> classify["Size & Durable-Exec Classification"]
    after_ci --> telemetry["Collect CI Duration Telemetry & Artifacts"]
    manual_docs --> unified_docs["Trigger unified-docs Deployment"]
```
Sources: [.github/workflows/bots.yml:33-124](), [.github/workflows/after-ci.yml:28-48](), [.github/workflows/manually-deploy-docs.yml:1-31]()

### Test Matrix and Pipeline Dimensions

The execution and test validation layers cover multiple target environments and release configurations:

| Dimension             | Covered Values                                     | Purpose                               |
|-----------------------|--------------------------------------------------|-------------------------------------|
| Python Versions       | 3.11, 3.12, 3.13, 3.14, 3.15                      | Validate compatibility across targeted Python versions [Makefile:20-24]() |
| Installation Modes    | `pydantic-ai-slim`, `pydantic-evals`, standard, `all-extras` | Cover different feature sets and dependency groups [Makefile:11]() |

For a full technical breakdown, see [CI/CD Pipeline](#12.2).

---

## Testing Infrastructure

The test infrastructure is built around `pytest` and organized to effectively cover the core agent logic, model providers, and example apps with systematic fixtures and recorded API interaction replays [Makefile:73-117]().

### Test Suite Organization

```mermaid
graph TB
    tests_folder["tests/"] --> unit_tests["Unit and integration tests"]
    tests_folder --> provider_tests["Provider integration tests (e.g. test_gateway_catalog.py)"]
    tests_folder --> example_tests["Documentation example tests (test_examples.py)"]
    tests_folder --> vcr_cassettes["VCR cassettes for LLM API recording/replay"]

    provider_tests --> gateway_catalog_smoke["Gateway catalog smoke test coverage"]
    example_tests --> pytest_parallel["pytest executed with concurrency (-n auto)"]
```
Sources: [Makefile:73-117](), [.pre-commit-config.yaml:86-92]()

### Fixtures and Mocking Approach

- **TestModel / FunctionModel:** Mock model implementations for isolated agent testing without real external calls.
- **VCR Cassettes:** HTTP interactions recorded to cassette files for stable replay; a dedicated lint script (`scripts/check_cassettes.py`) verifies cassette coverage [.pre-commit-config.yaml:86-92]().

For detailed test layout and tooling, see [Testing Infrastructure](#12.3).

---

## AI-Assisted Development

Pydantic AI employs advanced AI-driven workflows and bots to improve contribution velocity, code quality, and documentation [.github/workflows/at-claude.yml:1-152]().

### @claude Workflow and Bot Integration

- The `@claude` bot operates as a GitHub Action ([.github/workflows/at-claude.yml:1-152]()) that listens to PR comments and interacts with a specialized `claude-code` agent.
- This integration enables conversational-style code reviews, automatic fixing, and coding enhancements using commands that invoke GitHub (`gh`), `uv` package runs, `make`, and Git commands internally [.github/workflows/at-claude.yml:88-95]().
- Security mechanisms prevent fork-based PRs from improperly modifying critical agent config files [.github/workflows/at-claude.yml:132-152]().

### Automated PR Labeling and Classification Bots

- A separate workflow ([.github/workflows/bots.yml:1-136]()) classifies pull requests by size and content category using review context and script helpers like `scripts/gather-review-context.sh`.

Sources: [.github/workflows/at-claude.yml:1-152](), [.github/workflows/bots.yml:1-136](), [docs/contributing.md:1-84]()

---

### Code Entity Space: CI/CD and AI-Assisted Workflows

The following diagram bridges high-level pipeline concepts to code entities and workflow configuration files:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PRBots["PR Review Bots"]
        CIWorkflows["CI Testing Pipelines"]
        AICodeReview["AI Coding Assistant"]
    end

    subgraph "CodeEntitySpace"
        BotsYaml[".github/workflows/bots.yml"]
        AfterCIYaml[".github/workflows/after-ci.yml"]
        AtClaudeYaml[".github/workflows/at-claude.yml"]
        PRTemplate[".github/pull_request_template.md"]
    end

    PRBots --> BotsYaml
    CIWorkflows --> AfterCIYaml
    AICodeReview --> AtClaudeYaml
    PRBots --> PRTemplate
```
Sources: [.github/workflows/bots.yml:1-136](), [.github/workflows/after-ci.yml:1-48](), [.github/workflows/at-claude.yml:1-152](), [.github/pull_request_template.md:1-27]()

---

# Summary Diagram: Development, CI/CD, and AI Assistance Toolchain

```mermaid
graph LR
    subgraph Dev_Tools["Development Tools"]
        uv["uv (package manager)"]
        precommit["pre-commit Git hooks"]
        ruff["ruff (formatter/linter)"]
        pyright["pyright (type checker)"]
        pytest["pytest (test runner)"]
    end

    subgraph CI_Pipeline["GitHub Actions Workflows"]
        bots_wf["bots.yml (PR Sizing & Labeling)"]
        after_ci_wf["after-ci.yml (Telemetry)"]
        manual_docs_wf["manually-deploy-docs.yml"]
    end

    subgraph AI_Assist["AI-Assisted Development"]
        claude_wf["at-claude.yml (@claude Workflow)"]
    end

    uv --> precommit
    precommit --> ruff --> pyright --> pytest

    bots_wf --> after_ci_wf
    claude_wf --> bots_wf

    subgraph Codebase
        source_code["Source Code Files"]
        tests["Test Suite Files"]
    end

    source_code -.-> ruff
    source_code -.-> pyright
    tests -.-> pytest
```
Sources: [Makefile:1-122](), [.github/workflows/bots.yml:1-136](), [.github/workflows/at-claude.yml:1-152]()

---

For comprehensive technical detail on each subarea discussed, see the child pages:

- [Development Workflow](#12.1) — Makefile targets, `uv` usage, pyright incremental checks, and pre-commit hooks  
- [CI/CD Pipeline](#12.2) — GitHub Actions workflows, test matrix details, coverage reporting, API compatibility checks, and docs deployment  
- [Testing Infrastructure](#12.3) — Test organization, fixtures, mocking models, VCR cassettes, and gateway catalog tests  
- [AI-Assisted Development](#12.4) — @claude workflows, agent_docs guidelines, bot-powered reviews, and coding agent skills  

---

**Sources:**  
- `Makefile` lines 1-122  
- [.github/workflows/bots.yml]() lines 1-136  
- [.github/workflows/after-ci.yml]() lines 1-49  
- [.github/workflows/at-claude.yml]() lines 1-152  
- [.pre-commit-config.yaml]() lines 1-93  
- [docs/contributing.md]() lines 1-84

---

