<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnlp/dspy · page 7 Development & Contributing · fetched 2026-11-19 -->

# Development & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflow_scripts/install_testpypi_pkg.sh](.github/workflow_scripts/install_testpypi_pkg.sh)
- [.github/workflows/build_and_release.yml](.github/workflows/build_and_release.yml)
- [.github/workflows/dependency-range.yml](.github/workflows/dependency-range.yml)
- [.github/workflows/docs-push.yml](.github/workflows/docs-push.yml)
- [.github/workflows/precommits_check.yml](.github/workflows/precommits_check.yml)
- [.github/workflows/run_tests.yml](.github/workflows/run_tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/Pipfile](docs/Pipfile)
- [docs/Pipfile.lock](docs/Pipfile.lock)
- [docs/vercel.json](docs/vercel.json)
- [dspy/utils/asyncify.py](dspy/utils/asyncify.py)
- [dspy/utils/usage_tracker.py](dspy/utils/usage_tracker.py)
- [scripts/bootstrap_python.sh](scripts/bootstrap_python.sh)
- [tests/typing/asyncify.py](tests/typing/asyncify.py)
- [tests/utils/test_usage_tracker.py](tests/utils/test_usage_tracker.py)

</details>



This document provides a high-level overview of the development workflow, testing infrastructure, documentation system, and release pipeline for contributors to the DSPy project. For detailed information on specific subsystems, refer to the child pages linked throughout this guide.

## Build System & CI/CD

DSPy uses `uv` for dependency management and package building, alongside `ruff` for linting and formatting [CONTRIBUTING.md:105-135](). The project configuration is managed in `pyproject.toml` [pyproject.toml:1-193](). Continuous integration is driven by GitHub Actions workflows that handle linting, type-checking (`ty`), and multi-platform test suites across Python versions [ .github/workflows/run_tests.yml:1-184]().

**pyproject.toml and CI Pipeline Structure**
```mermaid
graph LR
    subgraph "Code Entity Space"
        PT["pyproject.toml"]
        RFF["ruff (lint/format)"]
        TY["ty check"]
        GH["GitHub Actions <br/> .github/workflows/run_tests.yml"]
    end
    PT -->|Defines metadata & deps| RFF
    RFF -->|Enforced via| GH
    TY -->|Internal types| GH
```
Sources: [pyproject.toml:1-193](), [.github/workflows/run_tests.yml:1-184](), [.pre-commit-config.yaml:1-25]()

For complete details on dependency profiles, lock files, pre-commit integration, and CI jobs, see [Build System & CI/CD](#7.1).

## Testing Framework

The testing suite utilizes `pytest` with custom markers to segment unit tests, optional dependency tests (`extra`), sandboxed runtime tests (`deno`), and live LLM integration tests (`llm_call`) [.github/workflows/run_tests.yml:111-153](). Conftest fixtures and helper utilities ensure deterministic execution using mock engines or local backends.

**Testing Subsystem Architecture**
```mermaid
graph TB
    subgraph "Test Suite"
        PT["pytest tests/"]
        MK["Markers"]
    end
    subgraph "Execution Targets"
        Core["Core Tests <br/> -m 'not extra and not deno'"]
        Extra["Extra/Deno Tests <br/> -m 'extra or deno'"]
        LLM["Real LM Tests <br/> -m llm_call"]
    end
    PT --> MK
    MK --> Core
    MK --> Extra
    MK --> LLM
```
Sources: [.github/workflows/run_tests.yml:111-192](), [pyproject.toml:1-193]()

For detailed documentation on fixtures, reliability harnesses, typing tests, and pytest configuration, see [Testing Framework](#7.2).

## Documentation System

Documentation for DSPy is built using MkDocs and hosted via automated publishing pipelines. Source files in the `docs/` directory are compiled, validated for broken links, and deployed on updates to the `main` branch [.github/workflows/docs-push.yml:1-52]().

**Documentation Deployment Pipeline**
```mermaid
graph LR
    subgraph "Documentation Stack"
        Src["docs/ directory"]
        MKD["MkDocs / Zensical"]
        CI["GitHub Actions <br/> .github/workflows/docs-push.yml"]
        Pub["dspy.ai deployment"]
    end
    Src --> MKD
    MKD --> CI
    CI --> Pub
```
Sources: [.github/workflows/docs-push.yml:1-52](), [docs/Pipfile:1-19]()

For instructions on local documentation building, API reference generation, and version publishing, see [Documentation System](#7.3).

## Package Metadata & Release Process

Releases are managed through coordinated version bumps in `pyproject.toml` and metadata modules, triggered automatically via Git tags [.github/workflows/build_and_release.yml:1-158](). The publishing pipeline validates packages on TestPyPI before deploying official distributions to PyPI with trusted publishing attestations.

**Release Workflow**
```mermaid
graph TB
    subgraph "Release Pipeline"
        Tag["Git Tag Push"]
        TestPyPI["TestPyPI Validation <br/> build-and-publish-test-pypi"]
        PyPI["PyPI Publication <br/> build-and-publish-pypi"]
    end
    Tag --> TestPyPI
    TestPyPI --> PyPI
```
Sources: [.github/workflows/build_and_release.yml:1-158](), [dspy/__metadata__.py:1-8]()

For detailed release checklists, TestPyPI validation steps, and provenance tracking, see [Package Metadata & Release Process](#7.4).

## Contributing Guidelines

We welcome community contributions, bug reports, and feature requests. To get started:

1. **Find an Issue**: Look for issues labeled `good first issue` or `help wanted` [CONTRIBUTING.md:9-12]().
2. **Set Up Your Environment**: Fork the repository and install dependencies using `uv`:
   ```shell
   uv venv --python 3.10
   uv sync --extra dev
   ```
   [CONTRIBUTING.md:105-133]()
3. **Format & Lint**: Ensure `pre-commit` hooks and `ruff` checks pass before committing changes [CONTRIBUTING.md:40-57]().
4. **Submit a Pull Request**: Open a pull request against the `main` branch with a clear description of your changes [CONTRIBUTING.md:88-92]().

Note that DSPy welcomes AI-assisted coding under the condition that contributors thoroughly understand every line of submitted code; fully autonomous bot contributions are not accepted [CONTRIBUTING.md:167-176]().

Sources: [CONTRIBUTING.md:1-179](), [.pre-commit-config.yaml:1-25]()

---

