<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/langgraph · page 9 Development Infrastructure · fetched 2026-11-19 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_integration_test.yml](.github/workflows/_integration_test.yml)
- [.github/workflows/_lint.yml](.github/workflows/_lint.yml)
- [.github/workflows/_test.yml](.github/workflows/_test.yml)
- [.github/workflows/_test_langgraph.yml](.github/workflows/_test_langgraph.yml)
- [.github/workflows/_test_release.yml](.github/workflows/_test_release.yml)
- [.github/workflows/baseline.yml](.github/workflows/baseline.yml)
- [.github/workflows/bench.yml](.github/workflows/bench.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/uv_lock_ugprade.yml](.github/workflows/uv_lock_ugprade.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [docs/.gitignore](docs/.gitignore)

</details>



This page provides a high-level overview of the testing infrastructure, continuous integration and deployment (CI/CD) workflows, benchmarking suites, and release automation for the LangGraph monorepo [/.github/workflows/ci.yml:1-198](), [/.github/workflows/release.yml:1-178](), [/.github/workflows/bench.yml:1-75](). 

As a PARENT page, this section summarizes core concepts and links to dedicated child pages for deep technical details.

For detailed information on individual topics, see:
- [Testing Infrastructure](#9.1) — Document pytest configuration, conftest fixtures, checkpointer fixtures, snapshot (`.ambr`) tests, assertion helpers, and integration test setups.
- [CI/CD Workflows](#9.2) — Document GitHub Actions workflows, change detection, lint/test matrices, integration tests, and PR automation.
- [Release Process](#9.3) — Document the release workflow, TestPyPI validation, trusted publishing to PyPI, GitHub release creation, and versioning strategy.
- [Benchmarking](#9.4) — Document the `bench/` suite and baseline/bench CI workflows.

---

## 9.1 Testing Infrastructure

The testing infrastructure ensures correctness across multiple storage backends, Python versions, and serialisation protocols [/.github/workflows/_test_langgraph.yml:14-54](). Tests are managed via `pytest` and configured per-package with shared fixtures for memory, SQLite, and Postgres checkpointers [libs/langgraph/pyproject.toml:58-60]().

**Testing Infrastructure Architecture**

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Developer / CI Runner"]
    end

    subgraph "Code Entity Space"
        Makefile["Makefile"]
        Pytest["pytest"]
        Conftest["conftest.py"]
        Checkpointers["InMemorySaver / SqliteSaver / PostgresSaver"]
        Snapshot["Syrupy Snapshot Tests (.ambr)"]
    end

    User -->|"make test"| Makefile
    Makefile -->|"uv run pytest"| Pytest
    Pytest --> Conftest
    Conftest --> Checkpointers
    Pytest --> Snapshot
```

Sources: [/.github/workflows/_test.yml:42-51](), [/.github/workflows/_test_langgraph.yml:44-46]()

For details, see [Testing Infrastructure](#9.1).

---

## 9.2 CI/CD Workflows

Continuous integration and deployment pipelines are orchestrated via GitHub Actions under `.github/workflows/` [/.github/workflows/ci.yml:1-198](). These workflows optimize resource utilization through path filtering, isolated lint matrices, and automated schema checks [/.github/workflows/ci.yml:26-157]().

**CI Pipeline Orchestration**

```mermaid
graph TD
    subgraph "Natural Language Space"
        PR["Pull Request / Push to Main"]
        ReleaseEvent["Manual Release Dispatch"]
    end

    subgraph "Code Entity Space"
        PathsFilter["dorny/paths-filter (.github/workflows/ci.yml)"]
        LintJob["_lint.yml"]
        TestJob["_test.yml"]
        IntegJob["_integration_test.yml"]
        ReleaseWorkflow["release.yml"]
    end

    PR --> PathsFilter
    PathsFilter -->|"libs/langgraph/**"| LintJob
    PathsFilter -->|"libs/cli/**"| IntegJob
    LintJob --> TestJob
    ReleaseEvent --> ReleaseWorkflow
```

Sources: [/.github/workflows/ci.yml:26-50](), [/.github/workflows/release.yml:1-10]()

For details, see [CI/CD Workflows](#9.2).

---

## 9.3 Release Process

Releases are handled via dedicated workflows supporting TestPyPI validation, trusted publishing via OIDC, and automated artifact upload [/.github/workflows/release.yml:1-178](), [/.github/workflows/_test_release.yml:1-97]().

- **Build Isolation**: Distribution packages are built using `uv build` in an isolated job to prevent credential leaks [/.github/workflows/release.yml:49-51]().
- **TestPyPI Validation**: Release candidates are pushed to TestPyPI and verified before official publishing [/.github/workflows/_test_release.yml:84-91]().
- **Trusted Publishing**: PyPI publishing uses short-lived OIDC tokens configured via `id-token: write` permissions [/.github/workflows/_test_release.yml:68-75]().

Sources: [/.github/workflows/release.yml:48-51](), [/.github/workflows/_test_release.yml:68-97]()

For details, see [Release Process](#9.3).

---

## 9.4 Benchmarking

Performance regression testing is executed via automated workflows comparing current commit metrics against a stored benchmark baseline [/.github/workflows/bench.yml:1-75](), [/.github/workflows/baseline.yml:1-37]().

- **Baseline Management**: Baseline data is saved and restored using GitHub Actions cache [/.github/workflows/bench.yml:32-40](), [/.github/workflows/baseline.yml:32-37]().
- **Execution**: Benchmarks run via `make benchmark-fast` and results are compared using `pyperf compare_to` [/.github/workflows/bench.yml:41-58]().

Sources: [/.github/workflows/bench.yml:32-58](), [/.github/workflows/baseline.yml:32-37]()

For details, see [Benchmarking](#9.4).

---

