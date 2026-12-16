<!-- source: DeepWiki mcp.deepwiki.com · repo saleor/saleor · page 8 Infrastructure and Operations · fetched 2026-11-17 -->

# Infrastructure and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/backend.env](.devcontainer/backend.env)
- [.devcontainer/common.env](.devcontainer/common.env)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/docker-compose.yml](.devcontainer/docker-compose.yml)
- [.env.example](.env.example)
- [.github/workflows/bump-dependencies.yml](.github/workflows/bump-dependencies.yml)
- [.github/workflows/check-licenses.yaml](.github/workflows/check-licenses.yaml)
- [.github/workflows/create-tag-with-release-pr.yml](.github/workflows/create-tag-with-release-pr.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/github-releases-to-discord.yml](.github/workflows/github-releases-to-discord.yml)
- [.github/workflows/graphql-inspector.yml](.github/workflows/graphql-inspector.yml)
- [.github/workflows/migrations-perf-test-check.yml](.github/workflows/migrations-perf-test-check.yml)
- [.github/workflows/migrations-perf-test.yml](.github/workflows/migrations-perf-test.yml)
- [.github/workflows/publish-containers.yml](.github/workflows/publish-containers.yml)
- [.github/workflows/publish-load-test.yml](.github/workflows/publish-load-test.yml)
- [.github/workflows/publish-main.yml](.github/workflows/publish-main.yml)
- [.github/workflows/test-env-cleanup-cron.yml](.github/workflows/test-env-cleanup-cron.yml)
- [.github/workflows/test-env-cleanup.yml](.github/workflows/test-env-cleanup.yml)
- [.github/workflows/test-env-deploy.yml](.github/workflows/test-env-deploy.yml)
- [.github/workflows/test-migrations-compatibility.yml](.github/workflows/test-migrations-compatibility.yml)
- [.github/workflows/test-semgrep-rules.yml](.github/workflows/test-semgrep-rules.yml)
- [.github/workflows/tests-and-linters.yml](.github/workflows/tests-and-linters.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [saleor/__init__.py](saleor/__init__.py)
- [saleor/graphql/core/descriptions.py](saleor/graphql/core/descriptions.py)
- [setup.cfg](setup.cfg)
- [uv.lock](uv.lock)

</details>



Saleor is a high-performance, headless e-commerce platform designed for cloud-native deployment. The infrastructure focuses on scalability, asynchronous processing, and deep observability to support enterprise-level traffic. This section covers the core operational components, including deployment workflows, background task management, and developer productivity tooling.

## Deployment and Build Process

Saleor is packaged as a containerized application using a multi-stage `Dockerfile` to ensure small, secure production images [Dockerfile:1-67](). The build process utilizes `uv` for high-performance Python dependency management [Dockerfile:12-18]() and `collectstatic` for asset preparation [Dockerfile:55]().

The application is served via an ASGI interface using `uvicorn` [Dockerfile:67](), supporting asynchronous communication required for high-concurrency GraphQL operations and webhook deliveries.

### Key Deployment Entities
| Entity | Code Reference | Description |
| :--- | :--- | :--- |
| **ASGI Application** | `saleor.asgi:application` [pyproject.toml:184]() | The entry point for the web server. |
| **Dependency Manager** | `uv` [pyproject.toml:132]() | Used for fast, reproducible environment locks. |
| **Task Runner** | `poethepoet` [pyproject.toml:125]() | Manages development tasks like `migrate`, `worker`, and `start`. |

**Sources:** [Dockerfile:1-68](), [pyproject.toml:129-211]()

## CI/CD and Testing Infrastructure

The CI/CD pipeline, powered by GitHub Actions, automates quality assurance and release orchestration. It includes specialized workflows for migration compatibility, ensuring that database changes do not break existing deployments during rolling updates.

For details, see [CI/CD and Testing Infrastructure](#8.1).

### Infrastructure-to-Code Mapping
The following diagram illustrates how CI/CD workflows interact with the codebase components.

```mermaid
graph TD
    subgraph "GitHub Actions Workflows"
        W1[".github/workflows/publish-containers.yml"]
        W2[".github/workflows/test-migrations-compatibility.yml"]
        W3[".github/workflows/test-env-deploy.yml"]
    end

    subgraph "Codebase Entities"
        C1["Dockerfile"]
        C2["pyproject.toml"]
        C3["saleor/tests/settings.py"]
        C4["manage.py"]
    end

    W1 -->|Builds| C1
    W1 -->|Checks| C2
    W2 -->|Runs| C4
    W3 -->|Uses| C3
```
**Sources:** [.github/workflows/publish-containers.yml:1-139](), [.github/workflows/test-migrations-compatibility.yml:1-73](), [.github/workflows/test-env-deploy.yml:1-166]()

## Background Tasks and Scheduling

Saleor offloads time-consuming operations to background workers using **Celery**. This includes critical e-commerce logic such as search index updates, order expiry, and webhook deliveries. The system uses **Celery Beat** for periodic scheduling of maintenance tasks.

For details, see [Background Tasks and Scheduling](#8.2).

### Task Execution Architecture
The system differentiates between the web server and the worker environment.

```mermaid
graph LR
    subgraph "Web Layer"
        ASGI["saleor.asgi:application"]
    end

    subgraph "Task Layer"
        Worker["celery worker"]
        Beat["celery beat"]
    end

    subgraph "Configuration"
        Conf["saleor.celeryconf:app"]
        Sched["saleor.schedulers.schedulers.DatabaseScheduler"]
    end

    ASGI -->|Delay Task| Conf
    Conf --> Worker
    Beat -->|Schedule| Sched
    Sched --> Conf
```
**Sources:** [pyproject.toml:186-191](), [pyproject.toml:75-76]()

## Observability and Telemetry

Saleor integrates **OpenTelemetry** (OTel) to provide deep insights into GraphQL query performance and system health. Telemetry spans track the lifecycle of requests, including database queries and external service calls, facilitating rapid debugging in distributed environments.

For details, see [Observability and Telemetry](#8.3).

**Sources:** [pyproject.toml:71-74](), [pyproject.toml:63]()

## Security and Code Quality

Code quality is enforced through a combination of static analysis tools and custom security rules. Saleor utilizes `ruff` for linting and formatting, `mypy` for type safety, and `semgrep` to catch common security pitfalls and enforce architectural patterns.

For details, see [Security and Code Quality](#8.4).

### Linting and Quality Tools
| Tool | Configuration | Purpose |
| :--- | :--- | :--- |
| **Ruff** | `.pre-commit-config.yaml` [17-22]() | Fast linting and formatting. |
| **Mypy** | `.pre-commit-config.yaml` [24-30]() | Static type checking. |
| **Semgrep** | `.semgrep/` [37-57]() | Security and pattern enforcement. |
| **Deptry** | `.pre-commit-config.yaml` [32-35]() | Dependency health checking. |

**Sources:** [.pre-commit-config.yaml:1-80](), [pyproject.toml:116](), [pyproject.toml:98]()

---

