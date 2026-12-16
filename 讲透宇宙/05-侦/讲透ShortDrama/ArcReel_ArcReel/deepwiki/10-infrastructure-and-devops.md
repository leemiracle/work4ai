<!-- source: DeepWiki mcp.deepwiki.com · repo ArcReel/ArcReel · page 10 Infrastructure and DevOps · fetched 2026-11-12 -->

# Infrastructure and DevOps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/codeql.yml
- .github/workflows/docker-edge.yml
- .github/workflows/docker-release.yml
- .github/workflows/market-publish-index.yml
- .github/workflows/market-validate.yml
- .github/workflows/release-please.yml
- .github/workflows/test.yml
- Dockerfile

</details>



This page provides a high-level overview of the ArcReel infrastructure and DevOps practices, describing the continuous integration and delivery (CI/CD) pipeline, containerization strategy, testing infrastructure, and documentation site management. These systems work together to ensure code quality, deployment reliability, and ease of contribution. For detailed information, each sub-topic links to corresponding child pages.

---

## System Lifecycle and Tooling

ArcReel's infrastructure relies on a modern, consistent toolchain that covers both backend and frontend workflows, creating reproducible builds and reliable deployments.

| Component                | Tooling                       | Purpose                                                                                  |
|-------------------------|------------------------------|------------------------------------------------------------------------------------------|
| **Backend Runtime**      | `python 3.12`                | Core runtime environment for the FastAPI server and domain logic [Dockerfile:25-58]()   |
| **Package Management**   | `uv`                         | Python dependency and virtualenv manager; also orchestrates CLI tooling [Dockerfile:57-58]()  |
| **Frontend Runtime**     | `Node.js 22`                 | Builds the React + Vite single-page application (SPA) [Dockerfile:4-20]()               |
| **Frontend Dependency**  | `pnpm`                       | Fast and reliable package manager for the frontend [Dockerfile:15-16]()                 |
| **Database Migrations**  | `Alembic`                    | Handles SQL schema versioning and migrations [lib/db/__init__.py:18-27]()                |
| **CI Automation**        | `GitHub Actions`             | Orchestrates builds, linting, testing, security scans, and docker image publishing [.github/workflows/test.yml:1-115]() |

These components synergize to maintain code health and streamline deployments.

**Sources:** [Dockerfile:4-58](), [lib/db/__init__.py:18-27](), [.github/workflows/test.yml:1-115]().

---

## Containerization and Deployment

ArcReel is containerized for easy, consistent deployment environments. The project uses a multi-stage Docker build process capturing both frontend assets and backend dependencies.

### Build and Runtime Image

- **Multi-Stage Dockerfile:** 
  - Stage 1 uses `node:22-slim` to build the React SPA frontend with `pnpm` and outputs static assets.
  - Stage 2 uses `python:3.12-slim` to prepare the runtime image installing necessary system dependencies such as `ffmpeg`, `bubblewrap`, and `socat` for media processing and sandboxing [Dockerfile:4-83]().

- **Python Dependency Management:** Dependencies are installed via `uv sync` from the `pyproject.toml` and `uv.lock` files, leveraging cached layers and excluding development dependencies for production [Dockerfile:57-58]().

- **Volumes and Health:** The container creates directories `projects/` and `vertex_keys/` for persistent data storage and exposes port `1241` with a health check endpoint `/health` to confirm the backend’s responsiveness [Dockerfile:73-80]().

### Deployment Strategies

- **Single-Container vs Multi-Container:** 
  For development or lightweight usage, a SQLite-backed single container setup suffices. For production, PostgreSQL is recommended with a multi-container orchestrated approach using Docker Compose.

- **Legacy Migration Support:** A script `migrate_sqlite_to_orm.py` facilitates migrating legacy SQLite project files to the new unified ORM database schema [scripts/migrate_sqlite_to_orm.py:1-13]().

- **Multi-Architecture Docker Images:** GitHub Actions build and publish images supporting `linux/amd64` and `linux/arm64` via Docker Buildx, pushing to both GitHub Container Registry (GHCR) and Docker Hub with automated Trivy vulnerability scans at multiple levels [.github/workflows/docker-edge.yml:1-132](), [.github/workflows/docker-release.yml:1-178]().

**Diagram: Deployment Artifacts and Code Entity Relationships**

