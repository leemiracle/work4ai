<!-- source: DeepWiki mcp.deepwiki.com · repo Hurricane0698/novelwriter · page 6 Deployment & Infrastructure · fetched 2026-11-12 -->

# Deployment & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/bug_report.yml
- .github/workflows/ci-selfhost-smoke.yml
- .github/workflows/ci.yml
- Dockerfile
- scripts/selfhost_smoke.sh
- tests/test_release_pipeline_contract.py

</details>



This section provides a high-level overview of how NovelWriter (NovWr) is packaged, deployed, and validated. The infrastructure is designed to support two primary modes: **Self-host** (the default for individual users) and **Hosted** (managed environments with multi-user features).

The codebase utilizes a modern Python toolchain centered around `uv` for dependency management and a multi-stage Docker build process to ensure consistent environments across local development and production.

## Deployment Options

NovelWriter supports two main deployment strategies, controlled primarily via the `DEPLOY_MODE` environment variable [Dockerfile:62-62]().

### 1. Self-Host (Docker Compose)
This is the recommended path for most users. It uses a single container image that bundles both the FastAPI backend and the React frontend (served as static files).
*   **Data Persistence**: Relies on a host volume mount (typically `./data`) mapped to `/data` in the container [deploy/selfhost/docker-compose.yml:142-142]().
*   **Initialization**: On startup, the container runs `app.selfhost_db_bootstrap` to ensure the SQLite database and migrations are ready before starting the `uvicorn` server [Dockerfile:67-67]().
*   **Tooling**: A convenience `install.sh` script is provided to automate the setup of the Docker environment and the `novwr` CLI [scripts/selfhost_smoke.sh:104-104]().

### 2. Hosted Managed Environment
Used for multi-user instances (e.g., the public demo). This mode enables GitHub OAuth and quota management.
*   **Build Override**: The frontend is built with `VITE_DEPLOY_MODE=hosted` to enable specific UI elements like invite codes [deploy/hosted/docker-compose.yml:134-134]().
*   **Process Management**: Often managed via `systemctl` on the host, utilizing `scripts/deploy_hosted.sh` for zero-downtime-style restarts and health checks [tests/test_release_pipeline_contract.py:63-63]().

For detailed setup instructions and configuration variables, see **[Docker & Self-Host Deployment](#6.1)**.

---

## CI/CD Pipeline

The project uses GitHub Actions to enforce code quality and deployment invariants. The pipeline is split into several functional workflows.

### Continuous Integration (CI)
The primary `ci.yml` workflow runs on every push and pull request [ .github/workflows/ci.yml:3-8](). It includes:
*   **Backend Validation**: Lints with `ruff` and runs the full `pytest` suite [ .github/workflows/ci.yml:29-36]().
*   **Frontend Validation**: Runs `npm run lint` and `vitest` unit tests [ .github/workflows/ci.yml:58-62]().
*   **Invariant Gates**: Specialized tests that ensure critical logic (like bootstrap extraction) hasn't regressed [ .github/workflows/ci.yml:32-34]().
*   **E2E Testing**: Executes Playwright tests in both `mock` and `integration` modes [ .github/workflows/ci.yml:70-158]().

### Release & Mirroring
*   **Docker Publish**: Automatically builds and pushes the official image to `ghcr.io/hurricane0698/novelwriter:latest` [deploy/selfhost/docker-compose.yml:140-140]().
*   **Public Mirroring**: A specialized workflow (`mirror-public.yml`) handles the synchronization of the internal codebase to the public repository, stripping out internal deployment scripts and sensitive configurations defined in `.github/public-mirror-exclude.txt` [tests/test_release_pipeline_contract.py:45-53]().

For a deep dive into workflow triggers and release gates, see **[CI/CD Pipeline](#6.2)**.

---

## Testing Strategy

NovelWriter employs a multi-layered testing architecture to ensure stability across its complex AI and data-processing features.

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Unit/Integration** | `pytest` | Validates backend logic, ORM models, and AI prompt assembly. |
| **Frontend Unit** | `Vitest` | Tests React components and state management hooks. |
| **E2E (Mock)** | `Playwright` | Tests UI flows using MSW to mock backend responses. |
| **E2E (Integration)** | `Playwright` | Tests the UI against a live FastAPI backend (skipping real LLM calls via `E2E_SKIP_LLM`) [ .github/workflows/ci.yml:114-114](). |
| **Smoke Tests** | `bash` | Validates the `install.sh` script and Docker Compose health in a clean environment [scripts/selfhost_smoke.sh:1-150](). |

For more information on writing and running tests, see **[Testing Strategy](#6.3)**.

---

## Infrastructure Visualized

### Deployment & Environment Bridge
This diagram illustrates how environment variables and build arguments bridge the high-level deployment modes to specific code behaviors.

```mermaid
graph TD
    subgraph "Natural Language Space"
        "Self-Host Mode"
        "Hosted Mode"
    end

    subgraph "Code Entity Space"
        ENV_DEPLOY["DEPLOY_MODE (Env Var)"]
        VITE_MODE["VITE_DEPLOY_MODE (Build Arg)"]
        DB_BOOT["app.selfhost_db_bootstrap"]
        HEALTH["/api/health"]
        DOCKER["Dockerfile"]
    end

    "Self-Host Mode" -->|Sets| ENV_DEPLOY
    "Self-Host Mode" -->|Triggers| DB_BOOT
    ENV_DEPLOY -->|Used in| DOCKER
    VITE_MODE -->|Determines| "UI Features (Auth/Quota)"
    HEALTH -->|Validates| "Deployment Success"
```
**Sources:** [Dockerfile:19-22](), [Dockerfile:62-67](), [deploy/hosted/docker-compose.yml:134-134]()

### CI/CD Workflow & Artifacts
This diagram maps the CI/CD pipeline stages to the scripts and tools that execute them.

```mermaid
graph LR
    subgraph "Pipeline Stages"
        "Lint/Test"
        "Build Image"
        "Smoke Test"
        "Publish"
    end

    subgraph "Code & Tools"
        RUFF["ruff check"]
        PYTEST["pytest tests/"]
        UV_SYNC["scripts/setup_python_env.sh"]
        DOCKER_B["docker build"]
        SMOKE["scripts/selfhost_smoke.sh"]
        INSTALLER["install.sh"]
    end

    "Lint/Test" --> RUFF
    "Lint/Test" --> PYTEST
    PYTEST --> UV_SYNC
    "Build Image" --> DOCKER_B
    "Smoke Test" --> SMOKE
    SMOKE --> INSTALLER
    "Publish" --> "ghcr.io/novelwriter"
```
**Sources:** [ .github/workflows/ci.yml:26-36](), [scripts/selfhost_smoke.sh:78-104](), [tests/test_release_pipeline_contract.py:145-153]()

---

