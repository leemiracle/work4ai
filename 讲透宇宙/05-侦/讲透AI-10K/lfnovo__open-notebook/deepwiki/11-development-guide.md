<!-- source: DeepWiki mcp.deepwiki.com · repo lfnovo/open-notebook · page 11 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [api/routers/auth.py](api/routers/auth.py)
- [cubic.yaml](cubic.yaml)
- [docs/7-DEVELOPMENT/contributing.md](docs/7-DEVELOPMENT/contributing.md)
- [docs/7-DEVELOPMENT/development-setup.md](docs/7-DEVELOPMENT/development-setup.md)
- [docs/7-DEVELOPMENT/index.md](docs/7-DEVELOPMENT/index.md)
- [docs/7-DEVELOPMENT/maintainer-guide.md](docs/7-DEVELOPMENT/maintainer-guide.md)
- [docs/7-DEVELOPMENT/quick-start.md](docs/7-DEVELOPMENT/quick-start.md)
- [open_notebook/AGENTS.md](open_notebook/AGENTS.md)

</details>



This guide provides comprehensive information for developers who want to contribute to Open Notebook, set up a local development environment, or understand the codebase architecture. It covers prerequisites, project structure, development workflows, code quality standards, and testing practices.

**Scope**: This page provides an overview of development practices and links to detailed guides. For specific topics, see:
- [Development Setup](#11.1) — Step-by-step guide to setting up local development environment with all services
- [Project Structure](#11.2) — Overview of the repository structure, key directories (`api`, `open_notebook`, `commands`, `prompts`, `scripts`, `docs`), and file organization
- [Development Workflows](#11.3) — Document `Makefile` commands, change playbooks, maintainer gotchas, local vs containerized development, and testing workflows
- [Frontend Development](#11.4) — Guide to frontend development including hot reload, component development, Vitest testing, and conventions in `frontend/AGENTS.md`
- [Backend Development](#11.5) — Guide to backend development including API development, LangGraph workflows, prompts, and database migrations
- [Code Quality & CI/CD](#11.6) — Document linting (Ruff), type checking (MyPy), testing (Pytest/Vitest), GitHub Actions workflows, issue templates, and the release process
- [Architecture Decision Records](#11.7) — Summarize the ADRs in `docs/7-DEVELOPMENT/decisions` covering encryption, migration granularity, scoped search, design tokens, and error contracts

---

## Development Environment Overview

Open Notebook uses a multi-service development architecture with hot-reloading for both frontend and backend. The development setup runs services directly on the host (except SurrealDB) for easier debugging and faster iteration.

### Development Architecture Diagram

```mermaid
graph TB
    subgraph "Developer Workstation"
        Editor[Editor] -->|Edit Code| Frontend[frontend/]
        Editor -->|Edit Code| API[api/main.py]
        Editor -->|Edit Code| Worker[commands/]
        Browser[Browser] -->|HTTP GET /| Frontend
        Browser -->|HTTP /api/*| API
    end
    
    subgraph "Development Services Host"
        NextDev["Next.js Dev Server"] -- "npm run dev Port 3000" --> Frontend
        FastAPI["FastAPI Server api/main.py"] -- "uvicorn api.main:app Port 5055" --> API
        WorkerProc["surreal-commands worker"] -- "--import-modules commands" --> Worker
    end
    
    subgraph "Development Services Docker"
        DB["SurrealDB surrealdb/surrealdb:v2 Port 8000"]
    end
    
    subgraph "Development Tools"
        UV["uv sync / uv run"]
        Make["Makefile targets"]
        Ruff["ruff check --fix"]
        MyPy["mypy ."]
    end
    
    Frontend -->|Proxy /api/*| API
    API -->|SurrealQL| DB
    Worker -->|SurrealQL| DB
    
    Make -->|Start/Stop| Frontend
    Make -->|Start/Stop| API
    Make -->|Start/Stop| Worker
    Make -->|Start/Stop| DB
```

Sources: [AGENTS.md:9-18](), [docs/7-DEVELOPMENT/development-setup.md:130](), [docs/7-DEVELOPMENT/development-setup.md:130]()

---

## Development Stack & Technologies

Open Notebook uses a modern Python/TypeScript stack with specific tooling choices for developer productivity:

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Backend Language** | Python 3.11+ | API and background processing [docs/7-DEVELOPMENT/development-setup.md:18]() |
| **Backend Framework** | FastAPI (`api/main.py`) | REST API server with auto-docs [AGENTS.md:9]() |
| **Frontend Framework** | Next.js 16 (React 19) | Modern UI with App Router [AGENTS.md:9]() |
| **Database** | SurrealDB v2 | Graph database with vector support [AGENTS.md:9]() |
| **Package Manager** | uv | Fast Python dependency management [docs/7-DEVELOPMENT/development-setup.md:19]() |
| **AI Abstraction** | Esperanto (`open_notebook/ai/`) | Multi-provider AI integration [docs/7-DEVELOPMENT/index.md:40]() |
| **Workflow Orchestration** | LangGraph (`open_notebook/graphs/`) | State machine workflows [AGENTS.md:29]() |
| **Background Jobs** | surreal-commands (`commands/`) | Async task queue for long-running jobs [AGENTS.md:15]() |
| **Linting/Formatting** | Ruff | Python code quality [AGENTS.md:23]() |
| **Type Checking** | MyPy | Static type analysis [AGENTS.md:24]() |

Sources: [AGENTS.md:9-24](), [docs/7-DEVELOPMENT/development-setup.md:18-21](), [docs/7-DEVELOPMENT/index.md:40]()

---

## Quick Start for Developers

The fastest way to get started with development:

### Prerequisites

Before starting, ensure you have:
- **Python 3.11 or 3.12** [docs/7-DEVELOPMENT/development-setup.md:18]()
- **Node.js 20.9+** with npm [docs/7-DEVELOPMENT/development-setup.md:20]()
- **Docker** with Compose plugin (for SurrealDB) [docs/7-DEVELOPMENT/development-setup.md:21]()
- **uv** package manager [docs/7-DEVELOPMENT/development-setup.md:19]()

### Initial Setup

```bash
# 1. Clone repository
git clone https://github.com/lfnovo/open-notebook.git
cd open-notebook

# 2. Install Python dependencies with uv
uv sync

# 3. Install frontend dependencies
cd frontend && npm install && cd ..

# 4. Copy environment template
cp .env.example .env

# 5. Start all services (database, API, worker, frontend)
make start-all
```

Sources: [docs/7-DEVELOPMENT/development-setup.md:24-45](), [docs/7-DEVELOPMENT/development-setup.md:63]()

---

## Repository Structure & Code Entities

The repository is organized into functional areas separating the core logic, API, and frontend.

### System Mapping: Code Entities to Domain Space

```mermaid
graph TD
    subgraph "Repository Root"
        Root[open-notebook/] --> OpenNotebookDir[open_notebook/]
        Root --> FrontendDir[frontend/]
        Root --> ApiDir[api/]
        Root --> CommandsDir[commands/]
        Root --> TestsDir[tests/]
        Root --> DocsDir[docs/]
    end
    
    subgraph "Backend Core open_notebook/"
        OpenNotebookDir --> AiLogic[open_notebook/ai/]
        OpenNotebookDir --> DomainModels[open_notebook/domain/]
        OpenNotebookDir --> GraphWorkflows[open_notebook/graphs/]
        OpenNotebookDir --> DbLayer[open_notebook/database/]
    end
    
    subgraph "Key Code Entities"
        ApiDir -. "api/routers/"
        DomainModels -. "ObjectModel RecordModel Credential"
        GraphWorkflows -. "source.py chat.py ask.py"
        DbLayer -. "repository.py async_migrate.py"
        AiLogic -. "ModelManager key_provider.py"
        CommandsDir -. "embedding_commands.py podcast_commands.py"
        TestsDir -. "pytest tests/"
    end
```

Sources: [AGENTS.md:5](), [docs/7-DEVELOPMENT/index.md:11-12]()

---

## Code Quality Standards

Open Notebook enforces code quality through automated tooling defined in the `Makefile` and pre-commit hooks.

### Linting & Formatting
The project uses **Ruff** for fast linting and formatting. It targets the entire project and applies fixes automatically.
```bash
uv run ruff check . --fix
uv run ruff format .
```
Sources: [AGENTS.md:23](), [.pre-commit-config.yaml:23-34]()

### Type Checking
**MyPy** is used for static type analysis across the Python codebase.
```bash
uv run python -m mypy .
```
Sources: [AGENTS.md:23](), [.pre-commit-config.yaml:45-51]()

### Testing
**Pytest** is the standard testing framework. The project includes tests for core functionality like search validation and API behavior.
```bash
uv run pytest tests/
```
Sources: [AGENTS.md:22]()

---

## Makefile Command Reference

The `Makefile` provides a unified interface for development tasks.

| Command | Action |
|---------|--------|
| `make start-all` | Starts SurrealDB (Docker), API, Worker, and Frontend [docs/7-DEVELOPMENT/development-setup.md:63]() |
| `make stop-all` | Stops all background processes and Docker containers [docs/7-DEVELOPMENT/development-setup.md:65]() |
| `make status` | Checks the running status of all four main services [docs/7-DEVELOPMENT/development-setup.md:64]() |
| `make worker-start` | Starts the `surreal-commands-worker` for background tasks [docs/7-DEVELOPMENT/development-setup.md:73]() |
| `make docker-build-local` | Builds a production image for local testing [docs/7-DEVELOPMENT/development-setup.md:118]() |
| `make api` | Runs the FastAPI API server via `run_api.py` [docs/7-DEVELOPMENT/development-setup.md:72]() |
| `make database` | Starts SurrealDB via Docker Compose [docs/7-DEVELOPMENT/development-setup.md:71]() |

Sources: [docs/7-DEVELOPMENT/development-setup.md:63-75](), [docs/7-DEVELOPMENT/development-setup.md:118]()

---

## Child Pages

For detailed deep-dives into specific development areas, refer to the following child pages:

- **[Development Setup](#11.1)**: Step-by-step guide to setting up local development environment with all services.
- **[Project Structure](#11.2)**: Overview of the repository structure, key directories (`api`, `open_notebook`, `commands`, `prompts`, `scripts`, `docs`), and file organization.
- **[Development Workflows](#11.3)**: Document `Makefile` commands, change playbooks, maintainer gotchas, local vs containerized development, and testing workflows.
- **[Frontend Development](#11.4)**: Guide to frontend development including hot reload, component development, Vitest testing, and conventions in `frontend/AGENTS.md`.
- **[Backend Development](#11.5)**: Guide to backend development including API development, LangGraph workflows, prompts, and database migrations.
- **[Code Quality & CI/CD](#11.6)**: Document linting (Ruff), type checking (MyPy), testing (Pytest/Vitest), GitHub Actions workflows, issue templates, and the release process.
- **[Architecture Decision Records](#11.7)**: Summarize the ADRs in `docs/7-DEVELOPMENT/decisions` covering encryption, migration granularity, scoped search, design tokens, and error contracts.

---

