<!-- source: DeepWiki mcp.deepwiki.com · repo IBM/mcp-context-forge · page 4 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint-web.yml](.github/workflows/lint-web.yml)
- [.github/workflows/linting-full.yml](.github/workflows/linting-full.yml)
- [MANIFEST.in](MANIFEST.in)
- [biome.json](biome.json)
- [docs/docs/development/building.md](docs/docs/development/building.md)
- [docs/docs/development/index.md](docs/docs/development/index.md)

</details>



Welcome to the Development guide for ContextForge. This page provides a high-level overview for developers contributing to the codebase. Whether you are fixing bugs, implementing new features, or extending federation and protocol support, this guide outlines the structure for local environments, build pipelines, testing frameworks, code quality checks, containerization, and CI/CD operations.

**Scope**: This page serves as a high-level parent reference for development operations. For granular, step-by-step instructions, refer to the child pages linked at the bottom of this document. For configuration options, see [Configuration Management](#5.1).

---

## Development Environment Overview

ContextForge is built using Python 3.12+ and the `uv` package manager [pyproject.toml:64](), orchestrated through a comprehensive `Makefile` [Makefile:1-20](). Development activities take place either inside a local virtual environment or via containerized environments like VS Code Dev Containers [docs/docs/development/building.md:7-15]().

### Development Stack and Build Entity Architecture

```mermaid
graph TB
    subgraph "DeveloperWorkstation"
        IDE["IDE / Editor"] --> Git["Git Repository"]
        Git --> Mk["Makefile"]
    end
    
    subgraph "BuildSystem"
        Mk --> Uv["uv package manager pyproject.toml"]
        Uv --> Venv[".venv Virtual Environment"]
    end
    
    subgraph "ServerRuntimes"
        Mk --> Uvicorn["uvicorn mcpgateway.main:app"]
        Mk --> Gunicorn["gunicorn gunicorn.config.py"]
    end
```

**Sources**: [Makefile:1-35](), [pyproject.toml:6-12](), [gunicorn.config.py:1-1]()

For detailed local setup instructions, virtual environment management, and dependency synchronization, see [Development Environment](#4.1).

---

## Build System Architecture

The build system leverages a centralized `Makefile` [Makefile:1-35]() and PEP 517 compliant metadata in `pyproject.toml` [pyproject.toml:6-8]() alongside dependency locks to guarantee deterministic builds across environments [pyproject.toml:1-60](). Optional native extensions and container assets can be toggled via build flags [Containerfile:25-28]().

For deeper information on build targets, supply-chain vetting, and container image compilation, see [Build System](#4.2).

**Sources**: [Makefile:27-30](), [pyproject.toml:6-12](), [Containerfile:25-28]()

---

## Testing and Quality Pipeline

ContextForge implements a multi-tiered testing methodology ranging from isolated unit tests to live gateway integration, UI automation, and contract validation.

### Testing and Quality Pipeline Code Entities

```mermaid
graph LR
    subgraph "TestingLayers"
        Pytest["pytest tests/unit/ tests/integration/"] --> GatewayService["GatewayService"]
        Playwright["playwright tests/playwright/"] --> AdminUI["Admin UI Templates"]
        Locust["locust tests/loadtest/locustfile.py"] --> Gateway["FastAPI Gateway"]
    end
    
    subgraph "QualityAndSecurity"
        Ruff["ruff check mcpgateway"] --> CodeQuality["Pre-commit Hooks"]
        Mypy["mypy mcpgateway"] --> CodeQuality
        Bandit["bandit mcpgateway"] --> CodeQuality
    end
```

**Sources**: [pyproject.toml:139-164](), [.github/workflows/lint-web.yml:1-50]()

For a comprehensive explanation of test runners, test categories, and compliance suites, see [Testing Strategy](#4.3).

---

## Performance and Load Testing

Performance evaluations utilize Locust scenarios stored under `tests/loadtest/` [pyproject.toml:152](). Developers can simulate concurrent MCP client operations, tool executions, and gateway request routing to measure throughput and latency under load.

For detailed Locust scenarios, performance benchmarks, and tuning recommendations, see [Performance Testing & Load Testing](#4.4).

**Sources**: [pyproject.toml:152](), [docs/docs/development/building.md:182-184]()

---

## Code Quality and Pre-commit Hooks

Code styling, type safety, and security posture are strictly enforced through `pre-commit` hooks, linters (such as `ruff` and `pylint`), and security scanners [pyproject.toml:138-164](). Automated checks prevent regressions before code is pushed or merged.

For an inventory of the linters, security analyzers, and pre-commit hook configurations, see [Code Quality & Pre-commit Hooks](#4.5).

**Sources**: [pyproject.toml:138-164](), [.github/workflows/linting-full.yml:24-33]()

---

## Containerization

Container images are compiled using a multi-stage `Containerfile` [Containerfile:4-18]() designed around Red Hat Universal Base Image (`ubi10-minimal`) [Containerfile:6-54]() to ensure production readiness, non-root execution security, and multi-architecture support [Containerfile:7]().

For detailed multi-stage breakdown, container hardening guidelines, and entrypoint workflows, see [Containerization](#4.6).

**Sources**: [Containerfile:4-54]()

---

## CI/CD Pipelines

GitHub Actions workflows automatically validate code hygiene, execute testing suites across matrix configurations, perform vulnerability scans, and manage packaging and publishing routines [.github/workflows/linting-full.yml:1-34]().

For a complete breakdown of workflow jobs, security gate triggers, and deployment automation, see [CI/CD Pipelines](#4.7).

**Sources**: [.github/workflows/linting-full.yml:1-34]()

---

## Plugin Development

Developers can extend gateway behavior by building custom plugins using project templates [pyproject.toml:143](). Plugins integrate via predefined hook interfaces [MANIFEST.in:105-110]() and can be packaged either as external microservices or native modules.

For step-by-step instructions on creating, testing, and packaging extensions, see [Plugin Development Guide](#4.8).

**Sources**: [pyproject.toml:143](), [MANIFEST.in:105-110]()

---

## Child Pages

- [Development Environment](#4.1) — Instructions for setting up local development: Python virtual environment, uv package manager, devcontainer, installing dependencies, and running dev server
- [Build System](#4.2) — Document Makefile targets, build process, dependency management with uv, optional Rust plugin builds, supply-chain vetting, and container image creation
- [Testing Strategy](#4.3) — Explain testing layers: unit tests (pytest), integration tests, E2E tests (Playwright), live gateway tests, compliance/fuzz tests, and mutation testing
- [Performance Testing & Load Testing](#4.4) — Document load testing setup, Locust scenarios, performance benchmarks, and optimization strategies
- [Code Quality & Pre-commit Hooks](#4.5) — Detail pre-commit hooks, linters, security scanners (Bandit, Semgrep), and code quality enforcement
- [Containerization](#4.6) — Explain Containerfile structure, multi-stage builds, docker-entrypoint, container hardening (non-root, read-only FS), and image optimization
- [CI/CD Pipelines](#4.7) — Document GitHub Actions workflows, security scans, automated testing, container scanning, and deployment automation
- [Plugin Development Guide](#4.8) — Guide developers through creating new plugins using templates, implementing hook interfaces, writing tests, and packaging plugins as external services or native Python modules

---

