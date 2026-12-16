<!-- source: DeepWiki mcp.deepwiki.com · repo onyx-dot-app/onyx · page 11 Development and Operations · fetched 2026-11-19 -->

# Development and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/.env.k8s.template](.vscode/.env.k8s.template)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [backend/alembic/README.md](backend/alembic/README.md)
- [backend/alembic/versions/6a804aeb4830_duplicated_no_harm_user_file_migration.py](backend/alembic/versions/6a804aeb4830_duplicated_no_harm_user_file_migration.py)
- [backend/alembic/versions/9aadf32dfeb4_add_user_files.py](backend/alembic/versions/9aadf32dfeb4_add_user_files.py)
- [backend/onyx/auth/email_utils.py](backend/onyx/auth/email_utils.py)
- [backend/scripts/dev_celery_reload.py](backend/scripts/dev_celery_reload.py)
- [backend/tests/external_dependency_unit/craft_helm/test_object_store_wait_render.py](backend/tests/external_dependency_unit/craft_helm/test_object_store_wait_render.py)
- [backend/tests/integration/tests/indexing/file_connector/test_files/.onyx_metadata.json](backend/tests/integration/tests/indexing/file_connector/test_files/.onyx_metadata.json)
- [backend/tests/unit/onyx/auth/test_email_archive_bcc.py](backend/tests/unit/onyx/auth/test_email_archive_bcc.py)
- [backend/tests/unit/onyx/auth/test_smtp_no_auth.py](backend/tests/unit/onyx/auth/test_smtp_no_auth.py)
- [cli/internal/deploy/deployfiles/embedded/docker_compose/README.md](cli/internal/deploy/deployfiles/embedded/docker_compose/README.md)
- [cli/internal/deploy/deployfiles/embedded/docker_compose/env.prod.template](cli/internal/deploy/deployfiles/embedded/docker_compose/env.prod.template)
- [deployment/README.md](deployment/README.md)
- [deployment/docker_compose/README.md](deployment/docker_compose/README.md)
- [deployment/helm/MIGRATION.md](deployment/helm/MIGRATION.md)
- [deployment/helm/charts/onyx/templates/minio-retired-pvc.yaml](deployment/helm/charts/onyx/templates/minio-retired-pvc.yaml)
- [deployment/helm/dev/k8s-up.sh](deployment/helm/dev/k8s-up.sh)
- [deployment/helm/dev/values-localdev.yaml](deployment/helm/dev/values-localdev.yaml)

</details>



This page presents a high-level overview of the development workflow, tooling, testing infrastructure, and operational procedures within the Onyx codebase. It is intended as a starting point for developers and operators, linking to more detailed child pages that cover specific topics thoroughly.

---

## 11.1 Development Setup

Onyx development relies on a set of core external services such as PostgreSQL, OpenSearch, Redis, and MinIO. These are typically run in Docker containers for local development convenience and reproducibility. The backend uses Python 3.13 with `uv` as the package manager, while the frontend depends on `bun` for JavaScript dependencies. A `.devcontainer` setup exists to provide a standardized development environment within VS Code or compatible editors.

Developers leverage `uv` for creating isolated virtual environments and synchronized dependency installations, and must install Playwright for browser testing and web connector support. For frontend dependencies, `bun install` is run inside the `onyx/web` directory.

