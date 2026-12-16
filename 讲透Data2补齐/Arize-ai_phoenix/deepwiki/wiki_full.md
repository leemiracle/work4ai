# Page: Phoenix Overview

# Phoenix Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs.json](docs.json)
- [docs/phoenix/integrations.mdx](docs/phoenix/integrations.mdx)
- [docs/phoenix/integrations/llm-providers/cohere.mdx](docs/phoenix/integrations/llm-providers/cohere.mdx)
- [docs/phoenix/integrations/llm-providers/cohere/cohere-tracing.mdx](docs/phoenix/integrations/llm-providers/cohere/cohere-tracing.mdx)
- [docs/phoenix/integrations/llm-providers/orcarouter.mdx](docs/phoenix/integrations/llm-providers/orcarouter.mdx)
- [docs/phoenix/integrations/llm-providers/orcarouter/openai-tracing.mdx](docs/phoenix/integrations/llm-providers/orcarouter/openai-tracing.mdx)
- [docs/phoenix/integrations/platforms/scalekit.mdx](docs/phoenix/integrations/platforms/scalekit.mdx)
- [docs/phoenix/integrations/platforms/scalekit/scalekit-tracing.mdx](docs/phoenix/integrations/platforms/scalekit/scalekit-tracing.mdx)
- [docs/phoenix/llms.txt](docs/phoenix/llms.txt)
- [docs/phoenix/resources/python-api.mdx](docs/phoenix/resources/python-api.mdx)
- [docs/phoenix/resources/typescript-api.mdx](docs/phoenix/resources/typescript-api.mdx)
- [docs/phoenix/self-hosting.mdx](docs/phoenix/self-hosting.mdx)
- [docs/phoenix/sitemap.xml](docs/phoenix/sitemap.xml)
- [docs/sitemap.xml](docs/sitemap.xml)
- [internal_docs/specs/online-evals.md](internal_docs/specs/online-evals.md)
- [internal_docs/specs/playground.md](internal_docs/specs/playground.md)
- [internal_docs/specs/prompts.md](internal_docs/specs/prompts.md)
- [internal_docs/specs/server_evaluators.md](internal_docs/specs/server_evaluators.md)
- [kustomize/README.md](kustomize/README.md)
- [packages/phoenix-client/CHANGELOG.md](packages/phoenix-client/CHANGELOG.md)
- [packages/phoenix-client/pyproject.toml](packages/phoenix-client/pyproject.toml)
- [packages/phoenix-evals/CHANGELOG.md](packages/phoenix-evals/CHANGELOG.md)
- [packages/phoenix-evals/pyproject.toml](packages/phoenix-evals/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [scripts/generate_sitemap.py](scripts/generate_sitemap.py)
- [sitemap.xml](sitemap.xml)
- [src/phoenix/__init__.py](src/phoenix/__init__.py)
- [src/phoenix/version.py](src/phoenix/version.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This wiki page serves as the parent overview for **Arize Phoenix**, an open-source AI observability platform designed for tracing, evaluating, and experimenting with large language model (LLM) applications [README.md:47](). This page provides a high-level summary of Phoenix's purpose, key features, and overall architecture. For detailed technical specifications, refer to the child pages:
- [Package Structure & Monorepo](#1.1) — Detailed breakdown of Python and TypeScript packages, monorepo layout, versioning, and extensions.
- [Core Concepts & Terminology](#1.2) — Reference guide for domain concepts like spans, traces, datasets, experiments, and evaluators.

Sources:
- [README.md:47]()
- [src/phoenix/__init__.py:20-25]()

---

## What is Phoenix?

Arize Phoenix is a comprehensive AI observability platform built on OpenTelemetry standards [README.md:47](). The platform is organized as a monorepo containing a FastAPI-based server, database ORM layers, client libraries in Python and TypeScript, evaluation harnesses, and a React-based single-page application (SPA) user interface [README.md:47]().

The core components span several directories in the codebase:
- **Server Layer** (`src/phoenix/server/`): Manages application startup, HTTP routers, gRPC endpoints, and API schemas [pyproject.toml:84-87]().
- **Data Layer** (`src/phoenix/db/`): Implements SQLAlchemy ORM models, migration scripts via Alembic, and database engines [pyproject.toml:52-54]().
- **Client Libraries** (`packages/` and `js/packages/`): Provides programmatic access across Python (`arize-phoenix-client`, `arize-phoenix-evals`, `arize-phoenix-otel`) and TypeScript [.release-please-manifest.json:1-1]().

Sources:
- [README.md:47-50]()
- [pyproject.toml:52-87]()
- [.release-please-manifest.json:1-1]()

---

## Key Capabilities

Phoenix provides several primary capabilities for AI engineering:

1. **Tracing**: OpenTelemetry OTLP protocol ingestion via gRPC (port 4317) or HTTP (port 6006) with auto-instrumentation support for major frameworks [README.md:49]() [pyproject.toml:45-50]().
2. **Evaluation**: LLM-as-judge evaluators for quality assessment, hallucinations, toxicity, and retrieval relevance [README.md:50]() [packages/phoenix-evals/CHANGELOG.md:70-76]().
3. **Datasets**: Versioned collections of examples for experimentation and testing [README.md:47-53]().
4. **Experiments**: Track and evaluate changes to prompts, models, and retrieval pipelines [README.md:47-53]().
5. **Playground**: Interactive model playground supporting streaming responses and multi-provider credentials [README.md:47-53]().
6. **Prompt Management**: Version control, tagging, and storage for prompt templates [README.md:47-53]().
7. **Phoenix Intelligence (PXI)**: Built-in AI assistant chat interface for debugging traces and navigating the platform [README.md:47-53]().
8. **Remote MCP Server**: Model Context Protocol integration exposing `/mcp` endpoints for AI coding assistants like Cursor and Claude Code [README.md:40-43]() [pyproject.toml:62]().

Sources:
- [README.md:40-53]()
- [pyproject.toml:45-62]()
- [packages/phoenix-evals/CHANGELOG.md:70-76]()

---

## Package Structure

Phoenix is organized as a monorepo with independently versioned packages managed via `release-please` [.release-please-manifest.json:1-1](). 

### Phoenix Monorepo Structure

```mermaid
graph TB
    subgraph "Python Packages"
        ARIZE_PHOENIX["arize-phoenix<br/>v21.1.0<br/>src/phoenix/"]
        CLIENT_PKG["arize-phoenix-client<br/>v3.7.0<br/>packages/phoenix-client/"]
        EVALS_PKG["arize-phoenix-evals<br/>v3.10.0<br/>packages/phoenix-evals/"]
        OTEL_PKG["arize-phoenix-otel<br/>v0.17.3<br/>packages/phoenix-otel/"]
        SQLEAN_PKG["arize-phoenix-sqlean<br/>v0.2.2<br/>packages/phoenix-sqlean/"]
    end
    
    subgraph "TypeScript Packages"
        TS_CLIENT["@arizeai/phoenix-client<br/>js/packages/phoenix-client/"]
    end
    
    subgraph "Frontend"
        REACT_APP["React SPA<br/>app/"]
    end
    
    ARIZE_PHOENIX -->|"serves UI"| REACT_APP
    ARIZE_PHOENIX -->|"depends on"| CLIENT_PKG
    ARIZE_PHOENIX -->|"depends on"| EVALS_PKG
    ARIZE_PHOENIX -->|"depends on"| OTEL_PKG
    ARIZE_PHOENIX -->|"uses extension"| SQLEAN_PKG
```

| Package | Version | Location | Purpose |
| :--- | :--- | :--- | :--- |
| `arize-phoenix` | 21.1.0 | Root directory | Full platform: server, APIs, React UI [src/phoenix/version.py:1-1]() |
| `arize-phoenix-client` | 3.7.0 | `packages/phoenix-client/` | Python client for REST/GraphQL API [.release-please-manifest.json:1-1]() |
| `arize-phoenix-evals` | 3.10.0 | `packages/phoenix-evals/` | LLM evaluation framework [.release-please-manifest.json:1-1]() |
| `arize-phoenix-otel` | 0.17.3 | `packages/phoenix-otel/` | OpenTelemetry registration helpers [.release-please-manifest.json:1-1]() |
| `arize-phoenix-sqlean` | 0.2.2 | `packages/phoenix-sqlean/` | SQLite extension package [.release-please-manifest.json:1-1]() |

For details, see [Package Structure & Monorepo](#1.1).

Sources:
- [.release-please-manifest.json:1-1]()
- [src/phoenix/version.py:1-1]()

---

## High-Level Architecture & Ingestion Flow

Phoenix follows a client-server architecture where instrumented client applications send telemetry data to a central server via the OpenTelemetry Protocol (OTLP).

### Mapping Natural Language Space to Code Entity Space

```mermaid
graph LR
    PythonApp["UserPythonLLMApplication"]
    TypeScriptApp["UserTypeScriptLLMApplication"]
    PhoenixOtel["phoenix.otel.register() (packages/phoenix-otel)"]
    TSRegister["@arizeai/phoenix-otel register (js/packages/phoenix-otel)"]

    GRPCServer["grpc_server.py (src/phoenix/server/grpc_server.py)"]
    HTTPServer["main.py (src/phoenix/server/main.py)"]
    BulkInserter["BulkInserter (src/phoenix/db/insertion/bulk_inserter.py)"]
    DBModels["SQLAlchemy Models (src/phoenix/db/models.py)"]
    ReactFrontend["React SPA UI (app/)"]

    PythonApp -->|"emit OTLP traces"| PhoenixOtel
    TypeScriptApp -->|"emit OTLP traces"| TSRegister

    PhoenixOtel -->|"send OTLP/gRPC"| GRPCServer
    PhoenixOtel -->|"send OTLP/HTTP"| HTTPServer

    GRPCServer --> BulkInserter
    HTTPServer --> BulkInserter
    BulkInserter --> DBModels

    ReactFrontend -->|"query data"| HTTPServer
    HTTPServer --> DBModels
```

The server runs two primary ingestion pathways:
1. **gRPC Server**: OTLP trace ingestion on port `4317` managed by `src/phoenix/server/grpc_server.py`.
2. **FastAPI HTTP Server**: Handles the React UI, REST/GraphQL APIs, and OTLP HTTP ingestion on port `6006` managed by `src/phoenix/server/main.py`.

Incoming spans are processed through `BulkInserter` and persisted using SQLAlchemy models (`src/phoenix/db/models.py`).

Sources:
- [src/phoenix/server/main.py:1-45]()
- [src/phoenix/server/grpc_server.py:1-50]()
- [src/phoenix/db/models.py:1-50]()

---

## Quick Start

### Installation

```bash
pip install arize-phoenix
```

### Launch Server

```python
import phoenix as px
session = px.launch_app()  # Starts server on http://localhost:6006
```
[src/phoenix/__init__.py:7-14]()

### Instrument Your Application

```python
from phoenix.otel import register
from openinference.instrumentation.openai import OpenAIInstrumentor

tracer_provider = register()
OpenAIInstrumentor().instrument(tracer_provider=tracer_provider)
```
[src/phoenix/__init__.py:37]()

For details on core entities, terminology, and data models, see [Core Concepts & Terminology](#1.2).

Sources:
- [src/phoenix/__init__.py:7-37]()
- [src/phoenix/version.py:1-1]()

---

# Page: Package Structure & Monorepo

# Package Structure & Monorepo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/phoenix-sqlean/SKILL.md](.agents/skills/phoenix-sqlean/SKILL.md)
- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [internal_docs/specs/online-evals.md](internal_docs/specs/online-evals.md)
- [internal_docs/specs/playground.md](internal_docs/specs/playground.md)
- [internal_docs/specs/prompts.md](internal_docs/specs/prompts.md)
- [internal_docs/specs/server_evaluators.md](internal_docs/specs/server_evaluators.md)
- [js/app/package.json](js/app/package.json)
- [js/benchmarks/evals-benchmarks/package.json](js/benchmarks/evals-benchmarks/package.json)
- [js/examples/apps/demo-document-relevancy-experiment/CHANGELOG.md](js/examples/apps/demo-document-relevancy-experiment/CHANGELOG.md)
- [js/examples/apps/demo-document-relevancy-experiment/package.json](js/examples/apps/demo-document-relevancy-experiment/package.json)
- [js/examples/apps/experiments-quickstart/package.json](js/examples/apps/experiments-quickstart/package.json)
- [js/examples/apps/langchain-quickstart/package.json](js/examples/apps/langchain-quickstart/package.json)
- [js/examples/apps/mastra-agent/package.json](js/examples/apps/mastra-agent/package.json)
- [js/examples/apps/mastra-quickstart/package.json](js/examples/apps/mastra-quickstart/package.json)
- [js/examples/apps/tracing-tutorial/package.json](js/examples/apps/tracing-tutorial/package.json)
- [js/package.json](js/package.json)
- [js/packages/phoenix-cli/CHANGELOG.md](js/packages/phoenix-cli/CHANGELOG.md)
- [js/packages/phoenix-cli/package.json](js/packages/phoenix-cli/package.json)
- [js/packages/phoenix-client/CHANGELOG.md](js/packages/phoenix-client/CHANGELOG.md)
- [js/packages/phoenix-client/package.json](js/packages/phoenix-client/package.json)
- [js/packages/phoenix-config/CHANGELOG.md](js/packages/phoenix-config/CHANGELOG.md)
- [js/packages/phoenix-config/package.json](js/packages/phoenix-config/package.json)
- [js/packages/phoenix-evals/CHANGELOG.md](js/packages/phoenix-evals/CHANGELOG.md)
- [js/packages/phoenix-evals/package.json](js/packages/phoenix-evals/package.json)
- [js/packages/phoenix-otel/CHANGELOG.md](js/packages/phoenix-otel/CHANGELOG.md)
- [js/packages/phoenix-otel/package.json](js/packages/phoenix-otel/package.json)
- [js/pnpm-lock.yaml](js/pnpm-lock.yaml)
- [kustomize/README.md](kustomize/README.md)
- [packages/phoenix-client/CHANGELOG.md](packages/phoenix-client/CHANGELOG.md)
- [packages/phoenix-client/pyproject.toml](packages/phoenix-client/pyproject.toml)
- [packages/phoenix-evals/CHANGELOG.md](packages/phoenix-evals/CHANGELOG.md)
- [packages/phoenix-evals/pyproject.toml](packages/phoenix-evals/pyproject.toml)
- [packages/phoenix-sqlean/CHANGELOG.md](packages/phoenix-sqlean/CHANGELOG.md)
- [packages/phoenix-sqlean/MANIFEST.in](packages/phoenix-sqlean/MANIFEST.in)
- [packages/phoenix-sqlean/Makefile](packages/phoenix-sqlean/Makefile)
- [packages/phoenix-sqlean/README.md](packages/phoenix-sqlean/README.md)
- [packages/phoenix-sqlean/THIRD_PARTY_LICENSES](packages/phoenix-sqlean/THIRD_PARTY_LICENSES)
- [packages/phoenix-sqlean/scripts/check-upstream.sh](packages/phoenix-sqlean/scripts/check-upstream.sh)
- [packages/phoenix-sqlean/setup.py](packages/phoenix-sqlean/setup.py)
- [packages/phoenix-sqlean/sqlean/extensions.py](packages/phoenix-sqlean/sqlean/extensions.py)
- [packages/phoenix-sqlean/src/sqlean-time-msvc.patch](packages/phoenix-sqlean/src/sqlean-time-msvc.patch)
- [packages/phoenix-sqlean/src/sqlean.c](packages/phoenix-sqlean/src/sqlean.c)
- [pyproject.toml](pyproject.toml)
- [src/phoenix/__init__.py](src/phoenix/__init__.py)
- [src/phoenix/version.py](src/phoenix/version.py)
- [uv.lock](uv.lock)

</details>



This document describes the monorepo organization of the Phoenix codebase, covering both Python and TypeScript packages, their versioning, workspace management, and interrelations. It details how Phoenix’s modular components are structured, developed, and released within a unified repository.

---

## Monorepo Overview

Phoenix employs a **dual-language monorepo** architecture:
- **Python packages** managed via `uv` workspaces [uv.lock:38-44] and tracked in release manifests [.release-please-manifest.json:1-1].
- **TypeScript packages** managed via `pnpm` workspaces [js/packages/phoenix-client/package.json:115-116] (with package configurations referencing workspace protocols [js/packages/phoenix-client/package.json:123-124]).

Each package maintains independent versioning while sharing version control, development tooling, and CI/CD pipelines. Note that legacy packages such as `@arizeai/phoenix-mcp` have been removed in recent releases (version 21.1.0) in favor of internal FastMCP implementations [CHANGELOG.md:8-8].

### System Components to Code Entities

The following diagram maps high-level system components to their concrete Python and TypeScript code entities and monorepo directories:

```mermaid
graph TB
    subgraph "Python Monorepo Space"
        MainPkg["arize-phoenix<br/>phoenix.server.main:main<br/>src/phoenix/"]
        ClientPkg["arize-phoenix-client<br/>phoenix.client<br/>packages/phoenix-client/"]
        EvalsPkg["arize-phoenix-evals<br/>phoenix.evals<br/>packages/phoenix-evals/"]
        OtelPkg["arize-phoenix-otel<br/>phoenix.otel<br/>packages/phoenix-otel/"]
        SqleanPkg["phoenix-sqlean<br/>phoenix.sqlean<br/>packages/phoenix-sqlean/"]
    end

    subgraph "TypeScript Monorepo Space"
        TSClient["@arizeai/phoenix-client<br/>js/packages/phoenix-client/"]
        TSConfig["@arizeai/phoenix-config<br/>js/packages/phoenix-config/"]
        TSCLI["@arizeai/phoenix-cli<br/>js/packages/phoenix-cli/"]
    end

    subgraph "Schemas & Artifacts"
        OpenAPI["schemas/openapi.json"]
    end

    MainPkg -.-> ClientPkg
    MainPkg -.-> EvalsPkg
    MainPkg -.-> OtelPkg
    MainPkg -.-> SqleanPkg
    TSClient -- "openapi-typescript" --> OpenAPI
    TSClient -- "workspace:*" --> TSConfig
    TSCLI -- "workspace:*" --> TSClient
```

**Sources:** [.release-please-manifest.json:1-1](), [pyproject.toml:84-86](), [uv.lock:38-44](), [js/packages/phoenix-client/package.json:115-124]()

---

## Python Package Structure

The Python ecosystem comprises several core packages sharing the `phoenix` namespace. They are coordinated through `uv` workspace manifests [.release-please-manifest.json:1-1] and `uv.lock` [uv.lock:38-44].

### Main Package: `arize-phoenix`

This core package implements the Phoenix web application server, background daemons, storage handlers, and API layers [pyproject.toml:2-81].

| Attribute          | Value                         |
|--------------------|-------------------------------|
| Package Name       | `arize-phoenix`               |
| Version            | `21.1.0`                      |
| Location           | `src/phoenix/`                |
| Python Support     | `>=3.11, <3.16`               |

**Key Implementation Details:**
- **Entry Points:** Configured under `[project.scripts]` to launch via `arize-phoenix = "phoenix.server.main:main"` and `phoenix = "phoenix.server.main:main"` [pyproject.toml:84-86].
- **Namespace Extension:** Utilizes `pkgutil.extend_path` in `src/phoenix/__init__.py` to support multi-package namespace sharing [src/phoenix/__init__.py:5-5].
- **Database Subsystem Dependencies:** Integrates `sqlalchemy`, `alembic`, `aiosqlite`, and `arize-phoenix-sqlean` [pyproject.toml:52-56].

**Sources:** [src/phoenix/version.py:1-1](), [pyproject.toml:2-86](), [src/phoenix/__init__.py:1-5]()

### Client Package: `arize-phoenix-client`

The programmatic client library for interacting with Phoenix REST and GraphQL endpoints [packages/phoenix-client/pyproject.toml:2-4].

| Attribute          | Value                         |
|--------------------|-------------------------------|
| Package Name       | `arize-phoenix-client`        |
| Version            | `3.7.0`                       |
| Location           | `packages/phoenix-client/`    |

**Key Implementation Details:**
- Exposes `pytest` plugin entry points under `[project.entry-points.pytest11]` [packages/phoenix-client/pyproject.toml:73-74].
- Registers Harbor job runner integration via `[project.entry-points."harbor.plugins"]` [packages/phoenix-client/pyproject.toml:77-78].

**Sources:** [.release-please-manifest.json:1-1](), [packages/phoenix-client/pyproject.toml:2-78]()

### Evaluations Package: `arize-phoenix-evals`

Provides the server-side and client-side evaluation framework for LLM responses [packages/phoenix-evals/pyproject.toml:2-3].

| Attribute          | Value                      |
|--------------------|----------------------------|
| Package Name       | `arize-phoenix-evals`      |
| Version            | `3.10.0`                   |
| Location           | `packages/phoenix-evals/`  |

**Key Implementation Details:**
- Relies on `openinference-semantic-conventions`, `openinference-instrumentation`, and `opentelemetry-api` [packages/phoenix-evals/pyproject.toml:32-34].
- Implements async execution logic, rate limiting, and evaluation templates [packages/phoenix-evals/CHANGELOG.md:1-24].

**Sources:** [.release-please-manifest.json:1-1](), [packages/phoenix-evals/pyproject.toml:2-35](), [packages/phoenix-evals/CHANGELOG.md:1-24]()

### OpenTelemetry Package: `arize-phoenix-otel`

Provides specialized OpenTelemetry trace collection and exporter helpers.

| Attribute          | Value                      |
|--------------------|----------------------------|
| Package Name       | `arize-phoenix-otel`       |
| Version            | `0.17.3`                   |
| Location           | `packages/phoenix-otel/`   |

**Sources:** [.release-please-manifest.json:1-1]()

### SQLite Extension Package: `phoenix-sqlean`

A specialized extension package providing `sqlean` SQLite functions and modules required for advanced trace filtering and JSON operations within the database layer [pyproject.toml:56].

| Attribute          | Value                      |
|--------------------|----------------------------|
| Package Name       | `phoenix-sqlean`           |
| Version            | `0.2.2`                    |
| Location           | `packages/phoenix-sqlean/` |

**Sources:** [.release-please-manifest.json:1-1](), [pyproject.toml:56-56]()

---

## TypeScript Package Structure

The TypeScript packages reside in `js/packages/` and are managed through `pnpm` workspaces [js/packages/phoenix-client/package.json:115-116].

### TypeScript Client Package: `@arizeai/phoenix-client`

| Attribute          | Value                         |
|--------------------|-------------------------------|
| Package Name       | `@arizeai/phoenix-client`     |
| Version            | `8.0.0`                       |
| Location           | `js/packages/phoenix-client/` |

**Key Scripts & Build Flow:**
- `generate`: Invokes `openapi-typescript` against `schemas/openapi.json` to generate type definitions in `src/__generated__/api/v1.ts` [js/packages/phoenix-client/package.json:112-112].
- `build`: Compiles TypeScript outputs for both ESM and CommonJS distributions [js/packages/phoenix-client/package.json:36-43,110].

**Sources:** [js/packages/phoenix-client/package.json:1-175]()

### Command Line Interface Package: `@arizeai/phoenix-cli`

| Attribute          | Value                         |
|--------------------|-------------------------------|
| Package Name       | `@arizeai/phoenix-cli`        |
| Version            | `1.22.0`                      |
| Location           | `js/packages/phoenix-cli/`    |

**Key Features:**
- Implements the `px` and `pxi` command-line tools for managing projects, datasets, experiments, and interactive terminal sessions [js/packages/phoenix-cli/package.json:21-25].

**Sources:** [js/packages/phoenix-cli/package.json:1-73]()

---

## Version Manifest & Release Automation

Monorepo package versions are centrally registered in `.release-please-manifest.json` [.release-please-manifest.json:1-1] to coordinate automated releases via Release Please.

```mermaid
graph LR
    subgraph "Release Flow"
        Manifest[".release-please-manifest.json"] --> RP["Release Please Automation"]
        RP --> PyPI["PyPI Registry<br/>arize-phoenix*"]
        RP --> NPM["NPM Registry<br/>@arizeai/phoenix*"]
    end
```

**Current Manifest Version Table:**

| Package Name | Version |
| :--- | :--- |
| `arize-phoenix` (Root) | `21.1.0` [src/phoenix/version.py:1-1]() |
| `arize-phoenix-evals` | `3.10.0` [.release-please-manifest.json:1-1]() |
| `arize-phoenix-otel` | `0.17.3` [.release-please-manifest.json:1-1]() |
| `arize-phoenix-client` | `3.7.0` [.release-please-manifest.json:1-1]() |
| `phoenix-sqlean` | `0.2.2` [.release-please-manifest.json:1-1]() |

**Sources:** [.release-please-manifest.json:1-1](), [src/phoenix/version.py:1-1]()

---

## Dependency Management & Tooling

### Python (`uv`)
- Managed via `pyproject.toml` [pyproject.toml:1-82] and `uv.lock` [uv.lock:1-44].
- Uses dependency groups for testing, linting (`ruff`), and type checking (`mypy`) [pyproject.toml:88-182].
- Implements `exclude-newer-package` rules in `uv.lock` to lock internal dependencies against premature upgrades [uv.lock:29-36].

### TypeScript (`pnpm`)
- Workspace packages reference each other locally using the `workspace:*` specifier [js/packages/phoenix-client/package.json:123-124].
- Exact dependency resolution is tracked via `js/pnpm-lock.yaml`.

**Sources:** [pyproject.toml:1-182](), [uv.lock:1-44](), [js/packages/phoenix-client/package.json:121-129]()

---

# Page: Core Concepts & Terminology

# Core Concepts & Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/phoenix.mdx](docs/phoenix.mdx)
- [docs/phoenix/get-started.mdx](docs/phoenix/get-started.mdx)
- [docs/phoenix/get-started/get-started-evaluations.mdx](docs/phoenix/get-started/get-started-evaluations.mdx)
- [docs/phoenix/get-started/get-started-tracing.mdx](docs/phoenix/get-started/get-started-tracing.mdx)
- [docs/phoenix/sdk-api-reference.mdx](docs/phoenix/sdk-api-reference.mdx)
- [docs/phoenix/tracing/how-to-tracing/setup-tracing.mdx](docs/phoenix/tracing/how-to-tracing/setup-tracing.mdx)
- [docs/phoenix/tracing/how-to-tracing/setup-tracing/setup-using-phoenix-otel.mdx](docs/phoenix/tracing/how-to-tracing/setup-tracing/setup-using-phoenix-otel.mdx)
- [docs/snippets/agent-assisted-onboarding-prereq.mdx](docs/snippets/agent-assisted-onboarding-prereq.mdx)
- [docs/snippets/agent-assisted-onboarding.mdx](docs/snippets/agent-assisted-onboarding.mdx)
- [scripts/data/generate_traces.py](scripts/data/generate_traces.py)
- [src/phoenix/server/api/context.py](src/phoenix/server/api/context.py)
- [src/phoenix/server/api/dataloaders/__init__.py](src/phoenix/server/api/dataloaders/__init__.py)
- [src/phoenix/server/api/types/Experiment.py](src/phoenix/server/api/types/Experiment.py)
- [src/phoenix/server/api/types/MimeType.py](src/phoenix/server/api/types/MimeType.py)
- [src/phoenix/server/api/types/Project.py](src/phoenix/server/api/types/Project.py)
- [src/phoenix/server/api/types/ProjectSession.py](src/phoenix/server/api/types/ProjectSession.py)
- [src/phoenix/server/api/types/Span.py](src/phoenix/server/api/types/Span.py)
- [src/phoenix/server/api/types/Trace.py](src/phoenix/server/api/types/Trace.py)
- [src/phoenix/trace/schemas.py](src/phoenix/trace/schemas.py)
- [src/phoenix/trace/span_json_decoder.py](src/phoenix/trace/span_json_decoder.py)
- [src/phoenix/trace/span_json_encoder.py](src/phoenix/trace/span_json_encoder.py)
- [tests/unit/_helpers.py](tests/unit/_helpers.py)
- [tests/unit/server/api/types/test_Experiment.py](tests/unit/server/api/types/test_Experiment.py)
- [tests/unit/server/api/types/test_Project.py](tests/unit/server/api/types/test_Project.py)
- [tests/unit/server/api/types/test_ProjectSession.py](tests/unit/server/api/types/test_ProjectSession.py)
- [tests/unit/server/api/types/test_Trace.py](tests/unit/server/api/types/test_Trace.py)
- [tutorials/quickstarts/python_quickstart.ipynb](tutorials/quickstarts/python_quickstart.ipynb)

</details>



This page defines the core data entities, domain concepts, and architectural abstractions used throughout Phoenix. It serves as a comprehensive conceptual reference for onboarding engineers, detailing the primary data structures involved in tracing LLM applications, managing datasets, executing experiments, and evaluating model outputs.

---

## Overview of Core Entities

Phoenix's backend persistence and GraphQL API layers are built around several interconnected relational models and types that enable deep observability, experimentation, and evaluation of AI applications.

### Entity Relationship Diagram

```mermaid
graph TB
ProjectEntity["models.Project"] -->|"contains"| TraceEntity["models.Trace"]
TraceEntity -->|"contains"| SpanEntity["models.Span"]
SpanEntity -->|"parent_id"| SpanEntity
SessionEntity["models.ProjectSession"] -->|"groups"| TraceEntity
ProjectEntity -->|"has"| SessionEntity

DatasetEntity["models.Dataset"] -->|"versioned by"| DatasetVersionEntity["models.DatasetVersion"]
DatasetEntity -->|"contains"| DatasetExampleEntity["models.DatasetExample"]
DatasetExampleEntity -->|"versioned by"| DatasetExampleRevisionEntity["models.DatasetExampleRevision"]
DatasetExampleRevisionEntity -->|"belongs to"| DatasetVersionEntity
DatasetExampleEntity -->|"references"| SpanEntity

ExperimentEntity["models.Experiment"] -->|"uses"| DatasetVersionEntity
ExperimentEntity -->|"produces"| ExperimentRunEntity["models.ExperimentRun"]
ExperimentRunEntity -->|"for"| DatasetExampleEntity
ExperimentRunEntity -->|"creates"| TraceEntity

SpanEntity -->|"annotated by"| SpanAnnotationEntity["models.SpanAnnotation"]
TraceEntity -->|"annotated by"| TraceAnnotationEntity["models.TraceAnnotation"]
ExperimentRunEntity -->|"annotated by"| ExperimentRunAnnotationEntity["models.ExperimentRunAnnotation"]

EvaluatorEntity["models.Evaluator"] -->|"subtype"| LLMEvaluatorEntity["models.LLMEvaluator"]
EvaluatorEntity -->|"subtype"| CodeEvaluatorEntity["models.CodeEvaluator"]

LLMEvaluatorEntity -->|"uses"| PromptEntity["models.Prompt"]
LLMEvaluatorEntity -->|"uses"| PromptVersionEntity["models.PromptVersion"]

PromptEntity -->|"has versions"| PromptVersionEntity
```

Sources: `[src/phoenix/db/models.py:602-712]()`, `[src/phoenix/db/models.py:887-1163]()`, `[src/phoenix/db/models.py:1644-2087]()`, `[src/phoenix/db/models.py:1165-1428]()`

---

## Traces and Spans

### Trace

A **Trace** represents a complete, end-to-end execution flow through an LLM application. Each trace is uniquely identified by a `trace_id` and belongs to a **Project**. Traces act as the high-level containers for observability data.

- **Implementation**: The `models.Trace` SQLAlchemy ORM model defines columns such as `trace_id`, `project_rowid`, `start_time`, and `end_time`. `[src/phoenix/db/models.py:659-712]()`
- **Data Flow**: Traces are ingested during runtime through OpenTelemetry protocols (OTLP) via HTTP or gRPC and persisted to the underlying database. `[src/phoenix/server/app.py:171-172]()`
- **Key Class**: `models.Trace` manages database representation, while the GraphQL `Trace` type exposes it for client queries. `[src/phoenix/server/api/types/Trace.py:68-142]()`

| Property | Type | Description |
|----------|------|-------------|
| `trace_id` | `str` | Globally unique identifier for the trace |
| `project_rowid` | `int` | Foreign key referencing the owning project |
| `start_time` | `datetime` | Timestamp when the trace execution began |
| `end_time` | `datetime` | Timestamp when the trace execution completed |

Sources: `[src/phoenix/db/models.py:659-712]()`, `[src/phoenix/server/api/types/Trace.py:68-142]()`

---

### Span

A **Span** is the fundamental unit of work within a trace. Spans form a hierarchical tree structure via the `parent_id` foreign key relationship, where root spans have `parent_id=None`. Spans capture detailed execution metadata including inputs, outputs, token counts, timing, and error status.

- **Implementation**: The `models.Span` ORM model stores span data, including identifiers, names, timing, status codes, and OpenTelemetry attributes. `[src/phoenix/db/models.py:714-885]()`
- **Data Flow**: Spans are collected via distributed tracing instrumentation, processed by batch inserters, and fetched via `DataLoaders` to prevent N+1 queries. `[src/phoenix/server/api/dataloaders/__init__.py:85-86]()`
- **Key Classes**:
  - `models.Span` defines the database schema. `[src/phoenix/db/models.py:714-885]()`
  - GraphQL `Span` type exposes fields with data loader batching. `[src/phoenix/server/api/types/Span.py:128-150]()`
  - `SpanKind` enum categorizes span operations for UI rendering and analytics. `[src/phoenix/server/api/types/Span.py:57-80]()`

| Property | Type | Description |
|----------|------|-------------|
| `id` | `SpanRowId` | Internal database row ID |
| `parent_id` | `Optional[ID]` | Parent span identifier (null for root spans) |
| `name` | `str` | Human-readable operation name |
| `span_kind` | `SpanKind` | Category of work (LLM, RETRIEVER, TOOL, etc.) |
| `start_time` | `datetime` | Execution start timestamp |
| `end_time` | `datetime` | Execution end timestamp |
| `status_code` | `SpanStatusCode` | Status code (`OK`, `ERROR`, `UNSET`) |

Sources: `[src/phoenix/db/models.py:714-885]()`, `[src/phoenix/server/api/dataloaders/__init__.py:85-86]()`, `[src/phoenix/server/api/types/Span.py:57-150]()`

---

### Natural Language to Code Entity Mapping: Tracing

This diagram maps high-level tracing concepts to specific code entities within the Phoenix codebase.

```mermaid
graph LR
subgraph "Natural Language Space"
    UserTrace["'A full user request'"]
    UserSpan["'A specific model call'"]
    UserProject["'The production app'"]
end

subgraph "Code Entity Space"
    TraceEntity["models.Trace"]
    SpanEntity["models.Span"]
    ProjectEntity["models.Project"]
    
    GqlTrace["GraphQL Trace"]
    GqlSpan["GraphQL Span"]
    
    IngestFunc["BulkInserter"]
end

UserTrace --- TraceEntity
UserSpan --- SpanEntity
UserProject --- ProjectEntity

TraceEntity --- GqlTrace
SpanEntity --- GqlSpan
SpanEntity --- IngestFunc
```

Sources: `[src/phoenix/db/models.py:602-885]()`, `[src/phoenix/server/api/types/Span.py:128-150]()`, `[src/phoenix/server/api/types/Trace.py:68-142]()`, `[src/phoenix/db/bulk_inserter.py:1-50]()`

---

### SpanKind Enumeration

`SpanKind` categorizes the nature of work represented by a span, driving filtering, UI representation, and evaluation logic.

| Value | Description |
|-------|-------------|
| `CHAIN` | Orchestration or workflow span |
| `LLM` | LLM inference invocation |
| `RETRIEVER` | Document retrieval operation |
| `RERANKER` | Document reranking operation |
| `EMBEDDING` | Embedding generation |
| `TOOL` | Tool or function execution |
| `AGENT` | Agent decision-making loop |
| `EVALUATOR` | Evaluation logic execution |
| `GUARDRAIL` | Guardrail validation check |
| `UNKNOWN` | Uncategorized operation |

- Defined as `SpanKind` enum in `src/phoenix/server/api/types/Span.py`. `[src/phoenix/server/api/types/Span.py:57-80]()`
- Supports case-insensitive normalization and fallback handling.

Sources: `[src/phoenix/server/api/types/Span.py:57-80]()`

---

## Projects and Sessions

### Project

A **Project** is the top-level organizational namespace in Phoenix. All traces, sessions, datasets, and experiments are scoped to a project, allowing isolation between different applications or environments.

- **Implementation**:
  - `models.Project` ORM model stores project metadata. `[src/phoenix/db/models.py:602-640]()`
  - GraphQL `Project` type exposes project fields and aggregate metrics. `[src/phoenix/server/api/types/Project.py:61-122]()`
  - Default project name is provided by `DEFAULT_PROJECT_NAME`. `[src/phoenix/config.py:60-60]()`

| Property | Type | Description |
|----------|------|-------------|
| `id` | `int` | Unique project identifier |
| `name` | `str` | Project name |
| `description` | `Optional[str]` | Optional project description |

Sources: `[src/phoenix/db/models.py:602-640]()`, `[src/phoenix/server/api/types/Project.py:61-122]()`, `[src/phoenix/config.py:60-60]()`

---

### ProjectSession

A **ProjectSession** groups related traces into a logical unit—typically representing a multi-turn user conversation or workflow session within a project.

- **Implementation**:
  - `models.ProjectSession` stores session metadata. `[src/phoenix/db/models.py:642-657]()`
  - GraphQL `ProjectSession` type exposes session properties and aggregates. `[src/phoenix/server/api/types/ProjectSession.py:1-50]()`
  - Session filtering utilizes a custom domain-specific language (DSL). `[src/phoenix/server/api/types/Project.py:77-83]()`

| Property | Type | Description |
|----------|------|-------------|
| `id` | `int` | Unique session identifier |
| `project_id` | `int` | Foreign key to owning project |
| `name` | `str` | Session name or identifier |
| `start_time` | `datetime` | Session start timestamp |
| `end_time` | `datetime` | Session end timestamp |

Sources: `[src/phoenix/db/models.py:642-657]()`, `[src/phoenix/server/api/types/ProjectSession.py:1-50]()`, `[src/phoenix/server/api/types/Project.py:77-83]()`

---

## Datasets and Experiments

### Dataset

A **Dataset** contains a versioned collection of structured examples used for evaluations and benchmarking experiments. Datasets support example revisions and split management.

- **Implementation**:
  - `models.Dataset` and `models.DatasetVersion` manage datasets and versions. `[src/phoenix/db/models.py:887-936]()`
  - `models.DatasetExample` stores individual benchmark examples. `[src/phoenix/db/models.py:938-964]()`
  - GraphQL `Dataset` type exposes dataset entities and relationships. `[src/phoenix/server/api/types/Dataset.py:44-146]()`

| Property | Type | Description |
|----------|------|-------------|
| `id` | `int` | Unique dataset identifier |
| `name` | `str` | Dataset name |
| `description` | `Optional[str]` | Optional description |

Sources: `[src/phoenix/db/models.py:887-936]()`, `[src/phoenix/server/api/types/Dataset.py:44-146]()`

---

### Experiment

An **Experiment** executes evaluations of task functions over a specific dataset version, tracking individual run results, performance metrics, and comparisons.

- **Implementation**:
  - `models.Experiment` stores experiment configurations and metadata. `[src/phoenix/db/models.py:1041-1100]()`
  - The `ExperimentRunner` daemon handles execution of experiment jobs. `[src/phoenix/server/app.py:126-126]()`
  - GraphQL `Experiment` type exposes run results. `[src/phoenix/server/api/types/Experiment.py:46-70]()`

Sources: `[src/phoenix/db/models.py:1041-1100]()`, `[src/phoenix/server/app.py:126-126]()`, `[src/phoenix/server/api/types/Experiment.py:46-70]()`

---

## Annotations

Annotations attach feedback, labels, scores, or metadata to spans, traces, or experiment runs. They can be generated by humans, LLM judges, or code-based evaluators.

### Annotation Interface (GraphQL)

The core annotation types share a common interface defining feedback attributes:

| Property | Type | Description |
|----------|------|-------------|
| `name` | `String!` | Annotation name (e.g., `hallucination`, `qa_correctness`) |
| `annotatorKind` | `AnnotatorKind!` | Originator kind (`LLM`, `HUMAN`, `CODE`) |
| `label` | `String` | Categorical label value |
| `score` | `Float` | Numeric score value |

- **Implementation**:
  - `models.SpanAnnotation` `[src/phoenix/db/models.py:1359-1428]()`
  - `models.TraceAnnotation` `[src/phoenix/db/models.py:1288-1357]()`
  - `models.ExperimentRunAnnotation` `[src/phoenix/db/models.py:1165-1286]()`

Sources: `[src/phoenix/db/models.py:1165-1428]()`, `[src/phoenix/server/api/types/SpanAnnotation.py:1-50]()`

---

## Evaluators

Evaluators assess LLM outputs by applying metrics, prompt-based grading, or programmatic assertion functions.

### Natural Language to Code Entity Mapping: Evaluation

```mermaid
graph LR
subgraph "Natural Language Space"
    UserEval["'An LLM-based judge'"]
    UserMapping["'Input field mapping'"]
    UserResult["'The evaluation score'"]
end

subgraph "Code Entity Space"
    LLMEval["models.LLMEvaluator"]
    CodeEval["models.CodeEvaluator"]
    InputMap["InputMapping"]
    Annotation["models.SpanAnnotation"]
    
    TemplateInfer["infer_input_schema_from_template"]
end

UserEval --- LLMEval
UserEval --- CodeEval
UserMapping --- InputMap
UserMapping --- TemplateInfer
UserResult --- Annotation
```

Sources: `[src/phoenix/db/models.py:1732-1846]()`, `[src/phoenix/db/models.py:1165-1428]()`, `[src/phoenix/db/types/evaluators.py:1-1]()`, `[src/phoenix/server/api/evaluators.py:39-45]()`

---

### LLMEvaluator

An `LLMEvaluator` prompts an LLM with structured criteria and templates, parsing the output into quantitative scores or qualitative labels.

- **Implementation**:
  - Stored in `models.LLMEvaluator`. `[src/phoenix/db/models.py:1732-1846]()`
  - References prompt templates and version configurations.
  - Conforms to annotation configurations defined in `AnnotationConfig`. `[src/phoenix/db/types/annotation_configs.py:57-64]()`

Sources: `[src/phoenix/db/models.py:1732-1846]()`, `[src/phoenix/server/api/types/Evaluator.py:80-86]()`, `[src/phoenix/db/types/annotation_configs.py:57-64]()`

---

## Prompts and Versions

### Prompt

A **Prompt** organizes prompt templates into version-controlled entities, enabling iterative prompt engineering and tracking.

- **Implementation**:
  - `models.Prompt` stores prompt metadata and links to version history. `[src/phoenix/db/models.py:1866-1896]()`

Sources: `[src/phoenix/db/models.py:1866-1896]()`

### PromptVersion

A **PromptVersion** contains the concrete template definition, model invocation parameters, and response format specifications.

- **Implementation**:
  - Stored in `models.PromptVersion`. `[src/phoenix/db/models.py:1898-2087]()`
  - Supports chat and text templates, variables, and model provider configurations.
  - Exposed via the GraphQL `PromptVersion` type. `[src/phoenix/server/api/types/PromptVersion.py:1-50]()`

Sources: `[src/phoenix/db/models.py:1898-2087]()`, `[src/phoenix/server/api/types/PromptVersion.py:1-50]()`

---

## Summary Table of Core Concepts

| Concept | Description | Key Code Entities |
|---------|-------------|-------------------|
| Project | Top-level container for all artifacts | `models.Project`, GraphQL `Project` |
| ProjectSession | Grouping of related traces (e.g., user session) | `models.ProjectSession`, GraphQL `ProjectSession` |
| Trace | Complete LLM request execution flow | `models.Trace`, GraphQL `Trace` |
| Span | Fundamental unit of work within a trace | `models.Span`, GraphQL `Span`, `SpanKind` enum |
| Dataset | Versioned collection of benchmark examples | `models.Dataset`, `models.DatasetVersion`, GraphQL `Dataset` |
| Experiment | Execution of evaluations over a dataset version | `models.Experiment`, GraphQL `Experiment` |
| ExperimentRun | Single task example run within an experiment | `models.ExperimentRun`, GraphQL `ExperimentRun` |
| Annotation | Feedback, scores, or metadata on spans or runs | `models.SpanAnnotation`, `models.TraceAnnotation`, `models.ExperimentRunAnnotation` |
| Evaluator | Logic applying scoring or classification | `models.Evaluator`, `models.LLMEvaluator`, `models.CodeEvaluator` |
| Prompt | Versioned prompt template collection | `models.Prompt`, `models.PromptVersion`, GraphQL `Prompt` |

Sources: `[src/phoenix/db/models.py:602-2087]()`, `[src/phoenix/server/api/types/Span.py:57-267]()`, `[src/phoenix/server/api/types/Trace.py:68-142]()`

---

# Page: Server Architecture

# Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cspell.json](cspell.json)
- [src/phoenix/config.py](src/phoenix/config.py)
- [src/phoenix/db/engines.py](src/phoenix/db/engines.py)
- [src/phoenix/server/api/routers/oauth2.py](src/phoenix/server/api/routers/oauth2.py)
- [src/phoenix/server/app.py](src/phoenix/server/app.py)
- [src/phoenix/server/main.py](src/phoenix/server/main.py)
- [src/phoenix/server/oauth2.py](src/phoenix/server/oauth2.py)
- [src/phoenix/server/templates/index.html](src/phoenix/server/templates/index.html)
- [src/phoenix/services.py](src/phoenix/services.py)
- [src/phoenix/session/session.py](src/phoenix/session/session.py)
- [src/phoenix/trace/fixtures.py](src/phoenix/trace/fixtures.py)
- [src/phoenix/trace/utils.py](src/phoenix/trace/utils.py)
- [tests/integration/auth/test_oidc.py](tests/integration/auth/test_oidc.py)
- [tests/unit/db/test_engines.py](tests/unit/db/test_engines.py)
- [tests/unit/server/api/routers/test_oauth2.py](tests/unit/server/api/routers/test_oauth2.py)
- [tests/unit/server/test_oauth2.py](tests/unit/server/test_oauth2.py)
- [tests/unit/test_config.py](tests/unit/test_config.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the Phoenix server architecture, outlining its FastAPI application structure, API layers, data storage approach, and background services. The Phoenix server is designed to:

- Serve HTTP/gRPC endpoints for ingesting OpenTelemetry traces via the OTLP protocol.
- Host GraphQL and REST APIs for querying and managing observability, evaluation, and experiment data.
- Serve the React-based frontend web UI static assets.
- Manage asynchronous background daemons for batch insertions, cost calculations, experiment execution, and model synchronization.

This is a parent-level overview. For deep technical details, refer to the individual child subsystems:

- [Application Server & Configuration](#2.1) — FastAPI app structure, startup lifecycle, configuration management, and session handling.
- [GraphQL API](#2.2) — Strawberry-based schema, resolvers, context injection, and DataLoader N+1 query optimization.
- [REST API & OpenAPI](#2.3) — REST endpoints, OpenAPI specs, and v1 routers for spans, traces, datasets, and prompts.
- [OTLP Ingestion & gRPC Server](#2.4) — Ingestion via OpenTelemetry OTLP over HTTP and gRPC, with the `GrpcServer` and `BulkInserter`.
- [Database Layer & Migrations](#2.5) — SQLAlchemy ORM models, Alembic migrations, PostgreSQL and SQLite support, and `phoenix-sqlean`.
- [Authentication & Authorization](#2.6) — OAuth2, LDAP, RBAC, API keys, and JWT store management.
- [Cost Tracking & Model Pricing](#2.7) — Model cost manifests, `GenerativeModelStore`, and `SpanCostCalculator`.

**Sources:** [src/phoenix/server/main.py:17-44](), [src/phoenix/server/app.py:1-177]()

---

## Application Lifecycle & Startup

The server initializes by configuring logging and settings [src/phoenix/server/main.py:17-43](), establishing an asynchronous database engine [src/phoenix/db/engines.py:109-132](), constructing the FastAPI application via `create_app()` [src/phoenix/server/app.py:1-177](), and spinning up background daemon tasks within its lifespan context.

Diagram: Server Startup Lifecycle
```mermaid
sequenceDiagram
    participant CLI as "main() [src/phoenix/server/main.py]"
    participant Engine as "create_async_engine() [src/phoenix/db/engines.py]"
    participant App as "create_app() [src/phoenix/server/app.py]"
    participant Lifespan as "FastAPI Lifespan Context"
    participant Daemons as "Background Daemons"

    CLI->>Engine: "Initialize Async Engine & Migrations"
    CLI->>App: "Build FastAPI App & Middleware Stack"
    App->>Lifespan: "Register Lifespan Manager"
    CLI->>Lifespan: "Start Uvicorn Server"
    Lifespan->>Daemons: "Start BulkInserter, GrpcServer, SpanCostCalculator"
    Note over Lifespan,Daemons: "Server ready to ingest telemetry and serve requests"
```
**Sources:** [src/phoenix/server/main.py:17-44](), [src/phoenix/db/engines.py:109-132]()

For further details on configuration management, environment variables, the `serve` command, and boot sequences, see [Application Server & Configuration](#2.1).

---

## API Subsystems

Phoenix provides three primary interface layers to support programmatic clients, UIs, and telemetry collectors:

- **GraphQL API**: Powered by `strawberry` and structured around Relay-compliant nodes and connections. For details, see [GraphQL API](#2.2).
- **REST API (v1)**: Exposes endpoints for spans, traces, datasets, prompts, and experiments using FastAPI routers [src/phoenix/server/app.py:98-109](). For details, see [REST API & OpenAPI](#2.3).
- **OTLP Ingestion & gRPC Server**: Ingests OpenTelemetry traces via `GrpcServer` and bulk insertion pipelines [src/phoenix/server/app.py:90-134](). For details, see [OTLP Ingestion & gRPC Server](#2.4).

**Sources:** [src/phoenix/server/app.py:90-134]()

---

## Data Storage & Database Layer

Phoenix uses SQLAlchemy to support both **SQLite** (leveraging the `phoenix-sqlean` extension package for advanced math and text functions) and **PostgreSQL** [src/phoenix/db/engines.py:14-28](). 

Database migrations are managed via Alembic. To eliminate N+1 query performance bottlenecks during complex GraphQL resolutions, Phoenix relies heavily on the `DataLoader` pattern injected via the request `Context` [src/phoenix/server/api/context.py:40-164]().

For details on ORM models, database schemas, and DDL tools, see [Database Layer & Migrations](#2.5).

**Sources:** [src/phoenix/db/engines.py:14-28](), [src/phoenix/server/api/context.py:40-164]()

---

## Authentication, Authorization & Cost Tracking

The server integrates robust security and tracking subsystems:
- **Authentication & Authorization**: Supports OAuth2 flows, LDAP, local credentials, and role-based access control (RBAC) governed by `JwtStore` and bearer token middleware [src/phoenix/server/api/routers/oauth2.py:1-93](). For details, see [Authentication & Authorization](#2.6).
- **Cost Tracking & Model Pricing**: Computes LLM token costs dynamically using `SpanCostCalculator` backed by model pricing manifests and the `GenerativeModelStore` daemon [src/phoenix/server/app.py:123-128](). For details, see [Cost Tracking & Model Pricing](#2.7).

**Sources:** [src/phoenix/server/app.py:123-128](), [src/phoenix/server/api/routers/oauth2.py:1-93]()

---

## Architecture Bridging Diagrams

### Code-to-System Mapping: Ingestion Path

Diagram: Ingestion Pipeline Routing
```mermaid
graph LR
    subgraph "ClientExporters"
        OTLP["OTLPExporter"]
    end

    subgraph "ServerIngestionLayer"
        GRPC["GrpcServer [src/phoenix/server/grpc_server.py]"]
        REST["RESTApiV1 [src/phoenix/server/api/routers/v1]"]
    end

    subgraph "ProcessingPipeline"
        BI["BulkInserter [src/phoenix/db/bulk_inserter.py]"]
    end

    subgraph "PersistenceLayer"
        DB["AsyncEngine [src/phoenix/db/engines.py]"]
    end

    OTLP -->|gRPC OTLP| GRPC
    OTLP -->|HTTP OTLP| REST
    GRPC --> BI
    REST --> BI
    BI --> DB
```
**Sources:** [src/phoenix/server/app.py:90-134](), [src/phoenix/db/engines.py:14-132]()

### Code-to-System Mapping: GraphQL Query Execution

Diagram: GraphQL Execution Flow
```mermaid
graph TD
    subgraph "TransportLayer"
        REQ["StarletteRequest [src/phoenix/server/app.py]"]
    end

    subgraph "RouterLayer"
        GQL["GraphQLRouter [src/strawberry/fastapi]"]
        CTX["build_context() [src/phoenix/server/api/context.py]"]
    end

    subgraph "ResolutionLayer"
        QUERY["queries.py [src/phoenix/server/api/queries.py]"]
        LOADERS["CacheForDataLoaders [src/phoenix/server/api/dataloaders/__init__.py]"]
    end

    subgraph "DatabaseLayer"
        ORM["SQLAlchemyORM [src/phoenix/db/models.py]"]
    end

    REQ --> GQL
    GQL --> CTX
    CTX --> QUERY
    QUERY --> LOADERS
    LOADERS --> ORM
```
**Sources:** [src/phoenix/server/app.py:1-177](), [src/phoenix/server/api/context.py:119-164]()

---

## Notebook Session Management

For interactive development within Jupyter or cloud notebooks, Phoenix provides the `Session` abstraction (`ThreadSession` and `ProcessSession`) which maintains a 1-to-1 shared state with the Phoenix App service [src/phoenix/session/session.py:70-218]().

**Sources:** [src/phoenix/session/session.py:70-218]()

---

# Page: Application Server & Configuration

# Application Server & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/python/RULE.md](.cursor/rules/python/RULE.md)
- [cspell.json](cspell.json)
- [examples/computer_use_agent/instrumentor.py](examples/computer_use_agent/instrumentor.py)
- [pytest-quiet.ini](pytest-quiet.ini)
- [src/phoenix/config.py](src/phoenix/config.py)
- [src/phoenix/db/engines.py](src/phoenix/db/engines.py)
- [src/phoenix/logging/_config.py](src/phoenix/logging/_config.py)
- [src/phoenix/server/api/redaction.py](src/phoenix/server/api/redaction.py)
- [src/phoenix/server/api/routers/oauth2.py](src/phoenix/server/api/routers/oauth2.py)
- [src/phoenix/server/app.py](src/phoenix/server/app.py)
- [src/phoenix/server/cli/boot_message.py](src/phoenix/server/cli/boot_message.py)
- [src/phoenix/server/cli/commands/serve.py](src/phoenix/server/cli/commands/serve.py)
- [src/phoenix/server/email/sender.py](src/phoenix/server/email/sender.py)
- [src/phoenix/server/email/templates/db_disk_usage_notification.html](src/phoenix/server/email/templates/db_disk_usage_notification.html)
- [src/phoenix/server/email/templates/password_reset.html](src/phoenix/server/email/templates/password_reset.html)
- [src/phoenix/server/email/templates/welcome.html](src/phoenix/server/email/templates/welcome.html)
- [src/phoenix/server/email/types.py](src/phoenix/server/email/types.py)
- [src/phoenix/server/main.py](src/phoenix/server/main.py)
- [src/phoenix/server/oauth2.py](src/phoenix/server/oauth2.py)
- [src/phoenix/server/telemetry.py](src/phoenix/server/telemetry.py)
- [src/phoenix/server/templates/index.html](src/phoenix/server/templates/index.html)
- [src/phoenix/server/thread_server.py](src/phoenix/server/thread_server.py)
- [src/phoenix/services.py](src/phoenix/services.py)
- [src/phoenix/session/session.py](src/phoenix/session/session.py)
- [src/phoenix/trace/__init__.py](src/phoenix/trace/__init__.py)
- [src/phoenix/trace/fixtures.py](src/phoenix/trace/fixtures.py)
- [src/phoenix/trace/projects.py](src/phoenix/trace/projects.py)
- [src/phoenix/trace/utils.py](src/phoenix/trace/utils.py)
- [src/phoenix/utilities/__init__.py](src/phoenix/utilities/__init__.py)
- [tests/integration/auth/test_oidc.py](tests/integration/auth/test_oidc.py)
- [tests/integration/server/test_db_disk_usage_monitor.py](tests/integration/server/test_db_disk_usage_monitor.py)
- [tests/unit/db/test_engines.py](tests/unit/db/test_engines.py)
- [tests/unit/server/api/routers/test_oauth2.py](tests/unit/server/api/routers/test_oauth2.py)
- [tests/unit/server/cli/commands/test_serve.py](tests/unit/server/cli/commands/test_serve.py)
- [tests/unit/server/cli/test_boot_message.py](tests/unit/server/cli/test_boot_message.py)
- [tests/unit/server/test_oauth2.py](tests/unit/server/test_oauth2.py)
- [tests/unit/server/test_telemetry.py](tests/unit/server/test_telemetry.py)
- [tests/unit/session/test_root_path.py](tests/unit/session/test_root_path.py)
- [tests/unit/session/test_thread_session_auth.py](tests/unit/session/test_thread_session_auth.py)
- [tests/unit/test_config.py](tests/unit/test_config.py)

</details>



## Purpose and Scope

This document details the Phoenix application server architecture, covering its FastAPI application setup, startup lifecycle, configuration management, environment variables, command-line interface (`serve` command and boot message), and session handling. The server forms the core backbone for all Phoenix HTTP endpoints, GraphQL resolvers, OTLP ingestion pipelines, and background daemons.

Sources: [src/phoenix/server/app.py:1-173](), [src/phoenix/config.py:1-173]()

---

## Server Architecture Overview

Phoenix's application server is built on top of FastAPI and Starlette, initialized via the `create_app()` factory function [src/phoenix/server/app.py:1-173](). It supports two runtime modes:
1. **Thread-Based Server (`ThreadServer`)**: Runs the FastAPI application within a background thread in the same process, heavily used for interactive notebook sessions [src/phoenix/session/session.py:197-216]().
2. **Process-Based Server (`AppService`)**: Manages Phoenix as a standalone subprocess (`python main.py serve`) with full process lifecycle control via CLI commands [src/phoenix/services.py:102-136](), [src/phoenix/server/main.py:17-32]().

The following diagram bridges natural language descriptions to the concrete code entities that instantiate and manage the Phoenix server runtime.

### Phoenix Server Component Architecture

```mermaid
graph TB
    subgraph "Entry & Invocation"
        main["main() <br/> phoenix.server.main"]
        launch["AppService <br/> phoenix.services"]
    end

    subgraph "Server Runtimes"
        uvicorn["uvicorn.Server <br/> production"]
        thread_srv["ThreadServer <br/> phoenix.server.thread_server"]
    end

    subgraph "FastAPI Application Factory"
        create_app["create_app() <br/> phoenix.server.app"]
        lifespan["_lifespan() <br/> phoenix.server.app"]
        app_inst["FastAPI <br/> starlette.applications"]
    end

    subgraph "Routers & Endpoints"
        v1_router["create_v1_router() <br/> /v1/*"]
        gql_router["build_graphql_schema() <br/> /graphql"]
        auth_router["create_auth_router() <br/> /auth/*"]
        agents_router["create_agents_router() <br/> /agents"]
    end

    subgraph "Background Daemons"
        bulk["BulkInserter <br/> phoenix.db.bulk_inserter"]
        grpc["GrpcServer <br/> phoenix.server.grpc_server"]
        sweeper["TraceDataSweeper <br/> phoenix.server.retention"]
        cost["SpanCostCalculator <br/> phoenix.server.cost_tracking"]
    end

    main --> uvicorn
    launch --> thread_srv
    uvicorn --> create_app
    thread_srv --> create_app
    create_app --> app_inst
    create_app --> lifespan
    
    app_inst --> v1_router
    app_inst --> gql_router
    app_inst --> auth_router
    app_inst --> agents_router

    lifespan --> bulk
    lifespan --> grpc
    lifespan --> sweeper
    lifespan --> cost
```

Sources: [src/phoenix/server/app.py:1-173](), [src/phoenix/server/main.py:17-32](), [src/phoenix/services.py:102-136](), [src/phoenix/session/session.py:197-216]()

---

## FastAPI Application Creation & Structure

The FastAPI application instance is constructed inside `create_app()` [src/phoenix/server/app.py:1-173](). It mounts several modular routers, configures middleware stacks, and integrates GraphQL and REST services.

### API Router Integration

```mermaid
graph LR
    subgraph "FastAPI App Instance"
        app["FastAPI app"]
    end

    subgraph "Routers"
        v1["create_v1_router() <br/> REST API v1"]
        gql["create_graphql_router() <br/> GraphQL & Subscriptions"]
        auth["create_auth_router() <br/> Authentication API"]
        oauth["oauth2_router <br/> OAuth2 & OIDC"]
        agents["create_agents_router() <br/> PXI Agent Endpoints"]
        static["StaticFiles <br/> React SPA UI"]
    end

    app --> v1
    app --> gql
    app --> auth
    app --> oauth
    app --> agents
    app --> static
```

Key routers and middleware integrated into the application include:
- **REST v1 Router**: Built via `create_v1_router()`, exposing spans, traces, datasets, prompts, and experiments [src/phoenix/server/app.py:100-111]().
- **GraphQL Router**: Built via `build_graphql_schema()` and mounted via `GraphQLRouter` at `/graphql` [src/phoenix/server/app.py:57-122]().
- **Authentication & OAuth2 Routers**: Handled via `create_auth_router()` and `oauth2_router` [src/phoenix/server/app.py:104-110]().
- **Agents Router**: Mounted via `create_agents_router()` for PXI assistant interactions [src/phoenix/server/app.py:103]().
- **Middleware Stack**: Includes `CORSMiddleware`, `AuthenticationMiddleware` using `BearerTokenAuthBackend`, custom GZip compression, and request origin validation [src/phoenix/server/app.py:33-55]().

Sources: [src/phoenix/server/app.py:33-173]()

---

## Server Lifecycle Management (Lifespan)

Phoenix uses Starlette's lifespan protocol (`_lifespan` in `src/phoenix/server/app.py`) to manage startup and shutdown sequences [src/phoenix/server/app.py:1-173]().

### Lifespan Daemon Execution Flow

```mermaid
sequenceDiagram
    participant FastAPI as "FastAPI App"
    participant Life as "_lifespan()"
    participant Stack as "AsyncExitStack"
    participant Bulk as "BulkInserter"
    participant Grpc as "GrpcServer"
    participant Sweeper as "TraceDataSweeper"

    FastAPI->>Life: "Startup Event"
    Life->>Stack: "Enter AsyncExitStack"
    Life->>Bulk: "Start BulkInserter background worker"
    Life->>Grpc: "Start GrpcServer (Port 4317)"
    Life->>Sweeper: "Start TraceDataSweeper retention loop"
    Life-->>FastAPI: "Yield app state & enqueue functions"
    
    Note over FastAPI: "Server actively serving requests & ingesting traces"

    FastAPI->>Life: "Shutdown Event"
    Life->>Stack: "Pop & close all async contexts in reverse"
    Life-->>FastAPI: "Shutdown complete"
```

Background tasks and daemons managed in this block include `BulkInserter` [src/phoenix/db/bulk_inserter.py](), `GrpcServer` [src/phoenix/server/grpc_server.py](), `DmlEventHandler` [src/phoenix/server/dml_event_handler.py](), `SpanCostCalculator` [src/phoenix/server/cost_tracking/span_cost_calculator.py](), `TraceDataSweeper` [src/phoenix/server/retention.py](), `GenerativeModelStore` [src/phoenix/server/daemons/generative_model_store.py](), `DbDiskUsageMonitor` [src/phoenix/server/daemons/db_disk_usage_monitor.py](), and `ExperimentRunner` [src/phoenix/server/daemons/experiment_runner.py]().

Sources: [src/phoenix/server/app.py:1-173](), [src/phoenix/db/bulk_inserter.py](), [src/phoenix/server/grpc_server.py]()

---

## Command Line Interface & Boot Message

Phoenix is launched via its CLI entrypoint defined in `src/phoenix/server/main.py` [src/phoenix/server/main.py:1-45](). The `main()` function registers subcommands such as `serve`, `db`, and `datagen` [src/phoenix/server/main.py:21-30]().

When running `phoenix serve`, the server initializes settings and renders a startup banner (`BootMessage`) defined in `src/phoenix/server/cli/boot_message.py` [src/phoenix/server/cli/boot_message.py:1-188](). The boot message displays active configuration parameters, storage backends, authentication settings, feature toggles, and OTLP ingestion endpoints.

Sources: [src/phoenix/server/main.py:1-45](), [src/phoenix/server/cli/boot_message.py:1-188]()

---

## Configuration Management & Environment Variables

Phoenix uses environment variables prefixed with `PHOENIX_` or standard OpenTelemetry variables (like `OTEL_EXPORTER_OTLP_ENDPOINT`) to configure runtime behavior [src/phoenix/config.py:50-173]().

### Key Environment Variables

| Variable Name | Description | Default Value |
| :--- | :--- | :--- |
| `PHOENIX_PORT` | HTTP server port | `6006` [src/phoenix/config.py:53]() |
| `PHOENIX_GRPC_PORT` | gRPC server port for OTLP | `4317` [src/phoenix/config.py:54]() |
| `PHOENIX_HOST` | Bind address for HTTP and gRPC | `127.0.0.1` [src/phoenix/config.py:55]() |
| `PHOENIX_SQL_DATABASE_URL` | SQLAlchemy connection string | SQLite temporary/local file |
| `PHOENIX_ENABLE_AUTH` | Enables bearer token and user authentication | `False` |
| `PHOENIX_WORKING_DIR` | Directory for file datasets and exports | System temp or working path [src/phoenix/config.py:145-149]() |

Runtime settings are initialized through `initialize_settings()` in `src/phoenix/server/main.py` which populates the global `Settings` singleton [src/phoenix/server/main.py:33-43]().

Sources: [src/phoenix/config.py:50-173](), [src/phoenix/server/main.py:33-43](), [src/phoenix/settings.py]()

---

## Session and Notebook Handling

For integration with Jupyter notebooks and interactive scripts, Phoenix provides a `Session` class hierarchy in `src/phoenix/session/session.py` [src/phoenix/session/session.py:82-216]().

- **`ThreadSession`**: Instantiates the FastAPI server inside a background daemon thread (`ThreadServer`), allowing in-process usage without spawning external OS processes [src/phoenix/session/session.py:197-216](), [src/phoenix/server/thread_server.py]().
- **`ProcessSession`**: Manages a detached server subprocess via `AppService` [src/phoenix/session/session.py:160-196](), [src/phoenix/services.py:102-136]().

Both session types expose utility methods like `view()` to embed the Phoenix UI inside notebooks via IPython `IFrame` [src/phoenix/session/session.py:126-145]().

Sources: [src/phoenix/session/session.py:82-216](), [src/phoenix/services.py:102-136]()

---

## Database Configuration & Engines

Database interactions are managed via SQLAlchemy (`create_async_engine`) with support for SQLite and PostgreSQL [src/phoenix/db/engines.py:1-174](). When SQLite is selected, Phoenix automatically loads the `phoenix-sqlean` extensions (`text`, `stats`, `time`, `crypto`) to support advanced analytics queries [src/phoenix/db/engines.py:26-28](). Connection pools enforce SQLite pragmas like `WAL` journal mode and custom busy timeouts to ensure robust concurrent read/write ingestion performance [src/phoenix/db/engines.py:52-78]().

Sources: [src/phoenix/db/engines.py:1-174]()

---

# Page: GraphQL API

# GraphQL API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/data/generate_traces.py](scripts/data/generate_traces.py)
- [src/phoenix/db/alembic.ini](src/phoenix/db/alembic.ini)
- [src/phoenix/db/migrate.py](src/phoenix/db/migrate.py)
- [src/phoenix/db/migrations/__init__.py](src/phoenix/db/migrations/__init__.py)
- [src/phoenix/db/migrations/env.py](src/phoenix/db/migrations/env.py)
- [src/phoenix/db/migrations/versions/02463bd83119_add_evaluators.py](src/phoenix/db/migrations/versions/02463bd83119_add_evaluators.py)
- [src/phoenix/db/migrations/versions/10460e46d750_datasets.py](src/phoenix/db/migrations/versions/10460e46d750_datasets.py)
- [src/phoenix/db/migrations/versions/3be8647b87d8_add_token_columns_to_spans_table.py](src/phoenix/db/migrations/versions/3be8647b87d8_add_token_columns_to_spans_table.py)
- [src/phoenix/db/migrations/versions/cf03bd6bae1d_init.py](src/phoenix/db/migrations/versions/cf03bd6bae1d_init.py)
- [src/phoenix/db/models.py](src/phoenix/db/models.py)
- [src/phoenix/server/api/context.py](src/phoenix/server/api/context.py)
- [src/phoenix/server/api/dataloaders/__init__.py](src/phoenix/server/api/dataloaders/__init__.py)
- [src/phoenix/server/api/dataloaders/annotation_summaries.py](src/phoenix/server/api/dataloaders/annotation_summaries.py)
- [src/phoenix/server/api/dataloaders/document_evaluation_summaries.py](src/phoenix/server/api/dataloaders/document_evaluation_summaries.py)
- [src/phoenix/server/api/dataloaders/latency_ms_quantile.py](src/phoenix/server/api/dataloaders/latency_ms_quantile.py)
- [src/phoenix/server/api/dataloaders/min_start_or_max_end_times.py](src/phoenix/server/api/dataloaders/min_start_or_max_end_times.py)
- [src/phoenix/server/api/dataloaders/record_counts.py](src/phoenix/server/api/dataloaders/record_counts.py)
- [src/phoenix/server/api/dataloaders/token_counts.py](src/phoenix/server/api/dataloaders/token_counts.py)
- [src/phoenix/server/api/input_types/ProjectSessionSort.py](src/phoenix/server/api/input_types/ProjectSessionSort.py)
- [src/phoenix/server/api/mutations/evaluator_mutations.py](src/phoenix/server/api/mutations/evaluator_mutations.py)
- [src/phoenix/server/api/queries.py](src/phoenix/server/api/queries.py)
- [src/phoenix/server/api/schema.py](src/phoenix/server/api/schema.py)
- [src/phoenix/server/api/types/AnnotationSummary.py](src/phoenix/server/api/types/AnnotationSummary.py)
- [src/phoenix/server/api/types/Dataset.py](src/phoenix/server/api/types/Dataset.py)
- [src/phoenix/server/api/types/EvaluationSummary.py](src/phoenix/server/api/types/EvaluationSummary.py)
- [src/phoenix/server/api/types/Evaluator.py](src/phoenix/server/api/types/Evaluator.py)
- [src/phoenix/server/api/types/Experiment.py](src/phoenix/server/api/types/Experiment.py)
- [src/phoenix/server/api/types/LabelFraction.py](src/phoenix/server/api/types/LabelFraction.py)
- [src/phoenix/server/api/types/MimeType.py](src/phoenix/server/api/types/MimeType.py)
- [src/phoenix/server/api/types/Project.py](src/phoenix/server/api/types/Project.py)
- [src/phoenix/server/api/types/ProjectSession.py](src/phoenix/server/api/types/ProjectSession.py)
- [src/phoenix/server/api/types/Span.py](src/phoenix/server/api/types/Span.py)
- [src/phoenix/server/api/types/Trace.py](src/phoenix/server/api/types/Trace.py)
- [src/phoenix/server/session_filters.py](src/phoenix/server/session_filters.py)
- [src/phoenix/settings.py](src/phoenix/settings.py)
- [src/phoenix/trace/schemas.py](src/phoenix/trace/schemas.py)
- [src/phoenix/trace/span_json_decoder.py](src/phoenix/trace/span_json_decoder.py)
- [src/phoenix/trace/span_json_encoder.py](src/phoenix/trace/span_json_encoder.py)
- [tests/unit/_helpers.py](tests/unit/_helpers.py)
- [tests/unit/db/insertion/test_helpers.py](tests/unit/db/insertion/test_helpers.py)
- [tests/unit/db/test_models.py](tests/unit/db/test_models.py)
- [tests/unit/server/api/dataloaders/conftest.py](tests/unit/server/api/dataloaders/conftest.py)
- [tests/unit/server/api/dataloaders/test_annotation_summaries.py](tests/unit/server/api/dataloaders/test_annotation_summaries.py)
- [tests/unit/server/api/dataloaders/test_latency_ms_quantiles.py](tests/unit/server/api/dataloaders/test_latency_ms_quantiles.py)
- [tests/unit/server/api/dataloaders/test_record_counts.py](tests/unit/server/api/dataloaders/test_record_counts.py)
- [tests/unit/server/api/dataloaders/test_token_counts.py](tests/unit/server/api/dataloaders/test_token_counts.py)
- [tests/unit/server/api/mutations/test_evaluator_mutations.py](tests/unit/server/api/mutations/test_evaluator_mutations.py)
- [tests/unit/server/api/test_queries.py](tests/unit/server/api/test_queries.py)
- [tests/unit/server/api/types/test_AnnotationSummary.py](tests/unit/server/api/types/test_AnnotationSummary.py)
- [tests/unit/server/api/types/test_Dataset.py](tests/unit/server/api/types/test_Dataset.py)
- [tests/unit/server/api/types/test_Evaluator.py](tests/unit/server/api/types/test_Evaluator.py)
- [tests/unit/server/api/types/test_Experiment.py](tests/unit/server/api/types/test_Experiment.py)
- [tests/unit/server/api/types/test_Project.py](tests/unit/server/api/types/test_Project.py)
- [tests/unit/server/api/types/test_ProjectSession.py](tests/unit/server/api/types/test_ProjectSession.py)
- [tests/unit/server/api/types/test_Trace.py](tests/unit/server/api/types/test_Trace.py)

</details>



## Purpose and Scope

The GraphQL API serves as the primary programmatic interface for querying, mutating, and subscribing to Phoenix's core observability artifacts—including traces, spans, datasets, experiments, prompts, and evaluators. Built using **Strawberry GraphQL**, the API leverages Python type hints to generate a strictly typed schema, integrates with FastAPI via context injection (`Context`), and implements the DataLoader pattern to resolve N+1 query performance bottlenecks.

Related documentation:
- REST API endpoints: [2.3 REST API & OpenAPI](2.3)
- OTLP and gRPC ingestion: [2.4 OTLP Ingestion & gRPC Server](2.4)
- Frontend GraphQL integration: [4.1 Application Structure & Build System](4.1)

Sources: [src/phoenix/server/api/schema.py:37-66]()

---

## Schema Construction

The GraphQL schema is initialized via `build_graphql_schema()` [src/phoenix/server/api/schema.py:67-95](), which ties together the root `Query`, `Mutation`, and `Subscription` classes, custom execution contexts, custom scalar maps (such as `Identifier`, `CronExpression`, `SecretStr`, and `RedactedString`), and error-masking extensions [src/phoenix/server/api/schema.py:67-95]().

```mermaid
graph TB
    subgraph "Schema Entity Space"
        BuildSchema["build_graphql_schema()"]
        QueryRoot["Query"]
        MutationRoot["Mutation"]
        SubRoot["Subscription"]
        MaskExt["get_mask_errors_extension()"]
        SchemaObj["PhoenixSchema"]
    end

    BuildSchema --> QueryRoot
    BuildSchema --> MutationRoot
    BuildSchema --> SubRoot
    BuildSchema --> MaskExt
    BuildSchema --> SchemaObj

    Sources: [src/phoenix/server/api/schema.py:67-95]
```
Sources: [src/phoenix/server/api/schema.py:37-95]()

- **Custom Scalars**: Mapped via `StrawberryConfig` in `build_graphql_schema()` to connect Python types to GraphQL custom scalars [src/phoenix/server/api/schema.py:80-87]().
- **Error Processing**: `PhoenixSchema.process_errors()` customizes error logging, distinguishing expected user errors from internal exceptions [src/phoenix/server/api/schema.py:39-65]().
- **Interface Introspection**: The helper function `_implementing_types()` dynamically resolves all subclasses of Strawberry interfaces (such as `Evaluator`) for complete schema registration [src/phoenix/server/api/schema.py:98-119]().

Sources: [src/phoenix/server/api/schema.py:37-120]()

---

## Core Type System & Context Injection

Phoenix adopts Strawberry’s Relay-compliant `Node` interface, ensuring every domain object has a globally unique ID (`NodeID[int]`). Resolvers receive a request-scoped `Context` object populated via FastAPI dependency injection [src/phoenix/server/api/context.py:40-164]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        ContextClass["Context (src/phoenix/server/api/context.py)"]
        DataLoaders["DataLoaders (src/phoenix/server/api/dataloaders/__init__.py)"]
        DatasetType["Dataset (src/phoenix/server/api/types/Dataset.py)"]
        SpanType["Span (src/phoenix/server/api/types/Span.py)"]
    end

    ContextClass --> DataLoaders
    DatasetType -->|info.context.data_loaders| DataLoaders
    SpanType -->|info.context.data_loaders| DataLoaders

    Sources: [src/phoenix/server/api/context.py:40-49], [src/phoenix/server/api/types/Dataset.py:63-65], [src/phoenix/server/api/types/Span.py:143-146]
```
Sources: [src/phoenix/server/api/context.py:40-164](), [src/phoenix/server/api/types/Dataset.py:63-65](), [src/phoenix/server/api/types/Span.py:143-146]()

### Primary Domain Types

| GraphQL Type | Description | Key Code Source |
|---|---|---|
| `Dataset` | Collection of evaluated examples and versions | [src/phoenix/server/api/types/Dataset.py:47-48]() |
| `Span` | OpenTelemetry span record with attributes and metrics | [src/phoenix/server/api/types/Span.py:128-129]() |
| `Evaluator` | Polymorphic interface for scoring components | [src/phoenix/server/api/types/Evaluator.py:71-73]() |
| `DatasetVersion` | Immutable snapshot of dataset examples | [src/phoenix/server/api/types/Dataset.py:150-178]() |

Sources: [src/phoenix/server/api/types/Dataset.py:47-178](), [src/phoenix/server/api/types/Span.py:128-219]()

---

## Query Operations & Relay Pagination

Queries are exposed via the `Query` root type (`src/phoenix/server/api/queries.py`) [src/phoenix/server/api/queries.py:156](). Connections follow the Relay cursor-based pagination specification using `connection_from_list` and `ConnectionArgs` [src/phoenix/server/api/types/Dataset.py:158-178]().

For instance, `Dataset.versions` accepts sorting arguments (`DatasetVersionSort`) and slicing arguments (`first`, `last`, `after`, `before`) to return a paginated `Connection[DatasetVersion]` [src/phoenix/server/api/types/Dataset.py:150-178]().

Sources: [src/phoenix/server/api/queries.py:156](), [src/phoenix/server/api/types/Dataset.py:150-178]()

---

## DataLoader Architecture & N+1 Optimization

Phoenix utilizes `strawberry.dataloader.DataLoader` registries to batch database lookups and prevent N+1 query issues during recursive object traversal [src/phoenix/server/api/context.py:145](), [src/phoenix/server/api/dataloaders/__init__.py:1-117]().

```mermaid
graph LR
    subgraph "Execution Flow"
        Resolver["Resolver Field<br/>(e.g., Dataset.name, Span.name)"]
        Context["Context<br/>(src/phoenix/server/api/context.py)"]
        Loader["DataLoaders<br/>(src/phoenix/server/api/dataloaders/__init__.py)"]
        DbSession["AsyncSession<br/>(SQLAlchemy)"]
    end

    Resolver -->|load| Loader
    Loader -->|Batch Stream| DbSession
    DbSession -->|Results| Loader
    Loader -->|Promise Resolve| Resolver

    Sources: [src/phoenix/server/api/context.py:145], [src/phoenix/server/api/dataloaders/__init__.py:1-117]
```
Sources: [src/phoenix/server/api/context.py:145](), [src/phoenix/server/api/dataloaders/__init__.py:1-117]()

- **Batching & Caching**: Data loaders batch field requests across items (e.g., loading multiple dataset fields or span attributes in a single database round-trip) [src/phoenix/server/api/types/Dataset.py:63-65](), [src/phoenix/server/api/types/Span.py:143-146]().
- **Registry Initialization**: All data loaders are instantiated per-request inside `build_context()` via `build_data_loaders()` [src/phoenix/server/api/context.py:145]().

Sources: [src/phoenix/server/api/context.py:119-164](), [src/phoenix/server/api/dataloaders/__init__.py:1-117]()

---

## Mutation Operations

State-modifying operations are organized into mutation classes attached to the root `Mutation` schema [src/phoenix/server/api/schema.py:15](), handling resources such as evaluators (`src/phoenix/server/api/mutations/evaluator_mutations.py`), datasets, and projects.

- **Permission Classes**: Mutations enforce security policies using guard classes such as `IsNotReadOnly`, `IsNotViewer`, and `IsLocked` [src/phoenix/server/api/mutations/evaluator_mutations.py:31]().
- **Conflict Handling**: Unique constraint violations (such as duplicate names or identifiers) catch SQLAlchemy and Sqlean `IntegrityError` exceptions and raise structured `Conflict` or `BadRequest` errors [src/phoenix/server/api/mutations/evaluator_mutations.py:9-12]().

Sources: [src/phoenix/server/api/schema.py:15](), [src/phoenix/server/api/mutations/evaluator_mutations.py:31-38]()

---

## Subscription Operations & Context Injection

- **Subscriptions**: Real-time operations such as chat completions rely on async generator resolvers returning payloads like `ChatCompletionSubscriptionPayload` [src/phoenix/server/api/schema.py:18-20]().
- **Context**: Every resolver receives a `Context` instance containing the database session factory (`db`), data loader registry (`data_loaders`), and authenticated user session attributes [src/phoenix/server/api/context.py:40-118]().

Sources: [src/phoenix/server/api/schema.py:18-20](), [src/phoenix/server/api/context.py:40-118]()

---

# Page: REST API & OpenAPI

# REST API & OpenAPI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mintignore](.mintignore)
- [docs/openapi.json](docs/openapi.json)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/annotations.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/annotations.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/annotations/delete-session-annotations-by-filter.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/annotations/delete-session-annotations-by-filter.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/annotations/delete-span-annotations-by-filter.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/annotations/delete-span-annotations-by-filter.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/annotations/delete-trace-annotations-by-filter.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/annotations/delete-trace-annotations-by-filter.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/annotations/get-session-annotations-for-a-list-of-session_ids.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/annotations/get-session-annotations-for-a-list-of-session_ids.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/annotations/get-trace-annotations-for-a-list-of-trace_ids.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/annotations/get-trace-annotations-for-a-list-of-trace_ids.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/experiments.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/experiments.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/experiments/delete-experiment-by-id.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/experiments/delete-experiment-by-id.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/experiments/get-incomplete-evaluations-for-an-experiment.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/experiments/get-incomplete-evaluations-for-an-experiment.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/experiments/get-incomplete-runs-for-an-experiment.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/experiments/get-incomplete-runs-for-an-experiment.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/secrets.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/secrets.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/secrets/upsert-or-delete-secrets.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/secrets/upsert-or-delete-secrets.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/sessions.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/sessions.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/sessions/create-session-annotations.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/sessions/create-session-annotations.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/overview.mdx](docs/phoenix/sdk-api-reference/rest-api/overview.mdx)
- [docs/phoenix/sdk-api-reference/typescript/overview.mdx](docs/phoenix/sdk-api-reference/typescript/overview.mdx)
- [docs/phoenix/tracing/how-to-tracing/setup-tracing/setup-projects.mdx](docs/phoenix/tracing/how-to-tracing/setup-tracing/setup-projects.mdx)
- [docs/snippets/connect-to-phoenix-env.mdx](docs/snippets/connect-to-phoenix-env.mdx)
- [js/app/src/api/__generated__/v1.ts](js/app/src/api/__generated__/v1.ts)
- [js/packages/phoenix-client/src/__generated__/api/v1.ts](js/packages/phoenix-client/src/__generated__/api/v1.ts)
- [js/packages/phoenix-testing/src/__generated__/api/v1.ts](js/packages/phoenix-testing/src/__generated__/api/v1.ts)
- [packages/phoenix-client/src/phoenix/client/__generated__/v1/__init__.py](packages/phoenix-client/src/phoenix/client/__generated__/v1/__init__.py)
- [packages/phoenix-client/src/phoenix/client/helpers/sdk/anthropic/messages.py](packages/phoenix-client/src/phoenix/client/helpers/sdk/anthropic/messages.py)
- [packages/phoenix-client/src/phoenix/client/helpers/sdk/google_genai/generate_content.py](packages/phoenix-client/src/phoenix/client/helpers/sdk/google_genai/generate_content.py)
- [packages/phoenix-client/src/phoenix/client/helpers/sdk/openai/chat.py](packages/phoenix-client/src/phoenix/client/helpers/sdk/openai/chat.py)
- [packages/phoenix-client/src/phoenix/client/types/prompts.py](packages/phoenix-client/src/phoenix/client/types/prompts.py)
- [schemas/openapi.json](schemas/openapi.json)
- [src/phoenix/server/api/dataloaders/session_io.py](src/phoenix/server/api/dataloaders/session_io.py)
- [src/phoenix/server/api/dataloaders/session_num_traces.py](src/phoenix/server/api/dataloaders/session_num_traces.py)
- [src/phoenix/server/api/dataloaders/session_token_usages.py](src/phoenix/server/api/dataloaders/session_token_usages.py)
- [src/phoenix/server/api/dataloaders/trace_by_trace_ids.py](src/phoenix/server/api/dataloaders/trace_by_trace_ids.py)
- [src/phoenix/server/api/dataloaders/trace_root_spans.py](src/phoenix/server/api/dataloaders/trace_root_spans.py)
- [src/phoenix/server/api/routers/v1/__init__.py](src/phoenix/server/api/routers/v1/__init__.py)
- [src/phoenix/server/api/routers/v1/annotations.py](src/phoenix/server/api/routers/v1/annotations.py)
- [src/phoenix/server/api/routers/v1/experiment_evaluations.py](src/phoenix/server/api/routers/v1/experiment_evaluations.py)
- [src/phoenix/server/api/routers/v1/experiment_runs.py](src/phoenix/server/api/routers/v1/experiment_runs.py)
- [src/phoenix/server/api/routers/v1/experiments.py](src/phoenix/server/api/routers/v1/experiments.py)
- [src/phoenix/server/api/routers/v1/projects.py](src/phoenix/server/api/routers/v1/projects.py)
- [src/phoenix/server/api/routers/v1/prompts.py](src/phoenix/server/api/routers/v1/prompts.py)
- [src/phoenix/server/api/routers/v1/sessions.py](src/phoenix/server/api/routers/v1/sessions.py)
- [src/phoenix/server/api/routers/v1/spans.py](src/phoenix/server/api/routers/v1/spans.py)
- [src/phoenix/server/api/routers/v1/traces.py](src/phoenix/server/api/routers/v1/traces.py)
- [src/phoenix/server/api/routers/v1/utils.py](src/phoenix/server/api/routers/v1/utils.py)
- [tests/integration/_helpers.py](tests/integration/_helpers.py)
- [tests/integration/auth/conftest.py](tests/integration/auth/conftest.py)
- [tests/integration/auth/test_auth.py](tests/integration/auth/test_auth.py)
- [tests/integration/client/conftest.py](tests/integration/client/conftest.py)
- [tests/integration/conftest.py](tests/integration/conftest.py)
- [tests/integration/db_migrations/conftest.py](tests/integration/db_migrations/conftest.py)
- [tests/integration/server/test_launch_app.py](tests/integration/server/test_launch_app.py)
- [tests/unit/server/api/routers/v1/test_annotations.py](tests/unit/server/api/routers/v1/test_annotations.py)
- [tests/unit/server/api/routers/v1/test_experiments.py](tests/unit/server/api/routers/v1/test_experiments.py)
- [tests/unit/server/api/routers/v1/test_list_project_traces.py](tests/unit/server/api/routers/v1/test_list_project_traces.py)
- [tests/unit/server/api/routers/v1/test_projects.py](tests/unit/server/api/routers/v1/test_projects.py)
- [tests/unit/server/api/routers/v1/test_prompts.py](tests/unit/server/api/routers/v1/test_prompts.py)
- [tests/unit/server/api/routers/v1/test_sessions.py](tests/unit/server/api/routers/v1/test_sessions.py)
- [tests/unit/server/api/routers/v1/test_spans.py](tests/unit/server/api/routers/v1/test_spans.py)
- [tests/unit/server/api/routers/v1/test_traces.py](tests/unit/server/api/routers/v1/test_traces.py)

</details>



The purpose of this document is to comprehensively document the Phoenix REST API endpoints, the OpenAPI specification, and how client libraries are automatically generated from the spec. It covers the v1 FastAPI routers handling spans, traces, datasets, prompts, experiments, annotations, and projects.

## Architecture Overview

Phoenix utilizes [FastAPI](https://fastapi.tiangolo.com/) to implement its RESTful interface. The API is structured under the `/v1` prefix and is organized into functional sub-routers aggregated by the router factory `create_v1_router` [src/phoenix/server/api/routers/v1/__init__.py:35-91]().

### Request Flow and Data Transformation

1. **Routing**: Incoming requests are handled by individual routers defined in `src/phoenix/server/api/routers/v1/` and included in the main v1 router [src/phoenix/server/api/routers/v1/__init__.py:10-29]().
2. **Validation**: Pydantic models (subclasses of `V1RoutesBaseModel`) validate request payloads, path parameters, and query parameters [src/phoenix/server/api/routers/v1/models.py:39]().
3. **Authorization**: FastAPI dependencies enforce authentication (Bearer tokens via `APIKeyHeader` and `is_authenticated`) and role-based permissions, restricting viewers from write operations via `restrict_access_by_viewers` [src/phoenix/server/api/routers/v1/__init__.py:35-64]().
4. **Database Interaction**: Routers query or mutate the underlying SQL database using SQLAlchemy sessions obtained from `request.app.state.db` [src/phoenix/server/api/routers/v1/datasets.py:120-132](), [src/phoenix/server/api/routers/v1/traces.py:148-161]().
5. **Response Formatting**: Data is serialized using Pydantic models into JSON or streamed as CSV/Arrow for large payloads using `StreamingResponse` [src/phoenix/server/api/routers/v1/datasets.py:1-21](), [src/phoenix/server/api/routers/v1/spans.py:1-15]().

Title: "REST_API_Code_Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        R_SPANS["/v1/spans"]
        R_TRACES["/v1/projects/{project_identifier}/traces"]
        R_DATASETS["/v1/datasets"]
        R_PROMPTS["/v1/prompts"]
        R_ANNOTATIONS["/v1/annotation_configs"]
    end

    subgraph "CodeEntitySpace"
        RT_SPANS["src/phoenix/server/api/routers/v1/spans.py"]
        RT_TRACES["src/phoenix/server/api/routers/v1/traces.py"]
        RT_DATASETS["src/phoenix/server/api/routers/v1/datasets.py"]
        RT_PROMPTS["src/phoenix/server/api/routers/v1/prompts.py"]
        RT_ANNOTATIONS["src/phoenix/server/api/routers/v1/annotation_configs.py"]
        
        M_SPAN["phoenix.db.models.Span"]
        M_TRACE["phoenix.db.models.Trace"]
        M_DATASET["phoenix.db.models.Dataset"]
        M_PROMPT["phoenix.db.models.Prompt"]
        M_CONFIG["phoenix.db.models.AnnotationConfig"]
    end

    R_SPANS --> RT_SPANS
    R_TRACES --> RT_TRACES
    R_DATASETS --> RT_DATASETS
    R_PROMPTS --> RT_PROMPTS
    R_ANNOTATIONS --> RT_ANNOTATIONS

    RT_SPANS --> M_SPAN
    RT_TRACES --> M_TRACE
    RT_DATASETS --> M_DATASET
    RT_PROMPTS --> M_PROMPT
    RT_ANNOTATIONS --> M_CONFIG
```
Sources: [src/phoenix/server/api/routers/v1/__init__.py:10-29](), [src/phoenix/server/api/routers/v1/spans.py:147-147](), [src/phoenix/server/api/routers/v1/traces.py:62-62](), [src/phoenix/server/api/routers/v1/datasets.py:88-88](), [src/phoenix/server/api/routers/v1/prompts.py:150-150]()

---

## OpenAPI Specification

Phoenix maintains an OpenAPI 3.1.0 specification located at `schemas/openapi.json` [schemas/openapi.json:1-6](). This JSON file serves as the single source of truth for the API schema and contracts.

* **Operation IDs**: Every endpoint defines unique operation identifiers such as `listAnnotationConfigs`, `listDatasets`, and `listProjectTraces` [schemas/openapi.json:16-16](), [src/phoenix/server/api/routers/v1/datasets.py:105-107](), [src/phoenix/server/api/routers/v1/traces.py:142-144]().
* **Security Definitions**: Bearer token authentication schema is registered globally on the v1 router [src/phoenix/server/api/routers/v1/__init__.py:41-51]().
* **Component Schemas**: Pydantic models automatically generate schema components in the JSON file for objects like `SpanQuery`, `Dataset`, and pagination structures [src/phoenix/server/api/routers/v1/spans.py:150-157](), [src/phoenix/server/api/routers/v1/datasets.py:91-102]().

Sources: [schemas/openapi.json:1-7](), [src/phoenix/server/api/routers/v1/__init__.py:35-61]()

---

## Client Generation Pipeline

Phoenix utilizes code generation to keep client libraries synchronized with backend changes.

### TypeScript Client Generation
The frontend and Node.js packages use `openapi-typescript` to build static TypeScript definitions from `schemas/openapi.json`.
* **Target Files**: `js/packages/phoenix-client/src/__generated__/api/v1.ts` and `js/app/src/api/__generated__/v1.ts` [js/packages/phoenix-client/src/__generated__/api/v1.ts:1-4](), [js/app/src/api/__generated__/v1.ts:1-4]().
* **Mechanism**: Generates an `interface paths` mapping URL paths to request methods, query params, request bodies, and response types [js/packages/phoenix-client/src/__generated__/api/v1.ts:6-110]().

### Python Client Generation
The Python client (`arize-phoenix-client`) includes generated `TypedDict` definitions to provide static type checking when interfacing with the REST API.
* **Target File**: `packages/phoenix-client/src/phoenix/client/__generated__/v1/__init__.py` [packages/phoenix-client/src/phoenix/client/__generated__/v1/__init__.py:1-11]().
* **Key Definitions**: Defines request and response dictionaries such as `Dataset`, `Experiment`, `ApiKeyData`, and `CreateExperimentRequestBody` [packages/phoenix-client/src/phoenix/client/__generated__/v1/__init__.py:43-146](), [packages/phoenix-client/src/phoenix/client/__generated__/v1/__init__.py:207-215]().

Sources: [js/packages/phoenix-client/src/__generated__/api/v1.ts:1-10](), [packages/phoenix-client/src/phoenix/client/__generated__/v1/__init__.py:1-25]()

---

## Key API Subsystems & V1 Routers

The v1 router aggregates routers for distinct functional subsystems via `create_v1_router` [src/phoenix/server/api/routers/v1/__init__.py:35-91]():

### Spans & Traces
Managed via `src/phoenix/server/api/routers/v1/spans.py` and `src/phoenix/server/api/routers/v1/traces.py`.
* **Attribute Filtering**: The `_parse_attribute` function parses dot-path queries (e.g., `llm.model_name:gpt-4`) into SQLAlchemy expressions supporting string, integer, float, and boolean values [src/phoenix/server/api/routers/v1/spans.py:72-130]().
* **Trace Listing**: Supports filtering project traces by start/end times, sort orders, inclusion of spans, and session identifiers via `list_project_traces` [src/phoenix/server/api/routers/v1/traces.py:142-183]().

### Datasets & Experiments
Managed via `src/phoenix/server/api/routers/v1/datasets.py`, `src/phoenix/server/api/routers/v1/experiments.py`, and related sub-routers.
* **Dataset Pagination**: Uses cursor-based pagination encoded via base64 `GlobalID` strings [src/phoenix/server/api/routers/v1/datasets.py:113-151]().
* **Experiment Creation**: Exposes endpoints such as `create_experiment` to run evaluations over dataset versions with custom repetitions and splits [src/phoenix/server/api/routers/v1/experiments.py:114-128]().

### Prompts, Projects, and Annotations
* **Prompts**: Managed via `prompts.py`, supporting chat and string template types, invocation parameters, and versioning [src/phoenix/server/api/routers/v1/prompts.py:1-118]().
* **Projects**: Managed via `projects.py`, providing project identification, creation, and metadata management [src/phoenix/server/api/routers/v1/projects.py:1-1](), [src/phoenix/server/api/routers/v1/__init__.py:23-23]().
* **Annotations**: Managed via `annotations.py` and `annotation_configs.py`, supporting span, trace, and session annotations with custom annotator kinds [src/phoenix/server/api/routers/v1/__init__.py:10-11]().

Sources: [src/phoenix/server/api/routers/v1/spans.py:72-147](), [src/phoenix/server/api/routers/v1/traces.py:142-183](), [src/phoenix/server/api/routers/v1/datasets.py:105-185](), [src/phoenix/server/api/routers/v1/experiments.py:114-128](), [src/phoenix/server/api/routers/v1/prompts.py:1-118](), [src/phoenix/server/api/routers/v1/__init__.py:10-28]()

---

## Implementation Data Flow

Title: "REST_API_Data_Flow"
```mermaid
sequenceDiagram
    participant Client as "ClientSDK"
    participant Router as "traces.list_project_traces"
    participant Auth as "bearer_auth.is_authenticated"
    participant DB as "SQLAlchemy AsyncSession"

    Client->>Router: "GET /v1/projects/{project_identifier}/traces"
    Router->>Auth: "is_authenticated(token)"
    Auth-->>Router: "PhoenixUser"
    Router->>DB: "select(models.Trace).filter(...)"
    DB-->>Router: "List[models.Trace]"
    Router-->>Client: "GetTracesResponseBody"
```
Sources: [src/phoenix/server/api/routers/v1/traces.py:142-161](), [src/phoenix/server/api/routers/v1/__init__.py:35-52](), [src/phoenix/server/bearer_auth.py:1-40]()

---

# Page: OTLP Ingestion & gRPC Server

# OTLP Ingestion & gRPC Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/phoenix/db/bulk_inserter.py](src/phoenix/db/bulk_inserter.py)
- [src/phoenix/db/insertion/span.py](src/phoenix/db/insertion/span.py)
- [src/phoenix/db/migrations/data_migration_scripts/populate_project_sessions.py](src/phoenix/db/migrations/data_migration_scripts/populate_project_sessions.py)
- [src/phoenix/db/migrations/versions/4ded9e43755f_create_project_sessions_table.py](src/phoenix/db/migrations/versions/4ded9e43755f_create_project_sessions_table.py)
- [src/phoenix/server/grpc_server.py](src/phoenix/server/grpc_server.py)
- [src/phoenix/server/prometheus.py](src/phoenix/server/prometheus.py)
- [src/phoenix/trace/otel.py](src/phoenix/trace/otel.py)
- [tests/integration/db_migrations/__init__.py](tests/integration/db_migrations/__init__.py)
- [tests/integration/db_migrations/test_data_migration_4ded9e43755f_create_project_sessions_table.py](tests/integration/db_migrations/test_data_migration_4ded9e43755f_create_project_sessions_table.py)
- [tests/integration/db_migrations/test_db_schema_6a88424799fe_update_users_with_auth_method.py](tests/integration/db_migrations/test_db_schema_6a88424799fe_update_users_with_auth_method.py)
- [tests/integration/db_migrations/test_db_schema_a20694b15f82_cost.py](tests/integration/db_migrations/test_db_schema_a20694b15f82_cost.py)
- [tests/integration/db_migrations/test_db_schema_for_annotations.py](tests/integration/db_migrations/test_db_schema_for_annotations.py)
- [tests/integration/db_migrations/test_up_and_down_migrations.py](tests/integration/db_migrations/test_up_and_down_migrations.py)
- [tests/integration/project_sessions/conftest.py](tests/integration/project_sessions/conftest.py)
- [tests/integration/project_sessions/test_project_sessions.py](tests/integration/project_sessions/test_project_sessions.py)
- [tests/unit/db/insertion/test_span.py](tests/unit/db/insertion/test_span.py)
- [tests/unit/db/test_bulk_inserter.py](tests/unit/db/test_bulk_inserter.py)
- [tests/unit/server/test_prometheus.py](tests/unit/server/test_prometheus.py)
- [tests/unit/trace/test_otel.py](tests/unit/trace/test_otel.py)

</details>



## Purpose and Scope

This document describes the mechanisms by which Phoenix ingests OpenTelemetry traces using the OpenTelemetry Protocol (OTLP) over both HTTP and gRPC. Phoenix acts as an OTLP-compatible collector, accepting binary protobuf-encoded trace data, decoding it into its internal span representation, and efficiently persisting it to the database via batch processing. This page covers implementation details, data flow, key classes like `GrpcServer`, `BulkInserter`, span insertion pipeline (`insert_span`), trace decoding (`decode_otlp_span`), capacity management, and Prometheus metrics.

Sources: [src/phoenix/server/grpc_server.py:1-76](), [src/phoenix/db/bulk_inserter.py:1-44]()

---

## Architecture Overview

Phoenix runs two primary ingestion pathways:
- **gRPC Server**: A dedicated OTLp trace ingestion server (typically on port 4317) implementing the `TraceService` servicer.
- **HTTP Server**: Handled via FastAPI routes (`/v1/traces`), which also receive OTLP traces encoded in JSON or protobuf.

The gRPC server uses an instance-scoped tracing interceptor and configures TLS and authentication using environment configuration providers.

### System Components Diagram: From Ingestion to Code

```mermaid
graph TB
    subgraph "ServerProcess"
        GrpcServer["GrpcServer (src/phoenix/server/grpc_server.py)"]
        Servicer["TraceServiceServicer (src/phoenix/server/grpc_server.py)"]
        ExportMethod["Export() (src/phoenix/server/grpc_server.py)"]
    end
    
    subgraph "ProcessingPipeline"
        BulkInserter["BulkInserter (src/phoenix/db/bulk_inserter.py)"]
        SpanQueue["_spans deque (src/phoenix/db/bulk_inserter.py)"]
        EnqueueSpan["_enqueue_span() (src/phoenix/db/bulk_inserter.py)"]
    end
    
    subgraph "Authentication"
        ApiKeyInterceptor["ApiKeyInterceptor (src/phoenix/server/bearer_auth.py)"]
    end

    GrpcServer -->|"creates and manages"| Servicer
    Servicer -->|"implements OTLP Export RPC"| ExportMethod
    ExportMethod -->|"decodes spans and calls"| EnqueueSpan
    
    EnqueueSpan --> SpanQueue
    SpanQueue -->|"batch inserts spans"| BulkInserter
    
    GrpcServer -.->|"optionally uses"| ApiKeyInterceptor
```
Sources: [src/phoenix/server/grpc_server.py:55-122](), [src/phoenix/db/bulk_inserter.py:115-165]()

---

## OTLP Protocol Support & Decoding

Phoenix implements the OTLP trace export interface defined in the OpenTelemetry protobuf specifications.

### Data Flow Diagram: OTLP Trace Export Request to Phoenix Span Insertion

```mermaid
graph LR
    subgraph "ClientSide"
        OTLPExporter["OTLPSpanExporter (OpenTelemetry SDK)"]
    end
    
    subgraph "NetworkAndWire"
        ProtoReq["ExportTraceServiceRequest (protobuf)"]
    end
    
    subgraph "PhoenixServerDecoding"
        DecodeOtlp["decode_otlp_span() (src/phoenix/trace/otel.py)"]
        ProjectNameUtil["get_project_name() (src/phoenix/utilities/project.py)"]
    end
    
    subgraph "InternalDataRepresentation"
        PhoenixSpan["Span (src/phoenix/trace/schemas.py)"]
        ProjectName["ProjectName (str)"]
    end
    
    OTLPExporter -->|gRPC sends| ProtoReq
    ProtoReq --> DecodeOtlp
    ProtoReq --> ProjectNameUtil
    DecodeOtlp --> PhoenixSpan
    ProjectNameUtil --> ProjectName
```
Sources: [src/phoenix/server/grpc_server.py:33-52](), [src/phoenix/trace/otel.py:97-134]()

### OTLP Export Method Processing
The `Servicer.Export` method parses incoming `ExportTraceServiceRequest` payloads:
1. **Resource Iteration**: Loops through `resource_spans` to inspect `resource.attributes` [src/phoenix/server/grpc_server.py:46-47]().
2. **Project Resolution**: Invokes `get_project_name()` to establish target tenancy [src/phoenix/server/grpc_server.py:47]().
3. **Span Decoding**: Iterates through `scope_spans` and calls `decode_otlp_span()` within a worker thread pool to prevent blocking the asynchronous event loop [src/phoenix/server/grpc_server.py:48-50]().
4. **Queue Dispatch**: Passes decoded `Span` objects to the ingestion queue callback [src/phoenix/server/grpc_server.py:51]().

Sources: [src/phoenix/server/grpc_server.py:33-52](), [src/phoenix/trace/otel.py:97-134]()

---

## Request Processing Pipeline

Phoenix uses a decoupled ingestion pipeline to absorb high-throughput trace bursts without dropping connections or stalling the gRPC/HTTP threads.

### Bulk Inserter Mechanism
The `BulkInserter` class in `src/phoenix/db/bulk_inserter.py` [src/phoenix/db/bulk_inserter.py:115-165]() orchestrates background persistence:
- **Queueing**: Spans are buffered via `_enqueue_span()`.
- **Batching**: Transactions group up to `max_ops_per_transaction` elements to minimize database round-trips [src/phoenix/db/bulk_inserter.py:124]().
- **Retry Logic**: Identifies retryable errors via `_is_retryable_span_error()` (targeting PostgreSQL codes like `40P01` deadlocks and `40001` serialization failures) and replays batches with exponential backoff and jitter [src/phoenix/db/bulk_inserter.py:47-50]().

### Database Insertion Pipeline
The `insert_span()` function in `src/phoenix/db/insertion/span.py` [src/phoenix/db/insertion/span.py:181-192]() performs core SQL insertion:
- **String Sanitization**: Replaces null characters (`\x00`) with replacement tokens (`\ufffd`) when operating on PostgreSQL to prevent backend rejections [src/phoenix/db/insertion/span.py:189-190]().
- **Trace and Project Management**: Dynamically resolves or creates associated `models.Trace` and `models.Project` records [src/phoenix/db/insertion/span.py:136-156]().
- **Session Association**: Parses OpenInference `session.id` attributes to bind spans to `models.ProjectSession` [src/phoenix/db/insertion/span.py:187-188]().

Sources: [src/phoenix/db/bulk_inserter.py:115-165](), [src/phoenix/db/insertion/span.py:128-192]()

### OTLP Ingestion Pipeline: Natural Language to Code Entities

```mermaid
graph TB
    subgraph "OTLPTraceExport"
        OTLPRequest["ExportTraceServiceRequest (protobuf)"]
        OTLPSpan["otlp.Span (protobuf)"]
    end
    
    subgraph "PhoenixServerGrpcLayer"
        Servicer["TraceServiceServicer.Export() (src/phoenix/server/grpc_server.py)"]
        Decode["decode_otlp_span() (src/phoenix/trace/otel.py)"]
    end
    
    subgraph "PhoenixServerIngestionPipeline"
        BulkInserter["BulkInserter (src/phoenix/db/bulk_inserter.py)"]
        EnqueueSpan["_enqueue_span()"]
        SpanQueue["_spans deque"]
    end
    
    subgraph "StorageLayer"
        Database["PostgreSQL / SQLite"]
        InsertSpan["insert_span() (src/phoenix/db/insertion/span.py)"]
    end

    OTLPRequest -->|contains| OTLPSpan
    OTLPSpan --> Servicer
    Servicer --> Decode
    Decode --> BulkInserter
    BulkInserter --> EnqueueSpan
    EnqueueSpan --> SpanQueue
    SpanQueue --> InsertSpan
    InsertSpan --> Database
```
Sources: [src/phoenix/server/grpc_server.py:33-52](), [src/phoenix/db/bulk_inserter.py:115-165](), [src/phoenix/db/insertion/span.py:128-192]()

---

## Capacity Management & Monitoring

Phoenix publishes operational metrics via Prometheus to track ingestion throughput, queue health, and transaction failures.

| Metric Name | Type | Description |
| :--- | :--- | :--- |
| `phoenix_span_queue_size` | Gauge | Current number of spans waiting in the processing queue [src/phoenix/server/prometheus.py:115-119]() |
| `phoenix_span_queue_rejections_total` | Counter | Total requests rejected due to a full span queue [src/phoenix/server/prometheus.py:109-113]() |
| `phoenix_bulk_loader_span_insertion_time_seconds` | Histogram | Duration of span database insertion transactions [src/phoenix/server/prometheus.py:45-50]() |
| `phoenix_bulk_loader_span_exceptions_total` | Counter | Total exceptions encountered during span insertion [src/phoenix/server/prometheus.py:52-56]() |
| `phoenix_bulk_loader_last_activity_timestamp_seconds` | Gauge | Unix timestamp when the bulk loader loop last executed [src/phoenix/server/prometheus.py:140-144]() |

Sources: [src/phoenix/server/prometheus.py:45-144]()

---

## Summary of Key Entities

| Code Entity | File Path | Role |
| :--- | :--- | :--- |
| `GrpcServer` | `src/phoenix/server/grpc_server.py` | Orchestrates the gRPC server lifecycle, TLS, and interceptors. |
| `TraceServiceServicer` | `src/phoenix/server/grpc_server.py` | Implements the OTLP `Export` gRPC method. |
| `BulkInserter` | `src/phoenix/db/bulk_inserter.py` | Background worker managing queued batch insertion tasks and retries. |
| `Span` | `src/phoenix/trace/schemas.py` | Internal domain schema representing a single traced unit of work. |
| `insert_span` | `src/phoenix/db/insertion/span.py` | Core SQL logic for database insertion and relational rollups. |
| `decode_otlp_span` | `src/phoenix/trace/otel.py` | Translator converting OTLP protobuf spans into Phoenix domain spans. |

Sources: [src/phoenix/server/grpc_server.py:33-52](), [src/phoenix/db/bulk_inserter.py:115-165](), [src/phoenix/db/insertion/span.py:128-192]()

---

# Page: Database Layer & Migrations

# Database Layer & Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MIGRATION.md](MIGRATION.md)
- [scripts/README.md](scripts/README.md)
- [scripts/ddl/compare_schemas.py](scripts/ddl/compare_schemas.py)
- [scripts/ddl/generate_ddl_postgresql.py](scripts/ddl/generate_ddl_postgresql.py)
- [scripts/ddl/generate_ddl_sqlite.py](scripts/ddl/generate_ddl_sqlite.py)
- [src/phoenix/db/alembic.ini](src/phoenix/db/alembic.ini)
- [src/phoenix/db/constants.py](src/phoenix/db/constants.py)
- [src/phoenix/db/ddl/__init__.py](src/phoenix/db/ddl/__init__.py)
- [src/phoenix/db/ddl/postgresql_schema.sql](src/phoenix/db/ddl/postgresql_schema.sql)
- [src/phoenix/db/ddl/sqlite_schema.sql](src/phoenix/db/ddl/sqlite_schema.sql)
- [src/phoenix/db/facilitator.py](src/phoenix/db/facilitator.py)
- [src/phoenix/db/helpers.py](src/phoenix/db/helpers.py)
- [src/phoenix/db/migrate.py](src/phoenix/db/migrate.py)
- [src/phoenix/db/migrations/__init__.py](src/phoenix/db/migrations/__init__.py)
- [src/phoenix/db/migrations/env.py](src/phoenix/db/migrations/env.py)
- [src/phoenix/db/migrations/versions/01a8342c9cdf_add_user_id_on_datasets.py](src/phoenix/db/migrations/versions/01a8342c9cdf_add_user_id_on_datasets.py)
- [src/phoenix/db/migrations/versions/02463bd83119_add_evaluators.py](src/phoenix/db/migrations/versions/02463bd83119_add_evaluators.py)
- [src/phoenix/db/migrations/versions/0df286449799_add_session_annotations_table.py](src/phoenix/db/migrations/versions/0df286449799_add_session_annotations_table.py)
- [src/phoenix/db/migrations/versions/10460e46d750_datasets.py](src/phoenix/db/migrations/versions/10460e46d750_datasets.py)
- [src/phoenix/db/migrations/versions/3be8647b87d8_add_token_columns_to_spans_table.py](src/phoenix/db/migrations/versions/3be8647b87d8_add_token_columns_to_spans_table.py)
- [src/phoenix/db/migrations/versions/45c1d8813138_add_system_state_table.py](src/phoenix/db/migrations/versions/45c1d8813138_add_system_state_table.py)
- [src/phoenix/db/migrations/versions/52e79887a7e3_require_user_id_on_api_keys_and_password_reset_tokens.py](src/phoenix/db/migrations/versions/52e79887a7e3_require_user_id_on_api_keys_and_password_reset_tokens.py)
- [src/phoenix/db/migrations/versions/58228d933c91_dataset_labels.py](src/phoenix/db/migrations/versions/58228d933c91_dataset_labels.py)
- [src/phoenix/db/migrations/versions/699f655af132_experiment_tags.py](src/phoenix/db/migrations/versions/699f655af132_experiment_tags.py)
- [src/phoenix/db/migrations/versions/ab513d89518b_add_user_id_on_dataset_versions.py](src/phoenix/db/migrations/versions/ab513d89518b_add_user_id_on_dataset_versions.py)
- [src/phoenix/db/migrations/versions/cd164e83824f_users_and_tokens.py](src/phoenix/db/migrations/versions/cd164e83824f_users_and_tokens.py)
- [src/phoenix/db/migrations/versions/cf03bd6bae1d_init.py](src/phoenix/db/migrations/versions/cf03bd6bae1d_init.py)
- [src/phoenix/db/migrations/versions/d0690a79ea51_users_on_experiments.py](src/phoenix/db/migrations/versions/d0690a79ea51_users_on_experiments.py)
- [src/phoenix/db/migrations/versions/deb2c81c0bb2_dataset_splits.py](src/phoenix/db/migrations/versions/deb2c81c0bb2_dataset_splits.py)
- [src/phoenix/db/migrations/versions/f1a6b2f0c9d5_add_span_session_id_index.py](src/phoenix/db/migrations/versions/f1a6b2f0c9d5_add_span_session_id_index.py)
- [src/phoenix/db/models.py](src/phoenix/db/models.py)
- [src/phoenix/db/types/trace_retention.py](src/phoenix/db/types/trace_retention.py)
- [src/phoenix/server/api/dataloaders/dataset_example_splits.py](src/phoenix/server/api/dataloaders/dataset_example_splits.py)
- [src/phoenix/server/api/mutations/dataset_split_mutations.py](src/phoenix/server/api/mutations/dataset_split_mutations.py)
- [src/phoenix/server/api/mutations/evaluator_mutations.py](src/phoenix/server/api/mutations/evaluator_mutations.py)
- [src/phoenix/server/api/queries.py](src/phoenix/server/api/queries.py)
- [src/phoenix/server/api/schema.py](src/phoenix/server/api/schema.py)
- [src/phoenix/server/api/types/Dataset.py](src/phoenix/server/api/types/Dataset.py)
- [src/phoenix/server/api/types/Evaluator.py](src/phoenix/server/api/types/Evaluator.py)
- [src/phoenix/server/cost_tracking/cost_model_lookup.py](src/phoenix/server/cost_tracking/cost_model_lookup.py)
- [src/phoenix/server/cost_tracking/regex_specificity.py](src/phoenix/server/cost_tracking/regex_specificity.py)
- [src/phoenix/server/daemons/generative_model_store.py](src/phoenix/server/daemons/generative_model_store.py)
- [src/phoenix/server/retention.py](src/phoenix/server/retention.py)
- [src/phoenix/settings.py](src/phoenix/settings.py)
- [tests/integration/db_migrations/test_data_migration_52e79887a7e3_require_token_user_ids.py](tests/integration/db_migrations/test_data_migration_52e79887a7e3_require_token_user_ids.py)
- [tests/integration/db_migrations/test_model_column_nullability.py](tests/integration/db_migrations/test_model_column_nullability.py)
- [tests/unit/db/test_facilitator.py](tests/unit/db/test_facilitator.py)
- [tests/unit/db/test_helpers.py](tests/unit/db/test_helpers.py)
- [tests/unit/db/test_models.py](tests/unit/db/test_models.py)
- [tests/unit/db/test_template_seeding.py](tests/unit/db/test_template_seeding.py)
- [tests/unit/db/types/test_trace_retention.py](tests/unit/db/types/test_trace_retention.py)
- [tests/unit/server/api/dataloaders/test_user_credential_counts.py](tests/unit/server/api/dataloaders/test_user_credential_counts.py)
- [tests/unit/server/api/mutations/test_evaluator_mutations.py](tests/unit/server/api/mutations/test_evaluator_mutations.py)
- [tests/unit/server/api/test_queries.py](tests/unit/server/api/test_queries.py)
- [tests/unit/server/api/types/test_Dataset.py](tests/unit/server/api/types/test_Dataset.py)
- [tests/unit/server/api/types/test_Evaluator.py](tests/unit/server/api/types/test_Evaluator.py)
- [tests/unit/server/cost_tracking/test_cost_model_lookup.py](tests/unit/server/cost_tracking/test_cost_model_lookup.py)
- [tests/unit/server/cost_tracking/test_regex_specificity.py](tests/unit/server/cost_tracking/test_regex_specificity.py)
- [tests/unit/server/daemons/test_agent_session_sweeper.py](tests/unit/server/daemons/test_agent_session_sweeper.py)
- [tests/unit/server/daemons/test_generative_model_store.py](tests/unit/server/daemons/test_generative_model_store.py)
- [tests/unit/server/test_retention.py](tests/unit/server/test_retention.py)

</details>



This page documents the database layer architecture, SQLAlchemy ORM models, schema management, Alembic migrations, dual-database support for PostgreSQL and SQLite, the `phoenix-sqlean` extension package, data retention policies, and DDL/schema comparison tooling.

For information about data ingestion and bulk insertion, see [OTLP Ingestion & gRPC Server](2.4).

## Overview

Phoenix uses SQLAlchemy 2.0+ with asynchronous support (`asyncio`, `AsyncEngine`, and `AsyncSession`) for all database transactions [src/phoenix/db/models.py:38-48](). The database layer provides:
- **ORM Models**: Declarative models defining entities such as projects, traces, spans, datasets, experiments, and agent sessions [src/phoenix/db/models.py:602-1590]().
- **Dual Dialect Support**: Native PostgreSQL for production high-concurrency workloads and SQLite for local development or notebooks.
- **SQLite Extension Integration**: Use of `phoenix-sqlean` to supply advanced SQLite features like JSONB emulation and robust constraint handling [src/phoenix/db/migrations/versions/cf03bd6bae1d_init.py:23-39]().
- **Schema Management & Migrations**: Automated execution of Alembic migration scripts during application startup [src/phoenix/db/migrate.py:37-70]().
- **Retention & Facilitation**: Automated database lifecycle management, background cleanup, and constraint facilitation [src/phoenix/db/facilitator.py:61-94]().

Sources: [src/phoenix/db/models.py:38-48](), [src/phoenix/db/migrate.py:37-70](), [src/phoenix/db/facilitator.py:61-94]()

---

## Database Architecture & Engine Support

Phoenix structures its database interactions through an asynchronous engine and session layer, abstracting differences between SQLite and PostgreSQL.

Title: "DatabaseArchitectureDataFlow"
```mermaid
graph TB
    subgraph "Application Layer"
        API["GraphQL API<br/>src/phoenix/server/api/queries.py"]
        REST["REST API Routers<br/>src/phoenix/server/api/routers/v1"]
        Insertion["Insertion Pipeline<br/>src/phoenix/db/insertion/span.py"]
    end
    
    subgraph "Database Layer"
        Session["AsyncSession<br/>SQLAlchemy"]
        Models["ORM Models<br/>src/phoenix/db/models.py"]
        Facilitator["Facilitator Initialization<br/>src/phoenix/db/facilitator.py"]
    end
    
    subgraph "Engine & Migration Layer"
        AsyncEngine["AsyncEngine<br/>SQLAlchemy"]
        AlembicEnv["Alembic Environment<br/>src/phoenix/db/migrations/env.py"]
        Migrate["migrate()<br/>src/phoenix/db/migrate.py"]
    end
    
    subgraph "Physical Storage"
        SQLite["SQLite DB File<br/>(sqlean / aiosqlite)"]
        Postgres["PostgreSQL Server<br/>(asyncpg)"]
    end
    
    REST --> Session
    API --> Session
    Insertion --> Session
    Session --> Models
    Facilitator --> Session
    Models --> AsyncEngine
    Migrate --> AlembicEnv
    AlembicEngine --> SQLite
    AlembicEngine --> Postgres
    AsyncEngine --> SQLite
    AsyncEngine --> Postgres
```
Sources: [src/phoenix/db/migrate.py:37-100](), [src/phoenix/db/models.py:38-48](), [src/phoenix/db/facilitator.py:61-94](), [src/phoenix/db/migrations/env.py:60-127]()

### PostgreSQL vs. SQLite & `phoenix-sqlean`
- **PostgreSQL**: Leverages native `JSONB` for optimized JSON indexing and query capabilities, and supports schema search paths via `get_env_database_schema()` [src/phoenix/db/migrations/env.py:106-108]().
- **SQLite**: Utilizes `aiosqlite` alongside `phoenix-sqlean` to supply missing extensions and features. Because SQLite lacks native multi-value `VALUES` clause optimization in certain constructs, Phoenix implements custom compiled helper classes such as `SubValues` and compiler hooks (`render_values_w_union`) to translate bulk operations into `UNION ALL` subqueries [src/phoenix/db/models.py:110-174]().

Sources: [src/phoenix/db/models.py:110-174](), [src/phoenix/db/migrations/env.py:106-108](), [src/phoenix/db/migrations/versions/cf03bd6bae1d_init.py:23-39]()

---

## SQLAlchemy ORM Models & Schema

Phoenix models all core domain entities using SQLAlchemy Declarative Base.

Title: "EntityRelationshipModelDiagram"
```mermaid
erDiagram
    Project ||--o{ Trace : "contains"
    Project ||--o{ Dataset : "owns"
    Trace ||--o{ Span : "composed_of"
    Span ||--o{ SpanAnnotation : "has"
    Dataset ||--o{ DatasetVersion : "versioned"
    Dataset ||--o{ DatasetExample : "contains"
    Dataset ||--o{ Experiment : "basis_for"
    Experiment ||--o{ ExperimentRun : "generates"
    ExperimentRun }o--|| DatasetExample : "evaluates"
    
    Project {
        int id PK
        string name UK
        timestamp created_at
    }
    
    Trace {
        int id PK
        int project_rowid FK
        string trace_id UK
        timestamp start_time
    }
    
    Span {
        int id PK
        int trace_rowid FK
        string span_id UK
        jsonb attributes
        int cumulative_error_count
    }
```
Sources: [src/phoenix/db/migrations/versions/cf03bd6bae1d_init.py:48-220](), [src/phoenix/db/migrations/versions/10460e46d750_datasets.py:48-246]()

### Core Model Classes
- `Project`: Top-level namespace containing traces, spans, and datasets [src/phoenix/db/migrations/versions/cf03bd6bae1d_init.py:49-79]().
- `Trace`: Represents an execution trace linked to a project [src/phoenix/db/migrations/versions/cf03bd6bae1d_init.py:80-93]().
- `Span`: Individual unit of execution within a trace, storing OpenTelemetry attributes, events, token counts, and error aggregations [src/phoenix/db/migrations/versions/cf03bd6bae1d_init.py:95-126]().
- `Dataset`, `DatasetVersion`, `DatasetExample`: Version-controlled evaluation examples [src/phoenix/db/migrations/versions/10460e46d750_datasets.py:49-111]().
- `Experiment`, `ExperimentRun`: Tracks test execution over dataset splits and records evaluation results [src/phoenix/db/migrations/versions/10460e46d750_datasets.py:153-246]().
- `AgentSession`, `AgentSessionMessage`: Stores persistent multi-turn chat sessions for Phoenix Intelligence [MIGRATION.md:77-87]().

Sources: [src/phoenix/db/migrations/versions/cf03bd6bae1d_init.py:48-220](), [src/phoenix/db/migrations/versions/10460e46d750_datasets.py:48-246](), [MIGRATION.md:77-87]()

---

## Alembic Migrations & Lifecycle

Phoenix manages database schema evolution via Alembic version scripts.

Title: "MigrationLifecycleFlow"
```mermaid
flowchart TD
    AppStart["Application Startup<br/>src/phoenix/server/app.py"] --> RunMigrate["migrate(engine)<br/>src/phoenix/db/migrate.py"]
    RunMigrate --> AlembicEnv["run_migrations_online()<br/>src/phoenix/db/migrations/env.py"]
    AlembicEnv --> CheckSchema["Check / Create Schema<br/>SET search_path TO schema"]
    CheckSchema --> UpgradeHead["alembic upgrade head"]
    UpgradeHead --> VersionScripts["Execute Version Scripts<br/>src/phoenix/db/migrations/versions/"]
    VersionScripts --> Commit["Commit Transaction / Done"]
```
Sources: [src/phoenix/db/migrate.py:37-100](), [src/phoenix/db/migrations/env.py:60-127]()

- The `migrate()` function initializes migrations programmatically during server boot [src/phoenix/db/migrate.py:37-70]().
- `env.py` configures online and offline Alembic contexts, setting up transaction-per-migration safety and PostgreSQL schema search paths [src/phoenix/db/migrations/env.py:34-127]().

Sources: [src/phoenix/db/migrate.py:37-70](), [src/phoenix/db/migrations/env.py:34-127]()

---

## Data Retention Policies & Facilitator

Phoenix runs a `Facilitator` during application startup to guarantee that database enum tables, system/admin roles, initial passwords, default project retention policies, and sandbox providers are properly seeded [src/phoenix/db/facilitator.py:61-94]().

- **Enums & Roles**: Validates that database column enums match expected Python literals and populates missing defaults [src/phoenix/db/facilitator.py:96-173]().
- **Retention Policies**: Enforces data pruning rules (e.g., trace retention cron expressions and maximum age rules) defined in `src/phoenix/db/types/trace_retention.py` and managed by the server retention subsystem [src/phoenix/server/retention.py]().

Sources: [src/phoenix/db/facilitator.py:61-173](), [src/phoenix/server/retention.py]()

---

## DDL Generation & Schema Comparison Tooling

Phoenix provides developer scripts to export and inspect database DDL definitions independently of live migrations:

- **PostgreSQL DDL Generation**: `scripts/ddl/generate_ddl_postgresql.py` extracts database definitions [scripts/ddl/generate_ddl_postgresql.py:1-166]().
- **SQLite DDL Generation**: `scripts/ddl/generate_ddl_sqlite.py` extracts SQLite schemas into snapshot files (`src/phoenix/db/ddl/sqlite_schema.sql` and `postgresql_schema.sql`).
- **Schema Drift Detection**: Comparison scripts enable CI workflows to verify that ORM models match committed DDL snapshots.

Sources: [scripts/ddl/generate_ddl_postgresql.py:1-166]()

---

## Appendix: Natural Language to Code Entity Space Mappings

### Natural Language Concepts to ORM Classes

Title: "ConceptToCodeMappingDiagram"
```mermaid
flowchart LR
    NL_Project["Project"] --> DB_Project["models.Project<br/>src/phoenix/db/models.py"]
    NL_Trace["Trace"] --> DB_Trace["models.Trace<br/>src/phoenix/db/models.py"]
    NL_Span["Span"] --> DB_Span["models.Span<br/>src/phoenix/db/models.py"]
    NL_Dataset["Dataset"] --> DB_Dataset["models.Dataset<br/>src/phoenix/db/models.py"]
    NL_Experiment["Experiment"] --> DB_Experiment["models.Experiment<br/>src/phoenix/db/models.py"]
    NL_AgentSession["Agent Session"] --> DB_Agent["models.AgentSession<br/>src/phoenix/db/models.py"]

    style NL_Project fill:none
    style DB_Project fill:none
```
Sources: [src/phoenix/db/models.py:602-1590]()

### System Subsystems to Database Modules

Title: "SystemToModuleMappingDiagram"
```mermaid
flowchart TB
    MigrationSys["Migration System<br/>src/phoenix/db/migrate.py"]
    AlembicEnv["Alembic Environment<br/>src/phoenix/db/migrations/env.py"]
    InitMigration["Initial Migration<br/>src/phoenix/db/migrations/versions/cf03bd6bae1d_init.py"]
    DatasetMigration["Dataset Migration<br/>src/phoenix/db/migrations/versions/10460e46d750_datasets.py"]
    Facilitator["Database Facilitator<br/>src/phoenix/db/facilitator.py"]

    MigrationSys --> AlembicEnv
    AlembicEnv --> InitMigration
    InitMigration --> DatasetMigration
    Facilitator --> InitMigration
```
Sources: [src/phoenix/db/migrate.py:37-70](), [src/phoenix/db/migrations/env.py:34-127](), [src/phoenix/db/facilitator.py:61-94](), [src/phoenix/db/migrations/versions/cf03bd6bae1d_init.py:1-46](), [src/phoenix/db/migrations/versions/10460e46d750_datasets.py:1-50]()

---

# Page: Authentication & Authorization

# Authentication & Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cspell.json](cspell.json)
- [docs/phoenix/production-guide.mdx](docs/phoenix/production-guide.mdx)
- [docs/phoenix/resources/frequently-asked-questions.mdx](docs/phoenix/resources/frequently-asked-questions.mdx)
- [docs/phoenix/resources/frequently-asked-questions/what-is-the-difference-between-phoenix-and-arize.mdx](docs/phoenix/resources/frequently-asked-questions/what-is-the-difference-between-phoenix-and-arize.mdx)
- [docs/phoenix/resources/phoenix-to-arize-ax-migration.mdx](docs/phoenix/resources/phoenix-to-arize-ax-migration.mdx)
- [docs/phoenix/self-hosting/architecture.mdx](docs/phoenix/self-hosting/architecture.mdx)
- [docs/phoenix/self-hosting/configuration.mdx](docs/phoenix/self-hosting/configuration.mdx)
- [docs/phoenix/self-hosting/features/authentication.mdx](docs/phoenix/self-hosting/features/authentication.mdx)
- [docs/phoenix/self-hosting/security/network-security.mdx](docs/phoenix/self-hosting/security/network-security.mdx)
- [docs/phoenix/self-hosting/security/privacy.mdx](docs/phoenix/self-hosting/security/privacy.mdx)
- [docs/phoenix/settings/access-control-rbac.mdx](docs/phoenix/settings/access-control-rbac.mdx)
- [docs/phoenix/settings/data-retention.mdx](docs/phoenix/settings/data-retention.mdx)
- [src/phoenix/auth.py](src/phoenix/auth.py)
- [src/phoenix/config.py](src/phoenix/config.py)
- [src/phoenix/db/engines.py](src/phoenix/db/engines.py)
- [src/phoenix/server/api/mutations/user_mutations.py](src/phoenix/server/api/mutations/user_mutations.py)
- [src/phoenix/server/api/routers/auth.py](src/phoenix/server/api/routers/auth.py)
- [src/phoenix/server/api/routers/oauth2.py](src/phoenix/server/api/routers/oauth2.py)
- [src/phoenix/server/api/types/User.py](src/phoenix/server/api/types/User.py)
- [src/phoenix/server/app.py](src/phoenix/server/app.py)
- [src/phoenix/server/jwt_store.py](src/phoenix/server/jwt_store.py)
- [src/phoenix/server/main.py](src/phoenix/server/main.py)
- [src/phoenix/server/oauth2.py](src/phoenix/server/oauth2.py)
- [src/phoenix/server/templates/index.html](src/phoenix/server/templates/index.html)
- [src/phoenix/server/types.py](src/phoenix/server/types.py)
- [src/phoenix/services.py](src/phoenix/services.py)
- [src/phoenix/session/session.py](src/phoenix/session/session.py)
- [src/phoenix/trace/fixtures.py](src/phoenix/trace/fixtures.py)
- [src/phoenix/trace/utils.py](src/phoenix/trace/utils.py)
- [tests/integration/auth/test_oidc.py](tests/integration/auth/test_oidc.py)
- [tests/unit/db/test_engines.py](tests/unit/db/test_engines.py)
- [tests/unit/server/api/routers/test_auth_default_password.py](tests/unit/server/api/routers/test_auth_default_password.py)
- [tests/unit/server/api/routers/test_oauth2.py](tests/unit/server/api/routers/test_oauth2.py)
- [tests/unit/server/api/routers/test_oauth2_authorizations_on_log_out.py](tests/unit/server/api/routers/test_oauth2_authorizations_on_log_out.py)
- [tests/unit/server/test_jwt_store_end_sessions.py](tests/unit/server/test_jwt_store_end_sessions.py)
- [tests/unit/server/test_jwt_store_token_hash.py](tests/unit/server/test_jwt_store_token_hash.py)
- [tests/unit/server/test_oauth2.py](tests/unit/server/test_oauth2.py)
- [tests/unit/test_config.py](tests/unit/test_config.py)

</details>



This document explains Phoenix's authentication and authorization system, covering supported authentication methods (Local, OAuth2/OIDC, LDAP, and API Keys), role-based access control (RBAC), token management via `JwtStore`, user mutations, and the `Facilitator` pattern for startup seeding. For general server configuration, see [Application Server & Configuration](#2.1). For API access patterns, see [REST API & OpenAPI](#2.3).

---

## Overview

Phoenix supports multiple authentication methods that can be enabled simultaneously or selectively:

- **Local Authentication**: Password-based authentication where user credentials are stored securely as hashed passwords in the database with salts (`models.LocalUser`) [src/phoenix/db/models.py:348-355](). Default admin and system users are created during database initialization [src/phoenix/db/facilitator.py:113-162]().
- **OAuth2/OIDC**: Integrates with external identity providers using the OAuth2 authorization code flow with PKCE, state/nonce validation, and user provisioning (`models.OAuth2User`) [src/phoenix/db/models.py:357-363](). Handled via `login` and token exchange routers in `src/phoenix/server/api/routers/oauth2.py` [src/phoenix/server/api/routers/oauth2.py:100-276]().
- **LDAP**: Enterprise directory services integration supporting user provisioning and group-to-role mapping (`models.LDAPUser`) [src/phoenix/db/models.py:365-372]().
- **API Keys**: Programmatic access via system and user API keys stored as hashes (`models.ApiKey`) [src/phoenix/db/models.py:404-447]().

Authorization is enforced via Role-Based Access Control (RBAC) across predefined assignable roles (`ADMIN`, `MEMBER`, `VIEWER`), with the internal `SYSTEM` role reserved for automated processes [src/phoenix/config.py:42-45]().

**Sources:**
[src/phoenix/db/models.py:348-447](); [src/phoenix/server/api/routers/oauth2.py:100-276](); [src/phoenix/db/facilitator.py:113-162](); [src/phoenix/config.py:42-45]()

---

## Authentication Architecture

### Code Entity Space Mapping of Authentication Components

```mermaid
graph TB
    subgraph "Client Layer"
        WebUI["Web Browser"]
        APIClient["API Client<br/>(Python/TypeScript)"]
        OTLPExporter["OTLP Exporter<br/>(Traces)"]
    end
    
    subgraph "Authentication Methods"
        LocalAuth["Local Auth<br/>_login<br/>(src/phoenix/server/api/routers/auth.py)"]
        OAuth2["OAuth2/OIDC<br/>login/create_tokens<br/>(src/phoenix/server/api/routers/oauth2.py)"]
        LDAPAuth["LDAP Auth<br/>_ldap_login<br/>(src/phoenix/server/api/routers/auth.py)"]
        APIKeyAuth["API Key Auth<br/>(src/phoenix/server/bearer_auth.py)"]
    end
    
    subgraph "Token Management"
        JWTIssuer["JWT Token Issuer<br/>create_access_and_refresh_tokens<br/>(src/phoenix/server/bearer_auth.py)"]
        JwtStore["JwtStore<br/>(src/phoenix/server/jwt_store.py)"]
        CookieManager["Cookie Manager<br/>set_access_token_cookie<br/>(src/phoenix/auth.py)"]
    end
    
    subgraph "Authorization Layer"
        RBACCheck["RBAC Enforcement<br/>PhoenixUser<br/>(src/phoenix/server/bearer_auth.py)"]
        PermissionCheck["Permission Check<br/>IsAdmin, IsNotReadOnly<br/>(src/phoenix/server/api/auth.py)"]
    end
    
    subgraph "Data Layer"
        UserDB["models.User<br/>models.LocalUser<br/>models.OAuth2User<br/>models.LDAPUser<br/>(src/phoenix/db/models.py)"]
        APIKeyDB["models.ApiKey<br/>(src/phoenix/db/models.py)"]
    end
    
    WebUI --> LocalAuth
    WebUI --> OAuth2
    WebUI --> LDAPAuth
    APIClient --> APIKeyAuth
    OTLPExporter --> APIKeyAuth
    
    LocalAuth --> JWTIssuer
    OAuth2 --> JWTIssuer
    LDAPAuth --> JWTIssuer
    
    JWTIssuer --> JwtStore
    JwtStore --> CookieManager
    
    CookieManager --> RBACCheck
    APIKeyAuth --> RBACCheck
    
    RBACCheck --> PermissionCheck
```

**Sources:**
[src/phoenix/server/api/routers/oauth2.py:100-156](); [src/phoenix/server/bearer_auth.py:37-53](); [src/phoenix/server/jwt_store.py:73-90](); [src/phoenix/db/models.py:348-447](); [src/phoenix/auth.py:101-122]()

---

## Authentication Methods & Implementation Flows

### Local Authentication (Password-Based)
Local authentication relies on `models.LocalUser` records storing password hashes and salts [src/phoenix/db/models.py:348-355](). The `_login` function in `src/phoenix/server/api/routers/auth.py` validates credentials against stored hashes using PBKDF2-HMAC-SHA256 [src/phoenix/server/api/routers/auth.py:147-187]() and issues JWT tokens via `create_access_and_refresh_tokens` [src/phoenix/server/bearer_auth.py]().

If basic authentication is disabled via environment configuration (`get_env_disable_basic_auth()`), password login requests are rejected with a 403 status code [src/phoenix/server/api/routers/auth.py:149-150]().

**Sources:**
[src/phoenix/db/models.py:348-355](); [src/phoenix/server/api/routers/auth.py:147-187](); [src/phoenix/config.py]()

### OAuth2/OIDC Flow & Code Entity Mapping

Phoenix integrates with external identity providers using the `OAuth2Client` abstraction [src/phoenix/server/oauth2.py:54-138]() and route handlers in `src/phoenix/server/api/routers/oauth2.py` [src/phoenix/server/api/routers/oauth2.py:100-276]().

```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant Phoenix as PhoenixRouter<br/>(src/phoenix/server/api/routers/oauth2.py)
    participant IDP as IdentityProvider
    
    User->>Browser: "ClickLogin"
    Browser->>Phoenix: "GET /oauth2/{idp_name}/login"
    Phoenix->>Phoenix: "oauth2_client.create_authorization_url()"
    Phoenix->>Browser: "Redirect 302 + Set Cookie (state, nonce, code_verifier)"
    Browser->>IDP: "Authorize Request (PKCE)"
    IDP->>Browser: "Redirect with code & state"
    Browser->>Phoenix: "GET /oauth2/{idp_name}/tokens?code&state"
    Phoenix->>Phoenix: "Validate state and nonce cookies"
    Phoenix->>IDP: "Exchange code for ID/Access tokens"
    Phoenix->>Phoenix: "search_claim_path() for email & roles"
    Phoenix->>Phoenix: "create_access_and_refresh_tokens()"
    Phoenix->>Browser: "Set JWT Cookie & Redirect"
```

**Sources:**
[src/phoenix/server/api/routers/oauth2.py:100-276](); [src/phoenix/server/oauth2.py:54-138]()

### User Mutations & Creation
User management mutations are defined in `UserMutationMixin` within `src/phoenix/server/api/mutations/user_mutations.py` [src/phoenix/server/api/mutations/user_mutations.py:121-175](). 
- `CreateUserInput` validates authentication method constraints (e.g., rejecting passwords for LDAP/OAuth2 users) [src/phoenix/server/api/mutations/user_mutations.py:44-64]().
- `create_user` hashes local passwords using `info.context.hash_password` [src/phoenix/server/api/mutations/user_mutations.py:147](), assigns user roles, and flushes database records with integrity error handling [src/phoenix/server/api/mutations/user_mutations.py:154-165]().

**Sources:**
[src/phoenix/server/api/mutations/user_mutations.py:44-175]()

---

## Role-Based Access Control (RBAC) & Authorization

Phoenix uses role-based access control to secure GraphQL endpoints and mutations. The assignable roles are defined in `AssignableUserRoleName` [src/phoenix/config.py:42-45]():

| Role | Permissions | Code Entity |
| :--- | :--- | :--- |
| **ADMIN** | Full system access, user management, and API key generation. | `models.UserRoleName.ADMIN` [src/phoenix/config.py:42-45]() |
| **MEMBER** | Read/write access to projects, traces, datasets, and experiments. | `models.UserRoleName.MEMBER` [src/phoenix/config.py:42-45]() |
| **VIEWER** | Read-only access to observability data and dashboards. | `models.UserRoleName.VIEWER` [src/phoenix/config.py:42-45]() |

Authorization guards are enforced via Strawberry permission classes such as `IsAdmin`, `IsNotViewer`, `IsNotReadOnly`, and `IsLocked` [src/phoenix/server/api/auth.py:30](), which inspect the request context and user roles before resolving GraphQL mutations.

**Sources:**
[src/phoenix/config.py:42-45](); [src/phoenix/server/api/auth.py:30](); [src/phoenix/server/api/mutations/user_mutations.py:122-173]()

---

## Token Management & API Keys

### JwtStore & Token Lifecycle
The `JwtStore` manages the lifecycle of authentication tokens [src/phoenix/server/jwt_store.py:73-90]():
- **Access Tokens**: Short-lived JWTs used for authenticating API requests and GraphQL queries.
- **Refresh Tokens**: Used for issuing new access tokens via rotation; spent tokens are retained as tombstones to detect token reuse [src/phoenix/server/jwt_store.py:116-129]().
- **API Keys**: Long-lived cryptographic keys stored hashed in `models.ApiKey` [src/phoenix/db/models.py:404-447]() to provide programmatic access for SDK clients and OTLP exporters.

**Sources:**
[src/phoenix/server/jwt_store.py:73-129](); [src/phoenix/db/models.py:404-447]()

---

## The Facilitator Pattern

The `Facilitator` class initializes and ensures database consistency at application startup [src/phoenix/db/facilitator.py](). It performs idempotent seeding operations for:
- Database enums and column types (`_ensure_enums`) [src/phoenix/db/facilitator.py:94-111]().
- Default `SYSTEM` and `ADMIN` roles and initial users (`_ensure_user_roles`) [src/phoenix/db/facilitator.py:113-162]().
- First-party OAuth2 clients for the CLI (`_ensure_oauth2_clients`) [src/phoenix/db/facilitator.py:168-189]().
- Default project retention policies (`_ensure_default_project_trace_retention_policy`) [src/phoenix/db/facilitator.py:337-353]().

**Sources:**
[src/phoenix/db/facilitator.py:59-189, 337-353]()

---

## Security Protections & Rate Limiting

To mitigate brute force attacks and credential stuffing:
- **Brute Force Protection**: Failed login attempts are tracked per email using `BruteForceLoginRateLimiter` [src/phoenix/server/api/routers/auth.py:72-77](). Exceeding `PHOENIX_BRUTE_FORCE_LOGIN_PROTECTION_MAX_ATTEMPTS` locks the account temporarily [src/phoenix/server/api/routers/auth.py:83-89](). Successful authentication clears the failure record [src/phoenix/server/api/routers/auth.py:97-99]().
- **IP & Route Rate Limiting**: Authentication endpoints and OAuth2 login routes are protected by IP and route rate limiters (`fastapi_ip_rate_limiter`, `fastapi_route_rate_limiter`) [src/phoenix/server/api/routers/oauth2.py:73-89]().

**Sources:**
[src/phoenix/server/api/routers/auth.py:72-99](); [src/phoenix/server/api/routers/oauth2.py:73-89]()

---

# Page: Cost Tracking & Model Pricing

# Cost Tracking & Model Pricing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [js/app/src/pages/settings/ModelForm.tsx](js/app/src/pages/settings/ModelForm.tsx)
- [js/app/src/pages/settings/ModelTokenCostControlTable.tsx](js/app/src/pages/settings/ModelTokenCostControlTable.tsx)
- [js/app/src/pages/settings/ModelTokenTypeComboBox.tsx](js/app/src/pages/settings/ModelTokenTypeComboBox.tsx)
- [js/app/src/pages/settings/NewModelButton.tsx](js/app/src/pages/settings/NewModelButton.tsx)
- [js/app/src/pages/settings/__tests__/ModelForm.test.tsx](js/app/src/pages/settings/__tests__/ModelForm.test.tsx)
- [js/app/tests/settings-models.spec.ts](js/app/tests/settings-models.spec.ts)
- [scripts/cost_tracking/sync_models.py](scripts/cost_tracking/sync_models.py)
- [scripts/cost_tracking/test_sync_models.py](scripts/cost_tracking/test_sync_models.py)
- [scripts/verify_threshold_cost.py](scripts/verify_threshold_cost.py)
- [src/phoenix/server/api/dataloaders/types.py](src/phoenix/server/api/dataloaders/types.py)
- [src/phoenix/server/api/mutations/model_mutations.py](src/phoenix/server/api/mutations/model_mutations.py)
- [src/phoenix/server/cost_tracking/apply_manifest.py](src/phoenix/server/cost_tracking/apply_manifest.py)
- [src/phoenix/server/cost_tracking/cost_details_calculator.py](src/phoenix/server/cost_tracking/cost_details_calculator.py)
- [src/phoenix/server/cost_tracking/manifest.py](src/phoenix/server/cost_tracking/manifest.py)
- [src/phoenix/server/cost_tracking/manifests/v1.json](src/phoenix/server/cost_tracking/manifests/v1.json)
- [src/phoenix/server/cost_tracking/token_types.py](src/phoenix/server/cost_tracking/token_types.py)
- [tests/unit/server/api/mutations/test_model_mutations.py](tests/unit/server/api/mutations/test_model_mutations.py)
- [tests/unit/server/cost_tracking/test_apply_manifest.py](tests/unit/server/cost_tracking/test_apply_manifest.py)
- [tests/unit/server/cost_tracking/test_cost_details_calculator.py](tests/unit/server/cost_tracking/test_cost_details_calculator.py)
- [tests/unit/server/cost_tracking/test_manifest.py](tests/unit/server/cost_tracking/test_manifest.py)
- [tests/unit/server/cost_tracking/test_model_cost_manifest.py](tests/unit/server/cost_tracking/test_model_cost_manifest.py)

</details>



The cost tracking subsystem in Phoenix provides automated calculation and reporting of LLM token costs across spans, traces, and projects. It integrates a static manifest of model prices, a cost-sync automation workflow, a database-backed manifest application layer, a lookup and caching mechanism (`CostModelLookup` / `GenerativeModelStore`), and specialized token cost calculators (`SpanCostDetailsCalculator`) that compute granular USD cost breakdowns based on token usage.

Sources:
[src/phoenix/server/cost_tracking/manifest.py:1-45]()
[src/phoenix/server/cost_tracking/apply_manifest.py:1-65]()

---

## System Architecture

The cost tracking subsystem bridges external model pricing provider data with internal OpenTelemetry span ingestion and cost reporting:

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserTrace["UserLLMTrace(gpt-4o)"]
        PricingData["LiteLLM Pricing API"]
    end

    subgraph "Code Entity Space"
        SyncScript["scripts/cost_tracking/sync_models.py"]
        Manifest["src/phoenix/server/cost_tracking/manifests/v1.json"]
        ApplyManifest["src/phoenix/server/cost_tracking/apply_manifest.py"]
        DBModels["models.GenerativeModel"]
        Calculator["SpanCostDetailsCalculator"]
        SpanCosts["models.SpanCost"]
    end

    PricingData -->|"fetches via sync script"| SyncScript
    SyncScript -->|"writes JSON manifest"| Manifest
    Manifest -->|"parsed and applied at boot"| ApplyManifest
    ApplyManifest -->|"upserts models & token prices"| DBModels
    UserTrace -->|"OTLP span ingestion"| Calculator
    DBModels -->|"token pricing configuration"| Calculator
    Calculator -->|"computes token usage costs"| SpanCosts
```

Sources:
[src/phoenix/server/cost_tracking/manifest.py:32-45]()
[src/phoenix/server/cost_tracking/apply_manifest.py:105-120]()
[scripts/cost_tracking/sync_models.py:152-162]()
[src/phoenix/server/cost_tracking/cost_details_calculator.py:17-74]()

---

## Model Cost Manifest & Schema

The core reference for built-in pricing is `v1.json` located in `src/phoenix/server/cost_tracking/manifests/` [src/phoenix/server/cost_tracking/manifest.py:41](). The manifest loader (`src/phoenix/server/cost_tracking/manifest.py`) parses and validates this JSON structure [src/phoenix/server/cost_tracking/manifest.py:124-133]().

### Manifest Structure

*   `schema_version`: Must match `SUPPORTED_SCHEMA_VERSION` (currently `1`) [src/phoenix/server/cost_tracking/manifest.py:32]().
*   `generated_at`: UTC-aware timestamp indicating when the manifest was generated [src/phoenix/server/cost_tracking/manifest.py:117]().
*   `models_sha256`: Cryptographic digest of the models configuration [scripts/cost_tracking/sync_models.py:65]().
*   `models`: List of `ManifestModel` definitions [src/phoenix/server/cost_tracking/manifest.py:118](). Each entry specifies:
    *   `name`: Canonical name [src/phoenix/server/cost_tracking/manifest.py:92]().
    *   `name_pattern`: Compiled regular expression matching variants [src/phoenix/server/cost_tracking/manifest.py:93]().
    *   `provider`: Optional provider string (e.g., `"openai"`, `"anthropic"`) [src/phoenix/server/cost_tracking/manifest.py:94]().
    *   `token_prices`: Array of `ManifestTokenPrice` objects defining `token_type`, `is_prompt`, `base_rate`, and optional `customization` (such as `threshold_based` tier rates) [src/phoenix/server/cost_tracking/manifest.py:83-89]().

Sources:
[src/phoenix/server/cost_tracking/manifest.py:32-123]()
[src/phoenix/server/cost_tracking/manifests/v1.json:1-37]()

---

## Cost-Sync Workflow

Upstream model pricing data is synchronized automatically via `scripts/cost_tracking/sync_models.py` [scripts/cost_tracking/sync_models.py:1-18]().

### Sync Script Execution

1.  **Data Fetching**: Pulls raw pricing records from LiteLLM's pricing repository endpoint [scripts/cost_tracking/sync_models.py:152-162]().
2.  **Filtering & Normalization**: Filters relevant foundation models (GPT, Claude, Gemini, Mistral, etc.) while excluding embeddings and proxy prefixes unless explicitly permitted [scripts/cost_tracking/sync_models.py:99-149]().
3.  **Tier Extraction**: Converts whole-prompt tier rates (`*_above_NNNk_tokens`) into `ThresholdBasedTokenPriceCustomization` configurations [scripts/cost_tracking/sync_models.py:164-194]().
4.  **Manifest Serialization**: Writes out the updated `v1.json` manifest along with an updated SHA-256 checksum [scripts/cost_tracking/test_sync_models.py:36-50]().

Sources:
[scripts/cost_tracking/sync_models.py:1-194]()
[scripts/cost_tracking/test_sync_models.py:24-50]()

---

## Manifest Application & Versioning

The `src/phoenix/server/cost_tracking/apply_manifest.py` module manages applying model cost manifests to the relational database at server boot or runtime [src/phoenix/server/cost_tracking/apply_manifest.py:1-8]().

### Application Logic

*   **Version Tracking**: The applied manifest version is stored in `models.SystemState` under the key `cost_tracking.model_cost_manifest` [src/phoenix/server/cost_tracking/apply_manifest.py:31]().
*   **Version Comparison**: `apply_manifest_if_newer` checks if the incoming manifest's `generated_at` timestamp is strictly greater than the recorded version (`_is_newer`), preventing replicas from rolling back newer pricing data [src/phoenix/server/cost_tracking/apply_manifest.py:91-129]().
*   **Concurrency Control**: Uses PostgreSQL advisory transactions locks (`pg_advisory_xact_lock`) to serialize manifest application across multi-replica server deployments [src/phoenix/server/cost_tracking/apply_manifest.py:33-127]().
*   **Upsert & Soft Deletion**: Inserts or updates built-in generative models and token prices, while soft-deleting built-in models no longer present in the manifest (retaining historical references via foreign keys) [src/phoenix/server/cost_tracking/apply_manifest.py:105-155]().

Sources:
[src/phoenix/server/cost_tracking/apply_manifest.py:1-162]()

---

## CostModelLookup & GenerativeModelStore Daemon

Runtime resolution of model pricing relies on matching incoming span attributes against active generative models.

### Matching Sequence

```mermaid
sequenceDiagram
    participant C as "SpanCostDetailsCalculator"
    participant L as "CostModelLookup"
    participant DB as "models.GenerativeModel"

    C->>L: "Lookup model by attribute name / timestamp"
    L->>DB: "Query active generative models & token prices"
    DB-->>L: "Return cached / fresh model records"
    L->>L: "Match span model name against compiled name_pattern regex"
    L-->>C: "Return matching GenerativeModel with TokenPrices"
```

Sources:
[src/phoenix/server/cost_tracking/apply_manifest.py:50-62]()
[src/phoenix/server/cost_tracking/cost_details_calculator.py:42-74]()

---

## SpanCostCalculator & Token Cost Computation

The `SpanCostDetailsCalculator` (`src/phoenix/server/cost_tracking/cost_details_calculator.py`) calculates granular cost breakdowns for LLM spans [src/phoenix/server/cost_tracking/cost_details_calculator.py:17-40]().

### Calculation Phases

1.  **Detailed Token Processing**: Extracts specific token counts from span attributes (`llm.token_count.prompt_details` and `llm.token_count.completion_details`) for categories such as `image`, `audio`, `video`, `document`, and `reasoning` [src/phoenix/server/cost_tracking/cost_details_calculator.py:119-132]().
2.  **Fallback Behavior**: If a specific token type lacks an explicit cost calculator, it falls back to the default `"input"` calculator for prompt tokens and `"output"` calculator for completion tokens [src/phoenix/server/cost_tracking/cost_details_calculator.py:27-38]().
3.  **Cost Computation**: Multiplies token counts by rates (incorporating any applicable `threshold_based` customizations) to generate `SpanCostDetail` items [src/phoenix/server/cost_tracking/cost_details_calculator.py:133-149]().

Sources:
[src/phoenix/server/cost_tracking/cost_details_calculator.py:1-149]()
[tests/unit/server/cost_tracking/test_cost_details_calculator.py:27-108]()

---

## GraphQL API Mutations for Models

Model pricing can also be customized dynamically via GraphQL mutations defined in `src/phoenix/server/api/mutations/model_mutations.py` [src/phoenix/server/api/mutations/model_mutations.py:91-188]().

### Supported Mutations

*   `create_model`: Adds a custom generative model with specified token prices and name patterns [src/phoenix/server/api/mutations/model_mutations.py:93-130]().
*   `update_model`: Modifies custom generative models (built-in models cannot be modified directly) [src/phoenix/server/api/mutations/model_mutations.py:133-188]().
*   `delete_model`: Soft-deletes custom generative models from the system.

Permissions classes such as `IsNotReadOnly` and `IsNotViewer` ensure that only authorized users can mutate model pricing data [src/phoenix/server/api/mutations/model_mutations.py:92]().

Sources:
[src/phoenix/server/api/mutations/model_mutations.py:1-188]()
[tests/unit/server/api/mutations/test_model_mutations.py:73-207]()

---

# Page: Client Libraries

# Client Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/phoenix/sdk-api-reference/python/arize-phoenix-client.mdx](docs/phoenix/sdk-api-reference/python/arize-phoenix-client.mdx)
- [docs/phoenix/settings/secrets.mdx](docs/phoenix/settings/secrets.mdx)
- [js/app/package.json](js/app/package.json)
- [js/benchmarks/evals-benchmarks/package.json](js/benchmarks/evals-benchmarks/package.json)
- [js/examples/apps/demo-document-relevancy-experiment/CHANGELOG.md](js/examples/apps/demo-document-relevancy-experiment/CHANGELOG.md)
- [js/examples/apps/demo-document-relevancy-experiment/package.json](js/examples/apps/demo-document-relevancy-experiment/package.json)
- [js/examples/apps/experiments-quickstart/package.json](js/examples/apps/experiments-quickstart/package.json)
- [js/examples/apps/langchain-quickstart/package.json](js/examples/apps/langchain-quickstart/package.json)
- [js/examples/apps/mastra-agent/package.json](js/examples/apps/mastra-agent/package.json)
- [js/examples/apps/mastra-quickstart/package.json](js/examples/apps/mastra-quickstart/package.json)
- [js/examples/apps/tracing-tutorial/package.json](js/examples/apps/tracing-tutorial/package.json)
- [js/package.json](js/package.json)
- [js/packages/phoenix-cli/CHANGELOG.md](js/packages/phoenix-cli/CHANGELOG.md)
- [js/packages/phoenix-cli/package.json](js/packages/phoenix-cli/package.json)
- [js/packages/phoenix-client/CHANGELOG.md](js/packages/phoenix-client/CHANGELOG.md)
- [js/packages/phoenix-client/README.md](js/packages/phoenix-client/README.md)
- [js/packages/phoenix-client/package.json](js/packages/phoenix-client/package.json)
- [js/packages/phoenix-config/CHANGELOG.md](js/packages/phoenix-config/CHANGELOG.md)
- [js/packages/phoenix-config/package.json](js/packages/phoenix-config/package.json)
- [js/packages/phoenix-evals/CHANGELOG.md](js/packages/phoenix-evals/CHANGELOG.md)
- [js/packages/phoenix-evals/README.md](js/packages/phoenix-evals/README.md)
- [js/packages/phoenix-evals/package.json](js/packages/phoenix-evals/package.json)
- [js/packages/phoenix-otel/CHANGELOG.md](js/packages/phoenix-otel/CHANGELOG.md)
- [js/packages/phoenix-otel/package.json](js/packages/phoenix-otel/package.json)
- [js/pnpm-lock.yaml](js/pnpm-lock.yaml)
- [packages/phoenix-client/README.md](packages/phoenix-client/README.md)
- [packages/phoenix-client/docs/source/api/secrets.rst](packages/phoenix-client/docs/source/api/secrets.rst)
- [packages/phoenix-client/docs/source/index.md](packages/phoenix-client/docs/source/index.md)
- [packages/phoenix-client/src/phoenix/client/client.py](packages/phoenix-client/src/phoenix/client/client.py)
- [packages/phoenix-client/src/phoenix/client/resources/secrets/__init__.py](packages/phoenix-client/src/phoenix/client/resources/secrets/__init__.py)
- [packages/phoenix-client/tests/client/resources/experiments/test_experiment_urls.py](packages/phoenix-client/tests/client/resources/experiments/test_experiment_urls.py)
- [packages/phoenix-client/tests/client/resources/secrets/__init__.py](packages/phoenix-client/tests/client/resources/secrets/__init__.py)
- [packages/phoenix-client/tests/client/resources/secrets/test_secrets.py](packages/phoenix-client/tests/client/resources/secrets/test_secrets.py)
- [packages/phoenix-client/tests/client/test_client.py](packages/phoenix-client/tests/client/test_client.py)
- [packages/phoenix-evals/README.md](packages/phoenix-evals/README.md)
- [tests/integration/client/test_secrets.py](tests/integration/client/test_secrets.py)

</details>



Overview of client libraries available for interacting with Phoenix programmatically, across Python and TypeScript. Links to child pages for each library.

Phoenix provides comprehensive client libraries for programmatic interaction with the platform. These libraries enable developers to instrument applications with OpenTelemetry, manage datasets and experiments, run evaluations, and query trace data without using the web UI. All packages are independently versioned and distributed through PyPI (Python) or NPM (TypeScript) [packages/phoenix-client/README.md:23-36]().

## Ecosystem Architecture

Diagram: Ecosystem Architecture Overview
```mermaid
graph TB
    subgraph "Python Ecosystem"
        PyApp["PythonApplication"] -->|"Instrument spans"| PythonOtel["arize-phoenix-otel"]
        PyApp -->|"Query/mutate data"| PythonClient["arize-phoenix-client"]
        PyApp -->|"Run evaluations"| PythonEvals["arize-phoenix-evals"]
    end
    
    subgraph "TypeScript Ecosystem"
        TSApp["TypeScriptApplication"] -->|"Instrument spans"| TSOtel["@arizeai/phoenix-otel"]
        TSApp -->|"Query/mutate data"| TSClient["@arizeai/phoenix-client"]
        TSApp -->|"Run evaluations"| TSEvals["@arizeai/phoenix-evals"]
        
        TSCLI["@arizeai/phoenix-cli"] -->|"Uses"| TSClient
    end
    
    subgraph "Phoenix Server"
        OTLPIngestion["OTLPIngestion"]
        RESTAPI["RESTAPI"]
        GraphQLAPI["GraphQLAPI"]
    end
    
    PythonOtel -->|"OTLP/HTTP or gRPC"| OTLPIngestion
    TSOtel -->|"OTLP/HTTP or gRPC"| OTLPIngestion
    
    PythonClient -->|"HTTP"| RESTAPI
    TSClient -->|"HTTP"| RESTAPI
    
    PythonClient -.->|"Optional"| GraphQLAPI
    TSClient -.->|"Optional"| GraphQLAPI
```

Sources: [packages/phoenix-client/README.md:23-36](), [js/packages/phoenix-client/package.json:2-15](), [js/packages/phoenix-cli/package.json:2-25]()

---

## 3.1. Python Client (`arize-phoenix-client`)

The `arize-phoenix-client` package provides an interface for interacting with the Phoenix platform via its REST API [packages/phoenix-client/README.md:23-27](). It enables developers to manage datasets, run experiments, analyze traces, and collect feedback programmatically using Python objects and pandas DataFrames [packages/phoenix-client/README.md:27-35]().

For deep technical details, installation options, resource models, Harbor contract testing, and ATIF helpers, see [Python Client (arize-phoenix-client)](#3.1).

Sources: [packages/phoenix-client/README.md:23-35](), [docs/phoenix/sdk-api-reference/python/arize-phoenix-client.mdx:12-24]()

---

## 3.2. Python OpenTelemetry (`arize-phoenix-otel`)

The `arize-phoenix-otel` package supplies a lightweight wrapper around OpenTelemetry primitives with Phoenix-aware defaults. It simplifies OpenTelemetry configuration via the `register()` function and supports auto-instrumentation for popular AI frameworks.

For detailed configuration parameters, TracerProvider initialization, endpoint inference, and auto-instrumentation setup, see [Python OpenTelemetry (arize-phoenix-otel)](#3.2).

Sources: [packages/phoenix-otel/README.md:25-36]()

---

## 3.3. Python Evaluations (`arize-phoenix-evals`)

The `arize-phoenix-evals` package provides lightweight, composable building blocks for writing and running evaluations on LLM applications. It includes built-in metrics (hallucination detection, toxicity, faithfulness), prompt templates, and adapters for model SDKs like OpenAI, LiteLLM, and LangChain.

For complete evaluation metrics, custom classifier creation, DataFrame evaluation helpers, and the async executor pattern, see [Python Evaluations (arize-phoenix-evals)](#3.3).

Sources: [packages/phoenix-evals/README.md:13-21]()

---

## 3.4. TypeScript Client

The `@arizeai/phoenix-client` package is a type-safe TypeScript/JavaScript client generated from Phoenix's OpenAPI schema [js/packages/phoenix-client/package.json:112-112](). It offers modular entrypoints for projects, prompts, datasets, experiments, spans, sessions, and traces [js/packages/phoenix-client/package.json:39-79]().

For comprehensive usage examples, SDK converters for Vercel AI SDK and OpenAI, and type definitions, see [TypeScript Client](#3.4).

Sources: [js/packages/phoenix-client/package.json:39-112](), [js/packages/phoenix-client/README.md:25-45]()

---

## 3.5. Command Line Interface (CLI)

The command-line tool (`px`/`pxi`) provides administrative capabilities and developer workflows directly from the terminal [js/packages/phoenix-cli/package.json:21-25](). It includes commands for project management, dataset ingestion, prompt versioning, annotations, and the interactive PXI terminal agent [js/packages/phoenix-cli/CHANGELOG.md:18-32]().

For command syntax, configuration profiles, and instrumentation scaffolding, see [Command Line Interface (CLI)](#3.5).

Sources: [js/packages/phoenix-cli/package.json:21-25](), [js/packages/phoenix-cli/CHANGELOG.md:18-32]()

---

## 3.6. MCP Server

The Model Context Protocol server implementation integrates Phoenix directly with AI coding assistants like Claude Desktop and Cursor. It exposes tools for querying projects, traces, spans, sessions, prompts, datasets, and experiments.

For transport configuration, tool coverage details, and setup instructions, see [MCP Server](#3.6).

Sources: [js/packages/phoenix-client/README.md:25-36]()

### Code Entity Mapping

Diagram: Client Library Code Entities and Capabilities
```mermaid
graph LR
    subgraph "Code Entity Space"
        createClient["Client() / createClient()"] --> PhoenixClientClass["PhoenixClient Class"]
        updatePrompt["updatePrompt() / createPrompt()"] --> PromptManagementAPI["PromptManagementAPI"]
        pxi["pxi terminal agent"] --> AgentChatTerminal["AgentChatPanel"]
    end
    
    subgraph "Natural Language Space"
        InitializeSDK["InitializePhoenixSDK"]
        ManagePromptVersions["ManagePromptVersions"]
        InteractiveDebugging["InteractiveDebugging"]
    end
    
    InitializeSDK --> createClient
    ManagePromptVersions --> updatePrompt
    InteractiveDebugging --> pxi
    
    PhoenixClientClass --> "REST v1 Endpoints"
    PromptManagementAPI --> "PATCH /v1/prompts/{prompt_identifier}"
    AgentChatTerminal --> "Phoenix Intelligence (PXI)"
```

Sources: [packages/phoenix-client/src/phoenix/client/client.py:1-50](), [js/packages/phoenix-client/README.md:92-120]()

---

# Page: Python Client (arize-phoenix-client)

# Python Client (arize-phoenix-client)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/phoenix/datasets-and-experiments/how-to-datasets/updating-datasets.mdx](docs/phoenix/datasets-and-experiments/how-to-datasets/updating-datasets.mdx)
- [docs/phoenix/datasets-and-experiments/how-to-experiments/eval-ci-with-pytest.mdx](docs/phoenix/datasets-and-experiments/how-to-experiments/eval-ci-with-pytest.mdx)
- [docs/phoenix/evaluation/integrations/pytest.mdx](docs/phoenix/evaluation/integrations/pytest.mdx)
- [docs/phoenix/evaluation/integrations/vitest-jest.mdx](docs/phoenix/evaluation/integrations/vitest-jest.mdx)
- [docs/phoenix/integrations/evaluation-integrations/harbor.mdx](docs/phoenix/integrations/evaluation-integrations/harbor.mdx)
- [docs/phoenix/sdk-api-reference/python/arize-phoenix-client.mdx](docs/phoenix/sdk-api-reference/python/arize-phoenix-client.mdx)
- [docs/phoenix/sdk-api-reference/typescript/packages/phoenix-client/annotations.mdx](docs/phoenix/sdk-api-reference/typescript/packages/phoenix-client/annotations.mdx)
- [docs/phoenix/sdk-api-reference/typescript/packages/phoenix-client/sessions.mdx](docs/phoenix/sdk-api-reference/typescript/packages/phoenix-client/sessions.mdx)
- [docs/phoenix/sdk-api-reference/typescript/packages/phoenix-client/traces.mdx](docs/phoenix/sdk-api-reference/typescript/packages/phoenix-client/traces.mdx)
- [docs/phoenix/settings/secrets.mdx](docs/phoenix/settings/secrets.mdx)
- [docs/phoenix/tracing/how-to-tracing/feedback-and-annotations/evaluating-phoenix-traces.mdx](docs/phoenix/tracing/how-to-tracing/feedback-and-annotations/evaluating-phoenix-traces.mdx)
- [internal_docs/specs/harbor-phoenix-plugin.md](internal_docs/specs/harbor-phoenix-plugin.md)
- [js/packages/phoenix-client/README.md](js/packages/phoenix-client/README.md)
- [js/packages/phoenix-client/examples/dataset_get_by_name.ts](js/packages/phoenix-client/examples/dataset_get_by_name.ts)
- [js/packages/phoenix-client/examples/get_session_turns.ts](js/packages/phoenix-client/examples/get_session_turns.ts)
- [js/packages/phoenix-client/src/datasets/appendDatasetExamples.ts](js/packages/phoenix-client/src/datasets/appendDatasetExamples.ts)
- [js/packages/phoenix-client/src/datasets/createDataset.ts](js/packages/phoenix-client/src/datasets/createDataset.ts)
- [js/packages/phoenix-client/src/datasets/getDataset.ts](js/packages/phoenix-client/src/datasets/getDataset.ts)
- [js/packages/phoenix-client/src/datasets/getDatasetExamples.ts](js/packages/phoenix-client/src/datasets/getDatasetExamples.ts)
- [js/packages/phoenix-client/src/datasets/getDatasetInfo.ts](js/packages/phoenix-client/src/datasets/getDatasetInfo.ts)
- [js/packages/phoenix-client/src/datasets/getDatasetInfoByName.ts](js/packages/phoenix-client/src/datasets/getDatasetInfoByName.ts)
- [js/packages/phoenix-client/src/experiments/getExperimentInfo.ts](js/packages/phoenix-client/src/experiments/getExperimentInfo.ts)
- [js/packages/phoenix-client/src/experiments/getExperimentRuns.ts](js/packages/phoenix-client/src/experiments/getExperimentRuns.ts)
- [js/packages/phoenix-client/src/projects/getProjects.ts](js/packages/phoenix-client/src/projects/getProjects.ts)
- [js/packages/phoenix-client/src/sessions/getSession.ts](js/packages/phoenix-client/src/sessions/getSession.ts)
- [js/packages/phoenix-client/src/sessions/getSessionTurns.ts](js/packages/phoenix-client/src/sessions/getSessionTurns.ts)
- [js/packages/phoenix-client/src/sessions/index.ts](js/packages/phoenix-client/src/sessions/index.ts)
- [js/packages/phoenix-client/src/sessions/listSessions.ts](js/packages/phoenix-client/src/sessions/listSessions.ts)
- [js/packages/phoenix-client/src/sessions/sessionUtils.ts](js/packages/phoenix-client/src/sessions/sessionUtils.ts)
- [js/packages/phoenix-client/src/spans/getSpanAnnotations.ts](js/packages/phoenix-client/src/spans/getSpanAnnotations.ts)
- [js/packages/phoenix-client/src/spans/getSpans.ts](js/packages/phoenix-client/src/spans/getSpans.ts)
- [js/packages/phoenix-client/src/traces/getTraces.ts](js/packages/phoenix-client/src/traces/getTraces.ts)
- [js/packages/phoenix-client/src/types/datasets.ts](js/packages/phoenix-client/src/types/datasets.ts)
- [js/packages/phoenix-client/src/types/projects.ts](js/packages/phoenix-client/src/types/projects.ts)
- [js/packages/phoenix-client/src/types/sessions.ts](js/packages/phoenix-client/src/types/sessions.ts)
- [js/packages/phoenix-client/test/datasets/appendDatasetExamples.test.ts](js/packages/phoenix-client/test/datasets/appendDatasetExamples.test.ts)
- [js/packages/phoenix-client/test/datasets/createDataset.test.ts](js/packages/phoenix-client/test/datasets/createDataset.test.ts)
- [js/packages/phoenix-client/test/datasets/getDataset.test.ts](js/packages/phoenix-client/test/datasets/getDataset.test.ts)
- [js/packages/phoenix-client/test/experiments/createExperiment.test.ts](js/packages/phoenix-client/test/experiments/createExperiment.test.ts)
- [js/packages/phoenix-client/test/experiments/getExperimentRuns.test.ts](js/packages/phoenix-client/test/experiments/getExperimentRuns.test.ts)
- [js/packages/phoenix-client/test/experiments/listExperiments.test.ts](js/packages/phoenix-client/test/experiments/listExperiments.test.ts)
- [js/packages/phoenix-client/test/experiments/resumeExperiment.test.ts](js/packages/phoenix-client/test/experiments/resumeExperiment.test.ts)
- [js/packages/phoenix-client/test/projects/getProjects.test.ts](js/packages/phoenix-client/test/projects/getProjects.test.ts)
- [js/packages/phoenix-client/test/sessions/getSession.test.ts](js/packages/phoenix-client/test/sessions/getSession.test.ts)
- [js/packages/phoenix-client/test/sessions/getSessionTurns.test.ts](js/packages/phoenix-client/test/sessions/getSessionTurns.test.ts)
- [js/packages/phoenix-client/test/sessions/listSessions.test.ts](js/packages/phoenix-client/test/sessions/listSessions.test.ts)
- [js/packages/phoenix-client/test/spans/getSpans.test.ts](js/packages/phoenix-client/test/spans/getSpans.test.ts)
- [js/packages/phoenix-client/test/traces/getTraces.test.ts](js/packages/phoenix-client/test/traces/getTraces.test.ts)
- [js/packages/phoenix-evals/README.md](js/packages/phoenix-evals/README.md)
- [packages/phoenix-client/README.md](packages/phoenix-client/README.md)
- [packages/phoenix-client/docs/source/api/secrets.rst](packages/phoenix-client/docs/source/api/secrets.rst)
- [packages/phoenix-client/docs/source/index.md](packages/phoenix-client/docs/source/index.md)
- [packages/phoenix-client/examples/sessions/get_session_turns_example.py](packages/phoenix-client/examples/sessions/get_session_turns_example.py)
- [packages/phoenix-client/src/phoenix/client/client.py](packages/phoenix-client/src/phoenix/client/client.py)
- [packages/phoenix-client/src/phoenix/client/harbor/__init__.py](packages/phoenix-client/src/phoenix/client/harbor/__init__.py)
- [packages/phoenix-client/src/phoenix/client/harbor/_adapter.py](packages/phoenix-client/src/phoenix/client/harbor/_adapter.py)
- [packages/phoenix-client/src/phoenix/client/harbor/_agent_metadata.py](packages/phoenix-client/src/phoenix/client/harbor/_agent_metadata.py)
- [packages/phoenix-client/src/phoenix/client/harbor/_errors.py](packages/phoenix-client/src/phoenix/client/harbor/_errors.py)
- [packages/phoenix-client/src/phoenix/client/harbor/_model.py](packages/phoenix-client/src/phoenix/client/harbor/_model.py)
- [packages/phoenix-client/src/phoenix/client/harbor/_naming.py](packages/phoenix-client/src/phoenix/client/harbor/_naming.py)
- [packages/phoenix-client/src/phoenix/client/harbor/_plugin.py](packages/phoenix-client/src/phoenix/client/harbor/_plugin.py)
- [packages/phoenix-client/src/phoenix/client/harbor/_recorder.py](packages/phoenix-client/src/phoenix/client/harbor/_recorder.py)
- [packages/phoenix-client/src/phoenix/client/harbor/_scores.py](packages/phoenix-client/src/phoenix/client/harbor/_scores.py)
- [packages/phoenix-client/src/phoenix/client/harbor/_traces.py](packages/phoenix-client/src/phoenix/client/harbor/_traces.py)
- [packages/phoenix-client/src/phoenix/client/pytest/context.py](packages/phoenix-client/src/phoenix/client/pytest/context.py)
- [packages/phoenix-client/src/phoenix/client/pytest/marker.py](packages/phoenix-client/src/phoenix/client/pytest/marker.py)
- [packages/phoenix-client/src/phoenix/client/pytest/plugin.py](packages/phoenix-client/src/phoenix/client/pytest/plugin.py)
- [packages/phoenix-client/src/phoenix/client/pytest/session.py](packages/phoenix-client/src/phoenix/client/pytest/session.py)
- [packages/phoenix-client/src/phoenix/client/pytest/tracing.py](packages/phoenix-client/src/phoenix/client/pytest/tracing.py)
- [packages/phoenix-client/src/phoenix/client/resources/datasets/__init__.py](packages/phoenix-client/src/phoenix/client/resources/datasets/__init__.py)
- [packages/phoenix-client/src/phoenix/client/resources/secrets/__init__.py](packages/phoenix-client/src/phoenix/client/resources/secrets/__init__.py)
- [packages/phoenix-client/src/phoenix/client/resources/sessions/__init__.py](packages/phoenix-client/src/phoenix/client/resources/sessions/__init__.py)
- [packages/phoenix-client/src/phoenix/client/resources/spans/__init__.py](packages/phoenix-client/src/phoenix/client/resources/spans/__init__.py)
- [packages/phoenix-client/src/phoenix/client/resources/traces/__init__.py](packages/phoenix-client/src/phoenix/client/resources/traces/__init__.py)
- [packages/phoenix-client/src/phoenix/client/utils/annotation_helpers.py](packages/phoenix-client/src/phoenix/client/utils/annotation_helpers.py)
- [packages/phoenix-client/tests/client/harbor/test_adapter.py](packages/phoenix-client/tests/client/harbor/test_adapter.py)
- [packages/phoenix-client/tests/client/harbor/test_harbor_contract.py](packages/phoenix-client/tests/client/harbor/test_harbor_contract.py)
- [packages/phoenix-client/tests/client/harbor/test_plugin.py](packages/phoenix-client/tests/client/harbor/test_plugin.py)
- [packages/phoenix-client/tests/client/harbor/test_recorder.py](packages/phoenix-client/tests/client/harbor/test_recorder.py)
- [packages/phoenix-client/tests/client/harbor/test_scores.py](packages/phoenix-client/tests/client/harbor/test_scores.py)
- [packages/phoenix-client/tests/client/harbor/test_traces.py](packages/phoenix-client/tests/client/harbor/test_traces.py)
- [packages/phoenix-client/tests/client/pytest/test_plugin_integration.py](packages/phoenix-client/tests/client/pytest/test_plugin_integration.py)
- [packages/phoenix-client/tests/client/resources/datasets/test_datasets.py](packages/phoenix-client/tests/client/resources/datasets/test_datasets.py)
- [packages/phoenix-client/tests/client/resources/experiments/test_experiment_urls.py](packages/phoenix-client/tests/client/resources/experiments/test_experiment_urls.py)
- [packages/phoenix-client/tests/client/resources/secrets/__init__.py](packages/phoenix-client/tests/client/resources/secrets/__init__.py)
- [packages/phoenix-client/tests/client/resources/secrets/test_secrets.py](packages/phoenix-client/tests/client/resources/secrets/test_secrets.py)
- [packages/phoenix-client/tests/client/resources/sessions/__init__.py](packages/phoenix-client/tests/client/resources/sessions/__init__.py)
- [packages/phoenix-client/tests/client/resources/sessions/test_sessions.py](packages/phoenix-client/tests/client/resources/sessions/test_sessions.py)
- [packages/phoenix-client/tests/client/resources/spans/test_spans.py](packages/phoenix-client/tests/client/resources/spans/test_spans.py)
- [packages/phoenix-client/tests/client/resources/traces/test_traces.py](packages/phoenix-client/tests/client/resources/traces/test_traces.py)
- [packages/phoenix-client/tests/client/test_client.py](packages/phoenix-client/tests/client/test_client.py)
- [packages/phoenix-client/tests/client/utils/test_annotation_hepers.py](packages/phoenix-client/tests/client/utils/test_annotation_hepers.py)
- [packages/phoenix-evals/README.md](packages/phoenix-evals/README.md)
- [tests/integration/client/test_datasets.py](tests/integration/client/test_datasets.py)
- [tests/integration/client/test_secrets.py](tests/integration/client/test_secrets.py)
- [tests/integration/client/test_spans.py](tests/integration/client/test_spans.py)
- [tests/integration/harbor/run_plugin_e2e.py](tests/integration/harbor/run_plugin_e2e.py)

</details>



## Purpose and scope

`arize-phoenix-client` provides synchronous and asynchronous Python interfaces for accessing Phoenix resources through the server REST API. This page covers client construction, resource APIs for spans, datasets, experiments, sessions, secrets, and prompts, DataFrame-oriented workflows, compatibility checks, and the Harbor contract testing framework and pytest plugin support. [packages/phoenix-client/src/phoenix/client/client.py:20-70](), [packages/phoenix-client/src/phoenix/client/resources/spans/__init__.py:112-116]()

Sources: [packages/phoenix-client/src/phoenix/client/client.py:20-70](), [packages/phoenix-client/src/phoenix/client/resources/spans/__init__.py:112-116]()

---

## Architecture and Client Structure

`Client` and `AsyncClient` wrap `httpx` clients and expose resource handlers as properties. The synchronous client constructs one `ServerVersionGuard` and shares it across its resource objects; `Sessions` also receives the `Spans` resource. The resource layer uses generated API types from `phoenix.client.__generated__.v1` where available. [packages/phoenix-client/src/phoenix/client/client.py:5-15](), [packages/phoenix-client/src/phoenix/client/client.py:20-70](), [packages/phoenix-client/src/phoenix/client/resources/spans/__init__.py:30-42]()

### Client and resource mapping

**Diagram: Client object graph and resource APIs**

```mermaid
graph TD
    Client["Client"] --> HTTP["httpx.Client"]
    AsyncClient["AsyncClient"] --> AsyncHTTP["httpx.AsyncClient"]
    Client --> Spans["Spans"]
    Client --> Traces["Traces"]
    Client --> Sessions["Sessions"]
    Client --> Datasets["Datasets"]
    Client --> Experiments["Experiments"]
    Client --> Prompts["Prompts"]
    Client --> Projects["Projects"]
    Client --> Secrets["Secrets"]
    AsyncClient --> AsyncSpans["AsyncSpans"]
    AsyncClient --> AsyncTraces["AsyncTraces"]
    AsyncClient --> AsyncSessions["AsyncSessions"]
    AsyncClient --> AsyncDatasets["AsyncDatasets"]
    AsyncClient --> AsyncExperiments["AsyncExperiments"]
    AsyncClient --> AsyncPrompts["AsyncPrompts"]
    AsyncClient --> AsyncProjects["AsyncProjects"]
    AsyncClient --> AsyncSecrets["AsyncSecrets"]
    Client --> Guard["ServerVersionGuard"]
    AsyncClient --> AsyncGuard["AsyncServerVersionGuard"]
    Sessions --> Spans
```

The synchronous client’s resource properties are initialized when its HTTP client is assigned. The asynchronous client uses `httpx.AsyncClient`; its resource classes have corresponding asynchronous variants. [packages/phoenix-client/src/phoenix/client/client.py:56-70](), [packages/phoenix-client/src/phoenix/client/client.py:136-170]()

Sources: [packages/phoenix-client/src/phoenix/client/client.py:56-70](), [packages/phoenix-client/src/phoenix/client/client.py:136-170]()

### Natural-language concepts mapped to code entities

**Diagram: "Client resource" terminology to Python entities**

```mermaid
graph LR
    User["Python caller"] --> Entry["Client"]
    Entry --> SpanDomain["Span operations"]
    SpanDomain --> SpanClass["Spans"]
    Entry --> DatasetDomain["Dataset operations"]
    DatasetDomain --> DatasetResource["Datasets"]
    DatasetResource --> DatasetModel["Dataset"]
    Entry --> ExperimentDomain["Experiment operations"]
    ExperimentDomain --> ExperimentResource["Experiments"]
    Entry --> PromptDomain["Prompt operations"]
    PromptDomain --> PromptResource["Prompts"]
    Entry --> SessionDomain["Session operations"]
    SessionDomain --> SessionResource["Sessions"]
    SessionResource --> SpanClass
    Entry --> SecretDomain["Secret operations"]
    SecretDomain --> SecretResource["Secrets"]
    Entry --> TraceDomain["Trace operations"]
    TraceDomain --> TraceResource["Traces"]
```

The resource mapping shown here follows the `Client` initialization and property definitions. `Dataset` is a data wrapper for dataset metadata and examples, distinct from the `Datasets` API handler. [packages/phoenix-client/src/phoenix/client/client.py:63-70](), [packages/phoenix-client/src/phoenix/client/client.py:72-133](), [packages/phoenix-client/src/phoenix/client/resources/datasets/__init__.py:83-105]()

Sources: [packages/phoenix-client/src/phoenix/client/client.py:63-70](), [packages/phoenix-client/src/phoenix/client/client.py:72-133](), [packages/phoenix-client/src/phoenix/client/resources/datasets/__init__.py:83-105]()

---

## Initialization and Configuration

`Client` accepts `base_url`, `api_key`, additional `headers`, or an already-created `httpx.Client`. If no HTTP client is supplied, it resolves a base URL through `get_base_url()` when needed and builds a wrapped HTTP client. The configured default timeout is 10 seconds for connect, write, and pool operations, and 30 seconds for reads. [packages/phoenix-client/src/phoenix/client/client.py:17-17](), [packages/phoenix-client/src/phoenix/client/client.py:20-54]()

`AsyncClient` similarly accepts a base URL, API key, headers, or an existing `httpx.AsyncClient`; when it constructs the client, it uses the same default timeout configuration. [packages/phoenix-client/src/phoenix/client/client.py:136-169]()

| Configuration input | Client behavior |
|---|---|
| `base_url` | Selects the API endpoint; when omitted, the client calls `get_base_url()`. [packages/phoenix-client/src/phoenix/client/client.py:45-49]() |
| `api_key` | Passed into `_update_headers()` when the client creates its own HTTP client. [packages/phoenix-client/src/phoenix/client/client.py:49-52]() |
| `headers` | Passed into `_update_headers()` for a newly constructed client. [packages/phoenix-client/src/phoenix/client/client.py:49-52]() |
| `http_client` | Uses the supplied `httpx.Client` directly rather than constructing one. [packages/phoenix-client/src/phoenix/client/client.py:45-54]() |
| Default timeout | Connect 10s, read 30s, write 10s, pool 10s. [packages/phoenix-client/src/phoenix/client/client.py:17-17]() |

The synchronous client’s `_client` setter initializes the shared server-version guard and resource objects. This lets resource implementations check server capabilities where required. [packages/phoenix-client/src/phoenix/client/client.py:56-70]()

Sources: [packages/phoenix-client/src/phoenix/client/client.py:17-54](), [packages/phoenix-client/src/phoenix/client/client.py:56-70](), [packages/phoenix-client/src/phoenix/client/client.py:136-169]()

---

## Resource APIs

### Spans and annotations

`Spans` exposes methods for retrieving, logging, and managing spans and their annotations. Its API supports list-based and DataFrame-oriented workflows, and it receives an HTTP client plus an optional `ServerVersionGuard`. [packages/phoenix-client/src/phoenix/client/resources/spans/__init__.py:112-116](), [packages/phoenix-client/src/phoenix/client/resources/spans/__init__.py:168-175]()

`get_spans_dataframe()` accepts a `SpanQuery` and filters such as start and end time, project identifier or name, result limit, and root-span selection. The module also defines typed span attributes and serialization helpers for attribute filter values; non-finite float values are rejected, and booleans are JSON-serialized. [packages/phoenix-client/src/phoenix/client/resources/spans/__init__.py:46-83](), [packages/phoenix-client/src/phoenix/client/resources/spans/__init__.py:177-188]()

For annotation DataFrames, helper functions validate and chunk span and document annotation data. The annotation helper module supports IDs in DataFrame columns or index levels, including `span_id`, `trace_id`, `document_position`, and `session_id`. [packages/phoenix-client/src/phoenix/client/resources/spans/__init__.py:13-20](), [packages/phoenix-client/src/phoenix/client/utils/annotation_helpers.py:27-60]()

The integration tests exercise both `Client` and `AsyncClient` for annotation creation and retrieval, including list and DataFrame results. [tests/integration/client/test_spans.py:37-97](), [tests/integration/client/test_spans.py:105-121]()

| Capability | Client API or implementation |
|---|---|
| Query spans as a DataFrame | `Spans.get_spans_dataframe()` accepts a `SpanQuery` and query filters. [packages/phoenix-client/src/phoenix/client/resources/spans/__init__.py:177-188]() |
| Represent annotation kinds | `_AnnotatorKind` includes `LLM`, `CODE`, and `HUMAN`. [packages/phoenix-client/src/phoenix/client/resources/spans/__init__.py:105-109]() |
| Validate annotation DataFrame IDs | `_IdConfig` and related helpers define ID handling and validation. [packages/phoenix-client/src/phoenix/client/utils/annotation_helpers.py:30-60](), [packages/phoenix-client/src/phoenix/client/utils/annotation_helpers.py:151-165]() |
| Test list and DataFrame annotation retrieval | Integration tests verify both response forms and annotation result fields. [tests/integration/client/test_spans.py:92-133]() |

Sources: [packages/phoenix-client/src/phoenix/client/resources/spans/__init__.py:13-24](), [packages/phoenix-client/src/phoenix/client/resources/spans/__init__.py:46-83](), [packages/phoenix-client/src/phoenix/client/resources/spans/__init__.py:112-188](), [packages/phoenix-client/src/phoenix/client/utils/annotation_helpers.py:27-60](), [packages/phoenix-client/src/phoenix/client/utils/annotation_helpers.py:151-165](), [tests/integration/client/test_spans.py:37-133]()

### Datasets and examples

`Datasets` is the client resource for dataset operations. The `Dataset` wrapper combines dataset metadata with the examples data returned for a version. Its properties expose identifiers, name, description, version ID, examples, metadata, timestamps, and example count. It supports iteration, indexing, length queries, and conversion to a pandas DataFrame. [packages/phoenix-client/src/phoenix/client/resources/datasets/__init__.py:83-105](), [packages/phoenix-client/src/phoenix/client/resources/datasets/__init__.py:107-179]()

The upload request type `_InputDatasetExample` is defined manually because compiled request types are not available for the dataset upload route. It requires `input` and `output` mappings and optionally carries metadata, span ID, splits, and an ID. [packages/phoenix-client/src/phoenix/client/resources/datasets/__init__.py:45-58]()

Integration tests cover creating and retrieving a dataset with JSON examples, adding examples, and checking that adding examples produces a new dataset version. They run against both synchronous and asynchronous clients and include generator inputs. [tests/integration/client/test_datasets.py:19-73](), [tests/integration/client/test_datasets.py:75-116]()

| Dataset concept | Python representation |
|---|---|
| Dataset resource handler | `Datasets`, exposed through `Client.datasets`. [packages/phoenix-client/src/phoenix/client/client.py:69-70](), [packages/phoenix-client/src/phoenix/client/client.py:117-124]() |
| Dataset data wrapper | `Dataset`, initialized from dataset information and example data. [packages/phoenix-client/src/phoenix/client/resources/datasets/__init__.py:83-105]() |
| Example record | `_InputDatasetExample`, requiring `input` and `output`. [packages/phoenix-client/src/phoenix/client/resources/datasets/__init__.py:45-58]() |
| Tabular conversion | `Dataset.to_dataframe()` imports pandas on demand and raises an `ImportError` if pandas is unavailable. [packages/phoenix-client/src/phoenix/client/resources/datasets/__init__.py:179-208]() |
| Version behavior | Integration tests assert that appending examples changes `version_id`. [tests/integration/client/test_datasets.py:106-116]() |

Sources: [packages/phoenix-client/src/phoenix/client/resources/datasets/__init__.py:42-80](), [packages/phoenix-client/src/phoenix/client/resources/datasets/__init__.py:83-208](), [tests/integration/client/test_datasets.py:19-73](), [tests/integration/client/test_datasets.py:75-116]()

### Experiments, Prompts, and Secrets

`Client` exposes `Experiments`, `Prompts`, and `Secrets` resource handlers, with asynchronous counterparts exposed by `AsyncClient`. [packages/phoenix-client/src/phoenix/client/client.py:7-13](), [packages/phoenix-client/src/phoenix/client/client.py:63-70](), [packages/phoenix-client/src/phoenix/client/client.py:72-133]()

- **Prompts**: Manages prompt templates, versioning, creation, and retrieval via the prompt resource API. [packages/phoenix-client/src/phoenix/client/client.py:65]()
- **Experiments**: Handles tracking experiment runs, evaluation results, and dataset-driven evaluations. [packages/phoenix-client/src/phoenix/client/client.py:71]()
- **Secrets**: Manages encrypted provider credentials, supporting creation, rotation, and deletion operations. [packages/phoenix-client/src/phoenix/client/client.py:72]()

Sources: [packages/phoenix-client/src/phoenix/client/client.py:7-13](), [packages/phoenix-client/src/phoenix/client/client.py:63-70](), [packages/phoenix-client/src/phoenix/client/client.py:72-133]()

### Sessions and traces

`Sessions` is initialized with the HTTP client, `Spans`, and a server-version guard. Its `get()` method checks the `GET_SESSION` requirement, requests `v1/sessions/{session_id}`, raises for HTTP errors, and returns the response’s `data` value. [packages/phoenix-client/src/phoenix/client/resources/sessions/__init__.py:102-136]()

`list()` requires exactly one of `project_id` and `project_name`, returns an empty list for non-positive limits, and paginates using `next_cursor`. When a filter expression is provided, it checks the corresponding server capability before issuing the request. [packages/phoenix-client/src/phoenix/client/resources/sessions/__init__.py:138-193]()

`SessionTurn` and `SessionTurnIO` are typed experimental structures. A turn corresponds to a trace; its input and output are derived from root-span `input.value` and `output.value` attributes when present. [packages/phoenix-client/src/phoenix/client/resources/sessions/__init__.py:43-83]()

Sources: [packages/phoenix-client/src/phoenix/client/resources/sessions/__init__.py:43-83](), [packages/phoenix-client/src/phoenix/client/resources/sessions/__init__.py:102-193]()

---

## Implementation Details

### Request flow and compatibility guards

Resource handlers hold an HTTP client and, where applicable, a server-version guard. The synchronous client constructs the guard once and passes it into its resource objects. Individual resource methods can require a named capability before making a request; for example, `Sessions.get()` requires `GET_SESSION`, while `Sessions.list()` requires `LIST_PROJECT_SESSIONS` and conditionally requires `LIST_SESSIONS_FILTER_EXPRESSION`. [packages/phoenix-client/src/phoenix/client/client.py:60-70](), [packages/phoenix-client/src/phoenix/client/resources/sessions/__init__.py:102-112](), [packages/phoenix-client/src/phoenix/client/resources/sessions/__init__.py:132-165]()

**Diagram: Resource call path and capability check**

```mermaid
sequenceDiagram
    participant Caller["Python caller"]
    participant Client["Client"]
    participant Resource["Sessions or Spans"]
    participant Guard["ServerVersionGuard"]
    participant HTTP["httpx.Client"]
    participant API["Phoenix API"]

    Caller->>Client: "Select resource property"
    Client->>Resource: "Initialize with HTTP client and guard"
    Caller->>Resource: "Call resource method"
    Resource->>Guard: "require capability when needed"
    Resource->>HTTP: "Send HTTP request"
    HTTP->>API: "REST request"
    API-->>HTTP: "JSON response"
    HTTP-->>Resource: "HTTP response"
    Resource-->>Caller: "Parsed data or HTTP error"
```

For session retrieval, the resource performs the guard check before the request, calls `raise_for_status()`, and extracts `data` from the JSON response. [packages/phoenix-client/src/phoenix/client/resources/sessions/__init__.py:132-136]()

Sources: [packages/phoenix-client/src/phoenix/client/client.py:60-70](), [packages/phoenix-client/src/phoenix/client/resources/sessions/__init__.py:102-112](), [packages/phoenix-client/src/phoenix/client/resources/sessions/__init__.py:132-136]()

### Natural-language operations mapped to request paths

**Diagram: Session operations and concrete API paths**

```mermaid
graph LR
    User["Get a session"] --> GetMethod["Sessions.get"]
    GetMethod --> GetGuard["GET_SESSION"]
    GetGuard --> GetPath["v1/sessions/{session_id}"]
    User2["List project sessions"] --> ListMethod["Sessions.list"]
    ListMethod --> ProjectCheck["project_id XOR project_name"]
    ProjectCheck --> ListGuard["LIST_PROJECT_SESSIONS"]
    ListMethod --> ListPath["v1/projects/{project_identifier}/sessions"]
    ListMethod --> FilterCheck["LIST_SESSIONS_FILTER_EXPRESSION"]
    ListMethod --> Cursor["next_cursor pagination"]
```

The path, project-identifier validation, capability checks, and pagination behavior are implemented in `Sessions.get()` and `Sessions.list()`. [packages/phoenix-client/src/phoenix/client/resources/sessions/__init__.py:114-136](), [packages/phoenix-client/src/phoenix/client/resources/sessions/__init__.py:138-193]()

Sources: [packages/phoenix-client/src/phoenix/client/resources/sessions/__init__.py:114-136](), [packages/phoenix-client/src/phoenix/client/resources/sessions/__init__.py:138-193]()

### DataFrame annotation handling

Annotation helpers define ID configurations for span, trace, document, and session annotations. They can extract identifiers from DataFrame columns or index levels, with configured fallback columns such as `context.span_id` and `context.trace_id`. Validation rejects missing IDs and empty string identifiers; annotation DataFrames are chunked in batches of 100. [packages/phoenix-client/src/phoenix/client/utils/annotation_helpers.py:25-60](), [packages/phoenix-client/src/phoenix/client/utils/annotation_helpers.py:87-148](), [packages/phoenix-client/src/phoenix/client/utils/annotation_helpers.py:151-165]()

Tests verify that missing annotation cells are omitted from serialized results and that invalid document annotation identifiers are rejected before a request is sent. [packages/phoenix-client/tests/client/resources/spans/test_spans.py:37-56](), [packages/phoenix-client/tests/client/resources/spans/test_spans.py:59-97]()

Sources: [packages/phoenix-client/src/phoenix/client/utils/annotation_helpers.py:25-60](), [packages/phoenix-client/src/phoenix/client/utils/annotation_helpers.py:87-165](), [packages/phoenix-client/tests/client/resources/spans/test_spans.py:37-97]()

---

## Harbor Contract Testing Framework and Pytest Plugin

The client package integrates with the Harbor contract testing framework (`harbor>=0.21.0` for Python 3.12+) via specific adapters and recorders (`packages/phoenix-client/src/phoenix/client/harbor/_adapter.py`, `packages/phoenix-client/src/phoenix/client/harbor/_recorder.py`). In addition, the client provides a `pytest` plugin (`packages/phoenix-client/src/phoenix/client/harbor/_plugin.py`) enabling developers to execute evaluations as standard `pytest` test cases and record results directly as Phoenix experiments.

Sources: [requirements/packages/phoenix-client.txt:1-9](), [packages/phoenix-client/src/phoenix/client/harbor/_adapter.py:1-10](), [packages/phoenix-client/src/phoenix/client/harbor/_plugin.py:1-10]()

---

## Testing and verification

The client tests exercise both transport-level behavior and integration with a running Phoenix server. Unit tests use `httpx.MockTransport` to inspect request paths and parameters, validate that invalid annotation input does not trigger a request, and check handling of missing annotation fields. [packages/phoenix-client/tests/client/resources/spans/test_spans.py:37-97](), [packages/phoenix-client/tests/client/resources/spans/test_spans.py:116-133]()

Integration tests parameterize span annotation and dataset workflows over synchronous and asynchronous clients. Dataset tests also cover iterable generators, retrieval by name, and version changes after adding examples. [tests/integration/client/test_spans.py:37-97](), [tests/integration/client/test_datasets.py:19-73](), [tests/integration/client/test_datasets.py:75-116]()

Sources: [packages/phoenix-client/tests/client/resources/spans/test_spans.py:37-97](), [packages/phoenix-client/tests/client/resources/spans/test_spans.py:116-133](), [tests/integration/client/test_spans.py:37-97](), [tests/integration/client/test_datasets.py:19-116]()

---

## References

- Client construction and resource properties: [packages/phoenix-client/src/phoenix/client/client.py:20-70](), [packages/phoenix-client/src/phoenix/client/client.py:72-170]()
- Span resource declarations and DataFrame query entry point: [packages/phoenix-client/src/phoenix/client/resources/spans/__init__.py:30-42](), [packages/phoenix-client/src/phoenix/client/resources/spans/__init__.py:112-188]()
- Dataset wrapper and example input shape: [packages/phoenix-client/src/phoenix/client/resources/datasets/__init__.py:42-58](), [packages/phoenix-client/src/phoenix/client/resources/datasets/__init__.py:83-208]()
- Annotation DataFrame ID handling: [packages/phoenix-client/src/phoenix/client/utils/annotation_helpers.py:25-60](), [packages/phoenix-client/src/phoenix/client/utils/annotation_helpers.py:87-165]()
- Session retrieval and pagination: [packages/phoenix-client/src/phoenix/client/resources/sessions/__init__.py:102-193]()
- Span resource tests: [packages/phoenix-client/tests/client/resources/spans/test_spans.py:37-97](), [tests/integration/client/test_spans.py:37-133]()
- Dataset integration tests: [tests/integration/client/test_datasets.py:19-116]()
- Client package requirements: [requirements/packages/phoenix-client.txt:1-9]()

---

# Page: Python OpenTelemetry (arize-phoenix-otel)

# Python OpenTelemetry (arize-phoenix-otel)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/phoenix/sdk-api-reference/python/arize-phoenix-otel.mdx](docs/phoenix/sdk-api-reference/python/arize-phoenix-otel.mdx)
- [docs/phoenix/tracing/concepts-tracing/otel-openinference/phoenix-otel-helpers.mdx](docs/phoenix/tracing/concepts-tracing/otel-openinference/phoenix-otel-helpers.mdx)
- [docs/snippets/phoenix-auth-note.mdx](docs/snippets/phoenix-auth-note.mdx)
- [docs/snippets/phoenix-client-env-vars.mdx](docs/snippets/phoenix-client-env-vars.mdx)
- [js/packages/phoenix-config/src/envFile.test.ts](js/packages/phoenix-config/src/envFile.test.ts)
- [js/packages/phoenix-config/src/envFileParser.ts](js/packages/phoenix-config/src/envFileParser.ts)
- [packages/phoenix-client/src/phoenix/client/utils/config.py](packages/phoenix-client/src/phoenix/client/utils/config.py)
- [packages/phoenix-client/tests/.gitignore](packages/phoenix-client/tests/.gitignore)
- [packages/phoenix-client/tests/client/resources/experiments/test_get_func_name.py](packages/phoenix-client/tests/client/resources/experiments/test_get_func_name.py)
- [packages/phoenix-client/tests/client/utils/test_config.py](packages/phoenix-client/tests/client/utils/test_config.py)
- [packages/phoenix-client/tests/client/utils/test_endpoint_conformance.py](packages/phoenix-client/tests/client/utils/test_endpoint_conformance.py)
- [packages/phoenix-client/tests/client/utils/test_template_formatters.py](packages/phoenix-client/tests/client/utils/test_template_formatters.py)
- [packages/phoenix-otel/CHANGELOG.md](packages/phoenix-otel/CHANGELOG.md)
- [packages/phoenix-otel/README.md](packages/phoenix-otel/README.md)
- [packages/phoenix-otel/docs/source/index.md](packages/phoenix-otel/docs/source/index.md)
- [packages/phoenix-otel/pyproject.toml](packages/phoenix-otel/pyproject.toml)
- [packages/phoenix-otel/src/phoenix/otel/__init__.py](packages/phoenix-otel/src/phoenix/otel/__init__.py)
- [packages/phoenix-otel/src/phoenix/otel/otel.py](packages/phoenix-otel/src/phoenix/otel/otel.py)
- [packages/phoenix-otel/src/phoenix/otel/settings.py](packages/phoenix-otel/src/phoenix/otel/settings.py)
- [packages/phoenix-otel/tests/test_exports.py](packages/phoenix-otel/tests/test_exports.py)
- [packages/phoenix-otel/tests/test_otel.py](packages/phoenix-otel/tests/test_otel.py)
- [packages/phoenix-otel/tests/test_settings.py](packages/phoenix-otel/tests/test_settings.py)
- [release-please-config.json](release-please-config.json)

</details>



## Purpose and Scope

The `arize-phoenix-otel` package provides a lightweight wrapper around OpenTelemetry primitives with Phoenix-aware defaults [packages/phoenix-otel/README.md:25-25](). It simplifies the configuration of OpenTelemetry tracing for Phoenix users by offering drop-in replacements for standard OpenTelemetry classes and a streamlined registration function (`register`) that handles endpoint and protocol inference, authentication headers, resource attributes, and auto-instrumentation [packages/phoenix-otel/src/phoenix/otel/otel.py:65-77](), [packages/phoenix-otel/README.md:27-36]().

For information about the full Phoenix platform server and UI, see [1. Phoenix Overview](). For REST/GraphQL API access, see [3.1. Python Client (arize-phoenix-client)](). For evaluation frameworks, see [3.3. Python Evaluations (arize-phoenix-evals)]().

Sources: [packages/phoenix-otel/README.md:25-36](), [packages/phoenix-otel/src/phoenix/otel/otel.py:65-77]()

## Package Overview & Dependencies

The `arize-phoenix-otel` package is a standalone Python library versioned independently of the main Phoenix server [packages/phoenix-otel/pyproject.toml:24-24](), [packages/phoenix-otel/README.md:43-43](). It depends on core OpenTelemetry SDK components, OTLP exporters, and OpenInference semantic conventions and instrumentation packages [packages/phoenix-otel/pyproject.toml:25-35]().

**Key Dependencies:**
- `opentelemetry-sdk`: Core OpenTelemetry tracing SDK implementation [packages/phoenix-otel/pyproject.toml:30-30]().
- `opentelemetry-exporter-otlp-proto-http` & `opentelemetry-exporter-otlp`: Exporters for transmitting OTLP spans over HTTP and gRPC [packages/phoenix-otel/pyproject.toml:27-28]().
- `openinference-semantic-conventions` & `openinference-instrumentation`: OpenInference conventions for GenAI observability and auto-instrumentation hooks [packages/phoenix-otel/pyproject.toml:31-32]().

**Supported Python Versions:** Python `>=3.11, <3.16` [packages/phoenix-otel/pyproject.toml:5-5]().

Sources: [packages/phoenix-otel/pyproject.toml:1-35](), [packages/phoenix-otel/README.md:43-43]()

## Module Structure

The package architecture maps Phoenix-specific configuration logic onto standard OpenTelemetry components. It re-exports OpenInference context managers (`using_session`, `using_user`, `suppress_tracing`, etc.) and semantic conventions (`SpanAttributes`, `OpenInferenceSpanKindValues`) alongside Phoenix-native primitives [packages/phoenix-otel/src/phoenix/otel/__init__.py:1-54]().

Title: "arize-phoenix-otel Module Architecture"
```mermaid
graph TB
    subgraph "phoenix.otel package"
        Otel["otel.py"]
        Settings["settings.py"]
        Init["__init__.py"]
    end
    
    subgraph "Code Entities"
        TracerProvider["TracerProvider"]
        HTTPExporter["HTTPSpanExporter"]
        GRPCExporter["GRPCSpanExporter"]
        SimpleProc["SimpleSpanProcessor"]
        BatchProc["BatchSpanProcessor"]
        Register["register()"]
    end
    
    subgraph "OpenTelemetry SDK"
        OTelProvider["opentelemetry.sdk.trace.TracerProvider"]
        OTelHTTP["opentelemetry.exporter.otlp.proto.http.trace_exporter.OTLPSpanExporter"]
        OTelGRPC["opentelemetry.exporter.otlp.proto.grpc.trace_exporter.OTLPSpanExporter"]
        OTelSimple["opentelemetry.sdk.trace.export.SimpleSpanProcessor"]
        OTelBatch["opentelemetry.sdk.trace.export.BatchSpanProcessor"]
    end
    
    Init --> Otel
    Otel --> Settings
    Otel --> TracerProvider
    Otel --> HTTPExporter
    Otel --> GRPCExporter
    Otel --> SimpleProc
    Otel --> BatchProc
    Otel --> Register
    
    TracerProvider -.-> OTelProvider
    HTTPExporter -.-> OTelHTTP
    GRPCExporter -.-> OTelGRPC
    SimpleProc -.-> OTelSimple
    BatchProc -.-> OTelBatch
    
    Register --> TracerProvider
    Register --> HTTPExporter
    Register --> GRPCExporter
```

Sources: [packages/phoenix-otel/src/phoenix/otel/__init__.py:1-54](), [packages/phoenix-otel/src/phoenix/otel/otel.py:10-24]()

## The `register()` Function

The `register()` function is the primary entry point for configuring OpenTelemetry tracing with Phoenix defaults [packages/phoenix-otel/src/phoenix/otel/otel.py:65-77](). It instantiates a Phoenix-aware `TracerProvider`, configures span exporters and processors based on endpoint inference or explicit parameters, handles authentication headers, and optionally applies auto-instrumentation [packages/phoenix-otel/src/phoenix/otel/otel.py:65-161]().

**Function Signature:**
```python
def register(
    *,
    endpoint: Optional[str] = None,
    project_name: Optional[str] = None,
    batch: bool = False,
    set_global_tracer_provider: bool = True,
    headers: Optional[Dict[str, str]] = None,
    protocol: Optional[Literal["http/protobuf", "grpc"]] = None,
    verbose: bool = True,
    auto_instrument: bool = False,
    api_key: Optional[str] = None,
    **kwargs: Any,
) -> _TracerProvider
```

Title: "register() Execution Flow"
```mermaid
graph TB
    Start["register()"]
    ResolveProject["get_env_project_name()"]
    CreateResource["Resource.create(PROJECT_NAME)"]
    ResolveEndpoint["get_env_collector_endpoint()"]
    InferProtocol["OTLPTransportProtocol inference"]
    ResolveAuth["get_env_phoenix_auth_header() / headers"]
    CreateExporter["HTTPSpanExporter or GRPCSpanExporter"]
    CreateProcessor["SimpleSpanProcessor or BatchSpanProcessor"]
    CreateProvider["TracerProvider(resource, processor)"]
    AutoInstrument{"auto_instrument == True?"}
    LoadInstrumentors["_auto_instrument_installed_openinference_libraries()"]
    SetGlobal{"set_global_tracer_provider == True?"}
    RegisterGlobal["trace_api.set_tracer_provider()"]
    PrintDetails{"verbose == True?"}
    LogConfig["Print configuration details"]
    Return["Return TracerProvider"]
    
    Start --> ResolveProject
    ResolveProject --> CreateResource
    CreateResource --> ResolveEndpoint
    ResolveEndpoint --> InferProtocol
    InferProtocol --> ResolveAuth
    ResolveAuth --> CreateExporter
    CreateExporter --> CreateProcessor
    CreateProcessor --> CreateProvider
    CreateProvider --> AutoInstrument
    AutoInstrument -->|Yes| LoadInstrumentors
    AutoInstrument -->|No| SetGlobal
    LoadInstrumentors --> SetGlobal
    SetGlobal -->|Yes| RegisterGlobal
    SetGlobal -->|No| PrintDetails
    RegisterGlobal --> PrintDetails
    PrintDetails -->|Yes| LogConfig
    PrintDetails -->|No| Return
    LogConfig --> Return
```

Sources: [packages/phoenix-otel/src/phoenix/otel/otel.py:65-161]()

## TracerProvider & Drop-in OTel Primitives

The package implements a customized `TracerProvider` subclass that inherits from the OpenInference `TracerProvider` [packages/phoenix-otel/src/phoenix/otel/otel.py:10-21](). It automatically merges project name resource attributes, manages default span processors, and provides helper properties for inspecting configuration details.

Users needing granular control can import drop-in replacements for OpenTelemetry classes:
- `TracerProvider` [packages/phoenix-otel/src/phoenix/otel/__init__.py:35-35]()
- `SimpleSpanProcessor` [packages/phoenix-otel/src/phoenix/otel/__init__.py:36-36]()
- `BatchSpanProcessor` [packages/phoenix-otel/src/phoenix/otel/__init__.py:37-37]()
- `HTTPSpanExporter` [packages/phoenix-otel/src/phoenix/otel/__init__.py:38-38]()
- `GRPCSpanExporter` [packages/phoenix-otel/src/phoenix/otel/__init__.py:39-39]()

Sources: [packages/phoenix-otel/src/phoenix/otel/otel.py:10-24](), [packages/phoenix-otel/src/phoenix/otel/__init__.py:35-39]()

## Endpoint Inference & Protocol Selection

The `OTLPTransportProtocol` enum and endpoint parsing helpers determine whether to export over HTTP (`http/protobuf`) or gRPC (`grpc`) [packages/phoenix-otel/src/phoenix/otel/otel.py:37-63]().

**Protocol Selection Rules:**
1. If an explicit `protocol` argument (`"http/protobuf"` or `"grpc"`) is provided, it is used [packages/docs/phoenix/sdk-api-reference/python/arize-phoenix-otel.mdx:89-91]().
2. Phoenix Cloud URLs or endpoints containing a path (e.g., `/v1/traces`) use HTTP (`HTTPSpanExporter`) [packages/docs/phoenix/sdk-api-reference/python/arize-phoenix-otel.mdx:92-93]().
3. Bare origins with no path (`scheme://host[:port]`) default to gRPC (`GRPCSpanExporter`) targeting `PHOENIX_GRPC_PORT` (default `4317`) [packages/docs/phoenix/sdk-api-reference/python/arize-phoenix-otel.mdx:94-94]().

Title: "Protocol Selection Logic"
```mermaid
graph TD
    Start["Endpoint evaluation"]
    ExplicitProtocol{"protocol specified?"}
    HTTP["Use HTTP/protobuf"]
    GRPC["Use gRPC"]
    Infer["Analyze URL path & scheme"]
    HasPath{"Endpoint has path or /v1/traces?"}
    UseHTTP["HTTPSpanExporter"]
    UseGRPC["GRPCSpanExporter on PHOENIX_GRPC_PORT"]
    
    Start --> ExplicitProtocol
    ExplicitProtocol -->|Yes, http/protobuf| HTTP
    ExplicitProtocol -->|Yes, grpc| GRPC
    ExplicitProtocol -->|No| Infer
    HTTP --> UseHTTP
    GRPC --> UseGRPC
    Infer --> HasPath
    HasPath -->|Yes| UseHTTP
    HasPath -->|No| UseGRPC
```

Sources: [packages/phoenix-otel/src/phoenix/otel/otel.py:37-63](), [packages/docs/phoenix/sdk-api-reference/python/arize-phoenix-otel.mdx:87-97]()

## Settings & `.env.phoenix` Discovery

The `settings.py` module handles environment variable resolution and hierarchical configuration discovery from `.env.phoenix` files [packages/phoenix-otel/src/phoenix/otel/settings.py:1-105]().

### Environment Variables

| Environment Variable | Purpose | Default |
|---------------------|---------|---------|
| `PHOENIX_COLLECTOR_ENDPOINT` | Collector endpoint URL | `None` [packages/phoenix-otel/src/phoenix/otel/settings.py:15-15]() |
| `PHOENIX_PROJECT` / `PHOENIX_PROJECT_NAME` | Project name for traces | `"default"` [packages/phoenix-otel/src/phoenix/otel/settings.py:18-21]() |
| `PHOENIX_API_KEY` | API key for authentication | `None` [packages/phoenix-otel/src/phoenix/otel/settings.py:23-23]() |
| `PHOENIX_CLIENT_HEADERS` | Custom request headers | `None` [packages/phoenix-otel/src/phoenix/otel/settings.py:22-22]() |
| `PHOENIX_GRPC_PORT` | gRPC collector port | `4317` [packages/phoenix-otel/src/phoenix/otel/settings.py:16-16](), [packages/phoenix-otel/src/phoenix/otel/settings.py:31-31]() |
| `PHOENIX_DISCOVER_CONFIG` | Enable/disable `.env.phoenix` discovery | `True` [packages/phoenix-otel/src/phoenix/otel/settings.py:24-26]() |

### Config Discovery Implementation
The SDK walks up parent directories from the current working directory to locate a trusted `.env.phoenix` file owned by the current user [packages/phoenix-otel/src/phoenix/otel/settings.py:84-105](). Process environment variables take precedence over file-based values [packages/phoenix-otel/tests/test_settings.py:121-125]().

Sources: [packages/phoenix-otel/src/phoenix/otel/settings.py:1-105](), [packages/phoenix-otel/tests/test_settings.py:113-164]()

## Auto-Instrumentation Support

When `auto_instrument=True` is passed to `register()`, the package queries Python entry points under the `openinference.instrumentation.instrumentor` group to discover and activate instrumentation for installed AI libraries (e.g., OpenAI, LangChain, LlamaIndex) [packages/phoenix-otel/src/phoenix/otel/otel.py:74-74](), [packages/phoenix-otel/README.md:39-39]().

Title: "Auto-Instrumentation Entry Point Flow"
```mermaid
graph TB
    Start["register(auto_instrument=True)"]
    GetEntryPoints["entry_points(group='openinference.instrumentation.instrumentor')"]
    Iterate["Iterate registered entry points"]
    Load["Load instrumentor class"]
    Instrument["instrumentor.instrument(tracer_provider=tp)"]
    Complete["Auto-instrumentation complete"]
    
    Start --> GetEntryPoints
    GetEntryPoints --> Iterate
    Iterate --> Load
    Load --> Instrument
    Instrument --> Complete
```

Sources: [packages/phoenix-otel/src/phoenix/otel/otel.py:65-77](), [packages/phoenix-otel/README.md:39-86]()

---

# Page: Python Evaluations (arize-phoenix-evals)

# Python Evaluations (arize-phoenix-evals)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/phoenix/datasets-and-experiments/how-to-experiments.mdx](docs/phoenix/datasets-and-experiments/how-to-experiments.mdx)
- [docs/phoenix/datasets-and-experiments/how-to-experiments/how-to-dataset-evaluators.mdx](docs/phoenix/datasets-and-experiments/how-to-experiments/how-to-dataset-evaluators.mdx)
- [docs/phoenix/datasets-and-experiments/how-to-experiments/running-experiments-in-background.mdx](docs/phoenix/datasets-and-experiments/how-to-experiments/running-experiments-in-background.mdx)
- [docs/phoenix/datasets-and-experiments/how-to-experiments/running-experiments.mdx](docs/phoenix/datasets-and-experiments/how-to-experiments/running-experiments.mdx)
- [docs/phoenix/evaluation/how-to-evals/code-evaluators.mdx](docs/phoenix/evaluation/how-to-evals/code-evaluators.mdx)
- [docs/phoenix/evaluation/server-evals/builtin-evaluators.mdx](docs/phoenix/evaluation/server-evals/builtin-evaluators.mdx)
- [docs/phoenix/evaluation/server-evals/input-mapping.mdx](docs/phoenix/evaluation/server-evals/input-mapping.mdx)
- [docs/phoenix/evaluation/server-evals/llm-evaluators.mdx](docs/phoenix/evaluation/server-evals/llm-evaluators.mdx)
- [docs/phoenix/evaluation/server-evals/overview.mdx](docs/phoenix/evaluation/server-evals/overview.mdx)
- [docs/phoenix/release-notes/03-2025/03-20-2025-delete-experiment-from-action-menu.mdx](docs/phoenix/release-notes/03-2025/03-20-2025-delete-experiment-from-action-menu.mdx)
- [docs/phoenix/release-notes/04-2026/04-03-2026-atif-trajectory-upload.mdx](docs/phoenix/release-notes/04-2026/04-03-2026-atif-trajectory-upload.mdx)
- [docs/phoenix/release-notes/04-2026/04-07-2026-phoenix-v14-breaking-changes.mdx](docs/phoenix/release-notes/04-2026/04-07-2026-phoenix-v14-breaking-changes.mdx)
- [docs/phoenix/release-notes/04-2026/04-07-2026-postgresql-read-replica.mdx](docs/phoenix/release-notes/04-2026/04-07-2026-postgresql-read-replica.mdx)
- [docs/phoenix/release-notes/04-2026/04-22-2026-secrets-ui-and-evaluator-trace-id.mdx](docs/phoenix/release-notes/04-2026/04-22-2026-secrets-ui-and-evaluator-trace-id.mdx)
- [docs/phoenix/release-notes/08-2026/08-12-2026-session-filters-rest-api-and-endpoint-config.mdx](docs/phoenix/release-notes/08-2026/08-12-2026-session-filters-rest-api-and-endpoint-config.mdx)
- [js/packages/phoenix-evals/src/llm/createCorrectnessEvaluator.ts](js/packages/phoenix-evals/src/llm/createCorrectnessEvaluator.ts)
- [js/packages/phoenix-evals/src/llm/createToolInvocationEvaluator.ts](js/packages/phoenix-evals/src/llm/createToolInvocationEvaluator.ts)
- [js/packages/phoenix-evals/src/llm/createToolResponseHandlingEvaluator.ts](js/packages/phoenix-evals/src/llm/createToolResponseHandlingEvaluator.ts)
- [packages/phoenix-evals/src/phoenix/evals/__init__.py](packages/phoenix-evals/src/phoenix/evals/__init__.py)
- [packages/phoenix-evals/src/phoenix/evals/evaluators.py](packages/phoenix-evals/src/phoenix/evals/evaluators.py)
- [packages/phoenix-evals/src/phoenix/evals/llm/__init__.py](packages/phoenix-evals/src/phoenix/evals/llm/__init__.py)
- [packages/phoenix-evals/src/phoenix/evals/llm/adapters/__init__.py](packages/phoenix-evals/src/phoenix/evals/llm/adapters/__init__.py)
- [packages/phoenix-evals/src/phoenix/evals/llm/adapters/anthropic/adapter.py](packages/phoenix-evals/src/phoenix/evals/llm/adapters/anthropic/adapter.py)
- [packages/phoenix-evals/src/phoenix/evals/llm/adapters/google/adapter.py](packages/phoenix-evals/src/phoenix/evals/llm/adapters/google/adapter.py)
- [packages/phoenix-evals/src/phoenix/evals/llm/adapters/langchain/adapter.py](packages/phoenix-evals/src/phoenix/evals/llm/adapters/langchain/adapter.py)
- [packages/phoenix-evals/src/phoenix/evals/llm/adapters/litellm/adapter.py](packages/phoenix-evals/src/phoenix/evals/llm/adapters/litellm/adapter.py)
- [packages/phoenix-evals/src/phoenix/evals/llm/adapters/openai/adapter.py](packages/phoenix-evals/src/phoenix/evals/llm/adapters/openai/adapter.py)
- [packages/phoenix-evals/src/phoenix/evals/llm/llm.py](packages/phoenix-evals/src/phoenix/evals/llm/llm.py)
- [packages/phoenix-evals/src/phoenix/evals/llm/prompts.py](packages/phoenix-evals/src/phoenix/evals/llm/prompts.py)
- [packages/phoenix-evals/src/phoenix/evals/llm/registries.py](packages/phoenix-evals/src/phoenix/evals/llm/registries.py)
- [packages/phoenix-evals/src/phoenix/evals/llm/types.py](packages/phoenix-evals/src/phoenix/evals/llm/types.py)
- [packages/phoenix-evals/src/phoenix/evals/llm/wrapper.py](packages/phoenix-evals/src/phoenix/evals/llm/wrapper.py)
- [packages/phoenix-evals/src/phoenix/evals/metrics/completeness.py](packages/phoenix-evals/src/phoenix/evals/metrics/completeness.py)
- [packages/phoenix-evals/src/phoenix/evals/metrics/conciseness.py](packages/phoenix-evals/src/phoenix/evals/metrics/conciseness.py)
- [packages/phoenix-evals/src/phoenix/evals/metrics/correctness.py](packages/phoenix-evals/src/phoenix/evals/metrics/correctness.py)
- [packages/phoenix-evals/src/phoenix/evals/metrics/document_relevance.py](packages/phoenix-evals/src/phoenix/evals/metrics/document_relevance.py)
- [packages/phoenix-evals/src/phoenix/evals/metrics/faithfulness.py](packages/phoenix-evals/src/phoenix/evals/metrics/faithfulness.py)
- [packages/phoenix-evals/src/phoenix/evals/metrics/hallucination.py](packages/phoenix-evals/src/phoenix/evals/metrics/hallucination.py)
- [packages/phoenix-evals/src/phoenix/evals/metrics/pii_detection.py](packages/phoenix-evals/src/phoenix/evals/metrics/pii_detection.py)
- [packages/phoenix-evals/src/phoenix/evals/metrics/refusal.py](packages/phoenix-evals/src/phoenix/evals/metrics/refusal.py)
- [packages/phoenix-evals/src/phoenix/evals/metrics/tool_invocation.py](packages/phoenix-evals/src/phoenix/evals/metrics/tool_invocation.py)
- [packages/phoenix-evals/src/phoenix/evals/metrics/tool_response_handling.py](packages/phoenix-evals/src/phoenix/evals/metrics/tool_response_handling.py)
- [packages/phoenix-evals/src/phoenix/evals/metrics/tool_selection.py](packages/phoenix-evals/src/phoenix/evals/metrics/tool_selection.py)
- [packages/phoenix-evals/src/phoenix/evals/tracing.py](packages/phoenix-evals/src/phoenix/evals/tracing.py)
- [packages/phoenix-evals/src/phoenix/evals/utils.py](packages/phoenix-evals/src/phoenix/evals/utils.py)
- [packages/phoenix-evals/tests/phoenix/evals/llm/adapters/anthropic/test_build_messages.py](packages/phoenix-evals/tests/phoenix/evals/llm/adapters/anthropic/test_build_messages.py)
- [packages/phoenix-evals/tests/phoenix/evals/llm/adapters/google/test_build_content.py](packages/phoenix-evals/tests/phoenix/evals/llm/adapters/google/test_build_content.py)
- [packages/phoenix-evals/tests/phoenix/evals/llm/adapters/google/test_tool_calling.py](packages/phoenix-evals/tests/phoenix/evals/llm/adapters/google/test_tool_calling.py)
- [packages/phoenix-evals/tests/phoenix/evals/llm/adapters/langchain/test_build_prompt.py](packages/phoenix-evals/tests/phoenix/evals/llm/adapters/langchain/test_build_prompt.py)
- [packages/phoenix-evals/tests/phoenix/evals/llm/adapters/litellm/test_adapter.py](packages/phoenix-evals/tests/phoenix/evals/llm/adapters/litellm/test_adapter.py)
- [packages/phoenix-evals/tests/phoenix/evals/llm/adapters/litellm/test_build_messages.py](packages/phoenix-evals/tests/phoenix/evals/llm/adapters/litellm/test_build_messages.py)
- [packages/phoenix-evals/tests/phoenix/evals/llm/adapters/openai/test_build_messages.py](packages/phoenix-evals/tests/phoenix/evals/llm/adapters/openai/test_build_messages.py)
- [packages/phoenix-evals/tests/phoenix/evals/llm/test_llm.py](packages/phoenix-evals/tests/phoenix/evals/llm/test_llm.py)
- [packages/phoenix-evals/tests/phoenix/evals/llm/test_prompts.py](packages/phoenix-evals/tests/phoenix/evals/llm/test_prompts.py)
- [packages/phoenix-evals/tests/phoenix/evals/test_evaluators.py](packages/phoenix-evals/tests/phoenix/evals/test_evaluators.py)
- [packages/phoenix-evals/tests/phoenix/evals/test_imports.py](packages/phoenix-evals/tests/phoenix/evals/test_imports.py)
- [packages/phoenix-evals/tests/phoenix/evals/test_utils.py](packages/phoenix-evals/tests/phoenix/evals/test_utils.py)

</details>



The `arize-phoenix-evals` package is a comprehensive Python evaluation framework designed to enable automatic and customizable evaluation of large language model (LLM) outputs and AI applications. It provides abstractions for defining evaluators, supports multiple LLM providers via adapters, offers a templating system for prompt construction, and includes many pre-built evaluation metrics. The package integrates seamlessly with OpenTelemetry for tracing and performance instrumentation.

**Scope**: This page documents the internal architecture, key abstractions, LLM integration, pre-built metrics, and data flow within the evaluation framework. It focuses on the Python package `arize-phoenix-evals`. For client usage to log and query evaluations, see the Python client documentation [3.1]().

**Package Version**: `3.5.1` [packages/phoenix-evals/src/phoenix/evals/__init__.py:24-24]()

---

## Architecture Overview

The evaluation framework is layered to separate concerns between evaluation abstraction, LLM integration, prompt templating, and execution concurrency.

### Evaluation Data Flow

This diagram shows the flow of data from input datasets and prompts through the evaluation layers and finally to scored outputs, bridging the natural language space with code entities.

Title: Evaluation Data Flow
```mermaid
graph TB
    subgraph "Natural_Language_&_Data_Space"
        InputDF["pandas.DataFrame"]
        PromptText["Natural Language Prompt"]
    end
    
    subgraph "Evaluator_Layer"
        Evaluator["Evaluator (ABSTRACT)"]
        LLMEvaluator["LLMEvaluator"]
        ClassEval["ClassificationEvaluator"]
    end
    
    subgraph "LLM_Abstraction_Space"
        LLM_Wrapper["LLM (Unified Wrapper)"]
        Adapter["BaseLLMAdapter"]
        OpenAIAdapter["OpenAIAdapter"]
        LiteLLMAdapter["LiteLLMAdapter"]
        LangChainAdapter["LangChainModelAdapter"]
    end
    
    subgraph "Execution_&_Tracing"
        AsyncExecutor["AsyncExecutor"]
        TraceDecorator["@trace decorator"]
    end
    
    InputDF --> Evaluator
    PromptText --> LLMEvaluator
    LLMEvaluator --> LLM_Wrapper
    LLM_Wrapper --> Adapter
    Adapter --> OpenAIAdapter
    Adapter --> LiteLLMAdapter
    Adapter --> LangChainAdapter
    LLMEvaluator --> AsyncExecutor
    LLM_Wrapper --> TraceDecorator
    ClassEval --> Score["Score"]
```

**Sources**:  
- [packages/phoenix-evals/src/phoenix/evals/evaluators.py:1-212]()  
- [packages/phoenix-evals/src/phoenix/evals/llm/llm.py:1-100]()  

---

## Core Abstractions

### Evaluator Base Class

The `Evaluator` abstract base class defines the protocol for evaluation logic. Subclasses implement specific evaluation methods — either with LLM prompts or code.

| Class                  | Role                                       | Reference                                       |
|------------------------|--------------------------------------------|------------------------------------------------|
| `Evaluator`            | Base abstract class for all evaluators.   | [packages/phoenix-evals/src/phoenix/evals/evaluators.py:328-330]()                      |
| `LLMEvaluator`         | Uses an LLM + prompt template for eval.   | [packages/phoenix-evals/src/phoenix/evals/evaluators.py:535-537]()                      |
| `ClassificationEvaluator` | Extends `LLMEvaluator` for categorical classification tasks (labels). | [packages/phoenix-evals/src/phoenix/evals/evaluators.py:738-740]()  |

Key capabilities include:

- **Input Mapping**: Evaluators accept arbitrary complex input dicts and use JSONPath or callable mappings to remap input fields to template variables or code params via `remap_eval_input` [packages/phoenix-evals/src/phoenix/evals/utils.py:175-187]().

- **Variable Binding**: The `bind_evaluator` utility produces a new evaluator instance with some template variables partially applied for reusability [packages/phoenix-evals/src/phoenix/evals/evaluators.py:1260-1262]().

- **Async Support**: Evaluators provide both synchronous `evaluate()` and asynchronous `async_evaluate()` interfaces, facilitating batch evaluation at scale [packages/phoenix-evals/src/phoenix/evals/evaluators.py:382-384]().

### Score Model

`Score` encapsulates evaluation results including numeric, categorical label, explanatory text, and metadata.

```python
@dataclass(frozen=True, init=False)
class Score:
    name: Optional[str] = None
    score: Optional[Union[float, int]] = None
    label: Optional[str] = None
    explanation: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    kind: Optional[KindType] = None
    direction: DirectionType = "maximize"
```

- Useful for representing accuracy scores, label classifications, boolean checks, or detailed explanations.
- Includes a `to_dict()` method that excludes `None` values for clean serialization [packages/phoenix-evals/src/phoenix/evals/evaluators.py:284-304]().

**Sources**: [packages/phoenix-evals/src/phoenix/evals/evaluators.py:158-216]()

---

## LLM Provider Support & Adapters

`LLM` is a unified wrapper class providing a consistent API for multiple LLM providers. It handles client instantiation, synchronous and asynchronous calls, and schema-driven object generation.

### Provider Registry and Adapters

The architecture supports multiple provider adapters through a registry system.

Title: Provider Adapter Hierarchy
```mermaid
graph LR
    subgraph "Code_Entity_Space"
        LLM["LLM class"]
        subgraph "Adapters"
            OAI["OpenAIAdapter"]
            LIT["LiteLLMAdapter"]
            LC["LangChainModelAdapter"]
        end
    end

    LLM --> OAI
    LLM --> LIT
    LLM --> LC
```

- `OpenAIAdapter`: Manages OpenAI and Azure OpenAI clients and API interaction [packages/phoenix-evals/src/phoenix/evals/llm/adapters/openai/adapter.py:61-61]().
- `LiteLLMAdapter`: Wraps the LiteLLM client, enabling access to 100+ models/providers with capability probing [packages/phoenix-evals/src/phoenix/evals/llm/adapters/litellm/adapter.py:68-68]().
- `LangChainModelAdapter`: Adapts LangChain chat models, using their `invoke` or `predict` methods, including structured outputs and tool calls [packages/phoenix-evals/src/phoenix/evals/llm/adapters/langchain/adapter.py:63-63]().

This system supports dynamic adapter registration and enables seamless switching between providers or concurrent multi-provider evaluation.

**Sources**:  
- [packages/phoenix-evals/src/phoenix/evals/llm/adapters/openai/adapter.py:45-61]()  
- [packages/phoenix-evals/src/phoenix/evals/llm/adapters/litellm/adapter.py:38-68]()  
- [packages/phoenix-evals/src/phoenix/evals/llm/adapters/langchain/adapter.py:47-63]()  

### Execution & Concurrency

Efficient evaluation involves managing concurrency and asynchronous execution:

- **AsyncExecutor**: Uses an asynchronous execution pattern to batch and dispatch evaluation jobs, supporting high-throughput evaluation scenarios.

- **SyncExecutor**: Provides synchronous wrappers around async execution or runs tasks directly when event loops are absent.

**Sources**:
- [packages/phoenix-evals/src/phoenix/evals/evaluators.py:30-31]()

---

## Built-in Metrics

The framework provides several pre-built evaluation metrics accessible as reusable evaluator instances or factory functions focused on common quality criteria.

| Evaluator                  | Purpose                                             | Reference                       |
|----------------------------|-----------------------------------------------------|--------------------------------|
| `FaithfulnessEvaluator`    | Checks if responses are factually consistent with data. | [packages/phoenix-evals/src/phoenix/evals/metrics/faithfulness.py:1]()  |
| `CorrectnessEvaluator`     | Checks correctness of outputs given references.      | [packages/phoenix-evals/src/phoenix/evals/metrics/correctness.py:1]()   |
| `DocumentRelevanceEvaluator` | Measures relevance of documents to queries.          | [packages/phoenix-evals/src/phoenix/evals/metrics/document_relevance.py:1]() |
| `ToolSelectionEvaluator`   | Validates whether correct tools were chosen in a pipeline. | [packages/phoenix-evals/src/phoenix/evals/metrics/tool_selection.py:1]() |
| `HallucinationEvaluator`   | Detects if the LLM output contains information not supported by the conversation. | [packages/phoenix-evals/src/phoenix/evals/metrics/hallucination.py:14-17]() |
| `ConcisenessEvaluator`     | Evaluates if the LLM response is brief and to the point. | [packages/phoenix-evals/src/phoenix/evals/metrics/conciseness.py:1]() |
| `RefusalEvaluator`         | Detects if the LLM refuses to answer a query.        | [packages/phoenix-evals/src/phoenix/evals/metrics/refusal.py:1]() |

Many use `ClassificationEvaluator` under the hood with curated prompt templates and choices for classification tasks (e.g., `HallucinationEvaluator` [packages/phoenix-evals/src/phoenix/evals/metrics/hallucination.py:14-104]()).

**Sources**: [packages/phoenix-evals/src/phoenix/evals/metrics/hallucination.py:1-104]()

---

## Templating and Data Handling

### Prompt Templates

Phoenix uses an extensible prompt templating system to support flexible input composition:

- `PromptTemplate` manages structured prompt construction, supports variable substitution, and can handle multiple message roles (`user`, `assistant`, `system`, `developer`) [packages/phoenix-evals/src/phoenix/evals/llm/prompts.py:34-68]().

- `SmartString`, a Pydantic type, ensures non-string fields like dicts/lists are JSON serialized for insertion into prompt templates, preserving semantic correctness [packages/phoenix-evals/src/phoenix/evals/evaluators.py:59-89]().

### Evaluation Execution Functions

Functions for batch evaluation of datasets:

| Function                | Description                                      | Reference               |
|-------------------------|------------------------------------------------|------------------------|
| `evaluate_dataframe`    | Runs synchronous batch evaluation on a DataFrame, returning a DataFrame of Scores. | [packages/phoenix-evals/src/phoenix/evals/evaluators.py:19]()   |
| `async_evaluate_dataframe` | Runs asynchronous batch evaluation with concurrency controls. | [packages/phoenix-evals/src/phoenix/evals/evaluators.py:15]()   |

They simplify the typical input/output pattern for automated benchmarking and evaluation for entire datasets.

**Sources**:  
- [packages/phoenix-evals/src/phoenix/evals/evaluators.py:1-35]()  
- [packages/phoenix-evals/src/phoenix/evals/llm/prompts.py:34-68]()  

---

## Tracing and Instrumentation

The evaluation framework integrates rich OpenTelemetry tracing instrumentation to track evaluation operations end-to-end.

- Decorator `@trace` wraps key evaluation methods to create spans [packages/phoenix-evals/src/phoenix/evals/tracing.py:1-35]().

- Evaluator spans capture:
  - Input remapped data serialized as JSON (`remapped_eval_input` attribute) [packages/phoenix-evals/src/phoenix/evals/evaluators.py:115-117]().
  - Metadata such as `evaluator.kind`, evaluator class name [packages/phoenix-evals/src/phoenix/evals/evaluators.py:105-112]().
  - Output list of `Score` objects serialized to JSON [packages/phoenix-evals/src/phoenix/evals/evaluators.py:120-122]().

This allows detailed visibility into evaluation performance, failures, request latencies, and trace correlation with model APIs.

**Sources**:  
- [packages/phoenix-evals/src/phoenix/evals/tracing.py:1-35]()  
- [packages/phoenix-evals/src/phoenix/evals/evaluators.py:93-124]()  

---

# Summary

The `arize-phoenix-evals` Python package offers a modular, extensible framework for evaluation of LLM outputs and AI system behavior. It provides:

- Abstract and concrete evaluators for LLM-based and code-driven metrics.
- A unified LLM interface supporting multiple providers via adapters (`OpenAIAdapter`, `LiteLLMAdapter`, `LangChainModelAdapter`).
- Pre-built prompt templates and metrics for common evaluation tasks.
- Concurrency and execution engines.
- OpenTelemetry instrumentation for monitoring and observability.

---

**Sources**:
- [packages/phoenix-evals/src/phoenix/evals/__init__.py:1-58]()
- [packages/phoenix-evals/src/phoenix/evals/evaluators.py:1-212]()
- [packages/phoenix-evals/src/phoenix/evals/llm/adapters/openai/adapter.py:1-70]()
- [packages/phoenix-evals/src/phoenix/evals/llm/adapters/litellm/adapter.py:1-75]()
- [packages/phoenix-evals/src/phoenix/evals/llm/adapters/langchain/adapter.py:1-75]()
- [packages/phoenix-evals/src/phoenix/evals/metrics/hallucination.py:1-104]()
- [packages/phoenix-evals/src/phoenix/evals/utils.py:1-187]()
- [packages/phoenix-evals/src/phoenix/evals/tracing.py:1-35]()

---

# Page: TypeScript Client

# TypeScript Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/phoenix/sdk-api-reference/typescript/arizeai-phoenix-client.mdx](docs/phoenix/sdk-api-reference/typescript/arizeai-phoenix-client.mdx)
- [docs/phoenix/sdk-api-reference/typescript/packages/phoenix-client/datasets.mdx](docs/phoenix/sdk-api-reference/typescript/packages/phoenix-client/datasets.mdx)
- [docs/phoenix/sdk-api-reference/typescript/packages/phoenix-client/overview.mdx](docs/phoenix/sdk-api-reference/typescript/packages/phoenix-client/overview.mdx)
- [docs/phoenix/sdk-api-reference/typescript/packages/phoenix-otel/overview.mdx](docs/phoenix/sdk-api-reference/typescript/packages/phoenix-otel/overview.mdx)
- [js/examples/notebooks/deno_datasets_and_experiments_quickstart.ipynb](js/examples/notebooks/deno_datasets_and_experiments_quickstart.ipynb)
- [js/examples/notebooks/phoenix_prompts_cross_sdk_tutorial.ipynb](js/examples/notebooks/phoenix_prompts_cross_sdk_tutorial.ipynb)
- [js/examples/notebooks/phoenix_prompts_openai_tutorial.ipynb](js/examples/notebooks/phoenix_prompts_openai_tutorial.ipynb)
- [js/examples/notebooks/phoenix_prompts_vercel_ai_sdk.ipynb](js/examples/notebooks/phoenix_prompts_vercel_ai_sdk.ipynb)
- [js/packages/phoenix-client/examples/apply_prompt_vercel.ts](js/packages/phoenix-client/examples/apply_prompt_vercel.ts)
- [js/packages/phoenix-client/examples/dataset_and_experiments_quickstart.ts](js/packages/phoenix-client/examples/dataset_and_experiments_quickstart.ts)
- [js/packages/phoenix-client/examples/evaluate_experiment.ts](js/packages/phoenix-client/examples/evaluate_experiment.ts)
- [js/packages/phoenix-client/examples/resume_experiment.ts](js/packages/phoenix-client/examples/resume_experiment.ts)
- [js/packages/phoenix-client/src/constants/serverRequirements.ts](js/packages/phoenix-client/src/constants/serverRequirements.ts)
- [js/packages/phoenix-client/src/datasets/createDatasetLabel.ts](js/packages/phoenix-client/src/datasets/createDatasetLabel.ts)
- [js/packages/phoenix-client/src/datasets/datasetLabelAssignments.ts](js/packages/phoenix-client/src/datasets/datasetLabelAssignments.ts)
- [js/packages/phoenix-client/src/datasets/datasetLabelTypes.ts](js/packages/phoenix-client/src/datasets/datasetLabelTypes.ts)
- [js/packages/phoenix-client/src/datasets/deleteDatasetLabel.ts](js/packages/phoenix-client/src/datasets/deleteDatasetLabel.ts)
- [js/packages/phoenix-client/src/datasets/getDatasetLabel.ts](js/packages/phoenix-client/src/datasets/getDatasetLabel.ts)
- [js/packages/phoenix-client/src/datasets/index.ts](js/packages/phoenix-client/src/datasets/index.ts)
- [js/packages/phoenix-client/src/prompts/sdks/constants.ts](js/packages/phoenix-client/src/prompts/sdks/constants.ts)
- [js/packages/phoenix-client/src/prompts/sdks/toAI.ts](js/packages/phoenix-client/src/prompts/sdks/toAI.ts)
- [js/packages/phoenix-client/src/prompts/sdks/toSDK.ts](js/packages/phoenix-client/src/prompts/sdks/toSDK.ts)
- [js/packages/phoenix-client/src/prompts/sdks/types.ts](js/packages/phoenix-client/src/prompts/sdks/types.ts)
- [js/packages/phoenix-client/src/schemas/llm/constants.ts](js/packages/phoenix-client/src/schemas/llm/constants.ts)
- [js/packages/phoenix-client/src/schemas/llm/converters.ts](js/packages/phoenix-client/src/schemas/llm/converters.ts)
- [js/packages/phoenix-client/src/schemas/llm/openai/converters.ts](js/packages/phoenix-client/src/schemas/llm/openai/converters.ts)
- [js/packages/phoenix-client/src/schemas/llm/types.ts](js/packages/phoenix-client/src/schemas/llm/types.ts)
- [js/packages/phoenix-client/src/schemas/llm/utils.ts](js/packages/phoenix-client/src/schemas/llm/utils.ts)
- [js/packages/phoenix-client/src/schemas/llm/vercel/messagePartSchemas.ts](js/packages/phoenix-client/src/schemas/llm/vercel/messagePartSchemas.ts)
- [js/packages/phoenix-client/src/schemas/llm/vercel/toolSchemas.ts](js/packages/phoenix-client/src/schemas/llm/vercel/toolSchemas.ts)
- [js/packages/phoenix-client/test/entryPoints.test.ts](js/packages/phoenix-client/test/entryPoints.test.ts)
- [js/packages/phoenix-client/test/prompts/sdks/toAI.test.ts](js/packages/phoenix-client/test/prompts/sdks/toAI.test.ts)
- [js/packages/phoenix-client/test/prompts/sdks/toAnthropic.test.ts](js/packages/phoenix-client/test/prompts/sdks/toAnthropic.test.ts)
- [js/packages/phoenix-client/test/prompts/sdks/toolInputs.test.ts](js/packages/phoenix-client/test/prompts/sdks/toolInputs.test.ts)
- [js/packages/phoenix-evals/examples/classification_gemini_example.ts](js/packages/phoenix-evals/examples/classification_gemini_example.ts)
- [js/packages/phoenix-evals/examples/classifier_example.ts](js/packages/phoenix-evals/examples/classifier_example.ts)
- [js/packages/phoenix-evals/src/llm/ClassificationEvaluator.ts](js/packages/phoenix-evals/src/llm/ClassificationEvaluator.ts)
- [js/packages/phoenix-evals/src/llm/LLMEvaluator.ts](js/packages/phoenix-evals/src/llm/LLMEvaluator.ts)
- [js/packages/phoenix-evals/src/llm/createClassificationEvaluator.ts](js/packages/phoenix-evals/src/llm/createClassificationEvaluator.ts)
- [js/packages/phoenix-evals/src/llm/createClassifierFn.ts](js/packages/phoenix-evals/src/llm/createClassifierFn.ts)
- [js/packages/phoenix-evals/src/llm/createHallucinationEvaluator.ts](js/packages/phoenix-evals/src/llm/createHallucinationEvaluator.ts)
- [js/packages/phoenix-evals/src/llm/generateClassification.ts](js/packages/phoenix-evals/src/llm/generateClassification.ts)
- [js/packages/phoenix-evals/src/template/applyTemplate.ts](js/packages/phoenix-evals/src/template/applyTemplate.ts)
- [js/packages/phoenix-evals/src/template/createTemplateVariablesProxy.ts](js/packages/phoenix-evals/src/template/createTemplateVariablesProxy.ts)
- [js/packages/phoenix-evals/src/template/getTemplateVariables.ts](js/packages/phoenix-evals/src/template/getTemplateVariables.ts)
- [js/packages/phoenix-evals/src/types/evals.ts](js/packages/phoenix-evals/src/types/evals.ts)
- [js/packages/phoenix-evals/src/types/templating.ts](js/packages/phoenix-evals/src/types/templating.ts)
- [js/packages/phoenix-evals/test/llm/createHallucinationEvaluator.test.ts](js/packages/phoenix-evals/test/llm/createHallucinationEvaluator.test.ts)
- [js/packages/phoenix-evals/test/template/applyTemplate.test.ts](js/packages/phoenix-evals/test/template/applyTemplate.test.ts)
- [js/packages/phoenix-evals/test/template/createTemplateVariablesProxy.test.ts](js/packages/phoenix-evals/test/template/createTemplateVariablesProxy.test.ts)
- [js/packages/phoenix-otel/README.md](js/packages/phoenix-otel/README.md)
- [js/packages/phoenix-otel/src/createNoOpProvider.ts](js/packages/phoenix-otel/src/createNoOpProvider.ts)
- [js/packages/phoenix-otel/src/index.ts](js/packages/phoenix-otel/src/index.ts)
- [js/packages/phoenix-otel/src/lazyOpenInferenceSpanProcessor.ts](js/packages/phoenix-otel/src/lazyOpenInferenceSpanProcessor.ts)
- [js/packages/phoenix-otel/src/register.ts](js/packages/phoenix-otel/src/register.ts)
- [js/packages/phoenix-otel/test/lazyOpenInferenceSpanProcessor.test.ts](js/packages/phoenix-otel/test/lazyOpenInferenceSpanProcessor.test.ts)
- [js/packages/phoenix-otel/test/openinference.test.ts](js/packages/phoenix-otel/test/openinference.test.ts)
- [js/packages/phoenix-otel/test/register.test.ts](js/packages/phoenix-otel/test/register.test.ts)
- [packages/phoenix-client/src/phoenix/client/constants/server_requirements.py](packages/phoenix-client/src/phoenix/client/constants/server_requirements.py)
- [packages/phoenix-client/src/phoenix/client/resources/prompts/__init__.py](packages/phoenix-client/src/phoenix/client/resources/prompts/__init__.py)
- [packages/phoenix-client/tests/client/resources/prompts/test_prompts.py](packages/phoenix-client/tests/client/resources/prompts/test_prompts.py)

</details>



## 1. Overview & Scope

The `@arizeai/phoenix-client` package serves as the core TypeScript SDK for interacting with the Phoenix REST and GraphQL APIs. It provides programmatic access to resource APIs (datasets, experiments, spans, sessions, traces, prompts, and projects), robust type safety via OpenAPI definitions and Zod schemas, server-version gating, and SDK converters that transform Phoenix prompt versions into OpenAI and Vercel AI SDK request payloads. 

Additionally, this page covers the accompanying configuration package (`@arizeai/phoenix-config`) and the TypeScript evaluations framework (`@arizeai/phoenix-evals`), which delivers LLM-backed evaluators, prompt templates, and evaluation pipelines directly within TypeScript environments.

Sources: [js/packages/phoenix-client/package.json:1-167](), [js/packages/phoenix-client/src/client.ts:40-180](), [js/packages/phoenix-otel/README.md:24-35]()

---

## 2. Package Structure & Monorepo Layout

The TypeScript client and its satellite packages are structured around specific domain boundaries under the `js/packages/` monorepo directory. Each submodule re-exports its exports cleanly from package entry points.

| Package / Area | Location | Role |
|---|---|---|
| Core Client | `js/packages/phoenix-client/src/client.ts` | `createClient`, base URL/header resolution, server version validation |
| Datasets | `js/packages/phoenix-client/src/datasets/` | Dataset creation, retrieval, example appending, and dataset labels |
| Experiments | `js/packages/phoenix-client/src/experiments/` | `runExperiment`, `resumeExperiment`, `resumeEvaluation`, concurrent queuing |
| Prompts | `js/packages/phoenix-client/src/prompts/` | Prompt CRUD, tagging, and `toSDK` cross-SDK converters |
| Spans / Traces / Sessions | `js/packages/phoenix-client/src/spans/`, `traces/`, `sessions/` | Resource-specific search, listing, and annotations |
| Configuration | `js/packages/phoenix-config/` | Environment variable parsing, discovery, and endpoint normalization |
| Evaluations | `js/packages/phoenix-evals/` | LLM evaluators, classification utilities, templates, and execution runners |
| OpenTelemetry | `js/packages/phoenix-otel/` | Tracing wrapper, `register()`, and OpenInference integrations |

### Module Dependency Diagram

```mermaid
graph TB
    Index["js/packages/phoenix-client/src/index.ts"]
    Client["js/packages/phoenix-client/src/client.ts"]
    Datasets["js/packages/phoenix-client/src/datasets/"]
    Experiments["js/packages/phoenix-client/src/experiments/runExperiment.ts"]
    Prompts["js/packages/phoenix-client/src/prompts/sdks/toSDK.ts"]
    ConfigPkg["js/packages/phoenix-config"]
    EvalsPkg["js/packages/phoenix-evals"]
    OtelPkg["js/packages/phoenix-otel"]

    Index --> Client
    Index --> Datasets
    Index --> Experiments
    Index --> Prompts
    Client --> ConfigPkg
    Experiments --> OtelPkg
    Experiments --> Datasets
    EvalsPkg --> OtelPkg
```

Sources: [js/packages/phoenix-client/src/index.ts:1-20](), [js/packages/phoenix-client/package.json:81-100](), [js/packages/phoenix-otel/src/register.ts:1-60]()

---

## 3. Client Initialization, Configuration & `phoenix-config`

`createClient(options?)` returns a configured `PhoenixClient` instance whose methods utilize `openapi-fetch` against `/v1/...` API routes. 

### Configuration & `phoenix-config`

Configuration resolution relies on `@arizeai/phoenix-config`, which handles environment variable parsing (such as `PHOENIX_ENDPOINT`, `PHOENIX_COLLECTOR_ENDPOINT`, and `PHOENIX_API_KEY`), `.env.phoenix` dotenv discovery files walking up the filesystem tree, and credential group pairing.

| Option | Environment Variable | Default | Description |
|---|---|---|---|
| `baseUrl` | `PHOENIX_ENDPOINT` / `PHOENIX_COLLECTOR_ENDPOINT` | `http://localhost:6006` | Base Phoenix server URL |
| `apiKey` | `PHOENIX_API_KEY` | `undefined` | Bearer token for authenticated environments |
| `projectName` | `PHOENIX_PROJECT` | `undefined` | Default project context for traces and logs |

### Server Version Gating

Version-gated capabilities are enforced via constants defined in `src/constants/serverRequirements.ts`. Functions such as `ensureServerCapability` inspect the server version retrieved from response headers or `/arize_phoenix_version` to prevent incompatible calls.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Client as "PhoenixClient"
    participant Guard as "ServerVersionGuard"
    participant Server as "Phoenix REST API"

    App->>Client: "client.GET('/v1/sessions/{id}')"
    Client->>Guard: "ensureServerCapability(GET_SESSION)"
    Guard->>Server: "Check x-phoenix-server-version"
    Server-->>Guard: "Version [13, 8, 0]"
    Guard-->>Client: "Pass or throw VersionError"
    Client->>Server: "Execute REST request"
```

Sources: [js/packages/phoenix-client/src/constants/serverRequirements.ts:1-76](), [docs/phoenix/sdk-api-reference/typescript/packages/phoenix-client/overview.mdx:54-133]()

---

## 4. Resource APIs

The TypeScript client exposes granular submodules for managing core Phoenix entities.

### Datasets and Experiments
Datasets support versioning, creation with initial examples, and appending new records. Experiments orchestrated via `runExperiment` tie dataset splits to task executions and automated evaluators, recording metrics back to Phoenix via `POST /v1/datasets/{dataset_id}/experiments`. Resume workflows (`resumeExperiment`, `resumeEvaluation`) utilize concurrent channel queues (`src/utils/channel.ts`) to process incomplete runs.

### Spans, Traces, and Sessions
Resource modules under `src/spans/`, `src/traces/`, and `src/sessions/` provide typed wrappers for searching, filtering, and annotating execution traces. Server requirements ensure filtering expressions and query parameters match server capabilities (e.g., `LIST_SESSIONS_FILTER_EXPRESSION` requires server version `[20, 12, 0]`).

### Prompt Management
The prompt resource API handles fetching latest or tagged prompt versions, creating new versions, and managing prompt version metadata and tags.

Sources: [js/packages/phoenix-client/src/datasets/createDataset.ts:1-40](), [js/packages/phoenix-client/src/experiments/runExperiment.ts:64-232](), [js/packages/phoenix-client/src/constants/serverRequirements.ts:1-125]()

---

## 5. Type Safety & Validation

Type safety across the client is established through two primary mechanisms:
1. **OpenAPI-Driven REST Client**: `@arizeai/phoenix-client` embeds generated OpenAPI types (`src/__generated__/api/v1.ts`), ensuring all route parameters, query strings, request bodies, and response schemas are strictly typed via `openapi-fetch`.
2. **Zod Runtime Validation**: Input payloads, datasets, prompt configurations, and tool schemas are validated at runtime using `zod` schemas located in `src/schemas/`.

Sources: [docs/phoenix/sdk-api-reference/typescript/packages/phoenix-client/overview.mdx:134-162](), [js/packages/phoenix-client/package.json:40-70]()

---

## 6. SDK Converters (OpenAI & Vercel AI SDK)

Phoenix prompt versions can be seamlessly converted into native model provider payloads using `toSDK({ sdk, prompt, variables })`.

- **OpenAI Converter**: Transforms Phoenix prompt templates and message arrays into chat completion parameters compatible with `openai.chat.completions.create`.
- **Vercel AI SDK Converter (`toAI`)**: Converts Phoenix prompt versions into `CoreMessage` arrays and translates tool definitions into Zod-backed input schemas for validation during execution.

```mermaid
graph LR
    PhoenixPrompt["PromptVersion"] --> ToSDK["toSDK()"]
    ToSDK -->|sdk: openai| OpenAIConv["converters.ts"]
    ToSDK -->|sdk: ai| VercelConv["toAI.ts"]
    OpenAIConv --> OpenAIParams["ChatCompletionCreateParams"]
    VercelConv --> VercelParams["CoreMessage[] + Tools"]
```

Sources: [js/packages/phoenix-client/src/prompts/sdks/toSDK.ts:1-60](), [js/packages/phoenix-client/src/prompts/sdks/toAI.ts:1-40](), [js/packages/phoenix-client/src/schemas/llm/converters.ts:1-80]()

---

## 7. TypeScript Evaluations Package (`@arizeai/phoenix-evals`)

The `@arizeai/phoenix-evals` package provides a robust evaluation framework for TypeScript applications. It supplies built-in LLM evaluators (such as hallucination and faithfulness detectors), classification evaluators, prompt template engines, and object mapping helpers.

### Core Evaluation Components

| Component | Role | File / Module |
|---|---|---|
| `EvaluatorInterface` | Base interface defining `evaluate(args)` and metadata (`name`, `kind`, `optimizationDirection`) | `src/types/evals.ts` |
| `createClassificationEvaluator` | Factory for generating classification-based evaluators using decision models or language models | `src/llm/createClassificationEvaluator.ts` |
| `createHallucinationEvaluator` | Evaluator detecting unsupported claims relative to conversation histories | `src/llm/createHallucinationEvaluator.ts` |
| Template Engine | Interpolates variables into prompt templates (`applyTemplate`, `getTemplateVariables`) | `src/template/applyTemplate.ts` |

```mermaid
graph TD
    EvalArgs["CreateClassificationEvaluatorArgs"] --> ClassEval["createClassificationEvaluator()"]
    ClassEval --> LLMCall["LanguageModel / DecisionModel"]
    LLMCall --> EvalResult["EvaluationResult (score, label, explanation)"]
```

Sources: [js/packages/phoenix-evals/src/types/evals.ts:1-180](), [js/packages/phoenix-evals/src/llm/createHallucinationEvaluator.ts:1-81](), [js/packages/phoenix-evals/src/llm/createClassificationEvaluator.ts:1-10]()

---

## 8. Tracing Integration & Natural Language to Code Entity Mapping

Tracing in TypeScript applications is handled by `@arizeai/phoenix-otel`, which configures OpenTelemetry tracer providers, exports spans via OTLP, and re-exports OpenInference core helpers (`traceChain`, `traceAgent`, `withSpan`).

### Natural Language to Code Entity Space

| Natural Language Concept | Code Entity / Symbol | Package |
|---|---|---|
| Dataset & Examples | `getDataset`, `createDataset` | `@arizeai/phoenix-client/datasets` |
| Experiment Orchestration | `runExperiment`, `resumeExperiment` | `@arizeai/phoenix-client/experiments` |
| Prompt Conversion | `toSDK` | `@arizeai/phoenix-client/prompts` |
| LLM Hallucination Eval | `createHallucinationEvaluator` | `@arizeai/phoenix-evals` |
| Telemetry Registration | `register()` | `@arizeai/phoenix-otel` |

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_Dataset["Dataset Management"]
        NL_Experiment["Experiment Runner"]
        NL_Eval["Hallucination Evaluator"]
        NL_Tracing["OpenTelemetry Tracing"]
    end

    subgraph "Code Entity Space"
        CE_Dataset["getDataset() in datasets/"]
        CE_Experiment["runExperiment() in experiments/"]
        CE_Eval["createHallucinationEvaluator() in evals/"]
        CE_Tracing["register() in phoenix-otel/register.ts"]
    end

    NL_Dataset --> CE_Dataset
    NL_Experiment --> CE_Experiment
    NL_Eval --> CE_Eval
    NL_Tracing --> CE_Tracing
```

Sources: [js/packages/phoenix-client/src/datasets/getDataset.ts:1-29](), [js/packages/phoenix-client/src/experiments/runExperiment.ts:64-100](), [js/packages/phoenix-evals/src/llm/createHallucinationEvaluator.ts:62-81](), [js/packages/phoenix-otel/src/register.ts:35-70]()

---

# Page: Command Line Interface (CLI)

# Command Line Interface (CLI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/phoenix/sdk-api-reference/typescript/arizeai-phoenix-cli.mdx](docs/phoenix/sdk-api-reference/typescript/arizeai-phoenix-cli.mdx)
- [js/app/src/components/agent/LoadSkillReferenceToolDetails.tsx](js/app/src/components/agent/LoadSkillReferenceToolDetails.tsx)
- [js/app/src/components/agent/__tests__/toolIconConfig.test.ts](js/app/src/components/agent/__tests__/toolIconConfig.test.ts)
- [js/app/src/components/agent/toolIconConfig.ts](js/app/src/components/agent/toolIconConfig.ts)
- [js/packages/phoenix-cli/README.md](js/packages/phoenix-cli/README.md)
- [js/packages/phoenix-cli/src/banner.ts](js/packages/phoenix-cli/src/banner.ts)
- [js/packages/phoenix-cli/src/cli.ts](js/packages/phoenix-cli/src/cli.ts)
- [js/packages/phoenix-cli/src/commands/auth.ts](js/packages/phoenix-cli/src/commands/auth.ts)
- [js/packages/phoenix-cli/src/commands/dataset.ts](js/packages/phoenix-cli/src/commands/dataset.ts)
- [js/packages/phoenix-cli/src/commands/datasetVersions.ts](js/packages/phoenix-cli/src/commands/datasetVersions.ts)
- [js/packages/phoenix-cli/src/commands/experiment.ts](js/packages/phoenix-cli/src/commands/experiment.ts)
- [js/packages/phoenix-cli/src/commands/formatDatasetVersions.ts](js/packages/phoenix-cli/src/commands/formatDatasetVersions.ts)
- [js/packages/phoenix-cli/src/commands/formatNoteMutation.ts](js/packages/phoenix-cli/src/commands/formatNoteMutation.ts)
- [js/packages/phoenix-cli/src/commands/formatPromptVersions.ts](js/packages/phoenix-cli/src/commands/formatPromptVersions.ts)
- [js/packages/phoenix-cli/src/commands/formatSpans.ts](js/packages/phoenix-cli/src/commands/formatSpans.ts)
- [js/packages/phoenix-cli/src/commands/formatTraces.ts](js/packages/phoenix-cli/src/commands/formatTraces.ts)
- [js/packages/phoenix-cli/src/commands/index.ts](js/packages/phoenix-cli/src/commands/index.ts)
- [js/packages/phoenix-cli/src/commands/project.ts](js/packages/phoenix-cli/src/commands/project.ts)
- [js/packages/phoenix-cli/src/commands/prompt.ts](js/packages/phoenix-cli/src/commands/prompt.ts)
- [js/packages/phoenix-cli/src/commands/promptVersions.ts](js/packages/phoenix-cli/src/commands/promptVersions.ts)
- [js/packages/phoenix-cli/src/commands/self.ts](js/packages/phoenix-cli/src/commands/self.ts)
- [js/packages/phoenix-cli/src/commands/session.ts](js/packages/phoenix-cli/src/commands/session.ts)
- [js/packages/phoenix-cli/src/commands/span.ts](js/packages/phoenix-cli/src/commands/span.ts)
- [js/packages/phoenix-cli/src/commands/trace.ts](js/packages/phoenix-cli/src/commands/trace.ts)
- [js/packages/phoenix-cli/src/config.ts](js/packages/phoenix-cli/src/config.ts)
- [js/packages/phoenix-cli/src/oauth.ts](js/packages/phoenix-cli/src/oauth.ts)
- [js/packages/phoenix-cli/src/pxi/App.tsx](js/packages/phoenix-cli/src/pxi/App.tsx)
- [js/packages/phoenix-cli/src/pxi/commands.ts](js/packages/phoenix-cli/src/pxi/commands.ts)
- [js/packages/phoenix-cli/src/pxi/draftEditor.ts](js/packages/phoenix-cli/src/pxi/draftEditor.ts)
- [js/packages/phoenix-cli/src/pxi/options.ts](js/packages/phoenix-cli/src/pxi/options.ts)
- [js/packages/phoenix-cli/src/pxi/tokenUsage.ts](js/packages/phoenix-cli/src/pxi/tokenUsage.ts)
- [js/packages/phoenix-cli/src/pxi/toolPresentation.ts](js/packages/phoenix-cli/src/pxi/toolPresentation.ts)
- [js/packages/phoenix-cli/src/pxi/toolProgress.ts](js/packages/phoenix-cli/src/pxi/toolProgress.ts)
- [js/packages/phoenix-cli/src/setup/deps/oauthLogin.ts](js/packages/phoenix-cli/src/setup/deps/oauthLogin.ts)
- [js/packages/phoenix-cli/src/trace.ts](js/packages/phoenix-cli/src/trace.ts)
- [js/packages/phoenix-cli/test/auth.test.ts](js/packages/phoenix-cli/test/auth.test.ts)
- [js/packages/phoenix-cli/test/banner.test.ts](js/packages/phoenix-cli/test/banner.test.ts)
- [js/packages/phoenix-cli/test/cli.test.ts](js/packages/phoenix-cli/test/cli.test.ts)
- [js/packages/phoenix-cli/test/config.test.ts](js/packages/phoenix-cli/test/config.test.ts)
- [js/packages/phoenix-cli/test/datasetVersionsCommand.test.ts](js/packages/phoenix-cli/test/datasetVersionsCommand.test.ts)
- [js/packages/phoenix-cli/test/notes.test.ts](js/packages/phoenix-cli/test/notes.test.ts)
- [js/packages/phoenix-cli/test/output.test.ts](js/packages/phoenix-cli/test/output.test.ts)
- [js/packages/phoenix-cli/test/promptVersionsCommand.test.ts](js/packages/phoenix-cli/test/promptVersionsCommand.test.ts)
- [js/packages/phoenix-cli/test/pxiApp.test.tsx](js/packages/phoenix-cli/test/pxiApp.test.tsx)
- [js/packages/phoenix-cli/test/pxiCommands.test.ts](js/packages/phoenix-cli/test/pxiCommands.test.ts)
- [js/packages/phoenix-cli/test/pxiOptions.test.ts](js/packages/phoenix-cli/test/pxiOptions.test.ts)
- [js/packages/phoenix-cli/test/pxiTokenUsage.test.ts](js/packages/phoenix-cli/test/pxiTokenUsage.test.ts)
- [js/packages/phoenix-cli/test/pxiToolPresentation.test.ts](js/packages/phoenix-cli/test/pxiToolPresentation.test.ts)
- [js/packages/phoenix-client/test/endpointConformance.test.ts](js/packages/phoenix-client/test/endpointConformance.test.ts)
- [js/packages/phoenix-client/test/experiments/tracing.test.ts](js/packages/phoenix-client/test/experiments/tracing.test.ts)
- [js/packages/phoenix-config/src/endpointConformance.test.ts](js/packages/phoenix-config/src/endpointConformance.test.ts)
- [js/packages/phoenix-otel/test/config.test.ts](js/packages/phoenix-otel/test/config.test.ts)
- [js/packages/phoenix-otel/test/endpointConformance.test.ts](js/packages/phoenix-otel/test/endpointConformance.test.ts)
- [plugins/codex/arize-phoenix/skills/phoenix-cli/SKILL.md](plugins/codex/arize-phoenix/skills/phoenix-cli/SKILL.md)
- [skills/phoenix-cli/SKILL.md](skills/phoenix-cli/SKILL.md)
- [skills/phoenix-tracing/references/instrumentation-manual-python.md](skills/phoenix-tracing/references/instrumentation-manual-python.md)
- [skills/phoenix-tracing/references/projects-typescript.md](skills/phoenix-tracing/references/projects-typescript.md)

</details>



The Phoenix CLI (`@arizeai/phoenix-cli`) is a Node.js-based command-line tool designed for interacting with Phoenix servers [js/packages/phoenix-cli/README.md:1-26](). It provides a terminal interface (`px`) for managing Phoenix resources such as projects, traces, spans, datasets, experiments, prompts, and annotations, alongside an interactive terminal agent (`pxi`) [js/packages/phoenix-cli/README.md:25-26](), [js/packages/phoenix-cli/src/cli.ts:33-64](), [.agents/skills/phoenix-cli/SKILL.md:1-10](). The tool is implemented in TypeScript using the `commander` package for argument parsing and integrates closely with `@arizeai/phoenix-client` for API communication [js/packages/phoenix-cli/src/cli.ts:3-24]().

Sources: [js/packages/phoenix-cli/README.md:1-26](), [js/packages/phoenix-cli/src/cli.ts:3-64](), [.agents/skills/phoenix-cli/SKILL.md:1-10]()

---

## Installation and Configuration

### Installation

The CLI is distributed via npm and exposes the `px` executable [js/packages/phoenix-cli/README.md:27-36](), [docs/phoenix/sdk-api-reference/typescript/arizeai-phoenix-cli.mdx:30-40]():

```bash
npm install -g @arizeai/phoenix-cli
# Or run transiently:
npx @arizeai/phoenix-cli
```
Sources: [js/packages/phoenix-cli/README.md:27-36](), [docs/phoenix/sdk-api-reference/typescript/arizeai-phoenix-cli.mdx:30-40]()

### Configuration

Connection parameters are resolved according to a strict precedence order: CLI flags, process environment variables, active profile settings, the nearest `.env.phoenix` file, and built-in defaults [js/packages/phoenix-cli/README.md:61-67]().

| Variable | Description |
| :--- | :--- |
| `PHOENIX_ENDPOINT` | Phoenix base URL (canonical) [js/packages/phoenix-cli/README.md:50]() |
| `PHOENIX_COLLECTOR_ENDPOINT` | Trace export base URL; used by `px` if `PHOENIX_ENDPOINT` is unset [js/packages/phoenix-cli/README.md:51]() |
| `PHOENIX_HOST` | Legacy fallback for the base URL [js/packages/phoenix-cli/README.md:52]() |
| `PHOENIX_PROJECT` | Project name or ID (canonical) [js/packages/phoenix-cli/README.md:53]() |
| `PHOENIX_PROJECT_NAME` | Project name or ID (alias) [js/packages/phoenix-cli/README.md:54]() |
| `PHOENIX_API_KEY` | API key for authentication [js/packages/phoenix-cli/README.md:55]() |
| `PHOENIX_CLIENT_HEADERS` | Custom headers as a JSON string [js/packages/phoenix-cli/README.md:56]() |
| `PHOENIX_CLI_DANGEROUSLY_ENABLE_DELETES` | Must be set to `true` to enable resource deletion commands [js/packages/phoenix-cli/README.md:57]() |

Sources: [js/packages/phoenix-cli/README.md:48-67]()

### Profiles

Profiles allow users to persist connection configurations (endpoint, project, API keys, headers) under names like `prod` or `staging` [js/packages/phoenix-cli/README.md:69-81](). Settings are stored in a local settings file validated against a published JSON schema [js/packages/phoenix-cli/README.md:85-97]().

```bash
px profile create prod --endpoint https://phoenix.example.com --project main --activate
px profile list
px profile use prod
px profile edit prod
```
Sources: [js/packages/phoenix-cli/README.md:69-104](), [docs/phoenix/sdk-api-reference/typescript/arizeai-phoenix-cli.mdx:74-171]()

---

## Interactive PXI Terminal Agent

**PXI** (Phoenix Intelligence) is an interactive terminal chat interface invoked via `pxi` [js/packages/phoenix-cli/README.md:119-128](). It connects to the same backend server-side agent as the web UI, allowing users to investigate failing traces, run tools, and iterate on prompts [js/packages/phoenix-cli/README.md:121-124](). `pxi` requires a Phoenix server version **20.0.0 or newer** [js/packages/phoenix-cli/README.md:131-133]().

The interface is built using `ink` (React for CLIs) [js/packages/phoenix-cli/src/pxi/App.tsx:2-3](). It manages conversation state, handles busy or stale session errors via polling (`SESSION_POLL_INTERVAL_MS`), supports streaming responses, and renders inline tool progress indicators [js/packages/phoenix-cli/src/pxi/App.tsx:56-60,138-152](). Slash commands such as `/help`, `/clear`, `/new`, `/temporary`, `/sessions`, `/model`, `/compact`, and `/exit` allow context manipulation directly from the terminal prompt [js/packages/phoenix-cli/README.md:135-138]().

Sources: [js/packages/phoenix-cli/README.md:119-139](), [js/packages/phoenix-cli/src/pxi/App.tsx:1-194]()

---

## Architecture and Command Dispatch

The CLI is structured around a modular command hierarchy created by `createProgram()` in `js/packages/phoenix-cli/src/cli.ts` [js/packages/phoenix-cli/src/cli.ts:33-65](). It registers individual subcommand modules corresponding to discrete resources (`trace`, `span`, `dataset`, `experiment`, `prompt`, `project`, `session`, `auth`, `profile`, `setup`) [js/packages/phoenix-cli/src/cli.ts:44-62]().

### Component Overview Diagram

```mermaid
graph TD
    subgraph "CLI Layer [js/packages/phoenix-cli/src/cli.ts]"
        Main["main() [js/packages/phoenix-cli/src/cli.ts:100-130]"]
        Program["createProgram() [js/packages/phoenix-cli/src/cli.ts:35-65]"]
        PXI["PxiApp [js/packages/phoenix-cli/src/pxi/App.tsx:56-60]"]
        Commands["Command Handlers [js/packages/phoenix-cli/src/commands/index.ts]"]
    end

    subgraph "Client SDK"
        PhoenixClient["PhoenixClient API Wrapper [@arizeai/phoenix-client]"]
    end

    subgraph "Phoenix Server"
        RESTAPI["REST API Endpoints (/v1/*)"]
        AgentAPI["Agent Sessions API (/v1/agent_sessions)"]
    end

    Main --> Program
    Program --> Commands
    Program --> PXI
    Commands --> PhoenixClient
    PhoenixClient --> RESTAPI
    PXI --> AgentAPI
```
Sources: [js/packages/phoenix-cli/src/cli.ts:33-65](), [js/packages/phoenix-cli/src/commands/index.ts:1-19](), [js/packages/phoenix-cli/src/pxi/App.tsx:56-60]()

---

## Command Reference

The CLI exposes resource subcommands adhering to RESTful action patterns:

- **Traces & Spans**: `px trace list`, `px trace get <id>`, `px trace annotate <id>`, `px trace add-note <id>`, `px trace delete <id>`, `px span list`, `px span annotate <id>`, `px span add-note <id>`, `px span delete <id>` [skills/phoenix-cli/SKILL.md:24-34]()
- **Sessions**: `px session list`, `px session get <id>`, `px session annotate <id>`, `px session add-note <id>`, `px session delete <id>` [skills/phoenix-cli/SKILL.md:35-39]()
- **Datasets & Experiments**: `px dataset list`, `px dataset get <name>`, `px dataset delete <id>`, `px experiment list`, `px experiment get <id>`, `px experiment delete <id>` [skills/phoenix-cli/SKILL.md:41-47]()
- **Prompts & Projects**: `px prompt list`, `px prompt get <id>`, `px prompt delete <id>`, `px project list`, `px project get <name>`, `px project delete <id>` [skills/phoenix-cli/SKILL.md:48-54]()
- **Annotation Configs**: `px annotation-config list|get|create|update|delete` [skills/phoenix-cli/SKILL.md:55-59]()
- **Auth & Profiles**: `px auth login|logout|status`, `px profile list|show|create|use|edit|delete` [skills/phoenix-cli/SKILL.md:60-68]()
- **Setup & Utilities**: `px setup`, `px setup mcp`, `px api graphql <query>`, `px docs fetch`, `px self update` [skills/phoenix-cli/SKILL.md:69-72]()

Sources: [skills/phoenix-cli/SKILL.md:14-73]()

---

## Implementation Details

### Setup and Instrumentation Scaffolding
The `px setup` command automates onboarding by writing a gitignored `.env.phoenix` file (mode `0600`) and configuring project endpoints [skills/phoenix-cli/SKILL.md:97-111](). When invoked with `--instrument` and an agent specification (such as `--agent claude`), it interacts with coding agents to inject OpenTelemetry instrumentation into application code and verify incoming traces via the Phoenix API [skills/phoenix-cli/SKILL.md:114-132]().

### Safety Guards on Deletes
All destructive operations (`delete` subcommands) are gated by the `PHOENIX_CLI_DANGEROUSLY_ENABLE_DELETES=true` environment variable [skills/phoenix-cli/SKILL.md:75-79](). When enabled, commands prompt for interactive confirmation unless `-y` / `--yes` is supplied [skills/phoenix-cli/SKILL.md:75-79]().

### Qualitative Coding Workflows
The CLI supports qualitative analysis workflows ("Open Coding" and "Axial Coding") against traces, spans, and sessions:
- **Open Coding**: Captures free-form notes stored in local sidecar files (`.px/coding/<sanitized-identifier>.jsonl`) [references/open-coding.md:1-67]().
- **Axial Coding**: Aggregates open observations into structured taxonomies recorded in sidecar files (`.px/coding/<sanitized-identifier>-axial.jsonl`) [references/axial-coding.md:1-17]().

Sources: [skills/phoenix-cli/SKILL.md:75-79](), [references/open-coding.md:1-89](), [references/axial-coding.md:1-95]()

---

## Bridging Natural Language to Code Entities

### CLI Command Dispatch Flow

```mermaid
graph TD
    NaturalLanguage["User: 'px dataset list'"] --> MainFunc["main() [js/packages/phoenix-cli/src/cli.ts:100-130]"]
    MainFunc --> CreateProg["createProgram() [js/packages/phoenix-cli/src/cli.ts:35-65]"]
    CreateProg --> DatasetCmd["createDatasetCommand() [js/packages/phoenix-cli/src/commands/dataset.ts]"]
    DatasetCmd --> ListRoute["REST Route: GET /v1/datasets"]
    ListRoute --> PhoenixClient["PhoenixClient [@arizeai/phoenix-client]"]
```
Sources: [js/packages/phoenix-cli/src/cli.ts:35-130](), [js/packages/phoenix-cli/src/commands/dataset.ts:1-20]()

### PXI Agent Interaction Flow

```mermaid
graph TD
    UserQuery["User Input: '/model' or prompt"] --> PxiApp["PxiApp [js/packages/phoenix-cli/src/pxi/App.tsx:56-60]"]
    PxiApp --> ChatClient["createPxiChatClient() [js/packages/phoenix-cli/src/pxi/client.ts:6-12]"]
    ChatClient --> ServerRoute["REST Endpoint: /v1/agent_sessions"]
    ServerRoute --> AgentBackend["pydantic-ai Agent Engine"]
    AgentBackend --> StreamResponse["SSE Stream"]
    StreamResponse --> PxiApp
    PxiApp --> InkTerminal["Ink Terminal Output"]
```
Sources: [js/packages/phoenix-cli/src/pxi/App.tsx:56-60](), [js/packages/phoenix-cli/src/pxi/client.ts:6-12]()

---

### Sources
- [.agents/skills/phoenix-cli/SKILL.md:1-170]()
- [.agents/skills/phoenix-cli/references/axial-coding.md:1-95]()
- [.agents/skills/phoenix-cli/references/open-coding.md:1-89]()
- [docs/phoenix/sdk-api-reference/typescript/arizeai-phoenix-cli.mdx:1-171]()
- [js/packages/phoenix-cli/README.md:1-139]()
- [js/packages/phoenix-cli/src/cli.ts:33-130]()
- [js/packages/phoenix-cli/src/commands/dataset.ts:1-20]()
- [js/packages/phoenix-cli/src/commands/index.ts:1-19]()
- [js/packages/phoenix-cli/src/pxi/App.tsx:56-152]()
- [js/packages/phoenix-cli/src/pxi/client.ts:6-12]()
- [skills/phoenix-cli/SKILL.md:1-73]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/harbor/jobs/trail-benchmark-dev-no-code-mode.yaml](evals/harbor/jobs/trail-benchmark-dev-no-code-mode.yaml)
- [js/app/src/agent/uiOperations/operations/spans.ts](js/app/src/agent/uiOperations/operations/spans.ts)
- [js/app/src/pages/project/__generated__/TracesTableQuery.graphql.ts](js/app/src/pages/project/__generated__/TracesTableQuery.graphql.ts)
- [src/phoenix/server/agents/capabilities/phoenix_mcp.py](src/phoenix/server/agents/capabilities/phoenix_mcp.py)
- [src/phoenix/server/agents/capabilities/tools/internal/bash.py](src/phoenix/server/agents/capabilities/tools/internal/bash.py)
- [src/phoenix/server/agents/prompts/skills/phoenix-graphql/SKILL.md](src/phoenix/server/agents/prompts/skills/phoenix-graphql/SKILL.md)
- [src/phoenix/server/agents/prompts/skills/phoenix-graphql/references/annotations.md](src/phoenix/server/agents/prompts/skills/phoenix-graphql/references/annotations.md)
- [src/phoenix/server/agents/prompts/skills/phoenix-graphql/references/project-spans-traces.md](src/phoenix/server/agents/prompts/skills/phoenix-graphql/references/project-spans-traces.md)
- [src/phoenix/server/agents/prompts/static/base/BASE_INSTRUCTIONS.xml](src/phoenix/server/agents/prompts/static/base/BASE_INSTRUCTIONS.xml)
- [src/phoenix/server/agents/prompts/tools/PHOENIX_MCP_TOOL_INSTRUCTIONS.xml.j2](src/phoenix/server/agents/prompts/tools/PHOENIX_MCP_TOOL_INSTRUCTIONS.xml.j2)
- [src/phoenix/server/api/graphql_execute.py](src/phoenix/server/api/graphql_execute.py)
- [src/phoenix/server/mcp/graphql/__init__.py](src/phoenix/server/mcp/graphql/__init__.py)
- [src/phoenix/server/mcp/graphql/output.py](src/phoenix/server/mcp/graphql/output.py)
- [src/phoenix/server/mcp/graphql/tools.py](src/phoenix/server/mcp/graphql/tools.py)
- [src/phoenix/server/mcp/skills/__init__.py](src/phoenix/server/mcp/skills/__init__.py)
- [src/phoenix/server/mcp/sql/allowlist.py](src/phoenix/server/mcp/sql/allowlist.py)
- [src/phoenix/server/mcp/sql/execute.py](src/phoenix/server/mcp/sql/execute.py)
- [src/phoenix/server/mcp/sql/parse.py](src/phoenix/server/mcp/sql/parse.py)
- [src/phoenix/server/mcp/sql/rewrite.py](src/phoenix/server/mcp/sql/rewrite.py)
- [src/phoenix/server/mcp/sql/tools.py](src/phoenix/server/mcp/sql/tools.py)
- [src/phoenix/server/mcp_server.py](src/phoenix/server/mcp_server.py)
- [tests/integration/auth/test_mcp.py](tests/integration/auth/test_mcp.py)
- [tests/unit/server/agents/capabilities/test_phoenix_mcp.py](tests/unit/server/agents/capabilities/test_phoenix_mcp.py)
- [tests/unit/server/agents/capabilities/tools/internal/test_bash.py](tests/unit/server/agents/capabilities/tools/internal/test_bash.py)
- [tests/unit/server/agents/prompts/test_static_prompts.py](tests/unit/server/agents/prompts/test_static_prompts.py)
- [tests/unit/server/mcp/sql/admission_corpus.py](tests/unit/server/mcp/sql/admission_corpus.py)
- [tests/unit/server/mcp/sql/conftest.py](tests/unit/server/mcp/sql/conftest.py)
- [tests/unit/server/mcp/sql/test_ddl.py](tests/unit/server/mcp/sql/test_ddl.py)
- [tests/unit/server/mcp/sql/test_execute.py](tests/unit/server/mcp/sql/test_execute.py)
- [tests/unit/server/mcp/sql/test_liveness.py](tests/unit/server/mcp/sql/test_liveness.py)
- [tests/unit/server/mcp/sql/test_node_coverage.py](tests/unit/server/mcp/sql/test_node_coverage.py)
- [tests/unit/server/mcp/sql/test_parse.py](tests/unit/server/mcp/sql/test_parse.py)
- [tests/unit/server/mcp/sql/test_rewrite.py](tests/unit/server/mcp/sql/test_rewrite.py)
- [tests/unit/server/mcp/test_skills.py](tests/unit/server/mcp/test_skills.py)
- [tests/unit/server/test_app_mcp_mount.py](tests/unit/server/test_app_mcp_mount.py)
- [tests/unit/server/test_mcp_sql_tools.py](tests/unit/server/test_mcp_sql_tools.py)

</details>



## Purpose and Scope

The Model Context Protocol (MCP) server implementation in Phoenix enables AI coding assistants and agents to query, inspect, and interact with Phoenix backends securely. Phoenix provides two primary MCP integration surfaces: a standalone TypeScript/JavaScript package (`@arizeai/phoenix-mcp`) communicating via stdio [js/packages/phoenix-mcp/README.md:29-45](), and an in-process Python FastMCP server mounted at `/mcp` on the FastAPI application [src/phoenix/server/mcp_server.py:1-8](), [src/phoenix/server/mcp_server.py:82-87](). 

This page focuses on the backend server architecture, mounted `/mcp` ASGI endpoint, available tools, skill integration, and the sandboxed SQL query tool pipeline (comprising parsing, rewriting, allowlisting, and secure execution).

Sources: [js/packages/phoenix-mcp/README.md:29-45](), [js/packages/phoenix-mcp/src/index.ts:1-18](), [src/phoenix/server/mcp_server.py:1-8](), [src/phoenix/server/mcp_server.py:82-87]()

---

## Mounted `/mcp` Server & Architecture

The backend MCP server is built using the `FastMCP` framework and mounted at `MCP_MOUNT_PATH` (`/mcp`) via `create_phoenix_mcp_app` [src/phoenix/server/mcp_server.py:35](), [src/phoenix/server/mcp_server.py:82-87](). Tool invocations are dispatched back into the Phoenix FastAPI application in-process using an ASGI transport without making network hops [src/phoenix/server/mcp_server.py:1-8](), [src/phoenix/server/mcp_server.py:85-87]().

Because internal dispatch runs within the ASGI middleware stack, authentication is preserved. The caller's authenticated principal is passed directly through the internal request scope using `INTERNAL_PRINCIPAL_SCOPE_KEY`, allowing `BearerTokenAuthBackend` to recognize the principal without replaying raw bearer tokens [src/phoenix/server/mcp_server.py:10-16](), [src/phoenix/server/bearer_auth.py:51-58]().

### Backend MCP Dispatch Path

```mermaid
flowchart LR
    Client["MCPClient"]
    Mount["MCP_MOUNT_PATH(\"/mcp\")"]
    FastMCP["FastMCP"]
    Dispatch["_InternalIdentityDispatch"]
    Scope["INTERNAL_PRINCIPAL_SCOPE_KEY"]
    App["Phoenix FastAPI app"]
    Endpoint["v1 REST operation"]

    Client --> Mount --> FastMCP --> Dispatch --> Scope --> App --> Endpoint
```

Sources: [src/phoenix/server/mcp_server.py:1-16](), [src/phoenix/server/mcp_server.py:82-87](), [src/phoenix/server/bearer_auth.py:51-58]()

---

## Code Mode vs. Per-Endpoint Mode

Advertising every single `/v1` REST endpoint as an individual MCP tool degrades tool selection accuracy and consumes excessive context tokens. To solve this, Phoenix implements **Code Mode** as the default configuration.

- **Code Mode Enabled**: Replaces per-endpoint registration with a curated set of discovery tools (`GetSchemas`, `GetTags`, `GetToolCatalog`, `ListTools`, `Search`) and a sandboxed `execute` tool powered by `MontyPoolSandboxProvider` [src/phoenix/server/mcp_server.py:18-23](), [src/phoenix/server/mcp_server.py:36-43](), [src/phoenix/server/mcp_server.py:69]().
- **Code Mode Disabled**: Every `/v1` REST operation is registered as a standalone tool [src/phoenix/server/mcp_server.py:21-23]().

Tool safety and client confirmation are managed via `ToolAnnotations` derived from HTTP verbs:
- `GET`: Read-only, idempotent, non-destructive (`_ANNOTATIONS_BY_METHOD`) [src/phoenix/server/mcp_server.py:96-99]().
- `POST`: Creation action, non-destructive [src/phoenix/server/mcp_server.py:100-102]().
- `PUT`, `PATCH`, `DELETE`: Mutating/destructive actions requiring explicit client confirmation [src/phoenix/server/mcp_server.py:103-111]().
- `_META_ANNOTATIONS`: Analytics SQL and code-mode discovery tools marked read-only [src/phoenix/server/mcp_server.py:120-124]().

### Tool Generation and Code Entity Mapping

```mermaid
flowchart LR
    OpenAPI["OpenAPI Schema"]
    AgentFacing["_agent_facing_description"]
    FastMCP["FastMCP Server"]
    CodeMode["CodeMode Transforms"]
    Annotate["_ANNOTATIONS_BY_METHOD"]
    Tools["Registered MCP Tools"]

    OpenAPI --> AgentFacing --> FastMCP
    FastMCP --> CodeMode
    OpenAPI --> Annotate --> Tools
    CodeMode --> Tools
```

Sources: [src/phoenix/server/mcp_server.py:36-43](), [src/phoenix/server/mcp_server.py:96-124](), [src/phoenix/server/mcp_server.py:138-158]()

---

## Skills & Agent Integration

The MCP server exposes specialized **Skills** located under `src/phoenix/server/mcp/skills/` [src/phoenix/server/mcp_server.py:59-68](). Skills provide step-by-step instructions and query patterns for assistants interacting with Phoenix APIs.

Key functions and management tools:
- `load_skills`: Scans skill directories and parses skill metadata [src/phoenix/server/mcp/skills/__init__.py:1-66]()
- `load_skill`: Returns the full `SKILL.md` file content verbatim for a given skill name [tests/unit/server/mcp/test_skills.py:78-82]()
- `load_skill_reference`: Returns specific markdown reference documents (e.g., dataset or span references) linked by a skill [tests/unit/server/mcp/test_skills.py:89-99]()

---

## Sandboxed SQL Query Tool Pipeline

Phoenix provides analytics SQL tools that allow authorized agents to query traces, spans, and annotations securely. The execution pipeline involves four rigorous phases: parsing, allowlisting, rewriting, and sandboxed execution.

### SQL Query Processing Pipeline

```mermaid
flowchart LR
    RawSQL["Raw SQL Query"]
    Parse["parse_sql() / admit()"]
    Allowlist["load_allowlist()"]
    Rewrite["rewrite() / RewriteContext"]
    Execute["execute_analytics_sql()"]
    DB[(SQLite / PostgreSQL)]

    RawSQL --> Parse --> Allowlist --> Rewrite --> Execute --> DB
```

Sources: [tests/unit/server/mcp/sql/test_rewrite.py:39-48](), [src/phoenix/server/mcp/sql/parse.py:23-29](), [src/phoenix/server/mcp/sql/rewrite.py:55-90](), [src/phoenix/server/mcp/sql/execute.py:13-27]()

### Pipeline Components
1. **Parsing & Admission (`parse.py`)**: `parse_sql` parses incoming SQL via `sqlglot`, and `admit` validates statement structure against the admission corpus and policy rules [tests/unit/server/mcp/sql/test_rewrite.py:44-48]().
2. **Allowlisting (`allowlist.py`)**: `load_allowlist` restricts queries to permitted database tables (such as `spans`, `traces`, `span_annotations`), blocking unapproved relations [tests/unit/server/mcp/sql/test_rewrite.py:39-42]().
3. **Rewriting (`rewrite.py`)**: `rewrite` applies safety transformations using `RewriteContext`, expanding `SELECT *` clauses, enforcing row limits (`row_limit`), translating virtual columns like `latency_ms` into valid timestamp arithmetic, and handling JSON extractions securely [tests/unit/server/mcp/sql/test_rewrite.py:44-58](), [src/phoenix/server/mcp/sql/rewrite.py:55-90]().
4. **Execution (`execute.py`)**: `execute_analytics_sql` runs the sanitized query inside `StatementAdmissionController`, enforcing strict byte limits (`BYTE_LIMIT`, `MAX_RESPONSE_BYTES`), row counts, and statement execution timeouts [src/phoenix/server/mcp/sql/tools.py:19-27](), [tests/unit/server/mcp/sql/test_liveness.py:13-17]().

Sources: [tests/unit/server/mcp/sql/test_rewrite.py:39-48](), [src/phoenix/server/mcp/sql/parse.py:23-29](), [src/phoenix/server/mcp/sql/rewrite.py:55-90](), [src/phoenix/server/mcp/sql/execute.py:13-27](), [src/phoenix/server/mcp/sql/tools.py:19-27]()

---

## Configuration & Environment Variables

The mounted MCP server and standalone package rely on specific configuration settings:

| Variable | Description |
|---|---|
| `PHOENIX_ENABLE_MCP_SERVER` | Enables or disables the in-process MCP server mount at `/mcp` [tests/unit/server/test_app_mcp_mount.py:3-6]() |
| `PHOENIX_MCP_CODE_MODE` | Controls whether Code Mode (discovery + sandbox `execute`) is enabled (`get_env_mcp_code_mode`) [src/phoenix/server/mcp_server.py:51](), [tests/unit/server/test_app_mcp_mount.py:184-186]() |
| `PHOENIX_ENDPOINT` | Base URL for Phoenix API access in standalone packages [js/packages/phoenix-mcp/README.md:102-111]() |
| `PHOENIX_API_KEY` | Authentication API key for external MCP clients [js/packages/phoenix-mcp/README.md:102-111]() |

Sources: [src/phoenix/server/mcp_server.py:51](), [tests/unit/server/test_app_mcp_mount.py:3-6](), [tests/unit/server/test_app_mcp_mount.py:184-186](), [js/packages/phoenix-mcp/README.md:102-111]()

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/phoenix-frontend/SKILL.md](.agents/skills/phoenix-frontend/SKILL.md)
- [.agents/skills/phoenix-playwright-tests/SKILL.md](.agents/skills/phoenix-playwright-tests/SKILL.md)
- [.agents/skills/phoenix-server/SKILL.md](.agents/skills/phoenix-server/SKILL.md)
- [.agents/skills/phoenix-server/references/database-patterns.md](.agents/skills/phoenix-server/references/database-patterns.md)
- [.agents/skills/phoenix-server/references/graphql-patterns.md](.agents/skills/phoenix-server/references/graphql-patterns.md)
- [.agents/skills/phoenix-server/references/test-patterns.md](.agents/skills/phoenix-server/references/test-patterns.md)
- [.agents/skills/phoenix-typescript/SKILL.md](.agents/skills/phoenix-typescript/SKILL.md)
- [js/app/.env.example](js/app/.env.example)
- [js/app/README.md](js/app/README.md)
- [js/app/scripts/dev-down.ts](js/app/scripts/dev-down.ts)
- [js/app/src/components/agent/AgentFabPositioner.tsx](js/app/src/components/agent/AgentFabPositioner.tsx)
- [js/app/src/components/agent/AgentSessionsResource.tsx](js/app/src/components/agent/AgentSessionsResource.tsx)
- [js/app/src/components/agent/ResizableFloatingPanel.tsx](js/app/src/components/agent/ResizableFloatingPanel.tsx)
- [js/app/tsconfig.json](js/app/tsconfig.json)
- [js/app/vite.config.mts](js/app/vite.config.mts)
- [js/app/vite/backendProxyPlugin.mts](js/app/vite/backendProxyPlugin.mts)
- [js/app/vite/reactDevtoolsMcpPlugin.mts](js/app/vite/reactDevtoolsMcpPlugin.mts)
- [src/phoenix/server/agents/__init__.py](src/phoenix/server/agents/__init__.py)

</details>



Phoenix's frontend is a React 19 single-page application (SPA) located in the `js/app/` directory [js/app/package.json:1-123](). The user interface is bundled using Vite and served as static assets by the FastAPI server at runtime [js/app/package.json:8](). This page provides a high-level architectural overview of the frontend application and links to detailed child pages covering the build system, state management, playground, and AI assistant interfaces.

For deeper technical details, refer to the child pages:
- [Application Structure & Build System](#4.1) — React app structure, Vite build system, Relay integration, routing, and component architecture.
- [State Management & Theming](#4.2) — Zustand state management, Relay cache, theming system, and the filter DSL.
- [Playground & Experiment Comparison UI](#4.3) — LLM interaction interface, instance management, streaming responses, and chat completion subscriptions.
- [AI Assistant (PxI) Interface](#4.4) — Built-in AI assistant chat interface (`AgentChatPanel`), tool registry, capability flags, and generative UI components.

Sources: [js/app/package.json:1-123](), [js/app/README.md:1-115]()

## Technology Stack

The frontend utilizes a modern TypeScript-based stack optimized for performance, type safety, and efficient data synchronization via GraphQL.

| Technology | Purpose | Code Pointers |
|------------|---------|---------------|
| `react` | UI framework (v19) | [js/app/package.json:101-104]() |
| `vite` | Build tool and dev server | [js/app/package.json:8-17](), [js/app/vite.config.mts:20-144]() |
| `react-relay` | GraphQL client & data fetching | [js/app/package.json:108](), [js/app/package.json:114]() |
| `react-router` | Client-side routing and blockers | [js/app/package.json:111](), [js/app/src/hooks/useUnsavedChangesBlocker.ts:1-33]() |
| `zustand` | Client-side state management | [js/app/package.json:122](), [js/app/README.md:112-113]() |
| `@emotion/react` | CSS-in-JS styling | [js/app/package.json:69](), [js/app/vite.config.mts:25-28]() |

Sources: [js/app/package.json:51-123](), [js/app/README.md:108-117](), [js/app/vite.config.mts:20-144]()

## Application Architecture & Routing

The application relies on `react-router` for navigation and route organization. Key route containers like `ProjectPage` [js/app/src/pages/project/ProjectPage.tsx:1-150](), `ProjectTracesPage` [js/app/src/pages/project/ProjectTracesPage.tsx:1-117](), and `ProjectSpansPage` [js/app/src/pages/project/ProjectSpansPage.tsx:1-105]() manage tabbed views, query parameters, and data preloading. Unsaved work across forms or tables is guarded by custom hooks such as `useUnsavedChangesBlocker` [js/app/src/hooks/useUnsavedChangesBlocker.ts:11-33](). Route metadata is maintained in `Routes.tsx` [js/app/src/Routes.tsx:1-150]() to support navigation by the built-in PXI agent.

For details on component organization, Vite bundling, and route layout, see [Application Structure & Build System](#4.1).

### Diagram: Navigation Routing Architecture
```mermaid
---
title: "Navigation Routing Architecture"
---
graph TD
    Root["AppRoot js/app/src/App.tsx"] --> Routes["Routes js/app/src/Routes.tsx"]
    Routes --> ProjectPage["ProjectPage js/app/src/pages/project/ProjectPage.tsx"]
    ProjectPage --> ProjectTracesPage["ProjectTracesPage js/app/src/pages/project/ProjectTracesPage.tsx"]
    ProjectPage --> ProjectSpansPage["ProjectSpansPage js/app/src/pages/project/ProjectSpansPage.tsx"]
    ProjectPage --> ExamplesPage["ExamplesPage js/app/src/pages/examples/ExamplesPage.tsx"]
    ExamplesPage --> ConfirmNavigationDialog["ConfirmNavigationDialog"]
    ProjectTracesPage --> TracesTable["TracesTable"]
    ProjectSpansPage --> SpansTable["SpansTable"]
```
Sources: [js/app/src/pages/project/ProjectPage.tsx:136-154](), [js/app/src/pages/project/ProjectTracesPage.tsx:57-117](), [js/app/src/pages/project/ProjectSpansPage.tsx:49-105](), [js/app/src/pages/examples/ExamplesPage.tsx:26-59]()

## Data Fetching and Relay Integration

Data flows from the server GraphQL schema to the React components via `react-relay` preloaded queries and fragment containers. Queries are centralized in modules such as `ProjectPageQueries.tsx` [js/app/src/pages/project/ProjectPageQueries.tsx:13-70](), supplying pre-filtered arguments to child summary components like `AnnotationSummary` [js/app/src/pages/project/AnnotationSummary.tsx:49-89]() and `TraceAnnotationSummary` [js/app/src/pages/project/TraceAnnotationSummary.tsx:26-66]().

For details on caching policies, Zustand integration, and state management, see [State Management & Theming](#4.2).

### Diagram: Relay Query and Summary Architecture
```mermaid
---
title: "Relay Query and Summary Architecture"
---
graph TD
    ProjectPageQueries["ProjectPageQueries.tsx"] --> ProjectPageQueriesTracesQuery["ProjectPageQueriesTracesQuery"]
    ProjectPageQueries --> ProjectPageQueriesSpansQuery["ProjectPageQueriesSpansQuery"]
    ProjectPageQueriesTracesQuery --> TracesTable_spans["TracesTable_spans Fragment"]
    ProjectPageQueriesSpansQuery --> SpansTable_spans["SpansTable_spans Fragment"]
    AnnotationSummary["AnnotationSummary.tsx"] --> AnnotationSummaryQuery["AnnotationSummaryQuery"]
    AnnotationSummaryQuery --> AnnotationSummaryValueFragment["AnnotationSummaryValueFragment"]
    TraceAnnotationSummary["TraceAnnotationSummary.tsx"] --> TraceAnnotationSummaryQuery["TraceAnnotationSummaryQuery"]
    TraceAnnotationSummaryQuery --> TraceAnnotationSummaryValueFragment["TraceAnnotationSummaryValueFragment"]
```
Sources: [js/app/src/pages/project/ProjectPageQueries.tsx:13-70](), [js/app/src/pages/project/AnnotationSummary.tsx:49-89](), [js/app/src/pages/project/TraceAnnotationSummary.tsx:26-66]()

---

# Page: Application Structure & Build System

# Application Structure & Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/phoenix-frontend/SKILL.md](.agents/skills/phoenix-frontend/SKILL.md)
- [.agents/skills/phoenix-playwright-tests/SKILL.md](.agents/skills/phoenix-playwright-tests/SKILL.md)
- [.agents/skills/phoenix-server/SKILL.md](.agents/skills/phoenix-server/SKILL.md)
- [.agents/skills/phoenix-server/references/database-patterns.md](.agents/skills/phoenix-server/references/database-patterns.md)
- [.agents/skills/phoenix-server/references/graphql-patterns.md](.agents/skills/phoenix-server/references/graphql-patterns.md)
- [.agents/skills/phoenix-server/references/test-patterns.md](.agents/skills/phoenix-server/references/test-patterns.md)
- [.agents/skills/phoenix-typescript/SKILL.md](.agents/skills/phoenix-typescript/SKILL.md)
- [js/app/.env.example](js/app/.env.example)
- [js/app/README.md](js/app/README.md)
- [js/app/schema.graphql](js/app/schema.graphql)
- [js/app/scripts/dev-down.ts](js/app/scripts/dev-down.ts)
- [js/app/src/components/agent/AgentFabPositioner.tsx](js/app/src/components/agent/AgentFabPositioner.tsx)
- [js/app/src/components/agent/AgentSessionsResource.tsx](js/app/src/components/agent/AgentSessionsResource.tsx)
- [js/app/src/components/agent/ResizableFloatingPanel.tsx](js/app/src/components/agent/ResizableFloatingPanel.tsx)
- [js/app/src/pages/dataset/evaluators/__generated__/DatasetEvaluatorSpansQuery.graphql.ts](js/app/src/pages/dataset/evaluators/__generated__/DatasetEvaluatorSpansQuery.graphql.ts)
- [js/app/src/pages/playground/PlaygroundCredentialsDropdown.tsx](js/app/src/pages/playground/PlaygroundCredentialsDropdown.tsx)
- [js/app/src/pages/project/MetadataTableCell.tsx](js/app/src/pages/project/MetadataTableCell.tsx)
- [js/app/src/pages/project/MetadataTooltip.tsx](js/app/src/pages/project/MetadataTooltip.tsx)
- [js/app/src/pages/project/ModelNameTableCell.tsx](js/app/src/pages/project/ModelNameTableCell.tsx)
- [js/app/src/pages/project/SpansTable.tsx](js/app/src/pages/project/SpansTable.tsx)
- [js/app/src/pages/project/TracesTable.tsx](js/app/src/pages/project/TracesTable.tsx)
- [js/app/src/pages/project/__generated__/ProjectPageQueriesSpansQuery.graphql.ts](js/app/src/pages/project/__generated__/ProjectPageQueriesSpansQuery.graphql.ts)
- [js/app/src/pages/project/__generated__/SpansTableSpansQuery.graphql.ts](js/app/src/pages/project/__generated__/SpansTableSpansQuery.graphql.ts)
- [js/app/src/pages/project/__generated__/SpansTable_spans.graphql.ts](js/app/src/pages/project/__generated__/SpansTable_spans.graphql.ts)
- [js/app/src/pages/project/__tests__/ModelNameTableCell.test.tsx](js/app/src/pages/project/__tests__/ModelNameTableCell.test.tsx)
- [js/app/src/pages/trace/TraceDetails.tsx](js/app/src/pages/trace/TraceDetails.tsx)
- [js/app/src/store/tracingStore.tsx](js/app/src/store/tracingStore.tsx)
- [js/app/tsconfig.json](js/app/tsconfig.json)
- [js/app/vite.config.mts](js/app/vite.config.mts)
- [js/app/vite/backendProxyPlugin.mts](js/app/vite/backendProxyPlugin.mts)
- [js/app/vite/reactDevtoolsMcpPlugin.mts](js/app/vite/reactDevtoolsMcpPlugin.mts)
- [src/phoenix/server/agents/__init__.py](src/phoenix/server/agents/__init__.py)
- [tests/unit/server/api/types/test_Span.py](tests/unit/server/api/types/test_Span.py)

</details>



This page explains the Phoenix React application structure, the Vite-based build system, Relay data-fetching integration, component architecture, routing, Storybook, and page organization. It covers the `js/app/src` directory layout, including pages, components, hooks, and build tooling.

---

## Vite Build System & Package Management

The Phoenix frontend is built with **Vite** and managed via **pnpm** workspaces [js/app/README.md:7-9](). The build system is optimized to compile TypeScript and bundle assets for serving via the Python FastAPI backend (`src/phoenix/server/static/`) [js/app/vite.config.mts:105]().

### Build Pipeline & Plugins

The build process executes the Relay compiler to generate TypeScript GraphQL types, compiles source files via `@vitejs/plugin-react` integrated with React Compiler, and uses Rollup for chunk splitting [js/app/README.md:73-77](), [js/app/vite.config.mts:25-30]().

```mermaid
graph TD
    subgraph "Vite_Build_Process"
        Entry["js/app/src/index.tsx"]
        Throttle["vite-plugin-react-fallback-throttle"]
        ReactPlg["@vitejs/plugin-react (React 19 Compiler)"]
        RelayPlg["vite-plugin-relay"]
        LezerPlg["@lezer/generator/rollup"]
        DevMcpPlg["reactDevtoolsMcpPlugin (serve only)"]
        Rollup["Rollup Bundler"]
        Output["src/phoenix/server/static/"]
    end

    subgraph "Manual_Chunks"
        VendorCodemirror["vendor-codemirror"]
        VendorRecharts["vendor-recharts"]
        VendorShiki["vendor-shiki"]
        VendorAISDK["vendor-ai-sdk-react"]
        VendorStreamdown["vendor-streamdown"]
        VendorCatchAll["vendor"]
    end

    Entry --> Throttle
    Throttle --> ReactPlg
    ReactPlg --> RelayPlg
    RelayPlg --> LezerPlg
    LezerPlg --> DevMcpPlg
    DevMcpPlg --> Rollup

    Rollup -- "Code Splitting" --> VendorCodemirror
    Rollup -- "Code Splitting" --> VendorRecharts
    Rollup -- "Code Splitting" --> VendorShiki
    Rollup -- "Code Splitting" --> VendorAISDK
    Rollup -- "Code Splitting" --> VendorStreamdown
    Rollup -- "Code Splitting" --> VendorCatchAll
    Rollup -- "Static Output" --> Output
```

- **Entry Point**: The application starts at `js/app/src/index.tsx` [js/app/vite.config.mts:18]().
- **React Fallback Throttle**: `vite-plugin-react-fallback-throttle` disables the default 300ms suspense delay to optimize interactive responsiveness [js/app/vite.config.mts:24]().
- **React Compiler**: `@vitejs/plugin-react` runs with React 19 compiler targets and panic thresholds set to none [js/app/vite.config.mts:25-28]().
- **Relay Compiler**: `vite-plugin-relay` processes GraphQL queries and fragments [js/app/vite.config.mts:29]().
- **Code Splitting**: Rollup groups vendor dependencies (`vendor-codemirror`, `vendor-recharts`, `vendor-shiki`, `vendor-ai-sdk-react`, `vendor-streamdown`, and general `vendor`) into separate chunks [js/app/vite.config.mts:112-140]().

Sources: [js/app/vite.config.mts:1-144](), [js/app/README.md:73-79]()

---

## Directory Layout (`js/app/src`)

The source code for the Phoenix frontend is structured around feature-driven page directories, reusable UI components, custom hooks, and state management contexts.

```mermaid
graph TD
    Src["js/app/src/"]
    Pages["pages/ (Feature Views)"]
    Components["components/ (UI Primitives & Shared)"]
    Hooks["hooks/ (Custom React Hooks)"]
    Contexts["contexts/ (React Context Providers)"]
    Agent["agent/ (PxI Chat & Tools)"]
    Utils["utils/ (Helper Utilities)"]

    Src --> Pages
    Src --> Components
    Src --> Hooks
    Src --> Contexts
    Src --> Agent
    Src --> Utils

    subgraph "Pages Subdirectories"
        Pages --> Project["project/ (TracesTable, SpansTable)"]
        Pages --> Dataset["dataset/ (Datasets, Examples)"]
        Pages --> Playground["playground/ (LLM Playground)"]
        Pages --> Evaluators["evaluators/ (Evaluators & Evals)"]
        Pages --> Settings["settings/ (Workspace Settings)"]
    end

    subgraph "Components Subdirectories"
        Components --> Annotation["annotation/"]
        Components --> Core["core/"]
        Components --> Table["table/"]
        Components --> Trace["trace/"]
    end
```

- `pages/`: Contains top-level route components and feature views such as `TracesTable.tsx` [js/app/src/pages/project/TracesTable.tsx:1](), `SpansTable.tsx` [js/app/src/pages/project/SpansTable.tsx:1](), playground, and dataset management.
- `components/`: Reusable design system primitives, table renderers, annotation tokens, trace visualizations, and tooltips.
- `hooks/`: Shared custom hooks for time range management, table expansion, debouncing, and state synchronization.
- `contexts/`: React Context providers including `StreamStateContext` [js/app/src/pages/project/TracesTable.tsx:77]() and `TracingContext` [js/app/src/pages/project/TracesTable.tsx:78]().
- `agent/`: Components and data management for the Phoenix Intelligence (PxI) assistant interface.

Sources: [js/app/src/pages/project/TracesTable.tsx:1-115](), [js/app/src/pages/project/SpansTable.tsx:1-120]()

---

## Relay Integration & Data Architecture

Phoenix uses **React Relay** for data fetching and state normalization against the Strawberry GraphQL API defined in `js/app/schema.graphql` [js/app/README.md:110]().

```mermaid
graph LR
    subgraph "React_Components"
        TracesTable["TracesTable.tsx"]
        SpansTable["SpansTable.tsx"]
    end

    subgraph "Relay_Runtime"
        Fragment["usePaginationFragment / useFragment"]
        Store["Relay Normalizing Store"]
        Env["Relay Environment"]
    end

    subgraph "FastAPI_Backend"
        GQLRoute["GraphQL Router (/graphql)"]
        Resolvers["Strawberry Resolvers & Dataloaders"]
    end

    TracesTable -- "TracesTable_spans$key" --> Fragment
    SpansTable -- "SpansTable_spans$key" --> Fragment
    Fragment --> Store
    Store -- "Cache / Request" --> Env
    Env -- "HTTP POST" --> GQLRoute
    GQLRoute --> Resolvers
    Resolvers -- "JSON Response" --> Env
```

- **Fragment Colocation**: Components declare data requirements via Relay fragments (e.g., `TracesTableProps` [js/app/src/pages/project/TracesTable.tsx:116-123]() and `SpansTableProps` [js/app/src/pages/project/SpansTable.tsx:121-128]()).
- **Pagination**: Large span and trace collections utilize Relay pagination fragments (`usePaginationFragment`) for infinite scrolling and efficient slice loading [js/app/src/pages/project/TracesTable.tsx:15](), [js/app/src/pages/project/SpansTable.tsx:12]().
- **Schema Validation**: The GraphQL schema contract (`js/app/schema.graphql`) ensures type safety between the Python backend resolvers and TypeScript frontend types compiled by `relay-compiler` [js/app/README.md:110]().

Sources: [js/app/src/pages/project/TracesTable.tsx:15-123](), [js/app/src/pages/project/SpansTable.tsx:12-128](), [js/app/README.md:108-111]()

---

## Routing & Navigation Architecture

Phoenix is a single-page application (SPA) using `react-router` for client-side routing, nested layouts, and loader-based data pre-fetching [js/app/README.md:114]().

### Route Metadata & Assistant Integration

Routes define metadata (`handle.agentRoute`) used by the PXI assistant to link users directly to specific views in the application [.agents/skills/phoenix-frontend/SKILL.md:39-47]().

- `label`: Human-readable page name [.agents/skills/phoenix-frontend/SKILL.md:43]().
- `description`: Concise page purpose and user phrases recognized by PXI [.agents/skills/phoenix-frontend/SKILL.md:44]().

### URL State Preservation

Significant view state (selected tabs, filters, sub-views, and pagination offsets) is encoded in route search parameters (`useSearchParams`) to ensure view states survive reloads and URL sharing [.agents/skills/phoenix-frontend/SKILL.md:48-50]().

Sources: [.agents/skills/phoenix-frontend/SKILL.md:39-50](), [js/app/README.md:114-115]()

---

## Storybook, Testing & Quality Assurance

The frontend codebase is protected by static typechecking, linters, unit tests, and end-to-end suites.

- **Type Checking**: Validated via TypeScript [js/app/README.md:83]().
- **Linting & Formatting**: Enforced via `oxlint` (with type-aware linting) and `oxfmt` [js/app/README.md:83]().
- **Unit Testing**: Unit tests use **Vitest** with `jsdom` environment [js/app/vite.config.mts:89-94]().
- **End-to-End Testing**: Browser automation is performed using **Playwright** against production-built server artifacts [.agents/skills/phoenix-playwright-tests/SKILL.md:3-10](), [js/app/README.md:105]().
- **Storybook**: Component stories under `js/app/stories/` document design system primitives and interactive component states [.agents/skills/phoenix-frontend/SKILL.md:25-27]().

Sources: [js/app/README.md:81-91](), [js/app/vite.config.mts:89-102](), [.agents/skills/phoenix-frontend/SKILL.md:25-27]()

---

# Page: State Management & Theming

# State Management & Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal_docs/specs/span-filter-dsl.md](internal_docs/specs/span-filter-dsl.md)
- [js/app/src/agent/tools/playgroundModel/schemas.ts](js/app/src/agent/tools/playgroundModel/schemas.ts)
- [js/app/src/agent/uiOperations/operations/spansFilter.ts](js/app/src/agent/uiOperations/operations/spansFilter.ts)
- [js/app/src/components/agent/agentModelConfig.ts](js/app/src/components/agent/agentModelConfig.ts)
- [js/app/src/components/agent/index.tsx](js/app/src/components/agent/index.tsx)
- [js/app/src/components/nav/AccountMenu.tsx](js/app/src/components/nav/AccountMenu.tsx)
- [js/app/src/pages/chat/__tests__/chatModelStorage.test.ts](js/app/src/pages/chat/__tests__/chatModelStorage.test.ts)
- [js/app/src/pages/chat/__tests__/chatParametersStorage.test.ts](js/app/src/pages/chat/__tests__/chatParametersStorage.test.ts)
- [js/app/src/pages/chat/chatModelStorage.ts](js/app/src/pages/chat/chatModelStorage.ts)
- [js/app/src/pages/chat/chatParametersStorage.ts](js/app/src/pages/chat/chatParametersStorage.ts)
- [js/app/src/pages/project/traceFilterDSL.ts](js/app/src/pages/project/traceFilterDSL.ts)
- [js/app/src/store/agentStore.ts](js/app/src/store/agentStore.ts)
- [js/app/src/utils/__tests__/storageUtils.test.ts](js/app/src/utils/__tests__/storageUtils.test.ts)
- [js/app/src/utils/generativeUtils.ts](js/app/src/utils/generativeUtils.ts)
- [js/app/src/utils/storageUtils.ts](js/app/src/utils/storageUtils.ts)
- [src/phoenix/server/agents/capabilities/github_mcp.py](src/phoenix/server/agents/capabilities/github_mcp.py)
- [src/phoenix/server/api/helpers/experiment_run_filters.py](src/phoenix/server/api/helpers/experiment_run_filters.py)
- [src/phoenix/server/api/types/FilterVocabularyTerm.py](src/phoenix/server/api/types/FilterVocabularyTerm.py)
- [src/phoenix/trace/dsl/filter.py](src/phoenix/trace/dsl/filter.py)
- [src/phoenix/trace/dsl/query.py](src/phoenix/trace/dsl/query.py)
- [tests/unit/server/agents/capabilities/test_github_mcp.py](tests/unit/server/agents/capabilities/test_github_mcp.py)
- [tests/unit/server/api/helpers/__snapshots__/test_experiment_run_filters.ambr](tests/unit/server/api/helpers/__snapshots__/test_experiment_run_filters.ambr)
- [tests/unit/server/api/helpers/test_experiment_run_filters.py](tests/unit/server/api/helpers/test_experiment_run_filters.py)
- [tests/unit/server/api/types/test_Trace_span_aggregates.py](tests/unit/server/api/types/test_Trace_span_aggregates.py)
- [tests/unit/server/test_session_filters.py](tests/unit/server/test_session_filters.py)
- [tests/unit/server/test_trace_filters.py](tests/unit/server/test_trace_filters.py)
- [tests/unit/trace/dsl/test_filter.py](tests/unit/trace/dsl/test_filter.py)
- [tests/unit/trace/dsl/test_filter_error_messages.py](tests/unit/trace/dsl/test_filter_error_messages.py)
- [tests/unit/trace/dsl/test_filter_span_cost.py](tests/unit/trace/dsl/test_filter_span_cost.py)
- [tests/unit/trace/dsl/test_filter_spec_conformance.py](tests/unit/trace/dsl/test_filter_spec_conformance.py)
- [tests/unit/trace/dsl/test_query.py](tests/unit/trace/dsl/test_query.py)
- [tests/unit/trace/dsl/test_session_filter.py](tests/unit/trace/dsl/test_session_filter.py)
- [tests/unit/trace/dsl/test_session_filter_semantics.py](tests/unit/trace/dsl/test_session_filter_semantics.py)

</details>



This page documents the Phoenix frontend state management architecture, which utilizes Zustand for client-side state stores, Relay for GraphQL data caching, and a theming system built on CSS custom properties. It also covers the domain-specific filter DSL implemented for UI span and session filtering, as well as context providers that tie these parts together.

---

## State Management Architecture

Phoenix employs a layered approach to state management in its React frontend:

- **Zustand** is used for managing ephemeral UI state or user preferences, often persisted locally using middleware like `persist` [js/app/src/store/experimentCompareChartsStore.ts:1-3]() and `devtools`.
- **React Context** provides domain-specific state and configuration with hooks for access [js/app/src/contexts/PreferencesContext.tsx:8-30]().
- **Relay** manages server-synchronized, normalized cache for GraphQL data fetching [js/app/src/RelayEnvironment.ts:1-182]().

### Provider Tree Hierarchy

The React root component organizes various providers in a hierarchy to set up theming, feature flags, authentication, and data fetching layers before rendering the main application routes.

Title: "React Provider Hierarchy and Application Root"
```mermaid
graph TD
    App["App.tsx: App"] --> FunctionalityProvider["FunctionalityProvider"]
    FunctionalityProvider --> ThemeProvider["ThemeProvider"]
    ThemeProvider --> AppContent["App.tsx: AppContent"]
    AppContent --> RelayEnv["RelayEnvironmentProvider"]
    RelayEnv --> GlobalStyles["GlobalStyles.tsx: GlobalStyles"]
    GlobalStyles --> FeatureFlagsProvider["FeatureFlagsProvider"]
    FeatureFlagsProvider --> PreferencesProvider["PreferencesProvider"]
    PreferencesProvider --> CredentialsProvider["CredentialsProvider"]
    CredentialsProvider --> AppRoutes["Routes.tsx: AppRoutes"]
```

- `FunctionalityProvider` handles initial experimental or feature-flag gating.
- `ThemeProvider` manages theme state for light/dark theme toggling.
- `RelayEnvironmentProvider` provides the Relay store and network for GraphQL.
- `FeatureFlagsProvider`, `PreferencesProvider`, and `CredentialsProvider` supply domain-specific contexts accessible to child components.
- Finally, `AppRoutes` renders the routed pages of the application.

Sources: [js/app/src/App.tsx:15-40]()

---

### Zustand Stores

Phoenix utilizes Zustand for lightweight client-side stores. These often use middleware like `persist` to cache state in `localStorage` for persistence across page reloads.

| Store Name | Purpose | Persistence | Key Managed Entities/Keys |
| :--------- | :-------------------------------------- | :----------------- | :---------------------------------------- |
| **PreferencesStore** | Global UI options and user preferences | Yes (localStorage) | `isAssistantAgentEnabled`, `themeMode`, UI toggles |
| **AgentContext** | PXI assistant agent config and UI mode | No (in-memory) | `fabMode`, `agentsConfig` |
| **CredentialsStore** | API keys for LLM providers | Yes (localStorage) | Mapped credentials per `ModelProvider` |
| **ChatModelStorage** | Last-used chat model selection | Yes (localStorage) | `provider`, `modelName`, `customProvider` [js/app/src/pages/chat/chatModelStorage.ts:10-16]() |
| **ChatParametersStorage** | Last-used chat parameters | Yes (localStorage) | `systemPrompt`, `temperature`, `topP`, `maxOutputTokens` |
| **ExperimentCompareChartsStore** | Experiment compare chart & delta state | Yes (localStorage) | `metricChartKeysByDatasetId`, `areMetricChartsVisibleByDatasetId`, `areDeltasVisibleByDatasetId` |

These stores offer hooks for synchronous or asynchronous React components to access and modify relevant state with minimal boilerplate.

#### Interaction Example: Assistant Agent Toggle

- The `PreferencesStore` holds a boolean `isAssistantAgentEnabled` tracked by the `AssistantAgentEnabledSetting` UI control.
- The `AgentContext` manages the agent configuration and UI mode, used internally by PXI.
- User toggling updates persist in `PreferencesStore` and trigger UI updates accordingly.

Title: "Agent State Flow and Zustand Integration"
```mermaid
graph LR
    subgraph "AgentStateFlow"
        AgentCtx["AgentContext.tsx: useAgentContext"] -- "provides config" --> AgentForm["AgentSettingsForm.tsx"]
        PrefStore["PreferencesContext.tsx: usePreferencesContext"] -- "isAssistantAgentEnabled" --> AgentSwitch["SettingsAgentsPage.tsx: AssistantAgentEnabledSetting"]
        AgentSwitch -- "onChange event" --> PrefStore
    end
```

Sources: [js/app/src/pages/settings/SettingsAgentsPage.tsx:76](), [js/app/src/contexts/PreferencesContext.tsx:8-30](), [js/app/src/contexts/AgentContext.tsx:22-25](), [js/app/src/pages/chat/chatModelStorage.ts:26-34](), [js/app/src/pages/chat/chatParametersStorage.ts:20-28](), [js/app/src/store/experimentCompareChartsStore.ts:66-154]()

---

### Relay Cache & Data Flow

Relay manages synchronization of server data, caching results client-side according to the Relay store model. It enables declarative data dependencies using GraphQL fragments.

Key points:

- The Relay environment is set up in `RelayEnvironment.ts`, configuring `Store`, `RecordSource`, and a `Network` interface that uses an `authFetch` helper to attach authentication headers on requests [js/app/src/RelayEnvironment.ts:1-182]().
- The environment uses a garbage collection buffer (`gcReleaseBufferSize: 20`) to retain recently visited pages in cache, improving user experience.
- The application root loader `authenticatedRootLoader` pre-fetches the current viewer and agent configuration before rendering routes [js/app/src/pages/authenticatedRootLoader.ts:33-48]().
- Components that need refreshed user information use `useRefetchableFragment` to enable reloading of the viewer fragment post mutation, such as updating API keys or profile [js/app/src/contexts/ViewerContext.tsx:97-133]().

Sources: [js/app/src/RelayEnvironment.ts:161-172](), [js/app/src/pages/authenticatedRootLoader.ts:9-28](), [js/app/src/contexts/ViewerContext.tsx:91-133]()

---

## Theming System

Phoenix uses CSS-in-JS coupled with CSS custom properties to implement a flexible theming system supporting light and dark modes, and dynamic application of theme variables.

### CSS Custom Properties Architecture

The foundation of theming lies in cascading CSS variables defined on the `:root` selector as part of the global styles:

- The system defines dimension scales such as `--global-dimension-size-200` with a consistent sizing scheme to unify spacing and component sizing [js/app/src/components/filter/styles.ts:43-49]().
- Core colors for backgrounds, interactive components, status colors, borders, and text are declared using variables like `--global-background-color-primary`, `--global-border-color-default`, `--global-focus-color`, and background overlays [js/app/src/components/filter/styles.ts:55-59]().
- Global rounding radii variables such as `--global-rounding-medium` are used to style card corners and inputs for consistent UI visuals [js/app/src/components/filter/styles.ts:57]().

Sources: [js/app/src/components/filter/styles.ts:42-77](), [js/app/.storybook/preview.tsx:19-24]()

---

### Theme Selection & Application

The `ThemeProvider` component manages whether the `light` or `dark` theme is applied by:

- Setting CSS variables on the root HTML element (`:root`) with `.light` or `.dark` classes.
- Integrating with a custom hook `useSystemTheme` to detect the user’s OS/browser-level preferred color scheme and respond to changes dynamically.
- The Storybook preview configuration injects Phoenix color tokens defining background grays such as `gray-75` to match production UI [js/app/.storybook/preview.tsx:21-40]().

Title: "Theming Logic and Root Variable Injection"
```mermaid
graph TD
    subgraph "ThemingLogic"
        Provider["ThemeProvider.tsx"] -- "provides theme context" --> ThemeContext["ThemeContext"]
        ThemeContext -- "consumed by" --> App["App.tsx"]
        App -- "renders" --> GlobalStyles["GlobalStyles.tsx"]
        GlobalStyles -- "injects CSS variables into" --> RootVars[":root CSS Variables"]
    end
```

Sources: [js/app/src/App.tsx:4-20](), [js/app/.storybook/preview.tsx:56-57](), [js/app/.storybook/preview.tsx:25-40]()

---

## Domain Filter DSL: Span and Session Filtering

Phoenix implements a powerful domain-specific language (DSL) to define expressive filters used in the UI and API to query and filter **Spans** and **Sessions** by attributes, annotations, and nested conditions.

### SpanFilter DSL

- The `SpanFilter` class represents compiled filters on spans [tests/unit/trace/dsl/test_filter.py:18-21]().
- Filters are text expressions parsed as Python-like boolean/conditional expressions over span fields, e.g., `"span_kind == 'LLM' and latency_ms > 1000"` [src/phoenix/trace/dsl/filter.py:1-126](), [tests/unit/trace/dsl/test_filter.py:84-158]().
- It translates expressions into SQLAlchemy predicates against the `Span` model and related joined tables such as annotations.
- Supports aliasing, nested attributes (`attributes['key']`), evaluation of span annotations, and parent span conditions [src/phoenix/trace/dsl/filter.py:37-101]().
- Special handling for numeric, string, and boolean attributes ensures correct SQL types and semantics.
- Filters compile into safe, efficient SQL conditions applicable in GraphQL resolvers or direct SQL queries [src/phoenix/trace/dsl/query.py:14-180]().
- Uses dataclasses like `AliasedAnnotationRelation` to represent annotation table aliases for safe multi-join queries over annotations [src/phoenix/trace/dsl/filter.py:34-95](), [tests/unit/trace/dsl/test_filter.py:74-183]().

### SessionFilter DSL

- Symmetric to `SpanFilter`, the `SessionFilter` applies filters at a granularity of sessions [tests/unit/trace/dsl/test_filter.py:27-27]().
- It binds to `ProjectSession` columns and session-level aggregates implemented as SQL subqueries (e.g. `num_traces`, `token_count_total`).
- Joins session aggregates on demand while compiling the filter expression into SQLAlchemy conditions.
- Provides high-level filtering primitives specific to session-centric UI views.

Sources: [src/phoenix/trace/dsl/filter.py:34-95](), [src/phoenix/trace/dsl/query.py:14-180](), [tests/unit/trace/dsl/test_filter.py:74-183]()

---

### Flow from User Filter String to SQL Predicate and UI Filtering

The filter DSL for spans and sessions is tightly integrated with the UI:

Title: "Filter DSL Execution Flow"
```mermaid
graph TD
    UserInput["UI Filter Input"] --> Parse["Parse & Validate AST ast.parse"]
    Parse --> Compile["Compile to SQLAlchemy Expressions SpanFilter / SessionFilter"]
    Compile --> DBQuery["Use in Relay GraphQL Resolvers / SQL Queries"]
    DBQuery --> DataFrame["Return & Display Filtered Data in React"]
```

Sources: [src/phoenix/trace/dsl/filter.py:34-95](), [src/phoenix/trace/dsl/query.py:14-180](), [tests/unit/trace/dsl/test_filter.py:74-183]()

---

## React Context Providers and Hooks

The application defines multiple React contexts to distribute and manage state:

- **ViewerContext** tracks the currently authenticated user and profile [js/app/src/contexts/ViewerContext.tsx:19-54]().
- **PreferencesContext** uses Zustand internally to manage user UI preferences [js/app/src/contexts/PreferencesContext.tsx:8-30]().
- **AgentContext** provides PXI assistant and agent UI mode/config state [js/app/src/contexts/AgentContext.tsx:22-25]().
- **CredentialsContext** manages API key information scoped by LLM provider name.

These contexts provide typed React hooks such as `useViewer()`, `usePreferencesContext()`, and `useAgentContext()` for components to consume without prop-drilling.

Sources: [js/app/src/contexts/ViewerContext.tsx:19-54](), [js/app/src/contexts/PreferencesContext.tsx:8-30](), [js/app/src/contexts/AgentContext.tsx:22-25]()

---

## Additional Technical Diagrams

Title: "Filter DSL Natural Language to Code Entity Mapping"
```mermaid
flowchart LR
    NL["Natural Language Space<br>Filter Expressions<br>span_kind == LLM and latency_ms > 1000"] --> Parser["ast.parse<br>tests/unit/trace/dsl/test_filter.py"]
    Parser --> Compiler["SpanFilter / SessionFilter<br>src/phoenix/trace/dsl/filter.py"]
    Compiler --> SQL["SQLAlchemy Predicate Expressions<br>sqlalchemy.sql.expression"]
    SQL --> DB["Database Model<br>phoenix.db.models"]
    DB --> GraphQL["Relay GraphQL Resolver<br>phoenix.server.api"]
    GraphQL --> UI["React Components<br>js/app/src"]

    classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-dasharray: 5;
    class Parser,Compiler,SQL codeEntity
```
Sources: [src/phoenix/trace/dsl/filter.py:1-100](), [tests/unit/trace/dsl/test_filter.py:73-82]()

Title: "Frontend Domain Contexts and Zustand State Architecture"
```mermaid
flowchart TD
    subgraph "PhoenixFrontendDomainContextsAndStores"
        Preferences["PreferencesStore<br>Zustand localStorage"] -->|hook| Components["UI Components"]
        Agents["AgentContext<br>Zustand in-memory"] --> Components
        Credentials["CredentialsStore<br>Zustand localStorage"] --> Components
        ChatModel["ChatModelStorage<br>Zustand localStorage"] --> Components
        ChatParams["ChatParametersStorage<br>Zustand localStorage"] --> Components
        ViewerCtx["ViewerContext<br>Relay + React Context"] --> Components
    end
    Components --> RelayEnv["RelayEnvironment<br>Server Data Cache"]
    RelayEnv --> Server["Phoenix GraphQL API Server"]
```
Sources: [js/app/src/contexts/ViewerContext.tsx:19-54](), [js/app/src/contexts/PreferencesContext.tsx:8-30](), [js/app/src/contexts/AgentContext.tsx:22-25](), [js/app/src/RelayEnvironment.ts:1-182]()

---

# Page: Playground & Experiment Comparison UI

# Playground & Experiment Comparison UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [js/app/src/components/experiment/ExperimentCompareDetails.tsx](js/app/src/components/experiment/ExperimentCompareDetails.tsx)
- [js/app/src/components/experiment/ExperimentInputCell.tsx](js/app/src/components/experiment/ExperimentInputCell.tsx)
- [js/app/src/components/experiment/__generated__/ExperimentCompareDetailsQuery.graphql.ts](js/app/src/components/experiment/__generated__/ExperimentCompareDetailsQuery.graphql.ts)
- [js/app/src/pages/experiment/ExperimentCompareDetailsDialog.tsx](js/app/src/pages/experiment/ExperimentCompareDetailsDialog.tsx)
- [js/app/src/pages/experiment/ExperimentCompareListPage.tsx](js/app/src/pages/experiment/ExperimentCompareListPage.tsx)
- [js/app/src/pages/experiment/ExperimentCompareTable.tsx](js/app/src/pages/experiment/ExperimentCompareTable.tsx)
- [js/app/src/pages/experiment/TraceDetailsDrawer.tsx](js/app/src/pages/experiment/TraceDetailsDrawer.tsx)
- [js/app/src/pages/experiment/__generated__/ExperimentCompareListPageQuery.graphql.ts](js/app/src/pages/experiment/__generated__/ExperimentCompareListPageQuery.graphql.ts)
- [js/app/src/pages/experiment/__generated__/ExperimentCompareListPage_aggregateData.graphql.ts](js/app/src/pages/experiment/__generated__/ExperimentCompareListPage_aggregateData.graphql.ts)
- [js/app/src/pages/experiment/__generated__/ExperimentCompareListPage_comparisons.graphql.ts](js/app/src/pages/experiment/__generated__/ExperimentCompareListPage_comparisons.graphql.ts)
- [js/app/src/pages/experiment/__generated__/ExperimentComparePageQueriesCompareGridQuery.graphql.ts](js/app/src/pages/experiment/__generated__/ExperimentComparePageQueriesCompareGridQuery.graphql.ts)
- [js/app/src/pages/experiment/__generated__/ExperimentComparePageQueriesCompareListQuery.graphql.ts](js/app/src/pages/experiment/__generated__/ExperimentComparePageQueriesCompareListQuery.graphql.ts)
- [js/app/src/pages/experiment/__generated__/ExperimentCompareTableQuery.graphql.ts](js/app/src/pages/experiment/__generated__/ExperimentCompareTableQuery.graphql.ts)
- [js/app/src/pages/experiment/__generated__/ExperimentCompareTable_comparisons.graphql.ts](js/app/src/pages/experiment/__generated__/ExperimentCompareTable_comparisons.graphql.ts)
- [js/app/src/pages/playground/PlaygroundDatasetExamplesTable.tsx](js/app/src/pages/playground/PlaygroundDatasetExamplesTable.tsx)
- [js/app/src/pages/playground/__generated__/PlaygroundDatasetExamplesTableFragment.graphql.ts](js/app/src/pages/playground/__generated__/PlaygroundDatasetExamplesTableFragment.graphql.ts)
- [js/app/src/pages/playground/__generated__/PlaygroundDatasetExamplesTableQuery.graphql.ts](js/app/src/pages/playground/__generated__/PlaygroundDatasetExamplesTableQuery.graphql.ts)
- [js/app/src/pages/playground/__generated__/PlaygroundDatasetExamplesTableRefetchQuery.graphql.ts](js/app/src/pages/playground/__generated__/PlaygroundDatasetExamplesTableRefetchQuery.graphql.ts)
- [js/app/src/utils/datasetEvaluatorUtils.ts](js/app/src/utils/datasetEvaluatorUtils.ts)
- [src/phoenix/server/api/evaluators.py](src/phoenix/server/api/evaluators.py)
- [src/phoenix/server/api/helpers/evaluators.py](src/phoenix/server/api/helpers/evaluators.py)
- [src/phoenix/server/api/helpers/playground_clients.py](src/phoenix/server/api/helpers/playground_clients.py)
- [src/phoenix/server/api/input_types/EvaluatorPreviewInput.py](src/phoenix/server/api/input_types/EvaluatorPreviewInput.py)
- [src/phoenix/server/api/mutations/chat_mutations.py](src/phoenix/server/api/mutations/chat_mutations.py)
- [src/phoenix/server/api/subscriptions.py](src/phoenix/server/api/subscriptions.py)
- [src/phoenix/server/api/types/GenerativeProvider.py](src/phoenix/server/api/types/GenerativeProvider.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/unit/conftest.py](tests/unit/conftest.py)
- [tests/unit/server/api/helpers/test_evaluators.py](tests/unit/server/api/helpers/test_evaluators.py)
- [tests/unit/server/api/helpers/test_playground_clients.py](tests/unit/server/api/helpers/test_playground_clients.py)
- [tests/unit/server/api/mutations/test_evaluator_preview_mutation.py](tests/unit/server/api/mutations/test_evaluator_preview_mutation.py)
- [tests/unit/server/api/test_create_llm_evaluator_from_inline.py](tests/unit/server/api/test_create_llm_evaluator_from_inline.py)
- [tests/unit/server/api/test_subscriptions.py](tests/unit/server/api/test_subscriptions.py)
- [tests/unit/server/api/types/test_GenerativeProvider.py](tests/unit/server/api/types/test_GenerativeProvider.py)

</details>



The Playground and Experiment Comparison UI is Phoenix's frontend system enabling users to interactively test LLM prompts in real time across multiple model providers, execute batch experiment runs against datasets, and compare experiment results side-by-side using grid or list views.

This page documents the frontend React components, Zustand state management, backend communication via GraphQL streaming subscriptions, instance lifecycle management, credential handling, dataset example tables, experiment comparison views, and TanStack Table virtualization.

---

## Playground Architecture & Component Hierarchy

The Playground UI is implemented as a modular React component tree rooted at `Playground` (`[app/src/pages/playground/Playground.tsx]()`). It coordinates prompt templates, message formatting, model configuration, and output streaming.

### Component Hierarchy Diagram

```mermaid
graph TB
    Playground["Playground<br/>app/src/pages/playground/Playground.tsx:136"]
    PlaygroundProvider["PlaygroundProvider<br/>contexts/PlaygroundContext"]
    PlaygroundContent["PlaygroundContent()<br/>app/src/pages/playground/Playground.tsx:232"]
    
    subgraph "Prompt_Section"
        PlaygroundTemplate["PlaygroundTemplate<br/>PlaygroundTemplate.tsx"]
        PlaygroundChatTemplate["PlaygroundChatTemplate<br/>PlaygroundChatTemplate.tsx:77"]
        PlaygroundConfigButton["PlaygroundConfigButton<br/>PlaygroundConfigButton.tsx"]
        PlaygroundTools["PlaygroundTools<br/>PlaygroundTools.tsx"]
        PlaygroundResponseFormat["PlaygroundResponseFormat<br/>PlaygroundResponseFormat.tsx"]
    end
    
    subgraph "Input_Section"
        PlaygroundInput["PlaygroundInput<br/>PlaygroundInput.tsx"]
        PlaygroundDatasetSelect["PlaygroundDatasetSelect<br/>PlaygroundDatasetSelect.tsx"]
    end
    
    subgraph "Output_Section"
        PlaygroundOutput["PlaygroundOutput<br/>app/src/pages/playground/PlaygroundOutput.tsx:149"]
        PlaygroundOutputMessage["PlaygroundOutputMessage()<br/>PlaygroundOutput.tsx:84"]
        PlaygroundToolCall["PlaygroundToolCall<br/>PlaygroundToolCall.tsx"]
    end
    
    subgraph "Dataset_Mode"
        PlaygroundDatasetSection["PlaygroundDatasetSection<br/>PlaygroundDatasetSection.tsx"]
        PlaygroundDatasetExamplesTable["PlaygroundDatasetExamplesTable<br/>PlaygroundDatasetExamplesTable.tsx"]
    end
    
    Playground --> PlaygroundProvider
    PlaygroundProvider --> PlaygroundContent
    PlaygroundContent --> PlaygroundTemplate
    PlaygroundContent --> PlaygroundInput
    PlaygroundContent --> PlaygroundOutput
    PlaygroundContent --> PlaygroundDatasetSection
    
    PlaygroundTemplate --> PlaygroundChatTemplate
    PlaygroundTemplate --> PlaygroundConfigButton
    PlaygroundChatTemplate --> PlaygroundTools
    PlaygroundChatTemplate --> PlaygroundResponseFormat
    
    PlaygroundOutput --> PlaygroundOutputMessage
    PlaygroundOutputMessage --> PlaygroundToolCall
    
    PlaygroundDatasetSection --> PlaygroundDatasetExamplesTable
```

Sources:
[app/src/pages/playground/Playground.tsx:136-210]()
[app/src/pages/playground/PlaygroundChatTemplate.tsx:77-181]()
[app/src/pages/playground/PlaygroundOutput.tsx:149-548]()
[app/src/pages/playground/PlaygroundDatasetExamplesTable.tsx:182-211]()

---

## State Management & Normalized Messages

The Playground frontend implements centralized reactive state management via Zustand (`[app/src/store/playground/types.ts]()` and `[app/src/store/playground/playgroundStore.tsx]()`).

### Store Structure & Normalized Pattern
- **`PlaygroundNormalizedInstance`**: Holds instance metadata, model configuration, selected repetition number, and normalized chat template references.
- **`allInstanceMessages`**: A flat dictionary mapping message IDs to `ChatMessage` objects, preventing duplication and enabling O(1) granular updates.
- **Normalized Messages Pattern**:

```mermaid
graph TB
    PlaygroundInstance["PlaygroundNormalizedInstance<br/>id: 0"]
    Template["template.messageIds: [2, 3]<br/>PlaygroundNormalizedChatTemplate"]
    MessageStore["allInstanceMessages<br/>Record&lt;number, ChatMessage&gt;"]
    Msg2["2: ChatMessage<br/>{role: 'system', content: '...'}"]
    Msg3["3: ChatMessage<br/>{role: 'user', content: '...'}"]
    
    PlaygroundInstance --> Template
    Template --> MessageStore
    MessageStore --> Msg2
    MessageStore --> Msg3
```

Sources:
[app/src/store/playground/types.ts:247-457]()
[app/src/store/playground/playgroundStore.tsx:80-170]()

---

## Communication & Chat Completion Subscription Flow

The Playground communicates with the Phoenix FastAPI server via GraphQL subscriptions that stream partial LLM completion chunks incrementally.

### Backend Subscription Implementation
The backend subscription resolver is defined in `[src/phoenix/server/api/subscriptions.py]()`. The helper function `_stream_single_chat_completion` performs:
1. Resolving the LLM client via `get_playground_client` (`[src/phoenix/server/api/subscriptions.py:40]()`).
2. Invoking `chat_completion_create` (`[src/phoenix/server/api/subscriptions.py:106]()`) which yields streaming chunks.
3. Flushing tracing data and persisting db spans (`[src/phoenix/server/api/subscriptions.py:122-125]()`).
4. Yielding `ChatCompletionSubscriptionResult` containing the created span and repetition number (`[src/phoenix/server/api/subscriptions.py:128-132]()`).

### Sequence Diagram of Streaming Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "PlaygroundOutput.tsx"
    participant Relay as "Relay Environment"
    participant Backend as "subscriptions.py"
    participant LLM as "PlaygroundClient"
    
    User->>Frontend: Click Run
    Frontend->>Relay: requestSubscription(ChatCompletionInput)
    Relay->>Backend: chatCompletion(input)
    Backend->>LLM: chat_completion_create()
    
    loop Streaming Chunks
        LLM-->>Backend: TextChunk / ToolCallChunk
        Backend-->>Relay: ChatCompletionSubscriptionPayload
        Relay-->>Frontend: onNext(payload)
        Frontend->>Frontend: appendRepetitionOutput()
    end
    
    Backend-->>Relay: ChatCompletionSubscriptionResult (Span ID)
    Relay-->>Frontend: onNext(result)
```

Sources:
[src/phoenix/server/api/subscriptions.py:76-134]()
[app/src/pages/playground/PlaygroundOutput.tsx:187-377]()
[src/phoenix/server/api/helpers/playground_clients.py:166-209]()

---

## Credential & Provider Handling

API credentials for various LLM providers (`[src/phoenix/server/api/types/GenerativeProvider.py]()`) are handled through four resolution layers:
1. **Browser Local Storage**: Managed via settings dialogs and injected into requests.
2. **Database Secrets**: Stored encrypted in the `secrets` table.
3. **Custom Providers**: Named provider configurations stored server-side.
4. **Environment Variables**: Server environment keys (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, etc.).

Sources:
[src/phoenix/server/api/types/GenerativeProvider.py:18-140]()
[src/phoenix/server/api/helpers/playground_clients.py:1-70]()

---

## Dataset Example Tables & Batch Runs

When running playground evaluations or batch experiments over datasets, `PlaygroundDatasetExamplesTable` (`[app/src/pages/playground/PlaygroundDatasetExamplesTable.tsx]`) renders dataset examples and batch run execution metrics with virtualization using `@tanstack/react-table` and `@tanstack/react-virtual`.

Sources:
[app/src/pages/playground/PlaygroundDatasetExamplesTable.tsx:1-211]()

---

## Experiment Comparison Views

Phoenix provides robust experiment comparison views through `ExperimentCompareTable` (`[js/app/src/pages/experiment/ExperimentCompareTable.tsx]()`) and `ExperimentCompareListPage` (`[js/app/src/pages/experiment/ExperimentCompareListPage.tsx]()`).

### Comparison Modes & Grid vs List Views
- **Grid View (`ExperimentCompareTable`)**: Displays side-by-side experiment runs aligned by dataset examples, supporting custom delta metrics, annotation summaries, cost/latency aggregates, and filtering via `ExperimentRunFilterConditionField`.
- **List View (`ExperimentCompareListPage`)**: Aggregates experiment run metrics across multiple experiment IDs, sorting by score, latency, or token counts.
- **Trace Drawer Integration**: Clicking a run or evaluation opens `TraceDetailsDrawer` (`[js/app/src/pages/experiment/TraceDetailsDrawer.tsx]()`) or `ExperimentCompareDetailsDialog` (`[js/app/src/pages/experiment/ExperimentCompareDetailsDialog.tsx]()`), parsing selected span parameters (`[js/app/src/constants/searchParams.ts]()`).

Sources:
[js/app/src/pages/experiment/ExperimentCompareTable.tsx:1-172]()
[js/app/src/pages/experiment/ExperimentCompareListPage.tsx:1-203]()

---

## System to Code Entity Mappings

### Playground System Architecture

```mermaid
graph TB
    PlaygroundSystem["Playground System<br/>Natural Language Space"]
    PlaygroundUI["Playground React Root<br/>app/src/pages/playground/Playground.tsx"]
    StoreImpl["Zustand Playground Store<br/>app/src/store/playground/playgroundStore.tsx"]
    SubscriptionImpl["GraphQL Subscription Resolver<br/>src/phoenix/server/api/subscriptions.py"]
    ClientAbstraction["PlaygroundClient Abstraction<br/>src/phoenix/server/api/helpers/playground_clients.py"]
    
    PlaygroundSystem --> PlaygroundUI
    PlaygroundSystem --> StoreImpl
    PlaygroundSystem --> SubscriptionImpl
    PlaygroundSystem --> ClientAbstraction
```

Sources:
[app/src/pages/playground/Playground.tsx:136-210]()
[app/src/store/playground/playgroundStore.tsx:1-87]()
[src/phoenix/server/api/subscriptions.py:76-134]()
[src/phoenix/server/api/helpers/playground_clients.py:166-180]()

### Experiment Comparison System Architecture

```mermaid
graph TB
    ExperimentCompareSystem["Experiment Comparison System<br/>Natural Language Space"]
    CompareGrid["Grid Comparison View<br/>js/app/src/pages/experiment/ExperimentCompareTable.tsx"]
    CompareList["List Comparison View<br/>js/app/src/pages/experiment/ExperimentCompareListPage.tsx"]
    TraceDrawer["Trace Details Drawer<br/>js/app/src/pages/experiment/TraceDetailsDrawer.tsx"]
    DetailsDialog["Experiment Details Dialog<br/>js/app/src/pages/experiment/ExperimentCompareDetailsDialog.tsx"]
    
    ExperimentCompareSystem --> CompareGrid
    ExperimentCompareSystem --> CompareList
    ExperimentCompareSystem --> TraceDrawer
    ExperimentCompareSystem --> DetailsDialog
```

Sources:
[js/app/src/pages/experiment/ExperimentCompareTable.tsx:139-172]()
[js/app/src/pages/experiment/ExperimentCompareListPage.tsx:139-170]()
[js/app/src/pages/experiment/TraceDetailsDrawer.tsx:1-67]()
[js/app/src/pages/experiment/ExperimentCompareDetailsDialog.tsx:1-50]()

---

# Page: AI Assistant (PxI) Interface

# AI Assistant (PxI) Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/phoenix/pxi.mdx](docs/phoenix/pxi.mdx)
- [js/app/src/components/agent/agentCuratedModels.ts](js/app/src/components/agent/agentCuratedModels.ts)
- [js/app/src/components/core/overlay/useDefaultDrawerSize.ts](js/app/src/components/core/overlay/useDefaultDrawerSize.ts)
- [js/app/src/components/filter/ai/AIQueryModelPicker.tsx](js/app/src/components/filter/ai/AIQueryModelPicker.tsx)
- [js/app/src/components/filter/ai/generateFilterCondition.ts](js/app/src/components/filter/ai/generateFilterCondition.ts)
- [js/app/src/components/filter/ai/serverModel.ts](js/app/src/components/filter/ai/serverModel.ts)
- [js/app/src/components/filter/useDSLFilterConditionHistory.ts](js/app/src/components/filter/useDSLFilterConditionHistory.ts)
- [js/app/src/components/generative/serverLanguageModel.ts](js/app/src/components/generative/serverLanguageModel.ts)
- [js/app/src/components/nav/VersionUpdateNotice.tsx](js/app/src/components/nav/VersionUpdateNotice.tsx)
- [js/app/src/constants/index.ts](js/app/src/constants/index.ts)
- [js/app/src/constants/storageConstants.ts](js/app/src/constants/storageConstants.ts)
- [js/app/src/contexts/DatasetsTableContext.tsx](js/app/src/contexts/DatasetsTableContext.tsx)
- [js/app/src/contexts/FeatureFlagsContext.tsx](js/app/src/contexts/FeatureFlagsContext.tsx)
- [js/app/src/contexts/PromptsTableContext.tsx](js/app/src/contexts/PromptsTableContext.tsx)
- [js/app/src/pages/chat/ChatPage.tsx](js/app/src/pages/chat/ChatPage.tsx)
- [js/app/src/pages/chat/ChatParametersSidebar.tsx](js/app/src/pages/chat/ChatParametersSidebar.tsx)
- [js/app/src/pages/chat/chatModel.ts](js/app/src/pages/chat/chatModel.ts)
- [js/app/src/pages/chat/chatParameters.ts](js/app/src/pages/chat/chatParameters.ts)
- [js/app/src/pages/chat/index.tsx](js/app/src/pages/chat/index.tsx)
- [js/app/src/pages/chat/useDirectChat.ts](js/app/src/pages/chat/useDirectChat.ts)
- [js/app/src/pages/index.tsx](js/app/src/pages/index.tsx)
- [js/app/src/pages/settings/SettingsAgentsPage.tsx](js/app/src/pages/settings/SettingsAgentsPage.tsx)
- [js/packages/phoenix-cli/src/pxi/index.tsx](js/packages/phoenix-cli/src/pxi/index.tsx)
- [js/packages/phoenix-cli/src/pxi/preflight.ts](js/packages/phoenix-cli/src/pxi/preflight.ts)
- [js/packages/phoenix-cli/test/pxiPreflight.test.ts](js/packages/phoenix-cli/test/pxiPreflight.test.ts)
- [js/packages/phoenix-client/examples/list_datasets.ts](js/packages/phoenix-client/examples/list_datasets.ts)
- [js/packages/phoenix-client/src/client.ts](js/packages/phoenix-client/src/client.ts)
- [js/packages/phoenix-client/src/index.ts](js/packages/phoenix-client/src/index.ts)
- [js/packages/phoenix-client/test/client.test.ts](js/packages/phoenix-client/test/client.test.ts)
- [js/packages/phoenix-client/tsconfig.esm.json](js/packages/phoenix-client/tsconfig.esm.json)
- [js/packages/phoenix-client/tsconfig.json](js/packages/phoenix-client/tsconfig.json)
- [js/tsconfig.base.esm.json](js/tsconfig.base.esm.json)
- [js/tsconfig.base.json](js/tsconfig.base.json)

</details>



The Phoenix Intelligence (PxI) interface provides a built-in AI assistant chat system integrated directly into the Phoenix frontend UI and backed by a robust runtime and client configuration layer. It enables users to interact with their observability data via natural language, perform ad hoc investigations, query traces, spans, and datasets, and execute operations through strongly-typed client abstractions and generative UI components.

This page documents the technical details of the PxI interface, covering the React chat components in `js/app/src/pages/chat/`, the direct chat hook (`useDirectChat.ts`), chat parameters (`chatParameters.ts`), the PXI model preflight and CLI runtime options (`js/packages/phoenix-cli/src/pxi/preflight.ts`), and assistant settings integration (`SettingsAgentsPage.tsx`).

Sources: [docs/phoenix/pxi.mdx:1-18](), [js/app/src/pages/chat/ChatPage.tsx:1-120](), [js/app/src/pages/chat/useDirectChat.ts:1-60](), [js/packages/phoenix-cli/src/pxi/preflight.ts:35-62]()

---

## Frontend Chat Architecture & Direct Chat Hook

The frontend chat experience is driven by React components and custom hooks that manage conversation state, streaming responses from the AI SDK (`streamText`), model parameters, and token usage tracking.

### Key Frontend Modules

- **`ChatPage.tsx`**: Renders the main chat layout, message scrolling containers, empty states with animated entry transitions, and input action toolbars [js/app/src/pages/chat/ChatPage.tsx:88-235]().
- **`useDirectChat.ts`**: Manages message history, model execution streams via `streamAssistantResponse()`, error unwrapping (`getChatErrorMessage`), browser-based model readiness (`ensureBrowserModelReady`), and cumulative usage recording (`recordChatUsage`) [js/app/src/pages/chat/useDirectChat.ts:1-215]().
- **`chatParameters.ts`**: Defines system prompts and sampling knobs (`temperature`, `topP`, `maxOutputTokens`) mapped onto the AI SDK's call settings via `toChatCallSettings()` [js/app/src/pages/chat/chatParameters.ts:8-39]().

```mermaid
flowchart TD
    subgraph Frontend_UI_Space["Frontend UI Space"]
        ChatPageView["ChatPage.tsx (js/app/src/pages/chat/ChatPage.tsx)"]
        ChatParams["ChatParametersSidebar (js/app/src/pages/chat/ChatParametersSidebar.tsx)"]
    end

    subgraph Hook_Logic_Space["Hook Logic Space"]
        UseDirectChat["useDirectChat (js/app/src/pages/chat/useDirectChat.ts)"]
        ModelMapper["toChatCallSettings() (js/app/src/pages/chat/chatParameters.ts)"]
    end

    subgraph AI_SDK_Space["AI SDK & Model Space"]
        StreamText["streamText() (ai)"]
        ChatModel["createChatModel() (js/app/src/pages/chat/chatModel.ts)"]
    end

    ChatPageView --> UseDirectChat
    ChatParams --> ModelMapper
    UseDirectChat --> ChatModel
    UseDirectChat --> StreamText
    ModelMapper --> StreamText
```

Sources: [js/app/src/pages/chat/ChatPage.tsx:88-235](), [js/app/src/pages/chat/useDirectChat.ts:1-215](), [js/app/src/pages/chat/chatParameters.ts:8-39]()

---

## Data Flow: Natural Language to Code Entities

The PxI request lifecycle bridges user natural language input with underlying model inference, prompt generation, and filter condition translation.

```mermaid
flowchart TD
    subgraph Natural_Language_Space["Natural Language Space"]
        UserNL["User natural language input: 'llm spans that errored'"]
        PromptInput["PromptInputComponent (js/app/src/pages/chat/ChatPage.tsx)"]
    end

    subgraph Runtime_And_Model_Space["Runtime & Model Space"]
        GenFilter["generateFilterCondition() (js/app/src/components/filter/ai/generateFilterCondition.ts)"]
        StreamExpr["streamExpression() (ai)"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        AIQuerySysPrompt["buildAIQuerySystemPrompt() (js/app/src/components/filter/ai/buildAIQueryPrompt.ts)"]
        ExtractExpr["extractFilterExpression() (js/app/src/components/filter/ai/extractFilterExpression.ts)"]
        ValidationPipe["DSLFilterConditionValidationResult"]
    end

    UserNL --> PromptInput
    PromptInput --> GenFilter
    GenFilter --> AIQuerySysPrompt
    GenFilter --> StreamExpr
    StreamExpr --> ExtractExpr
    ExtractExpr --> ValidationPipe
```

Sources: [js/app/src/pages/chat/ChatPage.tsx:1-235](), [js/app/src/components/filter/ai/generateFilterCondition.ts:15-115](), [js/app/src/components/filter/ai/generateFilterCondition.ts:126-194]()

---

## Model Preflight and CLI Runtime Options

Before launching sessions or running queries against hosted or custom providers, PxI executes preflight checks to validate provider dependencies, server credentials, and model availability.

### Preflight Validation Pipeline

- **`PXI_MODEL_PREFLIGHT_QUERY`**: A GraphQL query fetching installed `modelProviders`, configured `playgroundModels`, and `generativeModelCustomProviders` [js/packages/phoenix-cli/src/pxi/preflight.ts:35-62]().
- **`resolveRestoredPxiModelSelection()`**: Evaluates persisted model selections against the server catalog, ensuring stale models generate clear warnings rather than silent request failures [js/packages/phoenix-cli/test/pxiPreflight.test.ts:157-233]().

```mermaid
flowchart TD
    subgraph Preflight_Execution["Preflight Execution"]
        StartPreflight["runPxiModelPreflight() (js/packages/phoenix-cli/src/pxi/preflight.ts)"]
        QueryGraph["PXI_MODEL_PREFLIGHT_QUERY"]
    end

    subgraph Catalog_Evaluation["Catalog Evaluation"]
        CheckProviders["modelProviders & credentialsSet"]
        CheckPlayground["playgroundModels & customProviders"]
        ResolveSelection["resolveRestoredPxiModelSelection()"]
    end

    subgraph Outcome_Space["Outcome Space"]
        ValidModel["Valid Model Selection Confirmed"]
        StaleWarning["Stale Model Warning / Fallback Error"]
    end

    StartPreflight --> QueryGraph
    QueryGraph --> CheckProviders
    QueryGraph --> CheckPlayground
    CheckProviders --> ResolveSelection
    CheckPlayground --> ResolveSelection
    ResolveSelection --> ValidModel
    ResolveSelection --> StaleWarning
```

Sources: [js/packages/phoenix-cli/src/pxi/preflight.ts:35-62](), [js/packages/phoenix-cli/test/pxiPreflight.test.ts:157-233]()

---

## Settings and Feature Flags Integration

The assistant configuration is exposed through dedicated settings pages and runtime feature flag switches.

### Assistant Settings & Feature Management

- **`SettingsAgentsPage`**: Renders the tabbed shell for assistant settings under `/settings/agents`, leveraging `SettingsAgentsShared` routing helpers [js/app/src/pages/settings/SettingsAgentsPage.tsx:32-76]().
- **`FeatureFlagsContext`**: Manages pre-release and experimental feature toggles persisted in `localStorage` under `FEATURE_FLAGS_STORAGE_KEY` with keyboard shortcuts (`ctrl+shift+f`) for inspection [js/app/src/contexts/FeatureFlagsContext.tsx:28-64]().

Sources: [js/app/src/pages/settings/SettingsAgentsPage.tsx:32-76](), [js/app/src/contexts/FeatureFlagsContext.tsx:28-64]()

---

# Page: Feature Systems

# Feature Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/data/generate_traces.py](scripts/data/generate_traces.py)
- [src/phoenix/server/api/context.py](src/phoenix/server/api/context.py)
- [src/phoenix/server/api/dataloaders/__init__.py](src/phoenix/server/api/dataloaders/__init__.py)
- [src/phoenix/server/api/types/Experiment.py](src/phoenix/server/api/types/Experiment.py)
- [src/phoenix/server/api/types/MimeType.py](src/phoenix/server/api/types/MimeType.py)
- [src/phoenix/server/api/types/Project.py](src/phoenix/server/api/types/Project.py)
- [src/phoenix/server/api/types/ProjectSession.py](src/phoenix/server/api/types/ProjectSession.py)
- [src/phoenix/server/api/types/Span.py](src/phoenix/server/api/types/Span.py)
- [src/phoenix/server/api/types/Trace.py](src/phoenix/server/api/types/Trace.py)
- [src/phoenix/trace/schemas.py](src/phoenix/trace/schemas.py)
- [src/phoenix/trace/span_json_decoder.py](src/phoenix/trace/span_json_decoder.py)
- [src/phoenix/trace/span_json_encoder.py](src/phoenix/trace/span_json_encoder.py)
- [tests/unit/_helpers.py](tests/unit/_helpers.py)
- [tests/unit/server/api/types/test_Experiment.py](tests/unit/server/api/types/test_Experiment.py)
- [tests/unit/server/api/types/test_Project.py](tests/unit/server/api/types/test_Project.py)
- [tests/unit/server/api/types/test_ProjectSession.py](tests/unit/server/api/types/test_ProjectSession.py)
- [tests/unit/server/api/types/test_Trace.py](tests/unit/server/api/types/test_Trace.py)

</details>



This document provides a high-level overview of Phoenix's major feature areas and how they integrate across client libraries, server components, and the user interface. Phoenix's functionality is organized into primary feature systems that work together to provide comprehensive AI observability, evaluation, and experimentation capabilities.

For detailed information about each system:
- Tracing and instrumentation setup: see [Tracing & Observability](#5.1)
- Evaluation framework implementation: see [Evaluation Framework](#5.2)
- Dataset and experiment management: see [Datasets & Experiments](#5.3)
- Prompt versioning and templating: see [Prompt Management](#5.4)
- LLM Playground and provider abstraction: see [Playground System](#5.5)
- AI Agent Backend: see [AI Agent Backend (PxI)](#5.6)
- Sessions and Annotations: see [Sessions & Annotations](#5.7)

## Feature System Architecture

Phoenix is organized into major feature systems that span the entire stack from client instrumentation to server storage to UI visualization. The following diagram bridges natural language feature spaces to underlying code entities:

Title: Feature System Architecture

```mermaid
graph TB
    subgraph "Feature Systems (Natural Language Space)"
        Tracing["Tracing & Observability"]
        Evals["Evaluation Framework"]
        Datasets["Datasets & Experiments"]
        Prompts["Prompt Management"]
        Playground["Playground System"]
        AIAgent["AI Agent Backend (PxI)"]
        Sessions["Sessions & Annotations"]
    end

    subgraph "Client Entities (Code Space)"
        PyClient["[Client SDK] PhoenixClient"]
        PyOtel["[arize-phoenix-otel] register_phoenix_otel()"]
        PyEvals["[arize-phoenix-evals] Evaluator"]
    end

    subgraph "Server Entities (Code Space)"
        FastAPIApp["[src/phoenix/server/app.py] create_app()"]
        GraphQLAPI["[src/phoenix/server/api/schema.py] build_graphql_schema()"]
        RESTAPI["[src/phoenix/server/api/routers/v1/__init__.py] v1_router"]
        DBModels["[src/phoenix/db/models.py] SQLAlchemy Models"]
        AgentRouter["[src/phoenix/server/api/routers/agents.py] create_agents_router()"]
    end

    Tracing --> PyOtel
    Evals --> PyEvals
    Datasets --> PyClient
    Prompts --> PyClient
    Playground --> PyClient
    AIAgent --> AgentRouter
    Sessions --> PyClient

    PyClient --> GraphQLAPI
    PyClient --> RESTAPI
    AgentRouter --> DBModels
    GraphQLAPI --> DBModels
    RESTAPI --> DBModels
```

Sources:  
[src/phoenix/server/app.py:97-115](),  
[src/phoenix/server/api/context.py:41-61](),  
[src/phoenix/db/models.py:1-100]()

## Core Feature Overviews

### Tracing & Observability

Phoenix provides an OpenTelemetry-native tracing backend that ingests spans via the OTLP protocol over gRPC and HTTP [scripts/data/generate_traces.py:24-29](). It organizes spans into traces, which are grouped by projects representing different environments or applications. The tracing system supports complex AI architectures—such as Retrieval-Augmented Generation (RAG) pipelines and multi-agent workflows—by capturing detailed span attributes including inputs, outputs, intermediate steps, and metadata [scripts/data/generate_traces.py:114-158]().

Span types are categorized using the `SpanKind` enum (`[src/phoenix/server/api/types/Span.py:57-82]()`, `[src/phoenix/trace/schemas.py:28-56]()`) with values like `CHAIN`, `LLM`, `TOOL`, and `AGENT`, facilitating precise instrumentation and analysis of different stages in an AI pipeline. Status codes of spans are mapped via the `SpanStatusCode` enum (`[src/phoenix/server/api/types/Span.py:91-99]`, `[src/phoenix/trace/schemas.py:13-26]()`) to represent success, error, or unset statuses.

For details, see [Tracing & Observability](#5.1).

Sources:  
[src/phoenix/server/api/types/Span.py:57-99](),  
[src/phoenix/trace/schemas.py:13-56](),  
[scripts/data/generate_traces.py:24-158]()

### Evaluation Framework

The evaluation system supports running automated assessments on traces and datasets using multiple evaluator types, including LLM-based, code-based, and heuristic evaluators. Evaluators transform span and trace data into evaluation inputs via input mapping functions and use templates to generate evaluation prompts.

Evaluation results are stored as annotations associated with spans, traces, or sessions, allowing rich feedback and metric computation. Phoenix provides prebuilt classification evaluator configurations under prompt templates for standardized criteria.

For details, see [Evaluation Framework](#5.2).

Sources:  
[src/phoenix/server/api/dataloaders/__init__.py:18-23]()

### Datasets & Experiments

Phoenix supports version-controlled datasets comprising example entities. These datasets can be split into training/testing subsets with labeling support to facilitate systematic experimentation.

The experimentation framework runs defined tasks—such as prompt versions or evaluators—against dataset examples, recording results as `ExperimentRun` entities. Experiment lifecycle management, including execution and pruning of obsolete experiments, is handled by background components like the `ExperimentRunner` (`[src/phoenix/server/api/context.py:47]()`).

For details, see [Datasets & Experiments](#5.3).

Sources:  
[src/phoenix/server/api/context.py:40-49](),  
[src/phoenix/server/api/types/Experiment.py:46-53]()

### Prompt Management

Prompt management provides centralized versioning, templating, and tagging for prompt assets. The prompt system treats prompts as first-class entities with multiple versions defined via `PromptVersion`. Prompts include rich templates supporting complex conversation structures, tool calls, and variable placeholders.

Prompts can be linked to evaluators and experiments for repeatable testing, and SDK helpers in the client libraries simplify prompt application at runtime.

For details, see [Prompt Management](#5.4).

Sources:  
[src/phoenix/server/api/dataloaders/__init__.py:69-74]()

### Playground System

The Playground is an interactive environment for developers to test prompt variations and model responses in real-time. It abstracts multiple LLM providers including OpenAI, Anthropic, Google, and AWS Bedrock via unified client abstractions that support streaming token-by-token responses over GraphQL subscriptions.

The Playground manages rate limiting, provider initialization, and exposes registries for custom provider integrations.

For details, see [Playground System](#5.5).

Sources:  
[src/phoenix/server/api/dataloaders/__init__.py:76-77]()

### AI Agent Backend (PxI)

Phoenix Intelligence (PxI) is the server-side AI agent backend enabling intelligent automation, conversational flows, and tool orchestration. It includes agent factories and OpenInference wrappers for creating agents with selected language models and registered tools.

Context resolution facilitates retrieving relevant knowledge and session context for agent decisions. The system exposes `/agents` REST endpoints for agent interactions and introspection, along with evaluation harnesses.

For details, see [AI Agent Backend (PxI)](#5.6).

Sources:  
[src/phoenix/server/api/context.py:48-49]()

### Sessions & Annotations

Sessions group related traces into multi-turn conversational contexts as `ProjectSession` objects (`[src/phoenix/server/api/types/ProjectSession.py:42-43]()`), providing structured views into conversation history and AI interactions.

Annotations provide a flexible mechanism to attach metadata, feedback, labels, and evaluation results at the level of spans (`[src/phoenix/server/api/types/Span.py:43]()`), traces (`[src/phoenix/server/api/types/Trace.py:37]()`), or sessions. Annotation configurations define schemas for annotation types and usage contexts, and session filter APIs enable filtering sessions by annotation attributes (`[src/phoenix/server/api/types/Project.py:85-91]()`).

For details, see [Sessions & Annotations](#5.7).

Sources:  
[src/phoenix/server/api/types/ProjectSession.py:42-43](),  
[src/phoenix/server/api/types/Span.py:43](),  
[src/phoenix/server/api/types/Trace.py:37](),  
[src/phoenix/server/api/types/Project.py:85-91]()

## Data Model Integration

The feature systems are unified by a shared database schema managed with SQLAlchemy ORM models. The following table shows key domain entities per feature system and their approximate database tables:

| Feature Area | Primary Code Entities | Database Table (Approximate) |
|---|---|---|
| **Tracing** | `Span`, `Trace`, `Project` | `spans`, `traces`, `projects` |
| **Evaluations** | `SpanAnnotation`, `TraceAnnotation`, `Evaluator` | `span_annotations`, `trace_annotations`, `evaluators` |
| **Experiments** | `Dataset`, `Experiment`, `ExperimentRun` | `datasets`, `experiments`, `experiment_runs` |
| **Prompts** | `Prompt`, `PromptVersion` | `prompts`, `prompt_versions` |
| **Sessions** | `ProjectSession` | `project_sessions` |

Sources:  
[src/phoenix/db/models.py:1-100](),  
[src/phoenix/server/api/types/Project.py:25-30]()

## Cross-System Data Flow Example

The following sequence diagram bridges natural language runtime concepts to specific code entities across client, server, and database layers:

Title: Cross-System Data Flow

```mermaid
sequenceDiagram
    participant User as "User (Client/UI)"
    participant Sub as "GraphQL Resolver<br/>[src/phoenix/server/api/types/Trace.py]"
    participant SpanType as "Span Node Model<br/>[src/phoenix/server/api/types/Span.py]"
    participant ContextObj as "GraphQL Context<br/>[src/phoenix/server/api/context.py]"
    participant DB as "Database Layer<br/>[src/phoenix/db/models.py]"

    User->>Sub: "Query trace spans"
    Sub->>SpanType: "Resolve span fields"
    SpanType->>ContextObj: "Access DataLoaders via Context"
    ContextObj->>DB: "Execute SQLAlchemy queries"
    DB-->>Sub: "Return span records"
    Sub-->>User: "Return structured JSON response"
```

Sources:  
[src/phoenix/server/api/context.py:41-61](),  
[src/phoenix/server/api/types/Span.py:128-146](),  
[src/phoenix/server/api/types/Trace.py:68-88]()

## Common Infrastructure Features

### Cost Tracking

Phoenix estimates token usage and cost metrics for generative model spans via `SpanCostCalculator` (`[src/phoenix/server/api/context.py:46]()`), which runs asynchronously to process spans in batches. It relies on model stores and pricing manifests to maintain the cost and pricing information of supported LLM models.

Token usage and cost information is stored in related span cost tables and summarized per project, session, or experiment.

Sources:  
[src/phoenix/server/api/context.py:41-48]()

### Authentication & Authorization

A unified authentication mechanism protects all feature systems. Request contexts (`[src/phoenix/server/api/context.py:41-61]()`) carry user identities (`[src/phoenix/server/api/context.py:108-116]()`) and permission constraints to enforce access control across API layers.

Sources:  
[src/phoenix/server/api/context.py:41-116]()

### DML Events and Real-Time Updates

Phoenix employs event queue abstractions (`[src/phoenix/server/api/context.py:53]()`) to broadcast database insert, update, and delete events throughout the system. This event-driven mechanism enables real-time UI updates via GraphQL subscriptions, ensuring that client UIs reflect the latest state of traces, annotations, and experiments seamlessly.

Sources:  
[src/phoenix/server/api/context.py:41-53]()

---

# Page: Tracing & Observability

# Tracing & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/PROMPT.md](docs/PROMPT.md)
- [docs/phoenix/cookbook/ai-engineering-workflows/iterative-evaluation-and-experimentation-workflow-python.mdx](docs/phoenix/cookbook/ai-engineering-workflows/iterative-evaluation-and-experimentation-workflow-python.mdx)
- [docs/phoenix/cookbook/tracing/claude-managed-agents-guide.mdx](docs/phoenix/cookbook/tracing/claude-managed-agents-guide.mdx)
- [docs/phoenix/cookbook/tracing/cookbooks.mdx](docs/phoenix/cookbook/tracing/cookbooks.mdx)
- [docs/phoenix/integrations/llm-providers/anthropic.mdx](docs/phoenix/integrations/llm-providers/anthropic.mdx)
- [docs/phoenix/integrations/platforms/claude-managed-agents.mdx](docs/phoenix/integrations/platforms/claude-managed-agents.mdx)
- [docs/phoenix/integrations/platforms/claude-managed-agents/claude-managed-agents-tracing.mdx](docs/phoenix/integrations/platforms/claude-managed-agents/claude-managed-agents-tracing.mdx)
- [docs/phoenix/sdk-api-reference/typescript/arizeai-phoenix-otel.mdx](docs/phoenix/sdk-api-reference/typescript/arizeai-phoenix-otel.mdx)
- [docs/phoenix/sdk-api-reference/typescript/packages/phoenix-otel/manual-spans.mdx](docs/phoenix/sdk-api-reference/typescript/packages/phoenix-otel/manual-spans.mdx)
- [docs/phoenix/tracing/how-to-tracing/add-metadata/customize-spans.mdx](docs/phoenix/tracing/how-to-tracing/add-metadata/customize-spans.mdx)
- [docs/phoenix/tracing/how-to-tracing/add-metadata/instrumenting-prompt-templates-and-prompt-variables.mdx](docs/phoenix/tracing/how-to-tracing/add-metadata/instrumenting-prompt-templates-and-prompt-variables.mdx)
- [docs/phoenix/tracing/how-to-tracing/advanced/masking-span-attributes.mdx](docs/phoenix/tracing/how-to-tracing/advanced/masking-span-attributes.mdx)
- [docs/phoenix/tracing/how-to-tracing/setup-tracing/instrument.mdx](docs/phoenix/tracing/how-to-tracing/setup-tracing/instrument.mdx)
- [docs/phoenix/tracing/how-to-tracing/setup-tracing/setup-sessions.mdx](docs/phoenix/tracing/how-to-tracing/setup-tracing/setup-sessions.mdx)
- [docs/phoenix/tracing/tutorial.mdx](docs/phoenix/tracing/tutorial.mdx)
- [docs/phoenix/tracing/tutorial/annotations-and-evaluations.mdx](docs/phoenix/tracing/tutorial/annotations-and-evaluations.mdx)
- [docs/phoenix/tracing/tutorial/sessions.mdx](docs/phoenix/tracing/tutorial/sessions.mdx)
- [docs/phoenix/tracing/tutorial/your-first-traces.mdx](docs/phoenix/tracing/tutorial/your-first-traces.mdx)
- [internal_docs/specs/span-filter-dsl.md](internal_docs/specs/span-filter-dsl.md)
- [js/app/src/agent/uiOperations/operations/spansFilter.ts](js/app/src/agent/uiOperations/operations/spansFilter.ts)
- [js/app/src/pages/project/traceFilterDSL.ts](js/app/src/pages/project/traceFilterDSL.ts)
- [js/packages/phoenix-otel/test/suppressTracing.test.ts](js/packages/phoenix-otel/test/suppressTracing.test.ts)
- [src/phoenix/exceptions.py](src/phoenix/exceptions.py)
- [src/phoenix/server/api/helpers/experiment_run_filters.py](src/phoenix/server/api/helpers/experiment_run_filters.py)
- [src/phoenix/server/api/input_types/SpanSort.py](src/phoenix/server/api/input_types/SpanSort.py)
- [src/phoenix/server/api/types/FilterVocabularyTerm.py](src/phoenix/server/api/types/FilterVocabularyTerm.py)
- [src/phoenix/trace/dsl/filter.py](src/phoenix/trace/dsl/filter.py)
- [src/phoenix/trace/dsl/query.py](src/phoenix/trace/dsl/query.py)
- [src/phoenix/trace/gen_ai/conversion.py](src/phoenix/trace/gen_ai/conversion.py)
- [src/phoenix/trace/span_evaluations.py](src/phoenix/trace/span_evaluations.py)
- [src/phoenix/trace/trace_dataset.py](src/phoenix/trace/trace_dataset.py)
- [tests/unit/server/api/helpers/__snapshots__/test_experiment_run_filters.ambr](tests/unit/server/api/helpers/__snapshots__/test_experiment_run_filters.ambr)
- [tests/unit/server/api/helpers/test_experiment_run_filters.py](tests/unit/server/api/helpers/test_experiment_run_filters.py)
- [tests/unit/server/api/types/test_Trace_span_aggregates.py](tests/unit/server/api/types/test_Trace_span_aggregates.py)
- [tests/unit/server/test_session_filters.py](tests/unit/server/test_session_filters.py)
- [tests/unit/server/test_trace_filters.py](tests/unit/server/test_trace_filters.py)
- [tests/unit/trace/dsl/test_filter.py](tests/unit/trace/dsl/test_filter.py)
- [tests/unit/trace/dsl/test_filter_error_messages.py](tests/unit/trace/dsl/test_filter_error_messages.py)
- [tests/unit/trace/dsl/test_filter_span_cost.py](tests/unit/trace/dsl/test_filter_span_cost.py)
- [tests/unit/trace/dsl/test_filter_spec_conformance.py](tests/unit/trace/dsl/test_filter_spec_conformance.py)
- [tests/unit/trace/dsl/test_query.py](tests/unit/trace/dsl/test_query.py)
- [tests/unit/trace/dsl/test_session_filter.py](tests/unit/trace/dsl/test_session_filter.py)
- [tests/unit/trace/dsl/test_session_filter_semantics.py](tests/unit/trace/dsl/test_session_filter_semantics.py)
- [tests/unit/trace/gen_ai/test_conversion.py](tests/unit/trace/gen_ai/test_conversion.py)
- [tests/unit/trace/test_span_evaluations.py](tests/unit/trace/test_span_evaluations.py)
- [tests/unit/trace/test_trace_dataset.py](tests/unit/trace/test_trace_dataset.py)
- [tutorials/tracing/python_tracing_quickstart.ipynb](tutorials/tracing/python_tracing_quickstart.ipynb)

</details>



## Purpose and Scope

This document explains the tracing and observability architecture within Phoenix. It covers how Phoenix integrates OpenTelemetry (OTel) for instrumenting AI applications, the OTLP span ingestion pipeline, trace storage models, OpenInference semantic conventions, span kinds, the `TraceDataset` abstraction, and the custom Python AST-based domain-specific language (DSL) filter system.

Sources: `[src/phoenix/trace/otel.py:97-134]()`, `[src/phoenix/trace/dsl/filter.py:1-126]()`, `[src/phoenix/trace/trace_dataset.py:101-166]()`

---

## Architecture Overview

Phoenix adopts OpenTelemetry (OTel) standards and the OTLP protocol over HTTP and gRPC to collect distributed trace data from instrumented AI applications. The ingestion pipeline buffers and batch-inserts spans into relational databases via SQLAlchemy ORM models, while triggering asynchronous cost calculation and event emission.

```mermaid
graph TB
    subgraph "ApplicationLayer"
        InstrumentedApplication["InstrumentedApplication"]
        arizephoenixotel["arize-phoenix-otel<br>(src/phoenix/trace/otel.py)"]
        arizeapiphoenixotel["@arizeai/phoenix-otel"]
        openinferenceinstrumentation["openinference-instrumentation-*"]
    end

    subgraph "PhoenixServer"
        HTTPEndpoint["HTTPEndpoint<br>:6006/v1/traces"]
        GRPCEndpoint["GRPCEndpoint<br>:4317"]
        SpanQueue["SpanQueue<br>(_enqueue_span)"]
        BulkInserter["BulkInserter<br>(phoenix.db.bulk_inserter)"]
        EventQueue["EventQueue<br>(DmlEvent)"]
        SpanCostCalculator["SpanCostCalculator<br>(phoenix.server.daemons.span_cost_calculator.py)"]
    end

    subgraph "StorageLayer"
        SQLAlchemyORM["Database<br>(SQLAlchemy ORM)"]
        modelsSpan["models.Span<br>(src/phoenix/db/models.py)"]
        modelsTrace["models.Trace"]
        modelsProject["models.Project"]
    end

    InstrumentedApplication -->|"uses"| arizephoenixotel
    InstrumentedApplication -->|"uses"| arizeapiphoenixotel
    InstrumentedApplication -->|"uses"| openinferenceinstrumentation

    arizephoenixotel -->|"OTLP/HTTP"| HTTPEndpoint
    arizephoenixotel -->|"OTLP/gRPC"| GRPCEndpoint
    arizeapiphoenixotel -->|"OTLP/HTTP"| HTTPEndpoint
    arizeapiphoenixotel -->|"OTLP/gRPC"| GRPCEndpoint
    openinferenceinstrumentation -->|"OTLP"| HTTPEndpoint
    openinferenceinstrumentation -->|"OTLP"| GRPCEndpoint

    HTTPEndpoint --> SpanQueue
    GRPCEndpoint --> SpanQueue

    SpanQueue -->|"_enqueue_span()"| BulkInserter

    BulkInserter -->|"insert_span()"| SQLAlchemyORM
    SQLAlchemyORM --> modelsSpan
    SQLAlchemyORM --> modelsTrace
    SQLAlchemyORM --> modelsProject

    BulkInserter -->|"Emit DmlEvent"| EventQueue
    EventQueue --> SpanCostCalculator
    SpanCostCalculator --> SQLAlchemyORM
```
**Diagram: Phoenix Tracing Architecture (Natural Language to Code Entity Space)**

Sources: `[src/phoenix/trace/otel.py:97-134]()`, `[docs/phoenix/tracing/how-to-tracing/setup-tracing/instrument.mdx:61-84]()`

---

## Phoenix OTEL Packages and Span Ingestion

Phoenix provides native OpenTelemetry integration packages (`arize-phoenix-otel` in Python and `@arizeai/phoenix-otel` in TypeScript) to simplify configuration and trace exporting.

### Python OTLP Decoding (`src/phoenix/trace/otel.py`)
Incoming OTLP protocol buffers are decoded into Phoenix `Span` domain objects. The function `decode_otlp_span` extracts identifiers, timestamps, attributes, events, and status codes:

- **Identifiers:** Hexadecimal encoding is decoded for trace IDs and span IDs (`_decode_identifier`).
- **Attributes:** Key-value pairs are coerced and unflattened (`decode_otlp_span`, `_merge_synthesized_attributes`).
- **GenAI Conversions:** OpenTelemetry GenAI semantic conventions (`gen_ai.*`) are automatically converted back into OpenInference attributes via `get_openinference_attributes` `[src/phoenix/trace/gen_ai/conversion.py:67-91]()`.

Sources: `[src/phoenix/trace/otel.py:97-134]()`, `[src/phoenix/trace/gen_ai/conversion.py:67-91]()`

---

## Data Model & Trace Representation

Phoenix models spans, traces, and datasets using SQLAlchemy ORM models and pandas dataframes.

### Core Schemas (`phoenix.trace.schemas`)
- `Span`: Represents a single unit of execution containing:
  - `name`, `context` (`SpanContext` with `trace_id` and `span_id`), `span_kind`, `parent_id`, `start_time`, `end_time`.
  - `status_code`, `status_message`.
  - `attributes` (nested dictionary conforming to OpenInference conventions).
  - `events`: List of `SpanEvent` or `SpanException` items.

### TraceDataset (`phoenix.trace.trace_dataset`)
`TraceDataset` wraps a pandas DataFrame containing flattened representations of spans for bulk processing, evaluations, and visualization:
- Validates required columns (`REQUIRED_COLUMNS` including `name`, `span_kind`, `parent_id`, `start_time`, `end_time`, `context.span_id`, `context.trace_id`) `[src/phoenix/trace/trace_dataset.py:34-44]()`.
- Normalizes timestamps via `normalize_timestamps` and handles serialization conversions via `get_serializable_spans_dataframe` `[src/phoenix/trace/trace_dataset.py:59-98]()`.

Sources: `[src/phoenix/trace/trace_dataset.py:34-166]()`, `[tests/unit/trace/test_trace_dataset.py:35-48]()`

---

## OpenInference Semantic Conventions & Span Kinds

OpenInference extends OpenTelemetry semantic conventions with AI-specific attributes and span kinds.

### The Twelve Span Kinds
Span kinds drive UI icons and expected attribute sets:
- **`LLM`**: Calls to large language models.
- **`CHAIN`**: Orchestration workflows or component links.
- **`AGENT`**: Multi-step reasoning loops encompassing LLMs and tools.
- **`TOOL`**: External function or API calls.
- **`RETRIEVER`**: Vector store or document database queries.
- **`EMBEDDING`**: Text-to-vector encodings.
- **`RERANKER`**: Relevance-based document re-ordering.
- **`GUARDRAIL`**: Input/output policy validations.
- **`EVALUATOR`**: Evaluation execution.
- **`DECISION`**: Decision model routing and classification calls.
- **`PROMPT`**: Prompt templating and construction.
- **`UNKNOWN`**: Fallback kind.

Sources: `[src/phoenix/trace/gen_ai/conversion.py:16-20]()`

---

## Filtering System Using Custom DSL

Phoenix provides a domain-specific language (DSL) for filtering spans, traces, and sessions. Implemented in Python AST (`src/phoenix/trace/dsl/filter.py`), the DSL translates Python-like filter expressions into SQLAlchemy query criteria.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        FilterExpression["FilterExpression<br>(e.g. 'latency_ms > 1000 and span_kind == \"LLM\"')"]
    end

    subgraph "ASTParsingLayer"
        SpanFilterClass["SpanFilter<br>(src/phoenix/trace/dsl/filter.py)"]
        ASTParser["ast.parse(expression)<br>_get_attribute_keys_list()"]
    end

    subgraph "CodeEntitySpace"
        SQLColumnExpression["sqlalchemy.sql.expression.ColumnElement<br>SafeJsonFloat / SafeJsonBoolean"]
        SQLAlchemySession["sqlalchemy.orm.Session / Select<br>models.Span"]
        ResultSet["FilteredDatabaseResults"]
    end

    FilterExpression --> SpanFilterClass
    SpanFilterClass --> ASTParser
    ASTParser --> SQLColumnExpression
    SQLColumnExpression --> SQLAlchemySession
    SQLAlchemySession --> ResultSet
```
**Diagram: Span Filtering DSL Flow (Natural Language to Code Entity Space)**

### Implementation Details (`src/phoenix/trace/dsl/filter.py`)
- **AST Parsing:** Filter strings are parsed using Python's `ast` module, validating operations (comparisons, logical operators, membership, and null checks) `[tests/unit/trace/dsl/test_filter.py:1-85]()`.
- **Column Mappings:** Reserved identifiers like `span_kind`, `latency_ms`, `start_time`, `status_code`, and `parent_id` map directly to `models.Span` columns (`_STRING_NAMES`, `_FLOAT_NAMES`, `_DATETIME_NAMES`) `[src/phoenix/trace/dsl/filter.py:114-140]()`.
- **JSON Casting & Attributes:** Unstructured attributes and metadata are accessed dynamically and safely cast using helpers like `SafeJsonFloat` and `SafeJsonBoolean` `[src/phoenix/trace/dsl/filter.py:19-20]()`.
- **Aliasing:** Backward-compatibility mappings translate deprecated paths (e.g., `context.span_id` $\to$ `span_id`) `[src/phoenix/trace/dsl/filter.py:150-159]()`.

Sources: `[src/phoenix/trace/dsl/filter.py:1-164]()`, `[tests/unit/trace/dsl/test_filter.py:1-158]()`

---

## Observability Features and UI Components

Phoenix exposes tracing and observability data through rich React UI components and GraphQL/REST APIs:
- **Trace Tree & Span Details:** The trace hierarchy reconstructs parent-child execution hierarchies using `parent_id` properties. Span and trace views display inputs, outputs, token counts, and latency metrics.
- **Annotations & Evaluations:** Span and trace annotations enable viewing and editing annotations (scores, labels, explanations) across spans and traces.
- **Sorting & Metrics:** Table views support sorting by latency, token counts, evaluation scores, and total cost (`SpanColumn` in `[src/phoenix/server/api/input_types/SpanSort.py:18-31]()`).

Sources: `[src/phoenix/server/api/input_types/SpanSort.py:18-31]()`, `[src/phoenix/trace/span_evaluations.py:85-115]()`

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/phoenix/cookbook/datasets-and-experiments/summarization.mdx](docs/phoenix/cookbook/datasets-and-experiments/summarization.mdx)
- [docs/phoenix/cookbook/evaluation/code-readability-evaluation.mdx](docs/phoenix/cookbook/evaluation/code-readability-evaluation.mdx)
- [docs/phoenix/cookbook/evaluation/creating-a-custom-llm-evaluator-with-a-benchmark-dataset.mdx](docs/phoenix/cookbook/evaluation/creating-a-custom-llm-evaluator-with-a-benchmark-dataset.mdx)
- [docs/phoenix/cookbook/evaluation/evaluate-an-agent.mdx](docs/phoenix/cookbook/evaluation/evaluate-an-agent.mdx)
- [docs/phoenix/cookbook/evaluation/evaluate-rag.mdx](docs/phoenix/cookbook/evaluation/evaluate-rag.mdx)
- [docs/phoenix/cookbook/evaluation/openai-agents-sdk-cookbook.mdx](docs/phoenix/cookbook/evaluation/openai-agents-sdk-cookbook.mdx)
- [docs/phoenix/cookbook/prompt-engineering/optimizing-coding-agent-prompts-prompt-learning.mdx](docs/phoenix/cookbook/prompt-engineering/optimizing-coding-agent-prompts-prompt-learning.mdx)
- [docs/phoenix/datasets-and-experiments/quickstart-datasets.mdx](docs/phoenix/datasets-and-experiments/quickstart-datasets.mdx)
- [docs/phoenix/evaluation/concepts-evals/building-your-own-evals.mdx](docs/phoenix/evaluation/concepts-evals/building-your-own-evals.mdx)
- [docs/phoenix/evaluation/concepts-evals/evaluation-types.mdx](docs/phoenix/evaluation/concepts-evals/evaluation-types.mdx)
- [docs/phoenix/evaluation/concepts-evals/evaluators.mdx](docs/phoenix/evaluation/concepts-evals/evaluators.mdx)
- [docs/phoenix/evaluation/concepts-evals/input-mapping.mdx](docs/phoenix/evaluation/concepts-evals/input-mapping.mdx)
- [docs/phoenix/evaluation/concepts-evals/llm-as-a-judge.mdx](docs/phoenix/evaluation/concepts-evals/llm-as-a-judge.mdx)
- [docs/phoenix/evaluation/evals.mdx](docs/phoenix/evaluation/evals.mdx)
- [docs/phoenix/evaluation/how-to-evals/configuring-the-llm.mdx](docs/phoenix/evaluation/how-to-evals/configuring-the-llm.mdx)
- [docs/phoenix/evaluation/llm-evals.mdx](docs/phoenix/evaluation/llm-evals.mdx)
- [docs/phoenix/evaluation/pre-built-metrics.mdx](docs/phoenix/evaluation/pre-built-metrics.mdx)
- [docs/phoenix/evaluation/python-quickstart.mdx](docs/phoenix/evaluation/python-quickstart.mdx)
- [docs/phoenix/evaluation/typescript-quickstart.mdx](docs/phoenix/evaluation/typescript-quickstart.mdx)
- [docs/phoenix/integrations/llm-providers/amazon-bedrock/amazon-bedrock-evals.mdx](docs/phoenix/integrations/llm-providers/amazon-bedrock/amazon-bedrock-evals.mdx)
- [docs/phoenix/integrations/llm-providers/amazon-bedrock/amazon-bedrock-sdk-js.mdx](docs/phoenix/integrations/llm-providers/amazon-bedrock/amazon-bedrock-sdk-js.mdx)
- [docs/phoenix/integrations/llm-providers/amazon-bedrock/amazon-bedrock-tracing.mdx](docs/phoenix/integrations/llm-providers/amazon-bedrock/amazon-bedrock-tracing.mdx)
- [docs/phoenix/integrations/llm-providers/anthropic/anthropic-evals.mdx](docs/phoenix/integrations/llm-providers/anthropic/anthropic-evals.mdx)
- [docs/phoenix/integrations/llm-providers/anthropic/anthropic-sdk-typescript.mdx](docs/phoenix/integrations/llm-providers/anthropic/anthropic-sdk-typescript.mdx)
- [docs/phoenix/integrations/llm-providers/anthropic/anthropic-tracing.mdx](docs/phoenix/integrations/llm-providers/anthropic/anthropic-tracing.mdx)
- [docs/phoenix/integrations/llm-providers/litellm/litellm-evals.mdx](docs/phoenix/integrations/llm-providers/litellm/litellm-evals.mdx)
- [docs/phoenix/tracing/llm-traces.mdx](docs/phoenix/tracing/llm-traces.mdx)
- [js/packages/phoenix-evals/examples/faithfulness_example.ts](js/packages/phoenix-evals/examples/faithfulness_example.ts)
- [js/packages/phoenix-evals/src/__generated__/default_templates/index.ts](js/packages/phoenix-evals/src/__generated__/default_templates/index.ts)
- [js/packages/phoenix-evals/src/llm/index.ts](js/packages/phoenix-evals/src/llm/index.ts)
- [packages/phoenix-evals/src/phoenix/evals/__generated__/classification_evaluator_configs/__init__.py](packages/phoenix-evals/src/phoenix/evals/__generated__/classification_evaluator_configs/__init__.py)
- [packages/phoenix-evals/src/phoenix/evals/llm/adapters/json_schema.py](packages/phoenix-evals/src/phoenix/evals/llm/adapters/json_schema.py)
- [packages/phoenix-evals/src/phoenix/evals/llm/adapters/tool_calling.py](packages/phoenix-evals/src/phoenix/evals/llm/adapters/tool_calling.py)
- [packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py](packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py)
- [packages/phoenix-evals/tests/phoenix/evals/llm/adapters/anthropic/test_generate_text.py](packages/phoenix-evals/tests/phoenix/evals/llm/adapters/anthropic/test_generate_text.py)
- [packages/phoenix-evals/tests/phoenix/evals/llm/adapters/anthropic/test_native_output.py](packages/phoenix-evals/tests/phoenix/evals/llm/adapters/anthropic/test_native_output.py)
- [packages/phoenix-evals/tests/phoenix/evals/llm/adapters/anthropic/test_tool_choice.py](packages/phoenix-evals/tests/phoenix/evals/llm/adapters/anthropic/test_tool_choice.py)
- [packages/phoenix-evals/tests/phoenix/evals/llm/adapters/litellm/test_tool_choice.py](packages/phoenix-evals/tests/phoenix/evals/llm/adapters/litellm/test_tool_choice.py)
- [packages/phoenix-evals/tests/phoenix/evals/llm/adapters/test_json_schema.py](packages/phoenix-evals/tests/phoenix/evals/llm/adapters/test_json_schema.py)
- [packages/phoenix-evals/tests/phoenix/evals/metrics/test_classification_evaluators.py](packages/phoenix-evals/tests/phoenix/evals/metrics/test_classification_evaluators.py)
- [src/phoenix/__generated__/classification_evaluator_configs/__init__.py](src/phoenix/__generated__/classification_evaluator_configs/__init__.py)
- [src/phoenix/server/api/evaluators.py](src/phoenix/server/api/evaluators.py)
- [src/phoenix/server/api/helpers/evaluators.py](src/phoenix/server/api/helpers/evaluators.py)
- [src/phoenix/server/api/helpers/playground_clients.py](src/phoenix/server/api/helpers/playground_clients.py)
- [src/phoenix/server/api/input_types/EvaluatorPreviewInput.py](src/phoenix/server/api/input_types/EvaluatorPreviewInput.py)
- [src/phoenix/server/api/mutations/chat_mutations.py](src/phoenix/server/api/mutations/chat_mutations.py)
- [src/phoenix/server/api/subscriptions.py](src/phoenix/server/api/subscriptions.py)
- [src/phoenix/server/api/types/GenerativeProvider.py](src/phoenix/server/api/types/GenerativeProvider.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/unit/conftest.py](tests/unit/conftest.py)
- [tests/unit/server/api/helpers/test_evaluators.py](tests/unit/server/api/helpers/test_evaluators.py)
- [tests/unit/server/api/helpers/test_playground_clients.py](tests/unit/server/api/helpers/test_playground_clients.py)
- [tests/unit/server/api/mutations/test_evaluator_preview_mutation.py](tests/unit/server/api/mutations/test_evaluator_preview_mutation.py)
- [tests/unit/server/api/test_create_llm_evaluator_from_inline.py](tests/unit/server/api/test_create_llm_evaluator_from_inline.py)
- [tests/unit/server/api/test_subscriptions.py](tests/unit/server/api/test_subscriptions.py)
- [tests/unit/server/api/types/test_GenerativeProvider.py](tests/unit/server/api/types/test_GenerativeProvider.py)

</details>



## Purpose and Scope

The Evaluation Framework provides a comprehensive system to define, execute, and manage automated evaluators that assess the performance and behavior of LLM applications and code executions within Phoenix. It supports diverse evaluator types including:

- **LLM Evaluators**: Prompt-based evaluations leveraging generative language models from providers such as OpenAI, Anthropic, Google, Bedrock, and others (`src/phoenix/server/api/types/Evaluator.py:51-52`) [src/phoenix/server/api/types/Evaluator.py:51-52]().
- **Code Evaluators**: Execution of custom Python or TypeScript code within secure sandboxed environments for deterministic or programmatic evaluation metrics (`src/phoenix/server/api/types/Evaluator.py:53-53`) [src/phoenix/server/api/types/Evaluator.py:53-53]().
- **Built-in Evaluators**: Predefined standard evaluators implementing common metrics like hallucination detection, toxicity scoring, faithfulness, and more (`src/phoenix/server/api/types/Evaluator.py:54-54`) [src/phoenix/server/api/types/Evaluator.py:54-54]().
- **Flexible Input Mapping**: JSONPath-based and literal input mapping encapsulated by `EvaluatorInputMapping` allowing evaluation variables to be extracted or transformed from rich inputs including OpenTelemetry spans, traces, and dataset examples (`src/phoenix/server/api/types/Evaluator.py:58-63`) [src/phoenix/server/api/types/Evaluator.py:58-63]().

This evaluation framework underpins key Phoenix features including the Playground interactive interface, experiment execution, annotation management, and AI agent evaluation pipelines.

**Sources:**  
[src/phoenix/server/api/types/Evaluator.py:50-63]()

---

## Architecture Overview

The evaluation framework integrates closely with Phoenix's GraphQL API server and internal evaluator implementations. Evaluations are invoked primarily via GraphQL mutations and processed through concrete evaluator classes that produce scores or annotations persisted in the database.

### Evaluation Framework Architecture Diagram

```mermaid
graph TD
    subgraph "GraphQL API Layer"
        Mutations["phoenix.server.api.mutations.evaluator_mutations"]
        PreviewMutation["phoenix.server.api.mutations.chat_mutations"]
    end

    subgraph "Evaluator Classes (Python)"
        BaseEvaluator["phoenix.server.api.types.Evaluator.Evaluator"]
        CodeEvaluatorVersion["phoenix.server.api.types.Evaluator.CodeEvaluatorVersion"]
    end

    subgraph "Evaluators Data Models (DB & GraphQL Types)"
        InputMapping["phoenix.server.api.types.Evaluator.EvaluatorInputMapping"]
        EvaluatorKind["phoenix.server.api.types.Evaluator.EvaluatorKind"]
        OutputConfig["phoenix.db.types.annotation_configs.OutputConfigType"]
        SandboxConfig["phoenix.server.api.types.SandboxConfig.SandboxConfig"]
    end

    PreviewMutation --> Mutations
    Mutations --> |"evaluator_mutations.py"| EvaluatorKind
    Mutations --> |"resolve_mappings"| InputMapping
    Mutations --> |"validate_code_evaluator_sandbox_config"| SandboxConfig
    CodeEvaluatorVersion --> |"inference & versioning"| BaseEvaluator
    LLMEvaluator --> |"uses"| OutputConfig
```

This diagram connects the GraphQL API mutations with evaluator implementations and their associated data structures such as input mappings, annotations, and sandbox configuration for code execution.

**Sources:**  
[src/phoenix/server/api/mutations/evaluator_mutations.py:18-72](), [src/phoenix/server/api/types/Evaluator.py:50-102]()

---

## Evaluator Implementations

Phoenix implements three primary kinds of evaluators extending a shared abstract base class (`src/phoenix/server/api/types/Evaluator.py:71-73`) [src/phoenix/server/api/types/Evaluator.py:71-73]():

### LLMEvaluator

- Represents prompt-driven evaluators that interact with LLM APIs (`src/phoenix/server/api/types/Evaluator.py:52-52`) [src/phoenix/server/api/types/Evaluator.py:52-52]().
- Holds references to prompt versions and related invocation parameters (`tests/unit/server/api/types/test_Evaluator.py:31-46`) [tests/unit/server/api/types/test_Evaluator.py:31-46]().
- Validates prompt and output config consistency during creation/update (`src/phoenix/server/api/helpers/evaluators.py:41-42`) [src/phoenix/server/api/helpers/evaluators.py:41-42]().
- Executes evaluations by sending prompts, receiving responses, and parsing outputs into typed scores or annotations.

### CodeEvaluator

- Executes evaluation logic written in Python or TypeScript (`src/phoenix/server/api/types/Evaluator.py:53-53`) [src/phoenix/server/api/types/Evaluator.py:53-53]().
- Source code included with each evaluator version (`src/phoenix/server/api/types/Evaluator.py:132-132`) [src/phoenix/server/api/types/Evaluator.py:132-132]().
- Supports input schema inference via `_infer_code_evaluator_input_schema()` to validate inputs conformant with function signatures (`src/phoenix/server/api/types/Evaluator.py:137-145`) [src/phoenix/server/api/types/Evaluator.py:137-145]().
- Runs code securely within sandboxed environments validated by `_validate_code_evaluator_sandbox_config()` (`src/phoenix/server/api/mutations/evaluator_mutations.py:131-139`) [src/phoenix/server/api/mutations/evaluator_mutations.py:131-139]().
- Robust validation to ensure sandbox and evaluator language alignment (`src/phoenix/server/api/mutations/evaluator_mutations.py:172-172`) [src/phoenix/server/api/mutations/evaluator_mutations.py:172-172]().

### BuiltInEvaluator

- Wraps predefined evaluators implementing standard metrics (`src/phoenix/server/api/types/Evaluator.py:54-54`) [src/phoenix/server/api/types/Evaluator.py:54-54]().
- Accessed via key lookups internally.
- Provides evaluation functions embedded in Phoenix for common use cases.

**Sources:**  
[src/phoenix/server/api/types/Evaluator.py:50-145](), [src/phoenix/server/api/mutations/evaluator_mutations.py:131-172]()

---

## Input Mapping and Context Resolution

Evaluations require transforming rich context data into the input schema expected by the evaluator. Phoenix supports flexible input mappings encapsulated in the `EvaluatorInputMapping` type (`src/phoenix/server/api/types/Evaluator.py:58-62`) [src/phoenix/server/api/types/Evaluator.py:58-62]().

### GraphQL Input Mapping Schema

```python
@strawberry.type
class EvaluatorInputMapping:
    literal_mapping: JSON  # direct key-value mappings to evaluator inputs
    path_mapping: JSON     # JSONPath expressions to extract dynamic values from context
```

- **Literal Mapping:** Static values directly assigned to evaluator input keys (`src/phoenix/server/api/types/Evaluator.py:59-60`) [src/phoenix/server/api/types/Evaluator.py:59-60]().
- **Path Mapping:** JSONPath expressions evaluated on the context to dynamically select or compute input variables (`src/phoenix/server/api/types/Evaluator.py:61-62`) [src/phoenix/server/api/types/Evaluator.py:61-62]().

### Input Mapping Data Flow

```mermaid
sequenceDiagram
    participant UI as "EvaluatorOutputPreview UI"
    participant API as "evaluator_mutations.py"
    participant IM as "EvaluatorInputMapping"
    participant Eval as "CodeEvaluator / LLMEvaluator"

    UI->>API: "evaluatorPreviews(inputMapping, evalInputContext)"
    API->>IM: "resolve_mappings(context, inputMapping)"
    IM-->>API: "mapped_input_vars"
    API->>Eval: "evaluate(mapped_input_vars)"
    Eval-->>API: "EvaluationResults (Scores/Annotations)"
    API-->>UI: "PreviewOutputs + Annotations + Errors"
```

This mechanism enables evaluator inputs to be derived from complex inputs like spans, traces, or dataset examples.

**Sources:**  
[src/phoenix/server/api/types/Evaluator.py:58-63]()

---

## Annotation Storage and Output Configuration

Evaluation results are serialized as annotations linked to spans or datasets. Output configurations govern the structure and semantics of the annotations (`src/phoenix/server/api/mutations/evaluator_mutations.py:75-110`) [src/phoenix/server/api/mutations/evaluator_mutations.py:75-110]().

### OutputConfig Types

| Type                     | Description                                | Notable Fields                      |
|--------------------------|--------------------------------------------|-----------------------------------|
| `CategoricalOutputConfig` | Categorical nominal labels (classification) | `name`, `values` (labels with scores), `optimization_direction` (`src/phoenix/server/api/mutations/evaluator_mutations.py:80-88`) [src/phoenix/server/api/mutations/evaluator_mutations.py:80-88]() |
| `ContinuousOutputConfig`  | Numeric scores with defined boundaries     | `name`, `lower_bound`, `upper_bound`, `optimization_direction` (`src/phoenix/server/api/mutations/evaluator_mutations.py:89-98`) [src/phoenix/server/api/mutations/evaluator_mutations.py:89-98]()  |
| `FreeformOutputConfig`    | Free-text or threshold-based outputs       | `name`, `thresholds`, `lower_bound`, `upper_bound` (`src/phoenix/server/api/mutations/evaluator_mutations.py:99-109`) [src/phoenix/server/api/mutations/evaluator_mutations.py:99-109]()              |

### OptimizationDirection Enum

- `MAXIMIZE` - Higher scores are better (`js/packages/phoenix-evals/src/types/evals.ts:148-148`) [js/packages/phoenix-evals/src/types/evals.ts:148-148]().
- `MINIMIZE` - Lower scores are better (`js/packages/phoenix-evals/src/types/evals.ts:148-148`) [js/packages/phoenix-evals/src/types/evals.ts:148-148]().
- `NEUTRAL` - Neutral direction (`js/packages/phoenix-evals/src/types/evals.ts:148-148`) [js/packages/phoenix-evals/src/types/evals.ts:148-148]().

### Annotations

- Stored as `SpanAnnotation` or dataset annotation entities in the database.
- Can represent scalar scores, categorical labels, explanations, and metadata.
- Used to drive experiment result aggregation and span-level insights.

**Sources:**  
[src/phoenix/server/api/mutations/evaluator_mutations.py:75-111](), [js/packages/phoenix-evals/src/types/evals.ts:145-149]()

---

## Built-in Metrics and Pre-built Classification Evaluator Configurations

Phoenix provides a suite of built-in metrics and pre-configured classification evaluators to streamline common evaluation tasks. These are available in both Python and TypeScript client libraries (`.agents/skills/phoenix-evals/references/evaluators-pre-built.md:5-7`) [.agents/skills/phoenix-evals/references/evaluators-pre-built.md:5-7]().

### Python Built-in Metrics

The `phoenix.evals.metrics` module offers a collection of evaluators for various aspects of LLM performance (`packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:1-17`) [packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:1-17]():

- `CompletenessEvaluator` (`packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:1-1`) [packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:1-1]()
- `ConcisenessEvaluator` (`packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:2-2`) [packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:2-2]()
- `CorrectnessEvaluator` (`packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:3-3`) [packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:3-3]()
- `DocumentRelevanceEvaluator` (`packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:4-4`) [packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:4-4]()
- `FaithfulnessEvaluator` (`packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:6-6`) [packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:6-6]()
- `HallucinationEvaluator` (`packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:7-7`) [packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:7-7]()
- `RefusalEvaluator` (`packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:11-11`) [packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:11-11]()
- `RetrievalRelevanceEvaluator` (`packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:12-12`) [packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:12-12]()
- `ToxicityEvaluator` (`packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:16-16`) [packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:16-16]()
- `UserFrictionEvaluator` (`packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:17-17`) [packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:17-17]()
- `ToolInvocationEvaluator` (`packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:13-13`) [packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:13-13]()
- `ToolResponseHandlingEvaluator` (`packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:14-14`) [packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:14-14]()
- `ToolSelectionEvaluator` (`packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:15-15`) [packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:15-15]()
- `exact_match` (`packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:5-5`) [packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:5-5]()
- `MatchesRegex` (`packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:8-8`) [packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:8-8]()
- `PrecisionRecallFScore` (`packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:10-10`) [packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:10-10]()

### TypeScript Built-in Metrics

The TypeScript client library exposes matching evaluators (`js/packages/phoenix-evals/src/llm/index.ts:1-20`) [js/packages/phoenix-evals/src/llm/index.ts:1-19]():

- `ClassificationEvaluator` (`js/packages/phoenix-evals/src/llm/index.ts:1-1`) [js/packages/phoenix-evals/src/llm/index.ts:1-1]()
- `createClassificationEvaluator` (`js/packages/phoenix-evals/src/llm/index.ts:2-2`) [js/packages/phoenix-evals/src/llm/index.ts:2-2]()
- `createClassifierFn` (`js/packages/phoenix-evals/src/llm/index.ts:3-3`) [js/packages/phoenix-evals/src/llm/index.ts:3-3]()
- `createConcisenessEvaluator` (`js/packages/phoenix-evals/src/llm/index.ts:5-5`) [js/packages/phoenix-evals/src/llm/index.ts:5-5]()
- `createCorrectnessEvaluator` (`js/packages/phoenix-evals/src/llm/index.ts:6-6`) [js/packages/phoenix-evals/src/llm/index.ts:6-6]()
- `createDocumentRelevanceEvaluator` (`js/packages/phoenix-evals/src/llm/index.ts:7-7`) [js/packages/phoenix-evals/src/llm/index.ts:7-7]()
- `createFaithfulnessEvaluator` (`js/packages/phoenix-evals/src/llm/index.ts:8-8`) [js/packages/phoenix-evals/src/llm/index.ts:8-8]()
- `createHallucinationEvaluator` (`js/packages/phoenix-evals/src/llm/index.ts:9-9`) [js/packages/phoenix-evals/src/llm/index.ts:9-9]()
- `createRefusalEvaluator` (`js/packages/phoenix-evals/src/llm/index.ts:11-11`) [js/packages/phoenix-evals/src/llm/index.ts:11-11]()
- `createRetrievalRelevanceEvaluator` (`js/packages/phoenix-evals/src/llm/index.ts:12-12`) [js/packages/phoenix-evals/src/llm/index.ts:12-12]()
- `createToxicityEvaluator` (`js/packages/phoenix-evals/src/llm/index.ts:16-16`) [js/packages/phoenix-evals/src/llm/index.ts:16-16]()

**Sources:**  
[packages/phoenix-evals/src/phoenix/evals/metrics/__init__.py:1-37](), [js/packages/phoenix-evals/src/llm/index.ts:1-19](), [.agents/skills/phoenix-evals/references/evaluators-pre-built.md:5-7]()

---

## Summary Diagrams Bridging Natural Language Evaluation Concepts to Code Entities

### 1. LLM Evaluator Code Entity Mapping

```mermaid
flowchart TD
    NL_LLMEval["Natural Language: LLM Judge Evaluator"] --> Code_LLMEval["phoenix.server.api.types.Evaluator.LLM"]
    Code_LLMEval --> Code_Prompt["phoenix.server.api.types.PromptVersion.PromptVersion"]
    Code_Prompt --> Code_Params["phoenix.db.types.prompts.PromptOpenAIInvocationParameters"]
    Code_LLMEval --> Code_Configs["phoenix.db.types.annotation_configs.OutputConfigType"]
    Code_Configs --> Code_Categorical["CategoricalOutputConfig"]
    Code_Configs --> Code_Continuous["ContinuousOutputConfig"]
```

**Sources:**  
[src/phoenix/server/api/types/Evaluator.py:51-52](), [src/phoenix/server/api/mutations/evaluator_mutations.py:75-111]()

### 2. Code Evaluator Sandbox Validation Flow

```mermaid
flowchart TD
    NL_CodeEval["Natural Language: Code Evaluator Execution"] --> Code_Validate["phoenix.server.api.mutations.evaluator_mutations._validate_code_evaluator_sandbox_config"]
    Code_Validate --> Code_SandboxConfig["phoenix.db.models.SandboxConfig"]
    Code_Validate --> Code_Provider["phoenix.db.models.SandboxProvider"]
    Code_Provider --> Code_Adapter["phoenix.server.sandbox.SANDBOX_ADAPTERS"]
    Code_Adapter --> Code_EvalVersion["phoenix.server.api.types.Evaluator.CodeEvaluatorVersion"]
    Code_EvalVersion --> Code_Infer["_infer_code_evaluator_input_schema"]
```

**Sources:**  
[src/phoenix/server/api/mutations/evaluator_mutations.py:131-172](), [src/phoenix/server/api/types/Evaluator.py:128-145]()

---

# End of Evaluation Framework Documentation

---

# Page: Datasets & Experiments

# Datasets & Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [js/app/src/pages/datasets/DatasetFromFileForm.tsx](js/app/src/pages/datasets/DatasetFromFileForm.tsx)
- [js/app/src/pages/datasets/__tests__/DatasetFromFileFormAutoAssignment.test.ts](js/app/src/pages/datasets/__tests__/DatasetFromFileFormAutoAssignment.test.ts)
- [js/app/src/pages/datasets/__tests__/DatasetFromFileFormExampleIdAutoSelect.test.tsx](js/app/src/pages/datasets/__tests__/DatasetFromFileFormExampleIdAutoSelect.test.tsx)
- [js/app/src/utils/__tests__/errorUtils.test.ts](js/app/src/utils/__tests__/errorUtils.test.ts)
- [js/app/src/utils/errorUtils.ts](js/app/src/utils/errorUtils.ts)
- [js/examples/apps/phoenix-experiment-runner/index.ts](js/examples/apps/phoenix-experiment-runner/index.ts)
- [js/packages/phoenix-client/src/config.ts](js/packages/phoenix-client/src/config.ts)
- [js/packages/phoenix-client/src/experiments/logging.ts](js/packages/phoenix-client/src/experiments/logging.ts)
- [js/packages/phoenix-client/src/experiments/resumeEvaluation.ts](js/packages/phoenix-client/src/experiments/resumeEvaluation.ts)
- [js/packages/phoenix-client/src/experiments/resumeExperiment.ts](js/packages/phoenix-client/src/experiments/resumeExperiment.ts)
- [js/packages/phoenix-client/src/experiments/runExperiment.ts](js/packages/phoenix-client/src/experiments/runExperiment.ts)
- [js/packages/phoenix-client/src/logger.ts](js/packages/phoenix-client/src/logger.ts)
- [js/packages/phoenix-client/src/types/experiments.ts](js/packages/phoenix-client/src/types/experiments.ts)
- [js/packages/phoenix-client/src/utils/noopLogger.ts](js/packages/phoenix-client/src/utils/noopLogger.ts)
- [js/packages/phoenix-client/test/experiments/resumeEvaluation.test.ts](js/packages/phoenix-client/test/experiments/resumeEvaluation.test.ts)
- [js/packages/phoenix-client/test/experiments/runExperiment.test.ts](js/packages/phoenix-client/test/experiments/runExperiment.test.ts)
- [js/packages/phoenix-client/test/experiments/runExperimentTracing.test.ts](js/packages/phoenix-client/test/experiments/runExperimentTracing.test.ts)
- [js/packages/phoenix-config/src/env.test.ts](js/packages/phoenix-config/src/env.test.ts)
- [js/packages/phoenix-config/src/env.ts](js/packages/phoenix-config/src/env.ts)
- [js/packages/phoenix-otel/src/config.ts](js/packages/phoenix-otel/src/config.ts)
- [packages/phoenix-client/examples/experiments/experiment_trace_evaluator.py](packages/phoenix-client/examples/experiments/experiment_trace_evaluator.py)
- [packages/phoenix-client/src/phoenix/client/experiments/__init__.py](packages/phoenix-client/src/phoenix/client/experiments/__init__.py)
- [packages/phoenix-client/src/phoenix/client/resources/experiments/__init__.py](packages/phoenix-client/src/phoenix/client/resources/experiments/__init__.py)
- [packages/phoenix-client/src/phoenix/client/resources/experiments/evaluators.py](packages/phoenix-client/src/phoenix/client/resources/experiments/evaluators.py)
- [packages/phoenix-client/src/phoenix/client/resources/experiments/types.py](packages/phoenix-client/src/phoenix/client/resources/experiments/types.py)
- [packages/phoenix-client/src/phoenix/client/utils/executors.py](packages/phoenix-client/src/phoenix/client/utils/executors.py)
- [packages/phoenix-client/src/phoenix/client/utils/rate_limiters.py](packages/phoenix-client/src/phoenix/client/utils/rate_limiters.py)
- [packages/phoenix-client/tests/client/resources/experiments/test_example_proxy.py](packages/phoenix-client/tests/client/resources/experiments/test_example_proxy.py)
- [packages/phoenix-client/tests/client/resources/experiments/test_trace_id_binding.py](packages/phoenix-client/tests/client/resources/experiments/test_trace_id_binding.py)
- [packages/phoenix-client/tests/client/utils/test_executors.py](packages/phoenix-client/tests/client/utils/test_executors.py)
- [packages/phoenix-evals/src/phoenix/evals/executors.py](packages/phoenix-evals/src/phoenix/evals/executors.py)
- [packages/phoenix-evals/tests/phoenix/evals/test_executor.py](packages/phoenix-evals/tests/phoenix/evals/test_executor.py)
- [src/phoenix/db/insertion/dataset.py](src/phoenix/db/insertion/dataset.py)
- [src/phoenix/server/api/helpers/dataset_helpers.py](src/phoenix/server/api/helpers/dataset_helpers.py)
- [src/phoenix/server/api/input_types/CreateProjectInput.py](src/phoenix/server/api/input_types/CreateProjectInput.py)
- [src/phoenix/server/api/mutations/dataset_mutations.py](src/phoenix/server/api/mutations/dataset_mutations.py)
- [src/phoenix/server/api/mutations/experiment_mutations.py](src/phoenix/server/api/mutations/experiment_mutations.py)
- [src/phoenix/server/api/mutations/project_mutations.py](src/phoenix/server/api/mutations/project_mutations.py)
- [src/phoenix/server/api/routers/v1/datasets.py](src/phoenix/server/api/routers/v1/datasets.py)
- [src/phoenix/server/api/routers/v1/experiment_evaluations.py](src/phoenix/server/api/routers/v1/experiment_evaluations.py)
- [src/phoenix/server/api/routers/v1/experiment_runs.py](src/phoenix/server/api/routers/v1/experiment_runs.py)
- [src/phoenix/server/api/routers/v1/experiments.py](src/phoenix/server/api/routers/v1/experiments.py)
- [src/phoenix/server/api/types/AnnotatorKind.py](src/phoenix/server/api/types/AnnotatorKind.py)
- [src/phoenix/server/api/types/ExperimentRun.py](src/phoenix/server/api/types/ExperimentRun.py)
- [src/phoenix/server/api/types/ExperimentRunAnnotation.py](src/phoenix/server/api/types/ExperimentRunAnnotation.py)
- [tests/integration/_mock_llm_server.py](tests/integration/_mock_llm_server.py)
- [tests/integration/client/test_experiments.py](tests/integration/client/test_experiments.py)
- [tests/integration/experiments/conftest.py](tests/integration/experiments/conftest.py)
- [tests/integration/experiments/test_playground.py](tests/integration/experiments/test_playground.py)
- [tests/unit/graphql.py](tests/unit/graphql.py)
- [tests/unit/server/api/helpers/test_dataset_helpers.py](tests/unit/server/api/helpers/test_dataset_helpers.py)
- [tests/unit/server/api/mutations/test_dataset_mutations.py](tests/unit/server/api/mutations/test_dataset_mutations.py)
- [tests/unit/server/api/mutations/test_experiment_mutations.py](tests/unit/server/api/mutations/test_experiment_mutations.py)
- [tests/unit/server/api/mutations/test_project_mutations.py](tests/unit/server/api/mutations/test_project_mutations.py)
- [tests/unit/server/api/routers/v1/test_datasets.py](tests/unit/server/api/routers/v1/test_datasets.py)
- [tests/unit/server/api/routers/v1/test_experiments.py](tests/unit/server/api/routers/v1/test_experiments.py)
- [tests/unit/server/api/types/test_DatasetExample.py](tests/unit/server/api/types/test_DatasetExample.py)
- [tests/unit/server/api/types/test_ExperimentRun.py](tests/unit/server/api/types/test_ExperimentRun.py)

</details>



This page documents Phoenix's dataset and experiment management functionality, which enables users to create test datasets, run experiments against those datasets, and evaluate the results. These capabilities are essential for benchmarking, comparing, and improving LLM application performance through structured testing.

For information about LLM evaluations outside the context of experiments, see [5.2. Evaluation Framework]().

## Overview

Phoenix datasets and experiments provide a structured approach to testing LLM applications:

1.  **Datasets** are collections of examples, each containing input data, reference output, and optional metadata.
2.  **Dataset versions** capture the evolution of datasets over time.
3.  **Dataset splits** allow grouping examples into logical subsets (e.g., train, test) via crosswalk tables (`src/phoenix/db/migrations/versions/deb2c81c0bb2_dataset_splits.py`).
4.  **Experiments** run LLM applications against dataset examples and collect results.
5.  **Experiment runs** are individual executions of an LLM application on a specific dataset example (`src/phoenix/server/api/types/ExperimentRun.py`).
6.  **Experiment evaluations** analyze the quality of experiment run outputs (`src/phoenix/server/api/types/ExperimentRunAnnotation.py`).

### Natural Language to Code Entity Mapping

The following diagram maps high-level concepts central to datasets and experiments to their specific implementations in the Phoenix codebase.

```mermaid
flowchart TD
    subgraph NLC["Natural Language Concepts"]
        DS["Dataset"]
        EX["Experiment"]
        RUN["Experiment Run"]
        EVAL["Evaluation Result"]
        SPLIT["Dataset Split"]
    end

    subgraph CE["Code Entity Space"]
        Dataset["Dataset (class Dataset)"]
        DatasetVersion["DatasetVersion (class DatasetVersion)"]
        DatasetExample["DatasetExample (class DatasetExample)"]
        DatasetExampleRevision["DatasetExampleRevision (class DatasetExampleRevision)"]
        DatasetSplit["DatasetSplit (class DatasetSplit)"]
        Experiment["Experiment (class Experiment)"]
        ExperimentRun["ExperimentRun (class ExperimentRun)"]
        ExperimentRunAnnotation["ExperimentRunAnnotation (class ExperimentRunAnnotation)"]
    end

    DS -.-> Dataset
    DS -.-> DatasetVersion
    DS -.-> DatasetExample
    DS -.-> DatasetExampleRevision
    SPLIT -.-> DatasetSplit
    EX -.-> Experiment
    RUN -.-> ExperimentRun
    EVAL -.-> ExperimentRunAnnotation

    Dataset -->|"has versions"| DatasetVersion
    Dataset -->|"contains"| DatasetExample
    DatasetExample -->|"has revisions"| DatasetExampleRevision
    DatasetSplit -->|"contains examples via"| DatasetSplitMapping["dataset_splits_dataset_examples"]
    DatasetVersion -->|"used in"| Experiment
    Experiment -->|"produces"| ExperimentRun
    ExperimentRun -->|"evaluated by"| ExperimentRunAnnotation
```

Sources:  
[src/phoenix/db/models.py:804-1017](), [src/phoenix/db/migrations/versions/deb2c81c0bb2_dataset_splits.py:54-135]()

---

## Database Schema

The dataset and experiment system is organized around core database tables, including dataset splits introduced in `deb2c81c0bb2_dataset_splits.py`.

```mermaid
erDiagram
    Dataset ||--o{ DatasetVersion : "has"
    Dataset ||--o{ DatasetExample : "contains"
    DatasetExample ||--o{ DatasetExampleRevision : "has"
    DatasetSplit ||--o{ DatasetSplitExample : "maps"
    DatasetExample ||--o{ DatasetSplitExample : "maps"

    Experiment }o--|| Dataset : "uses"
    Experiment }o--|| DatasetVersion : "uses"
    Experiment ||--o{ ExperimentRun : "has"

    ExperimentRun }o--|| DatasetExample : "uses"
    ExperimentRun ||--o{ ExperimentRunAnnotation : "annotated_by"

    Dataset {
        int id PK
        string name UK
        string description
        json metadata_
        datetime created_at
        datetime updated_at
    }

    DatasetVersion {
        int id PK
        int dataset_id FK
        string description
        json metadata_
        datetime created_at
    }

    DatasetExample {
        int id PK
        int dataset_id FK
        int span_rowid FK (nullable)
        datetime created_at
    }

    DatasetSplit {
        int id PK
        string name UK
        string description
        string color
        json metadata_
        datetime created_at
    }

    Experiment {
        int id PK
        int dataset_id FK
        int dataset_version_id FK
        string name
        string description
        int repetitions
        json metadata_
        string project_name (indexed)
        datetime created_at
        datetime updated_at
    }

    ExperimentRun {
        int id PK
        int experiment_id FK
        int dataset_example_id FK
        int repetition_number
        string trace_id (nullable)
        json output
        datetime start_time
        datetime end_time
        int prompt_token_count (nullable)
        int completion_token_count (nullable)
        string error (nullable)
    }

    ExperimentRunAnnotation {
        int id PK
        int experiment_run_id FK
        string name
        string annotator_kind
        string label (nullable)
        float score (nullable)
        string explanation (nullable)
        string trace_id (nullable)
        string error (nullable)
        json metadata_
        datetime start_time
        datetime end_time
    }
```

Sources:  
[src/phoenix/db/models.py:804-1017](), [src/phoenix/db/migrations/versions/deb2c81c0bb2_dataset_splits.py:54-135]()

---

## Datasets

Datasets are collections of input-output example pairs used to systematically test and evaluate LLM applications over time.

### Dataset Components & Example Extraction

-   **Dataset**: Represents a named collection with metadata, description, creation, and update timestamps [src/phoenix/db/models.py:804-830]().  
-   **DatasetVersion**: Captures a snapshot of the dataset at a specific point [src/phoenix/db/models.py:832-850]().  
-   **DatasetExample**: Abstract entity representing an example with a possible origin span linkage (`span_rowid`) and external deduplication IDs (`external_id`) [src/phoenix/db/models.py:852-875]().  
-   **DatasetExampleRevision**: Stores the actual example content (`input`, `output`), metadata, revision kind (`CREATE`, `PATCH`, `DELETE`), and content hash [src/phoenix/db/models.py:877-910]().  

The server extracts dataset inputs and outputs from spans using dedicated helper functions such as `get_dataset_example_input` and `get_dataset_example_output` [src/phoenix/server/api/helpers/dataset_helpers.py:20-79]().

### Dataset Splits

Dataset splits (e.g., `train`, `validation`) are managed via mutations defined in `src/phoenix/server/api/mutations/dataset_split_mutations.py`. These allow grouping examples using the `dataset_splits_dataset_examples` crosswalk table:
- `create_dataset_split` [src/phoenix/server/api/mutations/dataset_split_mutations.py:106-126]()
- `patch_dataset_split` [src/phoenix/server/api/mutations/dataset_split_mutations.py:129-168]()
- `SetDatasetExampleSplitsInput` [src/phoenix/server/api/mutations/dataset_split_mutations.py:46-49]()

### REST API Endpoints

-   `GET /v1/datasets`: Lists datasets with example counts aggregated by joining `DatasetExample` and `DatasetExampleRevision`.  
    [src/phoenix/server/api/routers/v1/datasets.py:105-168]()
-   `DELETE /v1/datasets/{id}`: Deletes a dataset by ID, cleaning associated projects and trace data.  
    [src/phoenix/server/api/routers/v1/datasets.py:171-202]()

Sources:  
[src/phoenix/db/models.py:804-910](), [src/phoenix/server/api/helpers/dataset_helpers.py:20-79](), [src/phoenix/server/api/routers/v1/datasets.py:105-202]()

---

## Experiments

Experiments are structured runs of user-defined tasks on datasets to evaluate model behavior and outputs.

### Experiment Model & Runs

-   An experiment is tied to a specific dataset and dataset version, containing a name, repetitions count, and project name [src/phoenix/db/models.py:950-985]().
-   Individual executions against examples are stored as `ExperimentRun` entities [src/phoenix/server/api/routers/v1/experiment_runs.py:26-41](), capturing output, start/end time, errors, and trace IDs.
-   Evaluations are stored as `ExperimentRunAnnotation` entities [src/phoenix/server/api/routers/v1/experiment_evaluations.py:23-28](), which store quality scores, labels, explanations, and annotator kinds (`LLM`, `CODE`, `HUMAN`, `DECISION`, `AGENT`).

### Creating Experiments and Recording Runs

-   `POST /v1/datasets/{dataset_id}/experiments` creates an experiment snapshot [src/phoenix/server/api/routers/v1/experiments.py:114-175]().
-   `POST /v1/experiments/{experiment_id}/runs` records individual run results, enforcing uniqueness on `(experiment_id, dataset_example_id, repetition_number)` [src/phoenix/server/api/routers/v1/experiment_runs.py:55-158]().
-   `POST /experiment_evaluations` upserts experiment run evaluations [src/phoenix/server/api/routers/v1/experiment_evaluations.py:69-133]().

Sources:  
[src/phoenix/db/models.py:950-1017](), [src/phoenix/server/api/routers/v1/experiments.py:114-175](), [src/phoenix/server/api/routers/v1/experiment_runs.py:55-158](), [src/phoenix/server/api/routers/v1/experiment_evaluations.py:69-133]()

---

## Python & TypeScript Experiment Runners

Phoenix provides client experiment runners in both Python (`packages/phoenix-client/src/phoenix/client/experiments/__init__.py`) and TypeScript (`js/packages/phoenix-client/src/experiments/runExperiment.ts`) to execute tasks concurrently using underlying execution utilities (`packages/phoenix-evals/src/phoenix/evals/executors.py`).

### Key Features of `run_experiment` (Python & TS)

-   Executes synchronous or asynchronous user tasks against dataset examples.
-   Supports automatic binding of arguments like `input`, `expected`, `metadata`, and `example` [packages/phoenix-client/src/phoenix/client/experiments/__init__.py:43-52]().
-   Supports evaluators returning scores, labels, and explanations.
-   Controls concurrency using AIMD (Additive Increase/Multiplicative Decrease) concurrency controllers (`ConcurrencyController` in `packages/phoenix-evals/src/phoenix/evals/executors.py:73-124`).
-   Handles retries and error tracking via `ExecutionDetails` and `AsyncExecutor` [packages/phoenix-evals/src/phoenix/evals/executors.py:47-198]().

### Data Flow for Experiment Execution

```mermaid
sequenceDiagram
    participant User as "ClientCode"
    participant Runner as "run_experiment"
    participant Executor as "AsyncExecutor"
    participant API as "PhoenixRESTAPI"
    participant DB as "SQLAlchemyDB"

    User->>Runner: "run_experiment(dataset, task, evaluators)"
    Runner->>API: "POST /v1/datasets/{id}/experiments"
    API->>DB: "Create Experiment & Snapshot Examples"
    DB-->>API: "Experiment Object"
    API-->>Runner: "Experiment ID"
    
    loop For Each Dataset Example & Repetition
        Runner->>Executor: "Execute Task with Backpressure"
        Executor->>Runner: "Task Output / Latency / Error"
        Runner->>API: "POST /v1/experiments/{id}/runs"
        API->>DB: "Insert ExperimentRun"
        Runner->>API: "POST /experiment_evaluations"
        API->>DB: "Upsert ExperimentRunAnnotation"
    end

    Runner-->>User: "RanExperiment Summary"
```

Sources:  
[packages/phoenix-client/src/phoenix/client/experiments/__init__.py:17-112](), [js/packages/phoenix-client/src/experiments/runExperiment.ts:75-141](), [packages/phoenix-evals/src/phoenix/evals/executors.py:47-198]()

---

## Database Migrations & Observability

-   Dataset and split migrations are executed via Alembic scripts such as `deb2c81c0bb2_dataset_splits.py` [src/phoenix/db/migrations/versions/deb2c81c0bb2_dataset_splits.py:54-135]().
-   Traces and spans link directly to experiment runs via `trace_id` on `ExperimentRun`, enabling deep inspection into why an experiment failed or succeeded.

Sources:  
[src/phoenix/db/migrations/versions/deb2c81c0bb2_dataset_splits.py:54-135](), [src/phoenix/server/api/routers/v1/experiment_runs.py:26-36]()

---

## Summary Tables of Key Entities

| Entity                  | Description                                   | Key Attributes                                      |
| :---------------------- | :-------------------------------------------- | :-------------------------------------------------- |
| Dataset                 | Collection of testing examples                | `id`, `name`, `description`, `metadata_`            |
| DatasetVersion          | Snapshot/version of a dataset                 | `id`, `dataset_id`, `description`, `metadata_`      |
| DatasetExample          | Example record associated with a dataset      | `id`, `dataset_id`, `span_rowid`                    |
| DatasetSplit            | Logical subset grouping of dataset examples   | `id`, `name`, `color`, `metadata`                   |
| Experiment              | Execution config on dataset version           | `id`, `dataset_id`, `dataset_version_id`, `name`    |
| ExperimentRun           | A single run output of the experiment task    | `experiment_id`, `dataset_example_id`, `output`     |
| ExperimentRunAnnotation | Evaluation or annotation on an experiment run | `experiment_run_id`, `name`, `label`, `score`       |

Sources:  
- [src/phoenix/db/models.py:804-1017]()  
- [src/phoenix/db/migrations/versions/deb2c81c0bb2_dataset_splits.py:54-135]()  
- [src/phoenix/server/api/routers/v1/datasets.py:105-202]()  
- [src/phoenix/server/api/helpers/dataset_helpers.py:20-79]()  
- [src/phoenix/server/api/routers/v1/experiment_runs.py:26-158]()  
- [src/phoenix/server/api/routers/v1/experiment_evaluations.py:23-133]()  
- [packages/phoenix-client/src/phoenix/client/experiments/__init__.py:17-112]()  
- [packages/phoenix-evals/src/phoenix/evals/executors.py:47-198]()

---

# Page: Prompt Management

# Prompt Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [js/examples/notebooks/phoenix_prompts_cross_sdk_tutorial.ipynb](js/examples/notebooks/phoenix_prompts_cross_sdk_tutorial.ipynb)
- [js/examples/notebooks/phoenix_prompts_openai_tutorial.ipynb](js/examples/notebooks/phoenix_prompts_openai_tutorial.ipynb)
- [js/examples/notebooks/phoenix_prompts_vercel_ai_sdk.ipynb](js/examples/notebooks/phoenix_prompts_vercel_ai_sdk.ipynb)
- [js/packages/phoenix-client/examples/apply_prompt_vercel.ts](js/packages/phoenix-client/examples/apply_prompt_vercel.ts)
- [js/packages/phoenix-client/examples/resume_experiment.ts](js/packages/phoenix-client/examples/resume_experiment.ts)
- [js/packages/phoenix-client/src/prompts/sdks/constants.ts](js/packages/phoenix-client/src/prompts/sdks/constants.ts)
- [js/packages/phoenix-client/src/prompts/sdks/toAI.ts](js/packages/phoenix-client/src/prompts/sdks/toAI.ts)
- [js/packages/phoenix-client/src/prompts/sdks/toSDK.ts](js/packages/phoenix-client/src/prompts/sdks/toSDK.ts)
- [js/packages/phoenix-client/src/prompts/sdks/types.ts](js/packages/phoenix-client/src/prompts/sdks/types.ts)
- [js/packages/phoenix-client/src/schemas/llm/constants.ts](js/packages/phoenix-client/src/schemas/llm/constants.ts)
- [js/packages/phoenix-client/src/schemas/llm/converters.ts](js/packages/phoenix-client/src/schemas/llm/converters.ts)
- [js/packages/phoenix-client/src/schemas/llm/openai/converters.ts](js/packages/phoenix-client/src/schemas/llm/openai/converters.ts)
- [js/packages/phoenix-client/src/schemas/llm/types.ts](js/packages/phoenix-client/src/schemas/llm/types.ts)
- [js/packages/phoenix-client/src/schemas/llm/utils.ts](js/packages/phoenix-client/src/schemas/llm/utils.ts)
- [js/packages/phoenix-client/src/schemas/llm/vercel/messagePartSchemas.ts](js/packages/phoenix-client/src/schemas/llm/vercel/messagePartSchemas.ts)
- [js/packages/phoenix-client/src/schemas/llm/vercel/toolSchemas.ts](js/packages/phoenix-client/src/schemas/llm/vercel/toolSchemas.ts)
- [js/packages/phoenix-client/test/prompts/sdks/toAI.test.ts](js/packages/phoenix-client/test/prompts/sdks/toAI.test.ts)
- [js/packages/phoenix-client/test/prompts/sdks/toAnthropic.test.ts](js/packages/phoenix-client/test/prompts/sdks/toAnthropic.test.ts)
- [js/packages/phoenix-client/test/prompts/sdks/toolInputs.test.ts](js/packages/phoenix-client/test/prompts/sdks/toolInputs.test.ts)
- [src/phoenix/db/migrations/versions/132d988c5bef_add_oauth2_authorization_server_tables.py](src/phoenix/db/migrations/versions/132d988c5bef_add_oauth2_authorization_server_tables.py)
- [src/phoenix/db/migrations/versions/6a88424799fe_update_users_with_auth_method.py](src/phoenix/db/migrations/versions/6a88424799fe_update_users_with_auth_method.py)
- [src/phoenix/db/migrations/versions/a1b2c3d4e5f6_ldap_schema_migration.py](src/phoenix/db/migrations/versions/a1b2c3d4e5f6_ldap_schema_migration.py)
- [src/phoenix/db/migrations/versions/bc8fea3c2bc8_add_prompt_tables.py](src/phoenix/db/migrations/versions/bc8fea3c2bc8_add_prompt_tables.py)
- [src/phoenix/db/types/identifier.py](src/phoenix/db/types/identifier.py)
- [src/phoenix/server/api/input_types/PromptVersionInput.py](src/phoenix/server/api/input_types/PromptVersionInput.py)
- [src/phoenix/server/api/mutations/prompt_label_mutations.py](src/phoenix/server/api/mutations/prompt_label_mutations.py)
- [src/phoenix/server/api/mutations/prompt_mutations.py](src/phoenix/server/api/mutations/prompt_mutations.py)
- [src/phoenix/server/api/mutations/prompt_version_tag_mutations.py](src/phoenix/server/api/mutations/prompt_version_tag_mutations.py)
- [src/phoenix/server/api/types/DatasetLabel.py](src/phoenix/server/api/types/DatasetLabel.py)
- [src/phoenix/server/api/types/Prompt.py](src/phoenix/server/api/types/Prompt.py)
- [src/phoenix/server/api/types/PromptLabel.py](src/phoenix/server/api/types/PromptLabel.py)
- [src/phoenix/server/api/types/PromptVersion.py](src/phoenix/server/api/types/PromptVersion.py)
- [src/phoenix/server/api/types/PromptVersionTag.py](src/phoenix/server/api/types/PromptVersionTag.py)
- [tests/integration/db_migrations/test_autoincrement_primary_keys.py](tests/integration/db_migrations/test_autoincrement_primary_keys.py)
- [tests/unit/db/types/test_identifier.py](tests/unit/db/types/test_identifier.py)
- [tests/unit/server/api/mutations/test_prompt_mutations.py](tests/unit/server/api/mutations/test_prompt_mutations.py)

</details>



## Purpose and Scope

The Prompt Management subsystem in Phoenix provides comprehensive capabilities for managing the full lifecycle of prompt templates used in large language model (LLM) applications. It handles prompt versioning, templating, tagging, label management, REST/GraphQL APIs, and integration with provider-specific SDK helpers (such as OpenAI, Anthropic, and Vercel AI SDK formatters). 

This page details the implementation architecture, data flows, database models, GraphQL types, mutations, REST routers, and SDK integration logic.

Sources: [src/phoenix/server/api/types/Prompt.py:1-35](), [src/phoenix/server/api/mutations/prompt_mutations.py:1-33]()

---

## Data Model & ORM Architecture

Phoenix stores prompt definitions and versions using SQLAlchemy ORM models defined during database migrations [src/phoenix/db/migrations/versions/bc8fea3c2bc8_add_prompt_tables.py:47-190](). The system separates the logical prompt container (`models.Prompt`) from its immutable content revisions (`models.PromptVersion`), aliases (`models.PromptVersionTag`), and labels (`models.PromptLabel`).

```mermaid
graph TD
  subgraph "Database Models (Code Entity Space)"
    PromptModel["models.Prompt"]
    PromptVersionModel["models.PromptVersion"]
    PromptVersionTagModel["models.PromptVersionTag"]
    PromptLabelModel["models.PromptLabel"]
  end

  subgraph "GraphQL & API Layer"
    PromptGraphQL["Prompt (Strawberry Type)"]
    PromptVersionGraphQL["PromptVersion (Strawberry Type)"]
    PromptVersionTagGraphQL["PromptVersionTag (Strawberry Type)"]
  end

  PromptModel -->|has_many| PromptVersionModel
  PromptModel -->|has_many| PromptVersionTagModel
  PromptVersionModel -->|has_many| PromptVersionTagModel
  PromptModel -->|has_many| PromptLabelModel
  
  PromptModel -.->|exposed_as| PromptGraphQL
  PromptVersionModel -.->|exposed_as| PromptVersionGraphQL
  PromptVersionTagModel -.->|exposed_as| PromptVersionTagGraphQL
```
*Diagram 1: Bridging Database Models to GraphQL Types*

Sources: [src/phoenix/db/migrations/versions/bc8fea3c2bc8_add_prompt_tables.py:47-190](), [src/phoenix/server/api/types/Prompt.py:35-180](), [src/phoenix/server/api/types/PromptVersion.py:38-161]()

---

## GraphQL API Types & Resolvers

Prompts and prompt versions are exposed through Strawberry GraphQL types [src/phoenix/server/api/types/Prompt.py:34-190](). The `Prompt` node handles resolution of metadata, authors, and specific versions via pagination and data loaders [src/phoenix/server/api/types/Prompt.py:43-171]().

```python
@strawberry.type
class Prompt(Node):
    id: NodeID[int]
    db_record: strawberry.Private[Optional[models.Prompt]] = None
    # ...
```

The `PromptVersion` type defines the model provider, model name, template structure, invocation parameters, tools, and response format schemas [src/phoenix/server/api/types/PromptVersion.py:38-55](). Conversion from ORM records is handled via `to_gql_prompt_version` [src/phoenix/server/api/types/PromptVersion.py:129-161]().

```mermaid
graph LR
  subgraph "Code Entities"
    ORMVersion["models.PromptVersion"]
    GQLConverter["to_gql_prompt_version()"]
    GQLVersion["PromptVersion (Strawberry Type)"]
  end

  ORMVersion -->|input| GQLConverter
  GQLConverter -->|instantiates| GQLVersion
```
*Diagram 2: PromptVersion Conversion Flow*

Sources: [src/phoenix/server/api/types/Prompt.py:35-180](), [src/phoenix/server/api/types/PromptVersion.py:38-161]()

---

## Mutations & Input Validation

Prompt mutations are grouped within `PromptMutationMixin` [src/phoenix/server/api/mutations/prompt_mutations.py:76-171]() and `PromptVersionTagMutationMixin` [src/phoenix/server/api/mutations/prompt_version_tag_mutations.py:49-125](). They enforce permission classes such as `IsNotReadOnly`, `IsNotViewer`, and `IsLocked`.

```mermaid
graph TD
  subgraph "User Action"
    UserCall["Client calls create_chat_prompt()"]
  end

  subgraph "Mutation & Validation Layer"
    Mixin["PromptMutationMixin.create_chat_prompt()"]
    InputVal["ChatPromptVersionInput.to_orm_prompt_version()"]
    ParamCheck["validate_invocation_parameters_match_provider()"]
  end

  subgraph "Persistence"
    DBSession["AsyncSession.add(prompt)"]
    TagUpsert["upsert_prompt_version_tag()"]
  end

  UserCall --> Mixin
  Mixin --> InputVal
  InputVal --> ParamCheck
  ParamCheck --> DBSession
  DBSession --> TagUpsert
```
*Diagram 3: Prompt Creation and Tagging Flow*

Sources: [src/phoenix/server/api/mutations/prompt_mutations.py:76-156](), [src/phoenix/server/api/mutations/prompt_version_tag_mutations.py:49-125](), [src/phoenix/server/api/input_types/PromptVersionInput.py:91-102]()

---

## Client SDK Helpers & Provider Converters

Client libraries and SDK helpers bridge Phoenix prompt versions to provider-specific client payloads (e.g., OpenAI chat completions, Anthropic messages, and Vercel AI SDK parameters) [js/packages/phoenix-client/src/prompts/sdks/toAI.ts:48-139]().

```mermaid
graph LR
  subgraph "Prompt Management Client"
    PromptVersion["PromptVersion"]
    ToAI["toAI() / toSDK()"]
    ModelParams["PartialAIParams / Provider Kwargs"]
  end

  subgraph "Provider SDKs"
    OpenAIClient["OpenAI().chat.completions.create()"]
    VercelAI["generateText() / streamText()"]
  end

  PromptVersion --> ToAI --> ModelParams
  ModelParams --> OpenAIClient
  ModelParams --> VercelAI
```
*Diagram 4: SDK Prompt Conversion and Dispatch*

- Vercel AI SDK Helper (`toAI`): Converts Phoenix prompt definitions, messages, tools, and tool choices into Vercel AI SDK compatible message sets and parameters [js/packages/phoenix-client/src/prompts/sdks/toAI.ts:54-139]().
- Variable Substitution: Formats prompt messages dynamically using template formats like mustache or f-string combined with runtime variables [js/packages/phoenix-client/src/prompts/sdks/toAI.ts:74-80]().

Sources: [js/packages/phoenix-client/src/prompts/sdks/toAI.ts:48-139](), [js/packages/phoenix-client/test/prompts/sdks/toAI.test.ts:31-47]()

---

# Page: Playground System

# Playground System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/phoenix/server/api/evaluators.py](src/phoenix/server/api/evaluators.py)
- [src/phoenix/server/api/helpers/evaluators.py](src/phoenix/server/api/helpers/evaluators.py)
- [src/phoenix/server/api/helpers/playground_clients.py](src/phoenix/server/api/helpers/playground_clients.py)
- [src/phoenix/server/api/input_types/EvaluatorPreviewInput.py](src/phoenix/server/api/input_types/EvaluatorPreviewInput.py)
- [src/phoenix/server/api/mutations/chat_mutations.py](src/phoenix/server/api/mutations/chat_mutations.py)
- [src/phoenix/server/api/subscriptions.py](src/phoenix/server/api/subscriptions.py)
- [src/phoenix/server/api/types/GenerativeProvider.py](src/phoenix/server/api/types/GenerativeProvider.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/unit/conftest.py](tests/unit/conftest.py)
- [tests/unit/server/api/helpers/test_evaluators.py](tests/unit/server/api/helpers/test_evaluators.py)
- [tests/unit/server/api/helpers/test_playground_clients.py](tests/unit/server/api/helpers/test_playground_clients.py)
- [tests/unit/server/api/mutations/test_evaluator_preview_mutation.py](tests/unit/server/api/mutations/test_evaluator_preview_mutation.py)
- [tests/unit/server/api/test_create_llm_evaluator_from_inline.py](tests/unit/server/api/test_create_llm_evaluator_from_inline.py)
- [tests/unit/server/api/test_subscriptions.py](tests/unit/server/api/test_subscriptions.py)
- [tests/unit/server/api/types/test_GenerativeProvider.py](tests/unit/server/api/types/test_GenerativeProvider.py)

</details>



The Playground System provides an interactive interface for developing, experimenting, and evaluating LLM prompts across multiple providers. It enables users to compose multi-turn conversations, configure model parameters, run prompts on isolated inputs or entire datasets, and evaluate the resulting outputs. All prompt executions are captured as OpenTelemetry traces, enabling observability and cost tracking.

This system forms a bridge from the frontend UI components to backend LLM client abstractions via fast streaming GraphQL subscriptions for real-time user feedback.

**Related Systems**:
- Prompt Management: [5.4 Prompt Management]()
- Datasets & Experiments: [5.3 Datasets & Experiments]()
- Evaluation Framework: [5.2 Evaluation Framework]()

---

## System Architecture

The Playground system spans three primary layers:

- **Frontend React Application**: maintains state via Zustand stores, renders UI components for multi-instance experimentation, and manages streaming updates.
- **GraphQL Server API**: supports queries, mutations, and subscriptions to run prompts, manage experiments, and stream outputs.
- **LLM Client Abstractions**: backend plugin architecture that encapsulates provider-specific API details behind a uniform streaming interface.

```mermaid
graph TB
    subgraph "FrontendReactUI"
        UI["Playground.tsx"]
        Store["playgroundStore.tsx"]
        Output["PlaygroundOutput.tsx"]
    end
    
    subgraph "GraphQLAPILayer"
        Subscriptions["subscriptions.py"]
        Mutations["chat_mutations.py"]
    end
    
    subgraph "LLMClientLayer"
        Registry["playground_registry.py"]
        BaseClient["PlaygroundClient"]
        OpenAIClient["OpenAIChatCompletionsClient"]
        AnthropicClient["AnthropicClient"]
        OtherClients["GoogleClient"]
    end
    
    subgraph "ExternalLLMAPIs"
        OpenAI["OpenAIAPI"]
        Anthropic["AnthropicAPI"]
        OtherAPIs["OtherAPIs"]
    end
    
    subgraph "DataStorageLayer"
        DB["Database"]
        Projects["models.Project"]
        Traces["models.Trace"]
        Spans["models.Span"]
    end
    
    UI --> Store
    Store --> Output
    Output -->|GraphQLSubscription| Subscriptions
    UI -->|GraphQLMutation| Mutations
    
    Subscriptions --> BaseClient
    Mutations --> BaseClient
    
    Registry -.registers.-> OpenAIClient
    Registry -.registers.-> AnthropicClient
    Registry -.registers.-> OtherClients
    
    BaseClient --> OpenAIClient
    BaseClient --> AnthropicClient
    BaseClient --> OtherClients
    
    OpenAIClient --> OpenAI
    AnthropicClient --> Anthropic
    OtherClients --> OtherAPIs
    
    BaseClient -->|SavesTrace| Traces
    Traces --> Spans
    Traces --> Projects
    Traces --> DB
    Spans --> DB
```

Sources:
- [src/phoenix/server/api/subscriptions.py:76-135]()
- [src/phoenix/server/api/helpers/playground_clients.py:166-200]()
- [src/phoenix/server/api/mutations/chat_mutations.py:115-150]()

---

## LLM Client Abstraction Layer

The Playground backend implements a polymorphic streaming interface for supported LLM providers. Each provider extends the abstract base class `PlaygroundClient` and implements provider-specific streaming chat completions.

### PlaygroundClient Abstract Base Class Details

- Defined in `src/phoenix/server/api/helpers/playground_clients.py`, the `PlaygroundClient` is a generic abstract base class parametrized by the provider-specific client type (`ClientT`) [src/phoenix/server/api/helpers/playground_clients.py:166-175]().
- It manages common attributes like `provider` (e.g., "openai") and `model_name`.
- The abstract `llm_system` property identifies the provider system string for semantic instrumentation [src/phoenix/server/api/helpers/playground_clients.py:181-183]().
- The primary async method `chat_completion_create` is an async generator streaming `ChatCompletionChunk` types, which includes `TextChunk` and `ToolCallChunk` [src/phoenix/server/api/helpers/playground_clients.py:190-201]().
- It integrates OpenTelemetry tracing spans using semantic attribute conventions from `openinference.instrumentation`.
- Each provider client declares static dependency metadata (Python package requirements, etc.) for runtime validation via the `dependencies` method [src/phoenix/server/api/helpers/playground_clients.py:185-189]().
- The LLM client lifecycle supports both synchronous and streaming outputs, converting raw provider responses into internal chunk models.

### Provider-Specific Implementations

- **OpenAIChatCompletionsClient**: Supports OpenAI chat APIs, integrates error handling, dependency injection, and custom invocation parameters [src/phoenix/server/api/helpers/playground_clients.py:1-201]().
- **AnthropicClient**: Uses Anthropic's streaming chat API with its own invocation parameters and evaluation of reasoning capabilities.
- **GoogleClient**: Connects with Google Gemini's streaming client, handling rate-limit, transient errors, and token usage.
- **BedrockClient**: Handles AWS Bedrock API streaming response with decorated request parameters and retry logic.

```mermaid
classDiagram
    class PlaygroundClient {
        <<abstract>>
        +provider: str
        +model_name: str
        +llm_system: str
        +dependencies() list~Dependency~
        +chat_completion_create() AsyncIterator~ChatCompletionChunk~
    }
    
    class OpenAIChatCompletionsClient {
        +llm_system = "openai"
    }
    
    class AnthropicClient {
        +llm_system = "anthropic"
    }
    
    class BedrockClient {
        +llm_system = "bedrock"
    }
    
    class GoogleClient {
        +llm_system = "google"
    }
    
    PlaygroundClient <|-- OpenAIChatCompletionsClient
    PlaygroundClient <|-- AnthropicClient
    PlaygroundClient <|-- BedrockClient
    PlaygroundClient <|-- GoogleClient
```

Sources:
- [src/phoenix/server/api/helpers/playground_clients.py:166-201]()

---

### Provider Registration and Discovery

Provider clients register themselves using the decorator `@register_llm_client`. This decorator is defined in `playground_registry.py` and manages a singleton registry mapping providers and model names to client classes.

- The decorator takes a `GenerativeProviderKey` and a sequence of model name strings [src/phoenix/server/api/helpers/playground_clients.py:87-87]().
- It registers the decorated `PlaygroundClient` subclass in the singleton registry.
- At runtime, `initialize_playground_clients()` prepares this registry and is called during server startup [src/phoenix/server/api/subscriptions.py:69-70]().
- To select a client instance for a request, `get_playground_client()` queries the registry based on the generative provider key extracted from the connection configuration [src/phoenix/server/api/helpers/playground_clients.py:38-42]().

```mermaid
graph LR
    subgraph "ModuleLoadTime"
        Decorator["register_llm_client"]
        Client1["OpenAIChatCompletionsClient"]
        Client2["AnthropicClient"]
        
        Decorator -.decorates.-> Client1
        Decorator -.decorates.-> Client2
    end
    
    subgraph "Runtime"
        Initialize["initialize_playground_clients"]
        Lookup["get_playground_client"]
        Instance["PlaygroundClient"]
        
        Initialize --> Lookup
        Lookup --> Instance
    end
```

Sources:
- [src/phoenix/server/api/subscriptions.py:69-70]()
- [src/phoenix/server/api/helpers/playground_clients.py:38-42]()

---

## Streaming Execution via GraphQL Subscriptions

The Playground backend supports low-latency streaming of LLM outputs via the GraphQL subscription `chatCompletion` defined in `src/phoenix/server/api/subscriptions.py`.

### Subscription Workflow

- Incoming subscription requests provide input parameters wrapped in a `ChatCompletionInput` model [src/phoenix/server/api/subscriptions.py:75-81]().
- The subscription resolver calls `_stream_single_chat_completion()` which:
  - Converts the prompt template into internal `PlaygroundMessage` sequences [src/phoenix/server/api/subscriptions.py:88-96]().
  - Invokes the `chat_completion_create()` async generator on the resolved `PlaygroundClient` [src/phoenix/server/api/subscriptions.py:105-113]().
  - Yields `ChatCompletionChunk` events (text chunks, tool call partials) [src/phoenix/server/api/subscriptions.py:114-115]().
  - On completion, saves the OpenTelemetry trace and span records to the database [src/phoenix/server/api/subscriptions.py:122-125]().
  - Emits a final `ChatCompletionSubscriptionResult` containing the span ID and metadata [src/phoenix/server/api/subscriptions.py:128-131]().
- Errors during streaming are caught and emitted as `ChatCompletionSubscriptionError` [src/phoenix/server/api/subscriptions.py:116-120]().

### Concurrency and Cleanup

The subscription manages multiple concurrent repetitions by:
- Creating tasks for each repetition stream.
- On cancellation or errors, tasks are cancelled, awaited, and async generators are properly closed in sequence:
  1. Cancel all tasks [src/phoenix/server/api/subscriptions.py:163-165]().
  2. Await cancellation propagation [src/phoenix/server/api/subscriptions.py:168-172]().
  3. Close async generator streams with `aclose()` to trigger generator-finalization logic [src/phoenix/server/api/subscriptions.py:175-179]().
- This prevents resource leaks and ensures OpenTelemetry spans and DB writes are finalized.

### Message Chunk Types

| Payload Type | Emitted During | Description |
|---|---|---|
| `TextChunk` | Streaming text output | Incremental output text tokens |
| `ToolCallChunk` | Streaming tool calls | Partial function/tool call argument data |
| `ChatCompletionSubscriptionResult` | Completion | Final metadata with span reference |
| `ChatCompletionSubscriptionError` | On error | Error message payload |

```mermaid
sequenceDiagram
    participant UI as Frontend
    participant Sub as subscriptions.py
    participant Client as PlaygroundClient
    participant API as ExternalLLMAPI

    UI->>Sub: Start subscription with ChatCompletionInput
    Sub->>Client: chat_completion_create
    Client->>API: Stream request to external LLM provider
    API-->>Client: Streaming response chunks
    Client-->>Sub: Yields TextChunk and ToolCallChunk events
    Sub-->>UI: Streams chunks incrementally over GraphQL
    Note over Sub: On completion save OTel span and trace to DB
    Sub-->>UI: Emit ChatCompletionSubscriptionResult with span info
```

Sources:
- [src/phoenix/server/api/subscriptions.py:75-135]()
- [src/phoenix/server/api/subscriptions.py:144-182]()
- [src/phoenix/server/api/helpers/playground_clients.py:190-201]()

---

## Multi-Provider Support and Rate Limiting

The Playground supports multiple LLM providers:

- **OpenAI**: Standard OpenAI API and Azure OpenAI endpoints.
- **Anthropic**: Claude models with support for Anthropic-specific invocation parameters such as thinking configurations.
- **Google**: Google Gemini with token usage tracking and retry policies.
- **AWS Bedrock**: AWS Bedrock Runtime client handling inferencing.
- Additional providers can register new clients and be exposed in the UI.

Rate limiting keys and error detection are implemented per provider in their client classes via helper functions such as `openai_rate_limit_key`, `anthropic_rate_limit_key`, `google_rate_limit_key`, and `bedrock_rate_limit_key` [src/phoenix/server/api/helpers/playground_clients.py:64-70](). Error classification in client code detects transient vs. permanent errors for retry logic.

Sources:
- [src/phoenix/server/api/helpers/playground_clients.py:64-70]()

---

## Playground Registry

The core registration and discovery of LLM clients is done via the registry module `src/phoenix/server/api/helpers/playground_registry.py`.

- Maintains a dictionary mapping providers and models to `PlaygroundClient` subclasses.
- Supports querying registered providers and available models.
- Enables fallback to a provider-level default client if a model-specific client is not found.
- This decouples client selection from API and session layers, enabling modular plug-in extensions.

```mermaid
classDiagram
    class PlaygroundClientRegistry {
        -_registry: dict
        +get_client() Optional~PlaygroundClient~
        +list_all_models() list
        +list_all_providers() list
    }
    
    PlaygroundClientRegistry <|-- PLAYGROUND_CLIENT_REGISTRY
```

Sources:
- [src/phoenix/server/api/helpers/playground_registry.py]()

---

# Appendix: Mapping Natural Language to Code Entities

## Natural Language: LLM Client Layer — Code Entities

```mermaid
graph LR
    PlaygroundClient["PlaygroundClient"]
    OpenAIClient["OpenAIChatCompletionsClient"]
    AnthropicClient["AnthropicClient"]
    AWSBedrockClient["BedrockClient"]
    GoogleClient["GoogleClient"]
    
    PlaygroundClient --> OpenAIClient
    PlaygroundClient --> AnthropicClient
    PlaygroundClient --> AWSBedrockClient
    PlaygroundClient --> GoogleClient
```

Sources:
- [src/phoenix/server/api/helpers/playground_clients.py:167-175]()

## Natural Language: GraphQL Subscription Handler — Code Entities

```mermaid
graph LR
    ChatCompletionSubscription["chatCompletion"]
    StreamSingleChatCompletion["_stream_single_chat_completion"]
    PlaygroundClient["PlaygroundClient"]
    ChatCompletionChunk["ChatCompletionChunk"]
    SpanPersist["session.add_all"]

    ChatCompletionSubscription --> StreamSingleChatCompletion
    StreamSingleChatCompletion --> PlaygroundClient
    PlaygroundClient --> ChatCompletionChunk
    StreamSingleChatCompletion --> SpanPersist
```

Sources:
- [src/phoenix/server/api/subscriptions.py:75-85]()
- [src/phoenix/server/api/subscriptions.py:122-125]()
- [src/phoenix/server/api/helpers/playground_clients.py:149-175]()

---

# Page: AI Agent Backend (PxI)

# AI Agent Backend (PxI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [evals/harbor/README.md](evals/harbor/README.md)
- [evals/harbor/tasks/regression/prompt-hill-climb/README.md](evals/harbor/tasks/regression/prompt-hill-climb/README.md)
- [evals/harbor/tasks/regression/prompt-hill-climb/steps/step_01_create_evaluator/tests/check.py](evals/harbor/tasks/regression/prompt-hill-climb/steps/step_01_create_evaluator/tests/check.py)
- [evals/harbor/tasks/regression/prompt-hill-climb/steps/step_02_hill_climb/tests/check.py](evals/harbor/tasks/regression/prompt-hill-climb/steps/step_02_hill_climb/tests/check.py)
- [evals/harbor/tasks/regression/prompt-hill-climb/steps/step_03_compare/tests/check.py](evals/harbor/tasks/regression/prompt-hill-climb/steps/step_03_compare/tests/check.py)
- [evals/harbor/tasks/regression/prompt-hill-climb/tests/hill_climb_checks.py](evals/harbor/tasks/regression/prompt-hill-climb/tests/hill_climb_checks.py)
- [evals/harbor/tasks/regression/prompt-hill-climb/tests/test.sh](evals/harbor/tasks/regression/prompt-hill-climb/tests/test.sh)
- [evals/harbor/tasks/trail-benchmark-dev/count-traces/tests/expected.json](evals/harbor/tasks/trail-benchmark-dev/count-traces/tests/expected.json)
- [evals/harbor/tasks/trail-benchmark-dev/error-rate-by-length/tests/expected.json](evals/harbor/tasks/trail-benchmark-dev/error-rate-by-length/tests/expected.json)
- [evals/harbor/tasks/trail-benchmark-dev/most-failing-tool/tests/expected.json](evals/harbor/tasks/trail-benchmark-dev/most-failing-tool/tests/expected.json)
- [evals/harbor/tasks/trail-benchmark-dev/noop-surface-cost/tests/expected.json](evals/harbor/tasks/trail-benchmark-dev/noop-surface-cost/tests/expected.json)
- [evals/harbor/tasks/trail-benchmark-dev/pagedown-root-cause/tests/expected.json](evals/harbor/tasks/trail-benchmark-dev/pagedown-root-cause/tests/expected.json)
- [evals/harbor/tasks/trail-benchmark-dev/spend-concentration/tests/expected.json](evals/harbor/tasks/trail-benchmark-dev/spend-concentration/tests/expected.json)
- [evals/harbor/tasks/trail-benchmark-dev/top-error-category/tests/expected.json](evals/harbor/tasks/trail-benchmark-dev/top-error-category/tests/expected.json)
- [evals/harbor/tasks/trail-benchmark-dev/total-cost/tests/expected.json](evals/harbor/tasks/trail-benchmark-dev/total-cost/tests/expected.json)
- [evals/harbor/verifiers/harbor_verifiers/llm_judge.py](evals/harbor/verifiers/harbor_verifiers/llm_judge.py)
- [evals/harbor/verifiers/harbor_verifiers/verify.py](evals/harbor/verifiers/harbor_verifiers/verify.py)
- [evals/pxi/README.md](evals/pxi/README.md)
- [evals/pxi/datasets/experiment_observations.yaml](evals/pxi/datasets/experiment_observations.yaml)
- [evals/pxi/datasets/experiments_skill_trigger.yaml](evals/pxi/datasets/experiments_skill_trigger.yaml)
- [evals/pxi/datasets/in_app_links.yaml](evals/pxi/datasets/in_app_links.yaml)
- [evals/pxi/datasets/product_knowledge.yaml](evals/pxi/datasets/product_knowledge.yaml)
- [evals/pxi/datasets/set_spans_filter.yaml](evals/pxi/datasets/set_spans_filter.yaml)
- [evals/pxi/datasets/set_time_range.yaml](evals/pxi/datasets/set_time_range.yaml)
- [evals/pxi/evaluators/__init__.py](evals/pxi/evaluators/__init__.py)
- [evals/pxi/evaluators/filters.py](evals/pxi/evaluators/filters.py)
- [evals/pxi/evaluators/links.py](evals/pxi/evaluators/links.py)
- [evals/pxi/evaluators/text.py](evals/pxi/evaluators/text.py)
- [evals/pxi/evaluators/tools.py](evals/pxi/evaluators/tools.py)
- [evals/pxi/harness/agent_task.py](evals/pxi/harness/agent_task.py)
- [evals/pxi/harness/backend.py](evals/pxi/harness/backend.py)
- [evals/pxi/harness/reporting.py](evals/pxi/harness/reporting.py)
- [evals/pxi/harness/run_experiment.py](evals/pxi/harness/run_experiment.py)
- [js/app/src/pages/trace/span/LLMInput.tsx](js/app/src/pages/trace/span/LLMInput.tsx)
- [js/app/src/pages/trace/span/LLMSpanInfo.tsx](js/app/src/pages/trace/span/LLMSpanInfo.tsx)
- [scripts/capabilities_poc.py](scripts/capabilities_poc.py)
- [scripts/ci/test_skill_lint.py](scripts/ci/test_skill_lint.py)
- [scripts/sync_skills.py](scripts/sync_skills.py)
- [src/phoenix/server/agents/agent_factory.py](src/phoenix/server/agents/agent_factory.py)
- [src/phoenix/server/agents/capabilities/__init__.py](src/phoenix/server/agents/capabilities/__init__.py)
- [src/phoenix/server/agents/capabilities/anthropic_prompt_cache.py](src/phoenix/server/agents/capabilities/anthropic_prompt_cache.py)
- [src/phoenix/server/agents/capabilities/native_tool_retry.py](src/phoenix/server/agents/capabilities/native_tool_retry.py)
- [src/phoenix/server/agents/capabilities/tools/external/__init__.py](src/phoenix/server/agents/capabilities/tools/external/__init__.py)
- [src/phoenix/server/agents/prompts/__init__.py](src/phoenix/server/agents/prompts/__init__.py)
- [src/phoenix/server/agents/pydantic_ai/openinference_agent_wrapper.py](src/phoenix/server/agents/pydantic_ai/openinference_agent_wrapper.py)
- [src/phoenix/server/agents/pydantic_ai/openinference_capability_wrapper.py](src/phoenix/server/agents/pydantic_ai/openinference_capability_wrapper.py)
- [src/phoenix/server/agents/pydantic_ai/openinference_model_wrapper.py](src/phoenix/server/agents/pydantic_ai/openinference_model_wrapper.py)
- [src/phoenix/server/agents/pydantic_ai/tool_spans/_mixin.py](src/phoenix/server/agents/pydantic_ai/tool_spans/_mixin.py)
- [src/phoenix/server/api/helpers/agent_sessions.py](src/phoenix/server/api/helpers/agent_sessions.py)
- [src/phoenix/server/api/routers/agents.py](src/phoenix/server/api/routers/agents.py)
- [src/phoenix/server/cost_tracking/token_cost_calculator.py](src/phoenix/server/cost_tracking/token_cost_calculator.py)
- [src/phoenix/server/daemons/experiment_runner.py](src/phoenix/server/daemons/experiment_runner.py)
- [src/phoenix/tracers.py](src/phoenix/tracers.py)
- [tests/unit/harbor/cassettes/test_verify/test_reference_check_grades_semantic_answers.yaml](tests/unit/harbor/cassettes/test_verify/test_reference_check_grades_semantic_answers.yaml)
- [tests/unit/harbor/test_verify.py](tests/unit/harbor/test_verify.py)
- [tests/unit/pxi/evals/test_agent_task_inputs.py](tests/unit/pxi/evals/test_agent_task_inputs.py)
- [tests/unit/pxi/evals/test_datasets.py](tests/unit/pxi/evals/test_datasets.py)
- [tests/unit/pxi/evals/test_evaluator_matchers.py](tests/unit/pxi/evals/test_evaluator_matchers.py)
- [tests/unit/pxi/evals/test_evaluators.py](tests/unit/pxi/evals/test_evaluators.py)
- [tests/unit/pxi/evals/test_reporting.py](tests/unit/pxi/evals/test_reporting.py)
- [tests/unit/pxi/evals/test_run_experiment.py](tests/unit/pxi/evals/test_run_experiment.py)
- [tests/unit/server/agents/capabilities/cassettes/test_native_tool_retry/test_anthropic_accepts_converted_native_tool_history.yaml](tests/unit/server/agents/capabilities/cassettes/test_native_tool_retry/test_anthropic_accepts_converted_native_tool_history.yaml)
- [tests/unit/server/agents/capabilities/test_external_tools.py](tests/unit/server/agents/capabilities/test_external_tools.py)
- [tests/unit/server/agents/capabilities/test_native_tool_retry.py](tests/unit/server/agents/capabilities/test_native_tool_retry.py)
- [tests/unit/server/agents/pydantic_ai/test_openinference_agent_wrapper.py](tests/unit/server/agents/pydantic_ai/test_openinference_agent_wrapper.py)
- [tests/unit/server/agents/pydantic_ai/test_openinference_capability_wrapper.py](tests/unit/server/agents/pydantic_ai/test_openinference_capability_wrapper.py)
- [tests/unit/server/agents/pydantic_ai/test_openinference_model_wrapper.py](tests/unit/server/agents/pydantic_ai/test_openinference_model_wrapper.py)
- [tests/unit/server/agents/test_agent_factory.py](tests/unit/server/agents/test_agent_factory.py)
- [tests/unit/server/agents/test_agents_router.py](tests/unit/server/agents/test_agents_router.py)
- [tests/unit/server/api/cassettes/test_subscriptions/TestChatCompletionOverDatasetSubscription.test_example_dispatched_as_previous_example_finishes_is_not_dropped.yaml](tests/unit/server/api/cassettes/test_subscriptions/TestChatCompletionOverDatasetSubscription.test_example_dispatched_as_previous_example_finishes_is_not_dropped.yaml)
- [tests/unit/server/api/helpers/test_agent_sessions.py](tests/unit/server/api/helpers/test_agent_sessions.py)
- [tests/unit/server/api/mutations/test_agent_session_mutations.py](tests/unit/server/api/mutations/test_agent_session_mutations.py)
- [tests/unit/server/api/routers/test_agents.py](tests/unit/server/api/routers/test_agents.py)
- [tests/unit/server/daemons/test_experiment_runner.py](tests/unit/server/daemons/test_experiment_runner.py)
- [tests/unit/test_tracers.py](tests/unit/test_tracers.py)

</details>



The AI Agent Backend, known as Phoenix Intelligence (PxI), is the server-side system powering Phoenix's AI assistant capabilities. It enables the Phoenix frontend to interact seamlessly with diverse Large Language Models (LLMs) through a unified interface, facilitating agent orchestration, tool execution, and context enrichment based on the application's state. The backend also manages ingestion and export of OpenTelemetry traces from agent conversations, supporting observability and cost accounting.

---

## Purpose and Scope

PxI serves as the foundational system for:

- **AI Agent Orchestration**: Managing agent message flows, tool invocation, and response generation via `pydantic-ai`.
- **Model Selection**: Providing a flexible and extensible mechanism to select LLM providers or custom-defined models via `build_model` [src/phoenix/server/agents/model_factory.py:102-185]().
- **Tool Capabilities**: Offering Phoenix-specific tools (e.g., querying traces, annotations) and external tools to agents as first-class capabilities in `build_agent` [src/phoenix/server/agents/agent_factory.py:69-94]().
- **Context Resolution**: Incorporating rich contextual information derived from Phoenix’s data layer and UI state into agent interactions using `resolve_contexts` [src/phoenix/server/agents/context.py:1-136]().
- **REST API Interface**: Exposing a `/v1/agents/assistant/chat` endpoint compatible with the Vercel AI SDK [src/phoenix/server/api/routers/agents.py:1-202]().
- **Tracing and Telemetry**: Recording detailed OpenTelemetry traces from agent interactions for observability and cost tracking via `Tracer` [src/phoenix/tracers.py:116-183]().
- **Evaluation Harness**: Running experiments to validate and benchmark agent behavior using live Phoenix datasets in `evals/pxi/` and `evals/harbor/`.

Sources:
- [src/phoenix/server/api/routers/agents.py:1-202]()
- [src/phoenix/server/agents/agent_factory.py:69-94]()
- [src/phoenix/server/agents/model_factory.py:102-185]()
- [src/phoenix/server/agents/context.py:1-136]()
- [src/phoenix/tracers.py:116-183]()

---

## Architecture Overview

The PxI backend is implemented around FastAPI routers (such as `src/phoenix/server/api/routers/agents.py`) which handle chat request processing and streaming responses [src/phoenix/server/api/routers/agents.py:1-315](). It integrates deeply with `pydantic-ai` for agent definitions and OpenTelemetry for observability.

### Code-Entity Architecture Bridge

```mermaid
graph TD
    UI["Phoenix Frontend (AgentChatPanel)"] --> Router["POST /v1/agents/assistant/chat <br/> src/phoenix/server/api/routers/agents.py"]
    Router --> Body["ChatRequestBody <br/> src/phoenix/server/api/routers/agents.py"]
    Body --> Context["resolve_contexts() <br/> src/phoenix/server/agents/context.py"]
    Body --> Model["build_model() <br/> src/phoenix/server/agents/model_factory.py"]
    Context --> Agent["build_agent() <br/> src/phoenix/server/agents/agent_factory.py"]
    Model --> Agent
    Agent --> Wrapper["OpenInferenceAgentWrapper <br/> src/phoenix/server/agents/pydantic_ai/openinference_agent_wrapper.py"]
    Wrapper --> Tracer["Tracer <br/> src/phoenix/tracers.py"]
    Tracer --> DB["Database Persistence <br/> models.Trace & models.Span"]
```
Sources:
- [src/phoenix/server/api/routers/agents.py:1-315]()
- [src/phoenix/server/agents/agent_factory.py:69-94]()
- [src/phoenix/server/agents/model_factory.py:102-185]()
- [src/phoenix/server/agents/context.py:1-136]()
- [src/phoenix/tracers.py:116-183]()

---

## `/agents` REST Endpoint

The principal endpoint for AI agent communication is defined in `src/phoenix/server/api/routers/agents.py`:

`POST /v1/agents/assistant/chat`

This endpoint manages chat-based AI agent message exchanges with support for streaming responses compatible with the Vercel AI SDK UI [src/phoenix/server/api/routers/agents.py:1-202]().

### Request and Response Models

- **`ChatRequestBody`**: Validates incoming chat requests containing contexts, messages, and model selections [src/phoenix/server/api/routers/agents.py:1-202]().
- **`contexts`**: An array of discriminated union types representing UI or domain contexts resolved via `resolve_contexts` [src/phoenix/server/agents/context.py:1-136]().
- **`messages`**: Array of chat messages preserving context, user role, and UI metadata.
- **`model`**: An `AgentModelSelection` object specifying provider and model name [src/phoenix/server/api/routers/agents.py:140-145]().
- **Streaming Chunks**: Emitted via `VercelAIAdapter` to stream text, tool calls, and completion lifecycle events [src/phoenix/server/api/routers/agents.py:41-70]().

Sources:
- [src/phoenix/server/api/routers/agents.py:1-202]()
- [src/phoenix/server/agents/context.py:1-136]()

---

## Agent Factory (`build_agent`)

The agent factory function `build_agent` assembles a `pydantic_ai.Agent` instance with configured tools, prompts, and model bindings [src/phoenix/server/agents/agent_factory.py:69-94]().

### Capabilities Composed

- **`GetCurrentDatetimeCapability`**: Injects current date-time tooling [src/phoenix/server/agents/agent_factory.py:104-106]().
- **`UIContextsCapability`**: Provides access to resolved Phoenix UI and application state [src/phoenix/server/agents/agent_factory.py:113-113]().
- **`BashCapability`**: Enables execution of shell commands in a sandboxed environment when configured [src/phoenix/server/agents/agent_factory.py:116-126]().
- **`MintlifyDocsMCPCapability`**: Integrates MCP server for documentation tooling [src/phoenix/server/agents/agent_factory.py:129-135]().
- **`PhoenixMCPCapability`**: Integrates Phoenix MCP server for GraphQL API access [src/phoenix/server/agents/agent_factory.py:136-151]().
- **`GitHubMCPCapability`**: Provides GitHub interaction capabilities [src/phoenix/server/agents/agent_factory.py:152-166]().

Sources:
- [src/phoenix/server/agents/agent_factory.py:69-166]()

---

## Model Selection (`build_model`)

The model factory resolves model configurations into concrete LLM clients [src/phoenix/server/agents/model_factory.py:102-185]().

### Provider Resolution & Credential Handling

- **Built-in Providers**: Loads credentials from Phoenix secret storage, falling back to environment variables (e.g., `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`).
- **Custom Providers**: Resolves configurations via database identifiers (`GlobalID`) referencing custom generative model entries.
- **Instrumentation**: Automatically wraps model clients with OpenInference tracking wrappers to capture LLM spans.

Sources:
- [src/phoenix/server/agents/model_factory.py:102-185]()

---

## Tool Capabilities

PxI equips agents with specialized tool suites:

- **External Tools**: Registered dynamically via frontend configuration [src/phoenix/server/agents/capabilities/tools/external/__init__.py]().
- **Internal Tools**: Native operations including datetime lookup, bash execution (`BashCapability`), and experiment handling [src/phoenix/server/agents/capabilities/tools/internal/bash.py:34-95]().
- **Skills and MCP Integration**: Bundles domain skill sets (`phoenix.server.mcp.skills`) and Model Context Protocol servers (`phoenix.server.mcp_server`) [src/phoenix/server/mcp_server.py:1-73]().

Sources:
- [src/phoenix/server/agents/capabilities/tools/external/__init__.py]()
- [src/phoenix/server/agents/capabilities/tools/internal/bash.py:34-95]()
- [src/phoenix/server/mcp_server.py:1-73]()

---

## Context Resolution

The context resolution module converts frontend state payloads into typed domain structures using `resolve_contexts` [src/phoenix/server/agents/context.py:1-136]().

### Context-to-Code Mapping

```mermaid
graph LR
    UIState["Frontend UI State Payload"] --> Resolver["resolve_contexts() <br/> src/phoenix/server/agents/context.py"]
    Resolver --> App["AppContext"]
    Resolver --> Proj["ProjectContext"]
    Resolver --> Trace["TraceContext / AgentSpanContext"]
    Resolver --> Dataset["DatasetContext"]
    Resolver --> Playground["PlaygroundContext"]
    Resolver --> Evals["LlmEvaluatorUIContext / CodeEvaluatorUIContext"]
```
Sources:
- [src/phoenix/server/agents/context.py:1-136]()
- [tests/unit/server/agents/test_agent_factory.py:81-94]()

---

## OpenTelemetry Tracing (PxI)

### Tracer Implementation

The `Tracer` class in `src/phoenix/tracers.py` wraps an OpenTelemetry `TracerProvider`, buffering spans in-memory and converting them to database models (`models.Trace`, `models.Span`, `models.SpanCost`) [src/phoenix/tracers.py:116-183]().

Key design aspects:
- Raised attribute limits (`max_span_attributes=100_000`) to prevent eviction of long chat histories [src/phoenix/tracers.py:176-179]().
- Detached context propagation via `detached_otel_context` [src/phoenix/tracers.py:66-76]().
- Cost calculation integration via `SpanCostCalculator` [src/phoenix/tracers.py:148-154]().

Sources:
- [src/phoenix/tracers.py:60-183]()
- [tests/unit/test_tracers.py:105-107]()

---

## PXI Evaluation Harness

PxI maintains an evaluation suite (`evals/pxi/`) to validate and benchmark agent capabilities against datasets.

- **Harness Infrastructure**: `evals/pxi/harness/agent_task.py` sets up agent runs with isolated trace collection [evals/pxi/harness/agent_task.py]().
- **Integration**: Supports local and CI execution (via `.github/workflows/pxi-evals.yml`) to ensure regression testing of agent behavior [evals/pxi/README.md]().

Sources:
- [evals/pxi/harness/agent_task.py]()
- [evals/pxi/README.md]()
- [.github/workflows/pxi-evals.yml:1-166]()

---

## Harbor Server-Agent Evaluation Framework

The Harbor framework integration (`evals/harbor/`) provides rigorous end-to-end evaluation of server-side agents [evals/harbor/README.md]()

- **Plugin Architecture**: The `PhoenixJobPlugin` records evaluation jobs directly into Phoenix as datasets, experiments, runs, and evaluations.
- **Data Mapping**: Maps Harbor tasks to dataset examples, trials to experiment runs, and rewards to dense evaluation scores.

Sources:
- [evals/harbor/README.md]()

---

# Page: Sessions & Annotations

# Sessions & Annotations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/phoenix/db/insertion/document_annotation.py](src/phoenix/db/insertion/document_annotation.py)
- [src/phoenix/db/insertion/span_annotation.py](src/phoenix/db/insertion/span_annotation.py)
- [src/phoenix/db/insertion/trace_annotation.py](src/phoenix/db/insertion/trace_annotation.py)
- [src/phoenix/db/insertion/types.py](src/phoenix/db/insertion/types.py)
- [src/phoenix/db/types/annotation_configs.py](src/phoenix/db/types/annotation_configs.py)
- [src/phoenix/server/api/auth.py](src/phoenix/server/api/auth.py)
- [src/phoenix/server/api/dataloaders/session_io.py](src/phoenix/server/api/dataloaders/session_io.py)
- [src/phoenix/server/api/dataloaders/session_num_traces.py](src/phoenix/server/api/dataloaders/session_num_traces.py)
- [src/phoenix/server/api/dataloaders/session_token_usages.py](src/phoenix/server/api/dataloaders/session_token_usages.py)
- [src/phoenix/server/api/dataloaders/span_annotations.py](src/phoenix/server/api/dataloaders/span_annotations.py)
- [src/phoenix/server/api/dataloaders/trace_by_trace_ids.py](src/phoenix/server/api/dataloaders/trace_by_trace_ids.py)
- [src/phoenix/server/api/dataloaders/trace_root_spans.py](src/phoenix/server/api/dataloaders/trace_root_spans.py)
- [src/phoenix/server/api/helpers/annotations.py](src/phoenix/server/api/helpers/annotations.py)
- [src/phoenix/server/api/input_types/CreateSpanAnnotationInput.py](src/phoenix/server/api/input_types/CreateSpanAnnotationInput.py)
- [src/phoenix/server/api/input_types/CreateTraceAnnotationInput.py](src/phoenix/server/api/input_types/CreateTraceAnnotationInput.py)
- [src/phoenix/server/api/input_types/PatchAnnotationInput.py](src/phoenix/server/api/input_types/PatchAnnotationInput.py)
- [src/phoenix/server/api/mutations/annotation_config_mutations.py](src/phoenix/server/api/mutations/annotation_config_mutations.py)
- [src/phoenix/server/api/mutations/api_key_mutations.py](src/phoenix/server/api/mutations/api_key_mutations.py)
- [src/phoenix/server/api/mutations/span_annotations_mutations.py](src/phoenix/server/api/mutations/span_annotations_mutations.py)
- [src/phoenix/server/api/mutations/trace_annotations_mutations.py](src/phoenix/server/api/mutations/trace_annotations_mutations.py)
- [src/phoenix/server/api/routers/v1/annotation_configs.py](src/phoenix/server/api/routers/v1/annotation_configs.py)
- [src/phoenix/server/api/routers/v1/annotations.py](src/phoenix/server/api/routers/v1/annotations.py)
- [src/phoenix/server/api/routers/v1/projects.py](src/phoenix/server/api/routers/v1/projects.py)
- [src/phoenix/server/api/routers/v1/sessions.py](src/phoenix/server/api/routers/v1/sessions.py)
- [src/phoenix/server/api/routers/v1/users.py](src/phoenix/server/api/routers/v1/users.py)
- [src/phoenix/server/api/routers/v1/utils.py](src/phoenix/server/api/routers/v1/utils.py)
- [src/phoenix/server/api/types/Annotation.py](src/phoenix/server/api/types/Annotation.py)
- [src/phoenix/server/api/types/AnnotationConfig.py](src/phoenix/server/api/types/AnnotationConfig.py)
- [src/phoenix/server/api/types/SpanAnnotation.py](src/phoenix/server/api/types/SpanAnnotation.py)
- [src/phoenix/server/api/types/TraceAnnotation.py](src/phoenix/server/api/types/TraceAnnotation.py)
- [tests/integration/annotation_configs/test_project_annotation_configs.py](tests/integration/annotation_configs/test_project_annotation_configs.py)
- [tests/integration/client/conftest.py](tests/integration/client/conftest.py)
- [tests/integration/client/test_annotations.py](tests/integration/client/test_annotations.py)
- [tests/integration/client/test_users.py](tests/integration/client/test_users.py)
- [tests/unit/db/types/test_annotation_configs.py](tests/unit/db/types/test_annotation_configs.py)
- [tests/unit/server/api/helpers/test_annotations.py](tests/unit/server/api/helpers/test_annotations.py)
- [tests/unit/server/api/mutations/test_annotation_config_mutations.py](tests/unit/server/api/mutations/test_annotation_config_mutations.py)
- [tests/unit/server/api/mutations/test_span_annotation_mutations.py](tests/unit/server/api/mutations/test_span_annotation_mutations.py)
- [tests/unit/server/api/mutations/test_trace_annotation_mutations.py](tests/unit/server/api/mutations/test_trace_annotation_mutations.py)
- [tests/unit/server/api/routers/test_oauth2_authorization_server.py](tests/unit/server/api/routers/test_oauth2_authorization_server.py)
- [tests/unit/server/api/routers/v1/test_annotation_configs.py](tests/unit/server/api/routers/v1/test_annotation_configs.py)
- [tests/unit/server/api/routers/v1/test_annotations.py](tests/unit/server/api/routers/v1/test_annotations.py)
- [tests/unit/server/api/routers/v1/test_list_project_traces.py](tests/unit/server/api/routers/v1/test_list_project_traces.py)
- [tests/unit/server/api/routers/v1/test_projects.py](tests/unit/server/api/routers/v1/test_projects.py)
- [tests/unit/server/api/routers/v1/test_sessions.py](tests/unit/server/api/routers/v1/test_sessions.py)
- [tests/unit/server/api/routers/v1/test_users.py](tests/unit/server/api/routers/v1/test_users.py)
- [tests/unit/server/api/types/test_SpanAnnotation.py](tests/unit/server/api/types/test_SpanAnnotation.py)
- [tests/unit/server/api/types/test_TraceAnnotation.py](tests/unit/server/api/types/test_TraceAnnotation.py)

</details>



This page details Phoenix's implementation of project sessions (multi-turn conversation grouping), session annotations, and the comprehensive annotation system for spans and traces. Project sessions group related traces into logical units of conversation, while annotations enrich spans, traces, and sessions with qualitative and quantitative feedback crucial for LLM evaluation, debugging, and analytics.

---

## Project Sessions

Project sessions provide dynamic, time-bounded groupings of related traces, typically representing multi-turn conversations or execution sequences within a defined user context.

### Data Model and Lifecycle

The foundational data model for sessions is the SQLAlchemy model `models.ProjectSession` [src/phoenix/db/models.py](). This model stores key metadata:
- `id`: Internal primary key
- `session_id`: User-supplied string identifying the session
- `project_id`: Foreign key linking to the parent project
- `start_time` and `end_time`: Timestamps establishing the temporal boundaries of the session

Sessions are managed dynamically during span ingestion (`src/phoenix/db/insertion/span.py`). The span insertion pipeline evaluates session associations:
- If a trace already belongs to a session (`project_session_rowid`), that relationship is retained to preserve session integrity.
- If a trace lacks a session but the incoming span specifies a `session_id`, Phoenix attempts to locate an existing `ProjectSession` matching that `session_id` and project.
  - If found, the session's time bounds (`start_time`, `end_time`) are expanded if the span extends them.
  - If not found, a new `ProjectSession` record is instantiated.

Sources: [src/phoenix/db/models.py](), [src/phoenix/db/insertion/span.py]()

### Session API and Client Resources

Sessions are exposed via GraphQL (`src/phoenix/server/api/types/ProjectSession.py`) and REST endpoints (`src/phoenix/server/api/routers/v1/sessions.py`). Clients can programmatically list, retrieve, and inspect session records and their associated conversational turns using helper methods in the client SDK.

Key fields on `ProjectSession` include:
- `id`: Relay GlobalID
- `sessionId`: User-provided session identifier string
- `startTime` and `endTime`: Temporal range
- `numTraces` and `numTracesWithError`: Trace statistics resolved via DataLoaders
- `tracesConnection`: Paginated connection for child traces

Sources: [src/phoenix/server/api/routers/v1/sessions.py](), [src/phoenix/server/api/types/ProjectSession.py]()

### Diagram: Natural Language to Code — Sessions

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserSession["UserConversationSession"]
        TraceGrouping["TraceGroupingBySessionId"]
        CostAggregation["SessionTokenAndCostAggregation"]
    end

    subgraph "CodeEntitySpace"
        PSModel["models.ProjectSession"]
        InsertSpan["insert_span"]
        DLTraces["session_num_traces"]
        GraphQLAPI["ProjectSession"]
        ClientRes["Sessions.list"]
    end

    UserSession --> TraceGrouping
    TraceGrouping --> InsertSpan
    InsertSpan --> PSModel
    PSModel --> DLTraces
    DLTraces --> GraphQLAPI
    GraphQLAPI --> ClientRes
    CostAggregation --> GraphQLAPI
```
*Figure 1: Bridging conversational sessions to Phoenix server models and client SDKs.*

Sources: [src/phoenix/db/models.py](), [src/phoenix/db/insertion/span.py](), [src/phoenix/server/api/routers/v1/sessions.py]()

---

## Annotation System

The annotation system allows attaching structured scores, categorical labels, explanations, and metadata to spans, traces, and project sessions.

### Core Annotation Models

Phoenix defines distinct SQLAlchemy models for each target entity level:
- `SpanAnnotation`: Attached to individual spans [src/phoenix/db/models.py]()
- `TraceAnnotation`: Attached to root traces [src/phoenix/db/models.py]()
- `ProjectSessionAnnotation`: Attached to project sessions [src/phoenix/db/models.py]()

Each annotation record stores:
- `name`: Feature or evaluation metric name (the reserved name `"note"` is prohibited for general annotations) [src/phoenix/server/api/mutations/span_annotations_mutations.py:28-33]()
- `label` and `score`: Categorical label and numeric evaluation score
- `explanation`: Textual reasoning or rationale
- `metadata_`: JSON dictionary for arbitrary extra attributes
- `annotator_kind`: Origin classification (`LLM`, `CODE`, `HUMAN`) [tests/integration/client/test_annotations.py:31-31]()
- `source` and `identifier`: Provenance tracking fields

Sources: [src/phoenix/db/models.py](), [src/phoenix/server/api/mutations/span_annotations_mutations.py:28-33](), [tests/integration/client/test_annotations.py:31-31]()

### Annotation Configuration

Annotation behavior, validation bounds, and allowed values are governed by `AnnotationConfig` entities:
- **Categorical**: Discrete choices with associated scores and optimization directions [src/phoenix/db/types/annotation_configs.py](), [src/phoenix/server/api/types/AnnotationConfig.py:59-78]()
- **Continuous**: Bounded numeric ranges [src/phoenix/server/api/types/AnnotationConfig.py:82-101]()
- **Freeform**: Unstructured text or thresholds [src/phoenix/server/api/types/AnnotationConfig.py:105-111]()

Mutations for managing annotation configurations are handled in `AnnotationConfigMutationMixin` [src/phoenix/server/api/mutations/annotation_config_mutations.py:163-201]().

Sources: [src/phoenix/db/types/annotation_configs.py](), [src/phoenix/server/api/types/AnnotationConfig.py:59-111](), [src/phoenix/server/api/mutations/annotation_config_mutations.py:163-201]()

### Annotation API Mutations

Annotations are managed through GraphQL mutations supporting upsert semantics (e.g., `create_span_annotations` in `SpanAnnotationMutationMixin` and `create_trace_annotations` in `TraceAnnotationMutationMixin`) [src/phoenix/server/api/mutations/span_annotations_mutations.py:43-150](), [src/phoenix/server/api/mutations/trace_annotations_mutations.py:43-148]().

Key mutation workflows:
1. Validate input payloads and enforce that annotation names do not equal `"note"` [src/phoenix/server/api/mutations/span_annotations_mutations.py:51-52]().
2. Resolve global IDs to internal database row IDs [src/phoenix/server/api/mutations/span_annotations_mutations.py:58-66]().
3. Verify target span or trace existence [src/phoenix/server/api/mutations/span_annotations_mutations.py:68-80]().
4. Perform an upsert (`SELECT` existing by `(rowid, name, identifier)` and update, or `INSERT` new record) [src/phoenix/server/api/mutations/span_annotations_mutations.py:103-127]().
5. Emit DML events (`SpanAnnotationInsertEvent`, `TraceAnnotationInsertEvent`) to update event queues and subscribers [src/phoenix/server/api/mutations/trace_annotations_mutations.py:133-136]().

Sources: [src/phoenix/server/api/mutations/span_annotations_mutations.py:43-150](), [src/phoenix/server/api/mutations/trace_annotations_mutations.py:43-148]()

### Diagram: Natural Language to Code — Annotations

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserFeedback["UserQualitativeFeedback"]
        EvalScores["LLMEvaluationScoresAndExplanations"]
        AnnotationRules["AnnotationConfigurationsAndConstraints"]
    end

    subgraph "CodeEntitySpace"
        SpanAnno["models.SpanAnnotation"]
        TraceAnno["models.TraceAnnotation"]
        AnnoConfig["models.AnnotationConfig"]
        MutSpanAnno["create_span_annotations"]
        MutConfig["create_annotation_config"]
    end

    UserFeedback --> MutSpanAnno
    EvalScores --> SpanAnno
    AnnotationRules --> MutConfig
    MutConfig -.-> AnnoConfig
    MutSpanAnno -.-> SpanAnno
```
*Figure 2: Mapping user feedback and evaluation metrics to Phoenix annotation database models and mutations.*

Sources: [src/phoenix/db/models.py](), [src/phoenix/server/api/mutations/annotation_config_mutations.py:163-201](), [src/phoenix/server/api/mutations/span_annotations_mutations.py:43-150]()

---

## Data Loading, Summaries, and Session Filter DSL

To support efficient frontend rendering and aggregation, Phoenix implements specialized data loading and filtering subsystems:

- **Annotation Summaries**: Backed by optimized DataLoaders that batch and cache annotation summary queries per project, annotation name, and entity type, leveraging two-tier TTL and LFU caches.
- **Session Filter DSL**: Implemented in `phoenix.server.session_filters`, this domain-specific language parses filter expressions to restrict project sessions based on multi-criteria attribute conditions across traces and annotations. These expressions integrate directly into GraphQL query resolvers and REST endpoints (`src/phoenix/server/api/routers/v1/sessions.py`).

Sources: [src/phoenix/server/session_filters.py](), [src/phoenix/server/api/routers/v1/sessions.py]()

---

## Summary

Phoenix project sessions and annotations combine to deliver robust multi-turn conversation tracking and multi-tier feedback evaluation. Through dynamic span-based session grouping, strict upsert mutation semantics, configurable annotation definitions, and flexible DSL filtering, Phoenix provides a comprehensive environment for monitoring and evaluating complex LLM applications.

---

# Sources

- [src/phoenix/db/models.py]()
- [src/phoenix/db/insertion/span.py]()
- [src/phoenix/server/api/types/ProjectSession.py]()
- [src/phoenix/server/api/types/AnnotationConfig.py]()
- [src/phoenix/server/api/mutations/annotation_config_mutations.py:163-201]()
- [src/phoenix/server/api/mutations/span_annotations_mutations.py:28-150]()
- [src/phoenix/server/api/mutations/trace_annotations_mutations.py:43-148]()
- [src/phoenix/server/api/routers/v1/sessions.py]()
- [tests/integration/client/test_annotations.py:31-31]()
- [src/phoenix/server/session_filters.py]()
- [src/phoenix/db/types/annotation_configs.py]()

---

# Page: Development & Deployment

# Development & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/config.toml](.codex/config.toml)
- [.codex/hooks.json](.codex/hooks.json)
- [.codex/hooks/run_changed_file_checks.sh](.codex/hooks/run_changed_file_checks.sh)
- [.gitignore](.gitignore)
- [.vscode/extensions.json](.vscode/extensions.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)

</details>



This page provides an overview of the development workflows, testing strategies, continuous integration and delivery (CI/CD) pipelines, release management, Kubernetes deployment architectures, documentation systems, agent plugin distribution, and agentic PR automation for the Phoenix monorepo. As a parent overview, it summarizes operational concerns across Python and TypeScript environments, linking to dedicated child pages for deep technical details.

---

## 6.1. Development Workflow & Tooling

Development at Phoenix relies on a unified workspace configuration supporting Python (`uv`, `tox`, `Makefile`) and TypeScript (`pnpm`, Vite, Relay) ecosystems [DEVELOPMENT.md:32-56](). Developers set up their environments by executing `uv sync --all-extras --all-packages` for Python dependencies and `pnpm install` alongside `pnpm build` under the `js/` directory for the React frontend [DEVELOPMENT.md:36-49](). Process orchestration is managed locally via `dekit` through `pnpm dev`, which spins up the FastAPI server, Vite dev server, and trace generator concurrently with hot-reloading [DEVELOPMENT.md:43-58](). Automated code checks and pre-commit hooks are enforced using `ruff` and custom hook scripts under `.codex/hooks/` [.codex/hooks/run_changed_file_checks.sh:75-100]().

For details on setting up your environment, pre-commit hooks, code formatting, linting, and local DevOps containers, see [Development Workflow & Tooling](#6.1).

```mermaid
graph TD
  classDef code fill:#fff,stroke:#333,stroke-width:2px;
  
  subgraph "Code Entity Space"
    UvSync["uv sync --all-packages"]:::code
    PnpmBuild["pnpm build (js/app)"]:::code
    ToxEnv["tox.ini (tox run -e unit_tests)"]:::code
    DekitRun["pnpm dev (dekit process manager)"]:::code
    HookScript[".codex/hooks/run_changed_file_checks.sh"]:::code
  end

  Developer["Developer Setup"] --> UvSync
  Developer --> PnpmBuild
  UvSync --> ToxEnv
  UvSync --> DekitRun
  PnpmBuild --> DekitRun
  HookScript --> UvSync

  title["Development Workflow Architecture"]
```
Sources: [DEVELOPMENT.md:36-58](), [.codex/hooks/run_changed_file_checks.sh:75-100](), [tox.ini:1-165]()

---

## 6.2. Testing Strategy

Phoenix employs a multi-tiered testing strategy spanning unit tests, integration tests against both SQLite and PostgreSQL backends, and end-to-end browser tests powered by Playwright [DEVELOPMENT.md:120-158](). Test execution is primarily orchestrated using `tox`, which runs isolated virtual environments for distinct packages (`arize-phoenix`, `phoenix-client`, `phoenix-evals`, `phoenix-otel`) [tox.ini:1-165](). Integration and canary tests validate database migrations, mock LLM servers, and client SDK contracts.

For details on writing and executing tests, configuring database fixtures, integration-docs testing, and running E2E suites, see [Testing Strategy](#6.2).

```mermaid
graph TD
  classDef code fill:#fff,stroke:#333,stroke-width:2px;

  subgraph "Code Entity Space"
    ToxIni["tox.ini (tox environments)"]:::code
    UnitTests["tests/unit/ (tox run -e unit_tests)"]:::code
    IntTests["tests/integration/ (tox run -e integration_tests)"]:::code
    PlaywrightCI[".github/workflows/playwright.yaml"]:::code
  end

  ToxIni --> UnitTests
  ToxIni --> IntTests
  PlaywrightCI --> PlaywrightRun["Playwright E2E Suite"]

  title["Testing Architecture Overview"]
```
Sources: [tox.ini:1-165](), [.github/workflows/playwright.yaml:1-132]()

---

## 6.3. CI/CD Pipeline

The continuous integration and deployment pipeline is driven by GitHub Actions, featuring conditional execution paths managed via path filters (`dorny/paths-filter`) to optimize build times [python-CI.yml:44-46](). Dedicated workflows handle Python matrix testing across multiple versions [python-CI.yml:114-184](), TypeScript type-checking and linting [typescript-CI.yml:41-101](), Playwright UI tests [playwright.yaml:44-136](), and automated cost-model synchronization [cost-sync.yml:1-89]().

For details on workflow triggers, quality gates, Docker build pipelines, and Claude-driven automation workflows, see [CI/CD Pipeline](#6.3).

```mermaid
graph TD
  classDef code fill:#fff,stroke:#333,stroke-width:2px;

  subgraph "Code Entity Space"
    PythonWorkflow[".github/workflows/python-CI.yml"]:::code
    TSWorkflow[".github/workflows/typescript-CI.yml"]:::code
    PlaywrightWorkflow[".github/workflows/playwright.yaml"]:::code
    CostSyncWorkflow[".github/workflows/cost-sync.yml"]:::code
  end

  Trigger["Push / PR Event"] --> PythonWorkflow
  Trigger --> TSWorkflow
  Trigger --> PlaywrightWorkflow
  Trigger --> CostSyncWorkflow

  title["CI/CD Workflow Pipeline"]
```
Sources: [.github/workflows/python-CI.yml:1-210](), [.github/workflows/typescript-CI.yml:1-91](), [.github/workflows/playwright.yaml:1-132](), [.github/workflows/cost-sync.yml:1-89]()

---

## 6.4. Release Management

Release management is automated using `release-please` configuration files, enforcing PEP 440-compliant semantic versioning across Python and TypeScript packages. The release pipeline generates changelogs, publishes production packages to PyPI and npm, and cuts pre-release development builds tied to specific commit SHAs [publish.yaml:18-22](). Container images are built for multiple architectures and pushed to registries alongside automatic manifest updates.

For release strategies, versioning schemes, changesets, and package publishing workflows, see [Release Management](#6.4).

Sources: [.github/workflows/publish.yaml:1-178](), [.github/workflows/release.yml:1-24]()

---

## 6.5. Kubernetes Deployment

Phoenix provides multi-stage `Dockerfile` definitions that bundle distroless Python container images with pre-compiled web assets and sandbox runtimes [Dockerfile:32-148](). Self-hosting is supported via Helm charts (`helm/`) and Kustomize manifests (`kustomize/`), enabling customizable deployments with PostgreSQL or SQLite persistence, secure ingress controllers, and built-in Prometheus metrics scraping [helm/values.yaml]().

For configuration parameters, authentication setups, database strategies, and Helm chart installation instructions, see [Kubernetes Deployment](#6.5).

```mermaid
graph TD
  classDef code fill:#fff,stroke:#333,stroke-width:2px;

  subgraph "Code Entity Space"
    Dockerfile["Dockerfile (Multi-stage build)"]:::code
    HelmValues["helm/values.yaml"]:::code
    KustomizeBase["kustomize/base/phoenix.yaml"]:::code
  end

  Dockerfile --> ContainerImage["Distroless Phoenix Image"]
  HelmValues --> HelmChart["Helm Deployment Chart"]
  KustomizeBase --> KustomizeDeploy["Kustomize Manifests"]

  title["Deployment Artifact Architecture"]
```
Sources: [Dockerfile:1-148](), [helm/values.yaml](), [kustomize/base/phoenix.yaml:1-41]()

---

## 6.6. API Reference Documentation

Phoenix documentation is built using Sphinx with autodoc extensions to extract docstrings from core Python modules, hosting generated outputs on ReadTheDocs. Additionally, a Mintlify documentation site driven by `docs.json` configuration provides user guides, SDK references, sitemap generation, and structured API reference documentation.

For instructions on updating docstrings, regenerating API references, managing Mintlify docs, and previewing documentation locally, see [API Reference Documentation](#6.6).

Sources: [.gitignore:85-87](), [DEVELOPMENT.md:150-176]()

---

## 6.7. Agent Skills & Plugin Distribution

The repository packages reusable AI agent capabilities under `.agents/skills` and distributes verified plugins for Claude and Codex environments via the `plugins/` directory. These configurations are tracked using `skills-lock.json` and tested against harness environments such as Harbor (`evals/harbor/`) to ensure reliable tool-calling and API interactions.

For details on creating custom skills, managing locks, configuring `.claude/.cursor/.codex` rules, and testing plugin integrations, see [Agent Skills & Plugin Distribution](#6.7).

```mermaid
graph TD
  classDef code fill:#fff,stroke:#333,stroke-width:2px;

  subgraph "Code Entity Space"
    AgentSkills[".agents/skills/ Library"]:::code
    PluginsDir["plugins/ Directory"]:::code
    HarborEval["evals/harbor/ Framework"]:::code
  end

  AgentSkills --> PluginsDir
  PluginsDir --> HarborEval

  title["Agent Skills and Plugin Ecosystem"]
```
Sources: [.gitignore:113-116](), [.codex/config.toml:1-2](), [evals/harbor/README.md:1-22]()

---

## 6.8. Factory: Agentic PR Automation

The `factory/` directory houses the agent-driven dispatch, review, log-scan, and finish pipelines that automate software engineering tasks within the repository. Operating in tandem with GitHub Actions workflows, agent role definitions (such as bug-fixer, feature-builder, and pr-reviewer) rely on established rubrics and vaults configurations to inspect code changes, enforce contribution standards [CONTRIBUTING.md:1-112](), and execute validation checks.

For detailed information on configuring agent roles, review pipelines, log-scan scripts, and vaults, see [Factory: Agentic PR Automation](#6.8).

```mermaid
graph TD
  classDef code fill:#fff,stroke:#333,stroke-width:2px;

  subgraph "Code Entity Space"
    HookScript[".codex/hooks/run_changed_file_checks.sh"]:::code
    ContributingGuide["CONTRIBUTING.md"]:::code
    ExtensionsJson[".vscode/extensions.json"]:::code
  end

  FactoryDispatch["Agent Dispatch Pipeline"] --> HookScript
  FactoryDispatch --> ContributingGuide
  ExtensionsJson --> DevEnvironment["Development Tooling"]

  title["Agentic Automation and Hook Architecture"]
```
Sources: [.codex/hooks/run_changed_file_checks.sh:1-100](), [CONTRIBUTING.md:1-112](), [.vscode/extensions.json:1-24]()

---

# Page: Development Workflow & Tooling

# Development Workflow & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/config.toml](.codex/config.toml)
- [.codex/hooks.json](.codex/hooks.json)
- [.codex/hooks/run_changed_file_checks.sh](.codex/hooks/run_changed_file_checks.sh)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [Makefile](Makefile)
- [evals/harbor/README.md](evals/harbor/README.md)
- [evals/harbor/tasks/regression/prompt-hill-climb/README.md](evals/harbor/tasks/regression/prompt-hill-climb/README.md)
- [evals/harbor/tasks/regression/prompt-hill-climb/steps/step_01_create_evaluator/tests/check.py](evals/harbor/tasks/regression/prompt-hill-climb/steps/step_01_create_evaluator/tests/check.py)
- [evals/harbor/tasks/regression/prompt-hill-climb/steps/step_02_hill_climb/tests/check.py](evals/harbor/tasks/regression/prompt-hill-climb/steps/step_02_hill_climb/tests/check.py)
- [evals/harbor/tasks/regression/prompt-hill-climb/steps/step_03_compare/tests/check.py](evals/harbor/tasks/regression/prompt-hill-climb/steps/step_03_compare/tests/check.py)
- [evals/harbor/tasks/regression/prompt-hill-climb/tests/hill_climb_checks.py](evals/harbor/tasks/regression/prompt-hill-climb/tests/hill_climb_checks.py)
- [evals/harbor/tasks/regression/prompt-hill-climb/tests/test.sh](evals/harbor/tasks/regression/prompt-hill-climb/tests/test.sh)
- [evals/harbor/tasks/trail-benchmark-dev/count-traces/tests/expected.json](evals/harbor/tasks/trail-benchmark-dev/count-traces/tests/expected.json)
- [evals/harbor/tasks/trail-benchmark-dev/error-rate-by-length/tests/expected.json](evals/harbor/tasks/trail-benchmark-dev/error-rate-by-length/tests/expected.json)
- [evals/harbor/tasks/trail-benchmark-dev/most-failing-tool/tests/expected.json](evals/harbor/tasks/trail-benchmark-dev/most-failing-tool/tests/expected.json)
- [evals/harbor/tasks/trail-benchmark-dev/noop-surface-cost/tests/expected.json](evals/harbor/tasks/trail-benchmark-dev/noop-surface-cost/tests/expected.json)
- [evals/harbor/tasks/trail-benchmark-dev/pagedown-root-cause/tests/expected.json](evals/harbor/tasks/trail-benchmark-dev/pagedown-root-cause/tests/expected.json)
- [evals/harbor/tasks/trail-benchmark-dev/spend-concentration/tests/expected.json](evals/harbor/tasks/trail-benchmark-dev/spend-concentration/tests/expected.json)
- [evals/harbor/tasks/trail-benchmark-dev/top-error-category/tests/expected.json](evals/harbor/tasks/trail-benchmark-dev/top-error-category/tests/expected.json)
- [evals/harbor/tasks/trail-benchmark-dev/total-cost/tests/expected.json](evals/harbor/tasks/trail-benchmark-dev/total-cost/tests/expected.json)
- [evals/harbor/verifiers/harbor_verifiers/llm_judge.py](evals/harbor/verifiers/harbor_verifiers/llm_judge.py)
- [evals/harbor/verifiers/harbor_verifiers/verify.py](evals/harbor/verifiers/harbor_verifiers/verify.py)
- [js/DEVELOPMENT.md](js/DEVELOPMENT.md)
- [scripts/ci/ensure_graphql_mutations_have_permission_classes.py](scripts/ci/ensure_graphql_mutations_have_permission_classes.py)
- [scripts/ci/test_skill_lint.py](scripts/ci/test_skill_lint.py)
- [scripts/docker/devops/oidc-server/Dockerfile](scripts/docker/devops/oidc-server/Dockerfile)
- [scripts/docker/devops/oidc-server/frontend/package.json](scripts/docker/devops/oidc-server/frontend/package.json)
- [scripts/docker/devops/oidc-server/frontend/pnpm-workspace.yaml](scripts/docker/devops/oidc-server/frontend/pnpm-workspace.yaml)
- [scripts/docker/devops/oidc-server/frontend/src/UserSelector.tsx](scripts/docker/devops/oidc-server/frontend/src/UserSelector.tsx)
- [scripts/docker/devops/oidc-server/package.json](scripts/docker/devops/oidc-server/package.json)
- [scripts/docker/devops/oidc-server/src/database/client.ts](scripts/docker/devops/oidc-server/src/database/client.ts)
- [scripts/docker/devops/oidc-server/src/server.ts](scripts/docker/devops/oidc-server/src/server.ts)
- [scripts/docker/devops/overrides/pkce-confidential.yml](scripts/docker/devops/overrides/pkce-confidential.yml)
- [scripts/docker/devops/overrides/pkce-public.yml](scripts/docker/devops/overrides/pkce-public.yml)
- [scripts/docker/devops/smtp-server/Dockerfile](scripts/docker/devops/smtp-server/Dockerfile)
- [scripts/docker/devops/smtp-server/package.json](scripts/docker/devops/smtp-server/package.json)
- [scripts/docker/devops/smtp-server/pnpm-workspace.yaml](scripts/docker/devops/smtp-server/pnpm-workspace.yaml)
- [scripts/docker/devops/smtp-server/ui/package.json](scripts/docker/devops/smtp-server/ui/package.json)
- [scripts/docker/devops/vite-dev/Dockerfile](scripts/docker/devops/vite-dev/Dockerfile)
- [scripts/gh-comment-watch/package.json](scripts/gh-comment-watch/package.json)
- [scripts/gh-comment-watch/pnpm-workspace.yaml](scripts/gh-comment-watch/pnpm-workspace.yaml)
- [scripts/gh-comment-watch/web/package.json](scripts/gh-comment-watch/web/package.json)
- [scripts/mock-llm-server/dashboard/package.json](scripts/mock-llm-server/dashboard/package.json)
- [scripts/mock-llm-server/package.json](scripts/mock-llm-server/package.json)
- [scripts/mock-llm-server/pnpm-workspace.yaml](scripts/mock-llm-server/pnpm-workspace.yaml)
- [scripts/sync_skills.py](scripts/sync_skills.py)
- [scripts/ts-span-generator/README.md](scripts/ts-span-generator/README.md)
- [scripts/ts-span-generator/generate-spans.ts](scripts/ts-span-generator/generate-spans.ts)
- [scripts/ts-span-generator/package-lock.json](scripts/ts-span-generator/package-lock.json)
- [scripts/ts-span-generator/package.json](scripts/ts-span-generator/package.json)
- [scripts/ts-span-generator/tsconfig.json](scripts/ts-span-generator/tsconfig.json)
- [tests/unit/harbor/cassettes/test_verify/test_reference_check_grades_semantic_answers.yaml](tests/unit/harbor/cassettes/test_verify/test_reference_check_grades_semantic_answers.yaml)
- [tests/unit/harbor/test_verify.py](tests/unit/harbor/test_verify.py)

</details>



This page documents the development environment setup, tooling, and workflows for contributing to Phoenix. It covers package managers, code formatting and linting tools, testing frameworks, pre-commit hooks, and the local devops docker-compose stack (OIDC server, SMTP server, and mock LLM server) for both the Python backend and the TypeScript frontend codebases.

For details about CI/CD pipelines, testing strategy, and deployment, please see the related pages [6.3 CI/CD Pipeline](), [6.2 Testing Strategy](), and [6.5 Kubernetes Deployment]().

---

## Development Environment Overview

Phoenix is a monorepo consisting of Python and TypeScript packages, requiring separate but coordinated toolchains and workflows. A `Makefile` serves as a unified interface for common tasks across languages, simplifying developer experience [Makefile:1-112]().

### Workflow Tooling Diagram: Mapping Natural Language to Code Entities

```mermaid
graph TB
    subgraph "PythonToolchain[Python Toolchain (Code Entity Space)]"
        uv["uv (tool.uv)"]
        tox["tox (tox.ini)"]
        ruff["ruff (tool.ruff)"]
        pyright["pyright (pyrightconfig.json)"]
        pytest["pytest (tool.pytest)"]
        alembic["alembic (src/phoenix/db/migrations)"]
    end
    
    subgraph "TypeScriptToolchain[TypeScript Toolchain (Code Entity Space)]"
        pnpm["pnpm (pnpm-workspace.yaml)"]
        vite["vite (app/vite.config.ts)"]
        oxfmt["oxfmt (.oxfmtrc.jsonc)"]
        oxlint["oxlint (oxlint-app)"]
        tsc["tsc (tsconfig.json)"]
        relay["relay-compiler (relay.config.js)"]
    end
    
    subgraph "SharedEntryPoint[Shared Entry Point]"
        make["Makefile (Meta Targets)"]
    end
    
    make -- "install-python" --> uv
    make -- "test-python" --> tox
    make -- "install-node" --> pnpm
    make -- "build-frontend" --> vite
```

Sources: [DEVELOPMENT.md:25-125](), [Makefile:27-40](), [.pre-commit-config.yaml:1-62]()

---

## Python Development Tools

### Package Management: uv

Phoenix uses `uv` as the primary package and workspace manager for Python dependencies. The project pins a specific `uv` version via `tool.uv.required-version` in the root `pyproject.toml` to ensure consistent environments. 

Running `uv sync --python 3.11` installs the main `arize-phoenix` package and the sub-packages (`phoenix.evals`, `phoenix.otel`, `phoenix.client`) in editable mode within an isolated virtual environment [DEVELOPMENT.md:27-105]().

Common `uv` commands used include:
- `uv sync --python 3.11 --all-packages`: Installs all Python packages and workspaces in editable mode.
- `scripts/uv.sh add <package>`: Safely adds a dependency using the pinned wrapper script [DEVELOPMENT.md:90-96]().
- `uv lock --check`: Validates that `uv.lock` matches dependency specifications [.pre-commit-config.yaml:56-62]().

### Testing & Environment Orchestration: tox

Phoenix uses `tox` to automate and isolate multiple test environments, ensuring consistency when running tests, linters, formatters, and type checks against supported Python versions and database backends [DEVELOPMENT.md:138-163](). `tox.ini` defines environments such as `unit_tests` and `ruff`.

### Code Formatting and Linting (Python)

- `ruff` is used as the primary Python linter and formatter, configured under `tool.ruff` in `pyproject.toml`.
- Formatting is executed via the `make format-python` target [Makefile:93]().
- Linting runs via `make lint-python` [Makefile:98]().

Sources: [DEVELOPMENT.md:27-105, 138-163](), [Makefile:93-98](), [.pre-commit-config.yaml:4-15]()

---

## TypeScript Development Tools

### Package Management: pnpm

The frontend React SPA under `js/app/` and shared TypeScript libraries under `js/` are managed using `pnpm` (version 12.0.0 pinned) for efficient monorepo package resolution [DEVELOPMENT.md:39-48]().

### Build and Quality Toolchain

```mermaid
graph LR
    subgraph "BuildProcess[Build Process (Code Entity Space)]"
        relay["relay-compiler (relay.config.js)"] --> tsc["TypeScript (tsconfig.json)"]
        tsc --> vite["Vite (app/vite.config.ts)"]
    end
    
    subgraph "QualityChecks[Quality Checks (Code Entity Space)]"
        oxfmt["oxfmt (.oxfmtrc.jsonc)"] --> oxlint["oxlint (package.json)"]
        vitest["vitest (unit tests)"]
    end
```

- **Vite** serves as the build system and development server for the React frontend.
- **Relay Compiler** generates strongly-typed TypeScript interfaces for the GraphQL schema.
- **oxfmt** is a Rust-based formatter for JavaScript, TypeScript, and related files.
- **oxlint** is a Rust-based linter for JS/TS code style and correctness.

Sources: [DEVELOPMENT.md:39-48](), [.pre-commit-config.yaml:27-50](), [Makefile:32-45]()

---

## Pre-commit Hooks

Phoenix enforces automated pre-commit hooks to uphold code quality consistently across languages. Hooks are configured in `.pre-commit-config.yaml` [.pre-commit-config.yaml:1-62]().

| Hook ID | Purpose | Implementation Detail |
|---|---|---|
| `format-python` | Format Python files | Runs `make format-python` [.pre-commit-config.yaml:4-8]() |
| `lint-python` | Lint Python code | Runs `make lint-python` [.pre-commit-config.yaml:10-14]() |
| `clean-notebooks` | Strip output/metadata from notebooks | Runs `uv run jupyter nbconvert` [.pre-commit-config.yaml:16-25]() |
| `oxfmt-app` | Format frontend React app code | Runs `pnpm --dir app run fmt` [.pre-commit-config.yaml:27-32]() |
| `oxfmt-js` | Format shared JS/TS workspace code | Runs `pnpm --dir js run fmt` [.pre-commit-config.yaml:33-38]() |
| `oxlint-app` | Lint frontend React app code | Runs `pnpm --dir app run lint` [.pre-commit-config.yaml:39-44]() |
| `oxlint-js` | Lint shared JS/TS workspace code | Runs `pnpm --dir js run lint` [.pre-commit-config.yaml:45-50]() |
| `forbid-commit-to-local-main-branch` | Prevent direct commits to local `main` | Bash check [.pre-commit-config.yaml:51-55]() |
| `uv-lock-check` | Validate Python lockfile consistency | Runs `uv lock --check` [.pre-commit-config.yaml:56-62]() |

Sources: [.pre-commit-config.yaml:1-62]()

---

## Local DevOps Docker-Compose Stack

Phoenix includes a local DevOps docker-compose stack (`scripts/docker/devops/docker-compose.yml`) to facilitate testing authentication, email notifications, and generative model interactions.

### DevOps Services Architecture

```mermaid
graph TB
    subgraph "LocalDevOpsStack[Local DevOps Stack (Code Entity Space)]"
        oidc["OIDC Dev Server (scripts/docker/devops/oidc-server/src/server.ts)"]
        smtp["SMTP Dev Server (scripts/docker/devops/smtp-server/)"]
        mockllm["Mock LLM Server (scripts/mock-llm-server/)"]
    end
    
    phoenixServer["Phoenix FastAPI Server (src/phoenix/server/)"] --> oidc
    phoenixServer --> smtp
    phoenixServer --> mockllm
```

1. **OIDC Dev Server (`scripts/docker/devops/oidc-server/`)**: Provides a lightweight Fastify-based OIDC server (`scripts/docker/devops/oidc-server/src/server.ts`) with a React user selection interface for testing authentication flows and token exchange `[scripts/docker/devops/oidc-server/package.json:1-42]()`.
2. **SMTP Dev Server (`scripts/docker/devops/smtp-server/`)**: Implements a local SMTP server and React UI that captures outgoing server emails (such as welcome messages and disk warnings generated by `SimpleEmailSender` in `src/phoenix/server/email/sender.py`) `[scripts/docker/devops/smtp-server/package.json:1-46](), [src/phoenix/server/email/sender.py:22-136]()`.
3. **Mock LLM Server (`scripts/mock-llm-server/`)**: Mocks OpenAI-compatible generative model endpoints to test Phoenix's playground, tracing, and evaluation subsystems locally.

Sources: [scripts/docker/devops/oidc-server/package.json:1-42](), [scripts/docker/devops/smtp-server/package.json:1-46](), [src/phoenix/server/email/sender.py:22-136]()

---

## Agent & AI Coding Assistant Configuration

Phoenix integrates support for AI-assisted development via specialized configuration files:
- **`.agents/`**: Contains skill definitions and agent behaviors, such as `.agents/skills/phoenix-github/SKILL.md` `[.agents/skills/phoenix-github/SKILL.md:1-103]()`.
- **`.claude/settings.json`**: Configures environment variables and hook commands used by Claude AI during editing `[.claude/settings.json:1-38]()`.
- **`.cursor/`** and **`.codex/`**: Hold rules and validation scripts for code analysis assistants.

Sources: [.agents/skills/phoenix-github/SKILL.md:1-103](), [.claude/settings.json:1-38]()

---

## Makefile and Unified Commands

The `Makefile` aggregates tasks across Python and TypeScript stacks [Makefile:1-112](). Key targets include `setup`, `dev`, `test`, `lint`, and `format`.

Sources: [Makefile:1-112]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/test-integration/INTEGRATION_CHECKS.md](.agents/skills/test-integration/INTEGRATION_CHECKS.md)
- [.agents/skills/test-integration/SKILL.md](.agents/skills/test-integration/SKILL.md)
- [.agents/skills/test-integration/scripts/skip_config.json](.agents/skills/test-integration/scripts/skip_config.json)
- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/check-card-links.yml](.github/workflows/check-card-links.yml)
- [.github/workflows/cost-sync.yml](.github/workflows/cost-sync.yml)
- [.github/workflows/gh_pages.yml](.github/workflows/gh_pages.yml)
- [.github/workflows/harbor-evals.yml](.github/workflows/harbor-evals.yml)
- [.github/workflows/helm-ci.yml](.github/workflows/helm-ci.yml)
- [.github/workflows/integration-docs.yml](.github/workflows/integration-docs.yml)
- [.github/workflows/playwright.yaml](.github/workflows/playwright.yaml)
- [.github/workflows/plugin-evals.yml](.github/workflows/plugin-evals.yml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [.github/workflows/pxi-evals.yml](.github/workflows/pxi-evals.yml)
- [.github/workflows/pxi-online-evals.yml](.github/workflows/pxi-online-evals.yml)
- [.github/workflows/pypi-smoke-test.yml](.github/workflows/pypi-smoke-test.yml)
- [.github/workflows/python-CI.yml](.github/workflows/python-CI.yml)
- [.github/workflows/python-all-platforms.yml](.github/workflows/python-all-platforms.yml)
- [.github/workflows/storybook-CI.yml](.github/workflows/storybook-CI.yml)
- [.github/workflows/sync-lockfile-release-pr.yml](.github/workflows/sync-lockfile-release-pr.yml)
- [.github/workflows/typescript-CI.yml](.github/workflows/typescript-CI.yml)
- [.github/workflows/typescript-packages-publish-experimental.yml](.github/workflows/typescript-packages-publish-experimental.yml)
- [.github/workflows/typescript-packages-publish.yml](.github/workflows/typescript-packages-publish.yml)
- [.nvmrc](.nvmrc)
- [Dockerfile](Dockerfile)
- [docs/phoenix/integrations/evaluation-integrations/uqlm.mdx](docs/phoenix/integrations/evaluation-integrations/uqlm.mdx)
- [docs/phoenix/integrations/java/langchain4j/langchain4j-tracing.mdx](docs/phoenix/integrations/java/langchain4j/langchain4j-tracing.mdx)
- [docs/phoenix/integrations/java/springai/springai-tracing.mdx](docs/phoenix/integrations/java/springai/springai-tracing.mdx)
- [docs/phoenix/integrations/llm-providers/groq/groq-tracing.mdx](docs/phoenix/integrations/llm-providers/groq/groq-tracing.mdx)
- [docs/phoenix/integrations/llm-providers/mistralai/mistralai-tracing.mdx](docs/phoenix/integrations/llm-providers/mistralai/mistralai-tracing.mdx)
- [docs/phoenix/integrations/python/claude-agent-sdk.mdx](docs/phoenix/integrations/python/claude-agent-sdk.mdx)
- [docs/phoenix/integrations/typescript/claude-agent-sdk.mdx](docs/phoenix/integrations/typescript/claude-agent-sdk.mdx)
- [scripts/docker/devops/Dockerfile](scripts/docker/devops/Dockerfile)
- [scripts/testing/integration_docs/README.md](scripts/testing/integration_docs/README.md)
- [scripts/testing/integration_docs/aggregate.py](scripts/testing/integration_docs/aggregate.py)
- [scripts/testing/integration_docs/classify_changes.py](scripts/testing/integration_docs/classify_changes.py)
- [scripts/testing/integration_docs/integrations.json](scripts/testing/integration_docs/integrations.json)
- [scripts/testing/integration_docs/prepare_services.py](scripts/testing/integration_docs/prepare_services.py)
- [scripts/testing/integration_docs/run.py](scripts/testing/integration_docs/run.py)
- [src/phoenix/db/bulk_inserter.py](src/phoenix/db/bulk_inserter.py)
- [src/phoenix/db/insertion/span.py](src/phoenix/db/insertion/span.py)
- [src/phoenix/db/migrations/data_migration_scripts/populate_project_sessions.py](src/phoenix/db/migrations/data_migration_scripts/populate_project_sessions.py)
- [src/phoenix/db/migrations/versions/4ded9e43755f_create_project_sessions_table.py](src/phoenix/db/migrations/versions/4ded9e43755f_create_project_sessions_table.py)
- [src/phoenix/server/grpc_server.py](src/phoenix/server/grpc_server.py)
- [src/phoenix/server/prometheus.py](src/phoenix/server/prometheus.py)
- [tests/integration/db_migrations/__init__.py](tests/integration/db_migrations/__init__.py)
- [tests/integration/db_migrations/test_data_migration_4ded9e43755f_create_project_sessions_table.py](tests/integration/db_migrations/test_data_migration_4ded9e43755f_create_project_sessions_table.py)
- [tests/integration/db_migrations/test_db_schema_6a88424799fe_update_users_with_auth_method.py](tests/integration/db_migrations/test_db_schema_6a88424799fe_update_users_with_auth_method.py)
- [tests/integration/db_migrations/test_db_schema_a20694b15f82_cost.py](tests/integration/db_migrations/test_db_schema_a20694b15f82_cost.py)
- [tests/integration/db_migrations/test_db_schema_for_annotations.py](tests/integration/db_migrations/test_db_schema_for_annotations.py)
- [tests/integration/db_migrations/test_up_and_down_migrations.py](tests/integration/db_migrations/test_up_and_down_migrations.py)
- [tests/integration/project_sessions/conftest.py](tests/integration/project_sessions/conftest.py)
- [tests/integration/project_sessions/test_project_sessions.py](tests/integration/project_sessions/test_project_sessions.py)
- [tests/unit/db/insertion/test_span.py](tests/unit/db/insertion/test_span.py)
- [tests/unit/db/test_bulk_inserter.py](tests/unit/db/test_bulk_inserter.py)
- [tests/unit/server/test_prometheus.py](tests/unit/server/test_prometheus.py)

</details>



## Purpose and Scope

This document describes Phoenix's comprehensive testing approach, covering unit tests, integration tests, end-to-end (E2E) tests, database migration tests, database fixtures, integration-docs testing, and test organization. Phoenix employs a robust multi-layered testing strategy to guarantee quality, reliability, and compatibility across all components.

The scope includes testing methodologies for server code, client libraries, database migrations, SDK compatibility, integration-docs verification, and frontend web UI with detailed attention to both SQLite and PostgreSQL backends.

For related information on automation, see [CI/CD Pipeline (6.3)]() and for release processes, see [Release Management (6.4)]().

Sources: [.github/workflows/python-CI.yml:1-163](), [.github/workflows/playwright.yaml:1-158]()

## Test Types and Scope

Phoenix testing is stratified by scope and coverage with specialized tools for each layer:

| Test Type | Scope | Tools | Execution Details |
|---|---|---|---|
| **Unit Tests** | Isolated component logic in server and packages | `pytest`, `pytest-xdist` | Parallel runs on SQLite and PostgreSQL databases across matrix environments [.github/workflows/python-all-platforms.yml:56-132](). |
| **Integration Tests**| Client-server interaction, GraphQL subscriptions, DB migrations | `pytest`, `httpx`, `tox` | Full stack with database (`sqlite`/`postgresql`) services [.github/workflows/python-all-platforms.yml:133-169](). |
| **E2E Tests** | Complete user workflows including UI interactions | Playwright | Browser automation with Chromium and Firefox [.github/workflows/playwright.yaml:1-158](). |
| **Type Checking** | Static typing verification | `mypy`, `pyright`, TypeScript compiler | Pre-commit hooks and CI runs [.github/workflows/typescript-CI.yml:74-76](). |
| **Package Tests** | Component package verification (client, evals, otel) | `tox`, `pytest` | Isolated testing environments per package. |
| **Canary Tests** | Third-party LLM SDK compatibility (OpenAI, Anthropic, Google) | `tox`, `pytest` | Dedicated environment for SDK integration checks. |
| **Migration Tests** | Database schema and data migration evolution | Alembic | Forward and backward migration verification [tests/integration/db_migrations/test_up_and_down_migrations.py:1-80](). |

Sources: [.github/workflows/python-CI.yml:1-163](), [.github/workflows/playwright.yaml:1-158](), [.github/workflows/python-all-platforms.yml:56-169]()

## Test Organization and Structure

### Directory Layout

Phoenix organizes tests into the following directory structure to separate concerns and test scope:

```
tests/
├── unit/                  # Server-side unit tests focusing on isolated components
├── integration/           # Full stack, migration, and interaction tests
│   ├── db_migrations/     # Alembic migration validation tests
│   ├── project_sessions/  # Session grouping and project session logic
│   └── server/            # Server app lifecycle and feature tests
packages/
├── phoenix-client/tests/  # SDK client library unit and integration tests
├── phoenix-evals/tests/   # Evaluation framework tests
└── phoenix-otel/tests/    # OpenTelemetry integration tests
js/app/tests/              # Frontend Playwright end-to-end tests
```

Sources: [.github/workflows/python-CI.yml:25-107]()

### E2E Test Configuration with Playwright

End-to-end tests target user workflows including Playground, Datasets, Prompts, and Evaluators. Configured in `js/app/playwright.config.ts`, these tests launch a local server via `pnpm run dev:server:test`.

**Key points:**
- Authentication is managed in `js/app/tests/auth.setup.ts`.
- Authenticated state snapshots are stored under `js/app/playwright/.auth/admin.json` for session reuse.
- Sandboxed evaluation environments require Deno (TypeScript) and CPython WASM for code execution in evaluators. The `Dockerfile` and `.github/workflows/playwright.yaml` ensure these runtimes are available [Dockerfile:68-142](), [.github/workflows/playwright.yaml:146-158]().
- Playwright tests run on Chromium and Firefox, skipping WebKit for stability in CI environments [.github/workflows/playwright.yaml:116-117]().

Sources: [.github/workflows/playwright.yaml:1-158](), [Dockerfile:68-142]()

## Database Fixture & Ingestion Strategy

Phoenix tests support dual backends: SQLite and PostgreSQL. The CI matrix ensures thorough compatibility and coverage on both. Database fixtures and test data reuse centralized schemas and models with real data flows.

### Span Insertion as Core Database Interaction

A critical component tested is the `insert_span` async function in [src/phoenix/db/insertion/span.py:181-192]() and the batch processing loop in [src/phoenix/db/bulk_inserter.py:115-165](). These components perform:
- Trace and Project lookups or creation.
- Session grouping using attributes.
- Upsert logic and transaction management.

Sources: [src/phoenix/db/insertion/span.py:181-192](), [src/phoenix/db/bulk_inserter.py:115-165]()

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_SpanIngestion["Span Ingestion & Bulk Insertion"]
        NL_SpanData["OpenTelemetry Span Payload"]
    end

    subgraph "Code_Entity_Space"
        CE_BulkInserter["src/phoenix/db/bulk_inserter.py:BulkInserter"]
        CE_InsertSpan["src/phoenix/db/insertion/span.py:insert_span()"]
        CE_DBModel["phoenix.db.models"]
    end

    NL_SpanIngestion --> NL_SpanData
    NL_SpanData --> CE_BulkInserter
    CE_BulkInserter -- "Batch processing" --> CE_InsertSpan
    CE_InsertSpan -- "ORM persistence" --> CE_DBModel
```
Sources: [src/phoenix/db/insertion/span.py:181-192](), [src/phoenix/db/bulk_inserter.py:115-165]()

## Migration Testing

Phoenix ensures database migrations are reliable and reversible through migration tests located under `tests/integration/db_migrations/`.

**Key points:**
- Upgrade and downgrade operations through Alembic migrations are tested for schema integrity [tests/integration/db_migrations/test_up_and_down_migrations.py:1-80]().
- Data migration scripts such as `populate_project_sessions.py` ensure that changes like grouping traces into sessions preserve data correctness [src/phoenix/db/migrations/data_migration_scripts/populate_project_sessions.py:1-150]().
- Migration tests run on both SQLite and PostgreSQL backend matrices to verify multi-DB compatibility [.github/workflows/python-all-platforms.yml:65-66]().

```mermaid
sequenceDiagram
  participant Alembic as "alembic.command"
  participant DB as "sqlalchemy.ext.asyncio.AsyncEngine"
  participant Test as "tests.integration.db_migrations.test_up_and_down_migrations"

  Test->>Alembic: "command.upgrade(config, 'head')"
  Alembic->>DB: "Apply all migrations"
  Test->>DB: "_verify_clean_state()"
  Test->>Alembic: "command.downgrade(config, 'base')"
  Alembic->>DB: "Rollback all migrations"

  loop "For each revision pair (a, b)"
    Test->>Alembic: "command.upgrade(config, b.revision)"
    Alembic->>DB: "Apply migration step"
    Test->>Alembic: "command.downgrade(config, a.revision)"
    Alembic->>DB: "Rollback migration step"
  end
```

Sources: [tests/integration/db_migrations/test_up_and_down_migrations.py:1-80](), [.github/workflows/python-all-platforms.yml:56-132]()

## Integration-Docs Testing

Phoenix validates code snippets and integration guides embedded in documentation via scripts located under `scripts/testing/integration_docs/`. This ensures external tutorials and integration guides stay synchronized with the codebase interfaces.

Sources: [scripts/testing/integration_docs/run.py]()

## Mock LLM Server

For integration and unit tests involving language model clients, Phoenix uses mock implementations that simulate real LLM APIs without network calls. This is essential to:
- Provide deterministic and fast test runs.
- Avoid dependency on external network availability.
- Emulate streaming APIs compatible with client interfaces.

Sources: [tests/integration/_mock_llm_server.py]()

## Canary Tests for SDK Integration

Canary tests are dedicated suites that ensure Phoenix's compatibility with third-party LLM SDKs and API clients:
- OpenAI SDK
- Anthropic SDK
- Google Generative AI SDK

These tests run minimal client lifecycle operations and verify instrumentation hooks, validating proper error handling, concurrency, and tracing behavior.

Sources: [.github/workflows/python-CI.yml:1-163]()

## Code Entity Association Diagram

This diagram maps Phoenix's natural language features to their key code implementations and associated tests, bridging human-meaningful features to actual code entities and test scripts.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_MigrationSafety["Database Migration Safety"]
        NL_SDKCompatibility["Third-Party SDK Compatibility"]
        NL_SpanIngestion["Span Insertion & Persistence"]
    end

    subgraph "Code_Entity_Space"
        CE_AlembicMigrations["tests/integration/db_migrations/test_up_and_down_migrations.py"]
        CE_CanarySuite["packages/phoenix-client/tests/canary/"]
        CE_InsertSpan["src/phoenix/db/insertion/span.py:insert_span()"]
    end

    subgraph "Test_Suites"
        TS_MigrationTests["tests/integration/db_migrations/"]
        TS_CanaryTests["packages/phoenix-client/tests/"]
        TS_IntegrationServer["tests/integration/server/"]
    end

    NL_MigrationSafety --> CE_AlembicMigrations
    CE_AlembicMigrations --> TS_MigrationTests

    NL_SDKCompatibility --> CE_CanarySuite
    CE_CanarySuite --> TS_CanaryTests

    NL_SpanIngestion --> CE_InsertSpan
    CE_InsertSpan --> TS_IntegrationServer
```

Sources: [tests/integration/db_migrations/test_up_and_down_migrations.py:1-80](), [src/phoenix/db/insertion/span.py:181-192]()

# Summary

Phoenix's testing strategy integrates multiple layers of testing rigor:
- Isolated unit tests with dual-database backend coverage (`sqlite`/`postgresql`).
- Integration tests exercising full paths including ingestion and session logic.
- Migration testing to safely evolve schema and data.
- Canary and package tests for third-party SDK reliability.
- End-to-end Playwright tests for real-user workflows in the web UI.

# References

- [.github/workflows/python-CI.yml:1-163]()
- [.github/workflows/playwright.yaml:1-158]()
- [.github/workflows/python-all-platforms.yml:56-169]()
- [src/phoenix/db/insertion/span.py:181-192]()
- [src/phoenix/db/bulk_inserter.py:115-165]()
- [tests/integration/db_migrations/test_up_and_down_migrations.py:1-80]()
- [src/phoenix/db/migrations/data_migration_scripts/populate_project_sessions.py:1-150]()
- [tests/integration/_mock_llm_server.py]()
- [Dockerfile:68-142]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/phoenix-docs-gap-audit/SKILL.md](.agents/skills/phoenix-docs-gap-audit/SKILL.md)
- [.eslintignore](.eslintignore)
- [.github/.scripts/collect-customer-issues.js](.github/.scripts/collect-customer-issues.js)
- [.github/actions/docker-build-image/action.yml](.github/actions/docker-build-image/action.yml)
- [.github/actions/docker-merge-manifest/action.yml](.github/actions/docker-merge-manifest/action.yml)
- [.github/workflows/auto-label-external-issues.yaml](.github/workflows/auto-label-external-issues.yaml)
- [.github/workflows/check-card-links.yml](.github/workflows/check-card-links.yml)
- [.github/workflows/check-dependabot-uv-version.yml](.github/workflows/check-dependabot-uv-version.yml)
- [.github/workflows/claude-daily-deps-upgrade.yml](.github/workflows/claude-daily-deps-upgrade.yml)
- [.github/workflows/claude-docs-gap-audit.yml](.github/workflows/claude-docs-gap-audit.yml)
- [.github/workflows/claude-implement-issue.yml](.github/workflows/claude-implement-issue.yml)
- [.github/workflows/claude-issue-triage.yml](.github/workflows/claude-issue-triage.yml)
- [.github/workflows/claude-llms-txt.yml](.github/workflows/claude-llms-txt.yml)
- [.github/workflows/claude-readme-translations.yml](.github/workflows/claude-readme-translations.yml)
- [.github/workflows/claude-release-notes.yml](.github/workflows/claude-release-notes.yml)
- [.github/workflows/claude-skills-audit.yml](.github/workflows/claude-skills-audit.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/collect-customer-issues.yaml](.github/workflows/collect-customer-issues.yaml)
- [.github/workflows/cost-sync.yml](.github/workflows/cost-sync.yml)
- [.github/workflows/daily-skills-update.yml](.github/workflows/daily-skills-update.yml)
- [.github/workflows/docker-build-experimental.yml](.github/workflows/docker-build-experimental.yml)
- [.github/workflows/docker-build-nightly.yml](.github/workflows/docker-build-nightly.yml)
- [.github/workflows/docker-build-release.yml](.github/workflows/docker-build-release.yml)
- [.github/workflows/generate-sitemap.yml](.github/workflows/generate-sitemap.yml)
- [.github/workflows/gh_pages.yml](.github/workflows/gh_pages.yml)
- [.github/workflows/harbor-evals.yml](.github/workflows/harbor-evals.yml)
- [.github/workflows/helm-ci.yml](.github/workflows/helm-ci.yml)
- [.github/workflows/phoenix-sqlean-build.yml](.github/workflows/phoenix-sqlean-build.yml)
- [.github/workflows/phoenix-sqlean-ci.yml](.github/workflows/phoenix-sqlean-ci.yml)
- [.github/workflows/phoenix-sqlean-upstream.yml](.github/workflows/phoenix-sqlean-upstream.yml)
- [.github/workflows/playwright.yaml](.github/workflows/playwright.yaml)
- [.github/workflows/plugin-evals.yml](.github/workflows/plugin-evals.yml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [.github/workflows/pxi-evals.yml](.github/workflows/pxi-evals.yml)
- [.github/workflows/pxi-online-evals.yml](.github/workflows/pxi-online-evals.yml)
- [.github/workflows/pypi-smoke-test.yml](.github/workflows/pypi-smoke-test.yml)
- [.github/workflows/python-CI.yml](.github/workflows/python-CI.yml)
- [.github/workflows/python-all-platforms.yml](.github/workflows/python-all-platforms.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/storybook-CI.yml](.github/workflows/storybook-CI.yml)
- [.github/workflows/sync-lockfile-release-pr.yml](.github/workflows/sync-lockfile-release-pr.yml)
- [.github/workflows/typescript-CI.yml](.github/workflows/typescript-CI.yml)
- [.github/workflows/typescript-packages-publish-experimental.yml](.github/workflows/typescript-packages-publish-experimental.yml)
- [.github/workflows/typescript-packages-publish.yml](.github/workflows/typescript-packages-publish.yml)
- [.github/workflows/update-phoenix-package-versions.yml](.github/workflows/update-phoenix-package-versions.yml)
- [.nvmrc](.nvmrc)
- [Dockerfile](Dockerfile)
- [packages/phoenix-sqlean/cibuildwheel.toml](packages/phoenix-sqlean/cibuildwheel.toml)
- [packages/phoenix-sqlean/scripts/check-wheelhouse.py](packages/phoenix-sqlean/scripts/check-wheelhouse.py)
- [packages/phoenix-sqlean/src/blob.c](packages/phoenix-sqlean/src/blob.c)
- [packages/phoenix-sqlean/src/connection.c](packages/phoenix-sqlean/src/connection.c)
- [packages/phoenix-sqlean/src/cursor.c](packages/phoenix-sqlean/src/cursor.c)
- [packages/phoenix-sqlean/src/microprotocols.c](packages/phoenix-sqlean/src/microprotocols.c)
- [packages/phoenix-sqlean/src/module.c](packages/phoenix-sqlean/src/module.c)
- [packages/phoenix-sqlean/src/module.h](packages/phoenix-sqlean/src/module.h)
- [packages/phoenix-sqlean/src/util.c](packages/phoenix-sqlean/src/util.c)
- [packages/phoenix-sqlean/tests/driver_regressions.py](packages/phoenix-sqlean/tests/driver_regressions.py)
- [scripts/docker/devops/Dockerfile](scripts/docker/devops/Dockerfile)

</details>



This page documents Phoenix's continuous integration and continuous deployment infrastructure. It covers GitHub Actions workflows, conditional execution via path filtering, multi-architecture Docker image builds, package publishing for Python and TypeScript, model pricing synchronization, and Claude-driven automation workflows. For release versioning and publishing processes, refer to [Release Management](#6.4). For Docker image variants and deployment configuration, refer to [Kubernetes Deployment](#6.5).

---

## Overview

Phoenix uses GitHub Actions as the primary platform to implement CI/CD workflows. Key features include:

- **Change filtering**: selective job execution based on affected file paths using `dorny/paths-filter` to optimize CI resource usage `[.github/workflows/python-CI.yml:25-46]`, `[.github/workflows/playwright.yaml:23-28]`, `[.github/workflows/typescript-CI.yml:20-24]`.
- **Matrix testing** across Python versions (`3.11`, `3.15`), platforms (`ubuntu-latest`, `macos-latest`, `windows-latest`), and database backends (`sqlite`, `postgresql`) `[.github/workflows/python-all-platforms.yml:56-78]`.
- **Static analysis and linting**: `mypy`, `pyright`, `ruff`, ESLint, and Prettier `[.github/workflows/typescript-CI.yml:74-84]`.
- **End-to-end tests** with Playwright and sandbox runtime provisioning `[.github/workflows/playwright.yaml:105-158]`.
- **Multi-architecture Docker image builds** with distroless final stages, Deno, and CPython WASM binary bundling `[Dockerfile:22-150]`.
- **TypeScript package versioning and publishing** driven by `changesets` `[.github/workflows/typescript-packages-publish.yml:56-67]`.
- **Claude AI agentic workflows** for automated issue implementation, code reviews, and model cost audits `[.github/workflows/claude-implement-issue.yml:1-151]`, `[.github/workflows/cost-sync.yml:40-154]`.
- **Quality gates** to enforce strict passing of tests and checks before merge/deploy `[.github/workflows/typescript-CI.yml:104-122]`.

All workflows use concurrency groups with cancellation of in-progress runs on new pushes where appropriate, minimizing queue bloat and accelerating feedback `[.github/workflows/python-CI.yml:15-18]`.

Sources: `[.github/workflows/python-CI.yml:1-46]`, `[.github/workflows/playwright.yaml:23-28]`, `[.github/workflows/typescript-CI.yml:20-24]`, `[.github/workflows/python-all-platforms.yml:56-78]`, `[.github/workflows/typescript-CI.yml:74-84]`, `[.github/workflows/playwright.yaml:105-158]`, `[Dockerfile:22-150]`, `[.github/workflows/typescript-packages-publish.yml:56-67]`, `[.github/workflows/claude-implement-issue.yml:1-151]`, `[.github/workflows/cost-sync.yml:40-154]`, `[.github/workflows/typescript-CI.yml:104-122]`, `[.github/workflows/python-CI.yml:15-18]`

---

## Pipeline Architecture

The overall CI/CD system structure is visualized below, bridging natural language workflow concepts to concrete workflow files and execution commands in the codebase.

Title: "CI/CD Pipeline Architecture and Code Entity Mapping"
```mermaid
graph TB
    subgraph "Trigger Space"
        PushMain["Push to main / version-* \n .github/workflows/python-CI.yml"]
        PullRequest["Pull Request \n .github/workflows/playwright.yaml"]
        TagRelease["Release Tag \n .github/workflows/docker-build-release.yml"]
        ScheduleCron["Cron Schedule \n .github/workflows/cost-sync.yml"]
        IssueEvent["Issue Labeled \n .github/workflows/claude-implement-issue.yml"]
    end
    
    subgraph "Workflow Entity Space"
        PythonCIWf["python-CI.yml"]
        TSCIWf["typescript-CI.yml"]
        PlaywrightWf["playwright.yaml"]
        DockerBuildWf["docker-build-release.yml"]
        CostSyncWf["cost-sync.yml"]
        ClaudeImplWf["claude-implement-issue.yml"]
        PublishPyWf["publish.yaml"]
    end
    
    subgraph "Execution & Build Entity Space"
        PathsFilter["dorny/paths-filter action"]
        UVBuild["uv build / uv sync \n pyproject.toml / uv.lock"]
        PNPMBuild["pnpm run build / pnpm test \n js/package.json"]
        DockerDockerfile["Dockerfile / scripts/docker/devops/Dockerfile"]
        ClaudeCodeAction["anthropics/claude-code-action"]
        PyTestRunner["pytest unit/integration tests"]
    end

    PushMain --> PythonCIWf
    PullRequest --> PlaywrightWf
    TagRelease --> DockerBuildWf
    ScheduleCron --> CostSyncWf
    IssueEvent --> ClaudeImplWf

    PythonCIWf --> PathsFilter
    PythonCIWf --> PyTestRunner
    TSCIWf --> PNPMBuild
    PlaywrightWf --> UVbuild
    DockerBuildWf --> DockerDockerfile
    CostSyncWf --> ClaudeCodeAction
    ClaudeImplWf --> ClaudeCodeAction
    PublishPyWf --> UVBuild
```

Sources: `[.github/workflows/python-CI.yml:5-55]`, `[.github/workflows/playwright.yaml:5-36]`, `[.github/workflows/docker-build-release.yml:5-30]`, `[.github/workflows/cost-sync.yml:25-58]`, `[.github/workflows/claude-implement-issue.yml:3-44]`

---

## Python CI & Multi-Platform Test Pipelines

The `python-CI.yml` workflow is the primary Python backend testing pipeline. It runs on `push` events to `main` and `version-*` branches, pull requests, and manual triggers `[.github/workflows/python-CI.yml:5-14]`.

### Change Detection and Conditional Execution

A dedicated `changes` job uses `dorny/paths-filter` to detect modifications in targeted files and directories, enabling selective job execution `[.github/workflows/python-CI.yml:24-46]`. Key output filters include:
- `phoenix`: `evals/**`, `src/**`, `tests/**`, `tutorials/**`, `pyproject.toml` `[.github/workflows/python-CI.yml:62-67]`.
- `phoenix_client`: `packages/phoenix-client/**`, `uv.lock` `[.github/workflows/python-CI.yml:68-70]`.
- `migrations`: `src/phoenix/db/migrations/versions/**` `[.github/workflows/python-CI.yml:77-78]`.
- `ddl`: `src/phoenix/db/migrations/**`, `src/phoenix/db/ddl/*.sql` `[.github/workflows/python-CI.yml:79-82]`.

### Comprehensive Platform Testing

The `python-all-platforms.yml` workflow executes unit and integration test suites on weekdays or via manual dispatch across a matrix of operating systems (`ubuntu-latest`, `windows-latest`, `macos-latest`), Python versions (`3.11`, `3.15`), and database backends (`sqlite`, `postgresql`) `[.github/workflows/python-all-platforms.yml:5-78]`. It uses `astral-sh/setup-uv` to synchronize dependencies (`uv sync --frozen --all-packages`) and runs `pytest` with `pytest-xdist` workers `[.github/workflows/python-all-platforms.yml:101-132]`.

Sources: `[.github/workflows/python-CI.yml:5-78]`, `[.github/workflows/python-all-platforms.yml:5-132]`

---

## TypeScript CI Pipeline

The `typescript-CI.yml` workflow triggers on pushes and pull requests to main branches, running tests, type checks, linting, formatting, and codegen drift checks `[.github/workflows/typescript-CI.yml:5-103]`.

### Build and Codegen Verification

The `ci` job performs the following sequential checks:
1. Installs workspace dependencies via `pnpm install --frozen-lockfile` `[.github/workflows/typescript-CI.yml:62-64]`.
2. Builds all workspace packages in topological order and verifies no git diff in generated artifacts `[.github/workflows/typescript-CI.yml:69-73]`.
3. Runs type checks (`pnpm run typecheck`), linting (`pnpm run lint`), and formatting (`pnpm run fmt:check`) `[.github/workflows/typescript-CI.yml:74-84]`.
4. Validates OpenAPI codegen (`pnpm run generate:openapi`), Generative UI schema codegen, and UI message stream fixture generation against committed sources `[.github/workflows/typescript-CI.yml:87-99]`.

Sources: `[.github/workflows/typescript-CI.yml:5-103]`

---

## Playwright End-to-End Testing

Playwright end-to-end tests run using the `playwright.yaml` workflow triggered on pushes, pull requests, scheduled cron runs (`0 16 * * MON-FRI`), and manual dispatches `[.github/workflows/playwright.yaml:5-17]`.

### Execution Architecture

Title: "Playwright E2E Pipeline and Sandbox Setup"
```mermaid
graph TB
    subgraph "Playwright Workflow (.github/workflows/playwright.yaml)"
        ChangesCheck["changes Job: Path Filtering"]
        E2ETestJob["e2e-test Job Matrix (oss-4-core-runner)"]
    end

    subgraph "Setup Steps"
        SetupNode["Setup Node.js & PNPM"]
        InstallPlaywright["Playwright Browsers Cache & Install \n ~/.cache/ms-playwright"]
        BackendSync["uv sync --extra container"]
    end

    subgraph "Execution"
        RunPlaywright["pnpm --filter phoenix-ui test:e2e"]
        ServerSpawn["Python Phoenix Backend Spawn"]
    end

    ChangesCheck --> E2ETestJob
    E2ETestJob --> SetupNode
    SetupNode --> InstallPlaywright
    InstallPlaywright --> BackendSync
    BackendSync --> ServerSpawn
    ServerSpawn --> RunPlaywright
```

Sources: `[.github/workflows/playwright.yaml:5-158]`

---

## Docker Build & Deployment Automation

Phoenix builds and publishes Docker images for production release, nightly builds, and experimental tracking using multi-stage builds and release workflows.

### Multi-Stage Dockerfile Implementation

The main `Dockerfile` and the devops variant (`scripts/docker/devops/Dockerfile`) utilize multi-stage builds:
- **`frontend-builder`**: Uses Node.js to build frontend React assets under `/phoenix/src/phoenix/server/static` `[Dockerfile:32-47]`, `[scripts/docker/devops/Dockerfile:7-20]`.
- **`backend-builder`**: Uses `uv` to install Python dependencies with `container` and `pg` extras, then builds and installs the Python wheel `[Dockerfile:50-66]`, `[scripts/docker/devops/Dockerfile:23-56]`.
- **`wasm-runtime`**: Downloads the CPython WASM binary (`python-3.12.0.wasm`) and validates its SHA-256 checksum (`e5dc5a398b07b54ea8fdb503bf68fb583d533f10ec3f930963e02b9505f7a763`) to secure the sandbox execution environment `[Dockerfile:101-117]`, `[scripts/docker/devops/Dockerfile:58-73]`.
- **`deno-binary`**: Bundles the statically linked Deno runtime (`denoland/deno:bin-2.1.4`) for local sandbox execution `[Dockerfile:74]`, `[scripts/docker/devops/Dockerfile:80]`.
- **Final Distroless Image**: Combines the `.venv`, frontend assets, Deno binary, and CPython WASM binary on top of `gcr.io/distroless/python3-debian13:nonroot` `[Dockerfile:119-150]`.

### Release and Publishing Workflows

- **Docker Build Release (`docker-build-release.yml`)**: Triggers on tags matching `arize-phoenix-v*`. It verifies that the tag points to a commit on `main`, extracts version metadata, builds multi-architecture images (`linux/amd64`, `linux/arm64`) across variants (`root`, `nonroot`, `debug`), merges manifests, and pushes to Docker Hub `[.github/workflows/docker-build-release.yml:5-160]`.
- **Release Please (`release.yml`)**: Automates version bumping, changelog updates, and release pull requests on `push` to `main` using `googleapis/release-please-action` with a minted factory app token `[.github/workflows/release.yml:9-33]`.

Sources: `[Dockerfile:22-150]`, `[scripts/docker/devops/Dockerfile:1-134]`, `[.github/workflows/docker-build-release.yml:5-160]`, `[.github/workflows/release.yml:9-33]`

---

## Package Publishing (Python & TypeScript)

### TypeScript Packages (`typescript-packages-publish.yml`)
Published on pushes to `main`. It installs PNPM, configures authentication tokens for npm (`registry.npmjs.org`), and runs `changesets/action` with `pnpm ci:version` and `pnpm ci:publish`, enabling npm provenance and creating GitHub releases `[.github/workflows/typescript-packages-publish.yml:8-67]`.

### Python Packages (`publish.yaml`)
Manually dispatched workflow supporting two modes:
1. **Release Mode (`feature_branch` empty)**: Inspects `.release-please-manifest.json`, checks PyPI for existing versions, builds Python distributions via `uv build`, verifies bundled UI assets inside the wheel, checks wheel contents, and publishes to PyPI `[.github/workflows/publish.yaml:14-165]`.
2. **Preview Mode (`feature_branch` set)**: Builds PEP 440 development pre-releases stamped from branch commit SHAs (`<version>.dev<int(sha[:7], 16)>`) `[.github/workflows/publish.yaml:17-21]`.

Sources: `[.github/workflows/typescript-packages-publish.yml:8-67]`, `[.github/workflows/publish.yaml:14-165]`

---

## Claude AI Agentic Workflows

Phoenix integrates Claude AI through GitHub Actions for automated engineering tasks.

### Cost Sync & Model Pricing Audit (`cost-sync.yml`)
Runs on schedule (every weekday morning) or manual dispatch. It synchronizes model token pricing from LiteLLM into `src/phoenix/server/cost_tracking/manifests/v1.json`, checks for price changes, and dispatches `anthropics/claude-code-action` to audit hard-coded playground model lists (`playground_clients.py`) for deprecations and new GA models `[.github/workflows/cost-sync.yml:25-154]`.

### Claude Implement Issue (`claude-implement-issue.yml`)
Triggers when an issue is labeled with `good-agent-issue` by an authorized user on an explicit allowlist. It guards against duplicates, claims the issue (`agent-in-progress` label and assignee), checks out a working branch (`claude/issue-$ISSUE_NUMBER`), installs subprocess isolation dependencies (`bubblewrap`, `socat`), and runs `anthropics/claude-code-action` to implement the issue end-to-end `[.github/workflows/claude-implement-issue.yml:3-151]`.

Sources: `[.github/workflows/cost-sync.yml:25-154]`, `[.github/workflows/claude-implement-issue.yml:3-151]`

---

## Quality Gates and Required Status Checks

Phoenix CI enforces strict quality gates across static type analyzers (`mypy --strict`, `pyright`), linters (`ruff`, ESLint, Prettier), test suites (`pytest`), and end-to-end suites. Required check jobs (e.g., `TypeScript CI Required` in `typescript-CI.yml`) aggregate results and fail the build if any test or validation step fails or is cancelled `[.github/workflows/typescript-CI.yml:104-122]`.

Sources: `[.github/workflows/typescript-CI.yml:104-122]`

---

# References

- `.github/workflows/python-CI.yml`
- `.github/workflows/typescript-CI.yml`
- `.github/workflows/playwright.yaml`
- `.github/workflows/docker-build-release.yml`
- `.github/workflows/release.yml`
- `.github/workflows/python-all-platforms.yml`
- `.github/workflows/publish.yaml`
- `.github/workflows/typescript-packages-publish.yml`
- `.github/workflows/cost-sync.yml`
- `.github/workflows/claude-implement-issue.yml`
- `Dockerfile`
- `scripts/docker/devops/Dockerfile`

---

# Page: Release Management

# Release Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/phoenix-release-notes/SKILL.md](.agents/skills/phoenix-release-notes/SKILL.md)
- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [docs/phoenix/datasets-and-experiments/how-to-experiments/splits.mdx](docs/phoenix/datasets-and-experiments/how-to-experiments/splits.mdx)
- [docs/phoenix/prompt-engineering/how-to-prompts/configure-ai-providers.mdx](docs/phoenix/prompt-engineering/how-to-prompts/configure-ai-providers.mdx)
- [docs/phoenix/prompt-engineering/how-to-prompts/using-the-playground.mdx](docs/phoenix/prompt-engineering/how-to-prompts/using-the-playground.mdx)
- [docs/phoenix/pxi-advanced.mdx](docs/phoenix/pxi-advanced.mdx)
- [docs/phoenix/release-notes.mdx](docs/phoenix/release-notes.mdx)
- [docs/phoenix/release-notes/01-2026/01-05-2026-appended-messages-for-playground-experiments.mdx](docs/phoenix/release-notes/01-2026/01-05-2026-appended-messages-for-playground-experiments.mdx)
- [docs/phoenix/release-notes/02-2026/02-11-2026-custom-providers.mdx](docs/phoenix/release-notes/02-2026/02-11-2026-custom-providers.mdx)
- [docs/phoenix/release-notes/02-2026/02-12-2026-dataset-evaluators.mdx](docs/phoenix/release-notes/02-2026/02-12-2026-dataset-evaluators.mdx)
- [docs/phoenix/release-notes/03-2026/03-11-2026-session-turns-api.mdx](docs/phoenix/release-notes/03-2026/03-11-2026-session-turns-api.mdx)
- [docs/phoenix/release-notes/09-2026/09-08-2026-model-providers-trace-filters-and-pxi.mdx](docs/phoenix/release-notes/09-2026/09-08-2026-model-providers-trace-filters-and-pxi.mdx)
- [docs/phoenix/release-notes/09-2026/09-29-2026-editable-dataset-examples-and-trace-metrics.mdx](docs/phoenix/release-notes/09-2026/09-29-2026-editable-dataset-examples-and-trace-metrics.mdx)
- [docs/phoenix/release-notes/10-2026/10-13-2026-docker-sandboxes-and-mcp-graphql-tools.mdx](docs/phoenix/release-notes/10-2026/10-13-2026-docker-sandboxes-and-mcp-graphql-tools.mdx)
- [docs/phoenix/release-notes/10-2026/10-16-2026-claude-managed-agents-tracing-and-gemini-4-argon.mdx](docs/phoenix/release-notes/10-2026/10-16-2026-claude-managed-agents-tracing-and-gemini-4-argon.mdx)
- [docs/phoenix/release-notes/10-2026/10-27-2026-decision-model-evaluators-and-project-onboarding.mdx](docs/phoenix/release-notes/10-2026/10-27-2026-decision-model-evaluators-and-project-onboarding.mdx)
- [docs/phoenix/release-notes/11-2026/11-02-2026-authentication-by-default-and-decision-annotations.mdx](docs/phoenix/release-notes/11-2026/11-02-2026-authentication-by-default-and-decision-annotations.mdx)
- [docs/phoenix/release-notes/2026.mdx](docs/phoenix/release-notes/2026.mdx)
- [docs/phoenix/sdk-api-reference/typescript/packages/phoenix-client/spans.mdx](docs/phoenix/sdk-api-reference/typescript/packages/phoenix-client/spans.mdx)
- [docs/product-selector.js](docs/product-selector.js)
- [docs/snippets/ReleaseUpdate.jsx](docs/snippets/ReleaseUpdate.jsx)
- [docs/style.css](docs/style.css)
- [internal_docs/specs/online-evals.md](internal_docs/specs/online-evals.md)
- [internal_docs/specs/playground.md](internal_docs/specs/playground.md)
- [internal_docs/specs/prompts.md](internal_docs/specs/prompts.md)
- [internal_docs/specs/server_evaluators.md](internal_docs/specs/server_evaluators.md)
- [js/.changeset/README.md](js/.changeset/README.md)
- [js/.changeset/config.json](js/.changeset/config.json)
- [js/.npmrc](js/.npmrc)
- [js/examples/notebooks/README.md](js/examples/notebooks/README.md)
- [js/examples/notebooks/deno.json](js/examples/notebooks/deno.json)
- [js/examples/notebooks/langchain/deno.json](js/examples/notebooks/langchain/deno.json)
- [js/examples/notebooks/langchain/package.json](js/examples/notebooks/langchain/package.json)
- [js/examples/notebooks/langchain/tracing_langchain_node_tutorial.ipynb](js/examples/notebooks/langchain/tracing_langchain_node_tutorial.ipynb)
- [js/examples/notebooks/tracing_openai_node_tutorial.ipynb](js/examples/notebooks/tracing_openai_node_tutorial.ipynb)
- [js/examples/notebooks/tracing_openai_sessions_tutorial.ipynb](js/examples/notebooks/tracing_openai_sessions_tutorial.ipynb)
- [kustomize/README.md](kustomize/README.md)
- [packages/phoenix-client/CHANGELOG.md](packages/phoenix-client/CHANGELOG.md)
- [packages/phoenix-client/pyproject.toml](packages/phoenix-client/pyproject.toml)
- [packages/phoenix-client/src/phoenix/client/helpers/spans/__init__.py](packages/phoenix-client/src/phoenix/client/helpers/spans/__init__.py)
- [packages/phoenix-client/src/phoenix/client/helpers/spans/rag.py](packages/phoenix-client/src/phoenix/client/helpers/spans/rag.py)
- [packages/phoenix-evals/CHANGELOG.md](packages/phoenix-evals/CHANGELOG.md)
- [packages/phoenix-evals/pyproject.toml](packages/phoenix-evals/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [src/phoenix/__init__.py](src/phoenix/__init__.py)
- [src/phoenix/version.py](src/phoenix/version.py)
- [tests/integration/client/test_rag_helpers.py](tests/integration/client/test_rag_helpers.py)
- [uv.lock](uv.lock)

</details>



This document describes Phoenix's automated release process, detailing the configuration of `release-please` for version management, the versioning strategy across multiple packages, changelog generation, and the process for publishing Python packages, Docker images, and the dev preview versioning scheme.

It covers:

- Release-please configuration and automation
- Versioning strategy and changelog generation
- Publishing Python packages to PyPI (main and sub-packages)
- Docker image release channels and variants
- Dev preview versioning scheme for pre-release versions
- Migration documentation for breaking changes

For associated CI/CD testing and deployment details, see [CI/CD Pipeline](#6.3) and [Kubernetes Deployment](#6.5).

---

## Overview

Phoenix employs a fully automated release process with independent versioning for each package in this monorepo. Release PRs are created and updated automatically using the [release-please](https://github.com/googleapis/release-please) tool, based on conventional commit messages pushed to the main branch.

Key release outputs include:

- Python packages:
  - **Main package**: `arize-phoenix`
  - **Sub-packages**: `arize-phoenix-client`, `arize-phoenix-evals`, `arize-phoenix-otel`, `arize-phoenix-sqlean`
- Docker images: released across multiple channels (release, nightly, experimental) and variants (standard, nonroot, debug)
- TypeScript packages and Helm charts (published separately; TS not detailed here)

The release process enforces semantic versioning rules and generates changelogs automatically.

Sources: [.release-please-manifest.json:1-1]()

---

## Release-Please Configuration

Phoenix uses `release-please` in **separate-pull-requests mode**, creating independent PRs for version bumps and changelog updates per package.

This setup enables granular versioning, avoiding forced synchronous releases of unrelated packages.

```mermaid
graph TD
    subgraph "Version Tracking & Manifest"
        manifest[".release-please-manifest.json<br>{'.': '21.1.0', 'packages/phoenix-evals': '3.10.0', 'packages/phoenix-otel': '0.17.3', 'packages/phoenix-client': '3.7.0', 'packages/phoenix-sqlean': '0.2.2'}"]
        config["release-please-config.json<br/>mode: separate-pull-requests"]
        main_version_file["src/phoenix/version.py<br/>__version__ = '21.1.0'"]
    end

    subgraph "Release PR Creation"
        commits["Commits to main branch (conventional commits)"]
        action["release-please GitHub Action<br/>googleapis/release-please-action@v4"]
        PRs["Separate Release PRs<br/>'arize-phoenix', 'phoenix-client', 'phoenix-evals', 'phoenix-otel', 'phoenix-sqlean'"]
    end

    subgraph "Automated Updates"
        changelog["CHANGELOG.md update (version, release notes)"]
        version_bump["Version file update (e.g., src/phoenix/version.py)"]
        PR_title["PR Title: 'chore: release X.Y.Z'"]
    end

    commits --> action
    manifest --> action
    config --> action
    action --> PRs
    PRs --> changelog
    PRs --> version_bump
    PRs --> PR_title
    main_version_file -.->|Read by| action
```

### Package Configuration Map

| Package Path               | PyPI Package Name        | Release Type | Version File Location               |
|---------------------------|--------------------------|--------------|-----------------------------------|
| `.`                       | `arize-phoenix`          | Python       | `src/phoenix/version.py`           |
| `packages/phoenix-client`  | `arize-phoenix-client`   | Python       | `packages/phoenix-client/pyproject.toml` |
| `packages/phoenix-evals`   | `arize-phoenix-evals`    | Python       | `packages/phoenix-evals/pyproject.toml`  |
| `packages/phoenix-otel`    | `arize-phoenix-otel`     | Python       | `packages/phoenix-otel/pyproject.toml`   |
| `packages/phoenix-sqlean`  | `arize-phoenix-sqlean`   | Python       | `packages/phoenix-sqlean/setup.py`       |

This manifest and config coordination ensures each package manages its own version and changelog independently through release-please.

Sources: [.release-please-manifest.json:1-1](), [src/phoenix/version.py:1-1]()

---

## Release Workflow

Release PRs are automatically created by `release-please` triggered by merges to `main` branch containing commits following Conventional Commit format. Each PR updates the corresponding package version, generates changelog entries, and remains open until reviewed and manually merged.

Upon PR merge:

- The change triggers GitHub Actions to build, test, and publish the package.
- The main Phoenix package additionally triggers Docker image builds and deployments.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Main as main branch
    participant RPBot as release-please bot
    participant ReleasePR as Release PR
    participant Merge as PR Merge
    participant PyPI as PyPI Registry
    participant Docker as Docker Hub
    
    Dev->>Main: Push commits (feat, fix, etc.)
    Main->>RPBot: Trigger release-please action
    RPBot->>ReleasePR: Create/Update release PR(s)

    Note over ReleasePR: Accumulates commits until merged
    
    Dev->>ReleasePR: Review and merge
    ReleasePR->>Merge: PR merged triggers release

    alt Main Phoenix Package
        Merge->>PyPI: Build and publish with hatchling
        Merge->>Docker: Trigger Docker build and publish workflows
    else Sub-packages
        Merge->>PyPI: Build and publish package only
    end
```

Sources: [CHANGELOG.md:1-46]()

---

## Versioning Decisions

Semantic versioning is applied based on commit message prefixes:

| Commit Type             | Version Bump       | Examples            |
|------------------------|--------------------|---------------------|
| `feat:`                | Minor (X.Y+1.0)    | 21.0.0 → 21.1.0     |
| `fix:`                 | Patch (X.Y.Z+1)    | 21.0.0 → 21.0.1     |
| `BREAKING CHANGE:` or ⚠ | Major (X+1.0.0)    | 20.27.0 → 21.0.0    |

Changelog sections are generated following these conventions.

Sources: [CHANGELOG.md:1-46]()

---

## Publishing Process

### Python Packages

#### Main Phoenix Package (`arize-phoenix`)

- Version tracked at `src/phoenix/version.py` [src/phoenix/version.py:1-1]().
- Uses [hatchling](https://hatch.pypa.io/latest/) to build wheels and sdist.
- Distributed via PyPI using GitHub Trusted Publishing with OpenID Connect.
- CI validates package contents and metadata using `check-wheel-contents` and `twine check`.

#### Sub-Packages (`arize-phoenix-client`, `arize-phoenix-evals`, `arize-phoenix-otel`, `arize-phoenix-sqlean`)

- Each has independent versioning and `pyproject.toml` metadata (or `setup.py` for `phoenix-sqlean`).
- Published independently to PyPI.
- Built with hatchling.

| Package Path                | Version Source                    |
|----------------------------|---------------------------------|
| `.` (main)                 | `src/phoenix/version.py`          |
| `packages/phoenix-client`  | `packages/phoenix-client/pyproject.toml` |
| `packages/phoenix-evals`   | `packages/phoenix-evals/pyproject.toml`  |
| `packages/phoenix-otel`    | `packages/phoenix-otel/pyproject.toml`   |
| `packages/phoenix-sqlean`  | `packages/phoenix-sqlean/setup.py`       |

Sources: [.release-please-manifest.json:1-1](), [src/phoenix/version.py:1-1](), [packages/phoenix-evals/pyproject.toml:24-24](), [packages/phoenix-client/pyproject.toml:24-24]()

---

### Docker Image Releases

Phoenix publishes Docker images in multiple release channels catering to different deployment needs.

| Release Channel  | Trigger                            | Tagged Versions                             |
|------------------|----------------------------------|--------------------------------------------|
| **Release**      | Merging release PR with Git tag  | `latest`, `version-X.Y.Z`, `X.Y.Z`        |
| **Nightly**      | Scheduled runs or push to `main` | `nightly`, `commit-<sha>`                   |
| **Experimental** | Pushes to feature branches        | `dangerously-experimental`                  |

Docker image variants include:

- **Standard**: Default production image.
- **Nonroot**: Hardened variant running as non-privileged user.
- **Debug**: Includes additional debugging tools and interactive shell.

```mermaid
graph TD
    MergeReleasePR["Merge Release PR / Git Tag"]
    ScheduledMainPush["Scheduled / Push to main"]
    FeatureBranchPush["Push to feature branches"]

    ReleaseChannel[/"Release Channel"/]
    NightlyChannel[/"Nightly Channel"/]
    ExperimentalChannel[/"Experimental Channel"/]

    Repo["Phoenix GitHub Repo"]
    DockerRegistry["Docker Hub Registry"]

    MergeReleasePR --> ReleaseChannel
    ScheduledMainPush --> NightlyChannel
    FeatureBranchPush --> ExperimentalChannel

    ReleaseChannel --> |"latest, version-X.Y.Z, X.Y.Z"| DockerRegistry
    NightlyChannel --> |"nightly, commit-<sha>"| DockerRegistry
    ExperimentalChannel --> |"dangerously-experimental"| DockerRegistry

    DockerRegistry --> |"Standard, Nonroot, Debug Variants"| Users
```

Sources: [docs/phoenix/release-notes.mdx:1-40]()

---

## Version Manifest and Changelog Linkage

The `.release-please-manifest.json` file centrally tracks the current versions of all packages:

```json
{
  ".": "21.1.0",
  "packages/phoenix-evals": "3.10.0",
  "packages/phoenix-otel": "0.17.3",
  "packages/phoenix-client": "3.7.0",
  "packages/phoenix-sqlean": "0.2.2"
}
```
Sources: [.release-please-manifest.json:1-1]()

The changelogs (`CHANGELOG.md` in the repo root and each package) are auto-generated by release-please:

- They aggregate commit summaries by version.
- Link to GitHub compare views for release details.
- Organized by release date with categorized features and fixes.

This workflow ensures consistency between version numbers, release notes, and published packages.

Sources: [CHANGELOG.md:1-46](), [packages/phoenix-evals/CHANGELOG.md:1-15](), [packages/phoenix-client/CHANGELOG.md:1-15]()

---

## Dev Preview Versioning Scheme

For development or preview releases (pre-release testing), Phoenix follows a structured versioning scheme. An example of version manipulation for testing is seen across automated environments where the `__version__` can be programmatically incremented to pre-release channels to ensure client and server compatibility checks execute correctly against upcoming versions.

1. The base version number (e.g., `21.1.0`) is augmented with a dev preview suffix.
2. The suffix includes a timestamp or commit SHA to uniquely identify the preview build.
3. These versions are not published as official releases but may be pushed to development environments or Docker preview tags.

Sources: [src/phoenix/version.py:1-1]()

---

## Migration Documentation

Breaking changes and major increments are documented in release notes and dedicated changelog migration blocks, providing upgrade instructions and compatibility notes.

Sources: [CHANGELOG.md:1-46](), [packages/phoenix-client/CHANGELOG.md:1-15]()

---

# Summary

Phoenix’s release management infrastructure uses:

- **Release-please** with per-package separate PRs and manifests for granular versioning.
- Semantic versioning driven by conventional commits.
- Automated changelog generation linked to version bumps.
- PyPI publishing of the main and sub-packages with detailed CI checks.
- Multi-channel Docker image releases catering to production, nightly, and experimental users.
- A dev preview versioning scheme for pre-release builds.

This system achieves reliable, maintainable, and consistent release processes for a multi-package AI observability platform.

---

Sources:  
[.release-please-manifest.json:1-1](),  
[CHANGELOG.md:1-46](),  
[src/phoenix/version.py:1-1](),  
[packages/phoenix-evals/pyproject.toml:24-24](),  
[packages/phoenix-client/pyproject.toml:24-24]()

---

# Page: Kubernetes Deployment

# Kubernetes Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/phoenix/production-guide.mdx](docs/phoenix/production-guide.mdx)
- [docs/phoenix/resources/frequently-asked-questions.mdx](docs/phoenix/resources/frequently-asked-questions.mdx)
- [docs/phoenix/resources/frequently-asked-questions/what-is-the-difference-between-phoenix-and-arize.mdx](docs/phoenix/resources/frequently-asked-questions/what-is-the-difference-between-phoenix-and-arize.mdx)
- [docs/phoenix/resources/phoenix-to-arize-ax-migration.mdx](docs/phoenix/resources/phoenix-to-arize-ax-migration.mdx)
- [docs/phoenix/self-hosting/architecture.mdx](docs/phoenix/self-hosting/architecture.mdx)
- [docs/phoenix/self-hosting/configuration.mdx](docs/phoenix/self-hosting/configuration.mdx)
- [docs/phoenix/self-hosting/features/authentication.mdx](docs/phoenix/self-hosting/features/authentication.mdx)
- [docs/phoenix/self-hosting/security/network-security.mdx](docs/phoenix/self-hosting/security/network-security.mdx)
- [docs/phoenix/self-hosting/security/privacy.mdx](docs/phoenix/self-hosting/security/privacy.mdx)
- [docs/phoenix/settings/access-control-rbac.mdx](docs/phoenix/settings/access-control-rbac.mdx)
- [docs/phoenix/settings/data-retention.mdx](docs/phoenix/settings/data-retention.mdx)
- [helm/.helmignore](helm/.helmignore)
- [helm/Chart.lock](helm/Chart.lock)
- [helm/Chart.yaml](helm/Chart.yaml)
- [helm/README.md](helm/README.md)
- [helm/templates/NOTES.txt](helm/templates/NOTES.txt)
- [helm/templates/_helpers.tpl](helm/templates/_helpers.tpl)
- [helm/templates/phoenix/configmap.yaml](helm/templates/phoenix/configmap.yaml)
- [helm/templates/phoenix/deployment.yaml](helm/templates/phoenix/deployment.yaml)
- [helm/templates/phoenix/ingress.yaml](helm/templates/phoenix/ingress.yaml)
- [helm/templates/phoenix/pvc.yaml](helm/templates/phoenix/pvc.yaml)
- [helm/templates/phoenix/secret.yaml](helm/templates/phoenix/secret.yaml)
- [helm/templates/phoenix/service.yaml](helm/templates/phoenix/service.yaml)
- [helm/templates/phoenix/serviceaccount.yaml](helm/templates/phoenix/serviceaccount.yaml)
- [helm/values.yaml](helm/values.yaml)
- [kustomize/base/kustomization.yaml](kustomize/base/kustomization.yaml)
- [kustomize/base/phoenix.yaml](kustomize/base/phoenix.yaml)
- [kustomize/base/postgres.yaml](kustomize/base/postgres.yaml)
- [scripts/ci/test_helm.py](scripts/ci/test_helm.py)

</details>



This document details the deployment of Phoenix on Kubernetes using Helm charts or Kustomize manifests. It includes configuration and validation mechanisms, database persistence strategies, authentication configuration, and operational best practices for self-hosting.

For related server configuration and authentication concepts, see [Application Server & Configuration](#2.1)() and [Authentication & Authorization](#2.6)().

---

## Deployment Methods

Phoenix supports two Kubernetes deployment approaches:

| Method         | Path          | Use Case                            | Production Ready |
|----------------|---------------|-----------------------------------|------------------|
| **Helm Chart** | `helm/`       | Production-grade, configurable deployments | Yes          |
| **Kustomize**  | `kustomize/`  | Basic manifests for development or quick starts | Basic       |

The **Helm chart** is the recommended method, featuring parameterized configuration, built-in PostgreSQL dependency (`groundhog2k/postgres` chart v1.5.8), OAuth2/LDAP authentication support, and validation logic to prevent misconfigurations [helm/Chart.yaml:1-56](), [helm/values.yaml:1-200](), [helm/templates/_helpers.tpl:1-100]().

The **Kustomize** manifests provide minimal, base Kubernetes manifests, primarily useful for development and experimentation [kustomize/base/phoenix.yaml:1-41]().

### Overview Diagram of Deployment Methods and Paths

```mermaid
graph LR
    Helm["HelmChart(helm/)"]
    Kustomize["KustomizeManifests(kustomize/)"]
    Helm --> Prod["ProductionDeployments"]
    Kustomize --> Dev["DevelopmentOrBaseManifests"]
    Prod -.-> PG["PostgreSQLBuiltIn"]
    Prod -.-> Auth["OAuth2OrLDAPSupport"]
```

Sources: `[helm/Chart.yaml:1-56]()`, `[helm/values.yaml:1-200]`, `[kustomize/base/phoenix.yaml:1-41]()`

---

## Helm Chart Architecture

### Chart Structure and Interdependencies

The Phoenix Helm chart provides a comprehensive set of Kubernetes resource templates and external dependencies for seamless Phoenix deployment [helm/Chart.yaml:45-51]().

```mermaid
graph TB
  subgraph "phoenix-helm Chart"
    Chart["Chart.yaml (AppVersion 21.1.0)"]
    Values["values.yaml (Configuration)"]
    subgraph Templates
      Deployment["deployment.yaml (Phoenix Deployment)"]
      ConfigMap["configmap.yaml (Environment Variables)"]
      Secret["secret.yaml (Credentials)"]
      Service["service.yaml (Service)"]
      Ingress["ingress.yaml (Ingress)"]
      PVC["pvc.yaml (PVC)"]
      ServiceAccount["serviceaccount.yaml (ServiceAccount)"]
      Helpers["_helpers.tpl (Validation)"]
    end
    subgraph Dependencies
      PostgresChart["groundhog2k/postgres v1.5.8"]
    end
  end

  Chart --> Deployment
  Values --> Deployment
  Values --> ConfigMap
  Values --> Secret
  Values --> Service
  Values --> Ingress
  Values --> PVC
  Values --> ServiceAccount
  
  Helpers -.validates.-> Values
  Chart --> PostgresChart
  PostgresChart -.conditional.-> Values
  
  Deployment --> ConfigMap
  Deployment --> Secret
  Deployment --> PVC
  Deployment --> ServiceAccount
  Service --> Deployment
  Ingress --> Service  
```

This architecture enables flexible, validated deployments featuring:
- Seamless integration of configuration (`values.yaml`) with Kubernetes manifests.
- Built-in PostgreSQL dependency management [helm/Chart.yaml:25-30]().
- Configurable ingress and service mesh compatibility [helm/values.yaml:48-70]().
- Authentication and authorization configuration support [helm/README.md:38-60]().

Sources: `[helm/Chart.yaml:1-56]()`, `[helm/values.yaml:1-200]`, `[helm/templates/_helpers.tpl:1-100]`, `[helm/templates/phoenix/deployment.yaml:1-135]()`

---

### Deployment Resource Provisioning Flow

The deployment lifecycle initiated by Helm install proceeds as:

```mermaid
graph LR
    Install["helm install phoenix arize-ai/phoenix-helm"]
    Install --> Validation["RunValidationFunctions"]
    Validation --> CreateResources["CreateKubernetesResources"]

    CreateResources --> ConfigMap["ConfigMap phoenix-configmap"]
    CreateResources --> Secret["Secret phoenix-secret"]
    CreateResources --> PVC["PersistentVolumeClaim phoenix-data-pvc"]
    CreateResources --> Postgres["StatefulSet phoenix-postgresql"]
    CreateResources --> Deployment["Deployment phoenix (arizephoenix/phoenix:version-21.1.0)"]
    CreateResources --> Service["Service phoenix-svc"]
    CreateResources --> Ingress["Ingress phoenix-ingress"]

    Deployment --> ConfigMap
    Deployment --> Secret
    Deployment --> PVC
    Deployment -.env PHOENIX_POSTGRES_HOST.-> Postgres
    Service --> Deployment
    Ingress --> Service
```

Sources: `[helm/templates/phoenix/deployment.yaml:1-135]()`, `[helm/templates/_helpers.tpl:1-100]`, `[helm/templates/phoenix/configmap.yaml:1-125]()`

---

## Database Persistence Strategies

Phoenix supports several mutually exclusive database strategies. Helm chart includes validations to avoid conflicts [helm/templates/_helpers.tpl:1-100]().

### Persistence Strategy Matrix

| Strategy                           | `persistence.enabled` | `postgresql.enabled` | `database.url`                  | Notes                                                             |
|----------------------------------|-----------------------|---------------------|--------------------------------|-------------------------------------------------------------------|
| SQLite with Persistent Storage   | true                  | false               | empty                          | Persistent SQLite DB file under mounted volume                    |
| Built-in PostgreSQL (groundhog2k)| false                 | true                | empty                          | PostgreSQL StatefulSet, persistent storage managed                |
| External Database (Cloud, RDS)   | false                 | false               | configured explicitly          | Connect to external managed DB instance                           |
| SQLite In-memory (Testing only)  | false                 | false               | `sqlite:///:memory:`            | Ephemeral SQLite, data lost on pod restart                        |

### Strategy 1: SQLite with Persistent Storage

Deploy Phoenix with SQLite using persistent volumes:

```yaml
persistence:
  enabled: true

postgresql:
  enabled: false

server:
  workingDir: "/data" # Should be mounted persistent volume
```

- Phoenix stores data in `${PHOENIX_WORKING_DIR}/phoenix.db` [docs/phoenix/self-hosting/configuration.mdx:38-44]().
- Uses PVC named `phoenix-data-pvc` mounted to `/data` [helm/values.yaml:164-169]().
- Requires correct permissions via `fsGroup: 999` or matching security contexts for non-root container access [helm/values.yaml:92-104]().

### Strategy 2: Built-in PostgreSQL

Deploy Phoenix with PostgreSQL as a managed StatefulSet [helm/values.yaml:75-84]():

```yaml
postgresql:
  enabled: true
  image:
    registry: "docker.io"
    repository: "postgres"
    tag: "16"
  storage:
    requestedSize: "20Gi"
  userDatabase:
    name:
      value: "phoenix"
    user:
      value: "phoenix"
    password:
      value: "phoenix"
```

- Deploys the `groundhog2k/postgres` Helm chart dependency [helm/Chart.yaml:25-30]().
- Phoenix connects internally to `postgres` hostname [kustomize/base/phoenix.yaml:31-32]().

### Strategy 3: External PostgreSQL Database

Connect Phoenix to externally managed PostgreSQL [helm/values.yaml:76-83]():

```yaml
database:
  url: "postgresql://user:pass@rds.example.com:5432/phoenix"

persistence:
  enabled: false
postgresql:
  enabled: false
```

- Uses `PHOENIX_SQL_DATABASE_URL` environment variable to configure DB connection [docs/phoenix/self-hosting/configuration.mdx:44-51]().

Sources: `[helm/Chart.yaml:1-56]()`, `[helm/values.yaml:1-200]`, `[docs/phoenix/self-hosting/configuration.mdx:1-83]`, `[kustomize/base/phoenix.yaml:1-41]()`

---

## Configuration Management

### ConfigMap: phoenix-configmap

The ConfigMap named `phoenix-configmap` holds environment variables that configure Phoenix server behavior, authentication, and database access [helm/templates/phoenix/configmap.yaml:5-12]().

Key environment variables include:

| Category        | Variables                                                                | Description                                |
|-----------------|---------------------------------------------------------------------------|--------------------------------------------|
| Server          | `PHOENIX_PORT`, `PHOENIX_GRPC_PORT`, `PHOENIX_WORKING_DIR` | Server ports and working directory [docs/phoenix/self-hosting/configuration.mdx:30-38]() |
| Authentication  | `PHOENIX_ENABLE_AUTH`, `PHOENIX_ADMINS`, `PHOENIX_DISABLE_BASIC_AUTH` | Enable/disable auth and admin users [helm/templates/phoenix/configmap.yaml:14-28]() |
| OAuth2          | `PHOENIX_OAUTH2_<PROVIDER>_CLIENT_ID`, etc. | Config for OAuth2 providers [helm/templates/phoenix/configmap.yaml:41-89]() |
| LDAP            | `PHOENIX_LDAP_HOST`, `PHOENIX_LDAP_USER_SEARCH_BASE_DNS`, etc. | LDAP server and attribute config [helm/templates/phoenix/configmap.yaml:92-125]() |

### Secret: phoenix-secret

The `phoenix-secret` Kubernetes Secret stores sensitive values such as [helm/templates/phoenix/secret.yaml:1-10]():
- Default admin initial password (`PHOENIX_DEFAULT_ADMIN_INITIAL_PASSWORD`).
- LDAP bind password (`PHOENIX_LDAP_BIND_PASSWORD`).
- OAuth2 client secrets.

If not provided by the user, these secrets are automatically generated by Helm with randomized values [helm/templates/phoenix/secret.yaml:11-19]().

Sources: `[helm/templates/phoenix/configmap.yaml:1-125]()`, `[helm/templates/phoenix/secret.yaml:1-33]`, `[docs/phoenix/self-hosting/configuration.mdx:1-83]()`

---

## Networking and Ingress

### Service Configuration

Phoenix service exposes multiple ports mapped from container [helm/templates/phoenix/deployment.yaml:59-62]():

| Port | Name            | Protocol | Purpose                                   |
|-------|-----------------|----------|-------------------------------------------|
| 6006  | phoenix-app     | HTTP     | UI and HTTP OTLP trace ingestion [docs/phoenix/self-hosting/configuration.mdx:14-17]() |
| 4317  | phoenix-grpc    | gRPC     | OTLP gRPC trace ingestion [docs/phoenix/self-hosting/configuration.mdx:18-19]() |
| 9090  | phoenix-metrics | HTTP     | Prometheus metrics endpoint [helm/values.yaml:143-144]() |

### Ingress Configuration

Ingress provides optional HTTP/HTTPS external access [helm/values.yaml:48-56]():

```yaml
ingress:
  enabled: true
  host: "phoenix.example.com"
  apiPath: "/"
  pathType: "Prefix"
  tls:
    enabled: true
```

Sources: `[helm/templates/phoenix/deployment.yaml:1-135]()`, `[docs/phoenix/self-hosting/configuration.mdx:1-83]`, `[helm/values.yaml:1-200]()`

---

## Authentication Configuration

- **Local Authentication:** Enabled by `PHOENIX_ENABLE_AUTH`, JWT-based sessions, configurable admin users via `PHOENIX_ADMINS` [helm/templates/phoenix/configmap.yaml:14-28]().
- **OAuth2 / OIDC:** Multiple OAuth2/OIDC providers configured via `PHOENIX_OAUTH2_*` environment variables [helm/templates/phoenix/configmap.yaml:41-89]().
- **LDAP Authentication:** LDAP binding, user/group searches, and attribute mappings [helm/templates/phoenix/configmap.yaml:91-125]().

Sources: `[helm/templates/phoenix/configmap.yaml:1-125]()`

---

## Health Checks and Probes

Phoenix deployment contains Kubernetes probes [helm/templates/phoenix/deployment.yaml:63-91]():

| Probe Type | Endpoint   | Purpose                                               |
|------------|------------|-------------------------------------------------------|
| Liveness   | `/healthz` | Detect if the server is alive [helm/templates/phoenix/deployment.yaml:63-66]() |
| Readiness  | `/readyz`  | Verify server readiness before routing traffic [helm/templates/phoenix/deployment.yaml:72-75]() |
| Startup    | `/healthz` | Provide longer initialization window for startup [helm/templates/phoenix/deployment.yaml:81-85]() |

Sources: `[helm/templates/phoenix/deployment.yaml:1-135]()`

---

## Operational Considerations

### Memory Management (Span Queue)
- Phoenix buffers incoming spans in an in-memory queue.
- Default maximum queue size is 20,000 spans (~1 GiB memory) [helm/values.yaml:179-182]().
- Set via `PHOENIX_MAX_SPANS_QUEUE_SIZE`.

### Security and Non-Root Execution
- Official Phoenix container supports non-root execution contexts.
- The working directory (`PHOENIX_WORKING_DIR`) must be writable by the container user.

Sources: `[helm/values.yaml:1-200]()`

---

## System Components: Natural Language to Code Entity Mapping

### Deployment Components and Corresponding Code Entities

```mermaid
graph LR
    Phoenix["PhoenixApplication(arizephoenix/phoenix:version-21.1.0)"]
    DeploymentYaml["deployment.yaml"]
    ConfigMapYaml["configmap.yaml"]
    SecretYaml["secret.yaml"]
    ServiceYaml["service.yaml"]
    HelpersTpl["_helpers.tpl"]
    PostgresChart["groundhog2k/postgres"]

    Phoenix --> DeploymentYaml
    Phoenix --> ConfigMapYaml
    Phoenix --> SecretYaml
    Phoenix --> ServiceYaml

    HelpersTpl -.validates.-> DeploymentYaml
    DeploymentYaml -.connects_to.-> PostgresChart
```

### Authentication Configuration Code Mapping

```mermaid
graph TB
    ConfigMap["ConfigMapPhoenixConfigmap"]
    Secret["SecretPhoenixSecret"]
    OAuth2Providers["OAuth2ProvidersConfig"]
    LDAPSettings["LDAPSettingsConfig"]

    PhoenixApp["PhoenixFastAPIApp(phoenix.server.main)"]

    ConfigMap --> PhoenixApp
    Secret --> PhoenixApp
    OAuth2Providers --> ConfigMap
    LDAPSettings --> ConfigMap
```

Sources: `[helm/templates/phoenix/deployment.yaml:1-135]()`, `[helm/templates/phoenix/configmap.yaml:1-125]`, `[helm/templates/phoenix/secret.yaml:1-33]()`

---

# Page: API Reference Documentation

# API Reference Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.mintignore](.mintignore)
- [.readthedocs.yaml](.readthedocs.yaml)
- [README.md](README.md)
- [api_reference/.gitignore](api_reference/.gitignore)
- [api_reference/Makefile](api_reference/Makefile)
- [api_reference/README.md](api_reference/README.md)
- [api_reference/make.bat](api_reference/make.bat)
- [api_reference/requirements.txt](api_reference/requirements.txt)
- [api_reference/source/_static/custom.css](api_reference/source/_static/custom.css)
- [api_reference/source/_static/logo.png](api_reference/source/_static/logo.png)
- [api_reference/source/_static/switcher.json](api_reference/source/_static/switcher.json)
- [api_reference/source/_templates/custom_sidebar.html](api_reference/source/_templates/custom_sidebar.html)
- [api_reference/source/conf.py](api_reference/source/conf.py)
- [api_reference/source/index.md](api_reference/source/index.md)
- [docs.json](docs.json)
- [docs/openapi.json](docs/openapi.json)
- [docs/phoenix/integrations.mdx](docs/phoenix/integrations.mdx)
- [docs/phoenix/integrations/llm-providers/cohere.mdx](docs/phoenix/integrations/llm-providers/cohere.mdx)
- [docs/phoenix/integrations/llm-providers/cohere/cohere-tracing.mdx](docs/phoenix/integrations/llm-providers/cohere/cohere-tracing.mdx)
- [docs/phoenix/integrations/llm-providers/orcarouter.mdx](docs/phoenix/integrations/llm-providers/orcarouter.mdx)
- [docs/phoenix/integrations/llm-providers/orcarouter/openai-tracing.mdx](docs/phoenix/integrations/llm-providers/orcarouter/openai-tracing.mdx)
- [docs/phoenix/integrations/platforms/scalekit.mdx](docs/phoenix/integrations/platforms/scalekit.mdx)
- [docs/phoenix/integrations/platforms/scalekit/scalekit-tracing.mdx](docs/phoenix/integrations/platforms/scalekit/scalekit-tracing.mdx)
- [docs/phoenix/llms.txt](docs/phoenix/llms.txt)
- [docs/phoenix/resources/python-api.mdx](docs/phoenix/resources/python-api.mdx)
- [docs/phoenix/resources/typescript-api.mdx](docs/phoenix/resources/typescript-api.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/annotations.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/annotations.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/annotations/delete-session-annotations-by-filter.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/annotations/delete-session-annotations-by-filter.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/annotations/delete-span-annotations-by-filter.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/annotations/delete-span-annotations-by-filter.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/annotations/delete-trace-annotations-by-filter.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/annotations/delete-trace-annotations-by-filter.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/annotations/get-session-annotations-for-a-list-of-session_ids.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/annotations/get-session-annotations-for-a-list-of-session_ids.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/annotations/get-trace-annotations-for-a-list-of-trace_ids.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/annotations/get-trace-annotations-for-a-list-of-trace_ids.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/experiments.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/experiments.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/experiments/delete-experiment-by-id.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/experiments/delete-experiment-by-id.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/experiments/get-incomplete-evaluations-for-an-experiment.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/experiments/get-incomplete-evaluations-for-an-experiment.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/experiments/get-incomplete-runs-for-an-experiment.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/experiments/get-incomplete-runs-for-an-experiment.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/secrets.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/secrets.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/secrets/upsert-or-delete-secrets.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/secrets/upsert-or-delete-secrets.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/sessions.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/sessions.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/sessions/create-session-annotations.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/sessions/create-session-annotations.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/overview.mdx](docs/phoenix/sdk-api-reference/rest-api/overview.mdx)
- [docs/phoenix/sdk-api-reference/typescript/overview.mdx](docs/phoenix/sdk-api-reference/typescript/overview.mdx)
- [docs/phoenix/self-hosting.mdx](docs/phoenix/self-hosting.mdx)
- [docs/phoenix/sitemap.xml](docs/phoenix/sitemap.xml)
- [docs/sitemap.xml](docs/sitemap.xml)
- [docs/snippets/connect-to-phoenix-env.mdx](docs/snippets/connect-to-phoenix-env.mdx)
- [scripts/generate_sitemap.py](scripts/generate_sitemap.py)
- [sitemap.xml](sitemap.xml)

</details>



This page details the generation, hosting, and maintenance of the Phoenix Python API reference documentation. The documentation is built using Sphinx, hosted on ReadTheDocs, and automatically generated from Python docstrings using `sphinx.ext.autodoc` and `sphinx.ext.autosummary`.

## Purpose and Scope

The Python API reference provides comprehensive documentation for the `arize-phoenix` Python packages, including `arize-phoenix-client`, `arize-phoenix-otel`, and `arize-phoenix-evals`. It serves as a detailed guide for developers integrating with Phoenix programmatically, offering insights into classes, functions, and modules. This reference complements the broader Phoenix documentation available on the Arize website, which includes tutorials, quickstarts, and conceptual explanations [api_reference/source/index.md:10-12]().

The API reference is specifically for the Python client libraries and does not cover the REST API or GraphQL API, which are documented separately via OpenAPI and GraphQL schemas.

---

## Sphinx-based Python API Reference

The Phoenix Python API reference is generated using Sphinx, a documentation generator that converts reStructuredText (or MyST Markdown) into various output formats, primarily HTML.

### Configuration

The main configuration for the Sphinx build process is located in the file `api_reference/source/conf.py`. Key configurations include:

- **Project Information:** Defines the project title as `"Phoenix Python Reference"`, copyright, and author metadata [api_reference/source/conf.py:73-75]().
- **Installed Extensions:**  
  - `sphinx.ext.autodoc`: Automatically extracts docstrings from Python code to generate documentation [api_reference/source/conf.py:82-82]().
  - `sphinx.ext.autosummary`: Creates summary tables for documented modules and classes [api_reference/source/conf.py:83-83]().
  - `sphinx.ext.napoleon`: Supports Google and NumPy style docstrings [api_reference/source/conf.py:84-84]().
  - `myst_parser`: Enables authoring docs in MyST Markdown syntax [api_reference/source/conf.py:85-85]().
  - `sphinx_design`: Allows advanced layout and design elements [api_reference/source/conf.py:86-86]().
- **Python Path Setup for Autodoc:**  
  The system path (`sys.path`) is extended to include the root source directories for the various Phoenix Python packages—`phoenix`, `phoenix-client`, `phoenix-evals`, and `phoenix-otel`—enabling autodoc to discover all relevant modules for documentation extraction [api_reference/source/conf.py:17-21]().
- **Autodoc Options:** Controls autodoc behavior, such as including all members, excluding private members, disabling type hints in signatures, and preserving default argument values [api_reference/source/conf.py:117-130]().
- **HTML Theme and Assets:** Utilizes the `pydata_sphinx_theme` for a modern HTML look, includes custom CSS and JavaScript files for styling and enhancements, and configures theme options such as the version switcher and navigation [api_reference/source/conf.py:157-205]().

### Cleaning Doc Output

A custom function `clean_doc_output(app, docname, source)` is connected to the Sphinx `source-read` event [api_reference/source/conf.py:68-68](). This function processes the generated `.rst` files to:

- Remove unwanted text outside of `automodule` directive blocks [api_reference/source/conf.py:37-41]().
- Filter out headers like "Submodules", and clean up package/module labels [api_reference/source/conf.py:51-58]().
- Preserve indentation and formatting within the documented modules [api_reference/source/conf.py:60-62]().

This step is essential for producing tidy, focused API documentation pages without extraneous information added by default from autodoc.

---

### Diagram: Sphinx Documentation Generation Workflow

This diagram maps the natural language concept of "Documentation Generation" to specific code entities and files involved in the Phoenix Sphinx API reference generation process.

```mermaid
graph TD
    "Python_Source_Code"["Python Source Code"] --> "Docstrings"["Docstrings"]
    "Docstrings" --> "conf_py"["api_reference/source/conf.py"]
    "conf_py" --> "Sphinx_Build"["Sphinx Build Process"]
    
    subgraph "Python_Packages"["Python Packages"]
        "phoenix"["src/phoenix"]
        "phoenix_client"["packages/phoenix-client/src/phoenix"]
        "phoenix_evals"["packages/phoenix-evals/src/phoenix"]
        "phoenix_otel"["packages/phoenix-otel/src/phoenix"]
    end

    "phoenix" --> "Docstrings"
    "phoenix_client" --> "Docstrings"
    "phoenix_evals" --> "Docstrings"
    "phoenix_otel" --> "Docstrings"

    "Sphinx_Build" -- "sphinx.ext.autodoc" --> "RST_Files"["Generated .rst Files"]
    "RST_Files" -- "clean_doc_output()" --> "Clean_RST"["Cleaned .rst Files"]
    "Clean_RST" --> "HTML_Output"["HTML Output"]
    "HTML_Output" --> "RTD"["ReadTheDocs Hosting"]
```
*Title: "Sphinx Documentation Generation Workflow"*  
Sources: [api_reference/source/conf.py:17-21](), [api_reference/source/conf.py:27-63](), [api_reference/source/conf.py:82-86]()

---

## ReadTheDocs Hosting

The resulting Python API reference documentation is hosted on [ReadTheDocs (RTD)](https://readthedocs.org/), which provides automated building, hosting, and versioned access to Phoenix API docs.

### ReadTheDocs Configuration

The `.readthedocs.yaml` file at the repository root configures the RTD build environment:

- Specifies Ubuntu 22.04 as the build OS image [/.readthedocs.yaml:9-9]().  
- Uses Python 3.12 for the build environment [/.readthedocs.yaml:11-11]().  
- Points to the Sphinx configuration file `api_reference/source/conf.py` [/.readthedocs.yaml:19-19]().  
- Installs dependencies listed in `api_reference/requirements.txt` and the Python package itself (`pip install .`) during build [/.readthedocs.yaml:33-37]().  

---

## Versioning Strategy

Phoenix API documentation provided on ReadTheDocs supports multiple versions, reflecting various package releases.

### How Version Matching Works

In `conf.py` the version switcher’s version is determined as follows:

```python
json_url = "https://arize-phoenix.readthedocs.io/en/latest/_static/switcher.json"
version_match = os.environ.get("READTHEDOCS_VERSION")
release = phoenix.__version__

if not version_match or version_match.isdigit() or version_match == "stable":
    version_match = f"v{release}"
```

Explanation:
- The environment variable `READTHEDOCS_VERSION` is set during RTD build and indicates the version tag or branch [api_reference/source/conf.py:145-145]().  
- If `READTHEDOCS_VERSION` is missing, is a digit (PR build), or the string `"stable"`, the version is set to `"v<release>"` based on the active package version in `phoenix.__version__` [api_reference/source/conf.py:151-152]().  
- This version string is used by the `pydata_sphinx_theme` to correctly link and switch between documentation versions on RTD [api_reference/source/conf.py:196-199]().

---

## Maintaining and Regenerating Reference Pages

### Updating Docstrings and Documentation Content

- Docstrings in the Python source code should follow Google or NumPy style conventions for best Sphinx compatibility. The `napoleon` extension parses these styles to render clean API docs [api_reference/source/conf.py:101-103]().  
- When new classes, methods, or modules are added or changed, their docstrings should be updated and committed.

### Sitemap Generation and CI Automation

- The documentation's sitemap is auto-generated using a GitHub Actions workflow (`.github/workflows/generate-sitemap.yml`) combined with a Python script (`scripts/generate_sitemap.py`).  
- The script:
  1. Parses `docs.json` to extract all documentation page URLs from the navigation/footer [scripts/generate_sitemap.py:157-159]().  
  2. Reads existing `sitemap.xml` to preserve prior modification timestamps [scripts/generate_sitemap.py:65-96,180-182]().  
  3. Generates a new `sitemap.xml` with updated timestamps for new pages, maintaining consistency for unchanged URLs [scripts/generate_sitemap.py:99-136]().  
  4. Writes the updated sitemap to the repository root and `docs/phoenix/` directory [scripts/generate_sitemap.py:188-191]().

- The GitHub Actions workflow triggers on pushes to `main` branch for `docs.json` or the sitemap generator script, running the script in an environment with `uv` installed [/.github/workflows/generate-sitemap.yml:1-41]().

---

### Diagram: Sitemap Generation Workflow

This diagram represents the process that ties the CI push event to sitemap generation, linking key scripts and data files involved.

```mermaid
graph TD
    "Push_to_main"["Push to main branch"] --> "Workflow"["GitHub Action: generate-sitemap.yml"]
    "Workflow" --> "uv_run"["uv run scripts/generate_sitemap.py"]
    
    subgraph "Sitemap_Logic"["Sitemap Generation Logic"]
        "extract_pages"["extract_pages()"] -- "Reads" --> "docs_json"["docs.json"]
        "parse_existing"["parse_existing_sitemap()"] -- "Reads" --> "old_xml"["sitemap.xml (Root)"]
        "generate_xml"["generate_sitemap_xml()"]
    end

    "uv_run" --> "extract_pages"
    "uv_run" --> "parse_existing"
    "extract_pages" --> "generate_xml"
    "parse_existing" --> "generate_xml"

    "generate_xml" -- "Writes" --> "new_root_xml"["sitemap.xml (Root)"]
    "generate_xml" -- "Writes" --> "new_docs_xml"["docs/phoenix/sitemap.xml"]
    
    "new_root_xml" --> "PR"["Create Pull Request"]
    "new_docs_xml" --> "PR"
```
*Title: "Sitemap Generation Workflow"*  
Sources: [.github/workflows/generate-sitemap.yml:1-41](), [scripts/generate_sitemap.py:17-43](), [scripts/generate_sitemap.py:65-96](), [scripts/generate_sitemap.py:99-136]()

---

## Mintlify Documentation Site (docs.json-driven)

The Phoenix documentation site is powered by Mintlify, which uses a `docs.json` configuration file to drive navigation, theming, and page structure.

- The `docs.json` file defines site-wide settings such as theme colors, fonts, icons, and interaction settings [docs.json:1-40]().  
- It organizes the documentation into navigation tabs and groups, specifying which markdown or MDX pages to render under each [docs.json:50-104]().  
- This file lives at the root of the docs source and is consumed by the Mintlify platform to generate a consistent, performant documentation experience.

The sitemap generation script leverages `docs.json` to obtain the full list of documentation pages and maintain accurate sitemap files for SEO and indexing [scripts/generate_sitemap.py:151-159]().

---

### Diagram: Natural Language to Code Entity Mapping for Phoenix API Reference Generation

```mermaid
graph LR
    "Natural_Language_Docs_Concepts"["Phoenix API Reference Concepts"]
    "Python_Package_Source"["Python Packages Source"]
    "Sphinx_Autodoc"["Sphinx Extensions (autodoc / autosummary)"]
    "Conf_py"["Sphinx Config (conf.py)"]
    "RST_Files"["Generated .rst Files"]
    "Cleaned_RST"["clean_doc_output()"]
    "HTML_Docs"["HTML API Docs"]
    "RTD"["ReadTheDocs Hosting"]

    "Natural_Language_Docs_Concepts" --> "Sphinx_Autodoc"
    "Python_Package_Source" --> "Sphinx_Autodoc"
    "Sphinx_Autodoc" --> "RST_Files"
    "RST_Files" --> "Cleaned_RST"
    "Cleaned_RST" --> "HTML_Docs"
    "HTML_Docs" --> "RTD"
    "Conf_py" --> "Sphinx_Autodoc"
    "Conf_py" --> "HTML_Docs"
```
*Title: "Logical Flow from Concepts to Python API HTML Docs"*  
Sources: [api_reference/source/conf.py:1-70](), [api_reference/source/conf.py:27-63]()

---

### Diagram: Bridging Mintlify Docs.json Configuration to Sitemap and Doc Pages

```mermaid
graph LR
    "docs_json"["docs.json (Mintlify Config)"]
    "Navigation_Structure"["Navigation & Site Structure"]
    "Themes"["Theme & Styling"]
    "Page_List"["List of Documentation Pages"]
    "Sitemap_Generation_Script"["scripts/generate_sitemap.py"]
    "Sitemap_XML_Root"["sitemap.xml (Root)"]
    "Sitemap_XML_Docs"["docs/phoenix/sitemap.xml"]
    "GitHub_Actions"["GitHub Actions Workflow (.github/workflows/generate-sitemap.yml)"]

    "docs_json" --> "Navigation_Structure"
    "docs_json" --> "Themes"
    "Navigation_Structure" --> "Page_List"
    "Page_List" --> "Sitemap_Generation_Script"
    "Sitemap_Generation_Script" --> "Sitemap_XML_Root"
    "Sitemap_Generation_Script" --> "Sitemap_XML_Docs"
    "GitHub_Actions" --> "Sitemap_Generation_Script"
```
*Title: "Mintlify docs.json to Sitemap Workflow & CI"*  
Sources: [docs.json:50-104](), [scripts/generate_sitemap.py:151-159](), [.github/workflows/generate-sitemap.yml:1-41]()

---

# Summary Table of Key Files for API Reference Documentation

| File/Directory                        | Purpose                                                     |
|-------------------------------------|-------------------------------------------------------------|
| `api_reference/source/conf.py`      | Sphinx configuration for building the API documentation     |
| `api_reference/source/index.md`     | Entry point – top-level index page for the API docs          |
| `api_reference/requirements.txt`    | Dependencies for building the docs on ReadTheDocs            |
| `.readthedocs.yaml`                  | Configures ReadTheDocs environment and build process         |
| `.github/workflows/generate-sitemap.yml` | GitHub Action workflow to generate/update sitemap.xml       |
| `scripts/generate_sitemap.py`       | Script implementing sitemap generation logic                  |
| `docs.json`                         | Mintlify documentation site configuration & navigation       |

Sources:  
[api_reference/source/conf.py:1-210](),  
[.readthedocs.yaml:1-37](),  
[.github/workflows/generate-sitemap.yml:1-41](),  
[scripts/generate_sitemap.py:1-204](),  
[api_reference/source/index.md:10-21](),  
[docs.json:1-74]()

---

# Page: Agent Skills & Plugin Distribution

# Agent Skills & Plugin Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/README.md](.agents/skills/README.md)
- [.agents/skills/create-task/SKILL.md](.agents/skills/create-task/SKILL.md)
- [.agents/skills/gh-stack/SKILL.md](.agents/skills/gh-stack/SKILL.md)
- [.agents/skills/gh-stack/references/commands.md](.agents/skills/gh-stack/references/commands.md)
- [.agents/skills/gh-stack/references/troubleshooting.md](.agents/skills/gh-stack/references/troubleshooting.md)
- [.agents/skills/harbor-exec/SKILL.md](.agents/skills/harbor-exec/SKILL.md)
- [.agents/skills/harbor-exec/references/examples.md](.agents/skills/harbor-exec/references/examples.md)
- [.agents/skills/mintlify/SKILL.md](.agents/skills/mintlify/SKILL.md)
- [.agents/skills/phoenix-frontend/references/components.md](.agents/skills/phoenix-frontend/references/components.md)
- [.agents/skills/phoenix-frontend/references/testing.md](.agents/skills/phoenix-frontend/references/testing.md)
- [.agents/skills/phoenix-github/SKILL.md](.agents/skills/phoenix-github/SKILL.md)
- [.agents/skills/phoenix-github/scripts/_board.py](.agents/skills/phoenix-github/scripts/_board.py)
- [.agents/skills/phoenix-github/scripts/board.json](.agents/skills/phoenix-github/scripts/board.json)
- [.agents/skills/phoenix-github/scripts/health.py](.agents/skills/phoenix-github/scripts/health.py)
- [.agents/skills/phoenix-github/scripts/roadmap.py](.agents/skills/phoenix-github/scripts/roadmap.py)
- [.agents/skills/phoenix-github/scripts/rollover.py](.agents/skills/phoenix-github/scripts/rollover.py)
- [.agents/skills/phoenix-github/scripts/snapshot.sh](.agents/skills/phoenix-github/scripts/snapshot.sh)
- [.agents/skills/phoenix-github/scripts/standup.py](.agents/skills/phoenix-github/scripts/standup.py)
- [.agents/skills/phoenix-llms-txt/SKILL.md](.agents/skills/phoenix-llms-txt/SKILL.md)
- [.agents/skills/phoenix-pr-screenshot/SKILL.md](.agents/skills/phoenix-pr-screenshot/SKILL.md)
- [.agents/skills/rewardkit/SKILL.md](.agents/skills/rewardkit/SKILL.md)
- [.claude/settings.json](.claude/settings.json)
- [.cursor-plugin/README.md](.cursor-plugin/README.md)
- [.cursor-plugin/logo.svg](.cursor-plugin/logo.svg)
- [.cursor-plugin/marketplace.json](.cursor-plugin/marketplace.json)
- [.cursor-plugin/mcp.json](.cursor-plugin/mcp.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [.cursor/rules/typescript-packages/RULE.md](.cursor/rules/typescript-packages/RULE.md)
- [.git-blame-ignore-revs](.git-blame-ignore-revs)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/factory-sync.yml](.github/workflows/factory-sync.yml)
- [.oxfmtrc.jsonc](.oxfmtrc.jsonc)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [REVIEW.md](REVIEW.md)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/datasets/download-dataset-examples-as-jsonl-file.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/datasets/download-dataset-examples-as-jsonl-file.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/prompts/delete-a-prompt.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/prompts/delete-a-prompt.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/prompts/delete-a-tag-from-a-prompt-version.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/prompts/delete-a-tag-from-a-prompt-version.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/sessions/bulk-delete-sessions.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/sessions/bulk-delete-sessions.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/sessions/create-a-session-note.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/sessions/create-a-session-note.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/sessions/delete-a-session-by-identifier.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/sessions/delete-a-session-by-identifier.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/traces/create-a-trace-note.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/traces/create-a-trace-note.mdx)
- [docs/phoenix/sdk-api-reference/rest-api/api-reference/traces/list-traces-for-a-project.mdx](docs/phoenix/sdk-api-reference/rest-api/api-reference/traces/list-traces-for-a-project.mdx)
- [factory/.gitignore](factory/.gitignore)
- [factory/agents/bug-fixer.md](factory/agents/bug-fixer.md)
- [factory/agents/bug-reproducer.md](factory/agents/bug-reproducer.md)
- [factory/agents/docs-reviewer.md](factory/agents/docs-reviewer.md)
- [factory/agents/docs-writer.md](factory/agents/docs-writer.md)
- [factory/agents/feature-analyst.md](factory/agents/feature-analyst.md)
- [factory/agents/feature-builder.md](factory/agents/feature-builder.md)
- [factory/agents/frontend-reviewer.md](factory/agents/frontend-reviewer.md)
- [factory/agents/packages-reviewer.md](factory/agents/packages-reviewer.md)
- [factory/agents/pr-finisher.md](factory/agents/pr-finisher.md)
- [factory/agents/security-reviewer.md](factory/agents/security-reviewer.md)
- [factory/agents/server-reviewer.md](factory/agents/server-reviewer.md)
- [factory/assessment.md](factory/assessment.md)
- [factory/rubrics/bug.md](factory/rubrics/bug.md)
- [factory/rubrics/docs.md](factory/rubrics/docs.md)
- [factory/rubrics/feature.md](factory/rubrics/feature.md)
- [skills-lock.json](skills-lock.json)

</details>



This page documents the subsystem responsible for packaging, locking, configuring, and distributing AI coding assistant skills and plugins within the Phoenix codebase. It covers the `.agents/skills` library structure, assistant configuration directories (`.claude`, `.cursor`, `.codex`), the dependency locking mechanism in `skills-lock.json`, and the plugin packaging framework that prepares Phoenix skills for external marketplaces like Claude Code and Codex.

---

## 1. The `.agents/skills` Library & Architecture

The `.agents/skills` directory contains modular capabilities (skills) used by AI coding agents when operating within the Phoenix workspace. Each skill is self-contained within its own subdirectory, featuring a primary `SKILL.md` instruction file and an optional reference directory containing deep-dive documentation.

A skill is defined by YAML frontmatter followed by structured Markdown instructions [.agents/skills/mintlify/SKILL.md:1-6](). The frontmatter specifies metadata such as `name`, `description`, user-invocation flags, and internal visibility flags [.agents/skills/phoenix-pr-screenshot/SKILL.md:1-7]().

```mermaid
Title: "AgentsSkillsLibraryStructure"

[AgentsSkillsDir] --> [MintlifySkill]
[AgentsSkillsDir] --> [PhoenixFrontendSkill]
[AgentsSkillsDir] --> [PhoenixGithubSkill]
[AgentsSkillsDir] --> [PhoenixPrScreenshotSkill]

[MintlifySkill] --> [SKILLMdMintlify]
[PhoenixFrontendSkill] --> [SKILLMdFrontend]
[PhoenixGithubSkill] --> [SKILLMdGithub]
[PhoenixPrScreenshotSkill] --> [SKILLMdScreenshot]
```

Skills interact directly with repository code entities, build pipelines, and automation tools. For instance, documentation and publishing workflows are managed by dedicated skill definitions [.agents/skills/mintlify/SKILL.md:1-10](), while automation skills execute workflows against backend static servers and issue trackers.

Sources: [.agents/skills/mintlify/SKILL.md:1-10](), [.agents/skills/phoenix-pr-screenshot/SKILL.md:1-7]()

---

## 2. Skill Versioning & Locking (`skills-lock.json`)

External and shared vendor skills (such as those from Harbor, Daytona, or GitHub) are pinned and verified via `skills-lock.json` in the repository root [skills-lock.json:1-54](). This lockfile ensures deterministic execution and integrity validation for all third-party agent capabilities.

```json
{
  "version": 2,
  "skills": {
    "create-task": {
      "source": "harbor-framework/harbor",
      "sourceType": "github",
      "skillPath": "skills/create-task/SKILL.md",
      "computedHash": "e80a865b0f17943e5bad6f783a745d32094114392eba75c4b837b6f936acb4e3",
      "commit": "ec6aeab7fe0eb51df52b4e72c524daf5ea9cc5f4"
    }
  }
}
```

Each locked skill entry defines:
- `source`: The upstream repository or origin URL [skills-lock.json:1-6]().
- `sourceType`: The distribution mechanism (`github`, `well-known`, etc.) [skills-lock.json:1-6]().
- `skillPath`: The path to the skill definition file within the source repository [skills-lock.json:1-7]().
- `computedHash`: A cryptographic SHA-256 hash guaranteeing that the fetched skill content has not been tampered with [skills-lock.json:1-8]().
- `commit`: The specific upstream commit SHA locked for reproducibility [skills-lock.json:1-9]().

Sources: [skills-lock.json:1-54]()

---

## 3. Assistant Environment Configurations (`.claude`, `.cursor`, `.codex`)

Phoenix integrates tightly with AI development environments through configuration files stored in hidden configuration directories at the repository root. The primary control center for Claude Code integration resides in `.claude/settings.json` [.claude/settings.json:1-39](). Cursor-specific packaging metadata, plugin manifests, and Model Context Protocol configurations are housed under `.cursor-plugin/`.

### Post-Tool-Use Hook Automation

The `.claude/settings.json` configuration establishes event-driven hooks that execute formatting, linting, migration validation, and asset compilation automatically after an agent writes or modifies code [.claude/settings.json:5-33]().

```mermaid
Title: "AgentHookExecutionPipeline"

[AgentWriteOrEdit] --> [PostToolUseMatcher]
[PostToolUseMatcher] --> [RuffFormatCheckPy]
[PostToolUseMatcher] --> [MakeSchemaDdlPy]
[PostToolUseMatcher] --> [UvSyncPyproject]
[PostToolUseMatcher] --> [PnpmBuildOpenApi]

[RuffFormatCheckPy] -->|Executes| [UvToolRunRuffFormat]
[MakeSchemaDdlPy] -->|Executes| [MakeSchemaDdl]
[UvSyncPyproject] -->|Executes| [UvSync]
[PnpmBuildOpenApi] -->|Executes| [PnpmInstallAndBuild]
```

- **Python Formatting & Linting**: Automatically invokes `ruff format` and `ruff check --fix` on modified `.py` files [.claude/settings.json:10-17]().
- **Database Schema DDL**: Triggers `make schema-ddl` whenever migrations under `src/phoenix/db/migrations/versions` are altered [.claude/settings.json:18-21]().
- **Dependency Syncing**: Runs `uv sync` when `pyproject.toml` or `uv.lock` changes [.claude/settings.json:22-25]().
- **OpenAPI & Frontend Build**: Triggers `pnpm i` and `pnpm build` in the `js/` directory when `schemas/openapi.json` is updated [.claude/settings.json:26-29]().
- **Language Server Plugins**: Enables official Language Server Protocol plugins (`typescript-lsp@claude-plugins-official` and `pyright-lsp@claude-plugins-official`) for semantic analysis [.claude/settings.json:34-37]().

Sources: [.claude/settings.json:1-39]()

---

## 4. Plugin Packaging & Distribution

Phoenix skills and assistant connectors are packaged into distributable bundles destined for AI marketplaces (such as the Claude Code and Codex plugin registries, alongside Cursor plugin metadata under `.cursor-plugin/`). Packaging isolates core observability logic from assistant-specific harness code.

```mermaid
Title: "PluginPackagingDataFlow"

[PhoenixCoreSource] -->|Extracts| [AgentsSkillsLibrary]
[AgentsSkillsLibrary] -->|Packages| [CursorPluginDirectory]
[CursorPluginDirectory] -->|Publishes| [ClaudeMarketplace]
[CursorPluginDirectory] -->|Publishes| [CodexMarketplace]
```

During distribution packaging, skill files from `.agents/skills/` are compiled alongside manifest configurations, establishing proper licensing, version tags, and entrypoint definitions.

Sources: [.agents/skills/mintlify/SKILL.md:1-6](), [.claude/settings.json:1-39]()

---

## 5. Agent Workflow Automation & Tooling

Agent skills frequently rely on companion CLI scripts embedded within their subdirectories. For example, GitHub maintenance workflows leverage helper scripts to audit issue boards, manage sprint rollovers, and generate status reports.

Similarly, verification skills like `phoenix-pr-screenshot` execute complex integration lifecycles involving backend startup, temporary working directory isolation, browser automation, and GitHub PR media attachment (`gh pr edit --attach`) [.agents/skills/phoenix-pr-screenshot/SKILL.md:11-75]().

```mermaid
Title: "PRScreenshotWorkflowExecution"

[PhoenixPrScreenshotSkill] -->|Builds| [PnpmRunBuild]
[PnpmRunBuild] -->|StartsServer| [UvRunPhoenixServe]
[UvRunPhoenixServe] -->|Captures| [BrowserScreenshot]
[BrowserScreenshot] -->|Uploads| [GhPrEditAttach]
```

Sources: [.agents/skills/phoenix-pr-screenshot/SKILL.md:11-75]()

---

# Page: Factory: Agentic PR Automation

# Factory: Agentic PR Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/phoenix-frontend/references/components.md](.agents/skills/phoenix-frontend/references/components.md)
- [.agents/skills/phoenix-frontend/references/testing.md](.agents/skills/phoenix-frontend/references/testing.md)
- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.github/workflows/factory-cla-check.yml](.github/workflows/factory-cla-check.yml)
- [.github/workflows/factory-cloud-log-scan.yml](.github/workflows/factory-cloud-log-scan.yml)
- [.github/workflows/factory-dispatch.yml](.github/workflows/factory-dispatch.yml)
- [.github/workflows/factory-finish.yml](.github/workflows/factory-finish.yml)
- [.github/workflows/factory-guard.yml](.github/workflows/factory-guard.yml)
- [.github/workflows/factory-log-scan.yml](.github/workflows/factory-log-scan.yml)
- [.github/workflows/factory-review.yml](.github/workflows/factory-review.yml)
- [.github/workflows/factory-sync.yml](.github/workflows/factory-sync.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [REVIEW.md](REVIEW.md)
- [factory/.gitignore](factory/.gitignore)
- [factory/README.md](factory/README.md)
- [factory/agents/bug-fixer.md](factory/agents/bug-fixer.md)
- [factory/agents/bug-reproducer.md](factory/agents/bug-reproducer.md)
- [factory/agents/docs-reviewer.md](factory/agents/docs-reviewer.md)
- [factory/agents/docs-writer.md](factory/agents/docs-writer.md)
- [factory/agents/feature-analyst.md](factory/agents/feature-analyst.md)
- [factory/agents/feature-builder.md](factory/agents/feature-builder.md)
- [factory/agents/frontend-reviewer.md](factory/agents/frontend-reviewer.md)
- [factory/agents/packages-reviewer.md](factory/agents/packages-reviewer.md)
- [factory/agents/pr-finisher.md](factory/agents/pr-finisher.md)
- [factory/agents/pr-reviewer.md](factory/agents/pr-reviewer.md)
- [factory/agents/security-reviewer.md](factory/agents/security-reviewer.md)
- [factory/agents/server-reviewer.md](factory/agents/server-reviewer.md)
- [factory/assessment.md](factory/assessment.md)
- [factory/cla_check.py](factory/cla_check.py)
- [factory/dispatch.py](factory/dispatch.py)
- [factory/finish.py](factory/finish.py)
- [factory/github_app.py](factory/github_app.py)
- [factory/log_scan.py](factory/log_scan.py)
- [factory/review.py](factory/review.py)
- [factory/rubrics/bug.md](factory/rubrics/bug.md)
- [factory/rubrics/docs.md](factory/rubrics/docs.md)
- [factory/rubrics/feature.md](factory/rubrics/feature.md)
- [factory/rubrics/finish.md](factory/rubrics/finish.md)
- [factory/vaults/github.yaml](factory/vaults/github.yaml)

</details>



## Purpose and Scope
The Phoenix Factory is an automated, agent-driven engineering subsystem residing in `factory/` that manages issue triage, bug fixing, feature building, pull request code reviews, log scanning, and state synchronization. Powered by Claude Managed Agents, the factory takes triaged issues through a closed-loop sandbox environment, executing acceptance tests, generating patches, handling automated code reviews, and steering pull requests until they are ready for human review.

Sources: `factory/README.md:1-8` [factory/README.md:1-8]()

---

## 1. Architecture & System Overview

The factory architecture spans three primary orchestration planes:
1. **GitHub**: Houses issues, pull requests, required CI checks (`factory-guard.yml`), and automated PR reviews.
2. **GitHub Actions**: Acts as the workflow control plane (`dispatch.py`, `review.py`, `log_scan.py`) [factory/dispatch.py:8-16] [factory/review.py:8-17] [factory/log_scan.py:1-434].
3. **Claude Managed Agents**: Executes sandboxed code modifications, utilizing lane coordinators (bug-fixer, feature-builder, docs-writer) and specialized subagents (bug-reproducer, feature-analyst, area reviewers) sharing a mounted workspace [factory/README.md:28-36].

```mermaid
flowchart TB
  subgraph NaturalLanguageSpace ["Natural Language Space"]
    Issue[""TriagedIssue""]
    PR[""PullRequest""]
    Maintainer[""HumanMaintainer""]
  end

  subgraph CodeEntitySpace ["Code Entity Space"]
    DispatchScript[""dispatch.py:start() & watch()""]
    ReviewScript[""review.py:start() & watch()""]
    LogScanScript[""log_scan.py:TriageSource""]
    LaneCoordinator[""phoenix-bug-fixer / phoenix-feature-builder""]
    SubAgents[""phoenix-bug-reproducer / phoenix-feature-analyst""]
  end

  Maintainer -->|"Labels issue 'factory'"| Issue
  Issue -->|"Triggers workflow"| DispatchScript
  DispatchScript -->|"Spawns session"| LaneCoordinator
  LaneCoordinator -->|"Delegates verification"| SubAgents
  PR -->|"Triggers review"| ReviewScript
  ReviewScript -->|"Invokes agent"| ReviewerAgent[""phoenix-pr-reviewer""]
```

Sources: `factory/README.md:9-56` [factory/README.md:9-56](), `factory/dispatch.py:8-16` [factory/dispatch.py:8-16](), `factory/review.py:8-17` [factory/review.py:8-17]()

---

## 2. Pipeline Scripts & Control Plane

The control plane consists of standalone Python scripts executed inside GitHub Actions workflows. These scripts authenticate via GitHub App tokens, manage Managed Agents sessions via the Anthropic API, and monitor code lifecycles.

### `dispatch.py`: Issue Dispatch and Feedback Loops
`dispatch.py` governs issue admission, lane routing, session creation, and feedback orchestration.
- **Admission Criteria**: Checks whether the requester has write access (`STARTING_PERMISSIONS`), verifies the issue is open, unassigned, typed, not labeled `needs information` or `size:L`, and has no open PR [factory/dispatch.py:59-67].
- **Lane Routing**: Automatically infers the lane (`bug`, `feature`, or `docs`) from issue labels (`bug`, `enhancement`, `documentation`) [factory/dispatch.py:43-48].
- **Feedback Loop**: Implements up to `MAX_FEEDBACK_ROUNDS = 3` iterations, feeding failing CI job logs or automated review findings back into the agent session [factory/dispatch.py:70-89].

```mermaid
sequenceDiagram
    participant GH as "GitHub"
    participant DP as "dispatch.py"
    participant AG as "LaneCoordinatorAgent"
    participant GR as "OutcomeGrader"

    GH->>DP: "Issue labeled 'factory'"
    DP->>DP: "Validate permissions & issue state"
    alt Admitted
        DP->>AG: "Create Managed Agents session"
        AG->>GH: "Push branch & open draft PR"
        DP->>GH: "Wait for required CI checks"
        loop "Up to 3 feedback rounds"
            alt CI Fails
                DP->>AG: "Send failed job logs"
            else CI Passes
                DP->>GH: "Mark PR ready for review"
            end
        end
        DP->>GR: "Evaluate lane rubric"
    else Not Admitted
        DP->>GH: "Remove label & comment reason"
    end
```

### `review.py`: Pull Request Review Pipeline
`review.py` manages the PR code review workflow. It verifies that the PR is open and initiated by an authorized user, then instantiates a Managed Agents session running the `pr-reviewer` agent [factory/review.py:10-16].
- **Verdict Parsing**: Scans review outputs using `VERDICT_PATTERN` to extract verdicts (`Approve`, `Request changes`, `Close`) [factory/review.py:108-111].
- **Verdict Labels**: Automatically applies GitHub labels (`factory-approved`, `factory-request-changes`, `factory-close`) corresponding to the review verdict [factory/review.py:92-105].

### `log_scan.py`: Automated Log Triage
`log_scan.py` runs on a scheduled cron job to triage server errors from production environments:
- **Railway Triage**: Queries Grafana Loki logs using custom LogQL queries via `GrafanaClient` (`LokiErrors`) [factory/log_scan.py:80-150].
- **Phoenix Cloud Triage**: Queries Datadog log analytics aggregations (`DatadogErrors`) [factory/log_scan.py:152-194].
- Automatically opens or updates GitHub issues with the `railway-dev` or `phoenix-cloud` labels [factory/log_scan.py:37-41].

Sources: `factory/dispatch.py:1-125` [factory/dispatch.py:1-125](), `factory/review.py:8-112` [factory/review.py:8-112](), `factory/log_scan.py:35-194` [factory/log_scan.py:35-194]()

---

## 3. Agent Roles & Multi-Agent Topologies

Factory agents are defined in markdown files within `factory/agents/`. Each agent specifies its model configuration (`claude-opus-5-5`), permitted MCP servers (GitHub, Grafana, Datadog), toolsets, and multi-agent subagent definitions.

### Lane Coordinators
- **`bug-fixer.md` (`phoenix-bug-fixer`)**: Leads a bug report from reproduction to draft PR. Coordinates with `phoenix-bug-reproducer` and area reviewers [factory/agents/bug-fixer.md:1-43].
- **`feature-builder.md` (`phoenix-feature-builder`)**: Leads feature implementation through analysis, sliced implementation, and review. Coordinates with `phoenix-feature-analyst` and area reviewers [factory/agents/feature-builder.md:1-35].
- **`docs-writer.md` (`phoenix-docs-writer`)**: Handles documentation updates and Mintlify navigation indexing.

### Reviewers & Subagents
- **`pr-reviewer.md` (`phoenix-pr-reviewer`)**: Reviews external or internal pull requests by checking out head commits, running test suites, and orchestrating area reviewers [factory/agents/pr-reviewer.md:1-36].
- **`bug-reproducer.md` (`phoenix-bug-reproducer`)**: Writes failing unit tests and acceptance tests against running servers prior to code fixes, verifying fixes post-implementation [factory/README.md:103-104].
- **`feature-analyst.md` (`phoenix-feature-analyst`)**: Analyzes feature requests, writes pre-implementation acceptance tests, and validates post-implementation behavior [factory/README.md:105-106].
- **Area Reviewers**: Specialized reviewers covering distinct codebase domains:
  - `server-reviewer.md`: Server architecture (`src/phoenix/server/`, `src/phoenix/db/`, GraphQL, REST, SQLAlchemy) [factory/agents/bug-fixer.md:55].
  - `frontend-reviewer.md`: React and Relay UI (`js/app/`) [factory/agents/bug-fixer.md:56].
  - `packages-reviewer.md`: Python and TypeScript shared packages (`packages/`, `js/packages/`) [factory/agents/bug-fixer.md:57-58].
  - `docs-reviewer.md`: Documentation and LLM indexes (`docs/`) [factory/agents/bug-fixer.md:59].
  - `security-reviewer.md`: Security analysis across all modified paths [factory/agents/pr-reviewer.md:53].

Sources: `factory/agents/bug-fixer.md:1-43` [factory/agents/bug-fixer.md:1-43](), `factory/agents/feature-builder.md:1-35` [factory/agents/feature-builder.md:1-35](), `factory/agents/pr-reviewer.md:1-36` [factory/agents/pr-reviewer.md:1-36](), `factory/README.md:103-106` [factory/README.md:103-106]()

---

## 4. GitHub Actions Workflows

The factory integrates with GitHub Actions via specialized workflow files located in `.github/workflows/`:

| Workflow File | Trigger | Purpose |
|---|---|---|
| `factory-dispatch.yml` | `issues: [labeled]`, `workflow_dispatch` | Validates issue admission, starts `dispatch.py`, and monitors the Managed Agents session [.github/workflows/factory-dispatch.yml:1-51]. |
| `factory-review.yml` | `pull_request: [labeled]` (with `factory-review`), `workflow_dispatch` | Invokes `review.py` to evaluate target pull requests via `phoenix-pr-reviewer`. |
| `factory-log-scan.yml` | Cron (`0 9 * * *`), `workflow_dispatch` | Executes `log_scan.py` to check server error logs and triage failures into issues [.github/workflows/factory-log-scan.yml:1-22]. |
| `factory-guard.yml` | Pull requests | Ensures factory pull requests do not illegally tamper with workflow or automation files. |
| `factory-sync.yml` | Push to `main` | Synchronizes agent, environment, and vault IDs via `ant apply` onto the `factory-state` branch [factory/README.md:3]. |

Sources: `factory/README.md:20-26` [factory/README.md:20-26](), `.github/workflows/factory-dispatch.yml:1-51` [.github/workflows/factory-dispatch.yml:1-51](), `.github/workflows/factory-log-scan.yml:1-22` [.github/workflows/factory-log-scan.yml:1-22]()

---

## 5. Rubrics & Outcome Grading

Every factory session is evaluated against strict rubrics stored under `factory/rubrics/`:
- **`lane.md`**: Defines baseline outcome expectations for managed agent sessions.
- **`bug.md` / `feature.md` / `docs.md`**: Specific grading criteria for bug fixes (reproduction test validity, minimal diff), features (acceptance test verification, seed scripts), and documentation updates.
- **`finish.md`**: Guidelines for finalizing and merging pull requests.

Sources: `factory/README.md:34` [factory/README.md:34]()

---

## 6. Vaults & State Synchronization

The factory environment relies on secure credential vaults and state lock files:
- **`claude-lock.json`**: Stored on the `factory-state` branch, recording environment IDs, agent IDs, and vault identifiers [factory/README.md:3].
- **Vault Configurations (`factory/vaults/`)**: Define secure integrations for GitHub (`github.yaml`), Grafana (`grafana.yaml`), and Datadog (`datadog.yaml`) [factory/dispatch.py:33-36]. These are synchronized with Claude Managed Agents using `ant apply` [factory/README.md:3].

Sources: `factory/README.md:3-8` [factory/README.md:3-8](), `factory/dispatch.py:31-36` [factory/dispatch.py:31-36]()

---

# Page: Examples, Tutorials & Benchmarks

# Examples, Tutorials & Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/phoenix/cookbook/evaluation/session-level-evaluation.mdx](docs/phoenix/cookbook/evaluation/session-level-evaluation.mdx)
- [docs/phoenix/cookbook/evaluation/trace-level-evaluation.mdx](docs/phoenix/cookbook/evaluation/trace-level-evaluation.mdx)
- [docs/phoenix/evaluation/concepts-evals/decision-models-as-a-judge.mdx](docs/phoenix/evaluation/concepts-evals/decision-models-as-a-judge.mdx)
- [docs/phoenix/evaluation/pre-built-metrics/retrieval-relevance.mdx](docs/phoenix/evaluation/pre-built-metrics/retrieval-relevance.mdx)
- [js/packages/phoenix-evals/src/llm/createRetrievalRelevanceEvaluator.ts](js/packages/phoenix-evals/src/llm/createRetrievalRelevanceEvaluator.ts)
- [packages/phoenix-evals/src/phoenix/evals/metrics/retrieval_relevance.py](packages/phoenix-evals/src/phoenix/evals/metrics/retrieval_relevance.py)
- [tutorials/evals/_run_evals_quickstart.py](tutorials/evals/_run_evals_quickstart.py)
- [tutorials/evals/evals_quickstart.ipynb](tutorials/evals/evals_quickstart.ipynb)
- [tutorials/evals/evaluate_agent.ipynb](tutorials/evals/evaluate_agent.ipynb)
- [tutorials/evals/optimizing_llm_as_a_judge_prompts.ipynb](tutorials/evals/optimizing_llm_as_a_judge_prompts.ipynb)
- [tutorials/evals/session_level_evals.ipynb](tutorials/evals/session_level_evals.ipynb)
- [tutorials/evals/trace_level_evals.ipynb](tutorials/evals/trace_level_evals.ipynb)
- [tutorials/llm_ops_overview.ipynb](tutorials/llm_ops_overview.ipynb)

</details>



This page provides an overview of the educational material, interactive walkthroughs, runnable demo applications, and evaluation benchmark suites shipped with the Phoenix repository. These resources are designed to help developers quickly understand how to integrate OpenTelemetry tracing, run LLM-as-a-Judge evaluations, construct multi-turn agent workflows, and execute experiments across both Python and TypeScript ecosystems.

For deep technical details, implementation specifics, and step-by-step guides, refer to the child pages:
- Python notebooks and agent applications: [Python Notebooks & Example Agents](#7.1)
- TypeScript examples and benchmarking tools: [TypeScript Example Apps & Benchmarks](#7.2)
- Documentation architecture and Mintlify site guides: [Documentation Site & Guides](#7.3)

---

## 7.1 Python Notebooks & Example Agents

The Phoenix repository includes an extensive collection of Jupyter notebooks (`tutorials/`) and full-stack runnable agent applications (`examples/`). These materials cover fundamental LLMOps workflows, including automatic OpenTelemetry instrumentation via `phoenix.otel` (`tutorials/llm_ops_overview.ipynb:100-103`), trace-level and session-level evaluations using `arize-phoenix-evals` (`tutorials/evals/trace_level_evals.ipynb:67-68`, `tutorials/evals/session_level_evals.ipynb:84-85`), synthetic dataset generation, and multi-agent orchestration frameworks.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Interactive LLMOps Walkthroughs"] --> B["Trace & Session Evaluations"]
        A --> C["Runnable Code Generation Agent"]
        A --> D["Computer Use & RAG Agents"]
    end
    subgraph "Code Entity Space"
        B --> E["tutorials/llm_ops_overview.ipynb"]
        B --> F["tutorials/evals/trace_level_evals.ipynb"]
        B --> G["tutorials/evals/session_level_evals.ipynb"]
        C --> H["examples/code_gen_agent/app.py"]
        D --> I["examples/rag_agent/agent.py"]
    end
    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
    style G fill:none,stroke:none
    style H fill:none,stroke:none
    style I fill:none,stroke:none
```

For complete details on configuring notebooks, setting up OpenInference instrumentors, and running reference agent architectures such as `code_gen_agent`, `rag_agent`, and `computer_use_agent`, see [Python Notebooks & Example Agents](#7.1).

Sources:
- `tutorials/llm_ops_overview.ipynb:1-50` [tutorials/llm_ops_overview.ipynb:1-50]()
- `tutorials/evals/trace_level_evals.ipynb:1-45` [tutorials/evals/trace_level_evals.ipynb:1-45]()
- `tutorials/evals/session_level_evals.ipynb:1-68` [tutorials/evals/session_level_evals.ipynb:1-68]()

---

## 7.2 TypeScript Example Apps & Benchmarks

In addition to Python tooling, Phoenix provides TypeScript and JavaScript demonstration applications, client integrations, and evaluation benchmark suites (`js/examples/` and `js/benchmarks/`). These resources demonstrate how to capture traces from Vercel AI SDK and Mastra applications, interact with the Phoenix GraphQL/REST APIs using strongly-typed TypeScript clients, and measure agent performance against standardized evaluation benchmarks such as `createRetrievalRelevanceEvaluator` [js/packages/phoenix-evals/src/llm/createRetrievalRelevanceEvaluator.ts:64-84] and benchmark packages.

```mermaid
graph TD
    subgraph "Natural Language Space"
        U["TypeScript Agent Demos"] --> V["Vercel AI SDK Integration"]
        U --> W["Evaluation Benchmarks & Runner"]
    end
    subgraph "Code Entity Space"
        V --> X["js/examples/vercel-ai-sdk/"]
        W --> Y["js/benchmarks/evals-benchmarks/"]
    end
    style U fill:none,stroke:none
    style V fill:none,stroke:none
    style W fill:none,stroke:none
    style X fill:none,stroke:none
    style Y fill:none,stroke:none
```

For comprehensive documentation on TypeScript example apps, Vercel AI SDK converters, experiment runners, and evaluation benchmark suites, see [TypeScript Example Apps & Benchmarks](#7.2).

Sources:
- `js/packages/phoenix-evals/src/llm/createRetrievalRelevanceEvaluator.ts:64-84` [js/packages/phoenix-evals/src/llm/createRetrievalRelevanceEvaluator.ts:64-84]()

---

## 7.3 Documentation Site & Guides

The `docs/` directory houses the Mintlify-based documentation site organization, covering getting started guides, integration cookbooks, release notes, self-hosting configurations, and SDK API references [docs/phoenix/evaluation/pre-built-metrics/retrieval-relevance.mdx:1-25] and session-level evaluation cookbooks [docs/phoenix/cookbook/evaluation/session-level-evaluation.mdx:1-30]. Contributions to documentation are structured around Markdown (`.mdx`) files and configuration mappings in `docs.json`.

For details on site architecture, guide organization, and contribution guidelines, see [Documentation Site & Guides](#7.3).

Sources:
- `docs/phoenix/evaluation/pre-built-metrics/retrieval-relevance.mdx:1-25` [docs/phoenix/evaluation/pre-built-metrics/retrieval-relevance.mdx:1-25]()
- `docs/phoenix/cookbook/evaluation/session-level-evaluation.mdx:1-30` [docs/phoenix/cookbook/evaluation/session-level-evaluation.mdx:1-30]()

---

# Page: Python Notebooks & Example Agents

# Python Notebooks & Example Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/phoenix/cookbook/evaluation/session-level-evaluation.mdx](docs/phoenix/cookbook/evaluation/session-level-evaluation.mdx)
- [docs/phoenix/cookbook/evaluation/trace-level-evaluation.mdx](docs/phoenix/cookbook/evaluation/trace-level-evaluation.mdx)
- [docs/phoenix/evaluation/concepts-evals/decision-models-as-a-judge.mdx](docs/phoenix/evaluation/concepts-evals/decision-models-as-a-judge.mdx)
- [docs/phoenix/evaluation/pre-built-metrics/retrieval-relevance.mdx](docs/phoenix/evaluation/pre-built-metrics/retrieval-relevance.mdx)
- [docs/phoenix/integrations/python/langchain.mdx](docs/phoenix/integrations/python/langchain.mdx)
- [examples/agent_framework_comparison/requirements.txt](examples/agent_framework_comparison/requirements.txt)
- [examples/code_gen_agent/.gitignore](examples/code_gen_agent/.gitignore)
- [examples/code_gen_agent/.gitkeep](examples/code_gen_agent/.gitkeep)
- [examples/code_gen_agent/README.md](examples/code_gen_agent/README.md)
- [examples/code_gen_agent/agent.py](examples/code_gen_agent/agent.py)
- [examples/code_gen_agent/app.py](examples/code_gen_agent/app.py)
- [examples/code_gen_agent/requirements.txt](examples/code_gen_agent/requirements.txt)
- [examples/code_gen_agent/tools.py](examples/code_gen_agent/tools.py)
- [examples/computer_use_agent/Dockerfile](examples/computer_use_agent/Dockerfile)
- [examples/computer_use_agent/README.md](examples/computer_use_agent/README.md)
- [examples/computer_use_agent/agent.py](examples/computer_use_agent/agent.py)
- [examples/computer_use_agent/app.py](examples/computer_use_agent/app.py)
- [examples/computer_use_agent/image/.config/tint2/applications/firefox-custom.desktop](examples/computer_use_agent/image/.config/tint2/applications/firefox-custom.desktop)
- [examples/computer_use_agent/requirements.txt](examples/computer_use_agent/requirements.txt)
- [examples/computer_use_agent/tools/bash.py](examples/computer_use_agent/tools/bash.py)
- [examples/computer_use_agent/tools/computer.py](examples/computer_use_agent/tools/computer.py)
- [examples/computer_use_agent/tools/edit.py](examples/computer_use_agent/tools/edit.py)
- [examples/cron-evals/requirements.txt](examples/cron-evals/requirements.txt)
- [examples/rag_agent/agent.py](examples/rag_agent/agent.py)
- [examples/rag_agent/app.py](examples/rag_agent/app.py)
- [examples/rag_agent/requirements.txt](examples/rag_agent/requirements.txt)
- [js/packages/phoenix-evals/src/llm/createRetrievalRelevanceEvaluator.ts](js/packages/phoenix-evals/src/llm/createRetrievalRelevanceEvaluator.ts)
- [packages/phoenix-evals/src/phoenix/evals/metrics/retrieval_relevance.py](packages/phoenix-evals/src/phoenix/evals/metrics/retrieval_relevance.py)
- [tutorials/agents/langgraph/langgraph_evaluator.ipynb](tutorials/agents/langgraph/langgraph_evaluator.ipynb)
- [tutorials/agents/langgraph/langgraph_orchestrator.ipynb](tutorials/agents/langgraph/langgraph_orchestrator.ipynb)
- [tutorials/agents/langgraph/langgraph_parallel.ipynb](tutorials/agents/langgraph/langgraph_parallel.ipynb)
- [tutorials/agents/langgraph/langgraph_promptchaining.ipynb](tutorials/agents/langgraph/langgraph_promptchaining.ipynb)
- [tutorials/agents/langgraph/langgraph_router.ipynb](tutorials/agents/langgraph/langgraph_router.ipynb)
- [tutorials/evals/_run_evals_quickstart.py](tutorials/evals/_run_evals_quickstart.py)
- [tutorials/evals/evals_quickstart.ipynb](tutorials/evals/evals_quickstart.ipynb)
- [tutorials/evals/evaluate_agent.ipynb](tutorials/evals/evaluate_agent.ipynb)
- [tutorials/evals/optimizing_llm_as_a_judge_prompts.ipynb](tutorials/evals/optimizing_llm_as_a_judge_prompts.ipynb)
- [tutorials/evals/session_level_evals.ipynb](tutorials/evals/session_level_evals.ipynb)
- [tutorials/evals/trace_level_evals.ipynb](tutorials/evals/trace_level_evals.ipynb)
- [tutorials/experiments/datasets_and_experiments_quickstart.ipynb](tutorials/experiments/datasets_and_experiments_quickstart.ipynb)
- [tutorials/experiments/run_experiments_with_llama_index.ipynb](tutorials/experiments/run_experiments_with_llama_index.ipynb)
- [tutorials/experiments/summarization.ipynb](tutorials/experiments/summarization.ipynb)
- [tutorials/experiments/txt2sql.ipynb](tutorials/experiments/txt2sql.ipynb)
- [tutorials/llm_ops_overview.ipynb](tutorials/llm_ops_overview.ipynb)
- [tutorials/tracing/autogen_tutorial.ipynb](tutorials/tracing/autogen_tutorial.ipynb)
- [tutorials/tracing/langchain_agent_tracing_tutorial.ipynb](tutorials/tracing/langchain_agent_tracing_tutorial.ipynb)
- [tutorials/tracing/langchain_tracing_tutorial.ipynb](tutorials/tracing/langchain_tracing_tutorial.ipynb)
- [tutorials/tracing/llama_index_openai_agent_tracing_tutorial.ipynb](tutorials/tracing/llama_index_openai_agent_tracing_tutorial.ipynb)
- [tutorials/tracing/llama_index_tracing_tutorial.ipynb](tutorials/tracing/llama_index_tracing_tutorial.ipynb)
- [tutorials/tracing/openai_tracing_tutorial.ipynb](tutorials/tracing/openai_tracing_tutorial.ipynb)

</details>



## Purpose & Scope
This section covers the learning and demonstration materials shipped with the Phoenix repository under the `tutorials/` and `examples/` directories. These runnable resources demonstrate how to integrate Phoenix for OpenTelemetry tracing, perform LLM evaluations, execute structured experiments, build advanced AI agents, and trace Model Context Protocol (MCP) workflows. 

---

## 1. Tutorial Notebooks (`tutorials/`)

The `tutorials/` directory provides interactive Jupyter notebooks demonstrating core Phoenix capabilities across different framework integrations and evaluation paradigms.

### Tracing Tutorials
Tracing tutorials illustrate how to instrument popular LLM orchestration frameworks to emit OpenInference-compliant spans to a local or hosted Phoenix collector.
* **LlamaIndex Tracing**: `tutorials/tracing/llama_index_tracing_tutorial.ipynb` configures `Settings.llm` and `Settings.embed_model` using OpenAI models and hooks into LlamaIndex query engines [tutorials/tracing/llama_index_tracing_tutorial.ipynb:1-172]().
* **LangChain Tracing**: `tutorials/tracing/langchain_tracing_tutorial.ipynb` utilizes `LangChainInstrumentor` from `openinference.instrumentation.langchain` alongside `phoenix.otel.register` to capture LCEL chain runs [tutorials/tracing/langchain_tracing_tutorial.ipynb:1-186]().
* **OpenAI Client Tracing**: `tutorials/tracing/openai_tracing_tutorial.ipynb` demonstrates low-level OpenAI SDK instrumentation via `OpenAIInstrumentor` for structured data extraction tasks [tutorials/tracing/openai_tracing_tutorial.ipynb:1-170]().
* **Agent Tracing**: Notebooks such as `tutorials/tracing/llama_index_openai_agent_tracing_tutorial.ipynb` and `tutorials/tracing/langchain_agent_tracing_tutorial.ipynb` instrument multi-turn agent execution loops and tool calls.

### Evaluation & Experimentation Tutorials
Evaluation and experimentation workflows bridge tracing with data science metrics:
* **Text-to-SQL Experiments**: `tutorials/experiments/txt2sql.ipynb` uses DuckDB, OpenAI, and `phoenix.client.AsyncClient` to perform systematic evaluation-driven development on SQL generation tasks [tutorials/experiments/txt2sql.ipynb:1-194]().
* **LlamaIndex Experiments**: `tutorials/experiments/run_experiments_with_llama_index.ipynb` demonstrates dataset creation, dataset upload via `Client().datasets.create_dataset`, and executing retrieval evaluations [tutorials/experiments/run_experiments_with_llama_index.ipynb:1-207]().
* **Summarization Prompt Iteration**: `tutorials/experiments/summarization.ipynb` utilizes HuggingFace datasets, OpenAI/Anthropic instrumentation, and `AsyncClient` to run systematic experiment iterations for summarization prompt templates [tutorials/experiments/summarization.ipynb:1-194]().
* **LLMOps Overview**: `tutorials/llm_ops_overview.ipynb` builds an agent with the Agno framework (`agno`), integrates Tavily search and Open-Meteo weather APIs, and registers OpenTelemetry tracing [tutorials/llm_ops_overview.ipynb:1-201]().

### Model Context Protocol (MCP) Tracing
The MCP tutorial directory (`tutorials/mcp/tracing_between_mcp_client_and_server/`) provides examples for tracing communication between MCP clients and servers using `openinference-instrumentation-mcp` and `strawberry-graphql` [tutorials/mcp/tracing_between_mcp_client_and_server/requirements.txt:1-13]().

Sources:
- `tutorials/tracing/llama_index_tracing_tutorial.ipynb:1-172`
- `tutorials/tracing/langchain_tracing_tutorial.ipynb:1-186`
- `tutorials/experiments/txt2sql.ipynb:1-194`
- `tutorials/experiments/summarization.ipynb:1-194`
- `tutorials/llm_ops_overview.ipynb:1-201`
- `tutorials/mcp/tracing_between_mcp_client_and_server/requirements.txt:1-13`

---

## 2. Runnable Example Agent Applications (`examples/`)

The `examples/` directory contains production-style runnable agent applications demonstrating advanced orchestration patterns, graphical user interfaces, and framework comparisons.

### Code Generation Agent (`examples/code_gen_agent`)
The code generation agent combines LangChain, LangGraph, and Gradio to provide an interactive interface for generating and evaluating code.
* Dependencies include `arize-phoenix`, `arize-phoenix-evals`, `langchain`, `langgraph`, and `gradio` [examples/code_gen_agent/requirements.txt:1-16]().
* The application entry point is `examples/code_gen_agent/app.py`, which sets up tracing and mounts the user interface alongside `examples/code_gen_agent/agent.py` and `examples/code_gen_agent/tools.py`.

### Retrieval-Augmented Generation Agent (`examples/rag_agent`)
The `rag_agent` application implements a RAG workflow with instrumentation for tracking retrieval steps, document reranking, and generation latency (`examples/rag_agent/app.py` and `examples/rag_agent/agent.py`).

### Computer Use Agent (`examples/computer_use_agent`)
The `computer_use_agent` provides tool implementations (such as `examples/computer_use_agent/tools/edit.py`, `examples/computer_use_agent/tools/bash.py`, and `examples/computer_use_agent/tools/computer.py`) enabling LLMs to interact with file systems and execution environments, defined in `examples/computer_use_agent/agent.py` and `examples/computer_use_agent/app.py`.

### Agent Framework Comparison (`examples/agent_framework_comparison`)
This directory provides a multi-framework evaluation suite comparing LangChain, LangGraph, LlamaIndex, AutoGen, and CrewAI [examples/agent_framework_comparison/requirements.txt:1-19]().

Sources:
- `examples/code_gen_agent/requirements.txt:1-16`
- `examples/computer_use_agent/requirements.txt:1-19`
- `examples/agent_framework_comparison/requirements.txt:1-19`

---

## 3. Architecture & Data Flow

The following diagrams illustrate how user interactions in notebooks and example applications flow through instrumentation libraries into the Phoenix backend and client evaluation SDKs, linking concrete system components to code entities.

### Trace Ingestion Data Flow
```mermaid
graph TD
    subgraph "ApplicationSpace"
        A["NotebookOrExampleApp"] -->|Calls| B["OpenInferenceInstrumentor"]
        B --> C["OpenTelemetry TracerProvider registered via phoenix.otel.register"]
    end
    subgraph "TransportAndCollection"
        C -->|OTLP gRPC or HTTP POST| D["Phoenix FastAPI Server /v1/traces"]
    end
    subgraph "StorageAndAnalysis"
        D --> E["SpanInsertionPipeline"]
        E --> F["Phoenix SQLite / PostgreSQL DatabaseLayer"]
        F --> G["Phoenix Client SDK & UI Dashboard"]
    end
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```
Sources:
- `tutorials/tracing/langchain_tracing_tutorial.ipynb:80-95`
- `tutorials/experiments/txt2sql.ipynb:80-95`

### Experimentation & Evaluation Pipeline
```mermaid
graph TD
    subgraph "ClientSDKSpace"
        H["AsyncClient"] --> I["datasets.create_dataset"]
        I --> J["async_evaluate_dataframe"]
    end
    subgraph "EvaluationExecution"
        J --> K["LLM Evaluators / Metrics (CorrectnessEvaluator, FaithfulnessEvaluator)"]
        K -->|Calls Model| L["OpenAI / ChatOpenAI Client"]
    end
    subgraph "ResultsAndTracking"
        J --> M["Annotation Storage"]
        M --> N["Phoenix UI Dashboard"]
    end

    style H fill:#fff,stroke:#000,stroke-width:1px
    style J fill:#fff,stroke:#000,stroke-width:1px
    style N fill:#fff,stroke:#000,stroke-width:1px
```
Sources:
- `tutorials/experiments/run_experiments_with_llama_index.ipynb:45-55`
- `tutorials/tracing/langchain_tracing_tutorial.ipynb:80-92`

---

# Page: TypeScript Example Apps & Benchmarks

# TypeScript Example Apps & Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/phoenix/cookbook/ai-engineering-workflows/iterative-evaluation-and-experimentation-workflow-typescript.mdx](docs/phoenix/cookbook/ai-engineering-workflows/iterative-evaluation-and-experimentation-workflow-typescript.mdx)
- [docs/phoenix/integrations/java/google-adk.mdx](docs/phoenix/integrations/java/google-adk.mdx)
- [docs/phoenix/integrations/java/google-adk/google-adk-tracing.mdx](docs/phoenix/integrations/java/google-adk/google-adk-tracing.mdx)
- [docs/phoenix/integrations/llm-providers/google-adk/google-adk-tracing.mdx](docs/phoenix/integrations/llm-providers/google-adk/google-adk-tracing.mdx)
- [docs/phoenix/integrations/llm-providers/google-gen-ai/gemini-go-sdk.mdx](docs/phoenix/integrations/llm-providers/google-gen-ai/gemini-go-sdk.mdx)
- [docs/phoenix/integrations/llm-providers/google-gen-ai/google-gen-ai-evals.mdx](docs/phoenix/integrations/llm-providers/google-gen-ai/google-gen-ai-evals.mdx)
- [docs/phoenix/integrations/llm-providers/google-gen-ai/google-genai-tracing.mdx](docs/phoenix/integrations/llm-providers/google-gen-ai/google-genai-tracing.mdx)
- [docs/phoenix/integrations/llm-providers/vertexai/vertexai-evals.mdx](docs/phoenix/integrations/llm-providers/vertexai/vertexai-evals.mdx)
- [docs/phoenix/integrations/llm-providers/vertexai/vertexai-tracing.mdx](docs/phoenix/integrations/llm-providers/vertexai/vertexai-tracing.mdx)
- [docs/phoenix/integrations/python/google-adk/google-adk-tracing.mdx](docs/phoenix/integrations/python/google-adk/google-adk-tracing.mdx)
- [docs/phoenix/integrations/python/graphite/graphite-integration-guide.mdx](docs/phoenix/integrations/python/graphite/graphite-integration-guide.mdx)
- [docs/phoenix/integrations/typescript/mastra/mastra-tracing.mdx](docs/phoenix/integrations/typescript/mastra/mastra-tracing.mdx)
- [docs/phoenix/tracing/concepts-tracing/translating-conventions.mdx](docs/phoenix/tracing/concepts-tracing/translating-conventions.mdx)
- [java/examples/google-adk/README.md](java/examples/google-adk/README.md)
- [java/examples/google-adk/build.gradle](java/examples/google-adk/build.gradle)
- [java/examples/google-adk/settings.gradle](java/examples/google-adk/settings.gradle)
- [java/examples/google-adk/src/main/java/com/arize/phoenix/examples/adk/WeatherAgent.java](java/examples/google-adk/src/main/java/com/arize/phoenix/examples/adk/WeatherAgent.java)
- [js/.changeset/README.md](js/.changeset/README.md)
- [js/.changeset/config.json](js/.changeset/config.json)
- [js/.npmrc](js/.npmrc)
- [js/examples/apps/mastra-agent/README.md](js/examples/apps/mastra-agent/README.md)
- [js/examples/apps/mastra-agent/src/mastra/index.ts](js/examples/apps/mastra-agent/src/mastra/index.ts)
- [js/examples/apps/mastra-quickstart/README.md](js/examples/apps/mastra-quickstart/README.md)
- [js/examples/apps/mastra-quickstart/src/mastra/index.ts](js/examples/apps/mastra-quickstart/src/mastra/index.ts)
- [js/examples/notebooks/README.md](js/examples/notebooks/README.md)
- [js/examples/notebooks/deno.json](js/examples/notebooks/deno.json)
- [js/examples/notebooks/langchain/deno.json](js/examples/notebooks/langchain/deno.json)
- [js/examples/notebooks/langchain/package.json](js/examples/notebooks/langchain/package.json)
- [js/examples/notebooks/langchain/tracing_langchain_node_tutorial.ipynb](js/examples/notebooks/langchain/tracing_langchain_node_tutorial.ipynb)
- [js/examples/notebooks/tracing_openai_node_tutorial.ipynb](js/examples/notebooks/tracing_openai_node_tutorial.ipynb)
- [js/examples/notebooks/tracing_openai_sessions_tutorial.ipynb](js/examples/notebooks/tracing_openai_sessions_tutorial.ipynb)
- [js/packages/phoenix-cli/src/setup/copy.ts](js/packages/phoenix-cli/src/setup/copy.ts)
- [js/packages/phoenix-cli/src/setup/prompts/instrumentationPrompt.ts](js/packages/phoenix-cli/src/setup/prompts/instrumentationPrompt.ts)
- [js/packages/phoenix-cli/test/setup/instrumentationPrompt.test.ts](js/packages/phoenix-cli/test/setup/instrumentationPrompt.test.ts)
- [packages/phoenix-client/src/phoenix/client/constants/__init__.py](packages/phoenix-client/src/phoenix/client/constants/__init__.py)
- [packages/phoenix-client/src/phoenix/client/helpers/spans/__init__.py](packages/phoenix-client/src/phoenix/client/helpers/spans/__init__.py)
- [packages/phoenix-client/src/phoenix/client/helpers/spans/rag.py](packages/phoenix-client/src/phoenix/client/helpers/spans/rag.py)
- [tests/integration/client/test_rag_helpers.py](tests/integration/client/test_rag_helpers.py)

</details>



This page documents the TypeScript example applications, integration templates, and evaluation benchmark suites located under the `js/examples/` and `js/benchmarks/` directories in the Phoenix monorepo [js/examples/apps/mastra-quickstart/package.json:1-44](). These applications serve as reference architectures, quickstart guides, and test harnesses demonstrating how to ingest traces, configure OpenTelemetry collectors, execute experiments, and benchmark LLM evaluators using the Phoenix TypeScript SDKs (`@arizeai/phoenix-client`, `@arizeai/phoenix-evals`, `@arizeai/phoenix-otel`) [js/benchmarks/evals-benchmarks/package.json:1-25]().

---

## 1. Monorepo Example Structure & Configuration Architecture

The Phoenix TypeScript workspace provides runnable examples categorized by framework and use case. Each example relies on workspace packages to communicate with a local or remote Phoenix instance.

```
js/
├── benchmarks/
│   └── evals-benchmarks/         # Vitest-based evaluator benchmark suites
└── examples/
    ├── apps/
    │   ├── cli-agent-starter-kit/ # CLI agent framework with tool calling
    │   ├── demo-document-relevancy-experiment/ # Document relevancy dataset/experiment runner
    │   ├── eve-agent/             # Vercel AI SDK multi-channel agent
    │   ├── experiments-quickstart/# Dataset versioning and experiment evaluation
    │   ├── langchain-quickstart/  # LangChain TypeScript trace instrumentation
    │   ├── mastra-agent/          # Mastra movie recommendation agent with tracing
    │   ├── mastra-quickstart/     # Mastra framework integration template
    │   └── tracing-tutorial/      # OpenTelemetry and manual span tracing tutorial
```

### Configuration & Environment Data Flow

TypeScript apps interact with Phoenix via two primary environment variables governing trace export and API calls [docs/phoenix/integrations/typescript/mastra/mastra-tracing.mdx:25-28]():
- `PHOENIX_COLLECTOR_ENDPOINT`: Target for OpenTelemetry span export (usually suffixed with `/v1/traces` for OTLP/HTTP exporters) [docs/phoenix/integrations/typescript/mastra/mastra-tracing.mdx:25-32]().
- `PHOENIX_ENDPOINT`: Base URL for REST/GraphQL resource APIs (client queries, datasets, experiments) [js/examples/apps/mastra-agent/README.md:37-43]().

Diagram: TypeScript Application to Phoenix Data Flow Architecture

```mermaid
graph TD
    subgraph "Natural Language Space: TypeScript Application Runtime"
        A["Mastra/Vercel App" / "src/mastra/index.ts"] -->| "OpenTelemetry Span Export" | B["ArizeExporter"]
        C["Experiment Runner" / "src/experiments/experiment.ts"] -->| "REST API Calls" | D["PhoenixClient"]
    end

    subgraph "Code Entity Space: Phoenix Ingestion Pipeline"
        B -->| "POST /v1/traces" | E["OTLP Ingestion Handler" / "OTLP Ingestion Router"]
        D -->| "GET/POST /v1/datasets" | F["Phoenix REST API Router" / "v1.datasets"]
        E -->| "Batch Insertion" | G[(SQLite / PostgreSQL DB / phoenix_datasets)]
        F -->| "Query Execution" | G
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `js/examples/apps/mastra-quickstart/package.json:1-44()`, `docs/phoenix/integrations/typescript/mastra/mastra-tracing.mdx:1-73()`, `js/examples/apps/mastra-agent/src/mastra/index.ts:1-24()`

---

## 2. Mastra Agent Framework Integration

The Mastra examples (`mastra-quickstart` and `mastra-agent`) demonstrate how to instrument agentic workflows, multi-turn conversations, and tool calling loops using Mastra's observability layer [js/examples/apps/mastra-agent/README.md:1-98]().

### Implementation Details

Mastra utilizes `@mastra/arize` to dispatch OpenTelemetry spans via `ArizeExporter` [js/examples/apps/mastra-quickstart/src/mastra/index.ts:1-30](). Because Mastra's `ArizeExporter` POSTs payloads verbatim without auto-appending the OTLP path, the endpoint configuration requires explicit inclusion of `/v1/traces` [docs/phoenix/integrations/typescript/mastra/mastra-tracing.mdx:31-34]().

```typescript
import { ArizeExporter } from "@mastra/arize";
import { Mastra } from "@mastra/core/mastra";
import { Observability } from "@mastra/observability";

export const mastra = new Mastra({
  observability: new Observability({
    configs: {
      arize: {
        serviceName: process.env.PHOENIX_PROJECT_NAME || "mastra-service",
        exporters: [
          new ArizeExporter({
            endpoint: process.env.PHOENIX_COLLECTOR_ENDPOINT, // e.g., http://localhost:6006/v1/traces
            apiKey: process.env.PHOENIX_API_KEY,
            projectName: process.env.PHOENIX_PROJECT_NAME,
          }),
        ],
      },
    },
  }),
});
```
Sources: `docs/phoenix/integrations/typescript/mastra/mastra-tracing.mdx:37-61()`, `js/examples/apps/mastra-quickstart/src/mastra/index.ts:1-30()`

Diagram: Mastra Observability Pipeline Entities

```mermaid
graph TD
    subgraph "Natural Language Space: Agent Execution"
        MA["Mastra Agent" / "movie-agent.ts"] -->| "Tool Execution & LLM Call" | MO["Observability Config" / "Observability"]
    end

    subgraph "Code Entity Space: Exporter Mapping"
        MO -->| "Instantiates" | AE["ArizeExporter" / "@mastra/arize"]
        AE -->| "Sends OTLP Payload" | PE["PHOENIX_COLLECTOR_ENDPOINT" / "/v1/traces"]
        PE -->| "Ingests Spans" | SRV["Phoenix Server" / "Phoenix Ingestion"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `docs/phoenix/integrations/typescript/mastra/mastra-tracing.mdx:37-61()`, `js/examples/apps/mastra-quickstart/src/mastra/index.ts:1-30()`

---

## 3. Vercel AI SDK, CLI Agent & Experiment Apps

The `tracing-tutorial` and `experiments-quickstart` applications demonstrate manual and automated span instrumentation for applications built with the Vercel AI (`ai`) SDK and `@ai-sdk/openai` [js/examples/apps/tracing-tutorial/package.json:1-28](), [js/examples/apps/experiments-quickstart/package.json:1-25]().

### Key Components

- **`tracing-tutorial`**: Implements support agent workflows, logging multi-turn chat sessions and evaluating traces programmatically via `evaluate-traces.ts` [js/examples/apps/tracing-tutorial/package.json:7-12]().
- **`experiments-quickstart`**: Demonstrates dataset creation, prompt versioning, and running offline evaluations against recorded traces using `@arizeai/phoenix-client` and `@arizeai/phoenix-evals`.
- **`cli-agent-starter-kit`**: Provides an interactive command-line agent configured with Phoenix diagnostics and tool calling.
- **`eve-agent`**: Multi-channel agent template utilizing Vercel AI SDK and OpenTelemetry instrumentation.

Sources: `js/examples/apps/tracing-tutorial/package.json:1-28()`, `js/examples/apps/experiments-quickstart/package.json:1-25()`

---

## 4. Experiment Runners & Custom Evaluation Apps

The `demo-document-relevancy-experiment` app illustrates how to execute programmatic retrieval-augmented generation (RAG) evaluations using `@arizeai/phoenix-evals` [js/examples/apps/demo-document-relevancy-experiment/package.json:1-22]().

### Execution Script

The experiment runner executes via `tsx`:
```json
{
  "scripts": {
    "start": "tsx experiment.ts"
  }
}
```
Sources: `js/examples/apps/demo-document-relevancy-experiment/package.json:7-9()`

---

## 5. Evals Benchmarks Suite (`js/benchmarks/evals-benchmarks`)

The `evals-benchmarks` package provides Vitest-based benchmark suites designed to test the correctness, performance, and reliability of Phoenix LLM evaluators [js/benchmarks/evals-benchmarks/package.json:1-25]().

### Package Configuration & Scripts

```json
{
  "name": "evals-benchmarks",
  "scripts": {
    "build": "tsc",
    "evals": "vitest run --config phoenix.vitest.config.ts",
    "evals:local": "PHOENIX_TEST_TRACKING=false vitest run --config phoenix.vitest.config.ts",
    "evals:watch": "vitest watch --config phoenix.vitest.config.ts"
  }
}
```
Sources: `js/benchmarks/evals-benchmarks/package.json:7-12()`

### Evaluation Test Harness Architecture

The test suite runs evaluator functions against ground-truth benchmark datasets, validating metric scores produced by `@arizeai/phoenix-evals` against expected classifications.

Sources: `js/benchmarks/evals-benchmarks/package.json:1-25()`

---

# Page: Documentation Site & Guides

# Documentation Site & Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/phoenix-release-notes/SKILL.md](.agents/skills/phoenix-release-notes/SKILL.md)
- [README.md](README.md)
- [docs.json](docs.json)
- [docs/phoenix.mdx](docs/phoenix.mdx)
- [docs/phoenix/datasets-and-experiments/how-to-experiments/splits.mdx](docs/phoenix/datasets-and-experiments/how-to-experiments/splits.mdx)
- [docs/phoenix/get-started.mdx](docs/phoenix/get-started.mdx)
- [docs/phoenix/get-started/get-started-evaluations.mdx](docs/phoenix/get-started/get-started-evaluations.mdx)
- [docs/phoenix/get-started/get-started-tracing.mdx](docs/phoenix/get-started/get-started-tracing.mdx)
- [docs/phoenix/integrations.mdx](docs/phoenix/integrations.mdx)
- [docs/phoenix/integrations/coding-agents/claude-code.mdx](docs/phoenix/integrations/coding-agents/claude-code.mdx)
- [docs/phoenix/integrations/coding-agents/codex.mdx](docs/phoenix/integrations/coding-agents/codex.mdx)
- [docs/phoenix/integrations/coding-agents/copilot.mdx](docs/phoenix/integrations/coding-agents/copilot.mdx)
- [docs/phoenix/integrations/coding-agents/cursor.mdx](docs/phoenix/integrations/coding-agents/cursor.mdx)
- [docs/phoenix/integrations/coding-agents/gemini.mdx](docs/phoenix/integrations/coding-agents/gemini.mdx)
- [docs/phoenix/integrations/coding-agents/kiro.mdx](docs/phoenix/integrations/coding-agents/kiro.mdx)
- [docs/phoenix/integrations/coding-agents/oh-my-pi.mdx](docs/phoenix/integrations/coding-agents/oh-my-pi.mdx)
- [docs/phoenix/integrations/coding-agents/opencode.mdx](docs/phoenix/integrations/coding-agents/opencode.mdx)
- [docs/phoenix/integrations/developer-tools/coding-agents.mdx](docs/phoenix/integrations/developer-tools/coding-agents.mdx)
- [docs/phoenix/integrations/llm-providers/cohere.mdx](docs/phoenix/integrations/llm-providers/cohere.mdx)
- [docs/phoenix/integrations/llm-providers/cohere/cohere-tracing.mdx](docs/phoenix/integrations/llm-providers/cohere/cohere-tracing.mdx)
- [docs/phoenix/integrations/llm-providers/orcarouter.mdx](docs/phoenix/integrations/llm-providers/orcarouter.mdx)
- [docs/phoenix/integrations/llm-providers/orcarouter/openai-tracing.mdx](docs/phoenix/integrations/llm-providers/orcarouter/openai-tracing.mdx)
- [docs/phoenix/integrations/platforms/scalekit.mdx](docs/phoenix/integrations/platforms/scalekit.mdx)
- [docs/phoenix/integrations/platforms/scalekit/scalekit-tracing.mdx](docs/phoenix/integrations/platforms/scalekit/scalekit-tracing.mdx)
- [docs/phoenix/integrations/python/pydantic/pydantic-tracing.mdx](docs/phoenix/integrations/python/pydantic/pydantic-tracing.mdx)
- [docs/phoenix/integrations/python/restate.mdx](docs/phoenix/integrations/python/restate.mdx)
- [docs/phoenix/integrations/python/restate/restate-tracing.mdx](docs/phoenix/integrations/python/restate/restate-tracing.mdx)
- [docs/phoenix/llms.txt](docs/phoenix/llms.txt)
- [docs/phoenix/prompt-engineering/how-to-prompts/configure-ai-providers.mdx](docs/phoenix/prompt-engineering/how-to-prompts/configure-ai-providers.mdx)
- [docs/phoenix/prompt-engineering/how-to-prompts/using-the-playground.mdx](docs/phoenix/prompt-engineering/how-to-prompts/using-the-playground.mdx)
- [docs/phoenix/pxi-advanced.mdx](docs/phoenix/pxi-advanced.mdx)
- [docs/phoenix/release-notes.mdx](docs/phoenix/release-notes.mdx)
- [docs/phoenix/release-notes/01-2026/01-05-2026-appended-messages-for-playground-experiments.mdx](docs/phoenix/release-notes/01-2026/01-05-2026-appended-messages-for-playground-experiments.mdx)
- [docs/phoenix/release-notes/02-2026/02-11-2026-custom-providers.mdx](docs/phoenix/release-notes/02-2026/02-11-2026-custom-providers.mdx)
- [docs/phoenix/release-notes/02-2026/02-12-2026-dataset-evaluators.mdx](docs/phoenix/release-notes/02-2026/02-12-2026-dataset-evaluators.mdx)
- [docs/phoenix/release-notes/03-2026/03-11-2026-session-turns-api.mdx](docs/phoenix/release-notes/03-2026/03-11-2026-session-turns-api.mdx)
- [docs/phoenix/release-notes/09-2026/09-08-2026-model-providers-trace-filters-and-pxi.mdx](docs/phoenix/release-notes/09-2026/09-08-2026-model-providers-trace-filters-and-pxi.mdx)
- [docs/phoenix/release-notes/09-2026/09-29-2026-editable-dataset-examples-and-trace-metrics.mdx](docs/phoenix/release-notes/09-2026/09-29-2026-editable-dataset-examples-and-trace-metrics.mdx)
- [docs/phoenix/release-notes/10-2026/10-13-2026-docker-sandboxes-and-mcp-graphql-tools.mdx](docs/phoenix/release-notes/10-2026/10-13-2026-docker-sandboxes-and-mcp-graphql-tools.mdx)
- [docs/phoenix/release-notes/10-2026/10-16-2026-claude-managed-agents-tracing-and-gemini-4-argon.mdx](docs/phoenix/release-notes/10-2026/10-16-2026-claude-managed-agents-tracing-and-gemini-4-argon.mdx)
- [docs/phoenix/release-notes/10-2026/10-27-2026-decision-model-evaluators-and-project-onboarding.mdx](docs/phoenix/release-notes/10-2026/10-27-2026-decision-model-evaluators-and-project-onboarding.mdx)
- [docs/phoenix/release-notes/11-2026/11-02-2026-authentication-by-default-and-decision-annotations.mdx](docs/phoenix/release-notes/11-2026/11-02-2026-authentication-by-default-and-decision-annotations.mdx)
- [docs/phoenix/release-notes/2026.mdx](docs/phoenix/release-notes/2026.mdx)
- [docs/phoenix/resources/python-api.mdx](docs/phoenix/resources/python-api.mdx)
- [docs/phoenix/resources/typescript-api.mdx](docs/phoenix/resources/typescript-api.mdx)
- [docs/phoenix/sdk-api-reference.mdx](docs/phoenix/sdk-api-reference.mdx)
- [docs/phoenix/sdk-api-reference/typescript/packages/phoenix-client/spans.mdx](docs/phoenix/sdk-api-reference/typescript/packages/phoenix-client/spans.mdx)
- [docs/phoenix/self-hosting.mdx](docs/phoenix/self-hosting.mdx)
- [docs/phoenix/sitemap.xml](docs/phoenix/sitemap.xml)
- [docs/phoenix/tracing/how-to-tracing/setup-tracing.mdx](docs/phoenix/tracing/how-to-tracing/setup-tracing.mdx)
- [docs/phoenix/tracing/how-to-tracing/setup-tracing/setup-using-phoenix-otel.mdx](docs/phoenix/tracing/how-to-tracing/setup-tracing/setup-using-phoenix-otel.mdx)
- [docs/product-selector.js](docs/product-selector.js)
- [docs/sitemap.xml](docs/sitemap.xml)
- [docs/snippets/ReleaseUpdate.jsx](docs/snippets/ReleaseUpdate.jsx)
- [docs/snippets/agent-assisted-onboarding-prereq.mdx](docs/snippets/agent-assisted-onboarding-prereq.mdx)
- [docs/snippets/agent-assisted-onboarding.mdx](docs/snippets/agent-assisted-onboarding.mdx)
- [docs/style.css](docs/style.css)
- [scripts/generate_sitemap.py](scripts/generate_sitemap.py)
- [sitemap.xml](sitemap.xml)
- [tutorials/quickstarts/python_quickstart.ipynb](tutorials/quickstarts/python_quickstart.ipynb)

</details>



## Purpose and Scope

This page documents the organization, generation pipeline, and contribution workflows for the Arize Phoenix documentation site. Powered by **Mintlify**, the documentation infrastructure bridges conceptual user guides, integration catalogs, cookbook tutorials, self-hosting manuals, and auto-generated SDK API references. 

---

## 1. Mintlify Configuration & Site Architecture

The Phoenix documentation is declared and structured via the top-level configuration manifest [docs.json](). This file defines the global theme, color schemes (`#00769E` primary, `#39C7FF` light, `#009DD2` dark), typography (`Geist`), contextual AI assist options (`copy`, `view`, `chatgpt`, `claude`, `perplexity`), and the multi-level navigation tree [docs.json:1-174]().

The site content consists of Markdown (`.md`) and MDX (`.mdx`) files located in the `docs/phoenix/` directory. The navigation object in [docs.json]() organizes pages into structured tabs, groups, and sub-groups (such as *Quickstart*, *Coding Agents*, *Tracing*, *Evaluation*, and *API Reference*).

```mermaid
graph TD
    A["UserNavigationRequest"] --> B["MintlifyConfig (docs.json)"]
    B --> C["TabDocumentation"]
    C --> D["GroupQuickstart (docs/phoenix/get-started)"]
    C --> E["GroupTracing (docs/phoenix/tracing)"]
    C --> F["GroupEvaluation (docs/phoenix/evaluation)"]
    D --> G["LeafMDX (get-started-tracing.mdx)"]
    E --> H["LeafMDX (llm-traces.mdx)"]
    
    subgraph CodeEntitySpace
        B -.->|DefinesRouting| I["docs.json"]
        G -.->|MapsToFile| J["docs/phoenix/get-started/get-started-tracing.mdx"]
        H -.->|MapsToFile| K["docs/phoenix/tracing/llm-traces.mdx"]
    end
```
*Diagram 1: Mintlify Navigation & File Mapping Structure*

Sources: [docs.json:1-174](), [docs/phoenix.mdx:1-103]()

---

## 2. Content Sections & Organization

The documentation site is divided into distinct functional verticals:

1. **Get-Started Guides**: Rapid onboarding tutorials (`docs/phoenix/get-started`) demonstrating local server startup [docs/phoenix/get-started.mdx](), OpenTelemetry instrumentation [docs/phoenix/get-started/get-started-tracing.mdx](), and experiment evaluation workflows [docs/phoenix/get-started/get-started-evaluations.mdx]().
2. **Integrations Catalog**: Comprehensive guides for AI frameworks, LLM providers, and coding agents [docs/phoenix/integrations.mdx]() detailing native auto-instrumentation packages [docs/phoenix/integrations/developer-tools/coding-agents.mdx]().
3. **Cookbook & Tutorials**: End-to-end recipes showing advanced patterns like custom evaluators, multi-turn session tracking, and production metric monitoring [docs/phoenix/llms.txt:1-50]().
4. **Self-Hosting & Production Guides**: Operational documentation covering Docker deployment, Kubernetes Helm charts, environment variable tuning, security, and privacy compliance [docs/phoenix/self-hosting.mdx]().
5. **SDK API Reference**: Programmatic reference documentation covering Python clients, `@arizeai/phoenix-otel`, REST API endpoints, and GraphQL schemas [docs/phoenix/sdk-api-reference.mdx]().

```mermaid
graph TD
    A["DocumentationRoot (docs/phoenix)"] --> B["GetStartedGuides"]
    A --> C["IntegrationsCatalog"]
    A --> D["CookbookTutorials"]
    A --> E["SelfHostingManuals"]
    A --> F["SdkApiReference"]
    
    B --> B1["docs/phoenix/get-started.mdx"]
    C --> C1["docs/phoenix/integrations.mdx"]
    D --> D1["docs/phoenix/tracing/tutorial/"]
    E --> E1["docs/phoenix/self-hosting.mdx"]
    F --> F1["docs/phoenix/sdk-api-reference.mdx"]
```
*Diagram 2: Content Hierarchy Layout*

Sources: [docs/phoenix/integrations.mdx:1-40](), [docs/phoenix/get-started/get-started-tracing.mdx:1-102]()

---

## 3. Sitemap Generation & Search Indexing

To ensure search engine discoverability and accurate indexing by LLM scraping tools, Phoenix maintains an XML sitemap at [docs/phoenix/sitemap.xml]() and an index file at [docs/phoenix/llms.txt]().

The sitemap lists all canonical URLs for documentation pages along with their modification timestamps [docs/phoenix/sitemap.xml:1-172](). Sitemap synchronization is automated via Python scripts in the repository:

```mermaid
graph TD
    A["CiBuildPipeline"] -->|ExecutesScript| B["scripts/generate_sitemap.py"]
    B -->|ScansMdxTree| C["docs/phoenix/**/*.mdx"]
    C -->|ExtractsLastmodRoutes| D["docs/phoenix/sitemap.xml"]
    D -->|PublishedTo| E["arize.com/docs/phoenix/sitemap.xml"]
    
    subgraph CodeEntitySpace
        B -.->|CodeReference| F["scripts/generate_sitemap.py"]
        D -.->|TargetArtifact| G["docs/phoenix/sitemap.xml"]
    end
```
*Diagram 3: Documentation Sitemap Generation Pipeline*

Sources: [docs/phoenix/sitemap.xml:1-172](), [scripts/generate_sitemap.py]()

---

## 4. Contributing Documentation

Contributors looking to add or modify documentation must adhere to the following workflow:

1. **File Placement**: Create or edit `.mdx` files within the appropriate subdirectory under `docs/phoenix/`.
2. **Navigation Updates**: Register new pages in [docs.json]() under the corresponding navigation group to ensure they appear in the Mintlify sidebar.
3. **Frontmatter Standards**: Include valid Mintlify frontmatter at the top of every MDX file, specifying `title` and `description`:
   ```yaml
   ---
   title: "Page Title"
   description: "Concise summary of the guide or reference."
   ---
   ```
4. **Link Integrity & Snippets**: Use relative pathing for internal Markdown links. When referencing repository code snippets, utilize the comment-tag snippet inclusion syntax [docs/phoenix/get-started/get-started-tracing.mdx:20]() rather than hardcoding code blocks.
5. **Verification**: Run local validation and preview builds via Mintlify CLI before submitting pull requests.

Sources: [docs.json:51-174](), [docs/phoenix/get-started/get-started-tracing.mdx:16-29]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [internal_docs/specs/online-evals.md](internal_docs/specs/online-evals.md)
- [internal_docs/specs/playground.md](internal_docs/specs/playground.md)
- [internal_docs/specs/prompts.md](internal_docs/specs/prompts.md)
- [internal_docs/specs/server_evaluators.md](internal_docs/specs/server_evaluators.md)
- [kustomize/README.md](kustomize/README.md)
- [packages/phoenix-client/CHANGELOG.md](packages/phoenix-client/CHANGELOG.md)
- [packages/phoenix-client/pyproject.toml](packages/phoenix-client/pyproject.toml)
- [packages/phoenix-evals/CHANGELOG.md](packages/phoenix-evals/CHANGELOG.md)
- [packages/phoenix-evals/pyproject.toml](packages/phoenix-evals/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [scripts/data/generate_traces.py](scripts/data/generate_traces.py)
- [src/phoenix/__init__.py](src/phoenix/__init__.py)
- [src/phoenix/db/alembic.ini](src/phoenix/db/alembic.ini)
- [src/phoenix/db/migrate.py](src/phoenix/db/migrate.py)
- [src/phoenix/db/migrations/__init__.py](src/phoenix/db/migrations/__init__.py)
- [src/phoenix/db/migrations/env.py](src/phoenix/db/migrations/env.py)
- [src/phoenix/db/migrations/versions/02463bd83119_add_evaluators.py](src/phoenix/db/migrations/versions/02463bd83119_add_evaluators.py)
- [src/phoenix/db/migrations/versions/10460e46d750_datasets.py](src/phoenix/db/migrations/versions/10460e46d750_datasets.py)
- [src/phoenix/db/migrations/versions/3be8647b87d8_add_token_columns_to_spans_table.py](src/phoenix/db/migrations/versions/3be8647b87d8_add_token_columns_to_spans_table.py)
- [src/phoenix/db/migrations/versions/cf03bd6bae1d_init.py](src/phoenix/db/migrations/versions/cf03bd6bae1d_init.py)
- [src/phoenix/db/models.py](src/phoenix/db/models.py)
- [src/phoenix/server/api/context.py](src/phoenix/server/api/context.py)
- [src/phoenix/server/api/dataloaders/__init__.py](src/phoenix/server/api/dataloaders/__init__.py)
- [src/phoenix/server/api/mutations/evaluator_mutations.py](src/phoenix/server/api/mutations/evaluator_mutations.py)
- [src/phoenix/server/api/queries.py](src/phoenix/server/api/queries.py)
- [src/phoenix/server/api/schema.py](src/phoenix/server/api/schema.py)
- [src/phoenix/server/api/types/Dataset.py](src/phoenix/server/api/types/Dataset.py)
- [src/phoenix/server/api/types/Evaluator.py](src/phoenix/server/api/types/Evaluator.py)
- [src/phoenix/server/api/types/Experiment.py](src/phoenix/server/api/types/Experiment.py)
- [src/phoenix/server/api/types/MimeType.py](src/phoenix/server/api/types/MimeType.py)
- [src/phoenix/server/api/types/Project.py](src/phoenix/server/api/types/Project.py)
- [src/phoenix/server/api/types/ProjectSession.py](src/phoenix/server/api/types/ProjectSession.py)
- [src/phoenix/server/api/types/Span.py](src/phoenix/server/api/types/Span.py)
- [src/phoenix/server/api/types/Trace.py](src/phoenix/server/api/types/Trace.py)
- [src/phoenix/settings.py](src/phoenix/settings.py)
- [src/phoenix/trace/schemas.py](src/phoenix/trace/schemas.py)
- [src/phoenix/trace/span_json_decoder.py](src/phoenix/trace/span_json_decoder.py)
- [src/phoenix/trace/span_json_encoder.py](src/phoenix/trace/span_json_encoder.py)
- [src/phoenix/version.py](src/phoenix/version.py)
- [tests/unit/_helpers.py](tests/unit/_helpers.py)
- [tests/unit/db/test_models.py](tests/unit/db/test_models.py)
- [tests/unit/server/api/mutations/test_evaluator_mutations.py](tests/unit/server/api/mutations/test_evaluator_mutations.py)
- [tests/unit/server/api/test_queries.py](tests/unit/server/api/test_queries.py)
- [tests/unit/server/api/types/test_Dataset.py](tests/unit/server/api/types/test_Dataset.py)
- [tests/unit/server/api/types/test_Evaluator.py](tests/unit/server/api/types/test_Evaluator.py)
- [tests/unit/server/api/types/test_Experiment.py](tests/unit/server/api/types/test_Experiment.py)
- [tests/unit/server/api/types/test_Project.py](tests/unit/server/api/types/test_Project.py)
- [tests/unit/server/api/types/test_ProjectSession.py](tests/unit/server/api/types/test_ProjectSession.py)
- [tests/unit/server/api/types/test_Trace.py](tests/unit/server/api/types/test_Trace.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used within the Phoenix project. It clarifies terminology for onboarding engineers and links directly to relevant modules, classes, and functions for deeper technical investigation.

Sources:  
- [.release-please-manifest.json:1]()  
- [src/phoenix/version.py:1-1]()  

---

## Phoenix Core Concepts

### Phoenix
Phoenix is an open-source AI observability platform designed for experimentation, evaluation, and troubleshooting of large language model (LLM) applications. It provides trace collection via OpenTelemetry, dataset versioning, evaluation frameworks, prompt management, and a vendor-agnostic playground interface supporting multiple LLM providers.

- Core Python package: `arize-phoenix`
- Main server entrypoint module: `phoenix.server.main`
- Implements features: tracing, evaluation, datasets, experiments, prompts, authentication, cost tracking
- Version tracked in: `src/phoenix/version.py`

**Key Code:**  
- Version string: [src/phoenix/version.py:1-1]()  
- Package metadata: [.release-please-manifest.json:1]()  
- Project pyproject config: [pyproject.toml:1-87]()

Sources:  
- [src/phoenix/version.py:1-1]()  
- [.release-please-manifest.json:1]()  
- [pyproject.toml:1-87]()  

---

### Span  
A *Span* represents a discrete operation or event within a trace, usually recording an interaction with an LLM or a related tool (e.g., tool invocation, retrieval, reranker).

- Built on OpenTelemetry spans enhanced with AI-specific semantic conventions (e.g., language model details, input/output payloads)
- Contains fields like timestamps, span kind (LLM, TOOL, CHAIN, RETRIEVER, etc.), input and output content, model metadata, and annotations
- Span kinds include `LLM`, `CHAIN`, `TOOL`, `RETRIEVER`, `EMBEDDING`, `RERANKER`, and `AGENT`

**Key Code:**  
- SQLAlchemy Span ORM model: [src/phoenix/db/models.py:1-180]()  
- Database annotations and types: [src/phoenix/db/models.py:40-96]()  

Sources:  
- [src/phoenix/db/models.py:1-180]()  

---

### Trace  
A *Trace* is a collection of related spans that represent an entire workflow, request, or session lifecycle within an LLM application, enabling end-to-end analysis and debugging.

- Traces provide visibility into the whole request including nested tool, chain, and LLM calls
- Incoming trace data is ingested over OTLP (OpenTelemetry Protocol) via gRPC and HTTP, decoded, validated, and stored in the database

**Key Code:**  
- Core initialization and package setup: [src/phoenix/__init__.py:1-37]()  
- Database models supporting traces: [src/phoenix/db/models.py:1-180]()  

Sources:  
- [src/phoenix/__init__.py:1-37]()  
- [src/phoenix/db/models.py:1-180]()  

---

### Project  
A *Project* is a top-level namespace in Phoenix grouping related traces, datasets, experiments, annotations, and sessions. It serves organizational and access control boundaries.

- Holds configuration such as trace retention policies
- Supports multi-user collaboration with role-based access control

**Key Code:**  
- Database environment and schema helpers: [src/phoenix/db/models.py:50-75]()  
- Settings configuration: [src/phoenix/settings.py:1-29]()  

Sources:  
- [src/phoenix/db/models.py:50-75]()  

---

### Dataset  
A *Dataset* is a versioned collection of example inputs and expected outputs used for evaluation, experimentation, and fine-tuning.

- Supports example revisions, splitting, and metadata
- Links between spans and dataset examples enable annotation and metric reporting

**Key Code:**  
- Database models: [src/phoenix/db/models.py:1-180]()  

Sources:  
- [src/phoenix/db/models.py:1-180]()  

---

### Experiment  
An *Experiment* encapsulates evaluation runs comparing models, prompts, or data splits.

- Aggregates metrics time series, latency, error rates
- Tracks statuses such as `RUNNING`, `COMPLETED`, `STOPPED`, `ERROR`

**Key Code:**  
- Experiment configuration and type definitions: [src/phoenix/db/models.py:65-95]()  

Sources:  
- [src/phoenix/db/models.py:65-95]()  

---

### Evaluator  
*Evaluators* define automated or manual benchmarking of model outputs using dataset examples.

- Include LLM evaluators, code evaluators, and built-in classification evaluators
- Support input mapping to align dataset schema to model inputs

**Key Code:**  
- Evaluator package metadata: [packages/phoenix-evals/pyproject.toml:1-40]()  
- Database evaluator types: [src/phoenix/db/models.py:175-180]()  

Sources:  
- [packages/phoenix-evals/pyproject.toml:1-40]()  
- [src/phoenix/db/models.py:175-180]()  

---

### Annotation  
*Annotations* are labels, scores, or qualitative feedback provided on spans, traces, or dataset examples to enrich analysis.

- Support annotator kinds: `LLM`, `HUMAN`, `CODE`
- Annotation types: `CATEGORICAL`, `CONTINUOUS`, and `FREEFORM`
- Metadata includes explanation text, source identifiers, timestamps, and user info

**Key Code:**  
- Annotation configuration specifications: [src/phoenix/db/models.py:55-70]()  

Sources:  
- [src/phoenix/db/models.py:55-70]()  

---

### Session  
A *Session* groups related interactions, particularly multi-turn conversations or AI assistant dialogs.

- Captures conversational context with linked traces and turns
- PxI (Phoenix Intelligence) agent interactions are session-bound for behavioral continuity

**Key Code:**  
- Session entrypoints: [src/phoenix/__init__.py:7-17]()  

Sources:  
- [src/phoenix/__init__.py:7-17]()  

---

## Monorepo Structure  

Phoenix is developed as a monorepo combining Python and TypeScript packages for integrated development and releases.

### Python Packages

| Package Name          | Description                              | Location                  |
|-----------------------|------------------------------------------|---------------------------|
| `arize-phoenix`       | Core server, API, models, ingestion       | `pyproject.toml`          |
| `arize-phoenix-evals` | LLM evaluation framework                   | `packages/phoenix-evals/` |
| `arize-phoenix-client`| REST/GraphQL client library                  | `packages/phoenix-client/`|

Versioning is centrally managed with [.release-please-manifest.json]() tracking package version numbers.

Title: "Phoenix Monorepo Package Dependencies"
```mermaid
graph TD
    ROOT[""release-please-manifest.json""]
    CORE[""pyproject.toml (arize-phoenix)""]
    EVALS[""packages/phoenix-evals/pyproject.toml""]
    CLIENT_PY[""packages/phoenix-client/pyproject.toml""]

    ROOT --> CORE
    ROOT --> EVALS
    ROOT --> CLIENT_PY
```

Sources:  
- [.release-please-manifest.json:1]()  
- [pyproject.toml:1-25]()  
- [packages/phoenix-evals/pyproject.toml:1-25]()  
- [packages/phoenix-client/pyproject.toml:1-25]()  

---

## Bridging Natural Language Terms to Core Code Entities

Title: "Mapping System Concepts to Code Entities"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PHX[""PhoenixPlatform""]
        SPN[""SpanEvent""]
        TRC[""TraceWorkflow""]
        DST[""DatasetCollection""]
        SES[""UserSession""]
    end

    subgraph "CodeEntitySpace"
        SERVER[""pyproject.toml (arize-phoenix)""]
        MODELS[""src/phoenix/db/models.py""]
        INIT_PY[""src/phoenix/__init__.py""]
        EVALS_PKg[""packages/phoenix-evals/pyproject.toml""]
        CLIENT_PKG[""packages/phoenix-client/pyproject.toml""]
    end

    PHX --> SERVER
    SPN --> MODELS
    TRC --> INIT_PY
    DST --> MODELS
    SES --> INIT_PY
```

Sources:  
- [pyproject.toml:1-15]()  
- [src/phoenix/db/models.py:1-50]()  
- [src/phoenix/__init__.py:1-20]()  
- [packages/phoenix-evals/pyproject.toml:1-15]()  
- [packages/phoenix-client/pyproject.toml:1-15]()