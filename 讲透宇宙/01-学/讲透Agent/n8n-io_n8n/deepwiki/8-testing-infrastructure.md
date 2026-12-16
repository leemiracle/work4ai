<!-- source: DeepWiki mcp.deepwiki.com · repo n8n-io/n8n · page 8 Testing Infrastructure · fetched 2026-11-13 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/WORKFLOWS.md](.github/WORKFLOWS.md)
- [.github/actions/setup-nodejs/action.yml](.github/actions/setup-nodejs/action.yml)
- [.github/scripts/db-test-matrix.mjs](.github/scripts/db-test-matrix.mjs)
- [.github/scripts/db-test-matrix.test.mjs](.github/scripts/db-test-matrix.test.mjs)
- [.github/test-metrics/e2e-impact-map.json](.github/test-metrics/e2e-impact-map.json)
- [.github/workflows/build-base-image.yml](.github/workflows/build-base-image.yml)
- [.github/workflows/ci-master.yml](.github/workflows/ci-master.yml)
- [.github/workflows/ci-pull-requests.yml](.github/workflows/ci-pull-requests.yml)
- [.github/workflows/docker-build-push.yml](.github/workflows/docker-build-push.yml)
- [.github/workflows/docker-build-smoke.yml](.github/workflows/docker-build-smoke.yml)
- [.github/workflows/release-push-to-channel.yml](.github/workflows/release-push-to-channel.yml)
- [.github/workflows/test-db-reusable.yml](.github/workflows/test-db-reusable.yml)
- [.github/workflows/test-e2e-coverage-nightly.yml](.github/workflows/test-e2e-coverage-nightly.yml)
- [.github/workflows/test-linting-reusable.yml](.github/workflows/test-linting-reusable.yml)
- [.github/workflows/test-unit-reusable.yml](.github/workflows/test-unit-reusable.yml)
- [.github/workflows/test-workflow-scripts-reusable.yml](.github/workflows/test-workflow-scripts-reusable.yml)
- [docker/images/n8n-base/Dockerfile](docker/images/n8n-base/Dockerfile)
- [docker/images/n8n/Dockerfile](docker/images/n8n/Dockerfile)
- [docker/images/runners/Dockerfile](docker/images/runners/Dockerfile)
- [docker/images/runners/Dockerfile.distroless](docker/images/runners/Dockerfile.distroless)
- [packages/@n8n/backend-test-utils/src/test-db.ts](packages/@n8n/backend-test-utils/src/test-db.ts)
- [packages/cli/vitest.config.integration.testcontainers.ts](packages/cli/vitest.config.integration.testcontainers.ts)
- [packages/nodes-base/nodes/N8n/test/N8n.api-coverage.test.ts](packages/nodes-base/nodes/N8n/test/N8n.api-coverage.test.ts)
- [packages/quality/testing/janitor/README.md](packages/quality/testing/janitor/README.md)
- [packages/quality/testing/janitor/src/cli.ts](packages/quality/testing/janitor/src/cli.ts)
- [packages/quality/testing/janitor/src/cli/arg-parser.ts](packages/quality/testing/janitor/src/cli/arg-parser.ts)
- [packages/quality/testing/janitor/src/cli/help.ts](packages/quality/testing/janitor/src/cli/help.ts)
- [packages/quality/testing/janitor/src/core/affected-packages-analyzer.test.ts](packages/quality/testing/janitor/src/core/affected-packages-analyzer.test.ts)
- [packages/quality/testing/janitor/src/core/affected-packages-analyzer.ts](packages/quality/testing/janitor/src/core/affected-packages-analyzer.ts)
- [packages/quality/testing/janitor/src/core/global-triggers.ts](packages/quality/testing/janitor/src/core/global-triggers.ts)
- [packages/quality/testing/janitor/src/core/read-lockfile-impact.test.ts](packages/quality/testing/janitor/src/core/read-lockfile-impact.test.ts)
- [packages/quality/testing/janitor/src/core/read-lockfile-impact.ts](packages/quality/testing/janitor/src/core/read-lockfile-impact.ts)
- [packages/quality/testing/janitor/src/core/scope-analyzer.test.ts](packages/quality/testing/janitor/src/core/scope-analyzer.test.ts)
- [packages/quality/testing/janitor/src/core/scope-analyzer.ts](packages/quality/testing/janitor/src/core/scope-analyzer.ts)
- [packages/quality/testing/janitor/src/core/test-run.test.ts](packages/quality/testing/janitor/src/core/test-run.test.ts)
- [packages/quality/testing/janitor/src/core/test-run.ts](packages/quality/testing/janitor/src/core/test-run.ts)
- [packages/quality/testing/janitor/src/core/test-scoped-runner.ts](packages/quality/testing/janitor/src/core/test-scoped-runner.ts)
- [packages/quality/testing/test-impact/src/index.ts](packages/quality/testing/test-impact/src/index.ts)
- [scripts/dockerize-n8n.mjs](scripts/dockerize-n8n.mjs)
- [scripts/smoke-n8n-image.mjs](scripts/smoke-n8n-image.mjs)
- [turbo.json](turbo.json)

