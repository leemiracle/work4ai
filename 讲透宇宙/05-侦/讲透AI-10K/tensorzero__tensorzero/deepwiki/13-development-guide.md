<!-- source: DeepWiki mcp.deepwiki.com · repo tensorzero/tensorzero · page 13 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-fixtures-container.yml](.github/workflows/build-fixtures-container.yml)
- [.github/workflows/build-gateway-container.yml](.github/workflows/build-gateway-container.yml)
- [.github/workflows/build-gateway-e2e-container.yml](.github/workflows/build-gateway-e2e-container.yml)
- [.github/workflows/build-live-tests-container.yml](.github/workflows/build-live-tests-container.yml)
- [.github/workflows/build-mock-provider-api-container.yml](.github/workflows/build-mock-provider-api-container.yml)
- [.github/workflows/build-provider-proxy-container.yml](.github/workflows/build-provider-proxy-container.yml)
- [.github/workflows/build-ui-container.yml](.github/workflows/build-ui-container.yml)
- [.github/workflows/general.yml](.github/workflows/general.yml)
- [.github/workflows/ui-tests-e2e.yml](.github/workflows/ui-tests-e2e.yml)
- [.github/workflows/ui-tests.yml](.github/workflows/ui-tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [examples/integrations/openai-codex/README.md](examples/integrations/openai-codex/README.md)
- [ui/Dockerfile](ui/Dockerfile)
- [ui/entrypoint.sh](ui/entrypoint.sh)
- [ui/fixtures/Dockerfile.unit](ui/fixtures/Dockerfile.unit)

</details>



This guide provides an overview of TensorZero's development infrastructure, testing strategy, and contribution workflows. It is intended for contributors who want to understand how to build, test, and submit changes to the TensorZero codebase.

For detailed documentation on:
- Testing infrastructure and test profiles → see [Testing Infrastructure](#13.1)
- CI/CD pipelines and automation → see [CI/CD Pipeline](#13.2)
- Setting up your development environment → see [Contributing Guide](#13.3)

## Development Workflow Overview

TensorZero uses a comprehensive development workflow that integrates local testing, automated CI/CD, and multi-environment validation. The workflow is designed to catch issues early and ensure code quality before merging.

```mermaid
flowchart TB
    Dev["Developer<br/>Local Machine"]
    PreCommit["pre-commit hooks<br/>.pre-commit-config.yaml"]
    LocalTests["Local Testing<br/>cargo test-unit<br/>cargo test-e2e"]
    Push["Push to GitHub"]
    GHA["GitHub Actions<br/>.github/workflows/general.yml"]
    MergeQueue["Merge Queue<br/>Additional Validation"]
    
    Dev -->|"git commit"| PreCommit
    PreCommit -->|"All hooks pass"| Push
    PreCommit -->|"Failures"| Dev
    Dev -->|"Manual testing"| LocalTests
    LocalTests -->|"Failures"| Dev
    Push --> GHA
    GHA -->|"Merge queue"| MergeQueue
    
    subgraph "Pre-commit Validation"
        PreCommit
    end
    
    subgraph "CI/CD Pipeline"
        GHA
        MergeQueue
    end
```

**Sources:** [.pre-commit-config.yaml:1-31](), [.github/workflows/general.yml:1-50]()

## Testing Architecture

TensorZero employs a multi-layered testing strategy with different test profiles for different scenarios. Tests are organized using `cargo-nextest` with custom profiles and aliases defined for various environments.

### Test Hierarchy

```mermaid
graph TB
    AllTests["All Tests"]
    
    UnitTests["Unit Tests<br/>cargo test-unit"]
    E2ETests["E2E Tests<br/>cargo test-e2e"]
    ClickHouseTests["ClickHouse Tests<br/>detect-changes filter"]
    UITests["UI Tests<br/>pnpm ui:test"]
    
    AllTests --> UnitTests
    AllTests --> E2ETests
    AllTests --> ClickHouseTests
    AllTests --> UITests
    
    UnitTests -->|"No network"| LibTests["Library Tests"]
    E2ETests -->|"Requires"| DB["Postgres or ClickHouse"]
    ClickHouseTests -->|"Matrix"| CHVersions["Multiple ClickHouse<br/>versions: lts, latest"]
    
    subgraph "Test Execution"
        UnitTests
        E2ETests
        UITests
    end
```

**Sources:** [CONTRIBUTING.md:103-192](), [.github/workflows/general.yml:48-74](), [.github/workflows/ui-tests.yml:31-33]()

### Test Commands and Aliases

The codebase defines several standard commands for running different test suites:

| Command | Purpose |
|-------|---------|
| `cargo test-unit` | Library and binary unit tests, no network required [CONTRIBUTING.md:105-109]() |
| `cargo test-e2e` | End-to-end tests requiring a running gateway and database [CONTRIBUTING.md:127-130]() |
| `cargo run-e2e` | Launch the gateway in testing mode for E2E validation [CONTRIBUTING.md:121-125]() |
| `pnpm ui:test` | Runs the UI test suite against a live gateway and Postgres [`.github/workflows/ui-tests.yml:132-136`]() |
| `uv run pytest` | Runs Python client tests [CONTRIBUTING.md:173-175]() |

**Sources:** [CONTRIBUTING.md:105-175](), [.github/workflows/ui-tests.yml:132-136]()

## Test Environment Setup

TensorZero uses Docker Compose to orchestrate test dependencies, including databases and mock providers.

### E2E Test Environment

```mermaid
graph TB
    TestRunner["Test Runner<br/>cargo / pnpm / pytest"]
    Gateway["Gateway Container<br/>tensorzero/gateway-dev"]
    ClickHouse["ClickHouse<br/>clickhouse:lts or latest"]
    MockProvider["Mock Provider API<br/>tensorzero/mock-provider-api"]
    Fixtures["Fixtures Container<br/>tensorzero/fixtures"]
    UI["UI Container<br/>tensorzero/ui-dev"]
    
    TestRunner -->|"HTTP requests"| Gateway
    Gateway --> ClickHouse
    Gateway -->|"Mock mode"| MockProvider
    
    Fixtures -->|"Load test data"| ClickHouse
    UI -->|"Observability"| ClickHouse
    
    subgraph "Test Dependencies"
        Gateway
        ClickHouse
        MockProvider
        Fixtures
        UI
    end
```

**Sources:** [.github/workflows/ui-tests-e2e.yml:62-87](), [.github/workflows/ui-tests.yml:110-131]()

### Fixture Loading Process

Test fixtures are managed via a dedicated `fixtures` container. The process involves:

1. Starting core dependencies (ClickHouse, Mock Provider) [.github/workflows/ui-tests.yml:129-130]().
2. Running the `fixtures` container to apply SQL and data migrations.
3. Using environment variables like `TENSORZERO_DOWNLOAD_FIXTURES_WITHOUT_CREDENTIALS` to handle public vs private data access [.github/workflows/ui-tests-e2e.yml:182-182]().
4. Setting up a local mock provider to simulate LLM responses without external network calls [.github/workflows/ui-tests-e2e.yml:119-121]().

**Sources:** [.github/workflows/ui-tests-e2e.yml:164-183](), [.github/workflows/ui-tests.yml:110-131]()

## CI/CD Pipeline Architecture

TensorZero uses GitHub Actions for comprehensive validation. Workflows are modularized using `workflow_call`.

### GitHub Actions Workflow

The primary checks are defined in [.github/workflows/general.yml](). Key jobs include:

| Job Name | Purpose |
|----------|---------|
| `check-version-consistency` | Validates version parity across Cargo.toml and Dockerfiles [.github/workflows/general.yml:75-94]() |
| `check-if-edited-then-edit` | Validates markers requiring coordinated multi-file edits [.github/workflows/general.yml:98-124]() |
| `check-docker-compose-commit` | Validates all docker-compose files with freshly built images [.github/workflows/general.yml:128-175]() |
| `ui-tests` | Matrix of UI tests across ClickHouse versions [.github/workflows/ui-tests.yml:25-33]() |
| `build-gateway-container` | Builds the development gateway image [.github/workflows/build-gateway-container.yml:12-50]() |
| `build-ui-container` | Builds the development UI image [.github/workflows/build-ui-container.yml:12-50]() |

**Sources:** [.github/workflows/general.yml:1-175](), [.github/workflows/ui-tests.yml:1-33]()

## Container Build Process

TensorZero uses multi-stage Docker builds to optimize for development and production.

### UI Container Build Stages

The UI Dockerfile [ui/Dockerfile:1-113]() implements a sophisticated build pipeline:

1. **base**: Sets up Node.js 24 and `pnpm` [ui/Dockerfile:6-9]().
2. **dependencies-env**: Separates `development` and `production` dependency installation [ui/Dockerfile:12-33]().
3. **tensorzero-node-build-env**: A Rust-based stage that compiles the NAPI-RS bindings for Node.js [ui/Dockerfile:36-50]().
4. **build-env**: Combines the Node source with the compiled Rust bindings to run the UI build [ui/Dockerfile:53-70]().
5. **ui (final)**: The runtime image containing only production assets and the built application [ui/Dockerfile:73-113]().

**Sources:** [ui/Dockerfile:1-113]()

## Pre-commit Hooks

The project enforces strict quality standards via `pre-commit` [.pre-commit-config.yaml:1-193]().

Key hooks include:
- **Rust**: `cargo-fmt`, `cargo-clippy`, and `cargo-deny` for security/license checks [.pre-commit-config.yaml:34-53]().
- **UI/Node**: `oxfmt` for formatting and `eslint`/`tsc` for linting and type checking across `ui`, `openai-node`, and `tensorzero-node` [.pre-commit-config.yaml:55-166]().
- **Python**: `ruff` for linting/formatting and `nb-clean` for cleaning Jupyter notebooks [.pre-commit-config.yaml:168-181]().
- **Helm**: `helm-schema` to validate Kubernetes values [.pre-commit-config.yaml:182-192]().

**Sources:** [.pre-commit-config.yaml:1-193]()

---

