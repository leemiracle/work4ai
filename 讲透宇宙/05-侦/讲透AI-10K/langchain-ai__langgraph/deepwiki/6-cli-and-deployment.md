<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/langgraph · page 6 CLI and Deployment · fetched 2026-11-19 -->

# CLI and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/cli/README.md](libs/cli/README.md)
- [libs/cli/langgraph_cli/__init__.py](libs/cli/langgraph_cli/__init__.py)
- [libs/cli/langgraph_cli/cli.py](libs/cli/langgraph_cli/cli.py)
- [libs/cli/langgraph_cli/config.py](libs/cli/langgraph_cli/config.py)
- [libs/cli/langgraph_cli/deployment_metrics.py](libs/cli/langgraph_cli/deployment_metrics.py)
- [libs/cli/pyproject.toml](libs/cli/pyproject.toml)
- [libs/cli/tests/unit_tests/cli/test_cli.py](libs/cli/tests/unit_tests/cli/test_cli.py)
- [libs/cli/tests/unit_tests/cli/test_deploy_monitoring.py](libs/cli/tests/unit_tests/cli/test_deploy_monitoring.py)
- [libs/cli/tests/unit_tests/conftest.py](libs/cli/tests/unit_tests/conftest.py)
- [libs/cli/tests/unit_tests/deployment_metrics.json](libs/cli/tests/unit_tests/deployment_metrics.json)
- [libs/cli/tests/unit_tests/test_config.py](libs/cli/tests/unit_tests/test_config.py)
- [libs/cli/tests/unit_tests/test_deployment_metrics.py](libs/cli/tests/unit_tests/test_deployment_metrics.py)
- [libs/cli/uv.lock](libs/cli/uv.lock)

</details>



This page provides an overview of the `langgraph-cli` package (`libs/cli/`), which acts as the primary tool for developing, configuring, containerizing, and deploying LangGraph applications [libs/cli/pyproject.toml:5-8](). The CLI bridges local development environments with production backends, offering tools for local hot-reloading, Docker image generation, and remote deployment.

