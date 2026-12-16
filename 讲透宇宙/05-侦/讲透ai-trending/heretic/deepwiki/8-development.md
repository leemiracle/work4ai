<!-- source: DeepWiki mcp.deepwiki.com · repo p-e-w/heretic · page 8 Development · fetched 2026-12-07 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a high-level overview of the development workflow, project infrastructure, dependency management, test suite, and contribution guidelines for Heretic. 

This is a **parent page**. For detailed technical information, please refer to the following child pages:
- [Project Structure and Dependencies](#8.1) — Detailed layout of `src/heretic`, `pyproject.toml` metadata and entrypoints [pyproject.toml:1-68](), `uv.lock` dependency management, Ruff and `ty` lint configurations, and PyTorch CPU index overrides [pyproject.toml:78-90]().
- [Test Suite](#8.2) — Overview of the `tests/` directory layout, `run_tests.py` test harness, per-model configuration directories, `SHA256SUMS` reproducibility hash verification, and unit test suites.
- [CI and Contributing](#8.3) — GitHub Actions CI workflows, pull request templates and AI use declarations [.github/pull_request_template.md:1-21](), code style standards, and AGPL-3.0-or-later licensing requirements [pyproject.toml:6]().

## Overview of Development Infrastructure

Heretic relies on modern Python tooling centered around `uv` for ultra-fast dependency resolution and environment management [pyproject.toml:78-90](). Project metadata, build backends, dependencies, and linting tools are defined centrally in `pyproject.toml` [pyproject.toml:1-93]().

**Infrastructure and Code Entity Mapping**

```mermaid
graph TB
    subgraph "ProjectMetadata" ["Project Configuration"]
        "PyProject"["pyproject.toml"]
        "ScriptEntry"["project.scripts: heretic = heretic.main:main"]
        "DevDeps"["dependency-groups dev: ruff, ty"]
    end
    
    subgraph "CodeAndTesting" ["Code & Testing Entities"]
        "MainModule"["src/heretic/main.py"]
        "TestHarness"["tests/run_tests.py"]
        "PRTemplate"[".github/pull_request_template.md"]
    end
    
    "PyProject" --> "ScriptEntry"
    "PyProject" --> "DevDeps"
    "ScriptEntry" --> "MainModule"
    "DevDeps" --> "TestHarness"
    "PyProject" --> "PRTemplate"
```

Sources: [pyproject.toml:1-93](), [.github/pull_request_template.md:1-21]()

---

## 8.1 Project Structure and Dependencies

The project layout organizes core model modification logic, optimizers, and plugins under the `heretic` package [pyproject.toml:93](). Package execution is driven by the CLI entry point `heretic = "heretic.main:main"` [pyproject.toml:63-64](). Dependency management is handled via `uv`, with development dependencies (`ruff` and `ty`) isolated in `[dependency-groups]` [pyproject.toml:50-54]() and PyTorch dependencies routed to CPU wheels via explicit tool sources for CI stability [pyproject.toml:81-90]().

For complete details on the module layout, dependency pinning, and environment setup, see [Project Structure and Dependencies](#8.1).

Sources: [pyproject.toml:1-93]()

---

## 8.2 Test Suite

Testing is coordinated through the `tests/` directory using test runners like `run_tests.py`. The suite validates individual components—such as configuration loading, prompt keyword rates, chat templates, residual extraction, and low-rank approximation equivalence—while cross-platform reproducibility is verified against explicit `SHA256SUMS` hash files.

For details on executing tests and adding per-model test profiles, see [Test Suite](#8.2).

Sources: [pyproject.toml:50-54]()

---

## 8.3 CI and Contributing

Contributions to Heretic follow a rigorous review process enforced by GitHub Actions workflows and contribution standards. Contributors are required to use the pull request template, provide human-written descriptions, explicitly declare AI assistance [.github/pull_request_template.md:1-21](), and maintain strict adherence to the AGPL-3.0-or-later license [pyproject.toml:6]().

For instructions on submitting pull requests, writing clean code compliant with Ruff and `ty`, and navigating the CI pipeline, see [CI and Contributing](#8.3).

Sources: [.github/pull_request_template.md:1-21](), [pyproject.toml:1-68]()

---

