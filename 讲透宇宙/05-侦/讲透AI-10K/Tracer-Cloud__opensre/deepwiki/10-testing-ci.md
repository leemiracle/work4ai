<!-- source: DeepWiki mcp.deepwiki.com · repo Tracer-Cloud/opensre · page 10 Testing & CI · fetched 2026-11-19 -->

# Testing & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/test_scope_rules.py](.github/ci/test_scope_rules.py)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CI.md](CI.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [SETUP.md](SETUP.md)
- [docs/good-first-issues/README.md](docs/good-first-issues/README.md)
- [infrastructure/deployment/packaging/sync_release_version.py](infrastructure/deployment/packaging/sync_release_version.py)
- [mypy.ini](mypy.ini)
- [pyproject.toml](pyproject.toml)
- [pytest.ini](pytest.ini)
- [ruff.toml](ruff.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/packaging/test_sync_release_version.py](tests/packaging/test_sync_release_version.py)
- [tests/quality/test_pytest_duplicate_module_collection.py](tests/quality/test_pytest_duplicate_module_collection.py)
- [tests/shared/infrastructure_sdk/outputs/tracer-lambda.json](tests/shared/infrastructure_sdk/outputs/tracer-lambda.json)
- [tests/shared/infrastructure_sdk/outputs/tracer-prefect-ecs.json](tests/shared/infrastructure_sdk/outputs/tracer-prefect-ecs.json)
- [tests/shared/infrastructure_sdk/resources/lambda_.py](tests/shared/infrastructure_sdk/resources/lambda_.py)
- [tests/shared/test_surface_border.py](tests/shared/test_surface_border.py)
- [tests/utils/alert_factory/__init__.py](tests/utils/alert_factory/__init__.py)
- [tests/utils/alert_factory/factory.py](tests/utils/alert_factory/factory.py)
- [tests/utils/alert_factory/factory_test.py](tests/utils/alert_factory/factory_test.py)
- [tests/utils/alert_factory/formatters/__init__.py](tests/utils/alert_factory/formatters/__init__.py)
- [tests/utils/alert_factory/formatters/grafana.py](tests/utils/alert_factory/formatters/grafana.py)
- [tests/utils/alert_factory/intent.py](tests/utils/alert_factory/intent.py)
- [tests/utils/conftest.py](tests/utils/conftest.py)
- [uv.lock](uv.lock)

</details>



This page provides a high-level overview of the OpenSRE project's testing infrastructure and continuous integration (CI) pipeline. The goal is to ensure the reliability, correctness, and performance of the AI SRE agent across various scenarios, from unit-level validation to end-to-end simulations against live infrastructure.

The testing strategy is organized into distinct tiers, each serving a specific purpose, and is tightly integrated with GitHub Actions for automated validation.

## Test Suite Organization & Fixtures

The OpenSRE test suite is structured to provide comprehensive coverage, ranging from isolated unit tests to complex end-to-end scenarios. Tests are organized mirroring the source code structure where appropriate, and `conftest.py` files provide shared fixtures and utilities.

Key aspects of the test suite include:
*   **`tests/` layout by area**: Tests for `surfaces/cli/` are found in `tests/cli/`, and so on, ensuring a clear mapping between source code and its corresponding tests [CONTRIBUTING.md:117-118]().
*   **`conftest` fixtures**: Shared pytest fixtures are defined in `tests/conftest.py` to provide consistent test environments and resources, such as isolated home directories for tests [tests/conftest.py:87-138]().
*   **Alert Factory**: The `tests/utils/alert_factory/factory.py` module provides a programmatic way to create complex alert intents, which are crucial for testing the agent's ability to process and respond to various incident scenarios [tests/utils/alert_factory/factory.py:1-20]().
*   **Infrastructure SDK Resources**: Tests leverage the Infrastructure SDK to manage and interact with simulated or real cloud resources, ensuring that the agent's interactions with external systems are robust.
*   **Quality Tests**: These include checks for umbrella names, duplicate module collection, and border tests to enforce architectural boundaries.
*   **Border Tests**: `tests/shared/test_surface_border.py` specifically validates import boundaries, ensuring that modules adhere to the defined architectural layers [tests/shared/test_surface_border.py:1-10]().
*   **E2E Suites**: Comprehensive end-to-end tests cover critical functionalities like installation, quickstart flows, Grafana validation, and integrations with various tools (Tempo, Trello, Posthog). These often involve setting up and tearing down live infrastructure.
*   **Benchmarks**: Dedicated benchmarks evaluate the performance and accuracy of the agent, particularly its LLM interactions and tool-calling capabilities.