For detailed step-by-step instructions, debugging setups, and usage of the `ods` CLI development tools, please refer to **[Development Setup](#11.1)**.

**Sources:** [CONTRIBUTING.md:78-180](), [.devcontainer/devcontainer.json:1-42](), [.github/workflows/pr-quality-checks.yml:32-38]()

---

## 11.2 Dependency Management

The Onyx backend uses `uv` to manage Python dependencies via `pyproject.toml` and associated `uv.lock` lockfiles, supporting multiple dependency groups (backend, dev, model_server). The locked dependencies are exported to `requirements/*.txt` for Docker image builds and CI usage. The frontend dependency graph is managed separately via Bun’s `package.json` and `bun.lockb`.

Pre-commit hooks automate the syncing of dependency definitions and lockfiles, using Dependabot to keep third-party packages up to date.

### Dependency and Build Artifact Pipeline

```mermaid
graph TD
  subgraph PythonDependencyFlow["uv"]
    PT["pyproject.toml"] --> UL["uv.lock"]
    UL -- "uv sync" --> VENV[".venv"]
    UL -- "uv build" --> CLI_WHL["onyx-cli"]
  end
  subgraph FrontendDependencyFlow["bun"]
    PJ["web/package.json"] --> PL["web/bun.lockb"]
    PL -- "bun install" --> NM["web/node_modules"]
  end
  subgraph DockerRequirementExports
    UL -- "uv export --group backend" --> REQ_DEF["backend/requirements/default.txt"]
    UL -- "uv export --group dev" --> REQ_DEV["backend/requirements/dev.txt"]
    UL -- "uv export --group model_server" --> REQ_MS["backend/requirements/model_server.txt"]
  end
  REQ_DEF --> DOCKER_B["BackendDockerImage"]
  REQ_MS --> DOCKER_M["ModelServerDockerImage"]
```

For full details on dependency configuration, locking, and how dependency updates are automated, see **[Dependency Management](#11.2)**.

**Sources:** [CONTRIBUTING.md:99-153](), [.pyproject.toml:1-203](), [.pre-commit-config.yaml:7-60]()

---

## 11.3 Docker Build System

Onyx uses multi-stage Dockerfiles tailored for its main service components: the backend API server, the frontend Next.js web app, and the AI model server. This segregates build contexts and dependencies for optimized container sizing and security.

The build orchestration is automated via a `docker-bake.hcl` HCL file to define complex multi-platform builds and push strategies. Images are hardened by pinning base image digests and applying security best practices in the Dockerfiles.

For an in-depth explanation of the Docker architecture, image build stages, and security hardening, consult **[Docker Build System](#11.3)**.

**Sources:** [.github/workflows/deployment.yml:75-80](), [.github/workflows/pr-playwright-tests.yml:117]()

---

## 11.4 Testing Infrastructure

Onyx features an extensive automated test suite spanning frontend and backend layers:

| Test Layer        | Framework  | Coverage / Purpose                         |
|-------------------|------------|-------------------------------------------|
| **Unit Tests**    | `pytest`   | Core backend logic and API endpoint validation [.github/workflows/pr-python-tests.yml:81]() |
| **Connector Tests** | `pytest` | Integration tests for 60+ third-party connectors within the backend [.github/workflows/pr-python-connector-tests.yml:3-8]() |
| **Integration v2** | `pytest`  | End-to-end multi-service scenarios including DB, Vespa, and Redis [.github/workflows/pr-integration-tests.yml:101-120]() |
| **End-to-End & Visual** | `Playwright` | Frontend acceptance tests with UI interaction and visual regression [.github/workflows/pr-playwright-tests.yml:112-121]() |
| **Jest**          | `Jest`     | Frontend unit tests on React components and utilities |

### Testing Architecture Overview

```mermaid
graph TD
  subgraph CIRunners["GitHubActions"]
    PR["PullRequestEvent"] --> Filter["dorny/paths-filter"]
    Filter --> Audit["ods audit gate"]
    Audit --> Pytest["pytest (Unit/Integration)"]
    Audit --> Playwright["Playwright (E2E)"]
  end

  subgraph BackendServices
    Pytest -- "SQLAlchemy ORM" --> Postgres[("PostgreSQL")]
    Pytest -- "VespaClient" --> Vespa[("VespaOpenSearch")]
    Pytest -- "RedisPool" --> Redis[("RedisCache")]
    Playwright -- "API Calls" --> FastAPI["FastAPI Server"]
  end

  subgraph ExternalMocks
    Pytest -- "pytest-mock" --> MockLLM["MockLLMAPI"]
    Pytest -- "responses" --> MockConnectors["MockConnectors"]
  end
```

For details on running tests, writing mocks, and CI integration, please see **[Testing Infrastructure](#11.4)**.

**Sources:** [.github/workflows/pr-python-tests.yml:81](), [.github/workflows/pr-python-connector-tests.yml:3-8](), [.github/workflows/pr-integration-tests.yml:101-120](), [.github/workflows/pr-playwright-tests.yml:112-121]()

---

## 11.5 Code Quality and Pre-commit Hooks

Code quality in Onyx is maintained by an extensive pre-commit pipeline incorporating multiple linters, formatters, and scanners:

- Backend Python code uses `ruff` for linting and formatting, and `ty` for static type checking via type annotations.
- Frontend code formatting and linting is handled by `oxfmt` and `oxlint`.
- Secret scanning is performed by `ripsecrets` to prevent accidental leakage of credentials.
- Storybook and preview workflows are integrated for UI component quality.
- Dedicated conventions and guidelines are documented in the `AGENTS.md` file.

Developers run pre-commit hooks locally, and these run automatically on CI pull requests, enforcing consistency and preventing regressions.

For setup instructions and a full list of configured hooks and linters, see **[Code Quality and Pre-commit Hooks](#11.5)**.

**Sources:** [.pre-commit-config.yaml:105-184]()

---

## 11.6 CI/CD and Release Automation

Continuous integration workflows in GitHub Actions automate pull request validation, security auditing, and test execution as described above. Release automation includes:

- Tagging and packaging Helm charts for Kubernetes deployment.
- Publishing CLI tools and devtooling releases.
- Automated cherry-pick management using the `ods` command-line helper.
- Deployment gating and canary release workflows.

These automation scripts coordinate ensuring code quality, environment correctness, and streamlined delivery to production and staging targets.

For configuration details and workflow definitions, see **[CI/CD and Release Automation](#11.6)**.

**Sources:** [.github/workflows/deployment.yml:1-157]()

---

## 11.7 Load Testing and Profiling

Onyx performance testing uses Locust-based load tests simulating concurrent user workloads for chat and search functionalities. A mock LLM server is employed to avoid external API costs and uncertainties.

Metrics are collected via Prometheus, and Grafana dashboards visualize system health and bottlenecks in both local and staging environments. The profiling stack also supports fine-grained CPU and memory profiling for backend services.

For load test scenarios, setup, and profiling workflows, see **[Load Testing and Profiling](#11.7)**.

**Sources:** [.pyproject.toml:187-192]()

---

# Bridging Natural Language to Code Entities

### Diagram 1: Onyx System Components to Core Code Entities

```mermaid
graph TD
  UI["OnyxUI"] -->|API calls| API["FastAPI (backend/onyx/apis/routes)"]
  API --> DB["PostgreSQL (backend/onyx/db/models)"]
  API --> Cache["Redis (backend/onyx/redis)"]
  API --> Search["VespaOpenSearch (backend/onyx/search)"]
  API --> Store["MinIO (backend/onyx/blobstore)"]
  API --> Worker["Celery (backend/celery_tasks)"]
  Worker --> Connectors["Connectors (backend/onyx/connectors)"]
  Worker --> Indexing["IndexingPipeline (backend/onyx/tasks/indexing)"]
  API --> ModelServer["ModelServer (backend/onyx/model_server)"]
```

This diagram clarifies the relationship between the frontend UI, backend services, data storage, indexing and background workers, and model serving components with their corresponding code modules.

---

### Diagram 2: Development Tooling and Testing Entities

```mermaid
graph TD
  SourceCode["SourceCode"] -->|Install| UV["uv (pyproject.toml)"]
  SourceCode -->|Install| BUN["bun (web/package.json)"]
  UV --> VirtualEnv[".venv"]
  BUN --> NodeModules["node_modules"]
  UV --> DockerRequires["requirements"]
  UV --> Testing["pytest (backend/tests)"]
  UV --> PrecommitHooks["PreCommit (.pre-commit-config.yaml)"]
  PrecommitHooks --> CodeQuality["LintersAndScanners"]
  Testing --> CICD["GitHubActions (.github/workflows)"]
  CICD --> ReleaseAutomation["ReleaseAutomation"]
```

This illustrates how dependency management, testing, and code quality tools interact in the development flow and continuous integration pipelines.

---

This page serves as the master overview for Onyx development and operational workflows. For specific instructions, tool usage, and reference documentation, consult the linked child pages.

# Child Pages for Further Detail

- [Development Setup](#11.1)
- [Dependency Management](#11.2)
- [Docker Build System](#11.3)
- [Testing Infrastructure](#11.4)
- [Code Quality and Pre-commit Hooks](#11.5)
- [CI/CD and Release Automation](#11.6)
- [Load Testing and Profiling](#11.7)

---

**Sources:**  
[CONTRIBUTING.md:78-180](), [.pyproject.toml:1-203](), [.uv.lock:1-20](), [.pre-commit-config.yaml:7-184](), [.github/workflows/pr-quality-checks.yml:32-38](), [.github/workflows/pr-python-tests.yml:81](), [.github/workflows/pr-python-connector-tests.yml:3-8](), [.github/workflows/pr-integration-tests.yml:101-120](), [.github/workflows/pr-playwright-tests.yml:112-121](), [.github/workflows/deployment.yml:1-157]()

---