```mermaid
graph TD
    subgraph "Deployment_Space"
        DC["docker-compose.yml / deploy/ compose files"]
        DF["Dockerfile (multi-stage build)"]
        ENV[".env (configuration)"]
    end

    subgraph "Code_Entity_Space"
        DB_E["lib.db.engine.async_engine (DB engine)"]
        APP["server.app:app (FastAPI app)"]
        MIG["scripts.migrate_sqlite_to_orm.py (legacy migration)"]
        LS["server.app:lifespan (app startup/shutdown)"]
    end

    DC -->|Starts container| DF
    DF -->|Launches service| APP
    ENV -->|Configures DB connection| DB_E
    APP -->|Exposes API on port 1241| PORT["Port 1241"]
    LS -->|Initializes DB engine| DB_E
    MIG -->|Migrates data to| DB_E
```

**Sources:** [Dockerfile:4-83](), [scripts/migrate_sqlite_to_orm.py:1-13](), [server/app.py:43-52](), [lib/db/engine.py:5-20]().

For deployment details, multi-arch publishing, volume mounting, and environment configuration, see **[Docker and Deployment](#10.1)**.

---

## CI/CD Pipelines and Static Analysis

ArcReel maintains a robust GitHub Actions workflow that runs on pushes to `main`, pull requests, and scheduled nightly triggers.

### Workflow Highlights

- **Domain-Specific Filtering:** Changes are analyzed by domain (backend, frontend, docker, website), allowing selective job execution for efficiency [.github/workflows/test.yml:26-78]().

- **Static Analysis and Security:**
  - `ruff`: Python linting and formatting checks 
  - `basedpyright`: Type checking for the backend code 
  - `lint-imports`: Enforces import-layering boundaries 
  - `deptry`: Detects unused or missing dependencies 
  - `zizmor`: Security-oriented workflow audit 
  - `CodeQL`: Deep security scanning on both Python and Typescript [.github/workflows/test.yml:100-114](), [.github/workflows/codeql.yml:1-88]().

- **Testing Matrix:** Backend tests are run in unit and integration modes with concurrency and test isolation. Frontend tests and typechecks also run conditionally depending on detected code changes [.github/workflows/test.yml:135-179]().

- **Release Versioning:** `release-please` manages semantic version tagging and changelog generation automatically when merging release pull requests or pushing version tags [.github/workflows/release-please.yml:1-68]().

**Diagram: CI/CD Quality Gates Mapping**

```mermaid
graph LR
    subgraph "CI Workflow"
        GHA_Backend["GitHub Actions (Backend jobs)"]
        GHA_Frontend["GitHub Actions (Frontend jobs)"]
        Security["CodeQL & Security Scans"]
    end

    subgraph "Codebase Checks"
        RUFF["ruff (Python lint/format)"]
        TYPECHK["basedpyright (Python typecheck)"]
        IMP_LINT["lint-imports (layering checks)"]
        DEPTRY["deptry (dependency hygiene)"]
        ZIZMOR["zizmor (workflow audit)"]
        PYTEST["pytest (unit & integration tests)"]
        CODEQL["CodeQL analysis (security)"]
    end

    GHA_Backend --> RUFF
    GHA_Backend --> TYPECHK
    GHA_Backend --> IMP_LINT
    GHA_Backend --> DEPTRY
    GHA_Backend --> PYTEST
    GHA_Backend --> CODEQL
    GHA_Frontend --> CODEQL
    GHA_Frontend --> ZIZMOR
```

**Sources:** [.github/workflows/test.yml:25-114](), [.github/workflows/codeql.yml:1-88](), [.github/workflows/release-please.yml:1-68]().

For complete CI/CD workflow details, domain filters, versioning, and security audits, see **[CI/CD Pipelines and Release](#10.2)**.

---

## Testing Infrastructure and Test Strategy

ArcReel enforces a comprehensive testing strategy to maintain code correctness, coverage, and robustness.

### Test Tiers and Coverage

- **Unit and Integration Tests:** Backend tests (both unit and integration) cover core domain logic, API routers, and data handling. Tests run with `pytest`, using multiprocessing and markers for fine control [.github/workflows/test.yml:135-179]().

- **Database Compatibility:** Tests run against both SQLite and PostgreSQL to ensure migration consistency and compatibility, verified with Alembic-based schema upgrades and downgrades [.github/workflows/test.yml:188-200]().

- **Frontend Testing:** Frontend code uses strong typing (via `pnpm typecheck`) and lint rules before production builds, ensuring UI correctness and consistency [.github/workflows/test.yml:99-105]().

- **Test Hygiene:** Custom scripts like `scripts/audit_tests.py` enforce standards and detect inactive tests. Mutation testing using `mutmut` is documented in the child pages for deep quality feedback.

- **Mocked Media Testing:** End-to-end tests generate minimal valid `ffmpeg` video artifacts with the `lavfi` filter to simulate real media pipeline effects without heavy dependencies [tests/conftest.py:30-50]().

**Sources:** [.github/workflows/test.yml:115-180](), [tests/conftest.py:30-50]().

For thorough exploration of test marker enforcement, fixture usage, frontend test setup, and mutation testing, see **[Testing Infrastructure](#10.3)**.

---

## Documentation Site and Contribution Workflow

ArcReel hosts its documentation site using Docusaurus, supporting bilingual (Chinese-English) content with local search and continuous quality checks.

- **Site Organization:** The `/website` directory contains the Docusaurus site configuration, markdown docs, and translation lock files to maintain consistency in multilingual content.

- **Consistency and Scanning:** Scripts scan markdown for broken links, language consistency, and formatting to maintain high documentation quality.

- ** CONTRIBUTING.md Synchronization:** The contributor guide is kept synchronized with repo changes to onboard new developers effectively.

- **Contributor Quality Gates:** Pull requests are enforced with linting, testing, and CI gates, ensuring contributions meet the project’s standards.

For details on the documentation site setup, scripts, and quality gates, see **[Documentation Site and Contribution Workflow](#10.4)**.

---

# Summary of Infrastructure and DevOps Subsystems

```mermaid
graph LR
    subgraph "Natural Language Topics"
        Docker["Docker and Deployment (#10.1)"]
        CICD["CI/CD Pipelines and Release (#10.2)"]
        Tests["Testing Infrastructure (#10.3)"]
        Docs["Documentation Site & Contribution (#10.4)"]
    end

    subgraph "Codebase Files and Entities"
        DockerfileFile["Dockerfile"]
        DockerWorkflows[".github/workflows/docker-edge.yml / docker-release.yml"]
        CIWorkflows[".github/workflows/test.yml / codeql.yml / release-please.yml"]
        TestCode["tests/ / scripts/audit_tests.py"]
        DocsConfig["website/ Docusaurus config"]
    end

    Docker --> DockerfileFile
    Docker --> DockerWorkflows
    CICD --> CIWorkflows
    Tests --> TestCode
    Docs --> DocsConfig
```

This diagram bridges the high-level system topics to their concrete code implementations and workflow files, helping developers quickly locate relevant infrastructure code.

---

For in-depth exploration of these topics, see the linked child pages:

- [Docker and Deployment](#10.1) — Details the multi-stage Dockerfile, compose files, multi-arch image publishing, Trivy vulnerability scanning, environment examples, and deployment instructions.
- [CI/CD Pipelines and Release](#10.2) — Documents the GitHub Actions workflows covering domain filtering, static analysis tools, test matrices, CodeQL scans, nightly runs, market integration, and release automation with release-please.
- [Testing Infrastructure](#10.3) — Explains the layered testing strategy (unit, integration, e2e), fixtures, frontend testing setup with Vitest, coverage gating, audit scripts, and mutation testing runbook.
- [Documentation Site and Contribution Workflow](#10.4) — Covers Docusaurus site config and scripts, bilingual docs maintenance, local search integration, markdown consistency checks, and contribution quality gates.

---

**Sources:**  
[.github/workflows/test.yml:1-200](), [.github/workflows/codeql.yml:1-88](), [.github/workflows/release-please.yml:1-68](),  
[.github/workflows/docker-edge.yml:1-132](), [.github/workflows/docker-release.yml:1-178](),  
[Dockerfile:1-83](), [scripts/migrate_sqlite_to_orm.py:1-13](), [server/app.py:39-52](), [lib/db/engine.py:1-20](),  
[tests/conftest.py:30-54](), [website/ (config files and scripts)].

---

