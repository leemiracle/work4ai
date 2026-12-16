<!-- source: DeepWiki mcp.deepwiki.com · repo topoteretes/cognee · page 10 Deployment Guide · fetched 2026-11-18 -->

# Deployment Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker_validation_nightly.yml](.github/workflows/docker_validation_nightly.yml)
- [.github/workflows/test_mcp.yml](.github/workflows/test_mcp.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.ci](Dockerfile.ci)
- [cognee-mcp/Dockerfile](cognee-mcp/Dockerfile)
- [cognee-mcp/README.md](cognee-mcp/README.md)
- [cognee-mcp/entrypoint.sh](cognee-mcp/entrypoint.sh)
- [cognee-mcp/pyproject.toml](cognee-mcp/pyproject.toml)
- [cognee-mcp/src/__init__.py](cognee-mcp/src/__init__.py)
- [cognee-mcp/src/client.py](cognee-mcp/src/client.py)
- [cognee-mcp/src/cognee_client.py](cognee-mcp/src/cognee_client.py)
- [cognee-mcp/src/server.py](cognee-mcp/src/server.py)
- [cognee-mcp/src/server_utils.py](cognee-mcp/src/server_utils.py)
- [cognee-mcp/src/test_client.py](cognee-mcp/src/test_client.py)
- [cognee-mcp/tests/test_code_search.py](cognee-mcp/tests/test_code_search.py)
- [cognee-mcp/tests/test_forget_clean_history.py](cognee-mcp/tests/test_forget_clean_history.py)
- [cognee-mcp/tests/test_mcp_improve.py](cognee-mcp/tests/test_mcp_improve.py)
- [cognee-mcp/tests/test_mcp_server_hardening.py](cognee-mcp/tests/test_mcp_server_hardening.py)
- [cognee-mcp/tests/test_recall_code_query.py](cognee-mcp/tests/test_recall_code_query.py)
- [cognee-mcp/tests/test_recall_references.py](cognee-mcp/tests/test_recall_references.py)
- [cognee-mcp/tests/test_recall_summary.py](cognee-mcp/tests/test_recall_summary.py)
- [cognee-mcp/tests/test_remember_ontology.py](cognee-mcp/tests/test_remember_ontology.py)
- [cognee-mcp/uv.lock](cognee-mcp/uv.lock)
- [docker-compose.yml](docker-compose.yml)
- [entrypoint.sh](entrypoint.sh)
- [pyproject.toml](pyproject.toml)
- [scripts/docker_validation.sh](scripts/docker_validation.sh)
- [uv.lock](uv.lock)

</details>



This page provides a high-level overview of deploying Cognee across various environments, ranging from local developer workstations to production-grade containerized and orchestrated clusters. Cognee uses a modular dependency architecture [pyproject.toml:1-125]() and supports multiple deployment paradigms, persistence strategies, and agent integration layers [cognee-mcp/README.md:1-50](). 