For a detailed breakdown of the test suite organization and available fixtures, see [Test Suite Organization & Fixtures](#10.1).

Sources: [CONTRIBUTING.md:117-118](), [tests/conftest.py:87-138](), [tests/utils/alert_factory/factory.py:1-20](), [tests/shared/test_surface_border.py:1-10]()

## GitHub Actions Workflows & Sharding

The continuous integration (CI) process for OpenSRE is managed through GitHub Actions, defined primarily in `.github/workflows/ci.yml`. This pipeline automates testing, quality checks, and release processes.

Key features of the CI pipeline include:
*   **`ci.yml` jobs**: The main CI workflow orchestrates various jobs, including static analysis (`quality-static`), type checking (`quality-typecheck`), and parallelized test execution (`test`) [.github/workflows/ci.yml:28-117]().
*   **Duration-balanced sharding**: To optimize test execution time, tests are sharded across multiple GitHub Actions runners. This sharding is dynamically balanced based on historical test durations, recorded in `pytest-file-durations.json`, and managed by `tests/ci_sharding.py` [.github/workflows/ci.yml:118-183]().
*   **Test scope rules**: The CI defines rules for which tests are run based on changes in a pull request, allowing for faster feedback loops. The `test-scope` Makefile target helps developers run only affected tests locally [Makefile:114-117]().
*   **Windows CI labels**: While the primary CI runs on Ubuntu, specific tests can be triggered on Windows runners using the `ci:windows` label, providing platform-specific validation [SETUP.md:32-33]().
*   **Release and release-safety workflows**: Separate workflows handle the release process, including building Python distributions and binaries, and ensuring the safety and integrity of releases [.github/workflows/release.yml:1-197]().
*   **CodeQL**: Static analysis for security vulnerabilities and code quality is performed using CodeQL, running after merges to `main` and on a weekly schedule [CI.md:61-68]().
*   **Installer canary**: Automated checks validate the integrity and functionality of the installer.
*   **Telemetry integrity**: Tests ensure that telemetry data is correctly captured and transmitted.
*   **PR automation scripts and templates**: Scripts and templates are used to automate aspects of the pull request workflow, including checks and reviews.
*   **Pre-commit config**: Local pre-commit hooks are installed via `make install-hooks` to enforce code quality standards before commits are pushed [Makefile:175-176]().

For a deeper dive into the GitHub Actions workflows and test sharding mechanisms, see [GitHub Actions Workflows & Sharding](#10.2).

### CI Pipeline Overview

The following diagram illustrates the high-level flow of the CI pipeline, showing how different checks and test stages are orchestrated.

```mermaid
graph TD
    A[Push or Pull Request] --> B{Detect Source Changes};

    subgraph "Static Analysis & Type Checking"
        B -- "Source Changed" --> C[Install uv & Python];
        C --> D[Run Quality Static Checks];
        C --> E[Run Quality Type Checks];
    end

    subgraph "Test Execution"
        E --> F[Install Dependencies (dev extra)];
        F --> G[Report Pytest Timing Snapshot Health];
        G --> H[Test Sharding (ci_sharding.py)];
        H -- "Distribute Tests" --> I(Test Job: tools-runtime-1);
        H -- "Distribute Tests" --> J(Test Job: cli-runtime-1);
        H -- "Distribute Tests" --> K(Test Job: integrations-and-misc-1);
        H -- "Distribute Tests" --> L(Test Job: ...);
    end

    subgraph "Release & Security"
        M[CI Workflow Completed] --> N{Release Workflow Triggered};
        N -- "Success on main" --> O[Prepare Release Metadata];
        O --> P[Verify Release (Lint, Typecheck, Smoke Tests)];
        P --> Q[Build Python Distribution];
        P --> R[Build Binaries (PyInstaller)];
        M --> S[CodeQL Analysis];
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [.github/workflows/ci.yml:28-183](), [SETUP.md:32-33](), [Makefile:114-117](), [Makefile:175-176](), [.github/workflows/release.yml:1-197](), [CI.md:61-68]()

### Test Scope and Execution

The `Makefile` provides several targets for running tests, allowing developers to focus on specific areas or run the full suite.

```mermaid
graph TD
    subgraph "Local Development"
        A[make install] --> B[uv sync --frozen --extra dev];
        B --> C[make lint];
        C --> D[make format-check];
        D --> E[make typecheck];
        E --> F[make test-cov];
        F --> G[make test-scope];
        G -- "Affected files" --> H[pytest tests/cli/test_.py];
        G -- "Affected files" --> I[pytest tests/tools/ -k "test_registry"];
    end

    subgraph "CI/CD"
        J[make test-full] --> K[pytest -v];
        J --> L[make test-cov];
        L -- "Coverage report" --> M[pytest -n auto --cov=...];
        J --> N[make test-cli-smoke];
        N --> O[pytest tests/cli/test_smoke.py];
        J --> P[make test-grafana];
        P --> Q[pytest tests/e2e/grafana_validation/test_grafana_cloud_queries.py];
    end
```
Sources: [Makefile:103-127](), [CONTRIBUTING.md:127-143]()

---

