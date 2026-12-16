<!-- source: DeepWiki mcp.deepwiki.com · repo Arize-ai/phoenix · page 1 Phoenix Overview · fetched 2026-11-22 -->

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

