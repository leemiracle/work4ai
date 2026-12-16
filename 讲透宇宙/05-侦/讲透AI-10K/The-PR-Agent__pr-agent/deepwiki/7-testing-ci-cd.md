<!-- source: DeepWiki mcp.deepwiki.com · repo The-PR-Agent/pr-agent · page 7 Testing & CI/CD · fetched 2026-11-19 -->

# Testing & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-test.yaml](.github/workflows/build-and-test.yaml)
- [.github/workflows/code_coverage.yaml](.github/workflows/code_coverage.yaml)
- [.github/workflows/docs-ci.yaml](.github/workflows/docs-ci.yaml)
- [.github/workflows/e2e_tests.yaml](.github/workflows/e2e_tests.yaml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [codecov.yml](codecov.yml)

</details>



The PR-Agent testing strategy is designed to ensure reliability across multiple Git providers and LLM backends. It utilizes a layered approach combining fast-running unit tests, comprehensive end-to-end (E2E) integration tests, and automated CI/CD workflows to maintain code quality and coverage.

## Testing Strategy Overview

The codebase employs three primary levels of verification:
1.  **Unit Tests**: Focused on individual components such as YAML parsing, token counting, and diff processing logic.
2.  **End-to-End (E2E) Tests**: Verify the full request lifecycle by interacting with real Git provider APIs (GitHub, GitLab, Bitbucket).
3.  **Health Tests**: Specialized integration checks used to verify connectivity and basic functionality of LLM providers.

For detailed information on specific test suites, see:
*   **[Unit Tests](#7.1)**: Key test files, patterns, and local execution.
*   **[End-to-End & Integration Tests](#7.2)**: Provider-specific E2E suites and health checks.

### Testing Infrastructure

Tests are primarily executed within a Dockerized environment to ensure consistency between local development and CI. The `test` target in the `docker/Dockerfile` is used to run `pytest` suites [.github/workflows/build-and-test.yaml:28-40]().

**Code Entity to Test Space Mapping**

The following diagram illustrates how core system components are validated by specific test suites:

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        A["YAML/JSON_Parsers"]
        B["TokenHandler"]
        C["Diff_Processing_Pipeline"]
        D["GitProvider_Implementations"]
    end

    subgraph "Test_Suites"
        UT["pytest_tests/unittest"]
        E2E["pytest_tests/e2e_tests"]
    end

    A --> UT
    B --> UT
    C --> UT
    D --> E2E
```
**Sources:** [.github/workflows/build-and-test.yaml:39](), [.github/workflows/e2e_tests.yaml:35-45]()

---

## CI/CD Workflows

PR-Agent uses GitHub Actions to automate building, testing, and deployment.

### Build and Test
The primary CI workflow triggers on every push or pull request to the `main` branch [.github/workflows/build-and-test.yaml:3-9](). It builds a development Docker image tagged as `pragent/pr-agent:test` and executes the unit test suite [.github/workflows/build-and-test.yaml:31-39]().

### Code Coverage
Coverage is tracked using `pytest-cov` and reported via Codecov. The workflow runs unit tests, generates a `coverage.xml` report, and uploads it to the Codecov platform [.github/workflows/code_coverage.yaml:40-51](). Coverage status is configured in `codecov.yml` [.codecov.yml:1-6]().

### E2E Test Automation
E2E tests are typically triggered manually via `workflow_dispatch` due to their reliance on external provider tokens and secrets [.github/workflows/e2e_tests.yaml:4](). These tests verify the GitHub App, GitLab Webhook, and Bitbucket App integrations using secrets like `TOKEN_GITHUB`, `TOKEN_GITLAB`, `BITBUCKET_USERNAME`, and `BITBUCKET_PASSWORD` [.github/workflows/e2e_tests.yaml:35-45]().

### Documentation CI
Changes to the `docs/` directory trigger a specialized workflow that builds and deploys the documentation portal using `mkdocs-material` to GitHub Pages [.github/workflows/docs-ci.yaml:1-33]().

**CI/CD Pipeline Flow**

```mermaid
graph LR
    subgraph "Triggers"
        PR["Pull_Request"]
        Push["Push_to_Main"]
        Manual["workflow_dispatch"]
    end

    subgraph "GitHub_Actions"
        Build["docker_build_target_test"]
        Unit["pytest_unittest"]
        Cov["codecov_action"]
        E2E_Run["pytest_e2e_tests"]
    end

    PR --> Build
    Push --> Build
    Build --> Unit
    Unit --> Cov
    Manual --> E2E_Run
```
**Sources:** [.github/workflows/build-and-test.yaml:3-12](), [.github/workflows/code_coverage.yaml:1-13](), [.github/workflows/e2e_tests.yaml:1-9]()

---

## Pre-commit Hooks

To maintain code standards before commits are pushed, the project includes a pre-commit configuration. While the specific `.pre-commit-config.yaml` content is handled locally, the CI includes a `pre-commit.yml` workflow available for manual dispatch to ensure environment-agnostic linting [.github/workflows/pre-commit.yml:5-17]().

**Sources:** [.github/workflows/pre-commit.yml:1-18]()

---

