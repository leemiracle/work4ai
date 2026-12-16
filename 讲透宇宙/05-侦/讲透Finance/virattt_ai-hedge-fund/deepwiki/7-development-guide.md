<!-- source: DeepWiki mcp.deepwiki.com · repo virattt/ai-hedge-fund · page 7 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [ROADMAP.md](ROADMAP.md)
- [VISION.md](VISION.md)
- [docker/.dockerignore](docker/.dockerignore)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/README.md](docker/README.md)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/run.bat](docker/run.bat)
- [docker/run.sh](docker/run.sh)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document provides technical guidance for developers contributing to or extending the AI Hedge Fund system. It covers the development environment, dependency management, code quality tools, testing infrastructure, and build processes for the Python backend, React/TypeScript frontend, and the experimental v2 pipeline.

For detailed information about specific topics, see:
- **Project Structure & Dependencies** — [Project Structure & Dependencies](#7.1) for directory organization and Poetry configuration.
- **Environment Configuration** — [Environment Configuration](#7.2) for API keys and environment variables.
- **Docker Deployment** — [Docker Deployment](#7.3) for containerized workflows and Ollama integration.
- **Testing Infrastructure** — [Testing Infrastructure](#7.4) for test suite structure and execution.
- **v2 Quantitative Pipeline** — [v2 Quantitative Pipeline](#7.5) for the experimental rebuilt signal pipeline.

---

## Development Environment Overview

The AI Hedge Fund system uses a monorepo structure containing the core agent logic (`src/`), a full-stack web application (`app/`), and an experimental quantitative pipeline (`v2/`). Development requires Python 3.11+ and Node.js for the frontend.

**Development Stack**

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Backend Language | Python 3.11+ | Agent logic, API endpoints, backtesting |
| Backend Framework | FastAPI | REST API and SSE streaming |
| Dependency Manager | Poetry | Python package management |
| Frontend Framework | React + TypeScript | Visual flow editor UI |
| Containerization | Docker | Local LLM (Ollama) and app orchestration |
| Quant Pipeline | Pydantic (v2) | Structured signals and execution models |

Sources: [pyproject.toml:1-40](), [pyproject.toml:14-14]()

---

## Dependency Management with Poetry

The project uses **Poetry** for deterministic Python dependency management. All dependencies are declared in [pyproject.toml:1-60]() and locked in [poetry.lock:1-50]().

### Core Dependencies

**Backend & Agent Core**
```toml
langchain = "^0.3.7"
langgraph = "0.2.56"
pandas = "^2.1.0"
fastapi = {extras = ["standard"], version = "^0.104.0"}
pydantic = "^2.4.2"
```

**Development Tools**
```toml
[tool.poetry.group.dev.dependencies]
pytest = "^7.4.0"
black = "^23.7.0"
isort = "^5.12.0"
flake8 = "^6.1.0"
```

Sources: [pyproject.toml:13-46]()

### Dependency Resolution Workflow

```mermaid
graph TB
    ["pyproject.toml<br/>Dependency declarations"] -->|"poetry lock"| ["poetry.lock<br/>Locked versions + hashes"]
    ["poetry.lock<br/>Locked versions + hashes"] -->|"poetry install"| ["Virtual Environment<br/>(poetry shell)"]
    
    ["New Dependency"] -->|"poetry add"| ["pyproject.toml<br/>Dependency declarations"]
```

Sources: [pyproject.toml:1-61](), [poetry.lock:1-12]()

---

## Docker & Containerization

The project provides a robust Docker environment, specifically optimized for running local LLMs via Ollama and managing complex multi-service setups.

### Docker Architecture

```mermaid
graph TD
    subgraph "Docker_Host"
        subgraph "Services_(docker-compose.yml)"
            ["hedge-fund<br/>(src/main.py)"]
            ["backtester<br/>(src/backtester.py)"]
            ["ollama<br/>(ollama/ollama:latest)"]
        end
        
        ["env_file_(.env)"]
        ["ollama_data_volume"]
    end

    ["hedge-fund<br/>(src/main.py)"] -->|"OLLAMA_BASE_URL"| ["ollama<br/>(ollama/ollama:latest)"]
    ["backtester<br/>(src/backtester.py)"] -->|"OLLAMA_BASE_URL"| ["ollama<br/>(ollama/ollama:latest)"]
    ["env_file_(.env)"] --> ["hedge-fund<br/>(src/main.py)"]
    ["env_file_(.env)"] --> ["backtester<br/>(src/backtester.py)"]
    ["ollama<br/>(ollama/ollama:latest)"] --> ["ollama_data_volume"]
```

Sources: [docker/docker-compose.yml:1-95](), [docker/Dockerfile:1-22]()

### Management Scripts
Developers should use the provided wrapper scripts for common Docker tasks:
- **Build**: `./run.sh build` or `run.bat build` [docker/run.sh:164-167]().
- **Local LLM**: `./run.sh ollama` starts the Ollama container and lists models [docker/run.sh:170-194]().
- **Model Management**: `./run.sh pull llama3` downloads specific models into the container [docker/run.sh:197-234]().

---

## Code Quality & Standards

The project enforces strict formatting via `black` and `isort`, configured in [pyproject.toml:52-60]().

| Tool | Configuration | Command |
|------|---------------|---------|
| **Black** | `line-length = 420` | `poetry run black .` |
| **isort** | `profile = "black"` | `poetry run isort .` |
| **flake8** | Standard linting | `poetry run flake8` |

Sources: [pyproject.toml:52-60]()

---

## v2 Pipeline Development (WIP)

The `v2/` directory contains a ground-up rebuild of the hedge fund logic, moving away from personality-based agents toward a data-driven quantitative pipeline covering signals, features, and risk management.

### v2 Component Mapping

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        ["Alpha Signal"]
        ["Capital Allocation"]
        ["Risk Constraint"]
    end

    subgraph "Code_Entity_Space_(v2/)"
        ["Signal_Interface"]
        ["Allocator_CIO"]
        ["RiskModel_HardCaps"]
    end

    ["Alpha Signal"] -.-> ["Signal_Interface"]
    ["Capital Allocation"] -.-> ["Allocator_CIO"]
    ["Risk Constraint"] -.-> ["RiskModel_HardCaps"]
```

Sources: [ROADMAP.md:24-84](), [VISION.md:55-71]()

### Key v2 Roadmap Items
- **AlphaModel / Signal Interface**: The contract every analyst implements [ROADMAP.md:24-24]().
- **Portfolio Construction**: Logic to blend analyst views into target weights [ROADMAP.md:67-67]().
- **Risk Model**: Hard caps and pod-level budgets [ROADMAP.md:79-79]().
- **Validation Gate**: CPCV and probability of backtest overfitting [ROADMAP.md:31-31]().

---

## Testing Infrastructure

Testing is managed via `pytest`. The suite covers API rate limiting, cache mechanisms, and backtesting integration.

**Execution:**
```bash
# Run all tests
poetry run pytest

# Run specific backtester scripts
poetry run backtester --ticker AAPL
```

Sources: [pyproject.toml:43](), [pyproject.toml:62]()

---

## Contributing Workflow

1. **Setup**: Clone repo and run `cp .env.example .env` [docker/README.md:57-70]().
2. **Environment**: Configure `FINANCIAL_DATASETS_API_KEY` and at least one LLM key [docker/README.md:72-84]().
3. **Develop**: Make changes in `src/` (v1 agents) or `v2/` (quant pipeline).
4. **Verify**: Run `poetry run black .` and `poetry run pytest`.
5. **Docker Test**: Validate changes in container via `./run.sh --ticker AAPL main` [docker/run.sh:117]().

Sources: [docker/README.md:53-182](), [pyproject.toml:1-62](), [ROADMAP.md:111-130]()

---

