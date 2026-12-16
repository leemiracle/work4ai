<!-- source: DeepWiki mcp.deepwiki.com · repo allenai/vla-evaluation-harness · page 8 Testing and CI · fetched 2026-11-13 -->

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/leaderboard-validate.yml](.github/workflows/leaderboard-validate.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/update-data.yml](.github/workflows/update-data.yml)
- [experiments/measure_inference_delay.py](experiments/measure_inference_delay.py)
- [leaderboard/scripts/update_citations.py](leaderboard/scripts/update_citations.py)
- [tests/conftest.py](tests/conftest.py)

</details>



The `vla-evaluation-harness` employs a multi-layered testing strategy to ensure the reliability of the evaluation pipeline, the integrity of communication protocols, and the validity of benchmark configurations. The infrastructure is built on `pytest` for unit/integration testing, a custom smoke testing framework, and GitHub Actions quality gates.

For comprehensive details on unit and integration coverage, see [Unit and Integration Tests](#8.1). For details on automated enforcement and workflow pipelines, see [CI/CD Workflows](#8.2).

## Core Test Suite

The primary test suite utilizes `pytest` alongside `anyio` to handle asynchronous testing of WebSocket connections and concurrent episode execution [pyproject.toml:13-25](). These tests focus on the internal logic of the harness components, ranging from connection resilience to resource allocation.

To facilitate testing without requiring live model weights or heavy simulation environments, the suite uses test doubles defined in `tests/conftest.py`, such as `EchoModelServer` [tests/conftest.py:77-81]() and `RandomActionModelServer` [tests/conftest.py:84-94]().

**Smoke Test Discovery Logic**
```mermaid
graph TD
    subgraph "CLI Space"
        CMD["vla-eval test"] -- "discovers" --> ST["SmokeTest Object"]
    end

    subgraph "Registry Space"
        ST -- "references" --> BR["BENCHMARK_REGISTRY"]
        ST -- "references" --> SR["SERVER_REGISTRY"]
    end

    subgraph "Execution Space"
        BR -- "triggers" --> DK["Docker Container"]
        SR -- "triggers" --> UV["uv run Model Script"]
    end

    style CMD stroke-width:2px
    style ST stroke-dasharray: 5 5
```
Sources: [tests/conftest.py:77-94](), [.github/workflows/ci.yml:1-40]().

## Smoke Testing Framework

Beyond standard unit tests, the `vla-eval test` command provides a specialized smoke testing infrastructure. This system discovers and executes high-level integration tests to validate model servers and Dockerized benchmarks prior to full evaluation runs.

Categories include configuration validation, server reachability checks, and single-episode benchmark execution inside isolated container runtimes.

Sources: [.github/workflows/ci.yml:27-39]()

## CI Quality Gates

The project enforces strict quality standards through GitHub Actions workflows defined under `.github/workflows/` [.github/workflows/ci.yml:1-40](). Static analysis, type checking, and unit tests run automatically on every pull request.

**CI Pipeline and Quality Gates**
```mermaid
graph LR
    subgraph "CI Pipeline .github/workflows/ci.yml"
        PR["Pull Request"] --> TY["ty check"]
        PR --> RUFF["ruff check"]
        PR --> PYTEST["pytest tests/"]
    end

    style PR stroke-width:2px
```
Sources: [.github/workflows/ci.yml:1-39]()

For details on the specific GitHub Actions configurations, see [CI/CD Workflows](#8.2).

---