</details>



This page provides an overview of n8n's testing strategy, the tools utilized across the monorepo (such as Jest, Vitest, and Playwright), test organization, and coverage collection. n8n employs a multi-layered testing architecture spanning fast unit tests, integration tests, containerized infrastructure validations, and end-to-end (E2E) browser automation.

For detailed technical specifications, mocking strategies, and deep dives into specific domains, refer to the child pages:
- [Testing Strategy and Tools](#8.1) — Document testing philosophy, Jest vs Vitest usage, test containers, mocking strategies, test utilities, the `@n8n/backend-test-utils` package, the `quality/` directory tooling (efficiency, policy, environments), janitor tooling, the mutation health testing system, and the benchmark tool.
- [E2E Testing with Playwright](#8.2) — Explain Playwright test setup, page object model (`CanvasPage`, `NodeDetailsViewPage`, etc.), the Playwright janitor for architecture enforcement, distributed test execution, coverage collection and impact maps, and test patterns.
- [Unit and Integration Testing](#8.3) — Detail unit test patterns, integration test setup, database test containers and DB test matrix, testing CLI commands, the evaluation/test-runner system for workflow testing, and the test-definitions API.

---

## Testing Strategy Overview

n8n’s testing infrastructure blends fast-running unit tests with comprehensive integration and E2E tests that simulate real-world user scenarios and complex infrastructure deployments. The system supports testing against both local development servers and isolated containerized environments.

The layered test pyramid is organized as follows:

| Level           | Tools               | Location / Key Packages                | Purpose                                                                                  |
|-----------------|---------------------|--------------------------------------|------------------------------------------------------------------------------------------|
| **Unit**        | Vitest / Jest       | `packages/*`                         | Fast, isolated tests validating logic and individual unit behavior.                      |
| **Integration** | Jest + Testcontainers | `packages/cli/test`                  | Validates database migrations, service interactions, and CLI commands.                   |
| **E2E**         | Playwright          | `packages/quality/testing/playwright` | Full user flows such as the canvas, Node Details View (NDV), and settings.               |
| **Infrastructure** | Playwright + `n8n-containers` | `packages/quality/testing/playwright` | Validates deployment topologies like Postgres, queue mode, and multi-main HA setups.     |
| **Performance** | Playwright + Autocannon | `packages/quality/testing/playwright/tests/performance` | Measures memory consumption and throughput benchmarking under load.                      |

The approach ensures comprehensive coverage from fast feedback cycles during development through to realistic, high-fidelity E2E and infrastructure validation in CI.

For details on testing philosophy, Vitest/Jest configuration, and mocking strategies, see [Testing Strategy and Tools](#8.1).

Sources:  
[packages/@n8n/vitest-config/frontend.ts:1-84](),  
[packages/@n8n/vitest-config/node.ts:1-98]()

---

## Test Execution Architecture

The testing infrastructure ties together natural language test definitions, user interface interactions, and backend REST API calls to validate system behavior comprehensively.

### Playwright Test Orchestration

The central orchestrator in E2E tests is the `n8n` fixture, which provides structured access to application UI interactions via a rich Page Object Model (POM). This abstraction maps natural language test steps directly to underlying code entities.

**Title: Playwright Test Orchestration Flow**

```mermaid
graph TD
    subgraph "Natural Language Space (Test Spec)"
        Test["E2E Test Case"]
        POM["Page Object Model"]
    end

    subgraph "Code Entity Space (n8n Application)"
        n8nPage["n8nPage class"]
        CanvasPage["CanvasPage class"]
        NodeDetailsViewPage["NodeDetailsViewPage class"]
        ApiHelpers["ApiHelpers class"]
        
        REST["REST API /rest/*"]
        Vue["Vue.js Components"]
    end

    Test --> POM
    POM --> n8nPage
    n8nPage --> CanvasPage
    n8nPage --> NodeDetailsViewPage
    n8nPage --> ApiHelpers
    
    CanvasPage -->|Interacts| Vue
    NodeDetailsViewPage -->|Interacts| Vue
    ApiHelpers -->|Calls| REST
```

- **`CanvasPage`**: Manages node-related UI operations like adding, deleting, and executing workflow nodes.
- **`NodeDetailsViewPage` (NDV)**: Enables parameter editing, expression evaluations, and pinned data management.
- **`ApiHelpers`**: Provides programmatic access to n8n backend REST endpoints, facilitating fast test setup and teardown.

For detailed patterns on page objects and test execution, see [E2E Testing with Playwright](#8.2).

Sources:  
[packages/frontend/editor-ui/src/__tests__/setup.ts:107-133]()

---

## Containerized Testing Infrastructure

To verify n8n across multiple deployment modes and configurations, the framework leverages container orchestration, which provisions stacks containing n8n mains, workers, Redis queues, Postgres databases, and auxiliary services.

### Container Stack Orchestration

**Title: Container Stack Orchestration Architecture**

```mermaid
graph LR
    subgraph "Infrastructure Definitions"
        Stack["createN8NStack()"]
        Config["N8NConfig interface"]
        Registry["SERVICE_REGISTRY"]
    end

    subgraph "Docker Entity Space"
        DB["PostgreSQL Container"]
        Queue["Redis (Bull) Container"]
        Main1["n8n Main 1"]
        Main2["n8n Main 2"]
        Worker["n8n Worker"]
    end

    Config -->|Defines| Stack
    Stack -->|Orchestrates| DB
    Stack -->|Orchestrates| Queue
    Stack -->|Orchestrates| Main1
    Stack -->|Orchestrates| Main2
    Stack -->|Orchestrates| Worker
    Registry -->|Provides| DB
    Registry -->|Provides| Queue
```

- The `N8NConfig` interface encapsulates cluster topology, resource constraints, and environment variables.
- The orchestrated stack allows spinning up isolated environments to validate SQLite vs. Postgres, direct mode vs. queue mode with Bull/Redis, and high availability multi-main setups.

For further details on containerized integration testing and DB matrices, see [Unit and Integration Testing](#8.3).

Sources:  
[turbo.json:117-128]()

---

## Tooling, Utilities, and Coverage Collection

n8n incorporates robust static analysis and coverage tools across its testing pipelines to maintain code health:

- **Architecture Enforcement (`@n8n/playwright-janitor`)**: Ensures coding standards and test suite hygiene, including discouraging global locators in favor of container-scoped selectors to prevent flaky tests. This is handled by the `playwright_janitor` hook in `lefthook.yml` [lefthook.yml:89-94]().
- **Performance Benchmarking**: Runs performance suites using task definitions configured within Turborepo and specialized test packages.
- **Coverage Collection**: Uses Chromium's native V8 code coverage alongside coverage reporting utilities to aggregate backend unit, integration, and E2E test coverage. Coverage files are typically excluded from version control in `.gitignore`.  
  See coverage-related settings in: [packages/@n8n/vitest-config/frontend.ts:51-56](),  
  [packages/@n8n/vitest-config/node.ts:70-78](),  
  [.gitignore:8-9]().

For details on test utilities and code health analysis tooling, see [Testing Strategy and Tools](#8.1).

Sources:  
[lefthook.yml:89-94](),  
[packages/@n8n/vitest-config/frontend.ts:51-56](),  
[packages/@n8n/vitest-config/node.ts:70-78](),  
[.gitignore:8-9](),  
[turbo.json:85-114]()

---

## Continuous Integration (CI) and Execution Modes

Testing runs continuously within GitHub Actions pipelines, coordinated with test orchestration and path filtering services.

Key operational features include:
- **Dynamic Worker Scaling**: Worker count is determined based on available CPU cores, capped for local runs and opened fully in CI for parallelism [packages/@n8n/vitest-config/node.ts:47-51]().
- **Automatic Backend Provisioning**: When no external base URL is provided, the backend server is started automatically and health checks are performed before tests proceed. Database initialization helpers manage clean state creation for integration runs [.github/workflows/test-db-reusable.yml:36-93]().
- **Multi-Project Test Matrix**: Defines projects covering SQLite, PostgreSQL, queue mode, and multi-main configurations with appropriate test containers and environment variants [.github/workflows/test-db-reusable.yml:36-55]().

For deeper coverage of CI workflows, see [Testing Strategy and Tools](#8.1) and [E2E Testing with Playwright](#8.2).

Sources:  
[packages/@n8n/vitest-config/node.ts:47-51](),  
[.github/workflows/ci-pull-requests.yml:1-70](),  
[.github/workflows/test-unit-reusable.yml:71-119](),  
[.github/workflows/test-db-reusable.yml:36-93]()

---

## Further Reading

- [Testing Strategy and Tools](#8.1)  
- [E2E Testing with Playwright](#8.2)  
- [Unit and Integration Testing](#8.3)

---

