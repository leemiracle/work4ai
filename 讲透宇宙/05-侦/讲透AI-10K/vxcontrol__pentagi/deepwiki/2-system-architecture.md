<!-- source: DeepWiki mcp.deepwiki.com · repo vxcontrol/pentagi · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [backend/cmd/installer/wizard/controller/controller.go](backend/cmd/installer/wizard/controller/controller.go)
- [backend/cmd/installer/wizard/locale/locale.go](backend/cmd/installer/wizard/locale/locale.go)
- [backend/cmd/installer/wizard/models/server_settings_form.go](backend/cmd/installer/wizard/models/server_settings_form.go)
- [backend/docs/config.md](backend/docs/config.md)
- [backend/docs/flow_execution.md](backend/docs/flow_execution.md)
- [backend/docs/installer/installer-troubleshooting.md](backend/docs/installer/installer-troubleshooting.md)
- [backend/pkg/config/config.go](backend/pkg/config/config.go)
- [backend/pkg/config/config_test.go](backend/pkg/config/config_test.go)
- [docker-compose-langfuse.yml](docker-compose-langfuse.yml)
- [docker-compose.yml](docker-compose.yml)
- [examples/guides/installation_configuration.md](examples/guides/installation_configuration.md)
- [examples/guides/vllm-qwen35-27b-fp8.md](examples/guides/vllm-qwen35-27b-fp8.md)
- [examples/proposals/evidence_chain.md](examples/proposals/evidence_chain.md)
- [examples/proposals/osint-integration-scenarios.md](examples/proposals/osint-integration-scenarios.md)

</details>



## Purpose and Scope

This document provides a comprehensive, high-level overview of PentAGI's multi-tier system architecture, component relationships, and end-to-end execution flow. It outlines how the presentation layer, API gateway, application services, domain logic, and execution infrastructure interact to deliver autonomous penetration testing capabilities.

This is a parent architectural overview. For deep technical details on specific deployment, storage, and configuration domains, refer to the child pages:
- For Docker Compose orchestration, network isolation, and optional service stacks, see [Docker Deployment Architecture](#2.1) [docker-compose.yml:1-23]()
- For the PostgreSQL relational schema, pgvector entities, and table relationships, see [Data Model & Database Schema](#2.2) [backend/pkg/config/config.go:21-30]()
- For environment variable loading, `.env` file parsing, and provider configurations, see [Configuration Management](#2.3) [backend/pkg/config/config.go:101-124]()

Sources: [docker-compose.yml:1-23](), [backend/pkg/config/config.go:21-124]()

---

## High-Level Component Relationship

PentAGI uses a layered microservices architecture with strict separation between presentation, routing, application services, and isolated execution backends.

```mermaid
graph TB
    subgraph "Presentation Layer"
        React["React SPA<br/>frontend/src/"]
        Apollo["Apollo Client<br/>frontend/src/lib/apollo.ts"]
    end

    subgraph "API Gateway Layer"
        Gin["Gin HTTP Router<br/>backend/pkg/server/routes.go"]
        GraphQL["GraphQL Server<br/>backend/pkg/graph/resolver.go"]
    end

    subgraph "Application Services"
        FW["FlowWorker<br/>backend/pkg/controller/flow.go"]
        PC["ProviderController<br/>backend/pkg/providers/providers.go"]
    end

    subgraph "Domain & Tool Layer"
        FP["FlowProvider<br/>backend/pkg/providers/flow.go"]
        TE["FlowToolsExecutor<br/>backend/pkg/tools/tools.go"]
    end

    subgraph "Infrastructure"
        Docker["Docker Client<br/>backend/pkg/docker/client.go"]
        PG[("PostgreSQL + pgvector<br/>database.Querier")]
    end

    React --> Apollo
    Apollo --> GraphQL
    GraphQL --> Gin
    Gin --> FW
    Gin --> PC
    FW --> FP
    PC --> FP
    FP --> TE
    TE --> Docker
    FP --> PG
```

Sources: [backend/pkg/controller/flow.go:35-54](), [backend/pkg/providers/providers.go:19-45](), [backend/pkg/tools/tools.go:163-189](), [backend/pkg/docker/client.go:73-88]()

---

## Core Architectural Sub-Topics

### 2.1. Docker Deployment Architecture

PentAGI is designed to run containerized via Docker Compose, guaranteeing strict network isolation and safe execution sandboxing for penetration testing tools like `nmap`, `sqlmap`, and `metasploit`. The deployment orchestrates the core `pentagi` service alongside a `pgvector`-enabled PostgreSQL database and an optional `scraper` service. Optional enterprise stacks—such as the Graphiti knowledge graph (`docker-compose-graphiti.yml`), Langfuse analytics (`docker-compose-langfuse.yml`), and the full observability stack (`docker-compose-observability.yml`)—integrate seamlessly across dedicated Docker bridge networks.

For detailed information regarding Docker Compose services, bridge network isolation, volume management, and production topologies, see [Docker Deployment Architecture](#2.1).

Sources: [docker-compose.yml:1-23](), [README.md:73-81]()

---

### 2.2. Data Model & Database Schema

The persistence layer relies on PostgreSQL configured with the `pgvector` extension for semantic embedding storage and vector similarity search. The relational schema manages core entities including users, flows, tasks, subtasks, assistants, API tokens, tool execution logs (`msglog`/`aslog`), knowledge artifacts (`doc_type` categories for guides, answers, and code), user resource uploads, and system-wide logging.

For a comprehensive documentation of the database tables, field definitions, and entity relationship diagrams, see [Data Model & Database Schema](#2.2).

Sources: [backend/docs/flow_execution.md:8-11](), [backend/pkg/config/config.go:116-124]()

---

### 2.3. Configuration Management

Configuration throughout the backend service is managed via environment variables loaded through `godotenv` and parsed into strongly typed configuration structs via `backend/pkg/config/config.go`. The system supports a `.env` file structure alongside modular provider configuration files (`.yml`) for LLM providers, embedding parameters, and search engines.

For comprehensive details on environment variable definitions, `.env` file templates, and provider loading mechanisms, see [Configuration Management](#2.3).

Sources: [backend/pkg/config/config.go:101-124](), [.env.example:1-203]()

---