- For detailed documentation of each command, see [CLI Commands](#6.1).
- For schema and configuration options, see [Configuration System (langgraph.json)](#6.2).
- For containerization details, see [Docker Image Generation](#6.3).
- For local execution and orchestration, see [Local Development Server and Multi-Service Orchestration](#6.4).
- For test and integration projects, see [CLI Example Projects](#6.5).
- For remote deployment workflows, see [Remote Deployment and Host Backend](#6.6).

---

## Architectural Position

The CLI tool reads application configurations, validates dependencies, and coordinates execution either locally via `langgraph dev` or containerized via `langgraph up` [libs/cli/langgraph_cli/cli.py:17-21]().

Title: "CLI System Architecture"
```mermaid
graph TD
    user["Developer"]
    cfg["langgraph.json"]
    cli["langgraph_cli.cli:cli"]
    validator["langgraph_cli.config:validate_config"]
    docker_gen["langgraph_cli.docker:build_docker_image"]
    runner["langgraph_cli.exec:Runner"]
    deploy_mod["langgraph_cli.deploy:deploy"]
    docker["Docker / Docker Compose"]
    inmem["langgraph_api.cli:run_server"]
    backend["Host Backend / LangSmith"]

    user -->|"writes"| cfg
    user -->|"runs commands"| cli
    cli -->|"reads & validates"| validator
    validator -->|"validated Config"| docker_gen
    cli -->|"deploy command"| deploy_mod
    deploy_mod -->|"API requests"| backend
    docker_gen -->|"Docker API"| docker
    cli -->|"up command"| runner
    runner -->|"subp_exec"| docker
    cli -->|"dev command"| inmem
```
Sources: [libs/cli/langgraph_cli/cli.py:1-23](), [libs/cli/langgraph_cli/config.py:14-23](), [libs/cli/langgraph_cli/exec.py:19-20]()

---

## 6.1. CLI Commands

The `langgraph-cli` package exposes a suite of commands managed through a Click-based group structure defined in `libs/cli/langgraph_cli/cli.py` [libs/cli/langgraph_cli/cli.py:37](). These include tools to scaffold new projects (`new`), run local servers (`dev`, `up`), build images (`build`, `dockerfile`), validate configuration, and ship deployments (`deploy`) [libs/cli/langgraph_cli/cli.py:17-21]().

For detailed documentation of all CLI options, environment variables, and helper utilities, see [CLI Commands](#6.1).

Sources: [libs/cli/langgraph_cli/cli.py:17-21]()

---

## 6.2. Configuration System (`langgraph.json`)

LangGraph deployments rely on a `langgraph.json` configuration file that declares application dependencies, compiled graph pointers, environment variable sources, and Python/Node versions [libs/cli/langgraph_cli/cli.py:41-101](). The configuration system parses and validates these settings using `validate_config()` to guarantee compatibility before builds or container launches [libs/cli/langgraph_cli/config.py:12-22]().

For full schema validation rules, JSON schema generation, and `uv.lock` handling, see [Configuration System (langgraph.json)](#6.2).

Sources: [libs/cli/langgraph_cli/config.py:12-22](), [libs/cli/langgraph_cli/cli.py:41-101]()

---

## 6.3. Docker Image Generation

To prepare applications for containerized execution, the CLI dynamically generates Dockerfiles based on the `langgraph.json` parameters. It handles base image selection (e.g., Debian or Wolfi distributions), dependency injection for PyPI and local packages, and multi-platform build optimizations while stripping unnecessary build tools like `pip` and `setuptools` from final layers [libs/cli/langgraph_cli/config.py:146-194]().

For details on base images, dependency packaging, and multi-platform builds, see [Docker Image Generation](#6.3).

Sources: [libs/cli/langgraph_cli/config.py:146-194]()

---

## 6.4. Local Development Server and Multi-Service Orchestration

For local iteration, `langgraph dev` provides an in-memory development server with automatic hot reloading on file changes [libs/cli/langgraph_cli/cli.py:142](). For production-like multi-service testing, `langgraph up` orchestrates a Docker Compose stack incorporating Redis, Postgres (with pgvector), and the LangGraph API server, with support for custom `docker-compose.yml` extensions [libs/cli/langgraph_cli/cli.py:29-40, 126-141]().

For hot-reload mechanics and multi-service orchestration setups, see [Local Development Server and Multi-Service Orchestration](#6.4).

Sources: [libs/cli/langgraph_cli/cli.py:29-40, 142](), [libs/cli/tests/unit_tests/cli/test_cli.py:84-172]()

---

## 6.5. CLI Example Projects

The repository includes several example projects under test suites and integration CI (`examples/`, `uv-examples`, `python-monorepo-example`) that verify CLI behavior across diverse workspace layouts, monorepo structures, and prerelease dependency fixtures [libs/cli/tests/unit_tests/test_config.py:35-135]().

For documentation on example project layouts and fixture requirements, see [CLI Example Projects](#6.5).

Sources: [libs/cli/tests/unit_tests/test_config.py:35-135]()

---

## 6.6. Remote Deployment and Host Backend

The `langgraph deploy` command communicates with remote host backends (such as LangSmith) to package applications, upload archives, track deployment progress, and manage remote instances [libs/cli/langgraph_cli/cli.py:17](). It also provides monitoring metrics utilities via `compact_deployment_metrics` to summarize runtime statistics [libs/cli/langgraph_cli/deployment_metrics.py:35-43]().

For backend API interactions, progress tracking, deployment metrics, and deployment utilities, see [Remote Deployment and Host Backend](#6.6).

Sources: [libs/cli/langgraph_cli/cli.py:17](), [libs/cli/langgraph_cli/deployment_metrics.py:35-43]()

---

