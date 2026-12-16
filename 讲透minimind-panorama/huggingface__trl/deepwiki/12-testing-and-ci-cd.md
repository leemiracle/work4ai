<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/trl · page 12 Testing and CI/CD · fetched 2026-11-26 -->

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/post-slack/action.yml](.github/actions/post-slack/action.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/sync-huggingface-skills.yml](.github/workflows/sync-huggingface-skills.yml)
- [.github/workflows/tests-experimental.yml](.github/workflows/tests-experimental.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/tests_python_versions.yml](.github/workflows/tests_python_versions.yml)
- [.github/workflows/tests_transformers_branch.yml](.github/workflows/tests_transformers_branch.yml)

</details>



This page documents the testing framework, developer tooling, and continuous integration pipeline for the TRL library. The testing system ensures TRL maintains compatibility across Python versions (3.11-3.14), dependency configurations, and distributed training environments.

Detailed reference is split into three child pages:
- [Test Suite Organization](#12.1) — Explain test structure, conftest fixtures, testing_utils skip decorators, invariant reference tests, distributed tests, and tiny model generation scripts under `scripts/generate_tiny_models/`.
- [CI/CD Pipeline](#12.2) — Detail the GitHub Actions workflows (`tests.yml`, `tests-experimental.yml`, `tests_python_versions.yml`, `publish.yml`, etc.), Docker images, Slack notifications (`post-slack`), and release publishing.
- [Contributing and Developer Workflow](#12.3) — Document `CONTRIBUTING.md`, Makefile targets, pre-commit hooks, issue/PR templates, `AGENTS.md` conventions, and documentation authoring in `docs/source`.

---

## Testing Infrastructure Overview

The TRL test suite uses `pytest` and executes on GPU-enabled AWS instances within Docker containers. Tests validate trainer implementations, data processing pipelines, model loading utilities, and distributed training capabilities.

**Test Execution Environment**

| Component | Specification |
|---|---|
| Standard runner | `aws-g6e-4xlarge` (1 GPU) |
| Container image | `pytorch/pytorch:2.8.0-cuda12.8-cudnn9-devel` |
| CUDA version | 12.8 with cuDNN 9 |
| Python versions | 3.11, 3.12, 3.13, 3.14 |
| Package manager | `uv` (fast Python package installer) |
| Test command | `make test` → `pytest` |

Tests are organized under the `tests/` directory and executed via GitHub Actions and local Makefile targets [.github/workflows/tests.yml:87-90]().

Title: Test Execution Pipeline
```mermaid
graph TD
    MakeCmd[""Makefile target: make test""] --> PytestExec[""pytest runner in .github/workflows/tests.yml""]
    PytestExec --> UVEnv[""uv virtual environment [.venv/]""]
    UVEnv --> GpuRun[""AWS G6e GPU Container""]
```
Sources: [.github/workflows/tests.yml:52-91]()

---

## CI/CD Pipeline Summary

The continuous integration pipeline automates test execution, dependency matrix validation, experimental tests, and PyPI publishing. Workflows are triggered on push, pull request, or scheduled cron jobs.

Title: CI Workflow Architecture
```mermaid
graph TB
    subgraph "Workflows [.github/workflows]"
        TestsYml[""tests.yml [tests, tests_dev, tests_min_versions]""]
        ExpYml[""tests-experimental.yml [tests_experimental]""]
        PyVerYml[""tests_python_versions.yml [python matrix]""]
        PubYml[""publish.yml [PyPI release]""]
        SyncYml[""sync-huggingface-skills.yml [skills sync]""]
    end
    
    subgraph "Actions [.github/actions]"
        SlackAction[""post-slack/action.yml""]
    end
    
    TestsYml --> SlackAction
    ExpYml --> SlackAction
    PyVerYml --> SlackAction
    PubYml --> PyPI[""PyPI Registry""]
    SyncYml --> HFSkills[""huggingface/skills""]
```
Sources: [.github/workflows/tests.yml:1-220](), [.github/workflows/tests-experimental.yml:1-92](), [.github/workflows/publish.yml:1-53](), [.github/actions/post-slack/action.yml:1-72]()

For detailed documentation on GitHub Actions workflows, concurrency limits, and Slack notifications, see [CI/CD Pipeline](#12.2).

---

## Developer Workflow and Contributing

Contributing to TRL involves setting up local development environments using `uv`, running formatting hooks via `pre-commit`, executing test suites through `make` targets, and following guidelines specified in `CONTRIBUTING.md` and `AGENTS.md`.

For full details on developer tooling, Makefile targets, and documentation authoring, see [Contributing and Developer Workflow](#12.3).

---

For more detailed information, please refer to the child pages:
- [Test Suite Organization](#12.1)
- [CI/CD Pipeline](#12.2)
- [Contributing and Developer Workflow](#12.3)

---

