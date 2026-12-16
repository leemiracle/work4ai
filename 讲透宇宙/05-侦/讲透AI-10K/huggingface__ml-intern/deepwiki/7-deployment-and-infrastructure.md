<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/ml-intern · page 7 Deployment and Infrastructure · fetched 2026-11-19 -->

# Deployment and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/assets/ml-intern-retirement.jpg](.github/assets/ml-intern-retirement.jpg)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [backend/retired_main.py](backend/retired_main.py)
- [backend/start.sh](backend/start.sh)
- [pyproject.toml](pyproject.toml)
- [scripts/prioritize_backlog.py](scripts/prioritize_backlog.py)
- [tests/unit/test_prioritize_backlog.py](tests/unit/test_prioritize_backlog.py)
- [uv.lock](uv.lock)

</details>



The `ml-intern` system is designed for deployment on **Hugging Face Spaces**, utilizing a containerized architecture that bridges frontend assets with a FastAPI backend [Dockerfile:1-59](). The infrastructure emphasizes reproducible builds via `uv` and robust configuration management.

## Containerization and Build Pipeline

The application is packaged using a multi-stage `Dockerfile` to optimize image size and security [Dockerfile:1-59]().

*   **Frontend Stage**: Uses `node:20-alpine` to install dependencies and build the React application into static assets [Dockerfile:2-7]().
*   **Production Stage**: Based on `python:3.12-slim` and incorporates the `uv` binary for dependency resolution [Dockerfile:10-13]().
*   **Security**: Creates a non-root user with `UID 1000`, which is required for running on Hugging Face Spaces [Dockerfile:15-16]().
*   **Asset Management**: Static files are copied into `/app/static`, while backend code is placed in `/app/backend` [Dockerfile:34-39]().

For a deep dive into the multi-stage build and environment configuration, see **[Docker and Build Process](#7.1)**.

### Build and Execution Flow
```mermaid
graph TD
    subgraph "FrontendBuild [frontend-builder]"
        A["frontend/package.json"] --> B["npm_run_build"]
        B --> C["/app/frontend/dist"]
    end

    subgraph "PythonBuild [PythonRuntime]"
        D["pyproject.toml"] --> E["uv_sync"]
        F["uv.lock"] --> E
        E --> G["/app/.venv"]
    end

    subgraph "RuntimeContainer [DockerContainer]"
        C --> H["/app/static"]
        G --> I["/app/.venv"]
        J["agent/"] --> K["/app/agent"]
        L["backend/"] --> M["/app/backend"]
        
        N["start.sh"] -- "exec" --> O["uvicorn_retired_main:app"]
    end

    O -- "serves" --> H
    O -- "imports" --> K
```
Sources: [Dockerfile:1-59](), [backend/start.sh:1-16]()

## Dependency Management

The project uses `uv` for managing Python dependencies, ensuring deterministic builds via a frozen lockfile [pyproject.toml:1-83](), [uv.lock:1-98]().

*   **Core Runtime**: Includes packages such as `fastapi`, `litellm`, and `huggingface-hub` [pyproject.toml:7-32]().
*   **Environment**: The `PYTHONPATH` is explicitly set to `/app` to ensure internal modules are discoverable [Dockerfile:51]().
*   **Locking**: The `uv.lock` file tracks exact versions and hashes for all transitive dependencies [uv.lock:1-98]().

Sources: [pyproject.toml:1-83](), [uv.lock:1-98]()

## Service Orchestration

The application entrypoint is managed by `backend/start.sh`, which launches `retired_main.py` for the hosted environment [backend/start.sh:1-16](), [backend/retired_main.py:1-42]().

*   **Port Binding**: The application listens on port `7860` [Dockerfile:55]().
*   **Graceful Failover**: In Hugging Face Spaces Dev Mode, multiple instances may be spawned simultaneously. The `start.sh` script catches port conflict errors from `uvicorn` and exits gracefully with code 0 [backend/start.sh:1-16]().

Sources: [backend/start.sh:1-16](), [backend/retired_main.py:1-42]()

## Session Persistence and Logging

To ensure that agent interactions are preserved, `ml-intern` implements structured logging and session persistence [Dockerfile:42-43]().

*   **Local Buffering**: Sessions are initially saved as JSON files in `/app/session_logs` [Dockerfile:42-43]().
*   **Asynchronous Upload**: Background workers handle data persistence without blocking the main event loop.

For details on the trajectory schema and the detached upload pattern, see **[Session Persistence and Trajectory Logging](#7.2)**.

### Trajectory Data Flow
```mermaid
graph LR
    subgraph "MemorySpace [AgentRuntime]"
        A["AgentSession"] -- "JSONDump" --> B["session_json"]
    end

    subgraph "LocalDisk [FileSystem]"
        B["/app/session_logs"]
    end

    subgraph "BackgroundWorker [Subprocess]"
        B -- "read" --> C["session_uploader.py"]
        C -- "transform" --> D["JSONLFormat"]
    end

    subgraph "CloudStorage [HuggingFaceHub]"
        D -- "HfApi.upload_file" --> E["DatasetRepository"]
    end
```
Sources: [Dockerfile:42-43](), [pyproject.toml:9-16]()

## Messaging and Notifications

The system includes a `NotificationGateway` to provide out-of-band alerts for critical agent events, such as when a tool requires manual approval or when an error occurs. 

For details on the Slack integration and notification triggers, see **[Messaging Gateway and Notifications](#7.3)**.

Sources: [.github/workflows/ci.yml:1-64]()

## Testing Infrastructure

Reliability is maintained through a CI pipeline that executes unit and integration tests on every pull request [.github/workflows/ci.yml:1-64]().

*   **CI Workflow**: Uses GitHub Actions with `astral-sh/setup-uv` to ensure consistency with production environments [.github/workflows/ci.yml:22-26]().
*   **Quality Gates**: Includes `ruff` for linting and `pytest` for functional verification [.github/workflows/ci.yml:36-40]().

For an overview of test organization and patterns, see **[Testing Infrastructure](#7.4)**.

Sources: [.github/workflows/ci.yml:1-64](), [.github/workflows/claude-review.yml:1-79]()

---