For database configuration post-deployment, see [Database Configuration and Selection](#5.4). For Model Context Protocol integration, see [MCP Server for AI Agents](#2.4).

---

## Docker Deployment

Cognee provides multi-stage Docker configurations (`Dockerfile`, `cognee-mcp/Dockerfile`) for containerizing both the core API engine and the Model Context Protocol (MCP) server. These setups manage dependency isolation, non-root execution (`cognee` user), volume mounting for persistence (`cognee_system`, `cognee_data`) [Dockerfile:1-149](), [docker-compose.yml:1-85](), and automatic database migrations via `entrypoint.sh:1-46` [entrypoint.sh:1-63]().

For details on Docker Compose setup, service profiles, multi-stage builds, volume mounts, and environment configuration, see [Docker Deployment](#10.1).

### System Architecture to Code Entities Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        CoreEngine["Core Engine API"]
        MCPServer["Model Context Protocol Server"]
        WebUI["Frontend Dashboard"]
    end

    subgraph "Code Entity Space"
        FastAPIClient["cognee.api.client:app"]
        FastMCPInstance["src.server.mcp"]
        ClientAbstraction["cognee_client.CogneeClient"]
        EntrypointScript["entrypoint.sh"]
    end

    CoreEngine --> FastAPIClient
    MCPServer --> FastMCPInstance
    FastMCPInstance --> ClientAbstraction
    EntrypointScript --> FastAPIClient
```
Sources: [Dockerfile:1-120](), [cognee-mcp/src/server.py:1-80](), [entrypoint.sh:1-46]()

---

## Development Setup

Local development relies on `uv` for fast dependency management, supporting virtual environments, custom extras (`postgres-binary`, `neo4j`, `dev`), and debugging tools [pyproject.toml:1-125](), [cognee-mcp/pyproject.toml:1-55]().

For step-by-step guidance on setting up local development, installing dependencies, running examples, debugging, and agent skill files, see [Development Setup](#10.2).

### Local Setup to Code Entities Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        EnvironmentSetup["Virtual Environment Setup"]
        DependencyManagement["Package Installation via uv"]
        CLIExecution["Command-Line Interface"]
    end

    subgraph "Code Entity Space"
        PyProject["pyproject.toml"]
        UvLock["uv.lock"]
        AgentConfig["AGENTS.md"]
        CliMain["cognee.cli.__main__"]
    end

    EnvironmentSetup --> PyProject
    DependencyManagement --> UvLock
    CLIExecution --> CliMain
```
Sources: [pyproject.toml:1-125](), [uv.lock:1-30]()

---

## Testing Guide

Cognee's test suite covers unit, integration, and end-to-end scenarios across multiple database backends (SQLite, PostgreSQL, Neo4j) using `pytest` and `pytest-asyncio` [cognee-mcp/pyproject.toml:55-60]().

For details on test infrastructure, database configurations, and fixtures, see [Testing Guide](#10.3).

Sources: [pyproject.toml:1-125](), [cognee-mcp/pyproject.toml:55-60]()

---

## CI/CD Pipeline

Continuous integration and delivery are managed via GitHub Actions workflows, executing test matrices, nightly validation, performance benchmarks, and automated releases [pyproject.toml:1-125]().

For details on workflows, the `cognee_setup` action, and release tooling, see [CI/CD Pipeline](#10.4).

Sources: [pyproject.toml:1-125]()

---

## Contributing Guidelines

Contributing to Cognee follows a structured fork-and-PR workflow requiring DCO sign-off, pre-commit validation, and issue tracking [pyproject.toml:1-25]().

For guidelines on code standards and pull request workflows, see [Contributing Guidelines](#10.5).

Sources: [pyproject.toml:1-25]()

---

## Kubernetes and Helm Deployment

For production-scale orchestration, Cognee provides Helm charts (`deployment/helm`) supporting scalable deployments, values configuration, and service routing [Dockerfile:1-100]().

For details on Helm configuration and production considerations, see [Kubernetes and Helm Deployment](#10.6).

Sources: [Dockerfile:1-100]()

---

## Distributed Mode

Cognee supports distributed task execution using Modal/Islo-based worker architectures and queue-based processing for high-throughput ingestion and graph generation [pyproject.toml:1-125]().

For details on worker topologies and asynchronous task queues, see [Distributed Mode](#10.7).

### MCP Client to Engine Interaction Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentClient["AI Assistant Client"]
        MCPTransport["HTTP / SSE / Stdio Transport"]
    end

    subgraph "Code Entity Space"
        FastMCPApp["src.server.mcp"]
        ToolRegistryObj["src.tool_registry.ToolRegistry"]
        CogneeClientClass["cognee_client.CogneeClient"]
        FastAPIEndpoint["cognee.api.client:app"]
    end

    AgentClient --> MCPTransport
    MCPTransport --> FastMCPApp
    FastMCPApp --> ToolRegistryObj
    ToolRegistryObj --> CogneeClientClass
    CogneeClientClass --> FastAPIEndpoint
```
Sources: [cognee-mcp/src/server.py:1-80](), [cognee-mcp/src/cognee_client.py:72-130]()

---

## Deployment Summary and Checklist

| Component | Configuration File | Key Parameters |
|-----------|--------------------|----------------|
| Main API | `pyproject.toml` [pyproject.toml:1-125]() | `dependencies`, `optional-dependencies` |
| MCP Server | `Dockerfile` [Dockerfile:1-149]() | `COGNEE_EXTRAS`, `SYSTEM_ROOT_DIRECTORY`, `DATA_ROOT_DIRECTORY` |
| Compose Runtime | `docker-compose.yml` [docker-compose.yml:1-85]() | `DB_PROVIDER`, `TRANSPORT_MODE`, `stop_grace_period` |
| Container Entrypoint | `entrypoint.sh` [entrypoint.sh:1-63]() | `run_migrations`, `UvicornWorker` |

Sources: [pyproject.toml:1-125](), [Dockerfile:1-149](), [docker-compose.yml:1-85](), [entrypoint.sh:1-63]()

---

