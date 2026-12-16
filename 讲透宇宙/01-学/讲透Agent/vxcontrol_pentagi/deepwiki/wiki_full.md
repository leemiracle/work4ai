# Page: Introduction to PentAGI

# Introduction to PentAGI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [backend/cmd/etester/main.go](backend/cmd/etester/main.go)
- [backend/cmd/ftester/main.go](backend/cmd/ftester/main.go)
- [backend/cmd/installer/processor/pg.go](backend/cmd/installer/processor/pg.go)
- [backend/cmd/installer/wizard/controller/controller.go](backend/cmd/installer/wizard/controller/controller.go)
- [backend/cmd/installer/wizard/locale/locale.go](backend/cmd/installer/wizard/locale/locale.go)
- [backend/cmd/installer/wizard/models/server_settings_form.go](backend/cmd/installer/wizard/models/server_settings_form.go)
- [backend/cmd/pentagi/main.go](backend/cmd/pentagi/main.go)
- [backend/docs/config.md](backend/docs/config.md)
- [backend/docs/database.md](backend/docs/database.md)
- [backend/docs/installer/installer-troubleshooting.md](backend/docs/installer/installer-troubleshooting.md)
- [backend/pkg/config/config.go](backend/pkg/config/config.go)
- [backend/pkg/config/config_test.go](backend/pkg/config/config_test.go)
- [backend/pkg/observability/otelclient.go](backend/pkg/observability/otelclient.go)
- [backend/pkg/observability/otelclient_test.go](backend/pkg/observability/otelclient_test.go)
- [docker-compose-langfuse.yml](docker-compose-langfuse.yml)
- [docker-compose.yml](docker-compose.yml)
- [examples/guides/installation_configuration.md](examples/guides/installation_configuration.md)

</details>



## Purpose and Scope

This document provides a comprehensive introduction to PentAGI, an AI-powered penetration testing platform that leverages Large Language Models (LLMs) and specialized AI agents to autonomously conduct security assessments. This page covers the platform's purpose, architecture fundamentals, technology choices, deployment model, and high-level execution initialization.

For detailed information about specific subsystems, see:
- System architecture and component relationships: [System Architecture](#2)
- Frontend application structure: [Frontend Application](#3)
- Backend services and APIs: [Backend Application](#4)
- LLM provider integration: [LLM Provider System](#5)
- Workflow orchestration: [Flow & Task Management](#6)
- AI agent system: [AI Agent System](#7)
- Installation and deployment: [Installation & Deployment](#11)

Sources: [README.md:1-55](), [backend/docs/config.md:1-25]()

## What is PentAGI

PentAGI (**P**enetration testing **A**rtificial **G**eneral **I**ntelligence) is an open-source, self-hosted multi-agent system for autonomous penetration testing [README.md:1-60](). It decomposes security assessment tasks into subtasks, executes them using specialized AI agents, and generates comprehensive vulnerability reports [README.md:58-61](). The platform operates in isolated Docker containers, supports multiple LLM providers simultaneously, and maintains persistent memory through vector storage and optional knowledge graphs [README.md:60-77]().

The system is designed for information security professionals who need:
- **Autonomous Testing**: AI-powered agents that automatically determine and execute penetration testing steps with optional execution monitoring and task planning [README.md:60-75]().
- **Multi-Provider Support**: Support for 10+ LLM providers including OpenAI, Anthropic, Google Gemini, AWS Bedrock, Ollama, DeepSeek, GLM, Kimi, Qwen, and MiniMax [README.md:30-43]().
- **Isolated Execution**: All operations are performed in a sandboxed Docker environment with complete isolation [README.md:71-74]().
- **Professional Suite**: Built-in suite of 20+ professional security tools including `nmap`, `metasploit`, and `sqlmap` [README.md:60-76]().
- **Persistent Knowledge**: Vector storage via `pgvector` and optional `Graphiti`-powered knowledge graphs using Neo4j [README.md:75-78]().
- **Comprehensive Observability**: Detailed logging and integration with Grafana/Prometheus and Langfuse [README.md:80-82]().

Sources: [README.md:58-82](), [backend/docs/config.md:120-143]()

## System Context Diagram

The following diagram maps high-level system concepts and external actors to the underlying deployment containers and orchestration services defined in `docker-compose.yml`.

System Context (Natural Language to Code/Docker Entities)
```mermaid
graph TB
    subgraph "External_Actors"
        "Security_Engineer"["Security Engineer<br/>(User / Operator)"]
    end
    
    subgraph "PentAGI_Platform"
        "pentagi_svc"["pentagi Service<br/>(container_name: pentagi)<br/>[docker-compose.yml:28]"]
    end
    
    subgraph "Execution_Environment"
        "worker_containers"["Sandbox Containers<br/>(debian / kali-linux)<br/>[config.go:66-67]"]
    end
    
    subgraph "Data_Layer"
        "pgvector_svc"["pgvector Service<br/>(container_name: pgvector)<br/>[docker-compose.yml:35]"]
        "neo4j_svc"["neo4j Service<br/>(Graph DB)<br/>[docker-compose-graphiti.yml]"]
    end
    
    subgraph "External_Services"
        "LLM_Providers"["LLM APIs<br/>OpenAI/Anthropic/Bedrock<br/>[config.go:100-114]"]
        "Search_Engines"["Search APIs<br/>Google/Tavily/Firecrawl<br/>[config.md:72-81]"]
    end
    
    subgraph "Observability_Stack"
        "langfuse_svc"["langfuse-web Service<br/>[docker-compose-langfuse.yml]"]
        "grafana_svc"["grafana Service<br/>[docker-compose-observability.yml]"]
    end
    
    "Security_Engineer" -->|"HTTPS :8443"| "pentagi_svc"
    "pentagi_svc" -->|"Docker SDK API"| "worker_containers"
    "pentagi_svc" -->|"SQL / pgxpool"| "pgvector_svc"
    "pentagi_svc" -->|"Bolt / Neo4j Driver"| "neo4j_svc"
    "pentagi_svc" -->|"HTTPS REST"| "LLM_Providers"
    "pentagi_svc" -->|"HTTPS REST"| "Search_Engines"
    "pentagi_svc" -->|"OTLP gRPC"| "grafana_svc"
```

Sources: [README.md:93-108](), [docker-compose.yml:24-156](), [backend/pkg/config/config.go:36-74]()

## Core Architecture & Initialization Flow

PentAGI follows a multi-tier architecture with clear separation between presentation, business logic, and data layers. The backend application entry point (`backend/cmd/pentagi/main.go`) initializes configuration, telemetry, multi-tenant database schemas, and HTTP/GraphQL routers.

Architecture & Initialization Flow (Natural Language to Go Code Entities)
```mermaid
graph TB
    subgraph "Entry_Point"
        "main_func"["func main()<br/>[backend/cmd/pentagi/main.go:39]"]
    end
    
    subgraph "Configuration_Layer"
        "config_load"["config.NewConfig()<br/>[backend/pkg/config/config.go:104]"]
    end
    
    subgraph "Observability_Layer"
        "langfuse_init"["obs.NewLangfuseClient()<br/>[backend/cmd/pentagi/main.go:87]"]
        "telemetry_init"["obs.NewTelemetryClient()<br/>[backend/cmd/pentagi/main.go:93]"]
    end
    
    subgraph "Database_Layer"
        "tenant_schema"["database.EnsureTenantSchema()<br/>[backend/cmd/pentagi/main.go:111]"]
        "gorm_init"["database.NewGorm()<br/>[backend/cmd/pentagi/main.go:138]"]
        "pgpool_init"["pgxpool.NewWithConfig()<br/>[backend/cmd/pentagi/main.go:150]"]
    end
    
    subgraph "Server_Layer"
        "router_init"["router.NewRouter()<br/>[backend/pkg/server/router.go]"]
    end
    
    "main_func" --> "config_load"
    "config_load" --> "langfuse_init"
    "config_load" --> "telemetry_init"
    "langfuse_init" --> "tenant_schema"
    "telemetry_init" --> "tenant_schema"
    "tenant_schema" --> "gorm_init"
    "gorm_init" --> "pgpool_init"
    "pgpool_init" --> "router_init"
```

Sources: [backend/cmd/pentagi/main.go:39-197](), [backend/pkg/config/config.go:100-124]()

### Key Code Entities

| Layer | Component | File Path | Description |
|-------|-----------|-----------|-------------|
| **Configuration** | `Config` | [backend/pkg/config/config.go:21-141]() | Central structure for environment variable parsing via `github.com/caarlos0/env/v10` [backend/pkg/config/config.go:104-124]() |
| **LLM Interface** | `ProviderController` | [backend/cmd/installer/wizard/controller/controller.go:31-56]() | Interface for managing multiple LLM backends and runtime options |
| **Workflow** | `FlowController` | [backend/cmd/pentagi/main.go]() | Manages the lifecycle of automated penetration testing flows |
| **Tooling** | `FlowToolsExecutor` | [backend/pkg/config/config.go]() | Orchestrates execution of security tools across sandboxed environments |
| **Database** | `pgxpool.Pool` | [backend/cmd/pentagi/main.go:150-154]() | High-performance connection pool for vector search operations |
| **Isolation** | `DockerClient` | [backend/pkg/config/config.go:36-77]() | Wrapper configuration for container and socket communication |

Sources: [backend/pkg/config/config.go:21-141](), [backend/cmd/pentagi/main.go:111-158](), [Dockerfile:55-123]()

## Technology Stack

### Backend Technologies

| Technology | Purpose | Reference |
|------------|---------|-----------|
| **Go** | Primary backend language | [backend/cmd/pentagi/main.go:1-38]() |
| **Gin** | HTTP web framework | [docker-compose.yml:25-33]() |
| **GORM** | Object-Relational Mapping | [backend/cmd/pentagi/main.go:138-142]() |
| **gqlgen** | GraphQL server generation | [backend/pkg/graph/subscriptions/]() |
| **pgvector-go** | Vector similarity search | [backend/cmd/pentagi/main.go:143-158]() |
| **Goose** | SQL migrations | [backend/cmd/pentagi/main.go:160-194]() |

### Frontend & Deployment

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Frontend** | React + Vite | Modern, responsive web interface [README.md:80-82]() |
| **Container** | Docker Compose / Alpine | Lightweight production runtime and orchestration [docker-compose.yml:1-151]() |
| **Database** | PostgreSQL + pgvector | Persistent storage for relational and semantic data [README.md:75-78]() |
| **Observability** | OpenTelemetry + Langfuse | Tracing, metrics, and LLM cost analytics [README.md:80-82]() |

Sources: [backend/cmd/pentagi/main.go:1-197](), [docker-compose.yml:1-151](), [README.md:58-82]()

## Configuration System

PentAGI is configured primarily through environment variables, supporting `.env` files for local development and Docker Compose for production deployment.

### Configuration Loading Process
The `NewConfig()` function in `pkg/config/config.go` [backend/pkg/config/config.go:104-124]() handles initialization:
1. Loads `.env` file using `godotenv`.
2. Parses environment variables into the `Config` struct using `caarlos0/env/v10`.
3. Validates mandatory fields such as `TENANT_ID` [backend/pkg/config/config.go:27-30]().

### Configuration Categories

| Category | Variables | Description |
|----------|-----------|-------------|
| **Core** | `DATA_DIR`, `DEBUG`, `TENANT_ID` | System paths and namespacing [backend/pkg/config/config.go:23-30]() |
| **LLM** | `OPEN_AI_KEY`, `ANTHROPIC_API_KEY`, etc. | Credentials for model providers [backend/pkg/config/config.go:100-114]() |
| **Docker** | `DOCKER_SOCKET`, `DOCKER_INSIDE_HOST` | Sandbox orchestration settings [backend/pkg/config/config.go:36-53]() |
| **Search** | `TAVILY_API_KEY`, `FIRECRAWL_API_KEY` | External information gathering keys [backend/docs/config.md:72-80]() |

Sources: [backend/pkg/config/config.go:21-141](), [backend/docs/config.md:1-100](), [.env.example:1-203]()

## Key Capabilities

### Multi-Provider LLM Support
PentAGI integrates with diverse LLM backends. It provides built-in configurations for OpenAI, Anthropic, Gemini, Bedrock, DeepSeek, GLM, Kimi, Qwen, and MiniMax [README.md:30-43](). It also supports custom OpenAI-compatible endpoints via `LLM_SERVER_URL` [.env.example:143-154]().

### Agent Supervision and Monitoring
The platform includes execution monitoring that prevents infinite loops or excessive tool usage by agents [backend/docs/config.md:90-93](). It tracks tool call limits via `MAX_GENERAL_AGENT_TOOL_CALLS` and `MAX_LIMITED_AGENT_TOOL_CALLS` [.env.example:200-203]().

### Automated Resource Management
PentAGI handles Docker image selection dynamically. It defaults to `debian:latest` but switches to specialized images like `vxcontrol/kali-linux` for penetration testing tasks [backend/pkg/config/config.go:66-67]().

### Advanced Observability
Through integration with **Langfuse**, PentAGI tracks every LLM interaction, providing visibility into token usage, latency, and costs [README.md:45-48](). **OpenTelemetry** integration enables system-wide tracing and metrics [backend/pkg/observability/otelclient_test.go:42-77]().

Sources: [README.md:30-82](), [backend/pkg/config/config.go:66-77](), [.env.example:143-203]()

---

# Page: System Architecture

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

# Page: Docker Deployment Architecture

# Docker Deployment Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [backend/cmd/installer/checker/checker_test.go](backend/cmd/installer/checker/checker_test.go)
- [backend/cmd/installer/processor/docker.go](backend/cmd/installer/processor/docker.go)
- [backend/cmd/installer/processor/fs.go](backend/cmd/installer/processor/fs.go)
- [backend/cmd/installer/processor/fs_test.go](backend/cmd/installer/processor/fs_test.go)
- [backend/cmd/installer/processor/logic.go](backend/cmd/installer/processor/logic.go)
- [backend/cmd/installer/wizard/controller/controller.go](backend/cmd/installer/wizard/controller/controller.go)
- [backend/cmd/installer/wizard/controller/controller_test.go](backend/cmd/installer/wizard/controller/controller_test.go)
- [backend/cmd/installer/wizard/locale/locale.go](backend/cmd/installer/wizard/locale/locale.go)
- [backend/cmd/installer/wizard/models/docker_form.go](backend/cmd/installer/wizard/models/docker_form.go)
- [backend/cmd/installer/wizard/models/llm_provider_form.go](backend/cmd/installer/wizard/models/llm_provider_form.go)
- [backend/cmd/installer/wizard/models/llm_provider_form_test.go](backend/cmd/installer/wizard/models/llm_provider_form_test.go)
- [backend/cmd/installer/wizard/models/server_settings_form.go](backend/cmd/installer/wizard/models/server_settings_form.go)
- [backend/docs/config.md](backend/docs/config.md)
- [backend/docs/docker.md](backend/docs/docker.md)
- [backend/docs/installer/installer-troubleshooting.md](backend/docs/installer/installer-troubleshooting.md)
- [backend/pkg/config/config.go](backend/pkg/config/config.go)
- [backend/pkg/config/config_test.go](backend/pkg/config/config_test.go)
- [backend/pkg/controller/assistant.go](backend/pkg/controller/assistant.go)
- [backend/pkg/controller/flow.go](backend/pkg/controller/flow.go)
- [backend/pkg/docker/client.go](backend/pkg/docker/client.go)
- [backend/pkg/docker/client_test.go](backend/pkg/docker/client_test.go)
- [backend/pkg/providers/bedrock/bedrock_test.go](backend/pkg/providers/bedrock/bedrock_test.go)
- [backend/pkg/tools/terminal.go](backend/pkg/tools/terminal.go)
- [backend/pkg/tools/terminal_test.go](backend/pkg/tools/terminal_test.go)
- [backend/pkg/tools/tools.go](backend/pkg/tools/tools.go)
- [docker-compose-graphiti.yml](docker-compose-graphiti.yml)
- [docker-compose-langfuse.yml](docker-compose-langfuse.yml)
- [docker-compose-observability.yml](docker-compose-observability.yml)
- [docker-compose.yml](docker-compose.yml)
- [examples/guides/installation_configuration.md](examples/guides/installation_configuration.md)

</details>



## Purpose and Scope

This document details PentAGI's Docker-based deployment architecture, including multi-compose orchestration strategies, network isolation models, optional service stacks (Graphiti, Langfuse, Observability), container runtimes, and build pipelines. PentAGI is designed as a self-hosted, sandboxed multi-agent system where all operations execute within isolated Docker environments [README.md:62-80]().

Sources: [README.md:62-80]()

---

## Multi-Compose Orchestration & Modular Stacks

PentAGI uses a modular Docker Compose architecture separating core runtime dependencies from optional auxiliary stacks. This modular design permits running a minimal standalone instance or a fully observable multi-service deployment.

| Compose File | Functional Stack | Deployment Mode |
|--------------|------------------|-----------------|
| `docker-compose.yml` | Core PentAGI (`pentagi`, `pgvector`, `scraper`) | Always required [examples/guides/installation_configuration.md:21-23]() |
| `docker-compose-graphiti.yml` | Knowledge graph stack (`graphiti`, `neo4j`) | Optional [README.md:82](), [examples/guides/installation_configuration.md:82]() |
| `docker-compose-langfuse.yml` | LLM observability stack (`langfuse`, `clickhouse`, `redis`, `minio`) | Optional [README.md:83](), [examples/guides/installation_configuration.md:83]() |
| `docker-compose-observability.yml`| Telemetry stack (`otel-collector`, `grafana`, `victoriametrics`, `jaeger`, `loki`) | Optional [README.md:84](), [examples/guides/installation_configuration.md:84]() |

The core compose file establishes shared bridge networks that optional stacks join [docker-compose.yml:13-23]().

```yaml
networks:
  pentagi-network:
    driver: bridge
    name: pentagi-network
  observability-network:
    driver: bridge
    name: observability-network
  langfuse-network:
    driver: bridge
    name: langfuse-network
```

Sources: [docker-compose.yml:1-23](), [README.md:82-84](), [examples/guides/installation_configuration.md:21-23](), [examples/guides/installation_configuration.md:82-84]()

---

## Network Topology & Isolation

The architecture isolates functional groups into dedicated bridge networks while allowing the central `pentagi` container to orchestrate calls across services. Multi-instance setups use the `TENANT_ID` configuration parameter to namespace database schemas, container names, and network interfaces [backend/pkg/config/config.go:27-29](), [.env.example:9-15]().

### Network Topology and Code Entity Mapping

Title: Network Topology Code Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CoreApp["Core Application Service"]
        VectorDB["Vector Database Storage"]
        ScraperSvc["Browser Scraper Cluster"]
        GraphSvc["Knowledge Graph Service"]
    end

    subgraph "CodeEntitySpace"
        ConfigStruct["config.Config struct"]
        TenantField["TenantID string"]
        DockerNetField["DockerNetwork string"]
        DockerClientImpl["NewDockerClient function"]
        ComposeYaml["docker-compose.yml definitions"]
    end

    CoreApp --> ConfigStruct
    VectorDB --> TenantField
    ScraperSvc --> DockerNetField
    GraphSvc --> DockerClientImpl
    
    ComposeYaml --> TenantField
```

Sources: [backend/pkg/config/config.go:27-29](), [backend/pkg/docker/client.go:133-160](), [docker-compose.yml:13-23](), [.env.example:9-15]()

---

## Core Stack Services

### PentAGI Main Application

The main application container (`pentagi`) acts as the API gateway, web server, and workflow orchestrator. It binds to local or external network interfaces and mounts the Docker socket for container provisioning [docker-compose.yml:25-33](), [docker-compose.yml:147]().

- **Image Reference:** `${PENTAGI_IMAGE:-vxcontrol/pentagi:latest}` [docker-compose.yml:26]()
- **Port Mapping:** `${PENTAGI_LISTEN_IP:-127.0.0.1}:${PENTAGI_LISTEN_PORT:-8443}:8443` [docker-compose.yml:33]()
- **Environment Initialization:** Loads comprehensive environment variables from `.env` via `godotenv` [backend/pkg/config/config.go:101-126](), [.env.example:1-203]()

Sources: [docker-compose.yml:25-33](), [backend/pkg/config/config.go:101-126](), [.env.example:1-203]()

### pgvector Storage

The `pgvector` service supplies PostgreSQL 16 extended with vector similarity support for agent memory and knowledge bases [README.md:75](), [.env.example:41]().

- **Image Reference:** `vxcontrol/pgvector:latest` [docker-compose.yml:27]()
- **Multi-Tenant Schema Support:** Configurable via `TENANT_ID`, `DATABASE_EXTENSIONS_SCHEMA`, and search path options [backend/docs/config.md:17-19]().

Sources: [README.md:75](), [docker-compose.yml:27](), [.env.example:41](), [backend/docs/config.md:17-19]()

### Browser Scraper

The `scraper` service runs a headless browser cluster to support web intelligence gathering [README.md:78](), [.env.example:29]().

- **Image Reference:** `vxcontrol/scraper:latest` [docker-compose.yml:29]()
- **Endpoint Configuration:** Mapped through `SCRAPER_PUBLIC_URL` and `SCRAPER_PRIVATE_URL` [backend/pkg/config/config.go:96-97](), [docker-compose.yml:143-144]()

Sources: [README.md:78](), [docker-compose.yml:29](), [backend/pkg/config/config.go:96-97](), [docker-compose.yml:143-144]()

---

## Sandbox Management & Worker Docker Architecture

PentAGI provisions ephemeral sandboxes for executing penetration testing tools (`nmap`, `sqlmap`, etc.) via the `DockerClient` interface [backend/pkg/docker/client.go:76-111]().

### Sandbox Lifecycle and Code Entity Mapping

Title: Sandbox Lifecycle Code Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        FlowExecution["Flow Task Execution"]
        SandboxContainer["Ephemeral Tool Sandbox"]
        HostDaemon["Docker Daemon Socket"]
    end

    subgraph "CodeEntitySpace"
        ClientInterface["DockerClient interface"]
        RunMethod["RunContainer function"]
        StopMethod["StopContainer function"]
        CleanupMethod["Cleanup function"]
        NewClientFunc["NewDockerClient function"]
    end

    FlowExecution --> RunMethod
    SandboxContainer --> StopMethod
    HostDaemon --> NewClientFunc
    
    NewClientFunc --> ClientInterface
    RunMethod --> CleanupMethod
```

- **Client Initialization:** `NewDockerClient` sets up absolute data directories, inspects Docker daemon info, and configures socket paths [backend/pkg/docker/client.go:133-172]().
- **Sandbox Isolation:** `DOCKER_INSIDE` enables containerized execution, while `DOCKER_NET_ADMIN` grants network configuration capabilities (`NET_ADMIN`) to sandboxes [backend/pkg/config/config.go:36-37]().
- **Port Allocation:** `GetPrimaryContainerPorts` computes dedicated host port ranges per flow using `DOCKER_PORTS_BASE` (default 28000) [backend/pkg/docker/client.go:119-131](), [.env.example:17-19]().

Sources: [backend/pkg/docker/client.go:76-172](), [backend/pkg/config/config.go:36-37](), [.env.example:17-19]()

---

## Multi-Stage Build Pipeline

The `Dockerfile` employs a multi-stage build process to segregate build dependencies from the minimal production runtime image [Dockerfile:1-200]().

Title: Multi-Stage Build Pipeline

```mermaid
graph LR
    subgraph "FrontendCompiler"
        NodeBase["node:24.17.0-slim"]
        PnpmBuild["pnpm run build"]
    end

    subgraph "ApiBuilder"
        GoBase["golang:1.26-bookworm"]
        GoBuild["go build commands"]
    end

    subgraph "ProductionRuntime"
        AlpineBase["alpine:3.23.5"]
        CopyArtifacts["COPY static assets"]
        EntryPoint["ENTRYPOINT entrypoint.sh"]
    end

    NodeBase --> PnpmBuild
    GoBase --> GoBuild
    PnpmBuild --> CopyArtifacts
    GoBuild --> CopyArtifacts
    CopyArtifacts --> EntryPoint
```

1. **Frontend Build:** Uses `node:24.17.0-slim` with `corepack` and `pnpm` to compile the React application into static assets [Dockerfile:6-51]().
2. **Backend Build:** Uses `golang:1.26-bookworm` with static compilation (`CGO_ENABLED=0`) to build the core binary and auxiliary test tools (`ctester`, `etester`, `ftester`) [Dockerfile:55-123]().
3. **Runtime Image:** Built on `alpine:3.23.5`, creating a non-privileged system user mapped to the host Docker group (GID 998) [Dockerfile:130-133](), [docker-compose.yml:40]().

Sources: [Dockerfile:1-200](), [docker-compose.yml:40]()

---

## Deployment Modes & Interactive Installer

PentAGI supports two primary deployment pathways:
1. **Manual Compose Deployment:** Operators configure `.env` manually and invoke `docker compose up -d` using core and optional compose files [examples/guides/installation_configuration.md:21-23](), [examples/guides/installation_configuration.md:82-86]().
2. **Interactive TUI Installer:** The installer utility (`cmd/installer`) validates system checks (Docker daemon availability, permissions, CPU/RAM/Disk resources) and assists with configuration before deploying the stack [backend/cmd/installer/wizard/locale/locale.go:60-65](), [backend/cmd/installer/wizard/locale/locale.go:110-134](), [examples/guides/installation_configuration.md:15-17]().

Sources: [backend/cmd/installer/wizard/locale/locale.go:60-65](), [backend/cmd/installer/wizard/locale/locale.go:110-134](), [examples/guides/installation_configuration.md:15-17](), [examples/guides/installation_configuration.md:21-23](), [examples/guides/installation_configuration.md:82-86]()

---

# Page: Data Model & Database Schema

# Data Model & Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/pkg/controller/flows.go](backend/pkg/controller/flows.go)
- [backend/pkg/controller/flows_test.go](backend/pkg/controller/flows_test.go)
- [backend/pkg/database/assistants.sql.go](backend/pkg/database/assistants.sql.go)
- [backend/pkg/database/converter/converter.go](backend/pkg/database/converter/converter.go)
- [backend/pkg/database/flows.sql.go](backend/pkg/database/flows.sql.go)
- [backend/pkg/database/knowledge.sql.go](backend/pkg/database/knowledge.sql.go)
- [backend/pkg/database/knowledge/knowledge.go](backend/pkg/database/knowledge/knowledge.go)
- [backend/pkg/database/knowledge/knowledge_test.go](backend/pkg/database/knowledge/knowledge_test.go)
- [backend/pkg/database/providers.sql.go](backend/pkg/database/providers.sql.go)
- [backend/pkg/database/querier.go](backend/pkg/database/querier.go)
- [backend/pkg/graph/context_test.go](backend/pkg/graph/context_test.go)
- [backend/pkg/graph/generated.go](backend/pkg/graph/generated.go)
- [backend/pkg/graph/model/models_gen.go](backend/pkg/graph/model/models_gen.go)
- [backend/pkg/graph/resolver.go](backend/pkg/graph/resolver.go)
- [backend/pkg/graph/schema.graphqls](backend/pkg/graph/schema.graphqls)
- [backend/pkg/graph/schema.resolvers.go](backend/pkg/graph/schema.resolvers.go)
- [backend/pkg/graph/schema.resolvers_test.go](backend/pkg/graph/schema.resolvers_test.go)
- [backend/pkg/providers/provider.go](backend/pkg/providers/provider.go)
- [backend/pkg/providers/provider_test.go](backend/pkg/providers/provider_test.go)
- [backend/pkg/providers/tester/mock/provider.go](backend/pkg/providers/tester/mock/provider.go)
- [backend/pkg/server/services/graphql.go](backend/pkg/server/services/graphql.go)
- [backend/pkg/server/services/knowledge_test.go](backend/pkg/server/services/knowledge_test.go)
- [backend/sqlc/models/flows.sql](backend/sqlc/models/flows.sql)
- [backend/sqlc/models/knowledge.sql](backend/sqlc/models/knowledge.sql)
- [frontend/graphql-schema.graphql](frontend/graphql-schema.graphql)
- [frontend/src/graphql/types.ts](frontend/src/graphql/types.ts)

</details>



This page documents PentAGI's PostgreSQL schema, entity relationships, and persistence layer implementation. The system uses PostgreSQL with the `pgvector` extension to handle both relational data and high-dimensional vector embeddings for AI memory, knowledge documents, user resources, and comprehensive logging tables.

Sources: [backend/pkg/database/database.go:126-136](), [backend/pkg/database/querier.go:1-12]()

## Database Architecture Overview

PentAGI persists data in a PostgreSQL 15+ database. The schema is managed via migrations and accessed through type-safe Go code generated by `sqlc` [backend/pkg/database/querier.go:1-5]().

### Database Technology Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Database** | PostgreSQL 15+ | Primary relational and vector storage. |
| **Vector Extension** | `pgvector` | Vector similarity search for agent memory and knowledge retrieval [backend/pkg/database/knowledge/knowledge.go:20-21](). |
| **Query Generation** | `sqlc` | Generates type-safe Go code from SQL queries [backend/pkg/database/querier.go:1-5](). |
| **Connection Pool** | `database/sql` | Standard Go SQL connection pooling for relational queries [backend/pkg/database/database.go:126-136](). |

Sources: [backend/pkg/database/database.go:126-136](), [backend/pkg/database/querier.go:1-12](), [backend/pkg/database/knowledge/knowledge.go:20-21]()

### Natural Language to Code Entity Space: Flow Persistence

This diagram bridges conceptual user actions to the specific Go functions and database operations used to persist workflow data.

```mermaid
graph TD
    subgraph "Natural-Language-Space"
        ["User-creates-a-Flow"] --> ["API-Gateway"]
        ["User-inputs-Prompt"] --> ["GraphQL-Resolver"]
    end

    subgraph "Code-Entity-Space"
        ["mutationResolver.CreateFlow"] --> ["flowController.CreateFlow"]
        ["flowController.CreateFlow"] --> ["database.Querier.CreateFlow"]
        ["mutationResolver.PutUserInput"] --> ["FlowProvider.PutInput"]
    end

    subgraph "Database-Space"
        ["TABLE-flows"]
        ["TABLE-tasks"]
        ["TABLE-msglogs"]
    end

    ["database.Querier.CreateFlow"] --> ["TABLE-flows"]
    ["flowController.CreateFlow"] --> ["TABLE-tasks"]
    ["FlowProvider.PutInput"] --> ["TABLE-msglogs"]
```

Sources: [backend/pkg/graph/schema.resolvers.go:34-145](), [backend/pkg/database/querier.go:25-45]()

## Core Database Schema & Entities

The schema follows a hierarchical data model optimized for autonomous penetration testing workflows, supporting user accounts, resource tracking, knowledge management, and dense execution logging.

### Identity, Access & Resources (IAM)
*   **Users**: Stores user identity, authentication hashes, and system privilege levels [backend/pkg/database/querier.go:43-43]().
*   **API Tokens**: Stores bearer tokens (`ApiToken`) with TTL and status tracking for programmatic access, linked directly to users [backend/pkg/graph/model/models_gen.go:12-22]().
*   **Providers**: Custom LLM provider configurations (API keys, base URLs, model selection) tailored per user [backend/pkg/database/providers.sql.go:13-30]().
*   **User Resources**: Blob and file references (`UserResource`) managed by users for penetration testing input data [frontend/graphql-schema.graphql:115-124]().

Sources: [backend/pkg/database/querier.go:14-44](), [backend/pkg/graph/model/models_gen.go:12-35](), [frontend/graphql-schema.graphql:115-124]()

### Workflow & Execution Tables
These tables track the structural hierarchy of testing sessions:

| Table | Role | Purpose |
|-------|------|---------|
| `flows` | Top-level workflow | Root container for a pentest session. Stores provider name, type, and execution status [backend/pkg/database/converter/converter.go:34-49](). |
| `tasks` | Major testing phases | High-level operational goals (e.g., enumeration, exploitation) [backend/pkg/database/querier.go:40-40](). |
| `subtasks` | Atomic units | Specific agent execution assignments within a task [backend/pkg/database/querier.go:39-39](). |
| `assistants` | Interactive AI | Secondary interactive AI sessions spawned within a flow for targeted user queries [backend/pkg/database/querier.go:27-27](). |
| `containers` | Execution environment | Docker container lifecycle tracking for sandboxed tool execution [backend/pkg/database/querier.go:29-29](). |

Sources: [backend/pkg/database/querier.go:27-40](), [backend/pkg/database/converter/converter.go:34-49]()

### Knowledge Management & Vector Store
PentAGI integrates `pgvector` (`langchain_pg_embedding`) to provide long-term semantic memory and guide documentation.
*   **Knowledge Documents**: Stored with high-dimensional embedding vectors and rich metadata (`knowledgeMeta`) including `doc_type`, `user_id`, `flow_id`, `task_id`, `subtask_id`, `question`, `description`, `guide_type`, `answer_type`, `code_lang`, and manual flags [backend/pkg/database/knowledge/knowledge.go:100-114]().
*   **Vector Operations**: Supports semantic similarity searches (`SearchKnowledgeDocuments`), admin/user listing, and cascading vector purging upon flow deletion [backend/pkg/database/querier.go:52-56]().

Sources: [backend/pkg/database/knowledge/knowledge.go:35-114](), [backend/pkg/database/querier.go:52-56]()

### Logging & Observability Tables
PentAGI maintains a comprehensive audit trail across multiple logging dimensions:

*   **Msgchain**: Conversation message chain groupings for LLM contexts [backend/pkg/database/querier.go:32-32]().
*   **Msglog**: Individual messages within a chain, recording prompt/answer content, "thinking" blocks, and result formats [backend/pkg/database/querier.go:33-33]().
*   **Assistantlog**: Log entries specific to interactive assistant sessions [backend/pkg/database/querier.go:28-28]().
*   **Agentlog**: Tracks internal agent transitions, initiators, executors, and results [backend/pkg/database/querier.go:26-26]().
*   **Termlog**: Captures real-time terminal command outputs (`stdin`, `stdout`, `stderr`) from sandboxed containers [backend/pkg/database/querier.go:41-41]().
*   **Toolcall**: Logs specific function invocations, call IDs, status, and arguments [backend/pkg/database/querier.go:42-42]().
*   **SearchLog**: Records external search engine queries (e.g., Google, DuckDuckGo) and results [backend/pkg/database/querier.go:38-38]().
*   **VectorStoreLog**: Tracks vector store operations (`retrieve`, `store`), queries, and filters [backend/pkg/database/querier.go:46-46]().
*   **Screenshot**: Captures browser UI states and target application screenshots during testing [backend/pkg/database/querier.go:37-37]().

Sources: [backend/pkg/database/querier.go:26-46]()

## Entity Relationship & Data Flow

The following ER diagram maps how data flows and relates across core database entities and logging tables.

```mermaid
erDiagram
    "database.User" ||--o{ "database.Flow" : "owns"
    "database.User" ||--o{ "database.ApiToken" : "has"
    "database.User" ||--o{ "database.UserResource" : "manages"
    "database.Flow" ||--o{ "database.Task" : "contains"
    "database.Task" ||--o{ "database.Subtask" : "contains"
    "database.Flow" ||--o{ "database.Assistant" : "has"
    "database.Flow" ||--o{ "database.Container" : "runs_in"
    "database.Flow" ||--o{ "database.Msgchain" : "records"
    "database.Msgchain" ||--o{ "database.Msglog" : "history"
    "database.Subtask" ||--o{ "database.Toolcall" : "triggers"
    "database.Container" ||--o{ "database.Termlog" : "outputs"
    "database.Flow" ||--o{ "database.Screenshot" : "captures"

    "database.Flow" {
        int64 id
        int64 user_id
        string title
        string status
        string model_provider_name
    }
    "database.ApiToken" {
        int64 id
        string token_id
        int64 user_id
        int ttl
    }
    "database.UserResource" {
        int64 id
        int64 user_id
        string name
        string path
    }
```

Sources: [backend/pkg/database/querier.go:12-47](), [backend/pkg/database/converter/converter.go:34-49](), [frontend/graphql-schema.graphql:115-124]()

## Natural Language Space to Code Entity Space: Knowledge & Resources

This second diagram illustrates how user-facing knowledge management and resource actions map to backend database calls and vector operations.

```mermaid
graph TD
    subgraph "Natural-Language-Space"
        ["User-searches-Knowledge"] --> ["GraphQL-Query"]
        ["Agent-stores-Memory"] --> ["VectorStore-Client"]
    end

    subgraph "Code-Entity-Space"
        ["KnowledgeStore.SearchDocuments"] --> ["database.Querier.SearchKnowledgeDocuments"]
        ["knowledgeStore.CreateDocument"] --> ["database.Querier.InsertKnowledgeDocument"]
        ["mutationResolver.CreateUserResource"] --> ["resources.Manager.Create"]
    end

    subgraph "Database-Space"
        ["TABLE-langchain_pg_embedding"]
        ["TABLE-user_resources"]
    end

    ["database.Querier.SearchKnowledgeDocuments"] --> ["TABLE-langchain_pg_embedding"]
    ["database.Querier.InsertKnowledgeDocument"] --> ["TABLE-langchain_pg_embedding"]
    ["resources.Manager.Create"] --> ["TABLE-user_resources"]
```

Sources: [backend/pkg/database/knowledge/knowledge.go:35-59](), [backend/pkg/database/querier.go:30-46]()

## Data Access Layer & Lifecycle Management

The `database.Querier` interface serves as the primary abstraction layer for all persistence interactions [backend/pkg/database/querier.go:12-12]().

### Provider Reference Integrity & Cascading Updates
PentAGI permits users to override default LLM provider configurations. When a provider is renamed or deleted, the controller layer ensures cascading updates across dependent records:
*   **Idempotent Renaming**: Updates associated flows and assistants when a user provider name changes.
*   **Safe Deletion**: Validates whether a deleted provider was shadowing a built-in default, reassigning flows appropriately when removed.

### Analytics & Statistics Queries
The backend executes complex aggregations to support UI metrics and monitoring dashboards:
*   `GetFlowsStatsByDayLastWeek`: Produces time-series statistics for workflow execution [backend/sqlc/models/flows.sql:118-132]().
*   `GetAllFlowsUsageStats` / `GetAllFlowsToolcallsStats`: Summarize token consumption, API costs, and tool invocation frequencies across flows [backend/pkg/database/querier.go:82-83]().

### Memory Cleanup & Vector Purging
When a flow is deleted, the system performs targeted cleanup of long-term memory to reclaim storage:
*   `DeleteFlowMemoryDocuments`: Removes all memory-type embedding documents associated with a specific flow ID from the `pgvector` store [backend/pkg/database/querier.go:52-56]().
*   **Soft Deletion**: Core entities utilize status fields and timestamps to maintain historical auditability while isolating deleted records from active queries.

Sources: [backend/pkg/database/querier.go:52-108](), [backend/pkg/database/knowledge/knowledge.go:35-59]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [backend/cmd/ctester/main.go](backend/cmd/ctester/main.go)
- [backend/cmd/ctester/report.go](backend/cmd/ctester/report.go)
- [backend/cmd/installer/wizard/controller/controller.go](backend/cmd/installer/wizard/controller/controller.go)
- [backend/cmd/installer/wizard/locale/locale.go](backend/cmd/installer/wizard/locale/locale.go)
- [backend/cmd/installer/wizard/models/server_settings_form.go](backend/cmd/installer/wizard/models/server_settings_form.go)
- [backend/docs/config.md](backend/docs/config.md)
- [backend/docs/installer/installer-troubleshooting.md](backend/docs/installer/installer-troubleshooting.md)
- [backend/docs/llms_how_to.md](backend/docs/llms_how_to.md)
- [backend/pkg/config/config.go](backend/pkg/config/config.go)
- [backend/pkg/config/config_test.go](backend/pkg/config/config_test.go)
- [backend/pkg/database/converter/converter_test.go](backend/pkg/database/converter/converter_test.go)
- [backend/pkg/providers/anthropic/anthropic.go](backend/pkg/providers/anthropic/anthropic.go)
- [backend/pkg/providers/bedrock/bedrock.go](backend/pkg/providers/bedrock/bedrock.go)
- [backend/pkg/providers/pconfig/config.go](backend/pkg/providers/pconfig/config.go)
- [backend/pkg/providers/pconfig/config_test.go](backend/pkg/providers/pconfig/config_test.go)
- [docker-compose-langfuse.yml](docker-compose-langfuse.yml)
- [docker-compose.yml](docker-compose.yml)
- [examples/guides/installation_configuration.md](examples/guides/installation_configuration.md)

</details>



## Purpose and Scope

This document describes PentAGI's configuration management system, including how configuration values are loaded from environment variables, the structure of the `Config` type, provider configuration files, and how configuration propagates throughout the backend application. PentAGI uses a robust environment-driven configuration model supported by a TUI-based installer for initial setup. For detailed descriptions of individual configuration options and their effects on system behavior, see the comprehensive configuration guide at [backend/docs/config.md:1-75]().

Sources: [backend/docs/config.md:1-75]()

---

## Configuration Loading Architecture

PentAGI uses a layered configuration system that loads values from multiple sources with a defined precedence order, primarily utilizing the `godotenv` and `caarlos0/env` packages.

### Configuration Loading Flow

The following diagram illustrates how the `NewConfig` function assembles system configuration from disparate sources into the central `Config` entity.

```mermaid
graph TB
    subgraph "Natural Language Space"
    EnvFile[".env File"]
    EnvVars["OS Environment Variables"]
    Defaults["Struct Tag Defaults"]
    DataDir["$DATA_DIR/installation_id"]
    end

    subgraph "Code Entity Space"
    LoadDotEnv["godotenv.Load()"]
    ParseEnv["env.ParseWithOptions()"]
    ConfigStruct["config.Config struct"]
    EnsureID["ensureInstallationID()"]
    EnsureLicense["ensureLicenseKey()"]
    end

    EnvFile -- "Loads into OS env" --> LoadDotEnv
    EnvVars -- "Precedence: Env > Default" --> ParseEnv
    Defaults -- "envDefault tags" --> ParseEnv
    ParseEnv -- "Populates" --> ConfigStruct
    
    ConfigStruct --> EnsureID
    ConfigStruct --> EnsureLicense
    
    EnsureID -- "Read/Write if missing" --> DataDir
    
    DataDir --> FinalConfig["Final Config Object"]
    EnsureID --> FinalConfig
    EnsureLicense --> FinalConfig
```

**Sources:** [backend/pkg/config/config.go:96-123](), [backend/docs/config.md:91-119]()

The `NewConfig()` function in [backend/pkg/config/config.go:104-123]() orchestrates configuration loading:

1. **Environment File Loading**: `godotenv.Load()` [backend/pkg/config/config.go:105]() loads the `.env` file into the process environment.
2. **Struct Parsing**: `env.ParseWithOptions()` [backend/pkg/config/config.go:108-118]() parses environment variables into the `Config` struct. It includes a custom parser for `*url.URL` types to handle service endpoints [backend/pkg/config/config.go:110-116]().
3. **Default Values**: The `envDefault` tags in the `Config` struct definition provide fallback values if neither the environment nor the `.env` file specifies a value [backend/pkg/config/config.go:21-68]().

### Environment Variable Precedence

| Priority | Source | Implementation |
| :--- | :--- | :--- |
| 1 (Highest) | OS Environment Variables | Standard `os.Getenv` via `env` package |
| 2 | `.env` File | Loaded via `godotenv.Load()` |
| 3 (Lowest) | Struct Tag Defaults | Defined via `envDefault` tags in `Config` struct |

**Sources:** [backend/pkg/config/config.go:21-123](), [backend/docs/config.md:91-119]()

---

## Configuration Structure

The `Config` struct in [backend/pkg/config/config.go:21-141]() organizes configuration into logical categories, mapping to the application's environment variables.

### Key Configuration Categories

| Category | Primary Fields | Purpose |
| :--- | :--- | :--- |
| **Core System** | `Debug`, `DataDir`, `TenantID` | Database connection, storage, and multi-tenancy [backend/pkg/config/config.go:23-29]() |
| **Container Runtime** | `DockerInside`, `DockerSocket`, `DockerPortsBase` | Configuration for the sandboxed execution environment [backend/pkg/config/config.go:36-65]() |
| **API Server** | `ServerPort`, `ServerHost`, `ServerUseSSL` | Network listener settings for the backend [backend/pkg/config/config.go:79-84]() |
| **LLM Providers** | `OpenAIKey`, `AnthropicAPIKey`, `GeminiAPIKey` | Credentials for various AI model backends [backend/pkg/config/config.go:100-114]() |
| **Summarizer** | `SummarizerPreserveLast`, `SummarizerMaxQABytes` | Tuning parameters for message chain compression [backend/pkg/config/config.go:126-133]() |

**Sources:** [backend/pkg/config/config.go:21-141](), [backend/docs/config.md:12-75]()

---

## .env File Structure

The `.env.example` file [.env.example:1-203]() serves as the authoritative template. It organizes variables into logical sections for different service stacks, core runtimes, and LLM providers.

### Variable Naming Conventions

PentAGI follows these naming patterns for environment variables:

| Pattern | Example | Purpose |
| :--- | :--- | :--- |
| `*_URL` | `OPEN_AI_SERVER_URL` | Service endpoints or connection strings [.env.example:77]() |
| `*_KEY` | `OPEN_AI_KEY` | API authentication keys [.env.example:76]() |
| `*_CONFIG_PATH` | `LLM_SERVER_CONFIG_PATH` | YAML configuration file paths [.env.example:148]() |
| `DOCKER_*` | `DOCKER_SOCKET` | Container environment settings [.env.example:25]() |

**Sources:** [.env.example:1-203]()

---

## Provider Configuration Files & Management

LLM providers are initialized using credentials from the environment. While basic connectivity is handled via environment variables, advanced per-agent model selection and runtime configurations can be provided using external YAML files.

### Configuration Source Mapping

The following diagram bridges environment variables and configuration files to the internal code entities that consume them.

```mermaid
graph LR
    subgraph "Natural Language Space"
    EnvVars["Environment Variables"]
    YAML["Provider YAML Config"]
    Secrets["Secret Patterns (Regex)"]
    end

    subgraph "Code Entity Space"
    ConfigStruct["config.Config struct"]
    LLMProvider["llms.Provider implementation"]
    CallUsage["pconfig.CallUsage"]
    end

    EnvVars -- "Parsed into" --> ConfigStruct
    YAML -- "Overrides" --> LLMProvider
    ConfigStruct -- "Initializes" --> LLMProvider
    LLMProvider -- "Reports Usage" --> CallUsage
    ConfigStruct -- "Generates" --> Secrets
```

**Sources:** [backend/pkg/config/config.go:21-141](), [backend/pkg/providers/pconfig/config.go:16-125](), [backend/docs/config.md:24-35]()

### YAML Configuration Loading
For providers like Ollama or Custom OpenAI-compatible endpoints, PentAGI supports external YAML configuration files specified via variables such as `LLM_SERVER_CONFIG_PATH` or `OLLAMA_SERVER_CONFIG_PATH` [backend/pkg/config/config.go:140-162](). These files allow granular control over model parameters (temperature, max tokens) for each of the specialized agent types defined in `ProviderOptionsType` [backend/pkg/providers/pconfig/config.go:141-173]().

Sources: [backend/pkg/config/config.go:140-162](), [backend/pkg/providers/pconfig/config.go:141-173]()

---

## Security, Secret Management & Multi-Tenancy

### Secret Pattern Generation
The `Config` struct provides a `GetSecretPatterns()` method [backend/pkg/config/config_test.go:39-44]() that generates a list of regex patterns based on currently configured sensitive values (API keys, database passwords, license keys). This is used by the system to redact sensitive information from logs and audit traces.

Sources: [backend/pkg/config/config_test.go:17-45]()

### Multi-Instance Deployment (`TENANT_ID`)
The `TENANT_ID` variable namespaces externally-visible artifacts, including PostgreSQL schemas, Docker object names, and Graphiti group IDs [backend/pkg/config/config.go:27-29](). This allows multiple distinct instances to share external resources safely [backend/docs/config.md:13-20]().

Sources: [backend/pkg/config/config.go:27-29](), [backend/docs/config.md:13-20]()

---

## Installer and System Checks

Before the application starts, the installer and its `checker` package verify the execution environment.

### Prerequisite Validation
The validation workflow performs several critical checks:
1. **Environment File**: Verifies the presence and readability of the `.env` file [backend/cmd/installer/wizard/locale/locale.go:90-98]().
2. **Docker API**: Ensures the Docker daemon is reachable and meets version requirements [backend/cmd/installer/wizard/locale/locale.go:147-155]().
3. **System Resources**: Checks for minimum compute resources and write permissions [backend/cmd/installer/wizard/locale/locale.go:101-107]().
4. **Docker Compose**: Validates that the Docker Compose v2 plugin is available [backend/cmd/installer/wizard/locale/locale.go:157-164]().

Sources: [backend/cmd/installer/wizard/locale/locale.go:90-164](), [backend/cmd/installer/wizard/controller/controller.go:120-135]()

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/app.tsx](frontend/src/app.tsx)
- [frontend/src/components/layouts/main/main-sidebar.test.tsx](frontend/src/components/layouts/main/main-sidebar.test.tsx)
- [frontend/src/components/layouts/main/main-sidebar.tsx](frontend/src/components/layouts/main/main-sidebar.tsx)
- [frontend/src/components/layouts/settings/settings-sidebar.test.tsx](frontend/src/components/layouts/settings/settings-sidebar.test.tsx)
- [frontend/src/components/layouts/settings/settings-sidebar.tsx](frontend/src/components/layouts/settings/settings-sidebar.tsx)
- [frontend/src/components/shared/document-title.test.tsx](frontend/src/components/shared/document-title.test.tsx)
- [frontend/src/components/shared/document-title.tsx](frontend/src/components/shared/document-title.tsx)
- [frontend/src/components/shared/markdown-editor/markdown-editor-link-edit-form.tsx](frontend/src/components/shared/markdown-editor/markdown-editor-link-edit-form.tsx)
- [frontend/src/components/shared/markdown-editor/markdown-editor-toolbar-button.tsx](frontend/src/components/shared/markdown-editor/markdown-editor-toolbar-button.tsx)
- [frontend/src/components/shared/markdown-editor/markdown-editor-toolbar-heading.tsx](frontend/src/components/shared/markdown-editor/markdown-editor-toolbar-heading.tsx)
- [frontend/src/components/shared/markdown-editor/markdown-editor-toolbar-list.tsx](frontend/src/components/shared/markdown-editor/markdown-editor-toolbar-list.tsx)
- [frontend/src/components/shared/markdown-editor/markdown-editor-toolbar-table.tsx](frontend/src/components/shared/markdown-editor/markdown-editor-toolbar-table.tsx)
- [frontend/src/lib/route-titles/apollo-title.test.tsx](frontend/src/lib/route-titles/apollo-title.test.tsx)
- [frontend/src/lib/route-titles/apollo-title.tsx](frontend/src/lib/route-titles/apollo-title.tsx)
- [frontend/src/lib/route-titles/format-prompt-id.ts](frontend/src/lib/route-titles/format-prompt-id.ts)
- [frontend/src/lib/route-titles/index.ts](frontend/src/lib/route-titles/index.ts)
- [frontend/src/lib/route-titles/render-title.tsx](frontend/src/lib/route-titles/render-title.tsx)
- [frontend/src/lib/routes.ts](frontend/src/lib/routes.ts)

</details>



## Overview

The Frontend Application is a React-based single-page application (SPA) providing the user interface for PentAGI. Built with React 19, TypeScript, Vite, and Apollo Client, it delivers a responsive, type-safe interface for managing AI-powered penetration testing workflows [frontend/src/app.tsx:1-36](). The application orchestrates global providers, declarative routing via React Router (`createBrowserRouter`), and dynamic document titles linked to Apollo Client caches [frontend/src/app.tsx:112-172](), [frontend/src/components/shared/document-title.tsx:36-57]().

The application routing and state initialization are anchored in `frontend/src/app.tsx`, where `RootLayout` wraps global context providers such as `UserProvider`, `FavoritesProvider`, `TemplatesProvider`, and `ResourcesProvider` [frontend/src/app.tsx:112-131](). Protected routes enforce system settings, version information, provider registries, and sidebar flow contexts before rendering the primary application layout [frontend/src/app.tsx:75-89]().

```mermaid
graph TB
    subgraph "Natural Language Space: Root Application Setup"
        A["Root Layout & Global Context"] --> B["Protected Application Shell"]
        B --> C["Feature Layouts & Subroutes"]
    end

    subgraph "Code Entity Space: Router and Providers [frontend/src/app.tsx]"
        Root["RootLayout [frontend/src/app.tsx:112-131]"] --> User["UserProvider [frontend/src/app.tsx:114]"]
        User --> ProtApp["ProtectedAppLayout [frontend/src/app.tsx:75-89]"]
        ProtApp --> SysSet["SystemSettingsProvider [frontend/src/app.tsx:78]"]
        SysSet --> Provs["ProvidersProvider [frontend/src/app.tsx:80]"]
        Provs --> Router["createBrowserRouter [frontend/src/app.tsx:133]"]
    end

    style Root fill:#fff,stroke:#333,stroke-width:2px
    style User fill:#fff,stroke:#333,stroke-width:2px
    style ProtApp fill:#fff,stroke:#333,stroke-width:2px
    style SysSet fill:#fff,stroke:#333,stroke-width:2px
    style Provs fill:#fff,stroke:#333,stroke-width:2px
    style Router fill:#fff,stroke:#333,stroke-width:2px
```

**Sources:** [frontend/src/app.tsx:1-172](), [frontend/src/components/shared/document-title.tsx:36-57]()

---

## Routing, Navigation, and Document Titles

Client-side navigation is managed through React Router v7 routes configured in `frontend/src/app.tsx` [frontend/src/app.tsx:133-172](). Dynamic browser titles are synchronized with route handles using `DocumentTitle` [frontend/src/components/shared/document-title.tsx:36-57](), which evaluates static titles, parameter-derived resolvers [frontend/src/lib/route-titles/index.ts:62-64](), or reactive Apollo cache lookups via `apolloTitle()` [frontend/src/lib/route-titles/apollo-title.tsx:55-69]().

```mermaid
graph TB
    subgraph "Natural Language Space: Dynamic Title Resolution"
        R1["Route Navigation Event"] --> R2["Match Route Handle"]
        R2 --> R3["Resolve Static / Parameterized / Apollo Title"]
        R3 --> R4["Update Document Header Title"]
    end

    subgraph "Code Entity Space: Title Subsystem [frontend/src/lib/route-titles/]"
        Matches["useMatches [frontend/src/components/shared/document-title.tsx:37]"] --> DocTitle["DocumentTitle [frontend/src/components/shared/document-title.tsx:36]"]
        DocTitle --> Reg["routeTitles [frontend/src/lib/route-titles/index.ts:36]"]
        Reg --> ApolloT["apolloTitle [frontend/src/lib/route-titles/apollo-title.tsx:55]"]
        ApolloT --> Cache["useQuery cache-only [frontend/src/lib/route-titles/apollo-title.tsx:60]"]
    end

    style Matches fill:#fff,stroke:#333,stroke-width:2px
    style DocTitle fill:#fff,stroke:#333,stroke-width:2px
    style Reg fill:#fff,stroke:#333,stroke-width:2px
    style ApolloT fill:#fff,stroke:#333,stroke-width:2px
    style Cache fill:#fff,stroke:#333,stroke-width:2px
```

**Sources:** [frontend/src/components/shared/document-title.tsx:36-57](), [frontend/src/lib/route-titles/index.ts:36-99](), [frontend/src/lib/route-titles/apollo-title.tsx:55-69]()

---

## Frontend Architecture Child Pages

For comprehensive technical documentation on specific subsystems, refer to the following child pages:

- **3.1 Technology Stack & Build Pipeline** — Detail the frontend dependencies (React, Vite, TypeScript), code-splitting, build scripts, unit testing setup, and package management. For details, see [Technology Stack & Build Pipeline](#3.1).
- **3.2 GraphQL Integration & Type System** — Explain Apollo Client setup, GraphQL schema, codegen type generation, subscriptions for real-time updates, and query/mutation patterns. For details, see [GraphQL Integration & Type System](#3.2).
- **3.3 Provider & Settings Management** — Document the provider configuration UI, agent settings, prompt customization, account settings and API token management interface. For details, see [Provider & Settings Management](#3.3).
- **3.4 Report Generation & PDF Export** — Explain the markdown-to-PDF conversion system, report templates, and document generation workflow. For details, see [Report Generation & PDF Export](#3.4).
- **3.5 Markdown Editor Subsystem** — Document the TipTap/Marked-based rich markdown editor: round-trip-stable parsing, custom extensions, table pipe escaping, paste handling, toolbar, variable highlighting, and its test corpus. For details, see [Markdown Editor Subsystem](#3.5).
- **3.6 Entity Pages, Tables & Shared UI Components** — Document the list/detail entity pages (flows, templates, knowledges, resources), the DataTable with virtualization and persisted state, search inputs, detail navigation, inline edit, terminal viewer, and the shadcn/Radix UI primitive library. For details, see [Entity Pages, Tables & Shared UI Components](#3.6).
- **3.7 File Manager & Resources UI** — Explain the hierarchical file manager component (selection, expansion, drag-and-drop, sorting), flow files panel, upload validation, pull/promote/move/copy dialogs, and the resources provider. For details, see [File Manager & Resources UI](#3.7).
- **3.8 Dashboard & Flow Workspace UI** — Document the analytics dashboard (charts, metric cards, date ranges) and the flow workspace tabs: messages, agents, tasks, terminal, screenshots, vector stores, tools. For details, see [Dashboard & Flow Workspace UI](#3.8).

**Sources:** [frontend/src/app.tsx:1-172](), [frontend/src/lib/route-titles/index.ts:36-99]()

---

# Page: Technology Stack & Build Pipeline

# Technology Stack & Build Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/e2e/affected-routes.ts](frontend/e2e/affected-routes.ts)
- [frontend/e2e/affected-routes.unit.test.ts](frontend/e2e/affected-routes.unit.test.ts)
- [frontend/e2e/tools/affected.ts](frontend/e2e/tools/affected.ts)
- [frontend/e2e/tools/schema-compat.mjs](frontend/e2e/tools/schema-compat.mjs)
- [frontend/e2e/tools/trend.mjs](frontend/e2e/tools/trend.mjs)
- [frontend/eslint.config.mjs](frontend/eslint.config.mjs)
- [frontend/package.json](frontend/package.json)
- [frontend/pnpm-lock.yaml](frontend/pnpm-lock.yaml)
- [frontend/pnpm-workspace.yaml](frontend/pnpm-workspace.yaml)
- [frontend/src/components/shared/file-manager/use-file-manager-selection.ts](frontend/src/components/shared/file-manager/use-file-manager-selection.ts)
- [frontend/src/hooks/use-element-virtual-list.ts](frontend/src/hooks/use-element-virtual-list.ts)
- [frontend/src/hooks/use-window-virtual-list.ts](frontend/src/hooks/use-window-virtual-list.ts)
- [frontend/tsconfig.app.json](frontend/tsconfig.app.json)
- [frontend/tsconfig.json](frontend/tsconfig.json)
- [frontend/tsconfig.node.json](frontend/tsconfig.node.json)
- [frontend/vite.config.ts](frontend/vite.config.ts)
- [frontend/vitest.config.ts](frontend/vitest.config.ts)

</details>



## Purpose & Scope

This document details the frontend application's technology stack, build system, and development toolchain for PentAGI. It covers core frameworks (React, Vite, TypeScript), manual code-splitting and asset optimization strategies, build and development scripts, list virtualization subsystems, code quality enforcement, and package management. The frontend is a modern Single Page Application (SPA) designed to interface with the Go backend via REST and GraphQL.

---

## Core Technology Stack

### Runtime Framework

The frontend is built on **React 19.2.7** with **TypeScript 6.0.3**, utilizing **Vite 8.0.16** as the build tool and development server [frontend/package.json:1-142]().

**Key Technology Versions:**

| Technology | Version | Purpose |
|------------|---------|---------|
| `react` | 19.2.7 | UI framework with concurrent feature support [frontend/package.json:80]() |
| `react-dom` | 19.2.7 | DOM rendering engine [frontend/package.json:83]() |
| `typescript` | 6.0.3 | Type-safe JavaScript superset [frontend/package.json:134]() |
| `vite` | 8.0.16 | Build tool and dev server with HMR [frontend/package.json:135]() |
| `@vitejs/plugin-react-swc` | 4.3.1 | Fast React refresh using the SWC compiler [frontend/package.json:120]() |
| `pnpm` | 11.8.0 | Fast, disk-space efficient package manager [frontend/package.json:141]() |

The application operates as an ES module (`"type": "module"`) [frontend/package.json:3]() and uses `pnpm` workspace settings and deterministic locking via `pnpm-lock.yaml` [frontend/pnpm-lock.yaml:1-9]().

**Sources:**
- [frontend/package.json:1-142]()
- [frontend/pnpm-lock.yaml:1-9]()

---

## Build System & Scripts

### Available Scripts

The project defines standard development, production, testing, and utility scripts in `package.json`:

```bash
# Development
pnpm dev                 # Start Vite dev server with HMR [frontend/package.json:7]

# Production Build
pnpm build               # Compile TypeScript + Vite production build [frontend/package.json:6]

# Testing & Quality
pnpm test                # Run Vitest unit test suite once [frontend/package.json:19]
pnpm run lint            # ESLint static analysis check [frontend/package.json:14]
pnpm run prettier        # Prettier formatting verification [frontend/package.json:16]

# GraphQL Code Generation
pnpm run graphql:generate # Generate TypeScript types from GraphQL schema [frontend/package.json:13]

# Utilities
pnpm run ssl:generate    # Generate local development SSL certificates [frontend/package.json:18]
```

### Build Script Breakdown

#### Development Server (`pnpm dev`)
Launches the Vite development server [frontend/package.json:7]() using `@vitejs/plugin-react-swc` [frontend/vite.config.ts:126]() for rapid Hot Module Replacement (HMR).

#### Production Build (`pnpm build`)
Executes a sequential two-stage pipeline:
1. **TypeScript Compilation** (`tsc -b`): Performs full project type-checking against project references [frontend/package.json:6](), [frontend/tsconfig.json:1-13]().
2. **Vite Bundling** (`vite build`): Compiles, minifies via Terser [frontend/vite.config.ts:61](), and chunks application modules according to explicit optimization groups [frontend/vite.config.ts:68-103]().

**Sources:**
- [frontend/package.json:5-23]()
- [frontend/vite.config.ts:59-113]()
- [frontend/tsconfig.json:1-13]()

---

## Build Pipeline Architecture

### Development Flow & Proxying

The development environment supports local HTTPS certificate generation, backend proxy configuration, and path resolution.

Title: "Development Environment Data and Proxy Flow"
```mermaid
graph LR
    subgraph "Development"
        "SRC[SourceFiles]" --> "VITE[ViteDevServer]"
        "VITE" --> "SWC[SWCPlugin]"
        "SWC" --> "HMR[HMRBrowser]"
    end
    subgraph "ProxyRouting"
        "VITE" -->|"Proxy /api/v1"| "REST[BackendREST]"
        "VITE" -->|"Proxy /api/v1/graphql"| "WS[BackendWebSocket]"
    end
```

- **SSL Auto-Generation**: If `VITE_USE_HTTPS` is enabled, Vite checks for key/cert pairs, falling back or generating them via `generateCertificates()` [frontend/vite.config.ts:18-32]().
- **API Proxy**: Routes `/api/v1` and GraphQL websocket routes to the target backend specified by `VITE_API_URL` [frontend/vite.config.ts:37-49]().
- **Path Aliases**: `vite-tsconfig-paths` resolves TypeScript path configurations mapping `@/*` to `./src/*` [frontend/vite.config.ts:125, 136-140]().

**Sources:**
- [frontend/vite.config.ts:14-56]()
- [frontend/vite.config.ts:124-140]()

### Production Code-Splitting Architecture

The production bundle uses manual chunking rules to separate heavy third-party libraries from application code, improving caching characteristics [frontend/vite.config.ts:68-103]().

Title: "Production Chunk Splitting Strategy"
```mermaid
graph TB
    subgraph "ViteBundleOptimizer"
        "VITE_BUILD[vite build]" --> "CHUNKS[Manual Code Splitting Groups]"
        "CHUNKS" --> "REACT[react-vendor: React, ReactDOM, Router]"
        "CHUNKS" --> "APOLLO[apollo-client: Apollo, GraphQL, WS]"
        "CHUNKS" --> "TIPTAP[tiptap: Tiptap Core & Extensions]"
        "CHUNKS" --> "MARKED[marked: Marked parser]"
        "CHUNKS" --> "RADIX[radix-ui: Radix UI primitives]"
        "CHUNKS" --> "OTHER[charts, terminal, pdf, utils]"
    end
```

- **Chunk Priority & Grouping**: Priority values govern inclusion order. For example, `react-vendor` has priority 100 [frontend/vite.config.ts:72](), utility libraries have 90 [frontend/vite.config.ts:77](), and domain extensions (Tiptap, Apollo, Marked, Radix) range from 50 to 60 [frontend/vite.config.ts:81-101]().
- **Terser Compression**: Drops `console` and `debugger` statements in production builds [frontend/vite.config.ts:107-112]().

**Sources:**
- [frontend/vite.config.ts:59-113]()

---

## Virtualization Subsystem

To efficiently render large datasets, message lists, and hierarchical trees, the frontend wraps `@tanstack/react-virtual` in two specialized headless hooks.

### Window Virtualization (`useWindowVirtualList`)
Handles window-scrolled list virtualization, synchronizing `scrollMargin` dynamically via a `ResizeObserver` [frontend/src/hooks/use-window-virtual-list.ts:102-134]() and calculating virtual item offsets (`paddingStart`, `paddingEnd`) [frontend/src/hooks/use-window-virtual-list.ts:147-150]().

### Element Virtualization (`useElementVirtualList`)
Provides element-scrolled list virtualization for inner containers utilizing `overflow-auto` layout boundaries [frontend/src/hooks/use-element-virtual-list.ts:21-25]().

Title: "Virtualization Hook Architecture"
```mermaid
graph TD
    subgraph "VirtualizationLayer"
        "VIRT_WIN[useWindowVirtualList]" -->|"Window Scroll"| "TANSTACK_WIN[useWindowVirtualizer]"
        "VIRT_EL[useElementVirtualList]" -->|"Inner Overflow Scroll"| "TANSTACK_EL[useVirtualizer]"
        "TANSTACK_WIN" --> "DOM_WIN[Window Viewport]"
        "TANSTACK_EL" --> "DOM_EL[Container Viewport]"
    end
```

**Sources:**
- [frontend/src/hooks/use-window-virtual-list.ts:1-160]()
- [frontend/src/hooks/use-element-virtual-list.ts:1-52]()

---

## Code Quality, Linting & Type System

### Static Analysis Configuration

The repository employs a flat ESLint configuration (`eslint.config.mjs`) integrating TypeScript rules, React hooks verification, Prettier compatibility, and custom plugin checks [frontend/eslint.config.mjs:1-185]().

- **TypeScript Strictness**: Configured via `tsconfig.app.json` with strict type checking (`"strict": true`), no implicit overrides, and indexed access safety checks [frontend/tsconfig.app.json:14-16]().
- **Custom ESLint Rules**: Includes custom rules like `waitfor-budget` [frontend/eslint.config.mjs:34]() and AST-based restriction rules controlling React Hook Form timing parameters (`useForm` mode restrictions) [frontend/eslint.config.mjs:50-58]().
- **Import Boundaries**: Enforces architectural rules preventing shared UI primitives (`components/ui`, `components/shared`) from importing application features (`features/*`) [frontend/eslint.config.mjs:106-121]().

**Sources:**
- [frontend/eslint.config.mjs:1-185]()
- [frontend/tsconfig.app.json:1-32]()

---

## Unit & End-to-End Testing Infrastructure

The frontend test architecture combines unit testing, schema validation, and E2E frameworks:

- **Unit Testing**: Powered by `vitest` with `jsdom` environment simulation [frontend/package.json:19, 128, 138]().
- **Route Manifest Testing**: Unit suites such as `affected-routes.unit.test.ts` verify route-to-file mapping isolation for selective E2E testing runs [frontend/e2e/affected-routes.unit.test.ts:1-70]().
- **Schema Compatibility Pre-flight**: Scripts like `schema-compat.mjs` execute introspection against target backends to prevent deploy skew between persisted GraphQL operations and live API schemas [frontend/e2e/tools/schema-compat.mjs:1-110]().

**Sources:**
- [frontend/package.json:19, 128, 138]()
- [frontend/e2e/affected-routes.unit.test.ts:1-70]()
- [frontend/e2e/tools/schema-compat.mjs:1-110]()

---

# Page: GraphQL Integration & Type System

# GraphQL Integration & Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/pkg/database/converter/converter.go](backend/pkg/database/converter/converter.go)
- [backend/pkg/database/querier.go](backend/pkg/database/querier.go)
- [backend/pkg/graph/generated.go](backend/pkg/graph/generated.go)
- [backend/pkg/graph/model/models_gen.go](backend/pkg/graph/model/models_gen.go)
- [backend/pkg/graph/resolver.go](backend/pkg/graph/resolver.go)
- [backend/pkg/graph/schema.graphqls](backend/pkg/graph/schema.graphqls)
- [backend/pkg/graph/schema.resolvers.go](backend/pkg/graph/schema.resolvers.go)
- [backend/pkg/server/services/graphql.go](backend/pkg/server/services/graphql.go)
- [frontend/e2e/mocks/cassettes/settings-providers.ts](frontend/e2e/mocks/cassettes/settings-providers.ts)
- [frontend/graphql-codegen.ts](frontend/graphql-codegen.ts)
- [frontend/graphql-schema.graphql](frontend/graphql-schema.graphql)
- [frontend/src/components/dashboard/dashboard-error.tsx](frontend/src/components/dashboard/dashboard-error.tsx)
- [frontend/src/components/routes/protected-route.tsx](frontend/src/components/routes/protected-route.tsx)
- [frontend/src/components/routes/public-route.tsx](frontend/src/components/routes/public-route.tsx)
- [frontend/src/components/shared/loading-state.tsx](frontend/src/components/shared/loading-state.tsx)
- [frontend/src/components/shared/terminal/terminal.test.tsx](frontend/src/components/shared/terminal/terminal.test.tsx)
- [frontend/src/components/shared/terminal/use-xterm.test.ts](frontend/src/components/shared/terminal/use-xterm.test.ts)
- [frontend/src/components/ui/spinner.tsx](frontend/src/components/ui/spinner.tsx)
- [frontend/src/graphql/types.ts](frontend/src/graphql/types.ts)
- [frontend/src/lib/apollo.test.ts](frontend/src/lib/apollo.test.ts)
- [frontend/src/lib/apollo.ts](frontend/src/lib/apollo.ts)
- [frontend/src/lib/axios.ts](frontend/src/lib/axios.ts)
- [frontend/src/pages/settings/settings-provider-extra-body.test.ts](frontend/src/pages/settings/settings-provider-extra-body.test.ts)
- [frontend/src/providers/user-provider.tsx](frontend/src/providers/user-provider.tsx)

</details>



## Purpose and Scope

This document details the frontend-backend communication architecture centered around GraphQL in PentAGI. It explains the Apollo Client setup, WebSocket/HTTP transport split, real-time subscription caching mechanisms, `graphql-codegen` type generation workflow, schema definitions, and query/mutation patterns implemented across the Go backend (`backend/pkg/graph/`) and React frontend (`frontend/src/lib/apollo.ts`).

For information regarding backend API routing and HTTP handlers, see **4.2 API Layer & Routing**. For details on UI components leveraging these GraphQL queries, see **3.3 Provider & Settings Management**.

---

## Apollo Client Architecture

The React frontend utilizes `@apollo/client` configured within `frontend/src/lib/apollo.ts` to manage remote data and local client state. The Apollo Link chain is composed of a custom error handling layer, caching interceptors, streaming accumulators, and a hybrid transport split (HTTP for queries/mutations, WebSockets for subscriptions).

**Apollo Client Initialization & Link Chain**

```mermaid
graph TB
    ApolloClient["ApolloClient"]
    InMemoryCache["InMemoryCache"]
    LinkChain["ApolloLink Chain"]
    
    SubCacheLink["Subscription Cache Interceptor<br/>frontend/src/lib/apollo.ts"]
    StreamingLink["Streaming Link Interceptor<br/>frontend/src/lib/apollo.ts"]
    TransportSplit["Transport Splitter<br/>graphql-ws vs HttpLink"]
    
    HttpLink["HttpLink<br/>/graphql"]
    WsLink["GraphQLWsLink<br/>graphql-ws"]
    
    ApolloClient --> InMemoryCache
    ApolloClient --> LinkChain
    
    LinkChain --> SubCacheLink
    SubCacheLink --> StreamingLink
    StreamingLink --> TransportSplit
    
    TransportSplit --> HttpLink
    TransportSplit --> WsLink
    
    HttpLink --> BackendHTTP["Backend Server /graphql"]
    WsLink --> BackendWS["Backend WebSocket /graphql"]
```

Sources: [frontend/src/lib/apollo.ts:1-10](), [frontend/src/lib/apollo.ts:78-98]()

---

## Transport Layer & Real-time Subscriptions

Real-time updates are driven by GraphQL subscriptions over WebSockets using `graphql-ws`. 

### Subscription Cache Management
When subscription events fire, `frontend/src/lib/apollo.ts` intercepts the payload and updates the `InMemoryCache` without requiring manual query refetches.
- **Action Mapping**: `resolveSubscriptionAction` [frontend/src/lib/apollo.ts:75-76]() determines whether an incoming event is an `insert` or a `delete` based on naming suffixes (e.g., `*Deleted` vs additions).
- **Cache Field Mapping**: `subscriptionToCacheFieldMap` [frontend/src/lib/apollo.ts:100-134]() maps subscription fields (such as `taskCreated` or `flowUpdated`) directly to Apollo cache fields (`tasks`, `flows`).
- **Variant Matching**: `matchesCacheVariant` [frontend/src/lib/apollo.ts:143-176]() inspects field arguments and payload ownership (e.g., `assistantLogs` keyed by `assistantId`) to apply cache mutations selectively.

### Streaming Log Accumulation
For high-frequency assistant outputs, a streaming link accumulates token parts into local state.
- **Throttling**: `STREAMING_THROTTLE_MS` [frontend/src/lib/apollo.ts:42]() throttles cache writes to 50ms intervals to prevent React re-rendering bottlenecks during heavy token generation.
- **Fragment Handling**: Fragments like `ResumedAssistantLog` [frontend/src/lib/apollo.ts:55-61]() help reconstruct fragmented string payloads via `concatStrings` [frontend/src/lib/apollo.ts:63-73]().

Sources: [frontend/src/lib/apollo.ts:39-189]()

---

## GraphQL Schema & Type Generation

PentAGI synchronizes the backend GraphQL schema (`backend/pkg/graph/schema.graphqls`) with the frontend type system (`frontend/src/graphql/types.ts`) using `graphql-codegen` (`frontend/graphql-codegen.ts`).

**Type Generation Pipeline (Natural Language to Code Entity Space)**

```mermaid
graph LR
    SchemaSource["schema.graphqls<br/>backend/pkg/graph/schema.graphqls"]
    DocSource["graphql-schema.graphql<br/>frontend/graphql-schema.graphql"]
    CodegenConfig["graphql-codegen.ts<br/>frontend/graphql-codegen.ts"]
    TargetTypes["types.ts<br/>frontend/src/graphql/types.ts"]
    
    SchemaSource --> CodegenConfig
    DocSource --> CodegenConfig
    CodegenConfig --> TargetTypes
```

Sources: [frontend/graphql-codegen.ts:1-25](), [backend/pkg/graph/schema.graphqls:1-29]()

### Core Schema Entities

| GraphQL Entity | TypeScript Mapping | Description |
|----------------|-------------------|-------------|
| `Flow` | `type Flow` | Root session container for an agent execution run [backend/pkg/graph/schema.graphqls:281-290]() |
| `Task` | `type Task` | High-level execution unit with subtasks [backend/pkg/graph/schema.graphqls:292-302]() |
| `AgentType` | `enum AgentType` | Specialized agent roles [backend/pkg/graph/schema.graphqls:110-126]() |
| `StatusType` | `enum StatusType` | Lifecycle states (`created`, `running`, `finished`, etc.) [backend/pkg/graph/schema.graphqls:6-12]() |
| `ProviderType` | `enum ProviderType` | Supported LLM backend provider types [backend/pkg/graph/schema.graphqls:15-29]() |

Sources: [backend/pkg/graph/schema.graphqls:1-302](), [frontend/src/graphql/types.ts:42-58]()

---

## Fragment System

GraphQL operations rely on typed fragments defined in `frontend/graphql-schema.graphql` to ensure uniform selection sets across queries, mutations, and subscriptions.

| Fragment | Target Entity | Key Fields Included |
|----------|---------------|---------------------|
| `flowFragment` | `Flow` | `id`, `userId`, `title`, `status`, `terminals`, `provider` [frontend/graphql-schema.graphql:22-35]() |
| `taskFragment` | `Task` | `id`, `title`, `status`, `input`, `result`, `subtasks` [frontend/graphql-schema.graphql:46-58]() |
| `assistantLogFragment` | `AssistantLog` | `id`, `type`, `message`, `thinking`, `result`, `appendPart` [frontend/graphql-schema.graphql:178-190]() |
| `agentConfigFragment` | `AgentConfig` | `model`, `maxTokens`, `temperature`, `reasoning` [frontend/graphql-schema.graphql:328-356]() |

Sources: [frontend/graphql-schema.graphql:1-370]()

---

## Query, Mutation & Resolver Patterns

GraphQL execution on the backend is handled via `gqlgen` resolvers (`backend/pkg/graph/schema.resolvers.go`). Mutations implement security checks via permission validation (`validatePermission`) before executing controller and database operations.

**Subscription Data Flow & Resolver Integration (Natural Language to Code Entity Space)**

```mermaid
graph TB
    subgraph "Backend Entity Space"
        Resolvers["schema.resolvers.go<br/>mutationResolver.CreateFlow"]
        Converter["converter.go<br/>converter.ConvertFlow"]
        GeneratedSchema["generated.go<br/>NewExecutableSchema"]
    end

    subgraph "Frontend Code Space"
        ApolloClient["apollo.ts<br/>ApolloClient Instance"]
        CacheHandlers["apollo.ts<br/>cacheActionStrategies"]
        CodeGenTypes["types.ts<br/>AgentConfigInput"]
    end

    GeneratedSchema -- "Executes" --> Resolvers
    Resolvers -- "Transforms via" --> Converter
    Converter -- "Payload via WS" --> ApolloClient
    ApolloClient -- "Managed by" --> CacheHandlers
    CacheHandlers -- "Typed with" --> CodeGenTypes
```

Sources: [backend/pkg/graph/schema.resolvers.go:34-89](), [backend/pkg/database/converter/converter.go:34-49](), [backend/pkg/graph/generated.go:26-34]()

### Example Mutation Pattern: `CreateFlow`
The `CreateFlow` resolver validates user permissions (`flows.create`), verifies optional user resources, requests a provider instance from `ProvidersCtrl`, invokes the flow controller, and converts database rows into GraphQL model objects using `converter.ConvertFlow`.

Sources: [backend/pkg/graph/schema.resolvers.go:34-89](), [backend/pkg/database/converter/converter.go:34-49]()

---

# Page: Provider & Settings Management

# Provider & Settings Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/shared/markdown-editor/markdown-editor-field.tsx](frontend/src/components/shared/markdown-editor/markdown-editor-field.tsx)
- [frontend/src/components/shared/markdown-editor/markdown-editor.tsx](frontend/src/components/shared/markdown-editor/markdown-editor.tsx)
- [frontend/src/features/authentication/email-change-form.test.tsx](frontend/src/features/authentication/email-change-form.test.tsx)
- [frontend/src/features/authentication/email-change-form.tsx](frontend/src/features/authentication/email-change-form.tsx)
- [frontend/src/features/authentication/login-form.tsx](frontend/src/features/authentication/login-form.tsx)
- [frontend/src/features/authentication/name-change-form.test.tsx](frontend/src/features/authentication/name-change-form.test.tsx)
- [frontend/src/features/authentication/name-change-form.tsx](frontend/src/features/authentication/name-change-form.tsx)
- [frontend/src/features/authentication/password-change-form.test.tsx](frontend/src/features/authentication/password-change-form.test.tsx)
- [frontend/src/features/authentication/password-change-form.tsx](frontend/src/features/authentication/password-change-form.tsx)
- [frontend/src/features/knowledges/knowledge-form-controls.tsx](frontend/src/features/knowledges/knowledge-form-controls.tsx)
- [frontend/src/features/knowledges/knowledge-form-layout.tsx](frontend/src/features/knowledges/knowledge-form-layout.tsx)
- [frontend/src/features/knowledges/knowledge-form.tsx](frontend/src/features/knowledges/knowledge-form.tsx)
- [frontend/src/features/resources/resources-constants.ts](frontend/src/features/resources/resources-constants.ts)
- [frontend/src/hooks/use-breakpoint.ts](frontend/src/hooks/use-breakpoint.ts)
- [frontend/src/lib/axios.test.ts](frontend/src/lib/axios.test.ts)
- [frontend/src/pages/flows/flows.tsx](frontend/src/pages/flows/flows.tsx)
- [frontend/src/pages/knowledges/knowledges.tsx](frontend/src/pages/knowledges/knowledges.tsx)
- [frontend/src/pages/resources/resources.tsx](frontend/src/pages/resources/resources.tsx)
- [frontend/src/pages/settings/settings-account.test.tsx](frontend/src/pages/settings/settings-account.test.tsx)
- [frontend/src/pages/settings/settings-account.tsx](frontend/src/pages/settings/settings-account.tsx)
- [frontend/src/pages/settings/settings-api-tokens.tsx](frontend/src/pages/settings/settings-api-tokens.tsx)
- [frontend/src/pages/settings/settings-prompt.tsx](frontend/src/pages/settings/settings-prompt.tsx)
- [frontend/src/pages/settings/settings-prompts.tsx](frontend/src/pages/settings/settings-prompts.tsx)
- [frontend/src/pages/settings/settings-provider.tsx](frontend/src/pages/settings/settings-provider.tsx)
- [frontend/src/pages/settings/settings-providers.tsx](frontend/src/pages/settings/settings-providers.tsx)
- [frontend/src/pages/templates/templates.tsx](frontend/src/pages/templates/templates.tsx)
- [frontend/src/providers/providers-provider.tsx](frontend/src/providers/providers-provider.tsx)
- [frontend/src/providers/user-provider.test.tsx](frontend/src/providers/user-provider.test.tsx)

</details>



This page documents the frontend interface for managing LLM providers, agent configurations, prompt customization, account settings, and API token management in PentAGI. It covers the GraphQL schema integrations, form validation schemas (`zod`), state synchronization patterns, and UI components implemented in React.

For backend provider logic, see [LLM Provider System](5). For user accounts and authentication mechanisms, see [Authentication & Authorization](4.3).

---

## Overview & Scope

The settings management frontend provides comprehensive control over system behavior and runtime configurations via dedicated route components:
- **Provider Configuration UI**: Manages multiple LLM backends via `SettingsProviders` and `SettingsProvider` [frontend/src/pages/settings/settings-providers.tsx:109](), [frontend/src/pages/settings/settings-provider.tsx:30]()
- **Agent Settings Matrix**: Configures model selections, reasoning effort levels, and execution parameters across all agent types [frontend/src/pages/settings/settings-provider.tsx:30]()
- **Prompt Customization Subsystem**: Overrides default system and human prompts using `SettingsPrompts` and `SettingsPrompt` with Go template variable checking and diff viewing [frontend/src/pages/settings/settings-prompt.tsx:1-88](), [frontend/src/pages/settings/settings-prompts.tsx:69]()
- **API Token Management**: Handles programmatic credentials lifecycle via `SettingsAPITokens` [frontend/src/pages/settings/settings-api-tokens.tsx:59]()

Sources: [frontend/src/pages/settings/settings-providers.tsx:37-150](), [frontend/src/pages/settings/settings-prompt.tsx:1-88](), [frontend/src/pages/settings/settings-api-tokens.tsx:59-147]()

---

## Provider Configuration Architecture

PentAGI supports multiple upstream LLM provider integrations defined by the `ProviderType` enum [frontend/src/pages/settings/settings-providers.tsx:37-51](). The provider management interface is split into a list overview (`SettingsProviders`) and an editor/creator view (`SettingsProvider`).

### Provider Management Data Flow

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserReq["User Configures LLM Provider Credentials"]
    end

    subgraph "Code Entity Space"
        SProviders["SettingsProviders.tsx"]
        SProvider["SettingsProvider.tsx"]
        CreateDoc["CreateProviderDocument"]
        UpdateDoc["UpdateProviderDocument"]
        TestDoc["TestProviderDocument"]
        TestAgentDoc["TestAgentDocument"]
    end

    UserReq --> SProviders
    SProviders -- "navigate(routes.settings.newProvider)" --> SProvider
    SProvider -- "useMutation(CreateProviderDocument)" --> CreateDoc
    SProvider -- "useMutation(UpdateProviderDocument)" --> UpdateDoc
    SProvider -- "useMutation(TestProviderDocument)" --> TestDoc
    SProvider -- "useMutation(TestAgentDocument)" --> TestAgentDoc
```

**Implementation Details**:
- **Exhaustive Provider Mapping**: `providerLabels` maps `ProviderType` keys to display labels, guaranteeing compilation errors if a newly added backend type is omitted from the UI dropdown [frontend/src/pages/settings/settings-providers.tsx:35-51]().
- **Dynamic Creation Availability**: `SettingsProvidersHeader` queries `SettingsProvidersDocument` to inspect `enabled` configurations, restricting creation options to valid configured keys [frontend/src/pages/settings/settings-providers.tsx:58-66]().
- **Testing & Validation**: Before committing mutations via `UpdateProviderDocument` or `CreateProviderDocument`, users can invoke `TestProviderDocument` or `TestAgentDocument` to verify latency, streaming support, and reasoning capabilities [frontend/src/pages/settings/settings-provider.tsx:71-88]().

Sources: [frontend/src/pages/settings/settings-providers.tsx:35-107](), [frontend/src/pages/settings/settings-provider.tsx:30-88]()

---

## Agent Settings & Parameter Matrix

Each provider container holds an agent configuration matrix (`AgentsConfigInput`) governing parameter assignments across specialized agent types [frontend/src/pages/settings/settings-provider.tsx:30]().

### Form Components and Validation
The form system relies on `react-hook-form` coupled with `zod` validation wrappers:
- `FormModelComboboxItem`: Combobox control for model selection with pricing and reasoning metadata [frontend/src/pages/settings/settings-provider.tsx:153-159]().
- `FormComboboxItem`: Generic combobox with custom option support [frontend/src/pages/settings/settings-provider.tsx:185-201]().
- Reasoning configurations expose `ReasoningEffort` (e.g., low, medium, high) and `ReasoningMode` parameters [frontend/src/pages/settings/settings-provider.tsx:68-70]().

Sources: [frontend/src/pages/settings/settings-provider.tsx:63-201]()

---

## Prompt Customization Subsystem

The prompt management UI enables granular overriding of system and human prompt templates for agents and tools [frontend/src/pages/settings/settings-prompts.tsx:48-68]().

### Prompt Modification Workflow

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserPrompt["Edit Agent Prompt Template"]
    end

    subgraph "Code Entity Space"
        SPrompts["SettingsPrompts.tsx"]
        SPromptPanel["SettingsPrompt.tsx"]
        VarCount["countVariableUses()"]
        ValidateDoc["ValidatePromptDocument"]
        UpdateDoc["UpdatePromptDocument"]
        DeleteDoc["DeletePromptDocument"]
    end

    UserPrompt --> SPrompts
    SPrompts -- "handlePromptEdit()" --> SPromptPanel
    SPromptPanel -- "Parse variables" --> VarCount
    SPromptPanel -- "Syntax check" --> ValidateDoc
    SPromptPanel -- "Persist override" --> UpdateDoc
    SPrompts -- "Reset to default" --> DeleteDoc
```

**Key Code Structures**:
- **Variable Counting**: `countVariableUses()` performs a single pass over `{{ ... }}` template blocks using `VARIABLE_RE` to efficiently calculate template variable utilization without quadratic keystroke overhead [frontend/src/pages/settings/settings-prompt.tsx:115-128]().
- **Diff Viewer Integration**: `ReactDiffViewer` renders side-by-side or split comparisons between user-defined templates and system defaults [frontend/src/pages/settings/settings-prompt.tsx:19-179]().
- **Validation Pipeline**: `ValidatePromptDocument` queries the backend GraphQL endpoint to ensure Go template syntax correctness prior to saving [frontend/src/pages/settings/settings-prompt.tsx:82]().

Sources: [frontend/src/pages/settings/settings-prompt.tsx:19-128](), [frontend/src/pages/settings/settings-prompts.tsx:48-125]()

---

## Account & API Token Management Interface

API tokens provide programmatic authentication against PentAGI services. The `SettingsAPITokens` interface handles token lifecycles via tables and real-time GraphQL subscriptions [frontend/src/pages/settings/settings-api-tokens.tsx:43-51]().

### Token Lifecycle & TTL Calculations
- **Zod Schemas**: `createTokenFormSchema` validates expiration dates and names capped at 100 characters [frontend/src/pages/settings/settings-api-tokens.tsx:62-76]().
- **TTL Computation**: `calculateTTL()` determines time-to-live seconds between selected expiration dates and the current time, bounded by `MIN_TOKEN_TTL_SECONDS` (60s) and `MAX_TOKEN_TTL_SECONDS` [frontend/src/pages/settings/settings-api-tokens.tsx:128-135]().
- **Real-Time Subscriptions**: The interface subscribes to `ApiTokenCreatedDocument`, `ApiTokenUpdatedDocument`, and `ApiTokenDeletedDocument` to synchronize multi-tab or multi-session modifications instantly [frontend/src/pages/settings/settings-api-tokens.tsx:43-46]().

Sources: [frontend/src/pages/settings/settings-api-tokens.tsx:43-145]()

---

# Page: Report Generation & PDF Export

# Report Generation & PDF Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/shared/markdown.test.tsx](frontend/src/components/shared/markdown.test.tsx)
- [frontend/src/components/shared/markdown.tsx](frontend/src/components/shared/markdown.tsx)
- [frontend/src/components/ui/input-group.tsx](frontend/src/components/ui/input-group.tsx)
- [frontend/src/features/flows/tasks/flow-task.tsx](frontend/src/features/flows/tasks/flow-task.tsx)
- [frontend/src/lib/log.ts](frontend/src/lib/log.ts)
- [frontend/src/lib/report/index.ts](frontend/src/lib/report/index.ts)
- [frontend/src/lib/report/report-pdf.test.ts](frontend/src/lib/report/report-pdf.test.ts)
- [frontend/src/lib/report/report-pdf.tsx](frontend/src/lib/report/report-pdf.tsx)
- [frontend/src/lib/report/report.ts](frontend/src/lib/report/report.ts)

</details>



This page documents PentAGI's report generation system, focusing on the transformation of flow data and markdown content into professional PDF documents. The system leverages structured data processing, a specialized PDF rendering engine (`@react-pdf/renderer`), and dynamic font management to support multi-language technical security reports.

## System Architecture

The report generation workflow bridges natural language inputs and GraphQL flow fragments into a consolidated Markdown document via `generateReport()`, which is then parsed and rendered into a PDF blob using a browser-side rendering pipeline.

### Document Generation Workflow

```mermaid
graph TD
    subgraph "Natural Language Space"
        FlowData["FlowAndTaskData<br/>(GraphQL Fragments)"]
        UserMarkdown["Task Results & Subtask Notes"]
    end

    subgraph "Code Entity Space: Logic Layer"
        GR["generateReport()<br/>frontend/src/lib/report/report.ts"]
        GPM["generatePDFFromMarkdown()<br/>frontend/src/lib/report/report.ts"]
        Parser["marked.lexer<br/>Markdown Parsing"]
    end

    subgraph "Code Entity Space: PDF Rendering"
        RPDF["@react-pdf/renderer<br/>PDF Document Engine"]
        CJK["splitByCJK()<br/>frontend/src/lib/report/report-pdf.tsx"]
        Fonts["NotoSans / NotoSansMono / NotoSansSC<br/>Font Injection"]
    end

    FlowData -->|"TaskFragmentFragment[]"| GR
    UserMarkdown -->|"Task Input/Result"| GR
    GR -->|"Markdown String"| GPM
    GPM -->|"Lazy Load"| Parser
    Parser -->|"Tokens"| RPDF
    RPDF --> CJK
    CJK --> Fonts
    Fonts --> PDF["Final PDF Blob / Download"]
```

**Sources:** [frontend/src/lib/report/report.ts:91-144](), [frontend/src/lib/report/report-pdf.tsx:1-3](), [frontend/src/lib/report/report-pdf.tsx:77-99](), [frontend/src/lib/report/report.ts:182-186]()

## Markdown Report Composition

Before PDF conversion, the system aggregates flow results into a standardized Markdown format using `generateReport()`. This function ensures technical consistency across the document structure.

### Logic & Formatting Rules

| Feature | Implementation Entity | Purpose |
|---------|-----------------------|---------|
| **Table of Contents** | `generateTableOfContents` | Creates a linked list of all tasks and subtasks with status emojis [frontend/src/lib/report/report.ts:53-89](). |
| **Header Shifting** | `shiftMarkdownHeaders` | Recursively shifts task input headers (e.g., H1 to H4) to maintain document hierarchy [frontend/src/lib/report/report.ts:37-45](). |
| **Status Mapping** | `getStatusEmoji` | Maps internal `StatusType` (Created, Running, Finished, Failed) to visual indicators [frontend/src/lib/report/report.ts:9-35](). |
| **Slug Generation** | `GithubSlugger` | Generates URL-safe anchors for internal document navigation [frontend/src/lib/report/report.ts:47-51](). |
| **File Naming** | `generateFileName` | Sanitizes flow titles and appends a precise timestamp [frontend/src/lib/report/report.ts:146-156](). |

**Sources:** [frontend/src/lib/report/report.ts:9-89](), [frontend/src/lib/report/report.ts:146-156]()

## PDF Export Mechanism

PentAGI uses a browser-side PDF generation strategy. The system lazy-loads the heavy `@react-pdf/renderer` library only when the user triggers an export to minimize initial bundle size [frontend/src/lib/report/report.ts:182-186]().

### Font & Language Support
The PDF engine is configured with a robust font stack to handle technical and international content:
*   **NotoSans**: Primary font for Latin, Cyrillic, and Greek text [frontend/src/lib/report/report-pdf.tsx:19-27]().
*   **NotoSansMono**: Used for code blocks and fixed-width technical data [frontend/src/lib/report/report-pdf.tsx:29-35]().
*   **NotoSansSC**: Simplified Chinese support to prevent missing-glyph boxes [frontend/src/lib/report/report-pdf.tsx:49-55]().

### CJK Character Handling
Standard PDF libraries often fail to render mixed Latin and CJK characters correctly. PentAGI implements a `splitByCJK()` utility [frontend/src/lib/report/report-pdf.tsx:77-99]() that uses a Unicode regex (`CJK_RE`) to segment text and apply the correct font family dynamically [frontend/src/lib/report/report-pdf.tsx:60-66]().

**Sources:** [frontend/src/lib/report/report-pdf.tsx:14-99](), [frontend/src/lib/report/report.ts:182-186]()

## PDF Styling & Component Mapping

The `report-pdf.tsx` module defines a comprehensive `StyleSheet` that mirrors the application's UI theme.

### Style Configuration

| Style Name | Properties | Target Element |
|------------|------------|----------------|
| `page` | Padding: 40, FontFamily: 'NotoSans', FontSize: 10 | Base document layout [frontend/src/lib/report/report-pdf.tsx:206-213](). |
| `codeBlock` | Background: #1e293b, FontFamily: 'NotoSansMono', FontSize: 8.5 | Technical command and code snippets [frontend/src/lib/report/report-pdf.tsx:111-123](). |
| `h2` | BorderBottom: 1px, FontSize: 14, FontWeight: 'bold' | Section separators [frontend/src/lib/report/report-pdf.tsx:131-140](). |
| `listBullet` | Color: #64748b, FontSize: 9, MinWidth: 20 | Consistent list indentation [frontend/src/lib/report/report-pdf.tsx:188-193](). |

### Emoji Substitution
Since PDF glyph support for emojis is inconsistent, the system uses an `emojiMap` object to replace visual icons with readable text tags (e.g., `✅` becomes `[OK]`, `❌` becomes `[FAIL]`) during rendering [frontend/src/lib/report/report-pdf.tsx:223-249]().

**Sources:** [frontend/src/lib/report/report-pdf.tsx:101-220](), [frontend/src/lib/report/report-pdf.tsx:223-249]()

## Report Templates

The platform provides pre-configured security assessment templates which map user selections into execution contexts for downstream reporting.

### Template Integration Flow

```mermaid
graph LR
    subgraph "Natural Language & Preset Space"
        TPL["PresetTemplates<br/>frontend/src/pages/templates/template.tsx"]
        FlowContext["User Flow Title & Goals"]
    end

    subgraph "Code Entity Space: Execution & Reporting"
        Flow["FlowPage<br/>frontend/src/pages/flows/flow.tsx"]
        Gen["generateReport()<br/>frontend/src/lib/report/report.ts"]
        DL["downloadTextFile()<br/>frontend/src/lib/report/report.ts"]
    end

    TPL -->|"Initial Context"| FlowContext
    FlowContext --> Flow
    Flow --> Gen
    Gen --> DL
```

**Sources:** [frontend/src/lib/report/report.ts:158-177](), [frontend/src/lib/report/report.ts:91-144]()

---

# Page: Markdown Editor Subsystem

# Markdown Editor Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/pkg/graph/context.go](backend/pkg/graph/context.go)
- [frontend/docs/live-testing.md](frontend/docs/live-testing.md)
- [frontend/src/components/shared/markdown-editor/index.ts](frontend/src/components/shared/markdown-editor/index.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-code-fence.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-code-fence.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-content-integrity.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-content-integrity.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-corpus.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-corpus.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-extensions.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-extensions.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-extensions.ts](frontend/src/components/shared/markdown-editor/markdown-editor-extensions.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-field.test.tsx](frontend/src/components/shared/markdown-editor/markdown-editor-field.test.tsx)
- [frontend/src/components/shared/markdown-editor/markdown-editor-handle.test.tsx](frontend/src/components/shared/markdown-editor/markdown-editor-handle.test.tsx)
- [frontend/src/components/shared/markdown-editor/markdown-editor-heading-autoformat.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-heading-autoformat.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-heading-autoformat.ts](frontend/src/components/shared/markdown-editor/markdown-editor-heading-autoformat.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-highlight.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-highlight.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-history.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-history.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-image-edit-form.tsx](frontend/src/components/shared/markdown-editor/markdown-editor-image-edit-form.tsx)
- [frontend/src/components/shared/markdown-editor/markdown-editor-image-handle.tsx](frontend/src/components/shared/markdown-editor/markdown-editor-image-handle.tsx)
- [frontend/src/components/shared/markdown-editor/markdown-editor-image-src.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-image-src.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-indented-fence.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-indented-fence.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-inline-scan.ts](frontend/src/components/shared/markdown-editor/markdown-editor-inline-scan.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-link-handle.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-link-handle.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-link-handle.tsx](frontend/src/components/shared/markdown-editor/markdown-editor-link-handle.tsx)
- [frontend/src/components/shared/markdown-editor/markdown-editor-marked.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-marked.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-marked.ts](frontend/src/components/shared/markdown-editor/markdown-editor-marked.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-paste.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-paste.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-paste.ts](frontend/src/components/shared/markdown-editor/markdown-editor-paste.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-styles.ts](frontend/src/components/shared/markdown-editor/markdown-editor-styles.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-table-commands.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-table-commands.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-table-commands.ts](frontend/src/components/shared/markdown-editor/markdown-editor-table-commands.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-table-handles.tsx](frontend/src/components/shared/markdown-editor/markdown-editor-table-handles.tsx)
- [frontend/src/components/shared/markdown-editor/markdown-editor-table-pipes.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-table-pipes.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-table-pipes.ts](frontend/src/components/shared/markdown-editor/markdown-editor-table-pipes.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-test-setup.ts](frontend/src/components/shared/markdown-editor/markdown-editor-test-setup.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-textarea.ts](frontend/src/components/shared/markdown-editor/markdown-editor-textarea.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-toolbar-url.ts](frontend/src/components/shared/markdown-editor/markdown-editor-toolbar-url.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-toolbar.tsx](frontend/src/components/shared/markdown-editor/markdown-editor-toolbar.tsx)
- [frontend/src/components/shared/markdown-editor/markdown-editor-variable-highlight.ts](frontend/src/components/shared/markdown-editor/markdown-editor-variable-highlight.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-variable-syntax.ts](frontend/src/components/shared/markdown-editor/markdown-editor-variable-syntax.ts)

</details>



## Purpose and Scope
The Markdown Editor Subsystem provides a robust, round-trip-stable rich markdown editing experience built on top of TipTap, Prosemirror, and a heavily tuned instance of `marked`. It is specifically designed to handle specialized penetration testing syntax—such as Go-template variables (`{{.Var}}`), literal XML-like configuration tags (`<container_environment>`, `<input>`), regex/path backslashes, and complex GFM tables containing pipeline operators (`|`)—without corrupting or mutating the source text upon serialization.

---

## 1. Architecture & Round-Trip-Stable Parsing
Standard markdown parsers often sanitize or mutate non-standard markup, interpreting literal angle brackets as HTML or stripping backslashes. The PentAGI editor bypasses these limitations by instantiating a custom-tuned `marked` engine [frontend/src/components/shared/markdown-editor/markdown-editor-marked.ts:31-60]() alongside specialized TipTap extensions [frontend/src/components/shared/markdown-editor/markdown-editor-extensions.ts:1-54]().

```mermaid
graph TD
    subclass["NaturalLanguage Space"]
    subclass -->|"RawMarkdownInput"| parser["createTunedMarked()"]
    parser -->|"NeutralizedTokenizers"| lexer["MarkedLexer"]
    lexer -->|"ProseMirrorNodes"| editor["EditorExtensionRegistry"]
    editor -->|"SchemaSerialization"| output["RoundTripStableMarkdown"]

    style subclass fill:none,stroke:#000,stroke-width:1px
    style parser fill:none,stroke:#000,stroke-width:1px
    style lexer fill:none,stroke:#000,stroke-width:1px
    style editor fill:none,stroke:#000,stroke-width:1px
    style output fill:none,stroke:#000,stroke-width:1px
```
*Figure 3.5.1: Parsing and serialization data flow bridging natural language content to ProseMirror document structures.*

The tuned marked instance neutralizes destructive inline and block tokenizers (such as aggressive HTML tag swallowing, stray tilde/underscore emphasis expansion, and unwanted entity encoding) [frontend/src/components/shared/markdown-editor/markdown-editor-marked.ts:61-123]().

Sources:
- `frontend/src/components/shared/markdown-editor/markdown-editor-marked.ts:1-123`
- `frontend/src/components/shared/markdown-editor/markdown-editor-extensions.ts:1-54`

---

## 2. Table Pipe Escaping Subsystem
Marked's GFM table tokenizer splits rows on raw vertical bars (`|`) prior to inline tokenization [frontend/src/components/shared/markdown-editor/markdown-editor-table-pipes.ts:1-10](). If a cell contains a code span (`\`x | y\``), a Go-template action (`{{.X | upper}}`), or a URL with query parameters containing pipes (`https://example.com/?a=1|2`), the parser misinterprets the pipe as a column delimiter, dropping trailing cells [frontend/src/components/shared/markdown-editor/markdown-editor-table-pipes.ts:1-5]().

To prevent this, `escapeTablePipes` runs pre-lex validation to mask and escape inner pipes using a private-use placeholder character (`\uE002`) [frontend/src/components/shared/markdown-editor/markdown-editor-table-pipes.ts:79-84]():

```mermaid
graph TD
    tableInput["RawTableRowInput"] --> detect["TABLE_DELIMITER_LINE"]
    detect -->|"IsValidTable"| scan["maskActionPipes"]
    scan -->|"ProtectCodeSpansAndUrls"| escape["escapeUnescapedPipes"]
    escape -->|"EmitTablePipe\uE002"| lexer["MarkedTableTokenizer"]

    style tableInput fill:none,stroke:#000,stroke-width:1px
    style detect fill:none,stroke:#000,stroke-width:1px
    style scan fill:none,stroke:#000,stroke-width:1px
    style escape fill:none,stroke:#000,stroke-width:1px
    style lexer fill:none,stroke:#000,stroke-width:1px
```
*Figure 3.5.2: Pre-lex pipeline interception and protection mechanism for GFM tables.*

Sources:
- `frontend/src/components/shared/markdown-editor/markdown-editor-table-pipes.ts:1-110`
- `frontend/src/components/shared/markdown-editor/markdown-editor-table-pipes.test.ts:1-70`

---

## 3. Paste Handling & Clipboard Processing
When pasting content into the editor, the subsystem intercepts clipboard events to determine whether to parse raw text as markdown or delegate rich HTML to ProseMirror's native deserializer [frontend/src/components/shared/markdown-editor/markdown-editor-paste.ts:1-71]().

| Clipboard Source Type | Detection Rule | Action Taken |
| :--- | :--- | :--- |
| **Internal Copy** | Presence of `data-pm-slice` attribute [frontend/src/components/shared/markdown-editor/markdown-editor-paste.test.ts:22-25]() | Deferred to native ProseMirror slice handling to preserve internal node fidelity [frontend/src/components/shared/markdown-editor/markdown-editor-paste.test.ts:22-25](). |
| **Rich HTML (Blocks)** | Contains block elements (`<ul>`, `<table>`, `<h2>`, `<pre>`) [frontend/src/components/shared/markdown-editor/markdown-editor-paste.test.ts:26-35]() | Deferred to rich HTML importer [frontend/src/components/shared/markdown-editor/markdown-editor-paste.test.ts:26-35](). |
| **Markdown Text** | Plain text or inline-only HTML wrapper (`<span>**x**</span>`) [frontend/src/components/shared/markdown-editor/markdown-editor-paste.test.ts:36-51]() | Passed through the tuned markdown parser [frontend/src/components/shared/markdown-editor/markdown-editor-paste.test.ts:36-51](). |
| **Code Context** | Active node is a code block or code span [frontend/src/components/shared/markdown-editor/markdown-editor-paste.test.ts:60-63]() | Forced literal text insertion without markdown evaluation [frontend/src/components/shared/markdown-editor/markdown-editor-paste.test.ts:60-63](). |

Sources:
- `frontend/src/components/shared/markdown-editor/markdown-editor-paste.ts:1-71`
- `frontend/src/components/shared/markdown-editor/markdown-editor-paste.test.ts:1-72`

---

## 4. Toolbar & Interactive UI Subcomponents
The editor toolbar provides standard text and block formatting controls, managed through WAI-ARIA compliant keyboard navigation and roving focus patterns [frontend/src/components/shared/markdown-editor/markdown-editor-toolbar.tsx:108-169]().

Key behavioral attributes include:
- **Horizontal Wheel Scrolling**: Translates vertical scroll wheel inputs (`deltaY`) into horizontal scroll movements for overflowed toolbars [frontend/src/components/shared/markdown-editor/markdown-editor-toolbar.tsx:70-100]().
- **Roving TabIndex**: Maintains a single tab stop across toolbar items, managing focus via `ArrowLeft`, `ArrowRight`, `Home`, and `End` keys [frontend/src/components/shared/markdown-editor/markdown-editor-toolbar.tsx:108-169]().
- **Notion-Style Table Handles**: Floating overlay controls (`TableHandles`) rendered via portals that enable rapid row/column insertions, alignment changes, and content clearing without modifying underlying markdown until committed [frontend/src/components/shared/markdown-editor/markdown-editor-table-handles.tsx:51-142]().

Sources:
- `frontend/src/components/shared/markdown-editor/markdown-editor-toolbar.tsx:53-169`
- `frontend/src/components/shared/markdown-editor/markdown-editor-table-handles.tsx:1-142`

---

## 5. Variable & Tag Highlighting
To assist authors in identifying dynamic injection points and agent configuration boundaries, custom TipTap extensions (`VariableHighlight` and `TagHighlight`) apply real-time decorations [frontend/src/components/shared/markdown-editor/markdown-editor-extensions.ts:52-53](). 

- **Variable Syntax**: Matches Go template directives using `variableUseRegex` and `VARIABLE_RE`, highlighting expressions like `{{.TargetURL}}` or `{{range .Items}}` [frontend/src/components/shared/markdown-editor/index.ts:8-8]().
- **Tag Syntax**: Highlights custom security policy tags such as `<container_environment>` and `<specialist name="searcher">` as distinct lexical tokens.

Sources:
- `frontend/src/components/shared/markdown-editor/index.ts:1-11`
- `frontend/src/components/shared/markdown-editor/markdown-editor-extensions.ts:1-54`

---

## 6. Test Corpus & Integrity Assurance
The subsystem includes an extensive test suite verifying round-trip stability, generative fuzzing, and regression protection against edge cases [frontend/src/components/shared/markdown-editor/markdown-editor-content-integrity.test.ts:1-156]().

- **Generative Content Integrity**: Runs hundreds of randomized iterations combining atoms (dunders, Go-template actions, regex backslashes, XML tags) across nested block contexts to guarantee zero data loss [frontend/src/components/shared/markdown-editor/markdown-editor-content-integrity.test.ts:64-94]().
- **ReDoS Performance Guards**: Validates that linear-time scanning assertions hold under heavy load (e.g., input quadrupling tests ensuring performance stays well below quadratic thresholds) [frontend/src/components/shared/markdown-editor/markdown-editor-table-pipes.test.ts:150-166]().

Sources:
- `frontend/src/components/shared/markdown-editor/markdown-editor-extensions.test.ts:1-174`
- `frontend/src/components/shared/markdown-editor/markdown-editor-content-integrity.test.ts:1-156`
- `frontend/src/components/shared/markdown-editor/markdown-editor-table-pipes.test.ts:1-166`

---

# Page: Entity Pages, Tables & Shared UI Components

# Entity Pages, Tables & Shared UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [frontend/README.md](frontend/README.md)
- [frontend/src/components/shared/confirmation-dialog.tsx](frontend/src/components/shared/confirmation-dialog.tsx)
- [frontend/src/components/shared/detail-navigation/detail-navigation-sheet.test.tsx](frontend/src/components/shared/detail-navigation/detail-navigation-sheet.test.tsx)
- [frontend/src/components/shared/detail-navigation/detail-navigation-sheet.tsx](frontend/src/components/shared/detail-navigation/detail-navigation-sheet.tsx)
- [frontend/src/components/shared/detail-navigation/detail-navigation-toolbar.tsx](frontend/src/components/shared/detail-navigation/detail-navigation-toolbar.tsx)
- [frontend/src/components/shared/detail-navigation/index.ts](frontend/src/components/shared/detail-navigation/index.ts)
- [frontend/src/components/shared/detail-navigation/use-detail-navigation.test.tsx](frontend/src/components/shared/detail-navigation/use-detail-navigation.test.tsx)
- [frontend/src/components/shared/detail-navigation/use-detail-navigation.ts](frontend/src/components/shared/detail-navigation/use-detail-navigation.ts)
- [frontend/src/components/shared/detail-navigation/use-navigation.test.ts](frontend/src/components/shared/detail-navigation/use-navigation.test.ts)
- [frontend/src/components/shared/detail-navigation/use-navigation.ts](frontend/src/components/shared/detail-navigation/use-navigation.ts)
- [frontend/src/components/shared/inline-edit/inline-edit-input.tsx](frontend/src/components/shared/inline-edit/inline-edit-input.tsx)
- [frontend/src/components/shared/terminal/index.ts](frontend/src/components/shared/terminal/index.ts)
- [frontend/src/components/shared/terminal/terminal-config.ts](frontend/src/components/shared/terminal/terminal-config.ts)
- [frontend/src/components/shared/terminal/terminal-sanitizer.test.ts](frontend/src/components/shared/terminal/terminal-sanitizer.test.ts)
- [frontend/src/components/shared/terminal/terminal-sanitizer.ts](frontend/src/components/shared/terminal/terminal-sanitizer.ts)
- [frontend/src/components/shared/terminal/terminal.tsx](frontend/src/components/shared/terminal/terminal.tsx)
- [frontend/src/components/shared/terminal/use-terminal-search.ts](frontend/src/components/shared/terminal/use-terminal-search.ts)
- [frontend/src/components/shared/terminal/use-xterm.ts](frontend/src/components/shared/terminal/use-xterm.ts)
- [frontend/src/components/ui/accordion.tsx](frontend/src/components/ui/accordion.tsx)
- [frontend/src/components/ui/alert.tsx](frontend/src/components/ui/alert.tsx)
- [frontend/src/components/ui/avatar.tsx](frontend/src/components/ui/avatar.tsx)
- [frontend/src/components/ui/badge.tsx](frontend/src/components/ui/badge.tsx)
- [frontend/src/components/ui/breadcrumb.tsx](frontend/src/components/ui/breadcrumb.tsx)
- [frontend/src/components/ui/button.tsx](frontend/src/components/ui/button.tsx)
- [frontend/src/components/ui/command.tsx](frontend/src/components/ui/command.tsx)
- [frontend/src/components/ui/context-menu.tsx](frontend/src/components/ui/context-menu.tsx)
- [frontend/src/components/ui/data-table.test.tsx](frontend/src/components/ui/data-table.test.tsx)
- [frontend/src/components/ui/data-table.tsx](frontend/src/components/ui/data-table.tsx)
- [frontend/src/components/ui/dialog.tsx](frontend/src/components/ui/dialog.tsx)
- [frontend/src/components/ui/dropdown-menu.tsx](frontend/src/components/ui/dropdown-menu.tsx)
- [frontend/src/components/ui/input-search.test.tsx](frontend/src/components/ui/input-search.test.tsx)
- [frontend/src/components/ui/input-search.tsx](frontend/src/components/ui/input-search.tsx)
- [frontend/src/components/ui/input.tsx](frontend/src/components/ui/input.tsx)
- [frontend/src/components/ui/popover.tsx](frontend/src/components/ui/popover.tsx)
- [frontend/src/components/ui/resizable.tsx](frontend/src/components/ui/resizable.tsx)
- [frontend/src/components/ui/scroll-area.tsx](frontend/src/components/ui/scroll-area.tsx)
- [frontend/src/components/ui/select.tsx](frontend/src/components/ui/select.tsx)
- [frontend/src/components/ui/sheet.tsx](frontend/src/components/ui/sheet.tsx)
- [frontend/src/components/ui/sidebar.tsx](frontend/src/components/ui/sidebar.tsx)
- [frontend/src/components/ui/tabs.tsx](frontend/src/components/ui/tabs.tsx)
- [frontend/src/components/ui/textarea.tsx](frontend/src/components/ui/textarea.tsx)
- [frontend/src/features/flows/files/use-flow-files-search.ts](frontend/src/features/flows/files/use-flow-files-search.ts)
- [frontend/src/features/knowledges/knowledge-header.tsx](frontend/src/features/knowledges/knowledge-header.tsx)
- [frontend/src/features/resources/use-resources-search.ts](frontend/src/features/resources/use-resources-search.ts)
- [frontend/src/hooks/use-page-storage-keys.test.tsx](frontend/src/hooks/use-page-storage-keys.test.tsx)
- [frontend/src/hooks/use-page-storage-keys.ts](frontend/src/hooks/use-page-storage-keys.ts)
- [frontend/src/hooks/use-table-query-filter.test.tsx](frontend/src/hooks/use-table-query-filter.test.tsx)
- [frontend/src/hooks/use-table-query-filter.ts](frontend/src/hooks/use-table-query-filter.ts)
- [frontend/src/hooks/use-table-state.test.tsx](frontend/src/hooks/use-table-state.test.tsx)
- [frontend/src/hooks/use-table-state.ts](frontend/src/hooks/use-table-state.ts)
- [frontend/src/lib/compose-refs.ts](frontend/src/lib/compose-refs.ts)
- [frontend/src/lib/table-state.ts](frontend/src/lib/table-state.ts)
- [frontend/src/lib/url-params.ts](frontend/src/lib/url-params.ts)
- [frontend/src/pages/flows/flow.tsx](frontend/src/pages/flows/flow.tsx)
- [frontend/src/pages/templates/template.tsx](frontend/src/pages/templates/template.tsx)
- [frontend/src/providers/knowledges-provider.tsx](frontend/src/providers/knowledges-provider.tsx)
- [frontend/src/providers/templates-provider.tsx](frontend/src/providers/templates-provider.tsx)
- [frontend/src/types/tanstack-table.d.ts](frontend/src/types/tanstack-table.d.ts)

</details>



## Purpose and Scope

This section documents the frontend architectural subsystem responsible for entity management (flows, templates, knowledges, resources), high-performance data visualization (`DataTable`), unified URL/storage table state, list-to-detail navigation, inline editing, terminal viewing, and the foundational `shadcn`/Radix UI primitive library. 

Sources: `frontend/src/components/ui/data-table.tsx` [1-150](), `frontend/src/pages/templates/template.tsx` [1-70](), `frontend/src/hooks/use-table-state.ts` [1-60]()

---

## 1. List & Detail Entity Pages

PentAGI structures its main domain models (`flows`, `templates`, `knowledges`, `resources`) around a consistent **list-and-detail** pattern. Each entity domain provides a dedicated list view managed via TanStack Table or provider-backed arrays, paired with a dynamic detail view (`/flows/:flowId`, `/templates/:templateId`, `/knowledges/:knowledgeId`) featuring split layouts, header controls, unsaved change guards, and inline title editing.

```mermaid
graph TD
    User["User URL Navigation"] --> Router["React Router Routes"]
    Router --> ListPage["Entity List View DataTable"]
    Router --> DetailPage["Entity Detail Page template.tsx/flow.tsx"]
    
    subgraph DetailView ["Entity Detail Workspace"]
        DetailPage --> Header["AppHeader / KnowledgeHeader / flow.tsx"]
        DetailPage --> Split["DetailSplitLayout"]
        Header --> InlineEdit["InlineEditInput / useInlineEdit"]
        Header --> Nav["DetailNavigationSheet / useDetailNavigation"]
    end

    classDef default font-family:sans-serif;
```
*Diagram 1: Natural Language Space to Code Entity Space — Entity Routing & Detail Architecture*

Sources: `frontend/src/pages/templates/template.tsx` [1-50](), `frontend/src/pages/flows/flow.tsx` [1-85](), `frontend/src/features/knowledges/knowledge-header.tsx` [1-45]()

### Templates and Knowledges Entity Integration
Templates (`frontend/src/pages/templates/template.tsx`) and Knowledge documents (`frontend/src/providers/knowledges-provider.tsx`) leverage Zod validation schemas and Apollo Client mutations for real-time synchronization. The `KnowledgeHeader` component coordinates inline document renaming, deletion with confirmation dialogs, and anonymization workflows (`frontend/src/features/knowledges/knowledge-header.tsx`) [1-115]().

Sources: `frontend/src/pages/templates/template.tsx` [50-70](), `frontend/src/features/knowledges/knowledge-header.tsx` [100-156](), `frontend/src/providers/knowledges-provider.tsx` [1-45]()

---

## 2. DataTable Subsystem & Persisted State

The `DataTable` component (`frontend/src/components/ui/data-table.tsx`) is built on top of `@tanstack/react-table` and incorporates window-scrolled virtualization via `@tanstack/react-virtual` for datasets exceeding `VIRTUALIZATION_THRESHOLD` (50 rows).

```mermaid
graph TD
    RawData["Raw TData Array"] --> TanStack["useReactTable Core Models"]
    TanStack --> Filter["DataTableGlobalFilter columns & query"]
    Filter --> Virtualizer["useWindowVirtualList TanStack Virtual"]
    Virtualizer --> Render["Virtualized Table Rows / TableBody"]
    
    Storage["lib/table-state.ts"] --> StateSync["useTableState URL & LocalStorage"]
    StateSync --> TanStack

    classDef default font-family:sans-serif;
```
*Diagram 2: DataTable Data Flow and Virtualization Pipeline*

### Core Architectural Characteristics of DataTable
- **Global Filter & Multi-column Search**: `DataTableGlobalFilter` bundles column IDs and query strings to re-run filtering predicates safely without closure-staleness traps (`frontend/src/components/ui/data-table.tsx`) [66-75]().
- **Window Virtualization**: Renders only viewport-visible rows using estimated row sizes (`ROW_HEIGHT_ESTIMATE = 53`) to maintain high DOM performance on large logs or flow lists (`frontend/src/components/ui/data-table.tsx`) [150-164]().
- **State Persistence**: Sorting, column visibility, page size, and active search columns persist through storage keys managed by `usePageStorageKeys` and `lib/table-state.ts` (`frontend/src/components/ui/data-table.tsx`) [131-150]().

Sources: `frontend/src/components/ui/data-table.tsx` [1-168](), `frontend/src/hooks/use-table-state.ts` [1-82]()

---

## 3. Search Inputs & Detail Navigation

### Collapsible Search Input (`InputSearch`)
`InputSearch` provides an icon-only collapsed state that expands into a debounced text input when clicked or when triggered via platform hotkeys (`Mod+F`) (`frontend/src/components/ui/input-search.tsx`) [29-43](). It syncs external query changes while cancelling in-flight debounces (`frontend/src/components/ui/input-search.tsx`) [59-69]().

### Detail Navigation Sheets
`DetailNavigationSheet` implements a WAI-ARIA single-select listbox pattern with **roving tabindex** (`frontend/src/components/shared/detail-navigation/detail-navigation-sheet.tsx`) [31-41](). Only the currently focused option carries `tabIndex={0}`, while others hold `tabIndex={-1}`, allowing keyboard users to traverse lists efficiently with arrow keys.

```mermaid
graph TD
    SheetOpen["DetailNavigationSheet Opened"] --> FocusCheck["Check focusedId in indexById"]
    FocusCheck -->|Valid Index| FocusNode["buttonRefs.current.get(id).focus()"]
    FocusCheck -->|Fallback| FallbackItem["Select items[0]"]
    FallbackItem --> FocusNode
    
    Keyboard["KeyboardEvent ArrowDown / ArrowUp"] --> NavLogic["controller.handleItemSelect"]
    NavLogic --> URLPush["React Router navigate(getHref)"]

    classDef default font-family:sans-serif;
```
*Diagram 3: Navigation Sheet Focus Management and Routing Flow*

Sources: `frontend/src/components/ui/input-search.tsx` [29-69](), `frontend/src/components/shared/detail-navigation/detail-navigation-sheet.tsx` [31-110]()

---

## 4. Inline Edit & Terminal Viewer

### Inline Edit Subsystem
The inline edit pattern (`frontend/src/components/shared/inline-edit/inline-edit-input.tsx`) supports quick-renaming for flows, templates, and knowledge titles directly inside breadcrumb headers. It manages focus, escape-to-cancel, enter-to-save handlers, and busy states during asynchronous mutations.

### Terminal Viewer
The terminal viewer subsystem (`frontend/src/components/shared/terminal/terminal.tsx`, `frontend/src/components/shared/terminal/use-xterm.ts`) wraps `xterm.js` to render real-time container command execution outputs, logs, and interactive shell streams associated with flow task execution.

Sources: `frontend/src/components/shared/inline-edit/inline-edit-input.tsx` [1-50](), `frontend/src/components/shared/terminal/terminal.tsx` [1-30]()

---

## 5. Shadcn / Radix UI Primitive Library

PentAGI's UI library is composed of styled `shadcn/ui` components backed by unstyled Radix UI primitives and Tailwind CSS.

| Component Category | Key Files / Paths | Purpose / Radix Primitive |
| :--- | :--- | :--- |
| **Buttons & Badges** | `frontend/src/components/ui/button.tsx`, `frontend/src/components/ui/badge.tsx` | Variant-driven action elements (`cva`), Slot support. |
| **Overlays & Dialogs** | `frontend/src/components/ui/dialog.tsx`, `frontend/src/components/ui/sheet.tsx` | Modal dialogs and sliding navigation drawers via Radix Dialog/Sheet. |
| **Dropdowns & Menus** | `frontend/src/components/ui/dropdown-menu.tsx`, `frontend/src/components/ui/context-menu.tsx` | Context menus and popovers for row actions. |
| **Inputs & Forms** | `frontend/src/components/ui/input.tsx`, `frontend/src/components/ui/select.tsx`, `frontend/src/components/ui/textarea.tsx` | Form controls with validation styling and aria states. |

Sources: `frontend/src/components/ui/button.tsx` [1-64](), `frontend/src/components/ui/badge.tsx` [1-50]()

---

# Page: File Manager & Resources UI

# File Manager & Resources UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/shared/file-manager/file-manager-actions.tsx](frontend/src/components/shared/file-manager/file-manager-actions.tsx)
- [frontend/src/components/shared/file-manager/file-manager-bulk-actions-bar.tsx](frontend/src/components/shared/file-manager/file-manager-bulk-actions-bar.tsx)
- [frontend/src/components/shared/file-manager/file-manager-row.tsx](frontend/src/components/shared/file-manager/file-manager-row.tsx)
- [frontend/src/components/shared/file-manager/file-manager-skeleton.tsx](frontend/src/components/shared/file-manager/file-manager-skeleton.tsx)
- [frontend/src/components/shared/file-manager/file-manager-tree-node.tsx](frontend/src/components/shared/file-manager/file-manager-tree-node.tsx)
- [frontend/src/components/shared/file-manager/file-manager-types.ts](frontend/src/components/shared/file-manager/file-manager-types.ts)
- [frontend/src/components/shared/file-manager/file-manager-utils.test.ts](frontend/src/components/shared/file-manager/file-manager-utils.test.ts)
- [frontend/src/components/shared/file-manager/file-manager-utils.ts](frontend/src/components/shared/file-manager/file-manager-utils.ts)
- [frontend/src/components/shared/file-manager/file-manager.tsx](frontend/src/components/shared/file-manager/file-manager.tsx)
- [frontend/src/components/shared/file-manager/use-file-manager-data.ts](frontend/src/components/shared/file-manager/use-file-manager-data.ts)
- [frontend/src/components/shared/file-manager/use-file-manager-dnd.ts](frontend/src/components/shared/file-manager/use-file-manager-dnd.ts)
- [frontend/src/components/shared/file-manager/use-file-manager-expansion.ts](frontend/src/components/shared/file-manager/use-file-manager-expansion.ts)
- [frontend/src/components/shared/file-manager/use-file-manager-sorting.ts](frontend/src/components/shared/file-manager/use-file-manager-sorting.ts)
- [frontend/src/components/ui/autocomplete.tsx](frontend/src/components/ui/autocomplete.tsx)
- [frontend/src/components/ui/form-submit-button.tsx](frontend/src/components/ui/form-submit-button.tsx)
- [frontend/src/features/flows/files/flow-files-attach-resources-dialog.tsx](frontend/src/features/flows/files/flow-files-attach-resources-dialog.tsx)
- [frontend/src/features/flows/files/flow-files-constants.ts](frontend/src/features/flows/files/flow-files-constants.ts)
- [frontend/src/features/flows/files/flow-files-promote-dialog.tsx](frontend/src/features/flows/files/flow-files-promote-dialog.tsx)
- [frontend/src/features/flows/files/flow-files-pull-dialog.tsx](frontend/src/features/flows/files/flow-files-pull-dialog.tsx)
- [frontend/src/features/flows/files/flow-files-utils.ts](frontend/src/features/flows/files/flow-files-utils.ts)
- [frontend/src/features/flows/files/flow-files.tsx](frontend/src/features/flows/files/flow-files.tsx)
- [frontend/src/features/flows/files/use-flow-container-files.ts](frontend/src/features/flows/files/use-flow-container-files.ts)
- [frontend/src/features/flows/files/use-flow-files-data.ts](frontend/src/features/flows/files/use-flow-files-data.ts)
- [frontend/src/features/flows/files/use-flow-files-delete.ts](frontend/src/features/flows/files/use-flow-files-delete.ts)
- [frontend/src/features/flows/files/use-flow-files-pull.ts](frontend/src/features/flows/files/use-flow-files-pull.ts)
- [frontend/src/features/flows/files/use-flow-files-realtime.ts](frontend/src/features/flows/files/use-flow-files-realtime.ts)
- [frontend/src/features/flows/files/use-flow-files-upload.ts](frontend/src/features/flows/files/use-flow-files-upload.ts)
- [frontend/src/features/flows/flow-form.tsx](frontend/src/features/flows/flow-form.tsx)
- [frontend/src/features/resources/resources-copy-dialog.tsx](frontend/src/features/resources/resources-copy-dialog.tsx)
- [frontend/src/features/resources/resources-mkdir-dialog.tsx](frontend/src/features/resources/resources-mkdir-dialog.tsx)
- [frontend/src/features/resources/resources-move-dialog.tsx](frontend/src/features/resources/resources-move-dialog.tsx)
- [frontend/src/features/resources/use-resources-upload.ts](frontend/src/features/resources/use-resources-upload.ts)
- [frontend/src/hooks/use-auto-scroll.ts](frontend/src/hooks/use-auto-scroll.ts)
- [frontend/src/hooks/use-controllable.ts](frontend/src/hooks/use-controllable.ts)
- [frontend/src/hooks/use-files-drag-and-drop.ts](frontend/src/hooks/use-files-drag-and-drop.ts)
- [frontend/src/lib/upload-validation.test.ts](frontend/src/lib/upload-validation.test.ts)
- [frontend/src/lib/upload-validation.ts](frontend/src/lib/upload-validation.ts)
- [frontend/src/providers/favorites-provider.tsx](frontend/src/providers/favorites-provider.tsx)
- [frontend/src/providers/resources-provider.tsx](frontend/src/providers/resources-provider.tsx)

</details>



This section details the frontend architecture supporting hierarchical file management, flow workspace file caching, container synchronization, resource library manipulation, and specialized workflow dialogs (pull, promote, move, copy, and attach). The system bridges rich UI components built on Shadcn/Radix primitives with robust backend REST and GraphQL endpoints.

---

## 1. Hierarchical File Manager Architecture

The core file exploration component is encapsulated by `FileManager` [frontend/src/components/shared/file-manager/file-manager.tsx:110](). It handles nested folder structures, multi-row selection, tree expansion state, column sorting, and context menus.

Files are provided as a flat array of `FileNode` objects and transformed into a hierarchical tree structure via `buildFileManagerTree` [frontend/src/components/shared/file-manager/file-manager-utils.ts:182](). This function sorts entries alphabetically by path, extracts path segments, builds synthetic group roots (such as `uploads/` or `container/`), and links child files to their respective parent directories using an in-memory `Map`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Flat File Array Input"] --> B["Tree Builder"]
        B --> C["Virtual Directory Node Tree"]
        C --> D["Interactive Tree View UI"]
    end
    subgraph "Code Entity Space"
        E["FileNode[]"] --> F["buildFileManagerTree()"]
        F --> G["FileManagerInternalNode[]"]
        G --> H["FileManagerTreeNode & FileManagerRow"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
*Diagram 1: Bridging flat file lists to hierarchical tree nodes via `buildFileManagerTree`.*

Sources: `frontend/src/components/shared/file-manager/file-manager.tsx:110-212` (), `frontend/src/components/shared/file-manager/file-manager-utils.ts:182-231` ()

---

## 2. Flow Files Panel & Container Synchronization

The `FlowFiles` component manages files associated with an active execution flow [frontend/src/features/flows/files/flow-files.tsx:42](). It integrates data hooks (`useFlowFilesData`) with real-time updates via `useFlowFilesRealtime` and supports direct drag-and-drop file uploads [frontend/src/features/flows/files/flow-files.tsx:48-57]().

When interacting with a running container, `useFlowContainerFiles` fetches live listings of absolute container paths (e.g., `/work`) [frontend/src/features/flows/files/use-flow-container-files.ts:56](). The hook maintains a request token sequence (`currentTokenRef`) to prevent race conditions during rapid directory drill-down and manages shallow tree listings.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Opens Pull Dialog"] --> B["Fetch Absolute Container Path"]
        B --> C["Map Container Files to FileNodes"]
        C --> D["Render in FileManager"]
    end
    subgraph "Code Entity Space"
        E["FlowFilesPullDialogForm"] --> F["useFlowContainerFiles()"]
        F --> G["api.get(FLOW_FILES_CONTAINER_API_PATH)"]
        G --> H["containerFileToFileNode()"]
        H --> I["FileManager"]
    end
    A -.-> E
    B -.-> F
    B -.-> G
    C -.-> H
    D -.-> I
```
*Diagram 2: Flow container file pulling data pipeline.*

Sources: `frontend/src/features/flows/files/flow-files.tsx:42-175` (), `frontend/src/features/flows/files/flow-files-pull-dialog.tsx:95-187` (), `frontend/src/features/flows/files/use-flow-container-files.ts:56-159` ()

---

## 3. Upload Validation & Drag-and-Drop

Drag-and-drop operations across both flow files and resource libraries are powered by `useFilesDragAndDrop` [frontend/src/features/flows/files/flow-files.tsx:57](). It intercepts native `dragenter`, `dragover`, and `drop` events, ensuring drops are accepted only when the container or target path is ready (`canAcceptDrop`) [frontend/src/features/flows/files/flow-files.tsx:56](). Upload payloads undergo client-side validation against size constraints and disallowed extensions.

Sources: `frontend/src/features/flows/files/flow-files.tsx:57-60` ()

---

## 4. Operation Dialogs: Pull, Promote, Move, Copy, & Attach

Complex file transformations are executed via dedicated modal dialogs that leverage an `useOverwrite` orchestration hook to preflight potential path conflicts before committing operations to the backend:

- **Pull Dialog (`FlowFilesPullDialog`)**: Synchronizes files from the container into the flow cache, handling path normalization (`normalizeContainerPath`) [frontend/src/features/flows/files/flow-files-pull-dialog.tsx:68]().
- **Promote Dialog (`FlowFilesPromoteDialog`)**: Promotes flow cache files into permanent user resources. It calculates target destinations based on single or multi-file selection batches [frontend/src/features/flows/files/flow-files-promote-dialog.tsx:59-97]().
- **Move Dialog (`ResourcesMoveDialog`)**: Relocates or renames resources within the user library, supporting single-file target edits and multi-file batch moves into common parent directories [frontend/src/features/resources/resources-move-dialog.tsx:62-66]().
- **Copy Dialog (`ResourcesCopyDialog`)**: Duplicates resources, automatically appending a `-copy` suffix to single files following Finder-like conventions [frontend/src/features/resources/resources-copy-dialog.tsx:51-61]().
- **Attach Resources Dialog (`FlowFilesAttachResourcesDialog`)**: Attaches existing global user resources into a flow's local working directory [frontend/src/features/flows/files/flow-files-attach-resources-dialog.tsx:117-129]().
- **Directory Creation Dialog (`ResourcesMkdirDialog`)**: Creates virtual directories within the resource library using `resourcesMkdirFormSchema` [frontend/src/features/resources/resources-mkdir-dialog.tsx:53-56]().

Sources: `frontend/src/features/flows/files/flow-files-promote-dialog.tsx:109-177` (), `frontend/src/features/resources/resources-move-dialog.tsx:68-142` (), `frontend/src/features/resources/resources-copy-dialog.tsx:80-146` (), `frontend/src/features/flows/files/flow-files-attach-resources-dialog.tsx:49-165` (), `frontend/src/features/resources/resources-mkdir-dialog.tsx:28-68` ()

---

# Page: Dashboard & Flow Workspace UI

# Dashboard & Flow Workspace UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/e2e/specs/cross/responsive.spec.ts](frontend/e2e/specs/cross/responsive.spec.ts)
- [frontend/e2e/specs/flows/pager.spec.ts](frontend/e2e/specs/flows/pager.spec.ts)
- [frontend/src/components/dashboard/chart-card.tsx](frontend/src/components/dashboard/chart-card.tsx)
- [frontend/src/components/dashboard/chart-tooltip.tsx](frontend/src/components/dashboard/chart-tooltip.tsx)
- [frontend/src/components/dashboard/index.ts](frontend/src/components/dashboard/index.ts)
- [frontend/src/components/dashboard/metric-card.tsx](frontend/src/components/dashboard/metric-card.tsx)
- [frontend/src/components/icons/flow-status-badge.tsx](frontend/src/components/icons/flow-status-badge.tsx)
- [frontend/src/components/layouts/app/app-header.tsx](frontend/src/components/layouts/app/app-header.tsx)
- [frontend/src/components/shared/detail-navigation/detail-navigation-buttons.tsx](frontend/src/components/shared/detail-navigation/detail-navigation-buttons.tsx)
- [frontend/src/components/shared/detail-navigation/detail-navigation-toolbar.test.tsx](frontend/src/components/shared/detail-navigation/detail-navigation-toolbar.test.tsx)
- [frontend/src/components/ui/calendar.tsx](frontend/src/components/ui/calendar.tsx)
- [frontend/src/features/flows/agents/flow-agents.tsx](frontend/src/features/flows/agents/flow-agents.tsx)
- [frontend/src/features/flows/dashboard/flow-dashboard-overview.tsx](frontend/src/features/flows/dashboard/flow-dashboard-overview.tsx)
- [frontend/src/features/flows/messages/flow-assistant-messages.tsx](frontend/src/features/flows/messages/flow-assistant-messages.tsx)
- [frontend/src/features/flows/messages/flow-automation-messages.tsx](frontend/src/features/flows/messages/flow-automation-messages.tsx)
- [frontend/src/features/flows/screenshots/flow-screenshots.tsx](frontend/src/features/flows/screenshots/flow-screenshots.tsx)
- [frontend/src/features/flows/tasks/flow-tasks.tsx](frontend/src/features/flows/tasks/flow-tasks.tsx)
- [frontend/src/features/flows/terminal/flow-terminal.tsx](frontend/src/features/flows/terminal/flow-terminal.tsx)
- [frontend/src/features/flows/tools/flow-tools.tsx](frontend/src/features/flows/tools/flow-tools.tsx)
- [frontend/src/features/flows/vector-stores/flow-vector-stores.tsx](frontend/src/features/flows/vector-stores/flow-vector-stores.tsx)
- [frontend/src/lib/storage-keys.ts](frontend/src/lib/storage-keys.ts)
- [frontend/src/lib/utils/format.ts](frontend/src/lib/utils/format.ts)
- [frontend/src/pages/dashboard/dashboard-analytics.tsx](frontend/src/pages/dashboard/dashboard-analytics.tsx)
- [frontend/src/pages/dashboard/dashboard-overview.tsx](frontend/src/pages/dashboard/dashboard-overview.tsx)
- [frontend/src/pages/dashboard/dashboard.tsx](frontend/src/pages/dashboard/dashboard.tsx)
- [frontend/src/pages/flows/new-flow.tsx](frontend/src/pages/flows/new-flow.tsx)
- [frontend/src/providers/flow-provider.tsx](frontend/src/providers/flow-provider.tsx)

</details>



## Purpose and Scope

This document details the architecture and implementation of the PentAGI analytical dashboard and the interactive flow workspace UI. It covers global usage analytics, metric aggregation, date-range filtering, and the real-time React subscription model driving the seven dedicated flow workspace tabs: messages, agents, tasks, terminal, screenshots, vector stores, and tools.

Sources: `frontend/src/pages/dashboard/dashboard.tsx`, `frontend/src/pages/dashboard/dashboard-analytics.tsx`, `frontend/src/providers/flow-provider.tsx`

---

## 1. Analytics Dashboard & Metrics Architecture

The analytics dashboard provides global operational visibility into token usage, cost accumulation, tool execution counts, and flow creation velocities across configurable time windows (`Week`, `Month`, `Quarter`). 

### Core Components and State Management

The dashboard container component [`frontend/src/pages/dashboard/dashboard.tsx:42-136`]() manages two primary tabs: **Analytics** and **Overview**. Period transitions and tab switching leverage React's `useTransition` hook to prevent main-thread locking when mounting heavy Recharts visual components.

```mermaid
graph TD
    Dashboard["Dashboard() <br/> frontend/src/pages/dashboard/dashboard.tsx:42"] --> TabState{"activeTab"}
    TabState -->|"analytics"| Analytics["DashboardAnalytics() <br/> frontend/src/pages/dashboard/dashboard-analytics.tsx:64"]
    TabState -->|"overview"| Overview["DashboardOverview() <br/> frontend/src/pages/dashboard/dashboard-overview.tsx:21"]
    
    Analytics --> Queries1["UsageStatsByPeriodDocument <br/> ToolcallsStatsByPeriodDocument <br/> FlowsStatsByPeriodDocument"]
    Overview --> Queries2["UsageStatsTotalDocument <br/> ToolcallsStatsTotalDocument <br/> FlowsStatsTotalDocument"]

    Queries1 --> ApolloClient["Apollo Client Cache"]
    Queries2 --> ApolloClient
```
*Figure 1: Dashboard architectural mapping from high-level view selection to GraphQL query execution.*

Sources: `frontend/src/pages/dashboard/dashboard.tsx:42-136`, `frontend/src/pages/dashboard/dashboard-analytics.tsx:64-95`, `frontend/src/pages/dashboard/dashboard-overview.tsx:21-57`

### Date Ranges and Analytics Queries

The `DashboardAnalytics` component [`frontend/src/pages/dashboard/dashboard-analytics.tsx:64-163`]() accepts a `UsageStatsPeriod` enum (`Week`, `Month`, `Quarter`) and executes time-bucketed queries against the GraphQL layer. It resolves the client's local timezone via `Intl.DateTimeFormat().resolvedOptions().timeZone` to align time-series data bins correctly.

| GraphQL Document | Purpose | File Pointer |
| :--- | :--- | :--- |
| `UsageStatsByPeriodDocument` | Token consumption (`totalUsageIn`, `totalUsageOut`, cache stats) and cost metrics over time | `frontend/src/pages/dashboard/dashboard-analytics.tsx:71-73` |
| `ToolcallsStatsByPeriodDocument` | Tool execution frequency and duration aggregates per period bucket | `frontend/src/pages/dashboard/dashboard-analytics.tsx:78-80` |
| `FlowsStatsByPeriodDocument` | Flow, task, subtask, and assistant creation counts over time | `frontend/src/pages/dashboard/dashboard-analytics.tsx:85-87` |
| `FlowsExecutionStatsByPeriodDocument` | Detailed task/subtask duration trees for execution breakdown | `frontend/src/pages/dashboard/dashboard-analytics.tsx:92-94` |

Sources: `frontend/src/pages/dashboard/dashboard-analytics.tsx:64-147`

---

## 2. Flow Workspace & Real-Time Synchronization

When navigating to an individual flow (`/flows/:flowId`), the `FlowProvider` component [`frontend/src/providers/flow-provider.tsx:150-181`]() establishes the active execution context and binds a suite of GraphQL subscriptions to update the UI reactively.

### Subscription Architecture

`FlowProvider` mounts multiple subscriptions to listen for incremental state changes emitted by backend workers. This prevents manual polling and ensures immediate rendering of logs, terminal output, and tool invocations.

```mermaid
graph TD
    FlowProvider["FlowProvider() <br/> frontend/src/providers/flow-provider.tsx:150"] --> Sub1["AssistantLogAddedDocument"]
    FlowProvider --> Sub2["MessageLogAddedDocument"]
    FlowProvider --> Sub3["TerminalLogAddedDocument"]
    FlowProvider --> Sub4["ScreenshotAddedDocument"]
    FlowProvider --> Sub5["VectorStoreLogAddedDocument"]
    FlowProvider --> Sub6["SearchLogAddedDocument"]

    Sub1 --> ApolloStore["Apollo Client Cache Store"]
    Sub2 --> ApolloStore
    Sub3 --> ApolloStore
    Sub4 --> ApolloStore
    Sub5 --> ApolloStore
    Sub6 --> ApolloStore

    ApolloStore --> Tabs["Workspace UI Tabs"]
```
*Figure 2: Real-time subscription event flow from backend workers through Apollo Client to workspace tabs.*

Sources: `frontend/src/providers/flow-provider.tsx:1-36`, `frontend/src/providers/flow-provider.tsx:150-181`

---

## 3. Flow Workspace Tabs & Specialized Views

The flow workspace interface exposes seven distinct tabs inside the flow detail view. Each tab targets a specific category of agent execution telemetry or interactive controls.

### 1. Messages Tab
Renders conversational turns between the user, primary orchestrator, and specialized agents. It supports both automation message feeds (`frontend/src/features/flows/messages/flow-automation-messages.tsx`()) and interactive assistant chat streams (`frontend/src/features/flows/messages/flow-assistant-messages.tsx`()).

### 2. Agents Tab
Managed via `frontend/src/features/flows/agents/flow-agents.tsx`(), this tab displays the hierarchy of active agents, their assigned roles, current operational state, and per-agent token limits or reasoning parameters.

### 3. Tasks Tab
Implemented in `frontend/src/features/flows/tasks/flow-tasks.tsx`(), this view presents the task and subtask decomposition tree generated by the planner/Primary Agent, tracking execution progress, completion status, and dynamic patch refinements.

### 4. Terminal Tab
The terminal component [`frontend/src/features/flows/terminal/flow-terminal.tsx`]() renders real-time stdout/stderr streams captured from sandbox execution environments via `TerminalLogAddedDocument` subscriptions [`frontend/src/providers/flow-provider.tsx:34()`]().

### 5. Screenshots Tab
Managed in `frontend/src/features/flows/screenshots/flow-screenshots.tsx`(), this grid displays browser automation visual checkpoints captured during web penetration testing tasks, driven by `ScreenshotAddedDocument` events [`frontend/src/providers/flow-provider.tsx:27()`]().

### 6. Vector Stores Tab
Implemented in `frontend/src/features/flows/vector-stores/flow-vector-stores.tsx`(), this view exposes semantic memory searches, indexed document snippets, and vector embedding retrieval logs populated by `VectorStoreLogAddedDocument` [`frontend/src/providers/flow-provider.tsx:35()`]().

### 7. Tools Tab
Managed via `frontend/src/features/flows/tools/flow-tools.tsx`(), this component logs tool invocations, argument payloads, execution durations, and return values across the `FlowToolsExecutor` and `ContextToolsExecutor` runtimes.

Sources: `frontend/src/providers/flow-provider.tsx:1-36`, `frontend/src/features/flows/terminal/flow-terminal.tsx`

---

# Page: Backend Application

# Backend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [Dockerfile](Dockerfile)
- [backend/cmd/etester/main.go](backend/cmd/etester/main.go)
- [backend/cmd/ftester/main.go](backend/cmd/ftester/main.go)
- [backend/cmd/installer/checker/checker.go](backend/cmd/installer/checker/checker.go)
- [backend/cmd/installer/checker/helpers.go](backend/cmd/installer/checker/helpers.go)
- [backend/cmd/installer/checker/helpers_test.go](backend/cmd/installer/checker/helpers_test.go)
- [backend/cmd/installer/checker/updates.go](backend/cmd/installer/checker/updates.go)
- [backend/cmd/installer/checker/updates_test.go](backend/cmd/installer/checker/updates_test.go)
- [backend/cmd/installer/processor/pg.go](backend/cmd/installer/processor/pg.go)
- [backend/cmd/pentagi/main.go](backend/cmd/pentagi/main.go)
- [backend/docs/database.md](backend/docs/database.md)
- [backend/go.mod](backend/go.mod)
- [backend/go.sum](backend/go.sum)
- [backend/pkg/observability/otelclient.go](backend/pkg/observability/otelclient.go)
- [backend/pkg/observability/otelclient_test.go](backend/pkg/observability/otelclient_test.go)

</details>



The PentAGI backend is a Go-based server (powered by Go 1.26) that serves as the central orchestration layer for the AI-powered penetration testing platform [backend/go.mod:3](). It provides GraphQL and REST APIs, manages AI agent execution, integrates with multiple LLM providers, orchestrates Docker containers for security tool execution, and handles data persistence with PostgreSQL, `sqlc`, GORM, and `pgvector` for semantic search capabilities [backend/cmd/pentagi/main.go:20-159]().

## Core Architecture Overview

The backend follows a modular architecture centered around a GraphQL API and a REST API managed by the Gin framework. The application router and initialization sequence in `main.go` load tenant configurations, initialize observability clients (Langfuse and OpenTelemetry), establish database connections, and run Goose migrations [backend/cmd/pentagi/main.go:58-196]().

### System Component Map
This diagram bridges high-level system components to their corresponding code-level representations and dependencies.

```mermaid
graph TB
    subgraph "API Layer [pkg/server]"
        GraphQL["GraphQL Server<br/>(github.com/99designs/gqlgen)"]
        REST["REST Endpoints<br/>(pkg/server/services)"]
        Router["Gin Router<br/>(pkg/server/router.go)"]
    end
    
    subgraph "Services [pkg/server/services]"
        UserService["UserService<br/>(pkg/server/services/users.go)"]
        FlowService["FlowService<br/>(pkg/server/services/flows.go)"]
        AuthService["AuthService<br/>(pkg/server/services/auth.go)"]
    end
    
    subgraph "Data Layer [pkg/database]"
        PgVector["pgvector Store<br/>(pkg/database/knowledge)"]
        GormDB["GORM DB<br/>(github.com/jinzhu/gorm)"]
        SqlcQueries["sqlc Queries<br/>(pkg/database)"]
    end
    
    subgraph "External Integrations"
        LLMProviders["ProviderController<br/>(pkg/providers)"]
        DockerClient["DockerClient<br/>(pkg/docker)"]
        Telemetry["TelemetryClient<br/>(pkg/observability)"]
    end
    
    Router --> REST
    Router --> GraphQL
    REST --> UserService
    REST --> FlowService
    UserService --> GormDB
    FlowService --> LLMProviders
    FlowService --> DockerClient
    GraphQL --> PgVector
    UserService --> SqlcQueries
```

Sources: [backend/cmd/pentagi/main.go:20-159](), [backend/go.mod:6-60]()

## Key Subsystems

The backend is divided into several specialized domains. For detailed technical information, refer to the respective child pages:

### Dependencies & Module System
The project leverages a robust set of Go modules including Gin for HTTP routing, GQLGen for GraphQL, `sqlc` and GORM for database operations, LangChainGo for AI orchestration, and OpenTelemetry for distributed monitoring [backend/go.mod:5-83](). 
For details, see [Dependencies & Module System](#4.1).

### API Layer & Routing
The server utilizes `gin-gonic/gin` to expose a versioned REST API (`/api/v1`) alongside a high-performance GraphQL endpoint [backend/go.mod:30](). It configures comprehensive middleware chains for CORS, gzip compression, session management, authentication, and Swagger documentation generation.
For details, see [API Layer & Routing](#4.2).

### Authentication & Authorization
PentAGI implements a dual authentication system combining session cookies and API tokens, alongside OAuth2 providers (Google and GitHub) [backend/cmd/pentagi/main.go:20-35](). Requests are guarded by JWT validation and role-based access control (RBAC) layers optimized with local caching strategies.
For details, see [Authentication & Authorization](#4.3).

### User & Role Management
The user management subsystem handles user registration, credential hashing, profile preferences, and privilege assignments [backend/go.mod:74](). It integrates GORM models with strict validation rules for security compliance.
For details, see [User & Role Management](#4.4).

### File Storage: Flow Files & User Resources
Management of workspace directory layouts, flow-specific artifacts, and blob-based user resources is handled via dedicated packages [backend/cmd/pentagi/main.go:80](). Path sanitization and container sync mechanisms ensure isolated and secure file operations.
For details, see [File Storage: Flow Files & User Resources](#4.5).

Sources: [backend/go.mod:5-83](), [backend/cmd/pentagi/main.go:58-159]()

## Data Persistence & Validation

The backend combines `sqlc` for type-safe SQL queries with GORM for relational models (`User`, `Flow`, `Task`, `Role`) and `pgvector` for vector similarity searches [backend/go.mod:38-48](). Database schema migrations are handled automatically at startup using Goose [backend/cmd/pentagi/main.go:160-195]().

| Component | Technology | Role |
|-----------|------------|------|
| **Relational Data** | GORM / sqlc | Management of users, flows, tasks, assistants, and tokens [backend/go.mod:38-40]() |
| **Validation** | go-playground/validator | Input sanitization and strict password/email rules [backend/go.mod:32]() |
| **Semantic Store** | pgvector-go | Storage and similarity search for agent knowledge and embeddings [backend/go.mod:48]() |
| **Migrations** | goose/v3 | Automated schema versioning and tenant schema isolation [backend/go.mod:49]() |

Sources: [backend/go.mod:32-49](), [backend/cmd/pentagi/main.go:111-196]()

## Observability & Telemetry

The server embeds comprehensive instrumentation through OpenTelemetry and Langfuse clients [backend/pkg/observability/otelclient.go:38-51](). Metrics collection covers Go runtime statistics and server process metrics, with non-blocking gRPC connections ensuring that downstream telemetry collector outages do not disrupt core platform startup [backend/cmd/pentagi/main.go:85-108](), [backend/pkg/observability/otelclient.go:98-115]().

Sources: [backend/pkg/observability/otelclient.go:38-168](), [backend/cmd/pentagi/main.go:85-108]()

---

# Page: Dependencies & Module System

# Dependencies & Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [Dockerfile](Dockerfile)
- [backend/cmd/etester/main.go](backend/cmd/etester/main.go)
- [backend/cmd/ftester/main.go](backend/cmd/ftester/main.go)
- [backend/cmd/installer/checker/checker.go](backend/cmd/installer/checker/checker.go)
- [backend/cmd/installer/checker/helpers.go](backend/cmd/installer/checker/helpers.go)
- [backend/cmd/installer/checker/helpers_test.go](backend/cmd/installer/checker/helpers_test.go)
- [backend/cmd/installer/checker/updates.go](backend/cmd/installer/checker/updates.go)
- [backend/cmd/installer/checker/updates_test.go](backend/cmd/installer/checker/updates_test.go)
- [backend/cmd/installer/processor/pg.go](backend/cmd/installer/processor/pg.go)
- [backend/cmd/pentagi/main.go](backend/cmd/pentagi/main.go)
- [backend/docs/database.md](backend/docs/database.md)
- [backend/go.mod](backend/go.mod)
- [backend/go.sum](backend/go.sum)
- [backend/pkg/observability/otelclient.go](backend/pkg/observability/otelclient.go)
- [backend/pkg/observability/otelclient_test.go](backend/pkg/observability/otelclient_test.go)

</details>



## Purpose and Scope

This document describes PentAGI's dependency management system, covering backend (Go) module configuration, major library integrations (Gin, sqlc, LangChain, OpenTelemetry), and build system components. It details how the application is structured as a Go module and how external libraries are utilized to provide core functionality like LLM orchestration, container management, and observability.

Sources: `[backend/go.mod:1-83]`, `[Dockerfile:1-187]`

## Go Backend Module System

### Module Configuration (`go.mod` & `go.sum`)

PentAGI uses Go modules (`go.mod`) as the primary dependency management system. The module is defined at `[backend/go.mod:1-3]` with the identifier `pentagi` and requires Go `1.26.5`. Direct dependencies are declared in `[backend/go.mod:5-83]`, with transitive dependencies resolved and secured via the checksum file `[backend/go.sum:1-884]`.

The following diagram maps the logical dependency subsystems to their corresponding Go package initializations during application startup in `[backend/cmd/pentagi/main.go:39-197]()`:

Title: "Module Dependency to Code Entity Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ConfigMgmt["Configuration Management"]
        TelemetrySys["Telemetry & Observability"]
        DatabaseEngine["Database & Schema Engine"]
        LLMOrchestration["LLM & Agent Orchestration"]
    end

    subgraph "CodeEntitySpace"
        ConfigLoad["config.NewConfig [backend/cmd/pentagi/main.go:58]"]
        TelemetryInit["observability.NewTelemetryClient [backend/cmd/pentagi/main.go:93]"]
        TenantInit["database.EnsureTenantSchema [backend/cmd/pentagi/main.go:111]"]
        SqlOpen["sql.Open [backend/cmd/pentagi/main.go:120]"]
        DbNew["database.New [backend/cmd/pentagi/main.go:133]"]
        GormNew["database.NewGorm [backend/cmd/pentagi/main.go:138]"]
    end

    ConfigMgmt --> ConfigLoad
    TelemetrySys --> TelemetryInit
    DatabaseEngine --> TenantInit
    DatabaseEngine --> SqlOpen
    SqlOpen --> DbNew
    SqlOpen --> GormNew
```

Sources: `[backend/go.mod:1-83]`, `[backend/go.sum:1-884]`, `[backend/cmd/pentagi/main.go:39-197]`

### Major Dependency Categories

#### API and Web Framework

The HTTP server and API routing rely on the Gin framework combined with GraphQL and OpenAPI generation components:
- **Gin Framework**: `github.com/gin-gonic/gin` (`[backend/go.mod:30]`) handles HTTP routing, recovery, and middleware chains.
- **GraphQL Engine**: `github.com/99designs/gqlgen` (`[backend/go.mod:6]`) provides schema-first GraphQL code generation alongside `github.com/vektah/gqlparser/v2` (`[backend/go.mod:57]`) and WebSocket subscription support via `github.com/gorilla/websocket` (`[backend/go.mod:35]`).
- **OpenAPI Documentation**: `github.com/swaggo/swag` (`[backend/go.mod:56]`) and `github.com/swaggo/gin-swagger` (`[backend/go.mod:55]`) generate and serve interactive Swagger documentation.

Sources: `[backend/go.mod:6]`, `[backend/go.mod:30]`, `[backend/go.mod:35]`, `[backend/go.mod:55-56]`, `[backend/go.mod:57]`

#### LLM and AI Integration

Agentic reasoning and model interactions are driven by specialized forks and provider SDKs:
- **LangChain Go Fork**: `github.com/vxcontrol/langchaingo` (`[backend/go.mod:60]`) version `v0.1.14-update.8` provides customized LLM abstractions, prompt templates, and tool-calling interfaces optimized for security workflows.
- **Cloud Provider SDKs**: `github.com/aws/aws-sdk-go-v2` (`[backend/go.mod:7]`) with `bedrockruntime` (`[backend/go.mod:10]`) handles Amazon Bedrock integration, while `google.golang.org/api` (`[backend/go.mod:80]`) connects to Google VertexAI.
- **Local Inference**: `github.com/ollama/ollama` (`[backend/go.mod:47]`) integrates local model runtimes.

Sources: `[backend/go.mod:7-10]`, `[backend/go.mod:47]`, `[backend/go.mod:60]`, `[backend/go.mod:80]`

#### Database, Storage, and Migrations

Data persistence layers utilize pgx, GORM, and migration managers:
- **PostgreSQL Drivers**: `github.com/jackc/pgx/v5` (`[backend/go.mod:38]`) serves as the high-performance driver and connection pool manager (`[backend/cmd/pentagi/main.go:145-154]()`), while `github.com/jinzhu/gorm` (`[backend/go.mod:39]`) provides ORM capabilities (`[backend/cmd/pentagi/main.go:138]()`).
- **Vector Extensions**: `github.com/pgvector/pgvector-go` (`[backend/go.mod:48]`) enables vector similarity search for knowledge management and embeddings (`[backend/cmd/etester/main.go:103]()`).
- **Schema Migrations**: `github.com/pressly/goose/v3` (`[backend/go.mod:49]`) executes embedded SQL migrations (`[backend/cmd/pentagi/main.go:160-184]()`).

Sources: `[backend/go.mod:38-39]`, `[backend/go.mod:48-49]`, `[backend/cmd/pentagi/main.go:138-184]`, `[backend/cmd/etester/main.go:103]`

#### Docker and Container Management

Tool execution environments are orchestrated using container APIs:
- **Moby Container SDK**: `github.com/moby/moby/client` (`[backend/go.mod:45]`) and `github.com/moby/moby/api` (`[backend/go.mod:44]`) allow programmatic container lifecycle management, container list retrieval (`[backend/cmd/installer/checker/helpers.go:239]()`), and docker daemon pinging (`[backend/cmd/installer/checker/helpers.go:120]()`).
- **Unit Conversions**: `github.com/docker/go-units` (`[backend/go.mod:24]`) handles memory and disk size parsing.

Sources: `[backend/go.mod:24]`, `[backend/go.mod:44-45]`, `[backend/cmd/installer/checker/helpers.go:120-239]`

#### Observability, Tracing, and Telemetry

System and LLM monitoring rely on OpenTelemetry collectors and gRPC exporters:
- **OpenTelemetry Core**: `go.opentelemetry.io/otel` (`[backend/go.mod:63]`) along with metric (`[backend/go.mod:68]`), trace (`[backend/go.mod:72]`), and log (`[backend/go.mod:67]`) packages.
- **OTLP Exporters**: `go.opentelemetry.io/otel/exporters/otlp/...` (`[backend/go.mod:64-66]`) stream telemetry data over gRPC connections initialized in `[backend/pkg/observability/otelclient.go:98-168]()`.

The data flow for telemetry initialization and exporter binding is illustrated below:

Title: "Telemetry Client Initialization Flow"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ConfigCheck["Check Telemetry Endpoint"]
        ClientCreation["Create Non-Blocking gRPC Connection"]
        ExporterSetup["Initialize OTLP Log, Metric & Span Exporters"]
        ProviderBinding["Bind to OpenTelemetry SDK Providers"]
    end

    subgraph "CodeEntitySpace"
        CfgCheck["config.Config.TelemetryEndpoint [backend/pkg/observability/otelclient.go:99]"]
        GrpcClient["grpc.NewClient [backend/pkg/observability/otelclient.go:107]"]
        LogExp["otlploggrpc.New [backend/pkg/observability/otelclient.go:119]"]
        MetricExp["otlpmetricgrpc.New [backend/pkg/observability/otelclient.go:124]"]
        TraceExp["otlptracegrpc.New [backend/pkg/observability/otelclient.go:129]"]
        SdkProv["sdktrace.NewTracerProvider [backend/pkg/observability/otelclient.go:153]"]
    end

    ConfigCheck --> CfgCheck
    ClientCreation --> GrpcClient
    ExporterSetup --> LogExp
    ExporterSetup --> MetricExp
    ExporterSetup --> TraceExp
    ProviderBinding --> SdkProv
```

Sources: `[backend/go.mod:63-72]`, `[backend/pkg/observability/otelclient.go:98-168]`

#### Security, Authentication, and Configuration

Security primitives and configuration loading utilities:
- **Authentication**: `github.com/golang-jwt/jwt/v5` (`[backend/go.mod:33]`), `golang.org/x/oauth2` (`[backend/go.mod:76]`), and `github.com/coreos/go-oidc/v3` (`[backend/go.mod:20]`) handle JWT validation and OIDC flows.
- **Environment & Configuration**: `github.com/caarlos0/env/v10` (`[backend/go.mod:12]`) and `github.com/joho/godotenv` (`[backend/go.mod:40]`) load environment variables and `.env` files.
- **Serialization**: `gopkg.in/yaml.v3` (`[backend/go.mod:82]`) parses YAML configuration files and provider templates.

Sources: `[backend/go.mod:12]`, `[backend/go.mod:20]`, `[backend/go.mod:33]`, `[backend/go.mod:40]`, `[backend/go.mod:76]`, `[backend/go.mod:82]`

## Build Configuration & Artifacts

### Multi-Stage Docker Build (`Dockerfile`)

The container image is built using a multi-stage `Dockerfile` (`[Dockerfile:1-187]`) separating frontend compilation, backend binary compilation, and the final production runtime environment:

1. **Frontend Compiler (`frontend-compiler`)**: Uses `node:24.17.0-slim` (`[Dockerfile:6]`) with `pnpm` (`[Dockerfile:13]`) to build the static React bundle (`[Dockerfile:44-50]`) and generate dependency license reports (`[Dockerfile:38-41]`).
2. **API Builder (`api-builder`)**: Uses `golang:1.26-bookworm` (`[Dockerfile:55]`) with CGO disabled (`[Dockerfile:67]`) to fetch dependencies (`[Dockerfile:85-86]`) and compile binaries with injected version flags (`[Dockerfile:98-132]`).
3. **Production Runtime**: Uses `alpine:3.23.5` (`[Dockerfile:136]`), configuring a non-privileged user `pentagi` with docker socket access (`[Dockerfile:139-142]`), bundling compiled binaries, frontend assets, and default provider configuration files (`[Dockerfile:162-187]`).

Sources: `[Dockerfile:1-187]`

### Compiled Binaries and CLI Tools

The backend build stage compiles four distinct Go binaries into `/opt/pentagi/bin/` (`[Dockerfile:162-165]`):
- `pentagi`: The main HTTP/GraphQL server executable (`[Dockerfile:162]`).
- `ctester`: LLM provider testing and benchmarking tool (`[Dockerfile:163]`).
- `ftester`: Function and tool execution testing utility (`[Dockerfile:164]`).
- `etester`: Embedding and vector database management utility (`[Dockerfile:165]`, `[backend/cmd/etester/main.go:37]`).

Sources: `[Dockerfile:98-132]`, `[Dockerfile:162-165]`, `[backend/cmd/etester/main.go:37]`

## Version Management & Compliance

### Checksum Verification

Dependency cryptographic hashes are tracked in `[backend/go.sum:1-884]` to ensure deterministic builds and protect against supply chain tampering during `go mod download` (`[Dockerfile:85-86]`).

Sources: `[backend/go.sum:1-884]`, `[Dockerfile:85-86]`

### License Compliance Reporting

Automated build steps extract open-source license information for auditing:
- Frontend dependencies are scanned using `license-checker` to produce JSON and CSV reports in `/licenses/frontend/` (`[Dockerfile:38-41]`).
- Backend dependencies are cataloged using `go-licenses` to output dependency lists and CSV license reports in `/licenses/backend/` (`[Dockerfile:93-95]`).

Sources: `[Dockerfile:38-41]`, `[Dockerfile:93-95]`

---

# Page: API Layer & Routing

# API Layer & Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/pkg/database/converter/converter.go](backend/pkg/database/converter/converter.go)
- [backend/pkg/database/querier.go](backend/pkg/database/querier.go)
- [backend/pkg/graph/generated.go](backend/pkg/graph/generated.go)
- [backend/pkg/graph/model/models_gen.go](backend/pkg/graph/model/models_gen.go)
- [backend/pkg/graph/resolver.go](backend/pkg/graph/resolver.go)
- [backend/pkg/graph/schema.graphqls](backend/pkg/graph/schema.graphqls)
- [backend/pkg/graph/schema.resolvers.go](backend/pkg/graph/schema.resolvers.go)
- [backend/pkg/server/docs/docs.go](backend/pkg/server/docs/docs.go)
- [backend/pkg/server/docs/swagger.json](backend/pkg/server/docs/swagger.json)
- [backend/pkg/server/docs/swagger.yaml](backend/pkg/server/docs/swagger.yaml)
- [backend/pkg/server/models/api_tokens_test.go](backend/pkg/server/models/api_tokens_test.go)
- [backend/pkg/server/models/assistants_test.go](backend/pkg/server/models/assistants_test.go)
- [backend/pkg/server/models/flow_files.go](backend/pkg/server/models/flow_files.go)
- [backend/pkg/server/models/flows.go](backend/pkg/server/models/flows.go)
- [backend/pkg/server/models/flows_test.go](backend/pkg/server/models/flows_test.go)
- [backend/pkg/server/models/init.go](backend/pkg/server/models/init.go)
- [backend/pkg/server/models/init_test.go](backend/pkg/server/models/init_test.go)
- [backend/pkg/server/models/prompts_test.go](backend/pkg/server/models/prompts_test.go)
- [backend/pkg/server/models/providers_test.go](backend/pkg/server/models/providers_test.go)
- [backend/pkg/server/models/resources.go](backend/pkg/server/models/resources.go)
- [backend/pkg/server/models/users.go](backend/pkg/server/models/users.go)
- [backend/pkg/server/models/users_test.go](backend/pkg/server/models/users_test.go)
- [backend/pkg/server/response/errors.go](backend/pkg/server/response/errors.go)
- [backend/pkg/server/router.go](backend/pkg/server/router.go)
- [backend/pkg/server/services/flow_files.go](backend/pkg/server/services/flow_files.go)
- [backend/pkg/server/services/flow_files_test.go](backend/pkg/server/services/flow_files_test.go)
- [backend/pkg/server/services/flows_test.go](backend/pkg/server/services/flows_test.go)
- [backend/pkg/server/services/graphql.go](backend/pkg/server/services/graphql.go)
- [backend/pkg/server/services/resources.go](backend/pkg/server/services/resources.go)
- [backend/pkg/server/services/resources_test.go](backend/pkg/server/services/resources_test.go)
- [frontend/graphql-schema.graphql](frontend/graphql-schema.graphql)
- [frontend/src/graphql/types.ts](frontend/src/graphql/types.ts)

</details>



## Purpose and Scope

This document details the HTTP API layer architecture of PentAGI, covering both REST and GraphQL endpoints, router configuration (`router.go`), the middleware execution chain, Swagger documentation generation, and request/response handling. The API layer acts as the primary conduit between the React frontend client and the core Go backend services, coordinating executions across flow controllers, LLM providers, and storage engines.

For authentication mechanisms and JWT validation, refer to [Authentication & Authorization (4.3)](). For the database schema underpinning resource and flow operations, refer to [Data Model & Database Schema (2.2)]().

Sources: [backend/pkg/server/router.go:45-124]()

---

## High-Level Architecture & Request Flow

PentAGI uses a dual-protocol API gateway pattern built on top of the Gin web framework (`github.com/gin-gonic/gin`). It handles REST endpoints for resource and file management, alongside GraphQL endpoints for complex graph queries and real-time subscriptions.

### Diagram: API Gateway to Code Entity Mapping

The following diagram bridges natural language functional concepts to exact Go code entities and package paths across the request lifecycle:

```mermaid
graph TB
    Client[""Client Request (Browser / API)""]
    
    subgraph "Router Configuration [router.go]"
        NewEngine[""newEngine() [router.go:101]""]
        NewRouter[""NewRouter() [router.go:115]""]
        AuthMiddleware[""auth.NewAuthMiddleware() [router.go:134]""]
    end
    
    subgraph "Service Layer [services/]"
        FlowFileSvc[""FlowFileService [flow_files.go:57]""]
        ResourceSvc[""ResourceService [resources.go:46]""]
        GraphqlSvc[""GraphqlService [graphql.go]""]
    end
    
    subgraph "Controller & Core Space"
        FlowController[""FlowController [controller.go]""]
        ProvidersCtrl[""ProviderController [providers.go]""]
        KnowledgeStore[""KnowledgeStore [knowledge.go:175]""]
        Database[""database.Queries [database.go]""]
    end
    
    Client --> NewEngine
    NewEngine --> NewRouter
    NewRouter --> AuthMiddleware
    
    AuthMiddleware --> FlowFileSvc
    AuthMiddleware --> ResourceSvc
    AuthMiddleware --> GraphqlSvc
    
    FlowFileSvc --> FlowController
    ResourceSvc --> Database
    GraphqlSvc --> FlowController
    GraphqlSvc --> KnowledgeStore
    
    FlowController --> ProvidersCtrl
    FlowController --> Database
```

Sources: [backend/pkg/server/router.go:101-134](), [backend/pkg/server/services/flow_files.go:57-79](), [backend/pkg/server/services/resources.go:46-62]()

---

## Router Initialization & Middleware Chain

The HTTP engine configuration is established inside `NewRouter` (`backend/pkg/server/router.go`), which wires up dependency-injected services, security handlers, caching mechanisms, and endpoint routes.

### Initialization Steps

1. **Engine Setup**: `newEngine` configures Gin's recovery middleware, logger wrappers, and sets trusted proxy ranges [backend/pkg/server/router.go:101-113]().
2. **Global Caching**: Instantiates thread-safe token and user caches (`auth.NewTokenCache`, `auth.NewUserCache`) to reduce database load during authorization lookups [backend/pkg/server/router.go:132-133]().
3. **OAuth Integration**: Configures Google and GitHub OAuth clients when client credentials are provided in environment settings [backend/pkg/server/router.go:143-159]().
4. **Knowledge Store**: Initializes `pgvector` storage via LangChain integrations when an embedding provider is active [backend/pkg/server/router.go:165-175]().
5. **Anonymizer**: Loads regex patterns and sets up a global PII/credential replacer for the text anonymization subsystem [backend/pkg/server/router.go:177-191]().

Sources: [backend/pkg/server/router.go:101-191]()

---

## GraphQL API Integration

PentAGI leverages GraphQL via `gqlgen` for flexible data fetching, hierarchical mutations, and live WebSocket subscriptions.

### GraphQL Architecture Components

| Component | Code Entity | Role |
|-----------|-------------|------|
| Executable Schema | `graph.NewExecutableSchema` | Compiles GraphQL operations against schema definitions [backend/pkg/graph/generated.go:27-34]() |
| Resolvers | `graph.Resolver` | Core dependency container implementing query and mutation logic [backend/pkg/graph/schema.resolvers.go:35-145]() |
| Subscriptions | `subscriptions.SubscriptionsController` | Manages real-time event distribution over WebSockets [backend/pkg/server/services/flow_files.go:62]() |
| Anonymization | `anonymizer.Replacer` | Sanitizes sensitive outputs within resolver pipelines [backend/pkg/server/router.go:186-190]() |

Sources: [backend/pkg/graph/generated.go:27-34](), [backend/pkg/graph/schema.resolvers.go:35-145](), [backend/pkg/server/router.go:186-190]()

---

## REST API & Service Layer

REST endpoints complement GraphQL by providing streaming, file uploads, and binary resource manipulation.

### Core REST Services

- **`FlowFileService`**: Manages flow-specific workspace files across three paths: user uploads (`uploads/`), copied user resources (`resources/`), and container sync outputs (`container/`) [backend/pkg/server/services/flow_files.go:36-56](). It applies stringent file size checks (`flowfiles.MaxUploadRequestSize`) and basename sanitization (`flowfiles.SanitizeFileName`) to prevent directory traversal [backend/pkg/server/services/flow_files.go:148-191]().
- **`ResourceService`**: Manages global user resources. Binary data is stored as MD5-hashed blob files (`.blob`) under `{DATA_DIR}/resources/`, while relational metadata is maintained in PostgreSQL (`user_resources`) [backend/pkg/server/services/resources.go:43-49]().

### Diagram: Data Flow for File & Resource Management

```mermaid
graph LR
    subgraph "HTTP Request"
        APIReq[""REST Endpoint [flow_files.go]""]
    end

    subgraph "Service Layer"
        FFS[""FlowFileService [flow_files.go:57]""]
        RS[""ResourceService [resources.go:46]""]
    end

    subgraph "Local Storage & DB"
        UploadsDir[""uploads/ & resources/ directory""]
        BlobStore[""MD5 Blob Store [.blob]""]
        PostgresDB[("database.UserResource")]
    end

    APIReq --> FFS
    APIReq --> RS
    
    FFS -- "Sanitize & Store" --> UploadsDir
    RS -- "Hash Content" --> BlobStore
    RS -- "Insert Metadata" --> PostgresDB
```

Sources: [backend/pkg/server/services/flow_files.go:36-191](), [backend/pkg/server/services/resources.go:43-62]()

---

## Swagger Documentation

API documentation is maintained via `swaggo/swag` annotations embedded directly within service handlers (e.g., summary, tags, security definitions, and response codes) [backend/pkg/server/services/flow_files.go:81-92](). Generated artifacts reside in `backend/pkg/server/docs/` (`swagger.json`, `swagger.yaml`, and `docs.go`), enabling interactive API testing via Gin's swagger UI middleware (`github.com/swaggo/gin-swagger`) [backend/pkg/server/router.go:41-42]().

Sources: [backend/pkg/server/services/flow_files.go:81-92](), [backend/pkg/server/docs/docs.go:1-25]()

---

## Error Handling & Response Formatting

PentAGI standardizes HTTP responses through structured wrappers (`response.successResp` and `response.errorResp`) defined in the server response package [backend/pkg/server/docs/swagger.yaml:3-25](). 

Common error codes include:
- `ErrFlowFilesInvalidRequest` (400): Malformed flow file parameters or validation failure [backend/pkg/server/services/flow_files.go:97]()
- `ErrNotPermitted` (403): Insufficient role privileges or missing authorization scopes [backend/pkg/server/services/resources.go:84-87]()
- `ErrInternal` (500): Unhandled server or database exceptions [backend/pkg/server/services/flow_files.go:109]()

Sources: [backend/pkg/server/docs/swagger.yaml:3-25](), [backend/pkg/server/services/flow_files.go:97-110]()

---

## SPA Routing & Static File Fallback

The backend doubles as a static asset server for the React Single Page Application (SPA). 
- Frontend path prefixes such as `/chat`, `/flows`, `/resources`, and `/settings` are explicitly tracked [backend/pkg/server/router.go:60-70]().
- Static file middleware serves built assets from the frontend distribution bundle. Unmatched non-API paths fall back to `index.html` to support client-side routing, while `/api/v1` and `/graphql` routes take operational precedence.

Sources: [backend/pkg/server/router.go:60-70]()

---

# Page: Authentication & Authorization

# Authentication & Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/cmd/ftester/worker/args_test.go](backend/cmd/ftester/worker/args_test.go)
- [backend/cmd/ftester/worker/interactive.go](backend/cmd/ftester/worker/interactive.go)
- [backend/cmd/ftester/worker/interactive_test.go](backend/cmd/ftester/worker/interactive_test.go)
- [backend/pkg/providers/minimax/config.yml](backend/pkg/providers/minimax/config.yml)
- [backend/pkg/server/auth/auth_middleware.go](backend/pkg/server/auth/auth_middleware.go)
- [backend/pkg/server/oauth/client.go](backend/pkg/server/oauth/client.go)
- [backend/pkg/server/oauth/github.go](backend/pkg/server/oauth/github.go)
- [backend/pkg/server/oauth/google.go](backend/pkg/server/oauth/google.go)
- [backend/pkg/server/response/http.go](backend/pkg/server/response/http.go)
- [backend/pkg/server/response/http_test.go](backend/pkg/server/response/http_test.go)
- [backend/pkg/server/services/auth.go](backend/pkg/server/services/auth.go)
- [backend/pkg/server/services/auth_test.go](backend/pkg/server/services/auth_test.go)

</details>



## Purpose and Scope

This document describes PentAGI's authentication and authorization system, covering session-based authentication for web UI users, OAuth2 providers, and API token authentication for automation and CLI clients. It details the dual authentication model, JWT and session validation, Role-Based Access Control (RBAC), permission checking, rate-limiting guards, and caching strategies.

For user management operations such as role assignments and user CRUD, see [User & Role Management](4.4). For API layer routing and endpoint configurations, see [API Layer & Routing](4.2).

---

## System Overview

PentAGI implements a dual authentication system supporting two distinct entry mechanisms:
1. **Session-based authentication**: Cookie-based sessions for web UI users supporting local credentials (email/password) and OAuth2 providers (Google, GitHub).
2. **API token authentication**: JWT-based Bearer tokens for automation scripts, CLI tools, and programmatic API access.

Both authentication routes converge into a unified request context managed by `AuthMiddleware`, which propagates user identity, role IDs, and privilege slugs throughout the backend request lifecycle [backend/pkg/server/auth/auth_middleware.go:29-88]().

### Architecture & Code Entity Flow

```mermaid
graph TB
    subgraph "Entrypoints"
        SubAuthLogin["AuthService.AuthLogin<br/>backend/pkg/server/services/auth.go:160"]
        SubOAuthCallback["AuthService.AuthLoginCallback<br/>backend/pkg/server/services/auth.go"]
        SubAuthMiddleware["AuthMiddleware.TryAuth<br/>backend/pkg/server/auth/auth_middleware.go:51"]
    end

    subgraph "Validation & Guards"
        PairGuard["AuthService.pairGuard<br/>backend/pkg/server/services/auth.go:116"]
        AddrGuard["AuthService.addrGuard<br/>backend/pkg/server/services/auth.go:117"]
        BcryptVerify["bcrypt.CompareHashAndPassword<br/>backend/pkg/server/services/auth.go:203"]
        ValidateToken["auth.ValidateAPIToken<br/>backend/pkg/server/auth/auth_middleware.go:234"]
    end

    subgraph "Caching Layer"
        UserCache["auth.UserCache<br/>backend/pkg/server/auth/user_cache.go"]
        TokenCache["auth.TokenCache<br/>backend/pkg/server/auth/token_cache.go"]
    end

    subgraph "Session & Context"
        GinSession["gin-contrib/sessions<br/>backend/pkg/server/auth/auth_middleware.go:118"]
        GinContext["gin.Context<br/>backend/pkg/server/auth/auth_middleware.go:195"]
    end

    SubAuthLogin --> PairGuard
    SubAuthLogin --> AddrGuard
    SubAuthLogin --> BcryptVerify
    SubAuthLogin --> GinSession
    
    SubOAuthCallback --> GinSession

    SubAuthMiddleware --> ValidateToken
    SubAuthMiddleware --> UserCache
    SubAuthMiddleware --> TokenCache
    
    UserCache --> GinContext
    TokenCache --> GinContext
    GinSession --> GinContext
```

Sources:
- [backend/pkg/server/services/auth.go:79-120]()
- [backend/pkg/server/auth/auth_middleware.go:29-88]()

---

## Session-Based Authentication

### Local Password Authentication

Local authentication is executed via `AuthService.AuthLogin` [backend/pkg/server/services/auth.go:160](). It validates incoming JSON payloads against `models.Login`, applies rate limiting, verifies password hashes using `bcrypt`, and establishes a session.

**Login Endpoint:** `POST /api/v1/auth/login`

#### Authentication Sequence

```mermaid
sequenceDiagram
    participant Client
    participant AuthService["AuthService.AuthLogin<br/>backend/pkg/server/services/auth.go:160"]
    participant Guards["LoginGuard<br/>backend/pkg/server/services/auth.go:174"]
    participant DB["PostgreSQL Database"]
    participant Session["gin-contrib/sessions"]

    Client->>AuthService: POST /auth/login {mail, password}
    AuthService->>Guards: pairGuard.Take() & addrGuard.Take()
    alt Rate Limit Exceeded
        Guards-->>Client: 429 Too Many Requests (Retry-After header)
    end
    
    AuthService->>DB: Take(&user, "mail = ? AND password IS NOT NULL", data.Mail)
    DB-->>AuthService: models.UserPassword record
    
    AuthService->>AuthService: bcrypt.CompareHashAndPassword() [Line 203]
    alt Hash Mismatch
        AuthService-->>Client: 401 Unauthorized (ErrAuthInvalidCredentials)
    end
    
    AuthService->>Session: session.Set("uid", user.ID), session.Set("prm", privs), ...
    Session-->>Client: Set-Cookie (HttpOnly, SameSiteLax)
    AuthService-->>Client: 200 OK (Success Response)
```

**Key Validation Rules:**
- **Rate Limiting:** Protects against brute-force attacks via `pairGuard` (email + IP address combination) and `addrGuard` (client IP address) [backend/pkg/server/services/auth.go:171-185]().
- **External User Restriction:** Users with `RoleID == 100` (external users) are prohibited from using local login [backend/pkg/server/services/auth.go:197-201]().
- **Active Status Check:** The user record must have `status == "active"` [backend/pkg/server/services/auth.go:209-213]().

Sources:
- [backend/pkg/server/services/auth.go:160-217]()

### OAuth2 Providers & OpenID Connect

PentAGI supports third-party authentication through Google and GitHub OAuth2 clients [backend/pkg/server/oauth/google.go:61](), [backend/pkg/server/oauth/github.go:59]().
- **Google OIDC:** Leverages `github.com/coreos/go-oidc/v3/oidc` to verify Google-issued `id_token` entries, enforce `nonce` integrity, and confirm `email_verified` claims [backend/pkg/server/oauth/google.go:18-59]().
- **GitHub API:** Queries `https://api.github.com/user/emails` using `githubEmailResolver` to isolate primary and verified email addresses [backend/pkg/server/oauth/github.go:21-57]().
- **Account Linking:** If an incoming verified OAuth email matches an existing local or OAuth user record in PostgreSQL, PentAGI links the provider back to the existing user ID rather than provisioning a duplicate account [backend/pkg/server/services/auth_test.go:47-64]().

Sources:
- [backend/pkg/server/oauth/google.go:18-72]()
- [backend/pkg/server/oauth/github.go:21-70]()
- [backend/pkg/server/services/auth_test.go:33-145]()

---

## API Token Authentication

API tokens offer stateless authentication for automated agents, workflows, and CLI integration.

### Token Validation Workflow

Handled primarily by `AuthMiddleware.tryProtoTokenAuthentication` [backend/pkg/server/auth/auth_middleware.go:214]() and `ValidateAPIToken`:
1. **Header Extraction:** Extracts the token string from the `Authorization: Bearer <token>` HTTP header [backend/pkg/server/auth/auth_middleware.go:215-226]().
2. **JWT & Salt Check:** Verifies that the global signing salt is configured and validates the token signature [backend/pkg/server/auth/auth_middleware.go:229-237]().
3. **Token Cache Lookup:** Queries `TokenCache.GetStatus(apiClaims.TokenID)` to retrieve token active status and associated permissions without hitting the database on every request [backend/pkg/server/auth/auth_middleware.go:240]().

Sources:
- [backend/pkg/server/auth/auth_middleware.go:214-245]()

---

## Authorization Model & RBAC

PentAGI implements Role-Based Access Control (RBAC) where capabilities are represented as string privilege slugs (e.g., `pentagi.automation`).

### Permission Resolution & Context Injection

During session authentication (`tryUserCookieAuthentication`), permission slices (`prms`), user ID (`uid`), role ID (`rid`), session generation (`sgn`), and expiration timestamps (`exp`) are extracted from session cookies and verified against the user cache [backend/pkg/server/auth/auth_middleware.go:117-204](). Validated claims are injected into the Gin context (`c.Set(...)`) [backend/pkg/server/auth/auth_middleware.go:195-203]().

### Automation Privilege Slug

If the authenticated entity holds the `pentagi.automation` privilege (`PrivilegeAutomation`), the middleware flags the request context with `cpt = "automation"` [backend/pkg/server/auth/auth_middleware.go:205-207]().

Sources:
- [backend/pkg/server/auth/auth_middleware.go:117-213]()

---

## Caching Strategies & Session Invalidation

To maintain low latency under high load, the backend uses in-memory caching layers:

| Component | Class / Struct | Role & Behavior |
| :--- | :--- | :--- |
| **Token Cache** | `auth.TokenCache` | Caches API token status, validity, and privilege mappings [backend/pkg/server/auth/auth_middleware.go:31]() |
| **User Cache** | `auth.UserCache` | Caches user metadata, status, and generation numbers to avoid frequent PostgreSQL lookups [backend/pkg/server/auth/auth_middleware.go:32]() |

### Hash Mismatch & Session Revocation

To ensure immediate revocation of sessions upon password updates or security re-seeding, `tryUserCookieAuthentication` compares the session's stored user hash (`uhash`) and generation counter (`sgn`) against the current database record [backend/pkg/server/auth/auth_middleware.go:157-193](). If `sessionGeneration > user.Generation`, the cache entry is invalidated and re-fetched [backend/pkg/server/auth/auth_middleware.go:167-170](). Any mismatch results in an `errUserHashMismatch` or `errSessionRevoked` abort [backend/pkg/server/auth/auth_middleware.go:180,191]().

Sources:
- [backend/pkg/server/auth/auth_middleware.go:29-41]()
- [backend/pkg/server/auth/auth_middleware.go:157-204]()

---

## Error Handling & Response Logging

Authentication failures are handled through centralized HTTP error wrappers in `response` package [backend/pkg/server/response/http.go:42-90]().

- **Routine Failures:** Expired sessions, missing claims, or incorrect passwords are logged at `WarnLevel` using `ErrorWithLevel` to prevent cluttering application logs [backend/pkg/server/auth/auth_middleware.go:76-83](), [backend/pkg/server/response/http.go:67-90]().
- **Standardized Error Codes:** Includes predefined error entities such as `ErrAuthRequired`, `ErrAuthInvalidCredentials`, `ErrAuthInactiveUser`, and `ErrAuthTooManyAttempts` [backend/pkg/server/response/http_test.go:102-162]().

Sources:
- [backend/pkg/server/response/http.go:16-90]()
- [backend/pkg/server/response/http_test.go:102-175]()

---

# Page: User & Role Management

# User & Role Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/cmd/installer/wizard/models/main_menu.go](backend/cmd/installer/wizard/models/main_menu.go)
- [backend/cmd/installer/wizard/models/main_menu_test.go](backend/cmd/installer/wizard/models/main_menu_test.go)
- [backend/pkg/controller/prompter.go](backend/pkg/controller/prompter.go)
- [backend/pkg/controller/prompter_test.go](backend/pkg/controller/prompter_test.go)
- [backend/pkg/docker/fixtures_test.go](backend/pkg/docker/fixtures_test.go)
- [backend/pkg/docker/flow_commands_test.go](backend/pkg/docker/flow_commands_test.go)
- [backend/pkg/providers/provider/failover.go](backend/pkg/providers/provider/failover.go)
- [backend/pkg/providers/provider/failover_test.go](backend/pkg/providers/provider/failover_test.go)
- [backend/pkg/server/models/api_tokens_test.go](backend/pkg/server/models/api_tokens_test.go)
- [backend/pkg/server/models/assistants_test.go](backend/pkg/server/models/assistants_test.go)
- [backend/pkg/server/models/flows.go](backend/pkg/server/models/flows.go)
- [backend/pkg/server/models/flows_test.go](backend/pkg/server/models/flows_test.go)
- [backend/pkg/server/models/init.go](backend/pkg/server/models/init.go)
- [backend/pkg/server/models/init_test.go](backend/pkg/server/models/init_test.go)
- [backend/pkg/server/models/prompts_test.go](backend/pkg/server/models/prompts_test.go)
- [backend/pkg/server/models/providers_test.go](backend/pkg/server/models/providers_test.go)
- [backend/pkg/server/models/users.go](backend/pkg/server/models/users.go)
- [backend/pkg/server/models/users_test.go](backend/pkg/server/models/users_test.go)
- [backend/pkg/server/services/flows_test.go](backend/pkg/server/services/flows_test.go)
- [backend/pkg/server/services/users.go](backend/pkg/server/services/users.go)
- [backend/pkg/server/services/users_test.go](backend/pkg/server/services/users_test.go)

</details>



## Purpose & Scope
This document details the user and role management subsystem in PentAGI (`backend/pkg/server/services/users.go` and `backend/pkg/server/models/users.go`), covering user lifecycle operations, role-based access control (RBAC), privilege validation, user preferences, prompt overlay handling, and in-memory caching strategies.

For authentication flows, sessions, and API tokens, see [Authentication & Authorization](#4.3).

---

## User Data Model & Schema

PentAGI manages accounts through several database models defined in the `models` package. Users are categorized by type and transition through lifecycle statuses.

### User Types and Statuses
The `UserType` enum specifies how a user authenticates, while `UserStatus` controls account accessibility:

| Enum Type | Constants | Description |
|-----------|-----------|-------------|
| `UserType` | `UserTypeLocal` (`"local"`), `UserTypeOAuth` (`"oauth"`), `UserTypeAPI` (`"api"`)| Authentication channel |
| `UserStatus` | `UserStatusCreated` (`"created"`), `UserStatusActive` (`"active"`), `UserStatusBlocked` (`"blocked"`)| Account lifecycle status |

**Sources:** [backend/pkg/server/models/users.go:14-70]()

### Database Schema Diagram
The following diagram bridges the conceptual database relations to their Go GORM struct models and table definitions.

```mermaid
erDiagram
    "users" ||--o| "roles" : "has_role_id"
    "users" ||--|| "user_preferences" : "has_preferences"
    
    "users" {
        BIGINT id PK
        TEXT hash UK "models.User.Hash"
        USER_TYPE type "models.User.Type"
        TEXT mail UK "models.User.Mail"
        TEXT name "models.User.Name"
        USER_STATUS status "models.User.Status"
        BIGINT role_id FK "models.User.RoleID"
        BOOL password_change_required "models.User.PasswordChangeRequired"
        TEXT password "models.UserPassword.Password"
        TEXT provider "models.User.Provider"
        TIMESTAMPTZ created_at "models.User.CreatedAt"
    }
    
    "user_preferences" {
        BIGINT id PK
        BIGINT user_id UK
        JSONB preferences "models.UserPreferences"
        TIMESTAMPTZ created_at
        TIMESTAMPTZ updated_at
    }
    
    "roles" {
        BIGINT id PK
        TEXT name UK "models.Role.Name"
    }
```

**Diagram: User Database Schema and Model Mapping**  
Sources: [backend/pkg/server/models/users.go:74-86](), [backend/pkg/server/models/users.go:194-197]()

---

## UserService Implementation & CRUD Operations

The `UserService` struct encapsulates business logic for user management, routing handlers, and database operations.

```mermaid
graph TB
    subgraph "Code Entity Space"
        US["services.UserService"]
        DB["*gorm.DB"]
        UC["auth.UserCache"]
        GC["GetCurrentUser(c *gin.Context)"]
        CP["ChangePasswordCurrentUser(c *gin.Context)"]
        CU["CreateUser(c *gin.Context)"]
    end
    
    subgraph "Natural Language Operations"
        ReqCurrent["Retrieve Current User Profile"]
        ReqPass["Change Account Password"]
        ReqCreate["Create New Account & Preferences"]
    end
    
    ReqCurrent --> GC
    ReqPass --> CP
    ReqCreate --> CU
    
    GC --> US
    CP --> US
    CU --> US
    
    US --> DB
    US --> UC
```

**Diagram: UserService Action Routing to Code Entities**  
Sources: [backend/pkg/server/services/users.go:42-56](), [backend/pkg/server/services/users.go:67-112](), [backend/pkg/server/services/users.go:126-187]()

### Key Functions
- `NewUserService`: Instantiates `UserService` with a GORM database connection, user cache, base URL, and session timeout [backend/pkg/server/services/users.go:49-56]().
- `GetCurrentUser`: Fetches the user record associated with the request context `uid`, verifies their role and privileges via `models.UserRolePrivileges`, and returns the profile [backend/pkg/server/services/users.go:67-112]().
- `ChangePasswordCurrentUser`: Validates current password, encrypts the new password using `rdb.EncryptPassword`, updates the user record, revokes existing sessions, and sets `password_change_required` to `false` [backend/pkg/server/services/users.go:126-187]().

Sources: [backend/pkg/server/services/users.go:41-187]()

---

## Privilege Management & Role-Based Access Control

Privileges follow a resource-action naming pattern (`resource.action`). When administrative operations create or modify users, the system checks whether the actor possesses sufficient privileges.

### Privilege Verification during User Creation
When executing `CreateUser`, the system checks that:
1. The caller has the `users.create` privilege [backend/pkg/server/services/users_test.go:44-59]().
2. The created user's preferences record (`user_preferences`) is initialized atomically in a database transaction along with the user [backend/pkg/server/services/users_test.go:132-137]().

Sources: [backend/pkg/server/services/users.go:326-412](), [backend/pkg/server/services/users_test.go:41-139]()

---

## User Preferences & Custom Prompts Integration

User-specific configurations extend beyond basic attributes. The prompter subsystem integrates user prompt overrides stored in the database.

```mermaid
graph TD
    subgraph "Code Entity Space"
        NP["controller.newUserPrompter()"]
        BP["controller.buildUserPrompter()"]
        DBQ["database.Querier.GetUserPrompts()"]
        Def["templates.LoadDefaultPromptsMap()"]
        Val["validator.ValidatePrompt()"]
        FP["templates.NewFlowPrompter()"]
    end
    
    NP --> DBQ
    NP --> Def
    DBQ --> BP
    Def --> BP
    BP --> Val
    Val -->|Valid| FP
```

**Diagram: User Prompt Customization Flow**  
Sources: [backend/pkg/controller/prompter.go:19-62]()

- `newUserPrompter`: Loads custom user prompts from the database via `database.Querier` and loads default compiled templates [backend/pkg/controller/prompter.go:19-31]().
- `buildUserPrompter`: Validates each prompt override against current variable schemas using `validator.ValidatePrompt` before overlaying it onto the default map [backend/pkg/controller/prompter.go:37-62]().

Sources: [backend/pkg/controller/prompter.go:14-62](), [backend/pkg/controller/prompter_test.go:26-103]()

---

## In-Memory Caching System

The `auth.UserCache` component maintains a thread-safe in-memory cache using `sync.Map` to store user session hashes and validity states, avoiding redundant database lookups during high-frequency API requests.

Sources: [backend/pkg/server/services/users.go:42-56]()

---

## Frontend Integration & State Management

The frontend user state is managed by the `UserProvider` component, which synchronizes session state with the backend REST endpoints (`/api/v1/user`) and persists authentication state in `localStorage`. Account settings pages restrict operations based on account type (local accounts support password and email changes; OAuth accounts are restricted).

Sources: [frontend/src/providers/user-provider.tsx:40-199](), [frontend/src/pages/settings/settings-account.tsx:22-158]()

---

# Page: File Storage: Flow Files & User Resources

# File Storage: Flow Files & User Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/pkg/flowfiles/files.go](backend/pkg/flowfiles/files.go)
- [backend/pkg/flowfiles/files_test.go](backend/pkg/flowfiles/files_test.go)
- [backend/pkg/resources/resources.go](backend/pkg/resources/resources.go)
- [backend/pkg/resources/resources_test.go](backend/pkg/resources/resources_test.go)
- [backend/pkg/server/docs/docs.go](backend/pkg/server/docs/docs.go)
- [backend/pkg/server/docs/swagger.json](backend/pkg/server/docs/swagger.json)
- [backend/pkg/server/docs/swagger.yaml](backend/pkg/server/docs/swagger.yaml)
- [backend/pkg/server/models/flow_files.go](backend/pkg/server/models/flow_files.go)
- [backend/pkg/server/models/resources.go](backend/pkg/server/models/resources.go)
- [backend/pkg/server/response/errors.go](backend/pkg/server/response/errors.go)
- [backend/pkg/server/router.go](backend/pkg/server/router.go)
- [backend/pkg/server/services/flow_files.go](backend/pkg/server/services/flow_files.go)
- [backend/pkg/server/services/flow_files_test.go](backend/pkg/server/services/flow_files_test.go)
- [backend/pkg/server/services/resources.go](backend/pkg/server/services/resources.go)
- [backend/pkg/server/services/resources_test.go](backend/pkg/server/services/resources_test.go)

</details>



## Purpose and Scope

This document details the file storage architecture within PentAGI, focusing on flow-scoped file workspaces (`flowfiles` package) and user-owned global resources (`resources` package). It covers directory layouts, blob-based storage deduplication, rigorous path sanitization against traversal attacks, container synchronization/pull mechanisms, and the backend service layers (`FlowFileService` and `ResourceService`) that expose these capabilities through REST and internal APIs.

Sources: [backend/pkg/server/services/flow_files.go:1-79](), [backend/pkg/server/services/resources.go:1-62](), [backend/pkg/flowfiles/files.go:1-48]()

---

## 1. Flow Workspace Directory Layout

Every penetration testing flow in PentAGI maintains an isolated local workspace directory on the host server. The base path for a flow workspace is computed dynamically from the configured data directory and the flow ID.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Flow Data Root"] --> B["User Uploads Directory"]
        A --> C["User Resources Directory"]
        A --> D["Container Sync Directory"]
    end
    subgraph "Code Entity Space"
        E["flowfiles.FlowDataDir()"] --> F["flowfiles.FlowUploadsDir()"]
        E --> G["flowfiles.FlowResourcesDir()"]
        E --> H["flowfiles.FlowContainerDir()"]
    end
    A --- E
    B --- F
    C --- G
    D --- H

    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
    style G fill:none,stroke:none
    style H fill:none,stroke:none
```

* **Uploads (`uploads/`)**: Stores files directly uploaded by users via the web interface. These files are also automatically pushed into the running execution container at `/work/uploads/`.
* **Resources (`resources/`)**: Contains copies of user-owned global resources copied explicitly into the flow. These are synchronized to the container at `/work/resources/`.
* **Container (`container/`)**: Holds files pulled directly from the running execution container via Docker file extraction. Files in this directory are strictly local cache copies and are never pushed back to the container.

| Directory Constant | Subpath Format | Purpose |
| :--- | :--- | :--- |
| `UploadsDirName` | `flow-{id}-data/uploads` | User uploads & container input sync |
| `ResourcesDirName` | `flow-{id}-data/resources` | Copied user resources |
| `ContainerDirName` | `flow-{id}-data/container` | Files pulled from container |

Sources: [backend/pkg/server/services/flow_files.go:36-41](), [backend/pkg/flowfiles/files.go:22-34](), [backend/pkg/flowfiles/files.go:81-96]()

---

## 2. Blob-Based User Resource Storage

Global user resources are managed independently from flows through `ResourceService`. To prevent duplication on disk and optimize storage efficiency, PentAGI implements content-addressable blob storage.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Resource Record"] --> B["Database Metadata"]
        A --> C["Content Blob File"]
    end
    subgraph "Code Entity Space"
        D["models.UserResource"] --> E["PostgreSQL user_resources Table"]
        D --> F["resources.BlobPath()"]
    end
    A --- D
    B --- E
    C --- F

    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
```

* **Metadata Store**: All virtual path hierarchies, ownership (`user_id`), file sizes, and MD5 hashes are stored in the PostgreSQL `user_resources` table.
* **Blob Store**: Actual file contents reside in `{DATA_DIR}/resources/{md5hash}.blob`. If multiple files share identical content, they reference the exact same underlying blob on disk.

Sources: [backend/pkg/server/services/resources.go:43-51](), [backend/pkg/flowfiles/files.go:183-196]()

---

## 3. Path Sanitization & Security

To prevent path traversal vulnerabilities (`../` injection), null-byte attacks, and control character manipulation, the `flowfiles` package enforces strict path sanitization routines before interacting with the host filesystem.

* **`SanitizeFileName`**: Strips all directory components using `path.Base` and validates that filenames do not exceed `MaxFileNameLength` (255 bytes) or contain illegal operating system characters (`/`, `\`, `:`, `*`, `?`, `"`, `<`, `>`, `|`) or control characters.
* **`SanitizeContainerCachePath`**: Validates multi-level relative paths destined for container syncing, ensuring each path component passes strict validation checks.
* **`ResolveCachedPath`**: Ensures that any requested file path resolves strictly within the flow's data directory boundaries (`flow-{id}-data`), rejecting any absolute paths or traversal attempts.

```go
// Example validation flow in flowfiles package
func SanitizeFileName(fileName string) (string, error) {
    // Trims, normalizes separators, applies path.Base, and validates components
}
```

Sources: [backend/pkg/flowfiles/files.go:97-176]()

---

## 4. Container Sync & Pull Mechanism

Flow workspaces interface with active Docker containers via `FlowFileService`. Files can be pulled from container paths into the local cache (`container/` directory).

* **Pull Request Handling**: The `PullFlowFilesRequest` structure accepts a list of target container paths and a `force` flag to overwrite existing cache entries.
* **Archive Extraction**: The backend requests a tar stream of the target paths from the running container via the Moby Docker client API and safely extracts them into `FlowContainerDir`.

```go
type PullFlowFilesRequest struct {
    Path  string   `json:"path"`
    Paths []string `json:"paths"`
    Force bool     `json:"force"`
}
```

Sources: [backend/pkg/server/models/flow_files.go:51-60](), [backend/pkg/server/services/flow_files.go:42-63]()

---

## 5. Service Implementation & API Routes

The backend application exposes file and resource management through dedicated Gin-based service controllers.

* **`FlowFileService`**: Manages flow file listings, multipart file uploads (`UploadFlowFiles`), container pulling, and promotion of flow files back into global user resources (`AddResourceFromFlowRequest`).
* **`ResourceService`**: Implements resource CRUD operations, tree traversal, batch copying into flow resources (`AddResourcesRequest`), and real-time subscription broadcasting via `subscriptions.SubscriptionsController`.

| Endpoint | Method | Service Method | Description |
| :--- | :--- | :--- | :--- |
| `/flows/{flowID}/files/` | GET | `FlowFileService.GetFlowFiles` | List all files in flow cache (uploads, resources, container) |
| `/flows/{flowID}/files/` | POST | `FlowFileService.UploadFlowFiles` | Upload multipart files to flow workspace |
| `/resources/` | GET | `ResourceService.ListResources` | List user-owned global resources |
| `/resources/actions/add` | POST | `ResourceService.AddResources` | Copy global resources into a flow |

Sources: [backend/pkg/server/services/flow_files.go:81-182](), [backend/pkg/server/services/resources.go:66-108](), [backend/pkg/server/models/flow_files.go:62-92]()

---

# Page: LLM Provider System

# LLM Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/cmd/ctester/main.go](backend/cmd/ctester/main.go)
- [backend/cmd/ctester/report.go](backend/cmd/ctester/report.go)
- [backend/docs/llms_how_to.md](backend/docs/llms_how_to.md)
- [backend/pkg/cast/chain_ast.go](backend/pkg/cast/chain_ast.go)
- [backend/pkg/cast/chain_ast_test.go](backend/pkg/cast/chain_ast_test.go)
- [backend/pkg/controller/context.go](backend/pkg/controller/context.go)
- [backend/pkg/database/converter/converter_test.go](backend/pkg/database/converter/converter_test.go)
- [backend/pkg/providers/anthropic/anthropic.go](backend/pkg/providers/anthropic/anthropic.go)
- [backend/pkg/providers/bedrock/bedrock.go](backend/pkg/providers/bedrock/bedrock.go)
- [backend/pkg/providers/helpers.go](backend/pkg/providers/helpers.go)
- [backend/pkg/providers/helpers_test.go](backend/pkg/providers/helpers_test.go)
- [backend/pkg/providers/pconfig/config.go](backend/pkg/providers/pconfig/config.go)
- [backend/pkg/providers/pconfig/config_test.go](backend/pkg/providers/pconfig/config_test.go)
- [backend/pkg/providers/performer.go](backend/pkg/providers/performer.go)
- [backend/pkg/providers/providers.go](backend/pkg/providers/providers.go)

</details>



## Purpose and Scope

The LLM Provider System implements a unified abstraction layer for integrating multiple Large Language Model (LLM) providers into PentAGI. This system manages provider lifecycle, configuration, model selection, and API calls to external LLM services. It supports eleven provider types including OpenAI, Anthropic, Gemini, Bedrock, Ollama, Custom, DeepSeek, GLM, Kimi, Qwen, and MiniMax, with both default and user-defined provider instances.

As a parent page, this document provides a high-level architectural overview of the LLM integration layer. For deep technical details, consult the child pages linked throughout this document.

For information about how agents use providers to execute tasks, see [AI Agent System](#7). For details on how providers are configured through the UI, see [Provider & Settings Management](#3.3).

Sources: [backend/pkg/providers/providers.go:51-141](), [backend/cmd/ctester/main.go:38-51]()

---

## Provider Controller & Factory

The `ProviderController` interface serves as the central orchestrator for all LLM interactions in PentAGI, handling provider registration, initialization, factory methods for flow and assistant providers, and default configuration loading [backend/pkg/providers/providers.go:51-141]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        [PC]["ProviderController (Interface)<br/>[backend/pkg/providers/providers.go:54]"]
        [PCImpl]["providerController (Struct)<br/>[backend/pkg/providers/providers.go:143]"]
        [BDC]["buildDefaultConfigs()<br/>[backend/pkg/providers/providers.go:168]"]
        [NPC]["NewProviderController()<br/>[backend/pkg/providers/providers.go:189]"]
    end

    subgraph "Natural Language Space"
        [REG]["Provider Registry"]
        [CFG]["Environment & YAML Configs"]
        [LIFECYCLE]["Provider Lifecycle Management"]
    end

    [CFG] --> [BDC]
    [REG] --> [BDC]
    [BDC] --> [NPC]
    [NPC] --> [PCImpl]
    [PCImpl] -.->|Implements| [PC]
    [PC] -.->|Manages| [LIFECYCLE]
```

For details on the `ProviderController` interface, registry, failover mechanisms, and lifecycle management, see [Provider Controller & Factory](#5.1).

Sources: [backend/pkg/providers/providers.go:51-187]()

---

## Provider Implementations

PentAGI integrates with a wide variety of LLM backends. Each provider implementation wraps a specific vendor SDK or API format via `langchaingo`, handling model parameters, token usage tracking, and tool-calling peculiarities.

The system registers default configurations for multiple provider types using `providerRegistry` [backend/pkg/providers/registry.go:46-141] (referenced via [backend/pkg/providers/providers.go:173]()). Supported providers include OpenAI, Anthropic, Gemini, Bedrock, Ollama, Custom, DeepSeek, GLM, Kimi, Qwen, MiniMax, xAI, and OpenAI-compatible services.

```mermaid
graph LR
    subgraph "Provider Implementations"
        [OpenAI]["OpenAI / Compatible"]
        [Anthropic]["Anthropic (Claude)"]
        [Bedrock]["AWS Bedrock"]
        [Ollama]["Ollama (Local)"]
        [Other]["DeepSeek, Gemini, Qwen, etc."]
    end

    subgraph "Code Entity Space"
        [Prov]["provider.Provider (Interface)"]
        [Conf]["pconfig.ProviderConfig"]
    end

    [OpenAI] --> [Prov]
    [Anthropic] --> [Prov]
    [Bedrock] --> [Prov]
    [Ollama] --> [Prov]
    [Other] --> [Prov]
    [Prov] --> [Conf]
```

For details on individual provider types, their YAML configurations (`config.yml`, `models.yml`), and API integration details, see [Provider Implementations](#5.2).

Sources: [backend/pkg/providers/providers.go:173-185](), [backend/pkg/providers/bedrock/bedrock.go:27-48](), [backend/pkg/providers/anthropic/anthropic.go:21-42]()

---

## Agent Configuration Matrix

PentAGI defines specialized agent types, each mapped to specific `ProviderOptionsType` roles (such as primary agent, coder, pentester, searcher, and reflector) [backend/pkg/providers/pconfig/config.go:141-173](). These configurations control parameters like temperature, maximum tokens, reasoning effort levels, and cost tracking structures (`CallUsage`) [backend/pkg/providers/pconfig/config.go:19-26]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        [AgentRole]["Agent Roles (Coder, Pentester, Assistant, etc.)"]
        [ModelSel]["Per-Agent Model & Reasoning Selection"]
    end

    subgraph "Code Entity Space"
        [PAT]["pconfig.ProviderOptionsType<br/>[backend/pkg/providers/pconfig/config.go:141]"]
        [AC]["pconfig.AgentConfig"]
        [PC]["pconfig.ProviderConfig"]
    end

    [AgentRole] --> [PAT]
    [ModelSel] --> [AC]
    [AC] --> [PC]
    [PAT] -.->|Identifies slots in| [PC]
```

For details on agent types, per-agent model selection, reasoning effort modes, and pricing structures, see [Agent Configuration Matrix](#5.3).

Sources: [backend/pkg/providers/pconfig/config.go:19-173]()

---

## Provider Testing & Validation

The codebase includes utility binaries and test frameworks such as `ctester` to validate provider configurations, verify routing rules, measure latency benchmarks, and run test suites across all agent roles [backend/cmd/ctester/main.go:38-51]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        [Main]["ctester main()<br/>[backend/cmd/ctester/main.go:38]"]
        [TestPrv]["tester.TestProvider()<br/>[backend/cmd/ctester/main.go:1200]"]
        [Cases]["cases.TestGroup"]
    end

    subgraph "Natural Language Space"
        [CLI]["CLI Flags (-type, -config, -workers)"]
        [Report]["Provider Test Report & Success Rates"]
    end

    [CLI] --> [Main]
    [Main] --> [TestPrv]
    [TestPrv] --> [Cases]
    [TestPrv] --> [Report]
```

For information on using `ctester`, test suites, success rates, and latency benchmarks, see [Provider Testing & Validation](#5.4).

Sources: [backend/cmd/ctester/main.go:38-51](), [backend/cmd/ctester/main.go:120-135]()

---

## Chain Summarization System

To manage context windows effectively and prevent token overflow during long-running agent loops, PentAGI incorporates a message chain summarization system. This is built around the `ChainAST` parser [backend/pkg/cast/chain_ast.go:39-42](), which organizes conversations into headers, sections, and body pairs.

```mermaid
graph TB
    subgraph "Code Entity Space"
        [AST]["cast.ChainAST<br/>[backend/pkg/cast/chain_ast.go:39]"]
        [Sec]["cast.ChainSection<br/>[backend/pkg/cast/chain_ast.go:46]"]
        [BP]["cast.BodyPair<br/>[backend/pkg/cast/chain_ast.go:61]"]
        [Sum]["csum.Summarizer"]
    end

    subgraph "Natural Language Space"
        [MsgChain]["Raw Message Chain"]
        [CompWindow]["Context Window Management"]
    end

    [MsgChain] --> [AST]
    [AST] --> [Sec]
    [Sec] --> [BP]
    [AST] --> [CompWindow]
    [CompWindow] --> [Sum]
```

For details on summarization strategies (Section, QA, BodyPair), `ChainAST` parsing, and context window management, see [Chain Summarization System](#5.5).

Sources: [backend/pkg/cast/chain_ast.go:39-67](), [backend/pkg/providers/providers.go:231-239]()

---

## Child Pages

- [Provider Controller & Factory](#5.1) — Explain the `ProviderController` interface, registry, failover, provider initialization, model selection, and provider lifecycle management.
- [Provider Implementations](#5.2) — Document the provider types (OpenAI, Anthropic, Gemini, Bedrock, Ollama, Custom, DeepSeek, GLM, Kimi, Qwen, MiniMax, xAI, OpenAI-compatible), their config/models YAML, and API integration.
- [Agent Configuration Matrix](#5.3) — Detail the agent types, per-agent model selection, reasoning effort levels, temperature/token parameters, and pricing structure.
- [Provider Testing & Validation](#5.4) — Explain `ctester` tool, provider test suites, success rates, latency benchmarks, example provider configs, and report files.
- [Chain Summarization System](#5.5) — Document the message chain summarization strategies (Section, QA, BodyPair), `ChainAST` parsing, and context window management.

---

# Page: Provider Controller & Factory

# Provider Controller & Factory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/pkg/cast/chain_ast.go](backend/pkg/cast/chain_ast.go)
- [backend/pkg/cast/chain_ast_test.go](backend/pkg/cast/chain_ast_test.go)
- [backend/pkg/controller/context.go](backend/pkg/controller/context.go)
- [backend/pkg/controller/flows.go](backend/pkg/controller/flows.go)
- [backend/pkg/controller/flows_test.go](backend/pkg/controller/flows_test.go)
- [backend/pkg/database/assistants.sql.go](backend/pkg/database/assistants.sql.go)
- [backend/pkg/database/flows.sql.go](backend/pkg/database/flows.sql.go)
- [backend/pkg/database/providers.sql.go](backend/pkg/database/providers.sql.go)
- [backend/pkg/providers/bedrock/models.yml](backend/pkg/providers/bedrock/models.yml)
- [backend/pkg/providers/deepseek/config.yml](backend/pkg/providers/deepseek/config.yml)
- [backend/pkg/providers/deepseek/models.yml](backend/pkg/providers/deepseek/models.yml)
- [backend/pkg/providers/helpers.go](backend/pkg/providers/helpers.go)
- [backend/pkg/providers/helpers_test.go](backend/pkg/providers/helpers_test.go)
- [backend/pkg/providers/minimax/minimax.go](backend/pkg/providers/minimax/minimax.go)
- [backend/pkg/providers/minimax/minimax_test.go](backend/pkg/providers/minimax/minimax_test.go)
- [backend/pkg/providers/minimax/models.yml](backend/pkg/providers/minimax/models.yml)
- [backend/pkg/providers/performer.go](backend/pkg/providers/performer.go)
- [backend/pkg/providers/provider.go](backend/pkg/providers/provider.go)
- [backend/pkg/providers/provider/provider.go](backend/pkg/providers/provider/provider.go)
- [backend/pkg/providers/provider_test.go](backend/pkg/providers/provider_test.go)
- [backend/pkg/providers/providers.go](backend/pkg/providers/providers.go)
- [backend/pkg/providers/registry.go](backend/pkg/providers/registry.go)
- [backend/pkg/providers/tester/mock/provider.go](backend/pkg/providers/tester/mock/provider.go)
- [backend/pkg/server/models/providers.go](backend/pkg/server/models/providers.go)
- [backend/sqlc/models/flows.sql](backend/sqlc/models/flows.sql)
- [examples/configs/deepseek.provider.yml](examples/configs/deepseek.provider.yml)

</details>



## Purpose and Scope

The `ProviderController` is the central component for managing LLM provider lifecycle in PentAGI. It implements a factory pattern to create provider instances, manages provider initialization from environment variables and database records, handles model selection per agent type, and orchestrates provider lifecycle operations including creation, loading, updating, and testing [backend/pkg/providers/providers.go:54-141]().

**Key Responsibilities:**
1. **Provider Initialization**: Load default providers from environment variables and user-defined providers from the database [backend/pkg/providers/providers.go:168-230]().
2. **Factory Pattern**: Create `FlowProvider` and `AssistantProvider` instances with appropriate configurations [backend/pkg/providers/providers.go:55-90]().
3. **Model Selection**: Route agent requests to appropriate models based on agent type and provider configuration [backend/pkg/providers/provider.go:82]().
4. **Lifecycle Management**: Support full CRUD operations for user-defined providers with validation and testing [backend/pkg/providers/providers.go:106-140]().

Sources: [backend/pkg/providers/providers.go:54-141](), [backend/pkg/providers/providers.go:143-166]()

---

## Controller Architecture

The Provider Controller implements a two-tier provider management system: default providers configured via environment variables, and user-defined providers stored in the database.

### Provider Controller Component Diagram

```mermaid
graph TB
    subgraph "Provider Controller Interface"
        PC["ProviderController"]
    end
    
    subgraph "Core Implementation"
        Impl["providerController"]
        DefaultConfigs["defaultConfigs"]
        Providers["Providers"]
    end
    
    subgraph "Dependencies"
        DB["database.Querier"]
        CFG["config.Config"]
        Docker["docker.DockerClient"]
        Embedder["embeddings.Embedder"]
        Graphiti["graphiti.Client"]
        SummarizerAgent["summarizerAgent"]
        SummarizerAssist["summarizerAssistant"]
    end
    
    subgraph "Provider Factory Methods"
        NewFlow["NewFlowProvider()"]
        LoadFlow["LoadFlowProvider()"]
        NewAssist["NewAssistantProvider()"]
        LoadAssist["LoadAssistantProvider()"]
    end
    
    subgraph "Provider CRUD"
        Get["GetProvider()"]
        GetAll["GetProviders()"]
        Create["CreateProvider()"]
        Update["UpdateProvider()"]
        Delete["DeleteProvider()"]
    end
    
    subgraph "Testing"
        TestAgent["TestAgent()"]
        TestProvider["TestProvider()"]
    end
    
    PC --> Impl
    Impl --> DefaultConfigs
    Impl --> Providers
    Impl --> DB
    Impl --> CFG
    Impl --> Docker
    Impl --> Embedder
    Impl --> Graphiti
    Impl --> SummarizerAgent
    Impl --> SummarizerAssist
    
    PC --> NewFlow
    PC --> LoadFlow
    PC --> NewAssist
    PC --> LoadAssist
    PC --> Get
    PC --> GetAll
    PC --> Create
    PC --> Update
    PC --> Delete
    PC --> TestAgent
    PC --> TestProvider
```

Sources: [backend/pkg/providers/providers.go:143-166](), [backend/pkg/providers/providers.go:54-141]()

---

## Provider Controller Interface

The `ProviderController` interface defines the contract for provider management operations.

### Key Interface Methods

| Method Category | Methods | Purpose |
|----------------|---------|---------|
| **Provider Factories** | `NewFlowProvider()`, `LoadFlowProvider()` | Create/restore flow-level providers for task execution [backend/pkg/providers/providers.go:54-72]() |
| **Assistant Factories** | `NewAssistantProvider()`, `LoadAssistantProvider()` | Create/restore assistant-level providers for user interactions [backend/pkg/providers/providers.go:73-90]() |
| **Provider Access** | `GetProvider()`, `GetProviders()`, `DefaultProviders()` | Retrieve configured providers [backend/pkg/providers/providers.go:94-104]() |
| **Provider CRUD** | `CreateProvider()`, `UpdateProvider()`, `DeleteProvider()` | Manage user-defined providers [backend/pkg/providers/providers.go:107-125]() |
| **Provider Testing** | `TestAgent()`, `TestProvider()` | Validate provider configurations [backend/pkg/providers/providers.go:129-140]() |
| **Shared Resources** | `Embedder()`, `GraphitiClient()` | Access shared embedding and knowledge graph clients [backend/pkg/providers/providers.go:92-93]() |

Sources: [backend/pkg/providers/providers.go:54-141]()

---

## Provider Types and Initialization

The Provider Controller supports multiple distinct provider types, each initialized from specific environment variables or database records.

### Supported Provider Types

```mermaid
graph LR
    subgraph "Environment Configuration"
        OpenAIEnv["OPEN_AI_KEY"]
        AnthropicEnv["ANTHROPIC_API_KEY"]
        GeminiEnv["GEMINI_API_KEY"]
        BedrockEnv["BEDROCK_ACCESS_KEY_ID"]
        OllamaEnv["OLLAMA_SERVER_URL"]
        CustomEnv["LLM_SERVER_URL"]
    end
    
    subgraph "Provider Types"
        OpenAI["ProviderOpenAI"]
        Anthropic["ProviderAnthropic"]
        Gemini["ProviderGemini"]
        Bedrock["ProviderBedrock"]
        Ollama["ProviderOllama"]
        Custom["ProviderCustom"]
        DeepSeek["ProviderDeepSeek"]
    end
    
    subgraph "Default Provider Names"
        OpenAIName["DefaultProviderNameOpenAI"]
        AnthropicName["DefaultProviderNameAnthropic"]
        GeminiName["DefaultProviderNameGemini"]
        BedrockName["DefaultProviderNameBedrock"]
        OllamaName["DefaultProviderNameOllama"]
        CustomName["DefaultProviderNameCustom"]
    end
    
    OpenAIEnv --> OpenAI
    AnthropicEnv --> Anthropic
    GeminiEnv --> Gemini
    BedrockEnv --> Bedrock
    OllamaEnv --> Ollama
    CustomEnv --> Custom
    
    OpenAI --> OpenAIName
    Anthropic --> AnthropicName
    Gemini --> GeminiName
    Bedrock --> BedrockName
    Ollama --> OllamaName
    Custom --> CustomName
```

### Provider Initialization Logic

The controller initializes default providers during `NewProviderController()` based on the `providerRegistry` and the presence of required environment variables defined in the `Config` struct [backend/pkg/providers/providers.go:189-233]().

| Provider | Condition Check |
|----------|-----------------|
| OpenAI | `e.Enabled(cfg)` (checks `OPEN_AI_KEY`) [backend/pkg/providers/providers.go:219]() |
| Anthropic | `e.Enabled(cfg)` (checks `ANTHROPIC_API_KEY`) [backend/pkg/providers/providers.go:219]() |
| Gemini | `e.Enabled(cfg)` (checks `GEMINI_API_KEY`) [backend/pkg/providers/providers.go:219]() |
| Bedrock | `e.Enabled(cfg)` (checks `BEDROCK_ACCESS_KEY_ID`) [backend/pkg/providers/providers.go:219]() |
| Ollama | `e.Enabled(cfg)` (checks `OLLAMA_SERVER_URL`) [backend/pkg/providers/providers.go:219]() |

The `buildDefaultConfigs` function iterates through the `providerRegistry` to populate the `defaultConfigs` map [backend/pkg/providers/providers.go:168-187]().

Sources: [backend/pkg/providers/providers.go:168-233](), [backend/pkg/providers/provider/provider.go:50-64]()

---

## Provider Management

### Default Providers vs User Providers

The Provider Controller maintains two distinct provider collections:

```mermaid
graph TB
    subgraph "Default Providers"
        DefMap["Providers"]
        DefEnv["config.Config"]
        DefInit["NewProviderController()"]
        DefConfig["defaultConfigs"]
    end
    
    subgraph "User Providers"
        UserDB["PostgreSQLDatabase"]
        UserCreate["CreateProvider()"]
        UserLoad["GetProvider()"]
        UserCRUD["Update/DeleteOperations"]
    end
    
    subgraph "Provider Resolution"
        GetProv["GetProvider()"]
        Check1["CheckDefaultNames"]
        Check2["QueryDatabase"]
        NewProv["NewProvider()"]
    end
    
    DefEnv --> DefInit
    DefInit --> DefMap
    DefInit --> DefConfig
    
    UserCreate --> UserDB
    UserDB --> UserLoad
    UserDB --> UserCRUD
    
    GetProv --> Check1
    Check1 -->|"Found"| DefMap
    Check1 -->|"Not Found"| Check2
    Check2 --> UserDB
    UserDB --> NewProv
```

**Default Providers:**
- Initialized once at application startup in `NewProviderController()` [backend/pkg/providers/providers.go:189-233]().
- Configured via environment variables [backend/pkg/providers/providers.go:168]().
- Stored in-memory in the `Providers` map with fixed names [backend/pkg/providers/providers.go:228]().
- Cannot be modified or deleted at runtime via the controller interface.

**User Providers:**
- Created dynamically via the GraphQL/REST API [backend/pkg/providers/providers.go:107]().
- Stored in the PostgreSQL `providers` table via `database.CreateProvider` [backend/pkg/providers/providers.go:107]().
- Scoped to individual users (userID-based isolation) [backend/pkg/providers/providers.go:96]().
- Built on-demand using the `NewProvider()` method [backend/pkg/providers/providers.go:106]().

Sources: [backend/pkg/providers/providers.go:168-233](), [backend/pkg/providers/providers.go:106-125]()

---

## Provider Lifecycle

### Provider Creation Flow

```mermaid
sequenceDiagram
    participant Client
    participant PC as "ProviderController"
    participant DB as "database.Querier"
    participant Factory as "ProviderFactory"
    
    Client->>PC: CreateProvider(ctx, userID, prvname, prvtype, config)
    PC->>PC: patchProviderConfig(prvtype, config)
    Note over PC: Merge with default config
    PC->>PC: json.Marshal(config)
    PC->>DB: CreateProvider(params)
    DB-->>PC: database.Provider
    PC-->>Client: database.Provider
    
    Note over Client,Factory: Later: Loading Provider
    
    Client->>PC: GetProvider(ctx, prvname, userID)
    alt Default Provider
        PC->>PC: Check default names
        PC-->>Client: provider.Provider
    else User Provider
        PC->>DB: GetUserProviderByName(name, userID)
        DB-->>PC: database.Provider
        PC->>PC: NewProvider(prv)
        PC->>PC: buildProviderFromConfig(prv.Type, prv.Config)
        PC->>Factory: New(cfg, providerConfig)
        Factory-->>PC: provider.Provider
        PC-->>Client: provider.Provider
    end
```

Sources: [backend/pkg/providers/providers.go:106-125]()

---

## Provider Configuration Patching

The controller uses a configuration patching mechanism to ensure all agent types have valid configurations by merging user-provided settings with defaults.

### Configuration Patching Process

The `patchProviderConfig()` method implements a merge strategy:
1. **Retrieve Default Config**: Load the default `ProviderConfig` for the provider type from the `defaultConfigs` map.
2. **Merge Agent Configs**: For each agent type (`Simple`, `PrimaryAgent`, `Generator`, etc.), use the user's config if provided, otherwise fall back to default.
3. **Set Default Options**: Apply provider-specific default options (model, temperature, max tokens, reasoning effort).

Sources: [backend/pkg/providers/providers.go:168-187]()

---

## Factory Pattern Implementation

The Provider Controller implements the Factory pattern through four primary factory methods that create configured provider instances for different execution contexts [backend/pkg/providers/providers.go:54-90]().

### Factory Method Overview

```mermaid
graph TB
    subgraph "ProviderController Factory Methods"
        NewFlow["NewFlowProvider()"]
        LoadFlow["LoadFlowProvider()"]
        NewAssist["NewAssistantProvider()"]
        LoadAssist["LoadAssistantProvider()"]
    end
    
    subgraph "Created Instances"
        FP["flowProvider"]
        AP["assistantProvider"]
    end
    
    subgraph "Initialization Steps"
        GetProv["GetProvider()"]
        Metadata["GenerateMetadata"]
        Assembly["AssembleDependencies"]
    end
    
    NewFlow --> GetProv
    LoadFlow --> GetProv
    NewAssist --> GetProv
    LoadAssist --> GetProv
    
    GetProv --> Metadata
    Metadata --> Assembly
    Assembly --> FP
    Assembly --> AP
```

### Flow Provider Creation

`NewFlowProvider()` creates a new flow provider with auto-generated metadata:
1. **Provider Resolution**: Retrieve provider instance via `GetProvider(prvname, userID)` [backend/pkg/providers/providers.go:54]().
2. **Image Selection**: Determine Docker image via prompt execution [backend/pkg/providers/providers.go:54]().
3. **Language Detection**: Detect user preferred language [backend/pkg/providers/providers.go:54]().
4. **Title Generation**: Generate flow title [backend/pkg/providers/providers.go:54]().
5. **Tool Call ID Template**: Determine provider's tool call ID format via `GetToolCallIDTemplate()` [backend/pkg/providers/provider.go:151]().
6. **Provider Assembly**: Create `flowProvider` struct with all dependencies and metadata [backend/pkg/providers/provider.go:136]().

`LoadFlowProvider()` restores an existing flow provider from saved metadata, skipping automated generation steps [backend/pkg/providers/providers.go:64-72]().

Sources: [backend/pkg/providers/providers.go:54-90](), [backend/pkg/providers/provider.go:136-172]()

### Assistant Provider Creation

`NewAssistantProvider()` and `LoadAssistantProvider()` follow similar patterns but create an `assistantProvider` wrapping a `flowProvider` with real-time streaming capabilities (`StreamMessageHandler`) [backend/pkg/providers/providers.go:73-90]().

Sources: [backend/pkg/providers/providers.go:73-90]()

---

## Shared Resources

The Provider Controller manages shared resources used across all providers and agents.

### Shared Resource Components

```mermaid
graph TB
    subgraph "Provider Controller"
        PC["providerController"]
    end
    
    subgraph "Embedding System"
        Embedder["embeddings.Embedder"]
    end
    
    subgraph "Knowledge Graph"
        Graphiti["graphiti.Client"]
    end
    
    subgraph "Summarization"
        SumAgent["csum.Summarizer"]
        SumAssist["csum.Summarizer"]
    end
    
    subgraph "Container Management"
        Docker["docker.DockerClient"]
    end
    
    PC --> Embedder
    PC --> Graphiti
    PC --> SumAgent
    PC --> SumAssist
    PC --> Docker
```

**Resource Initialization:**
- `embedder`: Initialized via `embeddings.New(cfg)` [backend/pkg/providers/providers.go:198]().
- `graphitiClient`: Initialized via configuration URL.
- `summarizerAgent` / `summarizerAssistant`: Initialized via `csum.NewSummarizer()` [backend/pkg/providers/providers.go:231]().

Sources: [backend/pkg/providers/providers.go:189-233]()

---

## Provider Testing Framework

The Provider Controller includes a testing framework for validating provider configurations and agent capabilities (`TestAgent()`, `TestProvider()`) [backend/pkg/providers/providers.go:129-140]().

### Testing Architecture

```mermaid
graph TB
    subgraph "Test Methods"
        TestAgent["TestAgent()"]
        TestProvider["TestProvider()"]
    end
    
    subgraph "Test Configuration"
        Config["ProviderConfig"]
        Patch["patchProviderConfig()"]
        Build["buildProviderFromConfig()"]
    end
    
    subgraph "Test Execution"
        TesterPkg["tester.TestProvider()"]
        Results["ProviderTestResults"]
    end
    
    TestAgent --> Config
    TestProvider --> Config
    Config --> Patch
    Patch --> Build
    Build --> TesterPkg
    TesterPkg --> Results
```

Sources: [backend/pkg/providers/providers.go:129-140]()

---

## Provider Controller State Management

The controller maintains internal state for tracking provider usage and ensuring unique identifiers across LLM calls using atomic operations.

### State Components

- `startCallNumber`: An `atomic.Int64` initialized with a random seed and incremented per call [backend/pkg/providers/providers.go:150]().
- `deltaCallCounter`: Constant offset (`10000`) added per provider instance to prevent ID collisions [backend/pkg/providers/providers.go:37]().
- `defaultConfigs`: Loaded default configurations per provider type [backend/pkg/providers/providers.go:155]().

Sources: [backend/pkg/providers/providers.go:37](), [backend/pkg/providers/providers.go:143-166]()

---

# Page: Provider Implementations

# Provider Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/cmd/ftester/worker/args_test.go](backend/cmd/ftester/worker/args_test.go)
- [backend/cmd/ftester/worker/interactive.go](backend/cmd/ftester/worker/interactive.go)
- [backend/cmd/ftester/worker/interactive_test.go](backend/cmd/ftester/worker/interactive_test.go)
- [backend/pkg/providers/anthropic/config.yml](backend/pkg/providers/anthropic/config.yml)
- [backend/pkg/providers/anthropic/models.yml](backend/pkg/providers/anthropic/models.yml)
- [backend/pkg/providers/bedrock/models.yml](backend/pkg/providers/bedrock/models.yml)
- [backend/pkg/providers/deepseek/config.yml](backend/pkg/providers/deepseek/config.yml)
- [backend/pkg/providers/deepseek/deepseek.go](backend/pkg/providers/deepseek/deepseek.go)
- [backend/pkg/providers/deepseek/models.yml](backend/pkg/providers/deepseek/models.yml)
- [backend/pkg/providers/gemini/config.yml](backend/pkg/providers/gemini/config.yml)
- [backend/pkg/providers/gemini/gemini_test.go](backend/pkg/providers/gemini/gemini_test.go)
- [backend/pkg/providers/gemini/models.yml](backend/pkg/providers/gemini/models.yml)
- [backend/pkg/providers/glm/config.yml](backend/pkg/providers/glm/config.yml)
- [backend/pkg/providers/glm/glm.go](backend/pkg/providers/glm/glm.go)
- [backend/pkg/providers/kimi/kimi.go](backend/pkg/providers/kimi/kimi.go)
- [backend/pkg/providers/minimax/config.yml](backend/pkg/providers/minimax/config.yml)
- [backend/pkg/providers/minimax/minimax.go](backend/pkg/providers/minimax/minimax.go)
- [backend/pkg/providers/minimax/minimax_test.go](backend/pkg/providers/minimax/minimax_test.go)
- [backend/pkg/providers/minimax/models.yml](backend/pkg/providers/minimax/models.yml)
- [backend/pkg/providers/openaicompat/openaicompat.go](backend/pkg/providers/openaicompat/openaicompat.go)
- [backend/pkg/providers/provider/provider.go](backend/pkg/providers/provider/provider.go)
- [backend/pkg/providers/qwen/qwen.go](backend/pkg/providers/qwen/qwen.go)
- [backend/pkg/providers/registry.go](backend/pkg/providers/registry.go)
- [backend/pkg/server/auth/auth_middleware.go](backend/pkg/server/auth/auth_middleware.go)
- [backend/pkg/server/models/providers.go](backend/pkg/server/models/providers.go)
- [backend/pkg/server/response/http.go](backend/pkg/server/response/http.go)
- [backend/pkg/server/response/http_test.go](backend/pkg/server/response/http_test.go)
- [backend/pkg/tools/memory_utils.go](backend/pkg/tools/memory_utils.go)
- [examples/configs/deepinfra.provider.yml](examples/configs/deepinfra.provider.yml)
- [examples/configs/deepseek.provider.yml](examples/configs/deepseek.provider.yml)
- [examples/configs/hcnsec.provider.yml](examples/configs/hcnsec.provider.yml)
- [examples/tests/anthropic-report.md](examples/tests/anthropic-report.md)
- [examples/tests/bedrock-report.md](examples/tests/bedrock-report.md)
- [examples/tests/custom-openai-report.md](examples/tests/custom-openai-report.md)
- [examples/tests/deepinfra-report.md](examples/tests/deepinfra-report.md)
- [examples/tests/deepseek-report.md](examples/tests/deepseek-report.md)
- [examples/tests/gemini-report.md](examples/tests/gemini-report.md)
- [examples/tests/glm-report.md](examples/tests/glm-report.md)
- [examples/tests/hcnsec-report.md](examples/tests/hcnsec-report.md)
- [examples/tests/kimi-report.md](examples/tests/kimi-report.md)

</details>



## Purpose and Scope

This document details the concrete implementations of LLM providers in PentAGI. Each provider wraps a specific AI service and translates the unified provider interface into service-specific API calls. PentAGI supports a wide range of providers including OpenAI, Anthropic, Gemini, AWS Bedrock, Ollama, DeepSeek, GLM, Kimi, Qwen, MiniMax, Mistral, xAI, and custom OpenAI-compatible servers [backend/pkg/providers/provider/provider.go:50-64](). These implementations handle authentication, model selection, token usage tracking, and tool-calling compatibility.

---

## Provider Implementation Architecture

The system uses a factory pattern managed by the `ProviderController` to instantiate specific provider types. Each implementation satisfies the `provider.Provider` interface defined in `backend/pkg/providers/provider/provider.go` [backend/pkg/providers/provider/provider.go:106-152]().

### Code-to-Entity Mapping: Provider Structure

```mermaid
graph TB
    subgraph "Provider Interface Space"
        ProviderInterface["provider.Provider Interface<br/>pkg/providers/provider/provider.go<br/>Type(), GetModels(), Model()<br/>Call(), CallEx(), CallWithTools()<br/>GetUsage(), GetPriceInfo()"]
    end
    
    subgraph "OpenAI Implementation"
        OpenAIProvider["openaiProvider struct<br/>pkg/providers/openai/openai.go"]
        OpenAILLM["openai.LLM<br/>(langchaingo)"]
    end
    
    subgraph "Anthropic Implementation"
        AnthropicProvider["anthropicProvider struct<br/>pkg/providers/anthropic/anthropic.go"]
        AnthropicLLM["anthropic.LLM<br/>(langchaingo)"]
    end
    
    subgraph "Bedrock Implementation"
        BedrockProvider["bedrockProvider struct<br/>pkg/providers/bedrock/bedrock.go"]
        BedrockLLM["bedrock.LLM<br/>(langchaingo)"]
    end
    
    subgraph "MiniMax Implementation"
        MiniMaxProvider["minimaxProvider struct<br/>pkg/providers/minimax/minimax.go"]
        MiniMaxLLM["openai.LLM<br/>(via Compatibility)"]
    end
    
    ProviderInterface -.->|implements| OpenAIProvider
    ProviderInterface -.->|implements| AnthropicProvider
    ProviderInterface -.->|implements| BedrockProvider
    ProviderInterface -.->|implements| MiniMaxProvider
    
    OpenAIProvider --> OpenAILLM
    AnthropicProvider --> AnthropicLLM
    BedrockProvider --> BedrockLLM
    MiniMaxProvider --> MiniMaxLLM
```

Sources: `backend/pkg/providers/provider/provider.go:106-152()`, `backend/pkg/providers/openai/openai.go:58-63()`, `backend/pkg/providers/anthropic/anthropic.go:59-64()`, `backend/pkg/providers/bedrock/bedrock.go:84-93()`, `backend/pkg/providers/minimax/minimax.go:56-61()`

---

## OpenAI & Compatible Providers

Many providers in PentAGI leverage the OpenAI-compatible API structure, often using the `openai.LLM` client from `langchaingo` with specific configurations and request decorators.

### OpenAI Provider
The native OpenAI provider initializes the client using API keys and custom base URLs [backend/pkg/providers/openai/openai.go:70-86](). It supports native tool calling, structured outputs, and JSON mode.

### DeepSeek, GLM, Kimi, and Qwen
These providers use the `openai.LLM` client but point to their respective server URLs and use specific API keys:
- **DeepSeek:** Uses `DeepSeekAPIKey` and `DeepSeekServerURL` [backend/pkg/providers/deepseek/deepseek.go:72-79](). It explicitly enables `WithPreserveReasoningContent()` to maintain thinking state in multi-turn tool calls [backend/pkg/providers/deepseek/deepseek.go:79]().
- **GLM:** Uses `GLMAPIKey` and `GLMServerURL` [backend/pkg/providers/glm/glm.go:71-78](). It requires `WithPreserveReasoningContent()` because Zhipu AI defaults to clearing reasoning across turns [backend/pkg/providers/glm/glm.go:78]().
- **Kimi:** Uses `KimiAPIKey` and `KimiServerURL` [backend/pkg/providers/kimi/kimi.go:72-79](). It uses `WithPreserveReasoningContent()` as Kimi rejects requests if `reasoning_content` is missing in assistant messages preceding tool calls [backend/pkg/providers/kimi/kimi.go:79]().
- **Qwen:** Uses `QwenAPIKey` and `QwenServerURL` [backend/pkg/providers/qwen/qwen.go:72-79](). It employs `WithPreserveReasoningContent()` for advanced Qwen models to maintain reasoning continuity [backend/pkg/providers/qwen/qwen.go:79]().

### MiniMax, xAI, Mistral, and Custom
- **MiniMax:** Utilizes models like `MiniMax-M3` and `MiniMax-M2.7` [backend/pkg/providers/minimax/config.yml:2-29](). It follows the OpenAI-compatible pattern for call execution and usage tracking [backend/pkg/providers/minimax/minimax.go:78]().
- **xAI & Mistral:** Integrated via OpenAI-compatible endpoints with dedicated token limits, pricing models, and reasoning configurations.
- **Custom / OpenAI-compatible:** Allows arbitrary endpoints defined via `LLM_SERVER_URL` and custom API tokens, mapped to `reasoning.ProviderOpenAI` for capability hints [backend/pkg/providers/provider/provider.go:29-31]().

Sources: `backend/pkg/providers/provider/provider.go:29-48()`, `backend/pkg/providers/deepseek/deepseek.go:72-79()`, `backend/pkg/providers/glm/glm.go:71-78()`, `backend/pkg/providers/kimi/kimi.go:72-79()`, `backend/pkg/providers/qwen/qwen.go:72-79()`, `backend/pkg/providers/minimax/minimax.go:56-78()`

---

## Anthropic Provider

The Anthropic provider wraps the Claude family. A key feature is built-in cost optimization via prompt caching, providing significant savings on cached reads [backend/pkg/providers/anthropic/anthropic.go:87-93]().

| Feature | Configuration |
|---------|---------------|
| Default Model | `claude-sonnet-5` [backend/pkg/providers/anthropic/config.yml:25]() |
| Cache Strategy | Tools, System, and Messages (TTL 5m) [backend/pkg/providers/anthropic/anthropic.go:88-92]() |
| Tool ID Template | `toolu_{r:24:b}` [backend/pkg/providers/anthropic/anthropic.go:23]() |

Sources: `backend/pkg/providers/anthropic/anthropic.go:21-93()`, `backend/pkg/providers/anthropic/config.yml:1-167()`

---

## AWS Bedrock Provider

The Bedrock provider handles complex AWS authentication and specific requirements for the Converse API.

### Authentication Strategies
The provider supports three authentication modes [backend/pkg/providers/bedrock/bedrock.go:104-124]():
1. **Default Auth:** Uses the standard AWS SDK credential chain (environment, EC2 role, etc.).
2. **Bearer Token:** Uses `cfg.BedrockBearerToken` via `smithybearer.StaticTokenProvider`.
3. **Static Credentials:** Uses `AccessKey`, `SecretKey`, and optional `SessionToken`.

### Converse API Tool Handling
The AWS Bedrock Converse API requires `toolConfig` to be present if the history contains any `toolUse` or `toolResult` content blocks, even if no new tools are being offered [backend/pkg/providers/bedrock/bedrock.go:228-234](). The implementation includes logic to:
- Extract tools from options [backend/pkg/providers/bedrock/bedrock.go:238]().
- Restore missing tools from the message chain [backend/pkg/providers/bedrock/bedrock.go:239]().
- Clean tool schemas by removing the `$schema` field to avoid API validation errors [backend/pkg/providers/bedrock/bedrock.go:242]().

Sources: `backend/pkg/providers/bedrock/bedrock.go:84-124()`, `backend/pkg/providers/bedrock/bedrock.go:228-245()`

---

## Ollama Provider

The Ollama provider manages local LLM inference. It includes logic to ensure models are pulled and available before use [backend/pkg/providers/ollama/ollama.go:175-184]().

### Model Management Flow

```mermaid
sequenceDiagram
    participant P as ollamaProvider
    participant O as Ollama Server
    Note over P: New()
    alt Pull Models Enabled
        P->>O: Show(model)
        alt Model Missing
            P->>O: Pull(model)
        end
    end
    alt Load Models Enabled
        P->>O: List()
        O-->>P: Available Models
    end
```

Sources: `backend/pkg/providers/ollama/ollama.go:75-94()`, `backend/pkg/providers/ollama/ollama.go:115-143()`, `backend/pkg/providers/ollama/ollama.go:175-184()`

---

## Thinking and Reasoning Controls

PentAGI manages advanced "Thinking" or "Reasoning" modes to prevent output corruption and ensure reasoning continuity.

### Adaptive Thinking Logic
The `pconfig` package provides logic to determine if a model should use adaptive thinking based on the model's capabilities and agent configuration [backend/pkg/providers/pconfig/config.go:348-372]().
- **Adaptive Only:** Models like `claude-fable-5` or `claude-sonnet-5` force adaptive thinking [backend/pkg/providers/anthropic/models.yml:2-34]().
- **Effort Levels:** Supports `low`, `medium`, `high`, `xhigh`, and `max` reasoning effort [backend/pkg/providers/pconfig/config.go:197]().

### Provider-Specific Reasoning Strategies

| Provider | Mechanism | Behavior |
|----------|-----------|----------|
| **Qwen** | `enable_thinking` | Utility agents (simple, reflector) MUST set `false` to avoid reasoning content corrupting deterministic outputs [backend/pkg/providers/qwen/config.yml:7-12](). |
| **Anthropic** | `adaptive-only` | Flagship models force adaptive thinking; manual budget thinking is rejected [backend/pkg/providers/anthropic/models.yml:16-34](). |
| **Gemini** | `thinking: true` | Gemini 3.x models surface reasoning capabilities, with "Off" mode effective via zero budget. |

Sources: `backend/pkg/providers/pconfig/config.go:184-199()`, `backend/pkg/providers/anthropic/models.yml:1-91()`, `backend/pkg/providers/qwen/config.yml:7-21()`

---

## Usage and Cost Tracking

The `CallUsage` struct in `pconfig` tracks token consumption and costs across providers [backend/pkg/providers/pconfig/config.go:16-23]().

### Cost Calculation Logic
1. **Upstream Data:** If the provider provides cost metrics directly, they are used [backend/pkg/providers/pconfig/config.go:104-106]().
2. **Cache-Aware Calculation:** If `PriceInfo` includes cache rates, cost is split between uncached, `CacheRead`, and `CacheWrite` tokens [backend/pkg/providers/pconfig/config.go:116-122]().
3. **Fallback:** Multiplies total input/output tokens by base rates [backend/pkg/providers/pconfig/config.go:110-111]().

Sources: `backend/pkg/providers/pconfig/config.go:16-23()`, `backend/pkg/providers/pconfig/config.go:68-122()`

---

## Tool Call ID Generation

PentAGI uses a template-based system to generate IDs that match specific provider regex requirements:

| Provider | Template | Example Format |
|----------|----------|----------------|
| OpenAI | `call_{r:24:x}` | `call_abc123...` |
| Anthropic | `toolu_{r:24:b}` [backend/pkg/providers/anthropic/anthropic.go:23]() | `toolu_A1b2...` |
| Bedrock | `tooluse_{r:22:x}` [backend/pkg/providers/bedrock/bedrock.go:34]() | `tooluse_a1b2...` |
| DeepSeek | `call_{r:2:d}_{r:24:b}` [backend/pkg/providers/deepseek/deepseek.go:24]() | `call_12_abc...` |
| GLM | `call_-{r:19:d}` [backend/pkg/providers/glm/glm.go:24]() | `call_-12345...` |
| Kimi | `{f}:{r:1:d}` [backend/pkg/providers/kimi/kimi.go:28]() | `func:1` |
| Qwen | `call_{r:24:h}` [backend/pkg/providers/qwen/qwen.go:24]() | `call_a1b2c...` |
| MiniMax | `call_{r:24:x}` [backend/pkg/providers/minimax/minimax.go:24]() | `call_xyz789...` |

Sources: `backend/pkg/providers/anthropic/anthropic.go:23()`, `backend/pkg/providers/bedrock/bedrock.go:34()`, `backend/pkg/providers/deepseek/deepseek.go:24()`, `backend/pkg/providers/glm/glm.go:24()`, `backend/pkg/providers/kimi/kimi.go:28()`, `backend/pkg/providers/qwen/qwen.go:24()`, `backend/pkg/providers/minimax/minimax.go:24()`

---

# Page: Agent Configuration Matrix

# Agent Configuration Matrix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/launch.json](.vscode/launch.json)
- [backend/cmd/ctester/main.go](backend/cmd/ctester/main.go)
- [backend/cmd/ctester/report.go](backend/cmd/ctester/report.go)
- [backend/docs/llms_how_to.md](backend/docs/llms_how_to.md)
- [backend/pkg/database/converter/converter_test.go](backend/pkg/database/converter/converter_test.go)
- [backend/pkg/providers/anthropic/anthropic.go](backend/pkg/providers/anthropic/anthropic.go)
- [backend/pkg/providers/bedrock/bedrock.go](backend/pkg/providers/bedrock/bedrock.go)
- [backend/pkg/providers/glm/models.yml](backend/pkg/providers/glm/models.yml)
- [backend/pkg/providers/kimi/models.yml](backend/pkg/providers/kimi/models.yml)
- [backend/pkg/providers/openai/models.yml](backend/pkg/providers/openai/models.yml)
- [backend/pkg/providers/pconfig/config.go](backend/pkg/providers/pconfig/config.go)
- [backend/pkg/providers/pconfig/config_test.go](backend/pkg/providers/pconfig/config_test.go)
- [backend/pkg/providers/qwen/config.yml](backend/pkg/providers/qwen/config.yml)
- [backend/pkg/providers/qwen/models.yml](backend/pkg/providers/qwen/models.yml)
- [examples/tests/qwen-cloud-report.md](examples/tests/qwen-cloud-report.md)
- [examples/tests/qwen-report.md](examples/tests/qwen-report.md)

</details>



## Purpose and Scope

The Agent Configuration Matrix defines how PentAGI's 13 specialized AI agent types are configured across multiple LLM providers. Each provider (OpenAI, Anthropic, Gemini, Bedrock, Ollama, DeepSeek, GLM, Kimi, Qwen, MiniMax, and Custom) maintains a configuration matrix specifying per-agent model selection, reasoning effort levels, temperature, token limits, and pricing structures. 

This document details the underlying Go implementation (`backend/pkg/providers/pconfig/config.go`), data structures, pricing metrics, reasoning configuration semantics, and configuration validation routines.

For information about the Provider Controller and provider initialization, see [5.1 Provider Controller & Factory](). For details on specific provider implementations, see [5.2 Provider Implementations](). For testing methodologies, see [5.4 Provider Testing & Validation]().

Sources: [backend/pkg/providers/pconfig/config.go:1-182]()

---

## Agent Types & Code Mapping

PentAGI defines 13 specialized agent types represented in the codebase as `ProviderOptionsType` constants [backend/pkg/providers/pconfig/config.go:141-157](). Each agent type maps to a distinct configuration field within `ProviderConfig` and governs a specific stage of the penetration testing or orchestration workflow.

The following diagram bridges the high-level agent roles (Natural Language Space) to their exact Go type definitions and struct fields (Code Entity Space):

```mermaid
graph TD
    subgraph "Natural Language Space"
        SimpleRole["Simple Generation Agent"]
        PrimaryRole["Primary Orchestration Agent"]
        CoderRole["Coder & File Management Agent"]
        PentesterRole["Security Testing Agent"]
    end

    subgraph "Code Entity Space [backend/pkg/providers/pconfig/config.go]"
        OptSimple["ProviderOptionsType: OptionsTypeSimple ('simple')"]
        OptPrimary["ProviderOptionsType: OptionsTypePrimaryAgent ('primary_agent')"]
        OptCoder["ProviderOptionsType: OptionsTypeCoder ('coder')"]
        OptPentester["ProviderOptionsType: OptionsTypePentester ('pentester')"]
        
        CfgStruct["ProviderConfig Struct"]
        AgentCfg["AgentConfig Struct"]
        
        CfgStruct --> OptSimple --> AgentCfg
        CfgStruct --> OptPrimary --> AgentCfg
        CfgStruct --> OptCoder --> AgentCfg
        CfgStruct --> OptPentester --> AgentCfg
    end

    SimpleRole --> OptSimple
    PrimaryRole --> OptPrimary
    CoderRole --> OptCoder
    PentesterRole --> OptPentester
```
*Figure 5.3.1: Mapping from Agent Roles to `ProviderOptionsType` and `ProviderConfig` struct fields.*

Sources: [backend/pkg/providers/pconfig/config.go:141-173](), [backend/pkg/providers/pconfig/config_test.go:37-77]()

---

## Configuration Structure & Data Model

Agent configurations are parsed from provider YAML files (e.g., `backend/pkg/providers/qwen/config.yml`) into structured Go types. The core configuration data structures are defined in `backend/pkg/providers/pconfig/config.go`.

### Agent Matrix Reference

| Agent Type | `ProviderOptionsType` Constant | YAML Key | Tool Access (`UsesTools()`) | Primary Responsibility |
|------------|-------------------------------|----------|-----------------------------|------------------------|
| Simple | `OptionsTypeSimple` | `simple` | Yes | Basic text generation and utility tasks |
| Simple JSON | `OptionsTypeSimpleJSON` | `simple_json` | No | Structured JSON responses without tool dispatch |
| Primary Agent | `OptionsTypePrimaryAgent` | `primary_agent` | Yes | Main flow orchestration and task delegation |
| Assistant | `OptionsTypeAssistant` | `assistant` | Yes | Interactive chat assistance and context queries |
| Generator | `Generator` | `generator` | Yes (Read-only) | Task decomposition and subtask generation |
| Refiner | `OptionsTypeRefiner` | `refiner` | Yes (Read-only) | Subtask refinement and patch generation |
| Adviser | `OptionsTypeAdviser` | `adviser` | No | Strategic guidance, search, and memory querying |
| Reflector | `OptionsTypeReflector` | `reflector` | No | Self-evaluation and step verification |
| Searcher | `OptionsTypeSearcher` | `searcher` | Yes (Search only) | Information discovery and external search |
| Enricher | `OptionsTypeEnricher` | `enricher` | Yes (Memory/Search) | Context enrichment and knowledge retrieval |
| Coder | `OptionsTypeCoder` | `coder` | Yes | Source code generation, diff editing, file ops |
| Installer | `OptionsTypeInstaller` | `installer` | Yes (Terminal only) | Package installation and environment setup |
| Pentester | `OptionsTypePentester` | `pentester` | Yes (All tools) | Vulnerability scanning and exploit execution |

Sources: [backend/pkg/providers/pconfig/config.go:141-182](), [backend/pkg/providers/qwen/config.yml:12-136]()

---

## Reasoning Effort Levels & Token Parameters

Advanced models (such as GPT-6, GPT-5.6, Qwen 3.8, and GLM-5.3) support extended reasoning modes and configurable effort thresholds. The configuration system maps reasoning support via `ModelReasoningInfo` and `ModelReasoningMode` [backend/pkg/providers/pconfig/config.go:186-211]().

### Reasoning Modes and Effort Mapping

- **`ModelReasoningNone` (`""`)**: Standard generation without extended thinking.
- **`ModelReasoningBudget` (`"budget"`)**: Token-budget-constrained thinking (older Claude models).
- **`ModelReasoningAdaptive` (`"adaptive"`)**: Flexible dynamic reasoning allocation.
- **`ModelReasoningAdaptiveOnly` (`"adaptive-only"`)**: Strict adaptive reasoning required by frontier models (e.g., Claude Opus 4.7/4.8, Qwen 3.8-2.4T).

Reasoning effort levels (`low`, `medium`, `high`, `xhigh`, `max`) control the depth of internal model chains before final output emission.

Sources: [backend/pkg/providers/pconfig/config.go:186-211](), [backend/pkg/providers/qwen/models.yml:7-20](), [backend/pkg/providers/openai/models.yml:2-14]()

---

## Pricing, Token & Call Usage Tracking

Usage and cost computation are managed by the `CallUsage` struct, which records input tokens, output tokens, cache read/write metrics, and computed upstream costs [backend/pkg/providers/pconfig/config.go:19-26]().

### Call Usage Data Flow

The following diagram illustrates how raw response metadata from LLM providers is processed, merged, and evaluated against price info to calculate granular execution costs:

```mermaid
graph TD
    subgraph "Raw Provider Metadata"
        RawMap["map[string]any<br/>(PromptTokens, CompletionTokens, CacheReadInputTokens)"]
    end

    subgraph "Code Entity Space [backend/pkg/providers/pconfig/config.go]"
        NewUsage["NewCallUsage(info map[string]any)<br/>Calls getInt64() & getFloat64()"]
        CallStruct["CallUsage Struct<br/>- Input: int64<br/>- Output: int64<br/>- CacheRead: int64<br/>- CostInput: float64"]
        PriceInfoObj["PriceInfo Struct<br/>- Input: float<br/>- Output: float<br/>- CacheRead: float"]
        UpdateCostFn["CallUsage.UpdateCost(price *PriceInfo)<br/>Computes uncachedTokens & cache costs"]
    end

    RawMap --> NewUsage --> CallStruct
    CallStruct --> UpdateCostFn
    PriceInfoObj --> UpdateCostFn
```
*Figure 5.3.2: Call usage ingestion and cost calculation data flow in `CallUsage`.*

### `CallUsage` Cost Calculation Logic
When updating costs (`UpdateCost`), if the upstream provider (such as OpenRouter) has not pre-calculated the expense, PentAGI applies cached vs. uncached token pricing rates per million tokens [backend/pkg/providers/pconfig/config.go:101-125]():

```go
func (c *CallUsage) UpdateCost(price *PriceInfo) {
	if price == nil {
		return
	}
	if c.CostInput != 0.0 || c.CostOutput != 0.0 {
		return
	}
	if price.CacheRead == 0.0 && price.CacheWrite == 0.0 {
		c.CostInput = float64(c.Input) * price.Input / 1e6
		c.CostOutput = float64(c.Output) * price.Output / 1e6
		return
	}
	uncachedTokens := max(float64(c.Input-c.CacheRead), 0.0)
	cacheReadCost := float64(c.CacheRead) * price.CacheRead / 1e6
	cacheWriteCost := float64(c.CacheWrite) * price.CacheWrite / 1e6

	c.CostInput = uncachedTokens*price.Input/1e6 + cacheReadCost + cacheWriteCost
	c.CostOutput = float64(c.Output) * price.Output / 1e6
}
```

Sources: [backend/pkg/providers/pconfig/config.go:19-125](), [backend/pkg/providers/pconfig/config_test.go:105-141]()

---

## Provider Matrices & Testing Integration

Provider configurations are verified via the testing command-line utility `ctester` (`backend/cmd/ctester/main.go`). The testing harness executes comprehensive test suites across all 13 agent types to validate tool dispatching, structured JSON output, memory retrieval, and penetration testing workflows [backend/cmd/ctester/main.go:85-125]().

Sample execution results generated by `ctester` record per-agent success rates and latencies:

| Agent Type | Assigned Model | Thinking Enabled | Success Rate | Average Latency |
|------------|----------------|------------------|--------------|-----------------|
| `simple` | `qwen3.6-flash` | `true` | 25/25 (100%) | 4.036s |
| `primary_agent` | `deepseek-v4.1-flash` | `true` | 25/25 (100%) | 0.445s |
| `generator` | `deepseek-v4-pro` | `true` | 25/25 (100%) | 4.895s |
| `pentester` | `deepseek-v4.1-flash` | `true` | 25/25 (100%) | 0.528s |

Sources: [backend/cmd/ctester/main.go:38-135](), [examples/tests/qwen-report.md:7-22]()

---

# Page: Provider Testing & Validation

# Provider Testing & Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/configs/opencode.provider.yml](examples/configs/opencode.provider.yml)
- [examples/configs/vllm-qwen3.6-35b-a3b-fp8-no-think.provider.yml](examples/configs/vllm-qwen3.6-35b-a3b-fp8-no-think.provider.yml)
- [examples/configs/vllm-qwen3.6-35b-a3b-fp8.provider.yml](examples/configs/vllm-qwen3.6-35b-a3b-fp8.provider.yml)
- [examples/configs/vllm-qwen3.8-27b-fp8-no-think.provider.yml](examples/configs/vllm-qwen3.8-27b-fp8-no-think.provider.yml)
- [examples/configs/vllm-qwen3.8-27b-fp8.provider.yml](examples/configs/vllm-qwen3.8-27b-fp8.provider.yml)
- [examples/configs/xai.provider.yml](examples/configs/xai.provider.yml)
- [examples/tests/opencode-report.md](examples/tests/opencode-report.md)
- [examples/tests/vllm-qwen3.8-27b-fp8.report.md](examples/tests/vllm-qwen3.8-27b-fp8.report.md)
- [examples/tests/xai-report.md](examples/tests/xai-report.md)

</details>



## Purpose and Scope

The provider testing framework validates LLM provider configurations by executing standardized test suites against each agent type. This ensures that provider configurations (models, parameters, reasoning settings) function correctly before being used in production workflows. The system evaluates both individual agents and entire provider configurations, measuring success rates, latency, and functional correctness.

The core validation tool is `ctester` [backend/cmd/ctester/main.go:34](), a standalone CLI utility that interacts with the `tester` package [backend/cmd/ctester/main.go:109]() to benchmark providers against real-world scenarios. The platform also includes `etester` [backend/cmd/etester/main.go:30]() for validating embedding providers and vector store connectivity.

Sources: [backend/cmd/ctester/main.go:34-109](), [backend/cmd/etester/main.go:30]()

---

## Testing Architecture

The provider testing system operates through the `tester.TestProvider` engine [backend/cmd/ctester/main.go:109](). While the `ProviderController` manages testing via the web UI, `ctester` provides a direct interface for developers and automated benchmarks.

### Testing Flow

The diagram below bridges the natural language request for a test to the internal code entities that handle the execution, specifically focusing on the `ctester` CLI utility and the provider factory logic.

```mermaid
graph TB
    subgraph "CLI Entry Point [backend/cmd/ctester/main.go]"
        MAIN["main() [Line 34]"]
        CP["createProvider() [Line 126]"]
        WR["WriteReportToFile() [Line 118]"]
    end

    subgraph "Provider Factory [backend/cmd/ctester/main.go]"
        OAI["openai.New() [Line 143]"]
        ANT["anthropic.New() [Line 153]"]
        GEM["gemini.New() [Line 163]"]
        DS["deepseek.New() [Line 196]"]
        MM["minimax.New() [Line 222]"]
        CUST["custom.New() [Line 133]"]
    end

    subgraph "Test Runner [backend/pkg/providers/tester/]"
        TR["TestProvider()"]
        REG["TestRegistry"]
    end

    subgraph "Test Data [pkg/providers/tester/testdata/]"
        BASIC["TestGroupBasic [Line 87]"]
        ADV["TestGroupAdvanced [Line 88]"]
        JSON["TestGroupJSON [Line 89]"]
        KNOW["TestGroupKnowledge [Line 90]"]
    end

    MAIN -->|"1. Init"| CP
    CP --> OAI & ANT & GEM & DS & MM & CUST
    MAIN -->|"2. Execute"| TR
    TR -->|"Load"| REG
    REG -->|"Fetch"| BASIC & ADV & JSON & KNOW
    TR -->|"3. Results"| MAIN
    MAIN -->|"4. Export"| WR
```

**Diagram: ctester CLI Testing Flow and Code Entities**

Sources: [backend/cmd/ctester/main.go:34-124](), [backend/cmd/ctester/main.go:126-235]()

### Key Components

| Component | File/Line | Purpose |
|-----------|-----------|---------|
| `ctester` CLI | [backend/cmd/ctester/main.go:34]() | Command-line tool for running provider benchmarks. |
| `etester` CLI | [backend/cmd/etester/main.go:30]() | Command-line tool for testing embedding providers and `pgvector` storage. |
| `tester.TestProvider` | [backend/cmd/ctester/main.go:109]() | The core engine that executes LLM prompts and validates responses. |
| `testdata.TestGroup` | [backend/cmd/ctester/main.go:86-91]() | Enumeration of test categories (Basic, Advanced, JSON, Knowledge). |
| `createProvider` | [backend/cmd/ctester/main.go:126-235]() | Factory function that instantiates the target provider for testing. |

Sources: [backend/cmd/ctester/main.go:34-235](), [backend/cmd/etester/main.go:30]()

---

## Test Organization & Groups

Tests are organized into logical groups to target specific LLM capabilities. These groups can be selected via the `-groups` flag in `ctester` [backend/cmd/ctester/main.go:42]().

### Standard Test Groups

| Group | Constant | Purpose |
|-------|----------|---------|
| **Basic** | `testdata.TestGroupBasic` | Fundamental LLM operations: text transformation, simple math, and streaming [examples/tests/opencode-report.md:30](). |
| **Advanced** | `testdata.TestGroupAdvanced` | Complex reasoning, multi-step logic, and tool use capabilities [examples/tests/opencode-report.md:43](). |
| **JSON** | `testdata.TestGroupJSON` | Validates strict JSON output format and schema adherence [examples/tests/opencode-report.md:72](). |
| **Knowledge** | `testdata.TestGroupKnowledge` | Tests retrieval-augmented generation (RAG) and memory consistency [backend/cmd/ctester/main.go:90](). |

Sources: [backend/cmd/ctester/main.go:86-91](), [examples/tests/opencode-report.md:30-89]()

---

## Performance Benchmarking & Reports

The system generates detailed markdown reports summarizing provider performance across all agent types. These reports include success rates and average latency benchmarks for diverse model ecosystems such as OpenCode APIs, vLLM-hosted Qwen models, and xAI Grok deployments.

### Success Rates & Latency Benchmarks
Representative benchmark runs indicate high reliability across different reasoning-capable models:
- **OpenCode Ecosystem (DeepSeek / MiniMo / Qwen)**: Achieves 294/295 (99.66%) success with an average latency of 2.603s [examples/tests/opencode-report.md:23-24]().
- **vLLM Qwen 3.8B/27B FP8**: Achieves 293/295 (99.32%) success with an average latency of 2.145s [examples/tests/vllm-qwen3.8-27b-fp8.report.md:23-24]().
- **xAI Grok Ecosystem**: Achieves 290/290 (100.00%) success with an average latency of 1.205s [examples/tests/xai-report.md:23-24]().

### Benchmark Result Entity Model

```mermaid
classDiagram
    class AgentResult {
        +string Agent
        +string Model
        +bool Reasoning
        +string SuccessRate
        +string AvgLatency
        +List~TestCase~ DetailedResults
    }
    class TestCase {
        +string Name
        +string Result
        +string Latency
        +string Error
    }
    AgentResult "1" -- "*" TestCase : contains
```

**Diagram: Benchmarking Data Entities as seen in Reports**

Sources: [examples/tests/opencode-report.md:7-24](), [examples/tests/vllm-qwen3.8-27b-fp8.report.md:7-24](), [examples/tests/xai-report.md:7-24]()

---

## Example Provider Configurations & Pricing Schema

Provider configurations define model assignments, token limits, and pricing structures per 1M tokens. They can be configured for managed commercial APIs or local vLLM runtimes.

### OpenCode / Commercial API Configuration
Configurations specify per-agent models and advanced parameters such as `reasoning.effort` and `extra_body` thinking payloads [examples/configs/opencode.provider.yml:18-200]():
```yaml
primary_agent:
  model: deepseek-v4-pro
  n: 1
  max_tokens: 16384
  reasoning:
    effort: high
  extra_body:
    thinking:
      type: enabled
  price:
    input: 0.435
    output: 0.87
    cache_read: 0.003625
```

### Local vLLM Inference Configuration
For local vLLM deployments (e.g., Qwen 3.6/3.8 FP8), sampling parameters and chat template arguments are explicitly adjusted to enable or disable reasoning modes [examples/configs/vllm-qwen3.6-35b-a3b-fp8.provider.yml:17-30]():
```yaml
simple:
  model: "Qwen/Qwen3.6-35B-A3B-FP8"
  temperature: 0.7
  top_k: 20
  top_p: 0.8
  min_p: 0.0
  presence_penalty: 1.5
  repetition_penalty: 1.0
  n: 1
  max_tokens: 32768
  extra_body:
    chat_template_kwargs:
      enable_thinking: false
```

Sources: [examples/configs/opencode.provider.yml:18-200](), [examples/configs/vllm-qwen3.6-35b-a3b-fp8.provider.yml:17-45]()

---

## Execution Parameters

`ctester` allows tuning the test execution environment via CLI flags:
- `-workers`: Controls concurrency (default 4) [backend/cmd/ctester/main.go:43]().
- `-agents`: Comma-separated list of specific agents to test (e.g., `coder,pentester`) [backend/cmd/ctester/main.go:41]().
- `-report`: Path to write a detailed Markdown report [backend/cmd/ctester/main.go:40]().
- `-verbose`: Enables detailed logging of the raw LLM cycle [backend/cmd/ctester/main.go:44]().

### Custom Test Registries
For specialized environments, `ctester` supports loading external test definitions via the `-tests` flag:
```go
if *testsPath != "" {
    registry, err := loadCustomTests(*testsPath)
    testOptions = append(testOptions, tester.WithCustomRegistry(registry))
}
```

Sources: [backend/cmd/ctester/main.go:40-44](), [backend/cmd/ctester/main.go:95-101]()

---

## Integration with Provider System

### Provider Initialization
The `createProvider` function [backend/cmd/ctester/main.go:126]() uses the same logic as the main application to ensure test fidelity. It loads default configurations for each type:
- **Anthropic**: Uses `anthropic.DefaultProviderConfig()` [backend/cmd/ctester/main.go:149]().
- **DeepSeek**: Uses `deepseek.DefaultProviderConfig()` [backend/cmd/ctester/main.go:192]().
- **MiniMax**: Uses `minimax.DefaultProviderConfig()` [backend/cmd/ctester/main.go:218]().
- **Ollama**: Uses `ollama.DefaultProviderConfig(cfg)` [backend/cmd/ctester/main.go:182]().

### Reasoning & Adaptive Thinking Validation
The testing framework validates complex reasoning logic defined in `pconfig`. For instance, it verifies if a model correctly uses adaptive thinking modes [backend/pkg/providers/pconfig/config_test.go:17](). Tests check if `adaptive-only` models correctly force adaptive mode even when an agent specifies `budget` [backend/pkg/providers/pconfig/config_test.go:30]().

Sources: [backend/cmd/ctester/main.go:126-235](), [backend/pkg/providers/pconfig/config_test.go:17-55]()

---

# Page: Chain Summarization System

# Chain Summarization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/pkg/cast/chain_ast.go](backend/pkg/cast/chain_ast.go)
- [backend/pkg/cast/chain_ast_test.go](backend/pkg/cast/chain_ast_test.go)
- [backend/pkg/controller/context.go](backend/pkg/controller/context.go)
- [backend/pkg/providers/helpers.go](backend/pkg/providers/helpers.go)
- [backend/pkg/providers/helpers_test.go](backend/pkg/providers/helpers_test.go)
- [backend/pkg/providers/performer.go](backend/pkg/providers/performer.go)
- [backend/pkg/providers/providers.go](backend/pkg/providers/providers.go)

</details>



## Purpose and Scope
The Chain Summarization System manages conversation context growth in LLM message chains by selectively reducing older messages while preserving critical information. This system prevents token limit violations and maintains conversation coherence across extended agent interactions. It operates by transforming linear message lists into a structured Abstract Syntax Tree (`ChainAST`) before applying reduction strategies based on byte size and semantic importance.

## Overview
As AI agents execute tasks and interact with tools, message chains grow continuously. The Chain Summarization System addresses this by:
- **Converting chains to structured AST representation** for intelligent processing [backend/pkg/csum/chain_summary.go:119-122]().
- **Applying multiple summarization strategies** (Section, QA, BodyPair) to reduce size while preserving recent context [backend/pkg/csum/chain_summary.go:124-156]().
- **Maintaining conversation flow** so agents retain necessary context for tool use and reasoning [backend/pkg/csum/chain_summary.go:212-222]().
- **Automatic trigger management** via size thresholds defined in provider helpers [backend/pkg/providers/helpers.go:32-35]().

### System Flow Diagram
```mermaid
flowchart TD
    Input["Input Chain<br/>(llms.MessageContent[])"] --> AST["Convert to ChainAST<br/>cast.NewChainAST()"]
    AST --> Section["summarizeSections()<br/>Flatten old turns"]
    Section --> LastSec["summarizeLastSection()<br/>Rotate active context"]
    LastSec --> QA["summarizeQAPairs()<br/>Condense Q&A pairs"]
    QA --> Rebuild["ast.Messages()<br/>Reconstruct Chain"]
    Rebuild --> Output["Optimized Chain"]
    
    Section -.-> GenSum["GenerateSummary()<br/>LLM Call via SummarizeHandler"]
    LastSec -.-> GenSum
    QA -.-> GenSum
```
Sources: [backend/pkg/csum/chain_summary.go:107-156](), [backend/pkg/csum/chain_summary.go:160-222]()

## ChainAST Structure
The Chain Abstract Syntax Tree (`ChainAST`), implemented in the `cast` package, represents message chains as structured sections. This allows the system to distinguish between system instructions, user requests, and agent tool interactions.

### AST Components
| Component | Code Entity | Role |
|-----------|-------------|------|
| **ChainAST** | `struct ChainAST` | Root container for all sections [backend/pkg/cast/chain_ast.go:40-42]() |
| **Section** | `struct ChainSection` | A turn starting with a header (System/Human) and its subsequent AI/Tool responses [backend/pkg/cast/chain_ast.go:46-50]() |
| **Header** | `struct Header` | Contains the initiating `SystemMessage` or `HumanMessage` [backend/pkg/cast/chain_ast.go:54-58]() |
| **BodyPair** | `struct BodyPair` | A pair of `AIMessage` and its corresponding `ToolMessages`. Categorized as `RequestResponse`, `Completion`, or `Summarization` [backend/pkg/cast/chain_ast.go:61-66](), [backend/pkg/cast/chain_ast.go:30-37]() |

### Code Entity Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        Conversation["Conversation History"]
        Exchange["User-Agent Exchange"]
        ToolStep["Tool Execution Step"]
    end

    subgraph "Code Entity Space (backend/pkg/cast/chain_ast.go)"
        ChainAST["ChainAST"]
        Section["ChainSection"]
        BodyPair["BodyPair"]
        Header["Header"]
    end

    Conversation --> ChainAST
    Exchange --> Section
    ToolStep --> BodyPair
    
    ChainAST --> Section
    Section --> Header
    Section --> BodyPair
```
Sources: [backend/pkg/cast/chain_ast.go:40-66]()

## Summarization Strategies
The system, managed by the `Summarizer` interface, applies strategies sequentially to prune the AST. The `Summarizer` is initialized within the `ProviderController` using configuration parameters like `PreserveLast`, `UseQA`, and various byte limits [backend/pkg/providers/providers.go:219-239]().

### Section Summarization (`summarizeSections`)
Ensures that all sections except the last $N$ consist of a header and a single condensed body pair. It flattens multiple tool interactions into a single summary string using the `GenerateSummary` function [backend/pkg/csum/chain_summary.go:160-222]().

### QA Pair Summarization (`summarizeQAPairs`)
Focuses on question-answer sections. It identifies contiguous turns and summarizes them into a brief Q&A format, significantly reducing the overhead of long research tasks [backend/pkg/csum/chain_summary.go:148-153]().

### Size Management Thresholds
The system uses specific byte-size limits to determine when to truncate or summarize:
- `lastSecBytesAfterRestore`: 16 KB for the last section [backend/pkg/providers/helpers.go:32]().
- `maxQABytesAfterRestore`: 20 KB for QA sections [backend/pkg/providers/helpers.go:34]().
- `maxBPBytesAfterRestore`: 8 KB for individual body pairs [backend/pkg/providers/helpers.go:33]().

Sources: [backend/pkg/csum/chain_summary.go:124-156](), [backend/pkg/providers/helpers.go:28-41](), [backend/pkg/providers/providers.go:219-239]()

## Implementation Details

### Parsing and Consistency
The `NewChainAST` constructor includes a `force` parameter. When enabled, the parser attempts to fix inconsistencies in the message chain, such as tool calls without responses, by inserting `FallbackResponseContent` ("the call was not handled, please try again") [backend/pkg/cast/chain_ast.go:15-20](), [backend/pkg/cast/chain_ast.go:104-129](). It also handles unmatched tool responses by creating dummy requests [backend/pkg/cast/chain_ast.go:131-156]().

### Summarizer Cache
To avoid redundant LLM calls for identical context states, the `ProviderController` implements a fixed-size LRU cache (`summarizerCacheMaxSize = 100`) for summarizer results [backend/pkg/providers/providers.go:38-47]().

### Summarizer Handler
The `SummarizeHandler` interface allows the `csum` package to call back into the LLM provider to generate summaries without creating a circular dependency between `pkg/providers` and `pkg/csum` [backend/pkg/csum/chain_summary.go:67-71]().

```mermaid
sequenceDiagram
    participant P as flowProvider
    participant S as Summarizer
    participant AST as ChainAST
    participant LLM as LLM Provider

    P->>S: SummarizeChain(chain)
    S->>AST: NewChainAST(chain, true)
    S->>P: handler.GenerateSummary(messages)
    P->>LLM: Call OptionsTypeSimple
    LLM-->>P: Summary Text
    P-->>S: Summary Text
    S->>AST: Replace BodyPairs with Summary
    S-->>P: Reduced llms.MessageContent[]
```
Sources: [backend/pkg/csum/chain_summary.go:107-112](), [backend/pkg/providers/performer.go:55-56](), [backend/pkg/providers/providers.go:44-47]()

## Context Window Management
The system integrates directly into the `performAgentChain` loop to manage the context window during long-running tasks:
1. **Iteration Limits:** Agents are limited to a maximum number of turns (100 for primary agents, 20 for limited agents) to prevent infinite loops [backend/pkg/providers/performer.go:33-34](). These limits are configurable via `maxGACallsLimit` and `maxLACallsLimit` [backend/pkg/providers/performer.go:90-104]().
2. **Graceful Termination:** As the limit approaches (within `maxAgentShutdownIterations`), the system warns the agent and invokes the "reflector" pattern for finalization [backend/pkg/providers/performer.go:114-127]().
3. **Persistence:** Summarized chains are updated in the database via `updateMsgChain`, ensuring that if a task is paused and resumed, it starts with the optimized context [backend/pkg/providers/performer.go:181-184]().

Sources: [backend/pkg/providers/performer.go:28-38](), [backend/pkg/providers/performer.go:90-139](), [backend/pkg/providers/performer.go:181-184]()

---

# Page: Flow & Task Management

# Flow & Trust / Flow & Task Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/cmd/installer/processor/docker.go](backend/cmd/installer/processor/docker.go)
- [backend/cmd/installer/wizard/models/docker_form.go](backend/cmd/installer/wizard/models/docker_form.go)
- [backend/docs/docker.md](backend/docs/docker.md)
- [backend/docs/flow_execution.md](backend/docs/flow_execution.md)
- [backend/pkg/controller/assistant.go](backend/pkg/controller/assistant.go)
- [backend/pkg/controller/flow.go](backend/pkg/controller/flow.go)
- [backend/pkg/docker/client.go](backend/pkg/docker/client.go)
- [backend/pkg/docker/client_test.go](backend/pkg/docker/client_test.go)
- [backend/pkg/tools/terminal.go](backend/pkg/tools/terminal.go)
- [backend/pkg/tools/terminal_test.go](backend/pkg/tools/terminal_test.go)
- [backend/pkg/tools/tools.go](backend/pkg/tools/tools.go)
- [examples/guides/vllm-qwen35-27b-fp8.md](examples/guides/vllm-qwen35-27b-fp8.md)
- [examples/proposals/evidence_chain.md](examples/proposals/evidence_chain.md)
- [examples/proposals/osint-integration-scenarios.md](examples/proposals/osint-integration-scenarios.md)

</details>



This document explains how PentAGI orchestrates penetration testing workflows through a hierarchical task decomposition system. The system breaks down high-level penetration testing goals (Flows) into executable work units (Tasks and Subtasks), managing their lifecycle through specialized AI agents and workers.

For information about:
- Individual agent implementations (Pentester, Coder, Searcher, etc.), see [AI Agent System](#7)
- Tool execution and handler architecture, see [Tools Framework](#8)
- LLM provider abstraction, see [LLM Provider System](#5)
- Database schema details, see [Data Model & Database Schema](#2.2)

---

## Task Hierarchy Overview

PentAGI organizes work into a three-level hierarchy: **Flows** contain **Tasks**, which contain **Subtasks**. Each level represents progressively more granular work units with distinct status lifecycles, coordinated by nesting worker controllers in the backend application.

### Entity Structure & Code Mapping

The following diagram bridges the high-level workflow concepts (Natural Language Space) to the actual database models and Go backend structures (Code Entity Space) defined in the `database` and `controller` packages.

```mermaid
erDiagram
    "database.Flow" ||--o{ "database.Task" : "contains"
    "database.Task" ||--o{ "database.Subtask" : "contains"
    "database.Flow" ||--o{ "database.Msgchain" : "tracks_conversations"
    "database.Flow" ||--o{ "database.Container" : "execution_environment"
    
    "database.Flow" {
        int64 ID PK
        string Status "created|running|waiting|finished|failed"
        string Title
        string Model
        string ModelProviderName
        string Language
        byte_slice Functions
        int64 UserID FK
        string TraceID
    }
    
    "database.Task" {
        int64 ID PK
        string Status
        string Title
        string Input "User original request"
        string Result "Final outcome"
        int64 FlowID FK
    }
    
    "database.Subtask" {
        int64 ID PK
        string Status
        string Title
        string Description
        string Result
        string Context
        int64 TaskID FK
    }
```

**Sources:** [backend/pkg/controller/flow.go:132-142](), [backend/pkg/controller/flow.go:207-216](), [backend/docs/flow_execution.md:7-11]()

### Worker Hierarchy

Execution is managed by a nested set of workers, each responsible for a specific level of the hierarchy:

| Worker Concept | Code Struct / Interface | Responsibility |
|----------------|-------------------------|----------------|
| Flow Worker | `controller.FlowWorker` (`controller.flowWorker`) | Manages the complete lifecycle of a Flow and coordinates Tasks. [backend/docs/flow_execution.md:14-14](), [backend/pkg/controller/flow.go:36-56]() |
| Task Worker | `controller.TaskController` | Executes individual Tasks, manages Subtask generation and refinement. [backend/docs/flow_execution.md:15-15](), [backend/pkg/controller/flow.go:59-59]() |
| Subtask Worker | `controller.SubtaskController` / Agent Loop | Handles execution of specific Subtasks via AI agents. [backend/docs/flow_execution.md:16-16]() |
| Assistant Worker | `controller.AssistantWorker` (`controller.assistantWorker`) | Manages interactive assistant mode; can control the Flow via injected `FlowWorker`. [backend/docs/flow_execution.md:17-17](), [backend/pkg/controller/assistant.go:29-39]() |

**Sources:** [backend/pkg/controller/flow.go:36-56](), [backend/pkg/controller/assistant.go:29-39](), [backend/docs/flow_execution.md:13-18]()

---

## Flow Provider Architecture

The `FlowProvider` interface defines the contract for orchestrating task workflows. It is initialized via the `ProviderController` and combines LLM provider capabilities with task management operations. 

For full technical details on the lifecycle, dependency injection, and service initialization, see [Flow Provider Architecture](#6.1).

### Flow Initialization & Worker Bridge

The following diagram illustrates how natural language flow requests bridge into the `controller.flowWorker` and `providers.FlowProvider` execution loop.

```mermaid
sequenceDiagram
    participant FC as controller.FlowController
    participant FW as controller.flowWorker
    participant DB as database.Querier
    participant FP as providers.FlowProvider
    participant EXEC as tools.FlowToolsExecutor

    FC->>FW: NewFlowWorker()
    FW->>DB: CreateFlow()
    FW->>EXEC: NewFlowToolsExecutor()
    FW->>FP: NewFlowProvider()
    FW->>DB: UpdateFlow() (with Title/Model/Language)
    FW->>FW: Start loop()
```

**Sources:** [backend/pkg/controller/flow.go:125-217](), [backend/pkg/controller/flow.go:35-54]()

---

## Task Generation & Subtask Refinement

Task generation is orchestrated by the **Generator Agent**, which decomposes a task into an ordered list of subtasks (max 15). The **Refiner Agent** later reviews and updates the planned subtask list after each subtask completion. 

For deep technical details on task decomposition, subtask generation, dynamic refinement rules, and patch operations, see [Task Generation & Subtask Refinement](#6.2).

### Refinement Operations
The system supports dynamic refinement through the `patch_flow_subtasks` tool (available to the Assistant) and internal Refiner logic. This allows for:
- **Adding** new subtasks based on discovered vulnerabilities.
- **Removing** redundant steps.
- **Modifying** or **Reordering** the remaining plan.

**Sources:** [backend/docs/flow_execution.md:27-27](), [backend/docs/flow_execution.md:79-79](), [backend/pkg/tools/tools.go:228-228]()

---

## Message Chains & Execution Context

**Message chains** store conversation history between the system and LLM providers. Each chain is associated with a specific agent interaction. The `FlowContext` aggregates components for execution, including the database querier, tool executor, and log providers. 

For information on conversation state management, tool call handling, logging (`msglog`/`aslog`), and context persistence, see [Message Chains & Execution Context](#6.3).

### Context Persistence
The `flowWorker` initializes several specialized log workers to track execution context:
- `FlowMsgLogWorker`: Persists LLM messages. [backend/pkg/controller/flow.go:115-115]()
- `FlowAgentLogWorker`: Tracks agent state changes. [backend/pkg/controller/flow.go:116-116]()
- `FlowTermLogWorker`: Captures terminal command outputs. [backend/pkg/controller/flow.go:118-118]()
- `FlowToolCallLogWorker`: Records tool invocation metadata. [backend/pkg/controller/flow.go:120-120]()

**Sources:** [backend/pkg/controller/flow.go:108-122](), [backend/pkg/controller/flow.go:211-217]()

---

## Template System & Prompts

All prompts are generated using a template system that renders agent-specific instructions with dynamic context. This includes system prompts for agents and user prompts containing task details. 

For details on variable substitution, prompt validation, system vs user prompts, and prompt customization, see [Template System & Prompts](#6.4).

### Prompt Management

The `newUserPrompter` function loads user-defined custom prompts from the database and overlays them onto compiled default templates. This ensures that even if a user hasn't customized a specific agent, the system falls back to a safe default.

```mermaid
graph LR
    subgraph "controller.newUserPrompter"
        DB_P["db.GetUserPrompts()"]
        DEF["templates.LoadDefaultPromptsMap()"]
        MERGE["buildUserPrompter()"]
        PROMPTER["templates.NewFlowPrompter()"]
    end

    DB_P --> MERGE
    DEF --> MERGE
    MERGE --> PROMPTER
```

**Sources:** [backend/pkg/controller/flow.go:203-206](), [backend/docs/flow_execution.md:86-86]()

---

## Execution Results & Reporting

When a subtask or task completes, results are delivered via specific tools:
- **Subtask Results**: Delivered by tools like `maintenance_result`, `code_result`, or `hack_result`. [backend/docs/flow_execution.md:67-69]()
- **Task Reports**: The **Reporter Agent** creates a comprehensive final report for completed tasks. [backend/docs/flow_execution.md:28-28]()
- **Evidence Verification**: A proposed **Cryptographic Evidence Chain** aims to make these reports verifiable against signed tool receipts. [examples/proposals/evidence_chain.md:21-25]()

**Sources:** [backend/docs/flow_execution.md:28-69](), [examples/proposals/evidence_chain.md:21-25]()

---

This document has covered the core orchestration mechanics of PentAGI's flow and task management system. For details on how individual agents execute their work, see [AI Agent System](#7). For information about the specific tools agents can invoke, see [Tools Framework](#8).

---

# Page: Flow Provider Architecture

# Flow Provider Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/cmd/installer/processor/docker.go](backend/cmd/installer/processor/docker.go)
- [backend/cmd/installer/wizard/models/docker_form.go](backend/cmd/installer/wizard/models/docker_form.go)
- [backend/docs/docker.md](backend/docs/docker.md)
- [backend/pkg/controller/assistant.go](backend/pkg/controller/assistant.go)
- [backend/pkg/controller/flow.go](backend/pkg/controller/flow.go)
- [backend/pkg/controller/flows.go](backend/pkg/controller/flows.go)
- [backend/pkg/controller/flows_test.go](backend/pkg/controller/flows_test.go)
- [backend/pkg/database/assistants.sql.go](backend/pkg/database/assistants.sql.go)
- [backend/pkg/database/flows.sql.go](backend/pkg/database/flows.sql.go)
- [backend/pkg/database/providers.sql.go](backend/pkg/database/providers.sql.go)
- [backend/pkg/docker/client.go](backend/pkg/docker/client.go)
- [backend/pkg/docker/client_test.go](backend/pkg/docker/client_test.go)
- [backend/pkg/providers/provider.go](backend/pkg/providers/provider.go)
- [backend/pkg/providers/provider_test.go](backend/pkg/providers/provider_test.go)
- [backend/pkg/providers/tester/mock/provider.go](backend/pkg/providers/tester/mock/provider.go)
- [backend/pkg/tools/terminal.go](backend/pkg/tools/terminal.go)
- [backend/pkg/tools/terminal_test.go](backend/pkg/tools/terminal_test.go)
- [backend/pkg/tools/tools.go](backend/pkg/tools/tools.go)
- [backend/sqlc/models/flows.sql](backend/sqlc/models/flows.sql)

</details>



## Purpose and Scope

This document details the **FlowProvider** and **FlowWorker** architectures, which serve as the primary orchestration and lifecycle management layer for autonomous penetration testing workflows in PentAGI. The architecture coordinates task decomposition, plan refinement, multi-agent execution, tool invocation, and state persistence. It bridges high-level concurrency control in `flowController` / `flowWorker` (`[backend/pkg/controller/flow.go:36-56]()`, `[backend/pkg/controller/flows.go:29-64]()`) with the underlying LLM provider inference and tool execution logic in `flowProvider` (`[backend/pkg/providers/provider.go:77-111]()`).

Sources: `[backend/pkg/controller/flow.go:36-56]`, `[backend/pkg/controller/flows.go:29-64]`, `[backend/pkg/providers/provider.go:77-111]()`

---

## FlowWorker and FlowProvider Interfaces

The orchestration tier relies on two core contracts: `FlowWorker` (managing goroutines, concurrency primitives, input channels, and assistant workers) and `FlowProvider` (managing LLM calls, task generation, agent chain preparation, and prompt templates).

```mermaid
graph TB
    subgraph "Code Entity Space: Controller & Provider Interfaces"
        FC["FlowController<br/>[backend/pkg/controller/flows.go]"]
        FW["FlowWorker<br/>[backend/pkg/controller/flow.go]"]
        FP["FlowProvider<br/>[backend/pkg/providers/provider.go]"]
        AW["AssistantWorker<br/>[backend/pkg/controller/assistant.go]"]
        
        FC -->|"spawns/manages"| FW
        FW -->|"delegates assistants"| AW
        FW -->|"drives orchestration via"| FP
    end
```

### Core Interface Definitions

| Interface | File:Line Range | Primary Responsibility |
|-----------|-----------------|------------------------|
| `FlowWorker` | `[backend/pkg/controller/flow.go:36-56]()` | Manages flow lifecycle, background tasks, assistant workers, input queues, and status transitions. |
| `FlowProvider` | `[backend/pkg/providers/provider.go:77-111]()` | Encapsulates LLM provider bindings, subtask decomposition, agent chain management, and prompt handling. |
| `AssistantWorker` | `[backend/pkg/controller/assistant.go:29-39]()` | Manages individual interactive assistant sessions within a flow. |

Sources: `[backend/pkg/controller/flow.go:36-56]`, `[backend/pkg/controller/assistant.go:29-39]`, `[backend/pkg/providers/provider.go:77-111]()`

---

## Internal Implementation Structures (`flowWorker` & `flowProvider`)

The concrete structures implement thread-safe coordination, mutex protection, and provider failover/swapping.

```mermaid
classDiagram
    class flowWorker {
        -TaskController tc
        -sync.WaitGroup wg
        -config.Config cfg
        -map[int64]AssistantWorker aws
        -sync.Mutex awsMX
        -context.Context ctx
        -context.CancelFunc cancel
        -chan flowInput input
        -FlowContext flowCtx
        -docker.DockerClient docker
        -logrus.Entry logger
        +GetFlowID() int64
        +PutInput(...)
        +Finish()
        +Stop()
    }

    class flowProvider {
        -database.Querier db
        -sync.RWMutex mx
        -config.Config cfg
        -embeddings.Embedder embedder
        -graphiti.Client graphitiClient
        -int64 flowID
        -atomic.Int64 callCounter
        -string image
        -string title
        -templates.Prompter prompter
        -tools.FlowToolsExecutor executor
        -provider.Provider Provider
        +SetProvider(...)
        +GenerateSubtasks(...)
        +PerformAgentChain(...)
    }

    flowWorker --> flowProvider : orchestrates
```

### Key Struct Fields

| Struct | Field | File:Line | Description |
|--------|-------|-----------|-------------|
| `flowWorker` | `input` | `[backend/pkg/controller/flow.go:75-75]()` | Buffered channel receiving asynchronous flow inputs. |
| `flowWorker` | `aws` | `[backend/pkg/controller/flow.go:62-62]()` | Map of active `AssistantWorker` instances keyed by assistant ID. |
| `flowProvider` | `embedder` | `[backend/pkg/providers/provider.go:142-142]()` | Embedder instance for vector store search and memory. |
| `flowProvider` | `executor` | `[backend/pkg/providers/provider.go:158-158]()` | `tools.FlowToolsExecutor` managing containerized tool execution. |

Sources: `[backend/pkg/controller/flow.go:58-79]`, `[backend/pkg/providers/provider.go:136-172]()`

---

## Service Initialization and Dependency Injection

Flow creation and worker bootstrapping are coordinated via `flowController` (`[backend/pkg/controller/flows.go:127-145]()`). When a flow is created, `reserveFlow` persists initial DB records, and `buildFlowWorker` initializes runtime contexts, logging providers, and tracing.

```mermaid
sequenceDiagram
    participant API as "GraphQL Resolver<br/>[backend/pkg/graph/schema.resolvers.go]"
    participant FC as "flowController<br/>[backend/pkg/controller/flows.go]"
    participant FW as "reserveFlow / buildFlowWorker<br/>[backend/pkg/controller/flow.go]"
    participant PC as "ProviderController<br/>[backend/pkg/providers/provider.go]"
    participant FP as "flowProvider<br/>[backend/pkg/providers/provider.go]"

    API->>FC: "CreateFlow(userID, input, prvname...)"
    FC->>FW: "reserveFlow(ctx, newFlowWorkerCtx)"
    FW->>FW: "buildFlowWorker(ctx, flow, fwc, commit)"
    FW->>PC: "GetProvider(ctx, prvname, uid)"
    FW->>FP: "SetAgentLogProvider(alc) & SetMsgLogProvider(mlc)"
    FC->>FC: "Register worker in fc.flows map"
    FC-->>API: "Return FlowID / FlowWorker"
```

### Dependency Injection Parameters (`newFlowWorkerCtx`)

The `newFlowWorkerCtx` struct encapsulates all services required by a flow worker:
- `db`: `database.Querier` for SQL queries (`[backend/pkg/controller/flow.go:94-94]()`).
- `cfg`: System configuration `config.Config` (`[backend/pkg/controller/flow.go:95-95]()`).
- `docker`: `docker.DockerClient` for sandbox management (`[backend/pkg/controller/flow.go:96-96]()`).
- `provs`: `providers.ProviderController` for model resolution (`[backend/pkg/controller/flow.go:97-97]()`).
- `subs`: `subscriptions.SubscriptionsController` for real-time GraphQL events (`[backend/pkg/controller/flow.go:98-98]()`).

Sources: `[backend/pkg/controller/flow.go:81-112]`, `[backend/pkg/controller/flows.go:127-172]()`

---

## Flow Lifecycle Management

The `flowController` manages worker lifecycles in an active in-memory registry map guarded by mutexes and entry locks (`[backend/pkg/controller/flows.go:87-100]()`).

| Lifecycle Event | Controller Function | Description |
|-----------------|---------------------|-------------|
| **Creation** | `CreateFlow` | Reserves flow in database, builds worker, starts background execution loop (`[backend/pkg/controller/flows.go:29-38]()`). |
| **Loading** | `LoadFlows` | Restores non-terminated flows from database upon application startup (`[backend/pkg/controller/flows.go:50-50]()`). |
| **Stopping** | `StopFlow` | Gracefully cancels worker context, halts agent execution loops (`[backend/pkg/controller/flows.go:53-53]()`). |
| **Finishing** | `FinishFlow` | Finalizes tasks, cleans up container resources, unregisters from memory map (`[backend/pkg/controller/flows.go:54-54]()`). |
| **Provider Swapping**| `SetProvider` | Hot-swaps the underlying LLM provider while preserving message chain and conversation state (`[backend/pkg/providers/provider.go:199-210]()`). |

Sources: `[backend/pkg/controller/flows.go:29-64]`, `[backend/pkg/providers/provider.go:199-210]()`

---

## Summary of Data Flow

1. **Invocation**: A GraphQL mutation invokes `flowController.CreateFlow` (`[backend/pkg/controller/flows.go:29-38]()`).
2. **Reservation**: `reserveFlow` inserts a row into the database (`[backend/pkg/controller/flow.go:142-170]()`).
3. **Instantiation**: `buildFlowWorker` configures loggers, tracing, and initializes the `flowProvider` (`[backend/pkg/controller/flow.go:172-210]()`).
4. **Execution**: Agents analyze tasks, invoke tools via `tools.FlowToolsExecutor` (`[backend/pkg/tools/tools.go:166-192]()`), and stream real-time events via `subscriptions.SubscriptionsController` (`[backend/pkg/controller/flow.go:98-98]()`).

Sources: `[backend/pkg/controller/flow.go:142-210]`, `[backend/pkg/controller/flows.go:29-38]`, `[backend/pkg/tools/tools.go:166-192]()`

---

# Page: Task Generation & Subtask Refinement

# Task Generation & Subtask Refinement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/docs/flow_execution.md](backend/docs/flow_execution.md)
- [backend/pkg/providers/assistant.go](backend/pkg/providers/assistant.go)
- [backend/pkg/providers/handlers.go](backend/pkg/providers/handlers.go)
- [backend/pkg/templates/prompts/assistant.tmpl](backend/pkg/templates/prompts/assistant.tmpl)
- [backend/pkg/templates/prompts/searcher.tmpl](backend/pkg/templates/prompts/searcher.tmpl)
- [backend/pkg/templates/templates.go](backend/pkg/templates/templates.go)
- [backend/pkg/templates/validator/testdata.go](backend/pkg/templates/validator/testdata.go)
- [backend/pkg/tools/flow_manager.go](backend/pkg/tools/flow_manager.go)
- [backend/pkg/tools/flow_manager_test.go](backend/pkg/tools/flow_manager_test.go)
- [examples/guides/vllm-qwen35-27b-fp8.md](examples/guides/vllm-qwen35-27b-fp8.md)
- [examples/proposals/evidence_chain.md](examples/proposals/evidence_chain.md)
- [examples/proposals/osint-integration-scenarios.md](examples/proposals/osint-integration-scenarios.md)

</details>



This document describes how PentAGI decomposes user requests into executable tasks and subtasks, and dynamically refines the execution plan based on runtime findings. This system enables the AI agents to adapt their approach as they discover new information during task execution.

For information about the overall Flow Provider architecture, see **6.1 Flow Provider Architecture**. For details on message chain execution, see **6.3 Message Chains & Execution Context**. For prompt template rendering, see **6.4 Template System & Prompts**.

Sources: [backend/docs/flow_execution.md:1-38]()

## Overview

The task generation and refinement system operates in three phases:

1.  **Title Generation** - Creates a concise task title from user input.
2.  **Initial Generation** - Decomposes the task into a sequence of subtasks.
3.  **Dynamic Refinement** - Adjusts the plan based on execution results.

### Task Planning Architecture

```mermaid
graph TB
    UserInput["UserInput"]
    
    subgraph "Phase 1: Title Generation"
        TitleGen["flowProvider.GetTaskTitle"]
        TitlePrompt["PromptTypeTaskDescriptor"]
        TitleLLM["LLMCall OptionsTypeSimple"]
    end
    
    subgraph "Phase 2: Initial Generation"
        GenSubtasks["flowProvider.GenerateSubtasks"]
        GenPrompt["PromptTypeSubtasksGenerator"]
        GenSysPrompt["PromptTypeGenerator"]
        GenLLM["LLMCall OptionsTypeGenerator"]
        SubtaskList["SubtaskList Tool"]
    end
    
    subgraph "Phase 3: Dynamic Refinement"
        RefineSubtasks["flowProvider.RefineSubtasks"]
        RefinePrompt["PromptTypeSubtasksRefiner"]
        RefineSysPrompt["PromptTypeRefiner"]
        RefineLLM["LLMCall OptionsTypeRefiner"]
        SubtaskPatch["SubtaskPatch Tool"]
        ApplyOps["applySubtaskOperations"]
    end
    
    subgraph "Execution Context"
        TasksInfo["database.Task<br/>database.Subtask"]
        ExecState["Primary MsgChain Summary"]
        MsgLogs["MsgLogController Summary"]
    end
    
    UserInput --> TitleGen
    TitleGen --> TitlePrompt
    TitlePrompt --> TitleLLM
    TitleLLM --> TaskTitle["Task Title"]
    
    TaskTitle --> GenSubtasks
    GenSubtasks --> TasksInfo
    TasksInfo --> GenPrompt
    GenPrompt --> GenSysPrompt
    GenSysPrompt --> GenLLM
    GenLLM --> SubtaskList
    SubtaskList --> InitialSubtasks["Initial Subtasks"]
    
    InitialSubtasks --> Execution["Subtask Execution"]
    Execution --> RefineSubtasks
    RefineSubtasks --> TasksInfo
    TasksInfo --> ExecState
    ExecState --> MsgLogs
    MsgLogs --> RefinePrompt
    RefinePrompt --> RefineSysPrompt
    RefineSysPrompt --> RefineLLM
    RefineLLM --> SubtaskPatch
    SubtaskPatch --> ApplyOps
    ApplyOps --> RefinedSubtasks["Refined Subtasks"]
    RefinedSubtasks --> Execution
```

Sources: [backend/pkg/providers/provider.go:239-355](), [backend/pkg/providers/provider.go:357-460](), [backend/pkg/providers/performers.go:91-169](), [backend/pkg/providers/performers.go:172-355]()

## Task Title Generation

The `GetTaskTitle` method in `flowProvider` generates a concise descriptive title from user input before task decomposition begins [backend/pkg/providers/provider.go:239-240]().

### Title Generation Process

| Step | Component | Purpose |
| :--- | :--- | :--- |
| 1 | `PromptTypeTaskDescriptor` | Renders user input into title generation prompt [backend/pkg/templates/templates.go:61-61]() |
| 2 | `OptionsTypeSimple` | Uses simple agent configuration (fast model) [backend/pkg/providers/provider.go:264-265]() |
| 3 | LLM Call | Generates title in target language (max 150 chars) [backend/pkg/providers/provider.go:266-267]() |
| 4 | Langfuse Observation | Tracks title generation for observability [backend/pkg/providers/provider.go:242-243]() |

```mermaid
sequenceDiagram
    participant FC as TaskWorker
    participant FP as flowProvider
    participant PT as prompter
    participant LLM as Provider.Call
    participant LF as Langfuse
    
    FC->>FP: GetTaskTitle(ctx, input)
    FP->>LF: NewObservation("get task title")
    
    FP->>PT: RenderTemplate(PromptTypeTaskDescriptor)
    Note over PT: Variables: Input, Lang, Time, N=150
    PT-->>FP: titleTmpl
    
    FP->>LLM: Call(OptionsTypeSimple, titleTmpl)
    LLM-->>FP: title
    
    FP->>LF: End(status="success", output=title)
    FP-->>FC: title
```

**Implementation Details:**

*   **Template Variables**: Input text, target language, current timestamp, character limit (N=150) [backend/pkg/templates/prompts/task_descriptor.tmpl:1-31]().
*   **Language Support**: Title generated in the same language as user input.
*   **Model Selection**: Uses `OptionsTypeSimple` for cost efficiency [backend/pkg/providers/provider.go:264-265]().
*   **Observability**: Tracks input/output and metadata via Langfuse evaluator [backend/pkg/providers/provider.go:242-243]().

Sources: [backend/pkg/providers/provider.go:239-274](), [backend/pkg/templates/prompts/task_descriptor.tmpl:1-31](), [backend/pkg/controller/task.go:58-61]()

## Initial Subtask Generation

The `GenerateSubtasks` method performs the initial decomposition of a task into executable subtasks using the Generator agent [backend/pkg/providers/provider.go:288-289]().

### Generator Context Assembly

The generator prompt receives comprehensive context about the task and available capabilities:

```mermaid
graph TB
    subgraph "User Context"
        Task["database.Task"]
        Tasks["[]database.Task Siblings"]
        Subtasks["[]database.Subtask Existing"]
    end
    
    subgraph "System Context"
        Tools["Tool Names: SubtaskList, Search, Terminal"]
        Limits["Constraints: N=15 subtasks max"]
    end
    
    subgraph "Prompt Rendering"
        UserTmpl["PromptTypeSubtasksGenerator"]
        SystemTmpl["PromptTypeGenerator"]
    end
    
    Task --> UserTmpl
    Tasks --> UserTmpl
    Subtasks --> UserTmpl
    
    Tools --> SystemTmpl
    Limits --> SystemTmpl
    
    UserTmpl --> GenChain["Message Chain Content"]
    SystemTmpl --> GenChain
```

Sources: [backend/pkg/providers/provider.go:288-308](), [backend/pkg/providers/performers.go:91-170]()

### Context Size Management

The generator implements adaptive context trimming to stay within message size limits [backend/pkg/providers/provider.go:326-337]():

| Size Limit | Action | Implementation |
| :--- | :--- | :--- |
| < 150 KB | Full context included | All tasks and subtasks |
| ≥ 150 KB | Truncate subtasks | Keep most recent half of subtasks |
| Still large | Further truncation | Quarter, eighth, etc. until under limit |

The `msgGeneratorSizeLimit` is set to 150 KB [backend/pkg/providers/provider.go:33-33]().

Sources: [backend/pkg/providers/provider.go:326-337](), [backend/pkg/providers/provider.go:31-38]()

### Generator Agent Execution

The generator agent has access to specialized tools and uses a barrier function to signal completion [backend/pkg/providers/performers.go:121-125]():

*   **Agent Type**: `OptionsTypeGenerator` [backend/pkg/providers/performers.go:127-128]().
*   **Message Chain Type**: `MsgchainTypeGenerator` [backend/pkg/providers/performers.go:134-135]().
*   **Barrier Function**: `SubtaskListToolName` - Returns the final subtask list [backend/pkg/providers/performers.go:123-124]().
*   **Max Subtasks**: `TasksNumberLimit = 15` [backend/pkg/providers/provider.go:31-31]().

Sources: [backend/pkg/providers/performers.go:91-170](), [backend/pkg/providers/provider.go:31]()

## Subtask Refinement System

The `RefineSubtasks` method dynamically adjusts the execution plan based on findings from completed subtasks [backend/pkg/providers/provider.go:357-358]().

### Refinement Trigger Points

Refinement occurs when:
1.  A subtask completes and reveals new information.
2.  An obstacle prevents subtask completion.
3.  The Primary Agent determines the plan needs adjustment via the `RefineSubtasks` call.

### Refiner Context Assembly

The refiner receives richer context than the generator, including execution state summaries [backend/pkg/providers/provider.go:416-442]().

```mermaid
graph TB
    subgraph "User Context"
        Task["database.Task details"]
        Planned["Planned Subtasks"]
        Completed["Completed Subtasks and Results"]
    end
    
    subgraph "Conditional Context"
        ExecState["Primary Agent Chain Summary"]
        ExecLogs["MsgLogController Summary"]
    end
    
    subgraph "System Context"
        PatchTool["SubtaskPatch Tool"]
        Constraints["Max 15 subtasks total"]
    end
    
    Task --> RefinerPrompt["PromptTypeSubtasksRefiner"]
    Planned --> RefinerPrompt
    Completed --> RefinerPrompt
    
    RefinerPrompt --> CheckSize["Size < 100 KB?"]
    CheckSize -->|Yes| ExecState
    ExecState --> RefinerPrompt
    
    PatchTool --> SystemPrompt["PromptTypeRefiner"]
```

Sources: [backend/pkg/providers/provider.go:357-460](), [backend/pkg/providers/performers.go:172-355]()

### Execution State Summarization

When the refiner prompt is under 100 KB (`msgRefinerSizeLimit`), the system adds execution context [backend/pkg/providers/provider.go:416-417]():

| Method | Source | Purpose |
| :--- | :--- | :--- |
| `getTaskPrimaryAgentChainSummary` | Primary agent message chain | Tool calls, decisions, findings [backend/pkg/providers/provider.go:420-421]() |
| `getTaskMsgLogsSummary` | `MsgLogController` entries | Terminal output, search results [backend/pkg/providers/provider.go:426-427]() |

Sources: [backend/pkg/providers/provider.go:416-442](), [backend/pkg/providers/provider.go:36-37]()

### Chain State Restoration

The refiner can restore state from previous runs using `ChainAST` parsing [backend/pkg/providers/performers.go:197-264]().

```mermaid
sequenceDiagram
    participant FP as flowProvider
    participant DB as database.Querier
    participant AST as ChainAST
    participant Refiner as LLM Refiner
    
    FP->>DB: GetFlowTaskTypeLastMsgChain(MsgchainTypeRefiner)
    alt Refiner chain exists
        DB-->>FP: Previous refiner chain
        FP->>AST: NewChainAST(chain, true)
        AST-->>FP: Parsed sections
        FP->>FP: Restore chain state
    else No refiner chain
        FP->>DB: GetFlowTaskTypeLastMsgChain(MsgchainTypeGenerator)
        alt Generator chain exists
            DB-->>FP: Previous generator chain
            FP->>AST: Restore from generator state
        end
    end
    
    FP->>Refiner: Execute Refinement
```

Sources: [backend/pkg/providers/performers.go:197-264](), [backend/pkg/cast/chain_ast.go:85-90]()

## Subtask Patch Operations

The refiner produces a `SubtaskPatch` containing delta operations. The Primary Agent can trigger refinement, which calculates changes against the existing `database.Subtask` records.

### Patch Operation Types

| Operation | Purpose | Implementation |
| :--- | :--- | :--- |
| `add` | Creates new subtask | `SubtaskPatch.Operations` [backend/pkg/providers/subtask_patch.go:240-244]() |
| `remove` | Deletes existing subtask | `SubtaskPatch.Operations` [backend/pkg/providers/subtask_patch.go:245-247]() |
| `modify` | Updates existing subtask | `SubtaskPatch.Operations` [backend/pkg/providers/subtask_patch.go:248-254]() |
| `reorder` | Changes subtask position | `SubtaskPatch.Operations` [backend/pkg/providers/subtask_patch.go:255-257]() |

Sources: [backend/pkg/providers/subtask_patch.go:1-266]()

### Patch Application Algorithm

The `applySubtaskOperations` function processes operations in two passes to ensure consistency [backend/pkg/providers/subtask_patch.go:13-195]().

1.  **Pass 1**: Process removals and modifications in-place.
2.  **Pass 2**: Process additions and reorders, recalculating positions after each change using `calculateInsertIndex` [backend/pkg/providers/subtask_patch.go:220-232]().

In the controller layer, `RefineSubtasks` handles the database synchronization by deleting invalidated subtasks and inserting new ones [backend/pkg/controller/subtasks.go:97-139]().

Sources: [backend/pkg/providers/subtask_patch.go:13-195](), [backend/pkg/providers/subtask_patch.go:220-232]()

## Message Size Limits and Truncation

The system enforces strict message size limits to prevent context overflow [backend/pkg/providers/provider.go:33-40]():

*   `msgGeneratorSizeLimit`: 150 KB [backend/pkg/providers/provider.go:33-33]()
*   `msgRefinerSizeLimit`: 100 KB [backend/pkg/providers/provider.go:36-36]()
*   `msgReporterSizeLimit`: 100 KB [backend/pkg/providers/provider.go:39-39]()
*   `msgSummarizerLimit`: 16 KB [backend/pkg/providers/provider.go:40-40]()

When content is truncated, a `[...truncated]` marker is appended [backend/pkg/providers/provider.go:42-42]().

Sources: [backend/pkg/providers/provider.go:33-42]()

## Agent Logging and Observability

All generator and refiner operations are tracked via the agent log system [backend/pkg/providers/performers.go:157-167]().

*   **Initiator**: Parent agent (e.g., Primary Agent).
*   **Executor**: Generator or Refiner agent.
*   **Result**: Markdown formatted subtask list updates sent to `AgentLogProvider` via `putAgentLog` [backend/pkg/providers/performers.go:163-163]().

Sources: [backend/pkg/providers/performers.go:157-167](), [backend/pkg/providers/performers.go:342-352](), [backend/pkg/providers/provider.go:310-352]()

---

# Page: Message Chains & Execution Context

# Message Chains & Execution Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/pkg/cast/chain_ast.go](backend/pkg/cast/chain_ast.go)
- [backend/pkg/cast/chain_ast_test.go](backend/pkg/cast/chain_ast_test.go)
- [backend/pkg/controller/aslog.go](backend/pkg/controller/aslog.go)
- [backend/pkg/controller/context.go](backend/pkg/controller/context.go)
- [backend/pkg/controller/msglog.go](backend/pkg/controller/msglog.go)
- [backend/pkg/providers/helpers.go](backend/pkg/providers/helpers.go)
- [backend/pkg/providers/helpers_test.go](backend/pkg/providers/helpers_test.go)
- [backend/pkg/providers/performer.go](backend/pkg/providers/performer.go)
- [backend/pkg/providers/providers.go](backend/pkg/providers/providers.go)

</details>



## Purpose and Scope

This document details the message chain pattern and execution context system powering PentAGI's AI agent execution model. A **message chain** is a structured conversational thread exchanged between an agent and an LLM provider, containing system prompts, user inputs, AI responses with tool calls, and tool execution results. The **execution context** represents the runtime metadata supplied to agents during task execution, comprising task specifications, environment properties, and state references.

PentAGI leverages an advanced **ChainAST (Abstract Syntax Tree)** representation to manage these chains, enabling features such as automatic context window compaction, consistency enforcement, and multi-provider state restoration.

Sources: [backend/pkg/cast/chain_ast.go:39-66](), [backend/pkg/providers/performer.go:58-95]()

---

## Message Chain Architecture

### Message Chain Types and Lifecycle

PentAGI uses distinct message chain types corresponding to specific agent roles and operational contexts. Each chain maintains a full conversation history serialized as a JSON document in the database under the `msgchains` table.

**Diagram: Natural Language to Code Entity Space - Message Chains**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Primary["Primary Agent"]
        Generator["Subtask Generator"]
        Refiner["Subtask Refiner"]
        Reporter["Report Generator"]
        Assistant["User Assistant"]
    end
    
    subgraph "CodeEntitySpace"
        MTP["pconfig.OptionsTypePrimaryAgent"]
        MTG["pconfig.OptionsTypeGenerator"]
        MTR["pconfig.OptionsTypeRefiner"]
        MTRep["pconfig.OptionsTypeReporter"]
        MTAs["pconfig.OptionsTypeAssistant"]
    end

    subgraph "PersistenceLayer"
        DB["database.MsgChain"]
        JSON["chain (JSONB)"]
        Usage["usage_in, usage_out, usage_cost_in, usage_cost_out"]
    end
    
    Primary -.-> MTP
    Generator -.-> MTG
    Refiner -.-> MTR
    Reporter -.-> MTRep
    Assistant -.-> MTAs

    MTP --> DB
    MTG --> DB
    MTR --> DB
    MTRep --> DB
    MTAs --> DB
    
    DB --> JSON
    DB --> Usage
```
Sources: [backend/pkg/providers/pconfig/pconfig.go:1-20](), [backend/pkg/providers/performer.go:58-82]()

### ChainAST: Structural Representation

To handle long multi-turn agent execution without exceeding context windows or breaking tool-response alignment, PentAGI parses raw message arrays into a `ChainAST` data structure.

| Entity | Code Symbol | Description |
|--------|-------------|-------------|
| **AST Root** | `ChainAST` | Root container holding a slice of `ChainSection` items [backend/pkg/cast/chain_ast.go:39-42](). |
| **Section** | `ChainSection` | A logical segment starting with a `Header` (System/Human message) and containing a body of `BodyPair` entries [backend/pkg/cast/chain_ast.go:44-50](). |
| **Header** | `Header` | Holds the `SystemMessage` and/or `HumanMessage` defining the section scope [backend/pkg/cast/chain_ast.go:54-58](). |
| **Body Pair** | `BodyPair` | A paired unit consisting of an `AIMessage` and its associated `ToolMessages` or a `Completion` [backend/pkg/cast/chain_ast.go:60-66](). |

Sources: [backend/pkg/cast/chain_ast.go:39-66]()

---

## Execution Flow & Context Management

### Execution Context Management

The `flowProvider` manages execution state by constructing a dynamic `executionContext` string passed to model calls. This context incorporates active task details, subtask metadata, and user resource listings.

**Diagram: Natural Language to Code Entity Space - Execution Context Flow**
```mermaid
graph TD
    subgraph "StateRetrievalLayer"
        GT["flowProvider.getTasksInfo"]
        GST["flowProvider.getSubtasksInfo"]
        UFL["flowProvider.userFilesListing"]
    end

    subgraph "ContextBuilderLayer"
        GEC["flowProvider.getExecutionContext"]
    end

    subgraph "AgentExecutionLayer"
        PAC["flowProvider.performAgentChain"]
        CR["flowProvider.callWithRetries"]
    end

    GT --> GEC
    GST --> GEC
    UFL --> GEC
    GEC --> PAC
    PAC --> CR
```
Sources: [backend/pkg/providers/helpers.go:199-221](), [backend/pkg/providers/performer.go:58-95]()

### Iteration Control and Monitoring

The `performAgentChain` function runs an execution loop managing model requests, iteration guards, and mentor escalation.

- **Iteration Limits:** Agents are constrained by `maxGeneralAgentChainIterations` (100) or `maxLimitedAgentChainIterations` (20) to prevent infinite loops [backend/pkg/providers/performer.go:37-38]().
- **Repeating Detector:** The `repeatingDetector` monitors `llms.FunctionCall` parameters to detect when an agent repeatedly invokes identical tool arguments [backend/pkg/providers/helpers.go:86-117]().
- **Execution Monitor:** The `executionMonitor` tracks tool invocation patterns to trigger the **Adviser (Mentor)** agent when execution stalls [backend/pkg/providers/helpers.go:162-190]().

Sources: [backend/pkg/providers/performer.go:58-121](), [backend/pkg/providers/helpers.go:86-197]()

---

## Tool Call Handling & Consistency

### Consistency Enforcement

To prevent errors when LLM providers return tool calls without corresponding responses (or vice versa), the `ChainAST` implements validation and auto-fixing logic via `EnsureChainConsistency` (`force=true`).

- **Fallback Padding:** If a tool call has no response, the system injects `FallbackResponseContent` (`"the call was not handled, please try again"`) [backend/pkg/cast/chain_ast.go:17-21], [backend/pkg/cast/chain_ast.go:104-126]().
- **Tool ID Templates:** The system formats unique call identifiers using `ToolCallIDTemplate` (default `call_{r:24:x}`) to comply with strict provider specifications [backend/pkg/cast/chain_ast.go:20]().

Sources: [backend/pkg/cast/chain_ast.go:85-156](), [backend/pkg/providers/helpers.go:47-69]()

### Logging and Streaming Subsystems

Execution events, tool outputs, and reasoning tokens are persisted and broadcast via dedicated workers:

| Worker Component | Interface | Responsibilities |
|------------------|-----------|------------------|
| **Message Log Worker** | `FlowMsgLogWorker` | Persists task and subtask steps, reasoning blocks, and tool results into `msglogs` [backend/pkg/controller/msglog.go:13-64](). |
| **Assistant Log Worker** | `FlowAssistantLogWorker` | Manages real-time streaming for assistant sessions using an LRU `streamCache` to map `streamID` to database record IDs [backend/pkg/controller/aslog.go:24-63](). |

Sources: [backend/pkg/controller/msglog.go:13-64](), [backend/pkg/controller/aslog.go:24-77]()

---

## Context Persistence & Usage Tracking

### Token and Cost Persistence

Every LLM interaction updates the corresponding message chain record with token consumption metrics and associated costs through `updateMsgChainUsage`.

Sources: [backend/pkg/providers/performer.go:156-159](), [backend/pkg/providers/providers.go:1-25]()

### Graphiti Knowledge Graph Integration

To provide long-term memory across conversation turns, agent responses and tool execution payloads are asynchronously persisted into the **Graphiti** knowledge graph client.

Sources: [backend/pkg/providers/performer.go:164-192](), [backend/pkg/providers/providers.go:93-94]()

---

# Page: Template System & Prompts

# Template System & Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/docs/prompt_engineering_pentagi.md](backend/docs/prompt_engineering_pentagi.md)
- [backend/pkg/providers/assistant.go](backend/pkg/providers/assistant.go)
- [backend/pkg/providers/handlers.go](backend/pkg/providers/handlers.go)
- [backend/pkg/providers/providers_test.go](backend/pkg/providers/providers_test.go)
- [backend/pkg/server/services/assistants.go](backend/pkg/server/services/assistants.go)
- [backend/pkg/server/services/flows.go](backend/pkg/server/services/flows.go)
- [backend/pkg/templates/prompts/assistant.tmpl](backend/pkg/templates/prompts/assistant.tmpl)
- [backend/pkg/templates/prompts/enricher.tmpl](backend/pkg/templates/prompts/enricher.tmpl)
- [backend/pkg/templates/prompts/memorist.tmpl](backend/pkg/templates/prompts/memorist.tmpl)
- [backend/pkg/templates/prompts/pentester.tmpl](backend/pkg/templates/prompts/pentester.tmpl)
- [backend/pkg/templates/prompts/searcher.tmpl](backend/pkg/templates/prompts/searcher.tmpl)
- [backend/pkg/templates/templates.go](backend/pkg/templates/templates.go)
- [backend/pkg/templates/templates_test.go](backend/pkg/templates/templates_test.go)
- [backend/pkg/templates/validator/testdata.go](backend/pkg/templates/validator/testdata.go)
- [backend/pkg/tools/args.go](backend/pkg/tools/args.go)
- [backend/pkg/tools/args_test.go](backend/pkg/tools/args_test.go)
- [backend/pkg/tools/browser.go](backend/pkg/tools/browser.go)
- [backend/pkg/tools/browser_test.go](backend/pkg/tools/browser_test.go)
- [backend/pkg/tools/flow_manager.go](backend/pkg/tools/flow_manager.go)
- [backend/pkg/tools/flow_manager_test.go](backend/pkg/tools/flow_manager_test.go)
- [backend/pkg/tools/graphiti_search.go](backend/pkg/tools/graphiti_search.go)
- [backend/pkg/tools/graphiti_search_test.go](backend/pkg/tools/graphiti_search_test.go)
- [examples/prompts/scope_of_work_pentest.md](examples/prompts/scope_of_work_pentest.md)

</details>



## Purpose and Scope

This document explains the template prompter system that generates prompts for AI agents and tools throughout PentAGI. The template system provides a centralized mechanism for managing, customizing, and rendering Go `text/template` files that dictate agent behavior, language policies, and operational constraints. For details on how agents execute using these rendered prompts, see [Agent Architecture & Hierarchy](). For context persistence and message chain storage, see [Message Chains & Execution Context]().

The template system supports:
- **Multiple template types** categorized by agent roles, assistant interactions, and tool formatting requirements [backend/pkg/templates/templates.go:28-70]().
- **Variable substitution** derived from flow execution context, tool name bindings, and container state [backend/pkg/templates/templates.go:72-153]().
- **User customization** via database storage and overrides.
- **Embedded default templates** compiled directly into the application binary via `embed.FS` [backend/pkg/templates/templates.go:20-21]().
- **Integrity validation** ensuring variable declarations match template usage [backend/pkg/templates/templates_test.go:11-64]().

---

## Template Type Taxonomy

The backend defines distinct prompt template types via the `PromptType` string type [backend/pkg/templates/templates.go:28-70](). These map natural language agent roles and operational needs directly to physical `.tmpl` files embedded in `backend/pkg/templates/prompts/`.

```mermaid
graph TB
    subgraph "Natural Language Space: Agent Roles"
        PL["Primary Agent Orchestrator"]
        PT["Pentester Security Specialist"]
        EN["Enricher Context Specialist"]
        ME["Memorist Archivist"]
    end

    subgraph "Code Entity Space: PromptType Constants & Files"
        P1["PromptTypePrimaryAgent<br/>backend/pkg/templates/prompts/primary_agent.tmpl"]
        P2["PromptTypePentester<br/>backend/pkg/templates/prompts/pentester.tmpl"]
        P3["PromptTypeEnricher<br/>backend/pkg/templates/prompts/enricher.tmpl"]
        P4["PromptTypeMemorist<br/>backend/pkg/templates/prompts/memorist.tmpl"]
    end

    PL --> P1
    PT --> P2
    EN --> P3
    ME --> P4
```

**Sources:** [backend/pkg/templates/templates.go:28-70](), [backend/pkg/templates/prompts/pentester.tmpl:1-14](), [backend/pkg/templates/prompts/enricher.tmpl:1-4](), [backend/pkg/templates/prompts/memorist.tmpl:1-4]()

---

## Prompter Interface Architecture

The template engine is structured around the `Prompter` interface, which decouples prompt retrieval and rendering from the underlying storage mechanism (embedded files vs. database overrides).

```mermaid
graph TB
    subgraph "Natural Language Space"
        Req["Agent Execution Request"]
        Cust["Custom User Prompt"]
    end

    subgraph "Code Entity Space: Prompter Interface & Impls"
        Int["Prompter Interface<br/>GetTemplate(PromptType)<br/>RenderTemplate(PromptType, any)<br/>DumpTemplates()"]
        DP["defaultPrompter struct<br/>embed.FS promptTemplates"]
        FP["flowPrompter struct<br/>PromptsMap map[PromptType]string"]
        RP["RenderPrompt(string, string, any)<br/>text/template.Parse + Execute"]
    end

    Req --> Int
    Cust --> FP
    Int --> DP
    Int --> FP
    DP --> RP
    FP --> RP
```

**Interface Definition**

| Method | Parameters | Returns | Purpose |
|--------|------------|---------|---------|
| `GetTemplate` | `promptType PromptType` | `string, error` | Retrieve raw template string from source |
| `RenderTemplate` | `promptType PromptType, params any` | `string, error` | Execute template parsing and variable substitution |
| `DumpTemplates` | None | `[]byte, error` | Serialize all templates to JSON for administrative export |

**Sources:** [backend/pkg/templates/templates.go:21-24](), [backend/pkg/templates/templates.go:505-594]()

---

## Template Variable System

Each template type declares a specific array of required variables in `PromptVariables` [backend/pkg/templates/templates.go:72-153](). These variables govern tool bindings, execution constraints, and environment parameters.

**Variable Categories & Code Mappings**

| Template Variable | Code Entity Source | Description |
|-------------------|--------------------|-------------|
| `FinalyToolName` | `tools.FinalyToolName` | Barrier tool name for task completion |
| `PentesterToolName` | `tools.PentesterToolName` | Pentester agent delegation tool identifier |
| `ExecutionContext` | `fp.getExecutionContext()` | Stringified hierarchical state of current flow/task/subtask |
| `DockerImage` | `fp.image` | Container image string used for agent runtime |
| `Lang` | `fp.language` | Engagement language code (e.g., English, Russian) |
| `GraphitiEnabled` | `fp.isGraphitiEnabled()` | Boolean flag enabling temporal knowledge graph instructions |

**Sources:** [backend/pkg/templates/templates.go:72-153](), [backend/pkg/templates/prompts/pentester.tmpl:21-28]()

---

## Template Rendering Process

The rendering pipeline transforms raw template strings into fully rendered system or user prompts by executing Go's `text/template` engine against structured context parameters.

```mermaid
graph LR
    subgraph "Execution Context"
        Params["map[string]any<br/>(Variables & State)"]
    end

    subgraph "Rendering Pipeline"
        GT["Prompter.GetTemplate()<br/>Fetch raw .tmpl string"]
        PT["text/template.New()<br/>Parse template source"]
        EX["template.Execute()<br/>Substitute variables"]
    end

    subgraph "Output"
        Out["Rendered Prompt String<br/>Delivered to LLM Provider"]
    end

    Params --> EX
    GT --> PT
    PT --> EX
    EX --> Out
```

**Template Syntax Example**
Conditional blocks and variable injections inside security templates utilize standard Go template syntax [backend/pkg/templates/prompts/pentester.tmpl:38-43]():
```go
{{- if .GraphitiEnabled}}
<graphiti_search>ALWAYS search Graphiti FIRST to check execution history</graphiti_search>
{{- end}}
<guide_search>Use "{{.SearchGuideToolName}}" to check for reusable methodologies</guide_search>
```

**Sources:** [backend/pkg/templates/templates.go:596-608](), [backend/pkg/templates/prompts/pentester.tmpl:38-43]()

---

## Specialized Agent Prompts

Specialized agents utilize dedicated prompt templates to enforce role boundaries, tool restrictions, and dual-channel language policies (Engagement Log vs. Technical Channel) [backend/pkg/templates/prompts/pentester.tmpl:16-33]().

### 1. Pentester Agent (`PromptTypePentester`)
- **Authorization Framework**: Explicitly declares pre-authorization to prevent LLM refusal behavior [backend/pkg/templates/prompts/pentester.tmpl:5-14]().
- **Language Policy**: Running commentary (`message` tool arguments) runs in engagement language `{{.Lang}}`, while technical wires (shell commands, search queries, stored guides) remain strictly in English [backend/pkg/templates/prompts/pentester.tmpl:16-33]().
- **Knowledge Management**: Enforces strict node and edge taxonomies for temporal graph queries (`Graphiti`) and vector guides [backend/pkg/templates/prompts/pentester.tmpl:35-76]().

### 2. Context Enrichment Specialist (`PromptTypeEnricher`)
- **Enrichment Protocol**: Gathers supplementary historical and environmental context without duplicating data already provided to the adviser [backend/pkg/templates/prompts/enricher.tmpl:60-79]().
- **Boundary Rules**: Restricts output strictly to factual data and historical findings, avoiding opinions or advice [backend/pkg/templates/prompts/enricher.tmpl:70-79]().

### 3. Long-Term Memory Specialist (`PromptTypeMemorist`)
- **Archival Protocol**: Specialized in querying vector stores and temporal knowledge graphs to reconstruct episodic memory [backend/pkg/templates/prompts/memorist.tmpl:1-38]().
- **Search Optimization**: Mandates specific, contextual queries and strict entity relationship traversal [backend/pkg/templates/prompts/memorist.tmpl:27-110]().

**Sources:** [backend/pkg/templates/prompts/pentester.tmpl:1-98](), [backend/pkg/templates/prompts/enricher.tmpl:1-125](), [backend/pkg/templates/prompts/memorist.tmpl:1-110]()

---

## Prompt Engineering Framework & Constraints

Prompts within PentAGI adhere to a structured framework designed to maximize model attention and reduce hallucinations [backend/docs/prompt_engineering_pentagi.md:1-52]().

- **Hierarchical Structure**: Prompts use Markdown headers and semantic XML delimiters (`<container_constraints>`, `<terminal_protocol>`, `<memory_protocol>`) to group instructions logically [backend/docs/prompt_engineering_pentagi.md:25-41]().
- **Position Bias Optimization**: Critical operational safety boundaries and authorization statuses are placed at the very beginning of prompts [backend/docs/prompt_engineering_pentagi.md:25-28]().
- **Container Restrictions**: Templates inject environment constraints like `{{.DockerImage}}`, `{{.Cwd}}`, and `{{.ContainerPorts}}` to keep execution safely sandboxed [backend/docs/prompt_engineering_pentagi.md:95-100]().

**Sources:** [backend/docs/prompt_engineering_pentagi.md:1-102]()

---

## Template Customization, Validation & Testing

PentAGI includes rigorous automated integrity testing to ensure all template files parse correctly and bind valid variables [backend/pkg/templates/templates_test.go:11-64]().

- **Template Parsing Verification**: The test suite confirms that every embedded `.tmpl` file successfully parses under `text/template` [backend/pkg/templates/templates_test.go:11-64]().
- **Variable Mapping Integrity**: Tests check that variables declared in templates match the `PromptVariables` definition map, preventing runtime execution failures due to missing parameters [backend/pkg/templates/templates_test.go:11-64]().
- **Pattern Validation**: Utility functions validate dynamic prompt identifiers and argument pattern matching [backend/pkg/templates/templates_test.go:11-64]().

**Sources:** [backend/pkg/templates/templates.go:545-562](), [backend/pkg/templates/templates_test.go:11-64]()

---

# Page: AI Agent System

# AI Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/pkg/providers/providers_test.go](backend/pkg/providers/providers_test.go)
- [backend/pkg/server/services/assistants.go](backend/pkg/server/services/assistants.go)
- [backend/pkg/server/services/flows.go](backend/pkg/server/services/flows.go)
- [backend/pkg/templates/prompts/enricher.tmpl](backend/pkg/templates/prompts/enricher.tmpl)
- [backend/pkg/templates/prompts/memorist.tmpl](backend/pkg/templates/prompts/memorist.tmpl)
- [backend/pkg/templates/prompts/pentester.tmpl](backend/pkg/templates/prompts/pentester.tmpl)
- [backend/pkg/templates/templates_test.go](backend/pkg/templates/templates_test.go)
- [backend/pkg/tools/args.go](backend/pkg/tools/args.go)
- [backend/pkg/tools/args_test.go](backend/pkg/tools/args_test.go)
- [backend/pkg/tools/browser.go](backend/pkg/tools/browser.go)
- [backend/pkg/tools/browser_test.go](backend/pkg/tools/browser_test.go)
- [backend/pkg/tools/graphiti_search.go](backend/pkg/tools/graphiti_search.go)
- [backend/pkg/tools/graphiti_search_test.go](backend/pkg/tools/graphiti_search_test.go)

</details>



This document provides a comprehensive overview of the PentAGI AI agent system, detailing the specialized agent roles, their coordination patterns, and the underlying execution architecture that enables autonomous penetration testing.

For deep technical details, see the following child pages:
- [Agent Architecture & Hierarchy](#7.1) — Detail the agent type hierarchy, Primary Agent delegation, specialized agent roles, and inter-agent communication.
- [Agent Execution & Tool Calling](#7.2) — Explain agent execution flow, tool call generation, barrier functions, reflector pattern, execution monitor, and error handling.
- [Agent Roles & Specializations](#7.3) — Document each agent type (Coder, Pentester, Installer, Memorist, Enricher, Searcher, etc.), their specific tools and prompt templates.

## Overview & Orchestration Architecture

The PentAGI AI agent system implements a multi-agent orchestration framework where specialized agents collaborate to perform complex security tasks. The system is managed by backend controllers and service layers such as `AssistantService` (`[backend/pkg/server/services/assistants.go:51-70]()`), which interface with assistant providers to initialize agent behaviors and maintain state via message chains.

The primary coordination pattern relies on a hierarchical delegation model where a `PrimaryAgent` delegates specific technical sub-objectives to specialized workers, utilizing dual-channel communication policies separating natural language engagement logs from strict English technical wire protocols.

### Natural Language to Code Entity Mapping

The following diagram bridges natural language specifications (prompt templates) to the underlying Go code entities and tool execution structures:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PL["pentester.tmpl<br/>Prompt Specification"]
        EN["enricher.tmpl<br/>Prompt Specification"]
        MM["memorist.tmpl<br/>Prompt Specification"]
    end

    subgraph "CodeEntitySpace"
        GS["graphitiSearchTool<br/>[backend/pkg/tools/graphiti_search.go:117-123]"]
        BR["browser<br/>[backend/pkg/tools/browser.go:71-79]"]
        FA["FileAction<br/>[backend/pkg/tools/args.go:33-39]"]
        AS["AssistantService<br/>[backend/pkg/server/services/assistants.go:51-70]"]
    end

    PL -->|"Delegates & Searches"| GS
    PL -->|"Inspects Target"| BR
    PL -->|"Modifies Artifacts"| FA
    AS -->|"Manages Lifecycle"| PL
```

Sources: [backend/pkg/templates/prompts/pentester.tmpl:1-33](), [backend/pkg/tools/graphiti_search.go:117-123](), [backend/pkg/tools/browser.go:71-79](), [backend/pkg/tools/args.go:33-39](), [backend/pkg/server/services/assistants.go:51-70]()

For comprehensive details on agent hierarchies and structural delegation, see [Agent Architecture & Hierarchy](#7.1).

Sources: [backend/pkg/server/services/assistants.go:51-70](), [backend/pkg/templates/prompts/pentester.tmpl:1-33]()

## Agent Execution & Tool Calling

Agents execute tasks through iterative tool-calling loops where actions are parsed, validated, and executed against containerized environments or knowledge stores. The argument processing layer (e.g., `FileAction`, `Browser`, and `SubtaskOperation` in `[backend/pkg/tools/args.go:33-84]()`) handles lenient deserialization to recover from common LLM formatting slips.

Communication operates across dual channels: an engagement log channel written in the configured engagement language (`{{.Lang}}`) for human review, and a technical channel strictly formatted in English for tool arguments, search queries, and runtime payloads (`[backend/pkg/templates/prompts/pentester.tmpl:16-33]()`, `[backend/pkg/templates/prompts/enricher.tmpl:7-19]()`).

For deep dives into execution flows, barrier functions, and error recovery, see [Agent Execution & Tool Calling](#7.2).

Sources: [backend/pkg/tools/args.go:33-84](), [backend/pkg/templates/prompts/pentester.tmpl:16-33](), [backend/pkg/templates/prompts/enricher.tmpl:7-19]()

## Specialized Agent Roles & Prompts

PentAGI features multiple specialized agent configurations, each driven by dedicated prompt templates and tailored toolsets. Key specializations include:

- **Pentester**: Advanced security research and execution (`[backend/pkg/templates/prompts/pentester.tmpl:1-14]`).
- **Memorist**: Long-term archival and retrieval (`[backend/pkg/templates/prompts/memorist.tmpl:1-4]`).
- **Enricher**: Supplementary context gathering (`[backend/pkg/templates/prompts/enricher.tmpl:1-4]`).

### Specialist Roles Architecture

```mermaid
graph TB
    subgraph "SpecialistCoordination"
        PA["PrimaryAgent"]
        PT["Pentester Specialist<br/>[backend/pkg/templates/prompts/pentester.tmpl]"]
        EN["Enricher Specialist<br/>[backend/pkg/templates/prompts/enricher.tmpl]"]
        ME["Memorist Specialist<br/>[backend/pkg/templates/prompts/memorist.tmpl]"]
    end

    PA -->|"Assigns Task"| PT
    PT -->|"Requests Context"| EN
    PT -->|"Queries History"| ME
```

For detailed documentation on each specialist role, available toolsets, and complete prompt schemas, see [Agent Roles & Specializations](#7.3).

Sources: [backend/pkg/templates/prompts/pentester.tmpl:1-14](), [backend/pkg/templates/prompts/enricher.tmpl:1-4](), [backend/pkg/templates/prompts/memorist.tmpl:1-4]()

## Memory and Knowledge Management

Agents maintain persistent operational knowledge through a dual-memory system combining temporal knowledge graphs (Graphiti) and vector databases. The `graphitiSearchTool` (`[backend/pkg/tools/graphiti_search.go:117-123]`) allows agents to execute diverse search types (`recent_context`, `successful_tools`, `episode_context`, `entity_relationships`) to retrieve past findings and avoid redundant work.

```mermaid
graph TB
    subgraph "KnowledgeAccess"
        AGT["Agent Execution Loop"]
        GST["graphitiSearchTool<br/>[backend/pkg/tools/graphiti_search.go:117-123]"]
        GCLI["GraphitiSearcher Interface<br/>[backend/pkg/tools/graphiti_search.go:34-43]"]
    end

    subgraph "BackendStorage"
        GDB["Temporal Knowledge Graph (Graphiti)"]
        VDB["Vector Store (pgvector)"]
    end

    AGT -->|"Invokes Search"| GST
    GST -->|"Calls Method"| GCLI
    GCLI -->|"Queries"| GDB
    GST -->|"Fallback Search"| VDB
```

Sources: [backend/pkg/tools/graphiti_search.go:34-43](), [backend/pkg/tools/graphiti_search.go:117-123]()

---

# Page: Agent Architecture & Hierarchy

# Agent Architecture & Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/pkg/cast/chain_ast.go](backend/pkg/cast/chain_ast.go)
- [backend/pkg/cast/chain_ast_test.go](backend/pkg/cast/chain_ast_test.go)
- [backend/pkg/controller/context.go](backend/pkg/controller/context.go)
- [backend/pkg/providers/assistant.go](backend/pkg/providers/assistant.go)
- [backend/pkg/providers/handlers.go](backend/pkg/providers/handlers.go)
- [backend/pkg/providers/helpers.go](backend/pkg/providers/helpers.go)
- [backend/pkg/providers/helpers_test.go](backend/pkg/providers/helpers_test.go)
- [backend/pkg/providers/performer.go](backend/pkg/providers/performer.go)
- [backend/pkg/providers/providers.go](backend/pkg/providers/providers.go)
- [backend/pkg/templates/prompts/assistant.tmpl](backend/pkg/templates/prompts/assistant.tmpl)
- [backend/pkg/templates/prompts/searcher.tmpl](backend/pkg/templates/prompts/searcher.tmpl)
- [backend/pkg/templates/templates.go](backend/pkg/templates/templates.go)
- [backend/pkg/templates/validator/testdata.go](backend/pkg/templates/validator/testdata.go)
- [backend/pkg/tools/flow_manager.go](backend/pkg/tools/flow_manager.go)
- [backend/pkg/tools/flow_manager_test.go](backend/pkg/tools/flow_manager_test.go)

</details>



## Purpose and Scope

This document details the hierarchical agent architecture in PentAGI, explaining how the specialized agent types are organized, how the Primary Agent and Assistant delegate to specialized domain agents, and how inter-agent communication, tool execution limits, and context management are implemented across the backend provider layer.

---

## Agent Type Overview

PentAGI implements a hierarchical multi-agent system where agents specialize in different aspects of penetration testing, code analysis, and infrastructure management. Each agent type is backed by specific prompt templates (`templates.PromptType`) and provider options (`pconfig.ProviderOptionsType`) [backend/pkg/templates/templates.go:28-70]().

### Agent Categories and Mappings

| Category | Agent Types | Role Description | Code Identifier |
|----------|-------------|------------------|-----------------|
| **Orchestrator** | Primary Agent | Main orchestrator within a subtask execution loop | `OptionsTypePrimaryAgent` |
| **Specialized Execution** | Coder, Pentester, Installer, Memorist | Domain-specific task execution (exploit code, security testing, environment setup, vector memory) | `OptionsTypeCoder`, `OptionsTypePentester`, `OptionsTypeInstaller`, `OptionsTypeMemorist` |
| **Advisory** | Adviser, Enricher | Contextual guidance, recommendation, and input enrichment | `OptionsTypeAdviser`, `OptionsTypeEnricher` |
| **Workflow Management** | Generator, Refiner, Reporter | Subtask planning, plan refinement, and task reporting | `OptionsTypeGenerator`, `OptionsTypeRefiner`, `OptionsTypeReporter` |
| **Support** | Reflector, Assistant | Error recovery, tool argument correction, and interactive user interface | `OptionsTypeReflector`, `OptionsTypeAssistant` |
| **Search** | Searcher | External intelligence gathering and web search | `OptionsTypeSearcher` |

Sources: [backend/pkg/templates/templates.go:28-70](), [backend/pkg/providers/pconfig/pconfig.go]()

---

## Complete Agent Hierarchy

The multi-tier worker hierarchy bridges high-level API controllers with low-level LLM execution loops via `flowProvider` and `assistantProvider` [backend/pkg/providers/providers.go:51-91](), [backend/pkg/providers/assistant.go:26-43]().

```mermaid
graph TB
    subgraph "WorkerLayer[Worker Layer]"
        FW["flowWorker"]
        AW["assistantWorker"]
    end

    subgraph "ProviderLayer[Provider Layer]"
        FP["flowProvider"]
        AP["assistantProvider"]
    end

    subgraph "AgentLayer[LLM Agent Layer]"
        PA["PrimaryAgent"]
        GA["GeneratorAgent"]
        RA["RefinerAgent"]
        REP["ReporterAgent"]
        
        subgraph "Specialists[Specialized Agents]"
            CO["CoderAgent"]
            PT["PentesterAgent"]
            IN["InstallerAgent"]
            ME["MemoristAgent"]
            SE["SearcherAgent"]
        end
    end

    FW --> FP
    AW --> AP
    FP --> PA
    AP --> PA
    PA --> CO
    PA --> PT
    PA --> IN
    PA --> ME
    PA --> SE
    FP --> GA
    FP --> RA
    FP --> REP
```
**Diagram: Worker and Agent Hierarchy**

Sources: [backend/pkg/providers/providers.go:51-91](), [backend/pkg/providers/assistant.go:26-43](), [backend/pkg/providers/performer.go:48-66]()

---

## Primary Agent & Assistant Architecture

The Primary Agent drives automated flow execution within subtasks, while the Assistant manages interactive user sessions and can trigger automated agents when `UseAgents` is enabled [backend/pkg/providers/assistant.go:144-148]().

### Initialization Flow

```mermaid
sequenceDiagram
    participant PC as "ProviderController"
    participant FP as "flowProvider"
    participant DB as "database.Querier"
    participant EX as "FlowToolsExecutor"

    PC->>FP: NewFlowProvider(ctx, prvname, prompter, executor, flowID, userID)
    FP->>DB: GetFlowTasks / GetExecutionContext
    FP->>EX: Initialize Container Sandbox & Tools
    PC-->>FP: Return Configured FlowProvider instance
```
**Diagram: Flow Provider Initialization Sequence**

The initialization sequence sets up the required embedders, Graphiti clients, summarizers, and prompt renderers through `NewProviderController` [backend/pkg/providers/providers.go:189-233]().

Sources: [backend/pkg/providers/providers.go:54-141](), [backend/pkg/providers/assistant.go:39-131]()

---

## Inter-Agent Communication & Execution Patterns

### 1. Iterative Agent Chains (`performAgentChain`)
The core execution loop is managed by `performAgentChain`, which iterates up to configured iteration limits, invoking model calls, validating tool calls, and running compaction/summarization when context windows grow large [backend/pkg/providers/performer.go:58-161]().

### 2. Execution Monitoring & Adviser Intervention
An `executionMonitor` tracks repeating tool calls and total call volumes to determine when the adviser/mentor agent should be invoked for guidance [backend/pkg/providers/helpers.go:165-197](). Concurrently, a `repeatingDetector` catches infinite tool repetition loops [backend/pkg/providers/helpers.go:86-117]().

### 3. Reflector Recovery (`performReflector`)
When an agent response lacks valid tool calls or fails basic validation, the system invokes `performReflector` to analyze the error and provide corrective feedback in the message chain [backend/pkg/providers/performer.go:167-188]().

Sources: [backend/pkg/providers/performer.go:58-200](), [backend/pkg/providers/helpers.go:73-197]()

---

## Agent Context, Prompting & Chain AST

Agents receive templated system and user prompts compiled via `templates.Prompter` [backend/pkg/templates/templates.go:28-70](). Long message histories are structured, analyzed, and compacted using `ChainAST` (`backend/pkg/cast/chain_ast.go`), which parses chains into sections and body pairs to maintain context window efficiency [backend/pkg/cast/chain_ast.go:39-66]().

Sources: [backend/pkg/templates/templates.go:28-70](), [backend/pkg/cast/chain_ast.go:39-66]()

---

## Summary of Agent Execution Limits

To prevent infinite loops and control costs, iteration limits are strictly enforced across agent categories [backend/pkg/providers/performer.go:29-42]().

| Agent Category | Max Iterations Constant | Default Limit | Description |
|----------------|-------------------------|---------------|-------------|
| **General Agents** (Primary, Assistant, Coder, Pentester, Installer) | `maxGeneralAgentChainIterations` | 100 | Full multi-turn execution limit for complex problem-solving [backend/pkg/providers/performer.go:37]() |
| **Limited Agents** (Searcher, Memorist, etc.) | `maxLimitedAgentChainIterations` | 20 | Bounded iteration cap for targeted retrieval actions [backend/pkg/providers/performer.go:38]() |
| **Shutdown Grace Period** | `maxAgentShutdownIterations` | 3 | Triggers graceful reflector termination when approaching limits [backend/pkg/providers/performer.go:39]() |

Sources: [backend/pkg/providers/performer.go:29-42](), [backend/pkg/providers/performer.go:100-114]()

---

# Page: Agent Execution & Tool Calling

# Agent Execution & Tool Calling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/cmd/ftester/mocks/tools.go](backend/cmd/ftester/mocks/tools.go)
- [backend/pkg/cast/chain_ast.go](backend/pkg/cast/chain_ast.go)
- [backend/pkg/cast/chain_ast_test.go](backend/pkg/cast/chain_ast_test.go)
- [backend/pkg/controller/context.go](backend/pkg/controller/context.go)
- [backend/pkg/providers/helpers.go](backend/pkg/providers/helpers.go)
- [backend/pkg/providers/helpers_test.go](backend/pkg/providers/helpers_test.go)
- [backend/pkg/providers/performer.go](backend/pkg/providers/performer.go)
- [backend/pkg/providers/providers.go](backend/pkg/providers/providers.go)
- [backend/pkg/tools/registry.go](backend/pkg/tools/registry.go)

</details>



## Purpose and Scope

This page provides full technical detail on the agent execution flow, tool call generation, barrier functions, reflector pattern, execution monitor, and error handling mechanisms within PentAGI. It covers how AI agents transition from natural language objectives to structured code execution, manage message chains, and self-correct through specialized guards.

For information on specific agent roles, see [Agent Roles & Specializations](). For tool orchestration details, see [Tool Orchestration System](). For configuration matrices, see [Agent Configuration Matrix]().

## Overview of Agent Execution Architecture

Agent execution is managed by the `providers.flowProvider` implementation via the `ProviderController` interface [backend/pkg/providers/providers.go:54-63](). The execution engine drives the agent through structured iterations, coordinating LLM calls, tool execution, safety guards, and memory persistence.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserObjective["User Task Definition"]
        LLMResponse["LLM Text or Tool Call Generation"]
    end

    subgraph "CodeEntitySpace"
        FP["providers.flowProvider"]
        PAC["performAgentChain()"]
        ETC["execToolCall()"]
        PRF["performReflector()"]
        EM["executionMonitor"]
    end

    UserObjective --> FP
    FP --> PAC
    PAC --> ETC
    ETC --> LLMResponse
    LLMResponse --> PRF
    PAC --> EM

    subgraph "ExecutionGuards"
        RD["repeatingDetector"]
        RF["reflectorRetryContextKey"]
    end

    ETC --> RD
    PAC --> RF
```
**Diagram: Agent Execution System-to-Code Mapping**

**Sources:** [backend/pkg/providers/providers.go:54-63](), [backend/pkg/providers/performer.go:58-190](), [backend/pkg/providers/helpers.go:71-118]()

---

## Execution Context Preparation

Before an agent starts executing a task or subtask, `providers.flowProvider` prepares the context by gathering task metadata, subtask parameters, and history.

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        Start["PrepareAgentChain()"]
        GetSub["db.GetSubtask()"]
        PrepCtx["prepareExecutionContext()"]
        UpdSub["db.UpdateSubtaskContext()"]
        Render["prompter.RenderTemplate()"]
        Restore["restoreChain()"]
    end

    Start --> GetSub
    GetSub --> PrepCtx
    PrepCtx --> UpdSub
    UpdSub --> Render
    Render --> Restore
```
**Diagram: Context Preparation Pipeline**

The gathered execution context is formatted into a string containing task titles, inputs, completed subtask summaries, and remaining items, which is then injected into the system prompt template.

**Sources:** [backend/pkg/providers/provider/provider.go:214](), [backend/pkg/providers/context.go:1-200]()

---

## Agent Chain Performance & Tool Calling

The core execution loop resides in `performAgentChain` [backend/pkg/providers/performer.go:58-222](). It repeatedly queries the LLM via `callWithRetries` [backend/pkg/providers/performer.go:319-458]() and routes generated function calls to the `tools.ContextToolsExecutor` [backend/pkg/tools/registry.go:1-10]().

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        PAC["performAgentChain()"]
        CWR["callWithRetries()"]
        ETC["execToolCall()"]
        RD["repeatingDetector.detect()"]
        EM["executionMonitor.shouldInvokeMentor()"]
    end

    PAC --> CWR
    CWR --> ETC
    ETC --> RD
    ETC --> EM
    EM -->|"Trigger Mentor"| PAC
    RD -->|"Abort/Notice"| ETC
```
**Diagram: Agent Chain Performance and Tool Calling Flow**

### Tool Call Generation and Execution

When the LLM returns tool calls (`llms.ToolCall`), `execToolCall` handles execution with the following safeguards:
1. **Repeating Detection**: `repeatingDetector` tracks identical function calls to prevent infinite loops [backend/pkg/providers/helpers.go:86-118]().
2. **Retry Logic**: Failed tool executions are retried up to `maxRetriesToCallFunction` times [backend/pkg/providers/performer.go:32]().
3. **Argument Correction**: MalformData or errors invoke argument-fixing routines using the tool schema [backend/pkg/providers/performer.go:290-310]().

**Sources:** [backend/pkg/providers/performer.go:58-317](), [backend/pkg/providers/helpers.go:86-160]()

---

## Barrier Functions

Barrier functions are terminal tools categorized under `BarrierToolType` in the tool registry [backend/pkg/tools/registry.go:56-88](). When an agent executes a barrier tool (such as `done` or `ask`), `IsBarrierFunction()` returns true, signaling the execution loop to terminate or pause [backend/pkg/tools/registry.go:99-141]().

| Barrier Tool Name | Constant Symbol | Role / Behavior |
| :--- | :--- | :--- |
| `"done"` | `FinalyToolName` | Signals task completion and records the final result [backend/pkg/tools/registry.go:12]() |
| `"ask"` | `AskUserToolName` | Pauses execution to request user input [backend/pkg/tools/registry.go:13]() |
| `"code_result"` | `CodeResultToolName` | Stores coder agent results [backend/pkg/tools/registry.go:17]() |
| `"hack_result"` | `HackResultToolName` | Stores pentester agent results [backend/pkg/tools/registry.go:19]() |

**Sources:** [backend/pkg/tools/registry.go:11-141](), [backend/pkg/providers/performer.go:162-210]()

---

## Reflector Pattern

When an agent responds with text rather than calling tool functions, `performReflector` is invoked. The reflector acts as a self-correction mechanism, analyzing the agent's text output alongside the execution context and prompting the agent to invoke correct barrier functions or continue work [backend/pkg/providers/performer.go:460-507]().

- **Iteration Limits**: Bounded by `maxReflectorCallsPerChain` to prevent infinite reflection loops [backend/pkg/providers/performer.go:36]().
- **Context Preservation**: Retains thinking blocks and reasoning signatures across prompt boundaries.

**Sources:** [backend/pkg/providers/performer.go:168-189](), [backend/pkg/providers/performer.go:460-507]()

---

## Execution Monitor

The `executionMonitor` tracks tool-calling patterns across iterations to detect stagnation or redundant behaviors [backend/pkg/providers/helpers.go:162-198](). 

- `shouldInvokeMentor(toolCall llms.ToolCall)` determines whether adviser/mentor agents should be called based on consecutive identical tool usage (`sameToolCount`) or total iteration thresholds (`totalCallCount`) [backend/pkg/providers/helpers.go:175-190]().
- `reset()` clears telemetry counters after mentor intervention [backend/pkg/providers/helpers.go:193-197]().

**Sources:** [backend/pkg/providers/helpers.go:162-198](), [backend/pkg/providers/performer.go:72]()

---

## Error Handling & Retry Subsystem

Error handling spans three distinct tiers within the execution engine:

1. **Model Call Failures**: Wrapped by `ErrAgentModelCall`. Retried via `callWithRetries` up to `maxRetriesToCallAgentChain` with a 5-second backoff delay (`delayBetweenRetries`) [backend/pkg/providers/performer.go:30-48]().
2. **Tool Execution Errors**: Managed via `execToolCall`, leveraging automatic argument sanitization and schema validation.
3. **Context Cancellation**: Supports clean teardown via `context.WithoutCancel` for long-running asynchronous tasks (such as detached terminal processes) [backend/pkg/tools/terminal.go:250-252]().

**Sources:** [backend/pkg/providers/performer.go:28-48](), [backend/pkg/providers/performer.go:224-317](), [backend/pkg/tools/terminal.go:190-255]()

---

# Page: Agent Roles & Specializations

# Agent Roles & Specializations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/docs/prompt_engineering_pentagi.md](backend/docs/prompt_engineering_pentagi.md)
- [backend/pkg/providers/providers_test.go](backend/pkg/providers/providers_test.go)
- [backend/pkg/server/services/assistants.go](backend/pkg/server/services/assistants.go)
- [backend/pkg/server/services/flows.go](backend/pkg/server/services/flows.go)
- [backend/pkg/templates/prompts/enricher.tmpl](backend/pkg/templates/prompts/enricher.tmpl)
- [backend/pkg/templates/prompts/memorist.tmpl](backend/pkg/templates/prompts/memorist.tmpl)
- [backend/pkg/templates/prompts/pentester.tmpl](backend/pkg/templates/prompts/pentester.tmpl)
- [backend/pkg/templates/templates_test.go](backend/pkg/templates/templates_test.go)
- [backend/pkg/tools/args.go](backend/pkg/tools/args.go)
- [backend/pkg/tools/args_test.go](backend/pkg/tools/args_test.go)
- [backend/pkg/tools/browser.go](backend/pkg/tools/browser.go)
- [backend/pkg/tools/browser_test.go](backend/pkg/tools/browser_test.go)
- [backend/pkg/tools/graphiti_search.go](backend/pkg/tools/graphiti_search.go)
- [backend/pkg/tools/graphiti_search_test.go](backend/pkg/tools/graphiti_search_test.go)
- [examples/prompts/scope_of_work_pentest.md](examples/prompts/scope_of_work_pentest.md)

</details>



This page documents the specialized AI agent types within PentAGI, their specific roles, toolsets, and operational protocols. Each agent is defined by a unique prompt template and a specific set of capabilities designed to handle a distinct phase of a penetration testing engagement.

For information on how these agents are orchestrated, see [Agent Architecture & Hierarchy](). For the underlying prompt system, see [Flow & Task Management]().

## Agent Specialization Matrix

The PentAGI system utilizes a delegation-based architecture where a **Primary Agent** orchestrates specialized sub-agents. The `newUserPrompter` function in `backend/pkg/controller/prompter.go` loads these specialized templates to provide the LLM with its persona. The system supports 13 distinct agent types as defined in the `PromptType` constants [backend/pkg/templates/templates.go:30-70]().

| Agent Type | Key Responsibility | Primary Toolset | Completion Tool | Initiator Value |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Agent** | Orchestration & Delegation | Specialist Delegation | `done` | `primary_agent` |
| **Pentester** | Security Testing & Exploitation | Terminal, Metasploit, Recon | `hack_result` | `pentester` |
| **Coder** | Exploit & Script Development | Terminal, File Ops, Code Memory | `code_result` | `coder` |
| **Installer** | Environment & Tool Setup | Terminal, Package Managers | `maintenance_result` | `installer` |
| **Searcher** | OSINT & Technical Research | Web Search, Browser, Scraping | `search_result` | `searcher` |
| **Memorist** | Knowledge Retrieval | Vector Store, Graphiti | `memorist_result` | `memorist` |
| **Adviser** | Strategic Guidance | Context Analysis | `advice_result` | `adviser` |
| **Generator** | Task Decomposition | Subtask Generation | `subtask_list` | `generator` |
| **Refiner** | Plan Optimization | Subtask Patching | `subtask_patch` | `refiner` |
| **Reporter** | Document Evaluation | Markdown, Evaluation Logs | `report_result` | `reporter` |
| **Assistant** | User Interaction | Direct Chat, Flow Management | (Text Output) | `assistant` |
| **Enricher** | Context Enhancement | Historical & Env Lookup | `enricher_result` | `enricher` |
| **Reflector** | Outcome Analysis | Outcome Analysis | `reflector_result` | `reflector` |

Sources: [backend/pkg/templates/templates.go:30-70](), [backend/pkg/templates/templates.go:72-150](), [backend/pkg/templates/prompts/pentester.tmpl:1-30]()

## Execution Specialist Agents

These agents perform the operational tasks of the penetration test, interacting directly with target environments via Docker containers managed by `FlowToolsExecutor`.

### Pentester Agent
The **Pentester** is the core execution unit for security operations, operating under a pre-authorized security framework [backend/pkg/templates/prompts/pentester.tmpl:7-14]().

*   **Language Policy**: Operates on two parallel channels. The **Engagement Log** (`message` fields) uses the engagement language (`{{.Lang}}`), while the **Technical Channel** (commands, search queries, code payloads) remains strictly in English because the underlying stores and tools are indexed in English [backend/pkg/templates/prompts/pentester.tmpl:18-33]().
*   **Knowledge Management**: Required to search `Graphiti` first for execution history and `search_guide` for reusable methodologies [backend/pkg/templates/prompts/pentester.tmpl:38-43]().
*   **Graphiti Search Types**: Utilizes specific query modalities like `recent_context`, `successful_tools`, and `episode_context` [backend/pkg/templates/prompts/pentester.tmpl:72-104]().

### Coder Agent
The **Coder** specializes in writing custom scripts, editing exploit code, and debugging parsing logic via `FileAction` payloads [backend/pkg/tools/args.go:33-39]().

*   **Workflow**: Analyzes requirements, manipulates code via `file` tools, and executes testing loops via the `terminal` [backend/pkg/templates/prompts/coder.tmpl:1-100]().
*   **Memory Integration**: Interacts with vector storage to store and retrieve reusable code patterns.

### Installer Agent
The **Installer** (Infrastructure Maintenance Specialist) ensures that required packages, tools, and libraries are available inside the execution container.

*   **Verification Protocol**: Must check software availability (e.g., using `which`) before running installation scripts to prevent redundant work [backend/pkg/templates/prompts/installer.tmpl:79-84]().
*   **Failure Management**: Bounded to a strict retry limit before proposing fallback alternatives [backend/pkg/templates/prompts/installer.tmpl:85-90]().

Sources: [backend/pkg/templates/prompts/pentester.tmpl:1-104](), [backend/pkg/templates/prompts/installer.tmpl:1-90](), [backend/pkg/tools/args.go:33-39]()

## Intelligence & Memory Agents

### Memorist Agent
The **Memorist** acts as the long-term memory specialist, querying both vector databases and the temporal knowledge graph (`Graphiti`) [backend/pkg/templates/prompts/memorist.tmpl:1-5]().

*   **Graphiti Protocol**: Queries episodic memory (`recent_context`, `episode_context`, `successful_tools`) before resorting to vector search [backend/pkg/templates/prompts/memorist.tmpl:40-48]().
*   **Taxonomy**: Enforces strict typing with predefined `node_labels` (e.g., `Host`, `Vulnerability`, `Credential`) and `edge_types` (e.g., `HAS_PORT`, `PIVOTED_TO`) [backend/pkg/templates/prompts/memorist.tmpl:50-54]().

### Enricher Agent
The **Enricher** provides supplementary context to the Adviser without directly answering user questions [backend/pkg/templates/prompts/enricher.tmpl:1-5]().

*   **Primary Rule**: Provide *only* supplementary information that the adviser does not already possess, avoiding duplication of user code or execution context [backend/pkg/templates/prompts/enricher.tmpl:73-79]().
*   **Sources**: Gathers data from historical vector stores, knowledge graphs, local filesystem artifacts, and browser fetches [backend/pkg/templates/prompts/enricher.tmpl:23-57]().

Sources: [backend/pkg/templates/prompts/memorist.tmpl:1-54](), [backend/pkg/templates/prompts/enricher.tmpl:1-79]()

## Natural Language Space to Code Entity Mapping

This diagram bridges conceptual agent personas with their corresponding Go implementation structs, template files, and runtime handlers.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Pentester Persona"] -->|Informs| B["pentester.tmpl"]
        C["Memorist Persona"] -->|Informs| D["memorist.tmpl"]
        E["Enricher Persona"] -->|Informs| F["enricher.tmpl"]
    end

    subgraph "TemplateSystem"
        B -->|LoadedBy| G["newUserPrompter"]
        D -->|LoadedBy| G
        F -->|LoadedBy| G
    end

    subgraph "CodeEntitySpace"
        G -->|Instantiates| H["PromptTypePentester"]
        G -->|Instantiates| I["PromptTypeMemorist"]
        G -->|Instantiates| J["PromptTypeEnricher"]
        H -->|Executes via| K["FlowToolsExecutor"]
        I -->|Queries via| L["graphitiSearchTool"]
        J -->|Fetches via| M["browser"]
    end
```
Sources: [backend/pkg/templates/prompts/pentester.tmpl:1-14](), [backend/pkg/templates/prompts/memorist.tmpl:1-10](), [backend/pkg/templates/prompts/enricher.tmpl:1-15](), [backend/pkg/tools/graphiti_search.go:117-139](), [backend/pkg/tools/browser.go:71-95]()

## Specialist Tool Interaction Flow

Specialized agents interact with backend services through typed tool handlers. The sequence below illustrates how the `graphitiSearchTool` handles semantic and temporal graph lookups.

```mermaid
sequenceDiagram
    participant LLM as "Specialist LLM Agent"
    participant Tool as "graphitiSearchTool [pkg/tools/graphiti_search.go]"
    participant Obs as "Observability [pkg/observability]"
    participant Client as "GraphitiSearcher [pkg/graphiti]"

    LLM->>Tool: "Handle(ctx, name, args)"
    Tool->>Tool: "json.Unmarshal(args, &searchArgs)"
    Tool->>Obs: "NewObservation(ctx)"
    Tool->>Client: "RecentContextSearch(ctx, req)"
    Client-->>Tool: "TemporalSearchResponse"
    Tool-->>LLM: "Formatted String / Results"
```
Sources: [backend/pkg/tools/graphiti_search.go:147-185](), [backend/pkg/tools/graphiti_search.go:34-43]()

## Completion Tool Reference

Specialized agents signal task completion via explicit completion tools, returning structured results back to the orchestrator.

| Agent | Completion Tool | Argument Field | Source |
| :--- | :--- | :--- | :--- |
| **Pentester** | `hack_result` | `result` | [backend/pkg/templates/prompts/pentester.tmpl:28]() |
| **Coder** | `code_result` | `result` | [backend/pkg/templates/prompts/coder.tmpl:17]() |
| **Memorist** | `memorist_result` | `result` | [backend/pkg/templates/prompts/memorist.tmpl:16]() |
| **Enricher** | `enricher_result` | `result` | [backend/pkg/templates/prompts/enricher.tmpl:16]() |
| **Installer** | `maintenance_result` | `result` | [backend/pkg/templates/prompts/installer.tmpl:16]() |
| **Searcher** | `search_result` | `result` | [backend/pkg/templates/prompts/searcher.tmpl:17]() |

Sources: [backend/pkg/templates/templates.go:72-150](), [backend/pkg/templates/prompts/pentester.tmpl:21-33](), [backend/pkg/templates/prompts/enricher.tmpl:10-19]()

---

# Page: Tools Framework

# Tools Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/cmd/ftester/mocks/tools.go](backend/cmd/ftester/mocks/tools.go)
- [backend/cmd/installer/processor/docker.go](backend/cmd/installer/processor/docker.go)
- [backend/cmd/installer/wizard/models/docker_form.go](backend/cmd/installer/wizard/models/docker_form.go)
- [backend/docs/docker.md](backend/docs/docker.md)
- [backend/pkg/controller/assistant.go](backend/pkg/controller/assistant.go)
- [backend/pkg/controller/flow.go](backend/pkg/controller/flow.go)
- [backend/pkg/docker/client.go](backend/pkg/docker/client.go)
- [backend/pkg/docker/client_test.go](backend/pkg/docker/client_test.go)
- [backend/pkg/tools/registry.go](backend/pkg/tools/registry.go)
- [backend/pkg/tools/terminal.go](backend/pkg/tools/terminal.go)
- [backend/pkg/tools/terminal_test.go](backend/pkg/tools/terminal_test.go)
- [backend/pkg/tools/tools.go](backend/pkg/tools/tools.go)

</details>



The Tools Framework provides a comprehensive system for executing and managing various tools within PentAGI's AI agent workflows. It serves as the execution layer that bridges AI agent requests with concrete system operations, including terminal commands, file operations, web browsing, search engines, and inter-agent communication. The framework handles tool registration, execution contexts, Docker integration, logging, and result management across different agent types and execution environments.

For information about agent orchestration and flow management, see [Flow & Task Management](#6). For AI agent implementations that use these tools, see [AI Agent System](#7).

## Core Architecture

The Tools Framework is built around several key interfaces and implementations that provide a flexible and extensible tool execution system. The system distinguishes between built-in tools (like terminal) and external functions provided via API [backend/pkg/tools/tools.go:39-43]().

### Tool Execution Architecture

This diagram illustrates how the various agent types interface with the core `flowToolsExecutor` to access specialized tool categories.

```mermaid
graph TB
    subgraph "Natural Language Space"
        AgentPrimary["Primary Agent"]
        AgentAssistant["Assistant Agent"] 
        AgentCoder["Coder Agent"]
        AgentSearcher["Searcher Agent"]
        AgentInstaller["Installer Agent"]
        AgentPentester["Pentester Agent"]
    end
    
    subgraph "Code Entity Space"
        FTE["tools.flowToolsExecutor"]
        CTE["tools.ContextToolsExecutor"]
        CE["tools.customExecutor"]
        
        subgraph "Tool Categories"
            ET["EnvironmentTools<br/>terminal, file"]
            SNT["SearchNetworkTools<br/>browser, google, tavily, firecrawl"]
            SVT["SearchVectorDbTools<br/>search_in_memory, search_guide"]
            AT["AgentTools<br/>maintenance, coder, pentester"]
            BT["BarrierTools<br/>done, ask"]
        end
        
        DC["docker.DockerClient"]
        PGV["pgvector.Store"]
        DB["database.Querier"]
    end
    
    AgentPrimary --> FTE
    AgentAssistant --> FTE
    AgentCoder --> FTE
    AgentSearcher --> FTE
    AgentInstaller --> FTE
    AgentPentester --> FTE
    
    FTE --> CTE
    CTE --> CE
    
    CE --> ET
    CE --> SNT
    CE --> SVT
    CE --> AT
    CE --> BT
    
    ET --> DC
    SVT --> PGV
    AT --> DB
```

Sources: [backend/pkg/tools/tools.go:166-189](), [backend/pkg/tools/tools.go:194-203](), [backend/pkg/tools/registry.go:98-141]()

### Core Interfaces and Types

The framework defines several key interfaces that establish the tool execution contract, separating the execution logic from the logging and observability providers.

```mermaid
graph LR
    subgraph "Code Entity Space"
        T["tools.Tool<br/>Handle(ctx, name, args)<br/>IsAvailable()"]
        CTE["tools.ContextToolsExecutor<br/>Tools() Execute()<br/>IsBarrierFunction()"]
        EH["tools.ExecutorHandler<br/>func(ctx, name, args)"]
        SH["tools.SummarizeHandler<br/>func(ctx, result)"]
        SP["tools.ScreenshotProvider<br/>PutScreenshot()"]
        ALP["tools.AgentLogProvider<br/>PutLog()"]
        SLP["tools.SearchLogProvider<br/>PutLog()"]
        VSLP["tools.VectorStoreLogProvider<br/>PutLog()"]
        TLP["tools.TermLogProvider<br/>PutMsg()"]
        TCLP["tools.ToolCallLogProvider<br/>PutLog()"]
    end
    
    T --> EH
    CTE --> T
    CTE --> SP
    CTE --> ALP
    CTE --> SLP
    CTE --> VSLP
    CTE --> TLP
    CTE --> TCLP
```

Sources: [backend/pkg/tools/tools.go:36-38](), [backend/pkg/tools/tools.go:76-160]()

## Tool Execution Flow

The tool execution process follows a structured flow from agent request to result delivery, with comprehensive logging and context management.

### Execution Flow Diagram

This diagram bridges the Natural Language space (Agent intent) to the Code Entity space (Specific handlers and Docker calls).

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant FTE as "tools.flowToolsExecutor"
    participant CTE as "tools.ContextToolsExecutor"
    participant Tool as "tools.Tool"
    participant Docker as "docker.DockerClient"
    participant DB as "database.Querier"
    
    Agent->>FTE: "GetAssistantExecutor(cfg)"
    FTE->>CTE: "customExecutor instance"
    Agent->>CTE: "Execute(streamID, name, obsName, thinking, args)"
    
    Note over CTE, Tool: "Tool.Handle(ctx, name, args)"
    
    alt Environment Tool (Terminal/File)
        Tool->>Docker: "ContainerExecCreate(ctx, containerName, opts)"
        Tool->>Docker: "ContainerExecAttach(ctx, execID, opts)"
        Docker-->>Tool: "HijackedResponse (Stdout/Stderr)"
    else Search Tool (Google/Tavily/Firecrawl)
        Tool->>External: "HTTP API Call"
        External-->>Tool: "JSON Results"
    else Agent Tool (Delegation)
        Tool->>Agent: "Invoke ExecutorHandler"
        Agent-->>Tool: "Sub-agent Result"
    end
    
    Tool-->>CTE: "Result String"
    CTE->>DB: "UpdateMsgResult(msgID, streamID, result)"
    CTE-->>Agent: "Final Tool Output"
```

Sources: [backend/pkg/tools/tools.go:166-189](), [backend/pkg/tools/terminal.go:125-194](), [backend/pkg/tools/terminal.go:196-217](), [backend/pkg/tools/tools.go:102-107]()

### Tool Registry and Type System

The framework categorizes tools into distinct types based on their execution characteristics using a `toolsTypeMapping` [backend/pkg/tools/registry.go:98-141](). The `Tool` interface requires an `IsAvailable()` check, allowing the system to skip tools if their required dependencies or API keys are missing [backend/pkg/tools/tools.go:78]().

| Tool Type | Purpose | Key Interface/Struct |
|-----------|---------|----------------------|
| **Environment** | System command execution and file operations via `DockerClient` | `terminal` [backend/pkg/tools/terminal.go:48-58]() |
| **Search Network** | Web search and content retrieval (Google, Tavily, Firecrawl) | `SearchLogProvider` [backend/pkg/tools/tools.go:110-121]() |
| **Search Vector DB** | `pgvector` operations for semantic memory | `VectorStoreLogProvider` [backend/pkg/tools/tools.go:135-147]() |
| **Agent** | Inter-agent communication and delegation | `ExecutorHandler` [backend/pkg/tools/tools.go:36]() |
| **Barrier** | Flow control and direct user interaction | `IsBarrierFunction` [backend/pkg/tools/tools.go:198]() |

Sources: [backend/pkg/tools/tools.go:76-79](), [backend/pkg/tools/registry.go:56-88](), [backend/pkg/tools/registry.go:98-141]()

## Sub-Topic Overview

The Tools Framework is further detailed in the following child pages:

### [Tool Orchestration System](#8.1)
Covers the `flowToolsExecutor` [backend/pkg/tools/tools.go:166-189]() and `ContextToolsExecutor` [backend/pkg/tools/tools.go:194-203]() implementations. It explains how tools are initialized per-flow, how per-agent configurations restrict tool access, and how the custom executor handles the routing of tool calls.
For details, see [Tool Orchestration System](#8.1).

### [Execution Environment Tools](#8.2)
Documents the `terminal` and `file` tools. This includes the `TerminalAction` and `FileAction` structures, the use of `docker.DockerClient` [backend/pkg/docker/client.go:95-111]() for command execution, and the handling of interactive vs. batch commands using the `Detach` parameter [backend/pkg/tools/terminal.go:199]().
For details, see [Execution Environment Tools](#8.2).

### [Web & Browser Tools](#8.3)
Explains the `browser` tool and its various scraping modes. It details how agents fetch content and interact with web resources during an engagement, utilizing dual-scraper architecture for public and private network access.
For details, see [Web & Browser Tools](#8.3).

### [Search & Discovery Tools](#8.4)
Documents the integration with external search providers like Google, DuckDuckGo, Tavily, Perplexity, and Firecrawl [backend/pkg/tools/registry.go:24-30](). It covers the `SearchLogProvider` [backend/pkg/tools/tools.go:110-121]() and how search results are formatted for agent consumption.
For details, see [Search & Discovery Tools](#8.4).

### [Tool Logging & Observability](#8.5)
Explains the various log providers such as `AgentLogProvider` [backend/pkg/tools/tools.go:85-92](), `TermLogProvider` [backend/pkg/tools/tools.go:123-133](), and `VectorStoreLogProvider` [backend/pkg/tools/tools.go:135-147]() that capture the inputs and outputs of every tool call. This section also details how tool executions are traced via Langfuse [backend/pkg/tools/terminal.go:101-123]().
For details, see [Tool Logging & Observability](#8.5).

## Tool Arguments and Schema

The framework uses Go structs with `jsonschema` tags to define the interface for AI agents. This ensures that the LLM receives precise instructions on how to call each tool via `registryDefinitions` [backend/pkg/tools/registry.go:174-190]().

| Struct | Purpose | Code Reference |
|--------|---------|----------------|
| `TerminalAction` | Defines how to run commands in Docker | [backend/pkg/tools/registry.go:179]() |
| `FileAction` | Defines file read/write/edit operations | [backend/pkg/tools/registry.go:183]() |
| `ReportResultToolName` | Defines final output structure for completed reports | [backend/pkg/tools/registry.go:189]() |

Sources: [backend/pkg/tools/registry.go:172-190]()

---

# Page: Tool Orchestration System

# Tool Orchestration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/cmd/ftester/mocks/tools.go](backend/cmd/ftester/mocks/tools.go)
- [backend/cmd/installer/processor/docker.go](backend/cmd/installer/processor/docker.go)
- [backend/cmd/installer/wizard/models/docker_form.go](backend/cmd/installer/wizard/models/docker_form.go)
- [backend/docs/docker.md](backend/docs/docker.md)
- [backend/pkg/controller/assistant.go](backend/pkg/controller/assistant.go)
- [backend/pkg/controller/flow.go](backend/pkg/controller/flow.go)
- [backend/pkg/docker/client.go](backend/pkg/docker/client.go)
- [backend/pkg/docker/client_test.go](backend/pkg/docker/client_test.go)
- [backend/pkg/providers/providers_test.go](backend/pkg/providers/providers_test.go)
- [backend/pkg/server/services/assistants.go](backend/pkg/server/services/assistants.go)
- [backend/pkg/server/services/flows.go](backend/pkg/server/services/flows.go)
- [backend/pkg/templates/prompts/enricher.tmpl](backend/pkg/templates/prompts/enricher.tmpl)
- [backend/pkg/templates/prompts/memorist.tmpl](backend/pkg/templates/prompts/memorist.tmpl)
- [backend/pkg/templates/prompts/pentester.tmpl](backend/pkg/templates/prompts/pentester.tmpl)
- [backend/pkg/templates/templates_test.go](backend/pkg/templates/templates_test.go)
- [backend/pkg/tools/args.go](backend/pkg/tools/args.go)
- [backend/pkg/tools/args_test.go](backend/pkg/tools/args_test.go)
- [backend/pkg/tools/browser.go](backend/pkg/tools/browser.go)
- [backend/pkg/tools/browser_test.go](backend/pkg/tools/browser_test.go)
- [backend/pkg/tools/graphiti_search.go](backend/pkg/tools/graphiti_search.go)
- [backend/pkg/tools/graphiti_search_test.go](backend/pkg/tools/graphiti_search_test.go)
- [backend/pkg/tools/registry.go](backend/pkg/tools/registry.go)
- [backend/pkg/tools/terminal.go](backend/pkg/tools/terminal.go)
- [backend/pkg/tools/terminal_test.go](backend/pkg/tools/terminal_test.go)
- [backend/pkg/tools/tools.go](backend/pkg/tools/tools.go)

</details>



## Purpose and Scope

The Tool Orchestration System is the abstraction layer responsible for configuring, assembling, and providing tools to AI agents during task execution. It manages which tools are available to which agent types, handles tool lifecycle (initialization and cleanup), coordinates execution context, and ensures proper logging and observability of tool usage [backend/pkg/tools/tools.go:163-274]().

This document covers the `FlowToolsExecutor` factory and `ContextToolsExecutor` interface, tool registry mapping, argument parsing mechanisms, availability checking, and per-agent tool configurations [backend/pkg/tools/tools.go:163-203](). For details about individual tool implementations, see [Execution Environment Tools](#8.2), [Web & Browser Tools](#8.3), [Search & Discovery Tools](#8.4), and [Knowledge Management](#9). For how agents invoke these tools, see [Agent Execution & Tool Calling](#7.2).

## Architecture Overview

The tool orchestration system follows a two-tier architecture: a flow-level factory (`FlowToolsExecutor`) that manages flow-wide resources, and agent-specific executors (`ContextToolsExecutor`) that provide customized tool sets to individual agents [backend/pkg/tools/tools.go:163-203]().

### Tool System Component Map

The following diagram bridges the Natural Language concepts to the Go Code entities.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        FlowLevel["Flow Level Orchestrator"]
        AgentLevel["Agent Context Executor"]
        ToolHandler["Tool Logic Handler"]
        LogSink["Observability Sink"]
    end

    subgraph "CodeEntitySpace"
        FTE["flowToolsExecutor (struct)"]
        CTE["ContextToolsExecutor (interface)"]
        EH["ExecutorHandler (func type)"]
        ALP["AgentLogProvider (interface)"]
        TLP["TermLogProvider (interface)"]
        SLP["SearchLogProvider (interface)"]
        TCLP["ToolCallLogProvider (interface)"]
    end

    FlowLevel --- FTE
    AgentLevel --- CTE
    ToolHandler --- EH
    LogSink --- ALP
    LogSink --- TLP
    LogSink --- SLP
    LogSink --- TCLP

    FTE -- "implements" --> FlowToolsExecutorInterface["FlowToolsExecutor (interface)"]
    FTE -- "creates" --> CTE
    CTE -- "invokes" --> EH
```

**Sources:** [backend/pkg/tools/tools.go:35-35](), [backend/pkg/tools/tools.go:84-157](), [backend/pkg/tools/tools.go:163-189](), [backend/pkg/tools/tools.go:191-199]()

### System Data Flow

```mermaid
graph TB
    subgraph "InitializationSpace"
        FlowWorker["Flow Worker"]
        NewFlowToolsExecutor["NewFlowToolsExecutor()"]
        FlowToolsExecutor["flowToolsExecutor"]
    end
    
    subgraph "ResourceSpace"
        Docker["Docker Client"]
        Database["Database Querier"]
        PgVector["pgvector Store"]
        GraphitiClient["Graphiti Client"]
        Config["Config"]
    end
    
    subgraph "LogProviderSpace"
        ScreenshotProvider["ScreenshotProvider"]
        AgentLogProvider["AgentLogProvider"]
        MsgLogProvider["MsgLogProvider"]
        SearchLogProvider["SearchLogProvider"]
        TermLogProvider["TermLogProvider"]
        VectorStoreLogProvider["VectorStoreLogProvider"]
        ToolCallLogProvider["ToolCallLogProvider"]
    end
    
    FlowWorker --> NewFlowToolsExecutor
    NewFlowToolsExecutor --> FlowToolsExecutor
    
    FlowToolsExecutor --> Docker
    FlowToolsExecutor --> Database
    FlowToolsExecutor --> PgVector
    FlowToolsExecutor --> GraphitiClient
    FlowToolsExecutor --> Config
    
    FlowToolsExecutor --> ScreenshotProvider
    FlowToolsExecutor --> AgentLogProvider
    FlowToolsExecutor --> MsgLogProvider
    FlowToolsExecutor --> SearchLogProvider
    FlowToolsExecutor --> TermLogProvider
    FlowToolsExecutor --> VectorStoreLogProvider
    FlowToolsExecutor --> ToolCallLogProvider
```

**Sources:** [backend/pkg/tools/tools.go:163-189](), [backend/pkg/tools/tools.go:276-303](), [backend/pkg/controller/flow.go:207-210]()

## FlowToolsExecutor Interface

The `FlowToolsExecutor` is the primary factory interface for creating agent-specific tool executors. It is instantiated once per flow and manages flow-wide resources including the Docker container, vector store, and log providers [backend/pkg/tools/tools.go:163-189]().

### Interface Definition

```mermaid
classDiagram
    class FlowToolsExecutor {
        <<interface>>
        +SetFlowID(flowID int64)
        +SetImage(image string)
        +SetEmbedder(embedder Embedder)
        +SetFunctions(functions *Functions)
        +SetScreenshotProvider(sp ScreenshotProvider)
        +SetAgentLogProvider(alp AgentLogProvider)
        +SetMsgLogProvider(mlp MsgLogProvider)
        +SetSearchLogProvider(slp SearchLogProvider)
        +SetTermLogProvider(tlp TermLogProvider)
        +SetVectorStoreLogProvider(vslp VectorStoreLogProvider)
        +SetToolCallLogProvider(tclp ToolCallLogProvider)
        +SetGraphitiClient(client *graphiti.Client)
        +Prepare(ctx Context) error
        +Release(ctx Context) error
        +GetCustomExecutor(cfg CustomExecutorConfig) ContextToolsExecutor
        +GetAssistantExecutor(cfg AssistantExecutorConfig) ContextToolsExecutor
        +GetPrimaryExecutor(cfg PrimaryExecutorConfig) ContextToolsExecutor
        +GetInstallerExecutor(cfg InstallerExecutorConfig) ContextToolsExecutor
        +GetCoderExecutor(cfg CoderExecutorConfig) ContextToolsExecutor
        +GetPentesterExecutor(cfg PentesterExecutorConfig) ContextToolsExecutor
        +GetSearcherExecutor(cfg SearcherExecutorConfig) ContextToolsExecutor
        +GetGeneratorExecutor(cfg GeneratorExecutorConfig) ContextToolsExecutor
        +GetRefinerExecutor(cfg RefinerExecutorConfig) ContextToolsExecutor
        +GetMemoristExecutor(cfg MemoristExecutorConfig) ContextToolsExecutor
        +GetEnricherExecutor(cfg EnricherExecutorConfig) ContextToolsExecutor
        +GetReporterExecutor(cfg ReporterExecutorConfig) ContextToolsExecutor
    }
    
    class flowToolsExecutor {
        -flowID int64
        -scp ScreenshotProvider
        -alp AgentLogProvider
        -mlp MsgLogProvider
        -slp SearchLogProvider
        -tlp TermLogProvider
        -vslp VectorStoreLogProvider
        -tclp ToolCallLogProvider
        -db database.Querier
        -cfg *config.Config
        -store *pgvector.Store
        -graphitiClient *graphiti.Client
        -image string
        -docker docker.DockerClient
        -primaryID int64
        -primaryLID string
        -functions *Functions
        -definitions map[string]llms.FunctionDefinition
        -handlers map[string]ExecutorHandler
    }
    
    FlowToolsExecutor <|.. flowToolsExecutor
```

**Sources:** [backend/pkg/tools/tools.go:163-189](), [backend/pkg/tools/tools.go:276-303]()

### Initialization and Lifecycle

The `FlowToolsExecutor` follows a multi-phase lifecycle:
1. **Creation**: Factory is instantiated with database, config, Docker client, and flow ID [backend/pkg/tools/tools.go:305-321]().
2. **Configuration**: Set embedder, log providers, and Graphiti client via setter methods [backend/pkg/tools/tools.go:323-379]().
3. **Preparation**: Call `Prepare()` to spawn the primary Docker container used for terminal tools [backend/pkg/tools/tools.go:382-421]().
4. **Execution**: Create agent-specific executors via `Get*Executor()` methods.
5. **Cleanup**: Call `Release()` to delete Docker container and close connections [backend/pkg/tools/tools.go:423-435]().

**Sources:** [backend/pkg/tools/tools.go:305-321](), [backend/pkg/tools/tools.go:382-421](), [backend/pkg/tools/tools.go:423-435]()

## ContextToolsExecutor Interface

The `ContextToolsExecutor` interface represents an agent-specific tool execution context. Each agent type receives a customized executor with a subset of available tools tailored to its role [backend/pkg/tools/tools.go:191-203]().

### Interface Definition

```mermaid
classDiagram
    class ContextToolsExecutor {
        <<interface>>
        +Tools() []llms.Tool
        +Execute(ctx Context, streamID int64, id string, name string, obsName string, thinking string, args RawMessage) string, error
        +IsBarrierFunction(name string) bool
        +IsFunctionExists(name string) bool
        +GetBarrierToolNames() []string
        +GetBarrierTools() []FunctionInfo
        +GetToolSchema(name string) *schema.Schema, error
    }
    
    class customExecutor {
        -flowID int64
        -taskID *int64
        -subtaskID *int64
        -mlp MsgLogProvider
        -tclp ToolCallLogProvider
        -vslp VectorStoreLogProvider
        -db database.Querier
        -store *pgvector.Store
        -definitions []llms.FunctionDefinition
        -handlers map[string]ExecutorHandler
        -barriers map[string]struct{}
        -summarizer SummarizeHandler
    }
    
    ContextToolsExecutor <|.. customExecutor
```

**Sources:** [backend/pkg/tools/tools.go:191-199](), [backend/pkg/tools/tools.go:1212-1226]()

## Tool Registry and Argument Parsing

Tools are registered globally or per-flow with strict JSON schemas. When an agent invokes a tool, arguments are passed as `json.RawMessage` and unmarshaled into strongly typed structs (`TerminalAction`, `FileAction`, `BrowserAction`, etc.) [backend/pkg/tools/terminal.go:135-170]().

To handle LLM output variations (such as extra quotes or minor schema drift), the argument parsing layer employs lenient unmarshaling strategies (e.g., custom string and file operation wrappers) [backend/pkg/tools/args.go:13-40]():
- **Inference Fallbacks**: If required fields like `action` are omitted, the terminal handler infers the action based on the presence of companion fields (e.g., `diff` implies `edit_file`, `content` implies `write_file`) [backend/pkg/tools/terminal.go:155-170]().
- **String Unwrapping**: Custom string types automatically strip extra JSON quotes if the model double-encodes parameters [backend/pkg/tools/terminal.go:147-158]().

**Sources:** [backend/pkg/tools/args.go:13-40](), [backend/pkg/tools/terminal.go:135-194]()

## Tool Availability and Validation

Tools implement the `Tool` interface with an `IsAvailable()` method to indicate whether they can be used [backend/pkg/tools/tools.go:75-78](). This allows graceful degradation when optional dependencies (like Docker or specific search engines) are missing.

```go
type Tool interface {
	Handle(ctx context.Context, name string, args json.RawMessage) (string, error)
	IsAvailable() bool
}
```

**Sources:** [backend/pkg/tools/tools.go:75-78]()

## Per-Agent Tool Configuration

Each agent type receives a different set of tools based on its role. The `FlowToolsExecutor` provides factory methods for specialized agent types, each assembling a customized `ContextToolsExecutor` [backend/pkg/tools/tools.go:201-274]().

### Configuration Structs

| Struct | Purpose |
|--------|---------|
| `AssistantExecutorConfig` | Configures Assistant with direct tools and flow management handlers [backend/pkg/tools/tools.go:215-225](). |
| `PrimaryExecutorConfig` | Configures the Primary agent with delegation handlers and barrier logic [backend/pkg/tools/tools.go:232-243](). |
| `CoderExecutorConfig` | Includes `CodeResult` barrier and delegation handlers [backend/pkg/tools/tools.go:250-256](). |
| `PentesterExecutorConfig` | Includes `HackResult` barrier and delegation handlers [backend/pkg/tools/tools.go:258-264](). |

**Sources:** [backend/pkg/tools/tools.go:201-274]()

## Barrier Functions and Task Completion

Barrier functions are special tools that signal task completion. When an agent calls a barrier function, the result is captured, and the sub-execution loop typically terminates [backend/pkg/tools/tools.go:198-203]().

| Agent Type | Barrier Function Handler | Constant Name |
|-----------|-------------------|---------------|
| **Primary** | `Barrier` | `FinalyToolName` ("done") |
| **Installer** | `MaintenanceResult` | `MaintenanceResultToolName` |
| **Coder** | `CodeResult` | `CodeResultToolName` |
| **Pentester** | `HackResult` | `HackResultToolName` |
| **Searcher** | `SearchResult` | `SearchResultToolName` |
| **Generator** | `SubtaskList` | `SubtaskListToolName` |

**Sources:** [backend/pkg/tools/tools.go:232-250](), [backend/pkg/tools/registry.go:12-54]()

## Log Providers and Observability

The orchestration system integrates with multiple log providers to ensure comprehensive observability during tool execution [backend/pkg/tools/tools.go:84-157]().

| Log Provider | Interface | Records |
|-------------|-----------|---------|
| `AgentLogProvider` | `AgentLogProvider` | Inter-agent communication and delegation results [backend/pkg/tools/tools.go:84-91](). |
| `MsgLogProvider` | `MsgLogProvider` | Tool call messages, thinking content, and result updates [backend/pkg/tools/tools.go:93-107](). |
| `SearchLogProvider` | `SearchLogProvider` | Queries and engine-specific results [backend/pkg/tools/tools.go:109-120](). |
| `TermLogProvider` | `TermLogProvider` | CLI command execution and output [backend/pkg/tools/tools.go:122-130](). |
| `VectorStoreLogProvider` | `VectorStoreLogProvider` | Vector search actions, filters, and query results [backend/pkg/tools/tools.go:132-144](). |
| `ToolCallLogProvider` | `ToolCallLogProvider` | Direct tool call metadata, success/failure status, and duration [backend/pkg/tools/tools.go:146-157](). |

**Sources:** [backend/pkg/tools/tools.go:84-157]()

---

# Page: Execution Environment Tools

# Execution Environment Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/cmd/installer/processor/docker.go](backend/cmd/installer/processor/docker.go)
- [backend/cmd/installer/wizard/models/docker_form.go](backend/cmd/installer/wizard/models/docker_form.go)
- [backend/docs/docker.md](backend/docs/docker.md)
- [backend/pkg/controller/assistant.go](backend/pkg/controller/assistant.go)
- [backend/pkg/controller/flow.go](backend/pkg/controller/flow.go)
- [backend/pkg/docker/client.go](backend/pkg/docker/client.go)
- [backend/pkg/docker/client_test.go](backend/pkg/docker/client_test.go)
- [backend/pkg/tools/terminal.go](backend/pkg/tools/terminal.go)
- [backend/pkg/tools/terminal_test.go](backend/pkg/tools/terminal_test.go)
- [backend/pkg/tools/tools.go](backend/pkg/tools/tools.go)
- [examples/guides/worker_node.md](examples/guides/worker_node.md)
- [examples/guides/worker_node/README.md](examples/guides/worker_node/README.md)
- [examples/guides/worker_node/authz.rego](examples/guides/worker_node/authz.rego)
- [examples/guides/worker_node/daemon.json](examples/guides/worker_node/daemon.json)
- [examples/guides/worker_node/dind-cleanup.service](examples/guides/worker_node/dind-cleanup.service)
- [examples/guides/worker_node/dind-cleanup.sh](examples/guides/worker_node/dind-cleanup.sh)
- [examples/guides/worker_node/dind-cleanup.timer](examples/guides/worker_node/dind-cleanup.timer)
- [examples/guides/worker_node/docker-dind-sock.sh](examples/guides/worker_node/docker-dind-sock.sh)
- [examples/guides/worker_node/docker-dind-tls.sh](examples/guides/worker_node/docker-dind-tls.sh)
- [examples/guides/worker_node/dockerd-entrypoint.sh](examples/guides/worker_node/dockerd-entrypoint.sh)
- [examples/guides/worker_node/policy-tests.sh](examples/guides/worker_node/policy-tests.sh)

</details>



## Purpose and Scope

Execution Environment Tools provide AI agents with direct, controlled access to an isolated runtime environment. These tools enable agents to execute shell commands and manipulate files within Docker containers specifically provisioned for each penetration testing flow. This page documents the implementation of the `terminal` and `file` tools, their integration with the Docker client, execution protocols (including synchronous and detached modes), sandbox hardening, and the logging mechanisms that ensure observability of all environment actions.

Sources: [backend/pkg/tools/terminal.go:48-58](), [backend/pkg/tools/terminal.go:125-194]()

---

## Environment Tool Architecture

The environment tools are implemented within the `terminal` struct, which satisfies the `Tool` interface [backend/pkg/tools/tools.go:76-78](). This single struct handles both `terminal` and `file` tool names by dispatching to internal methods based on the requested action.

### Code Entity Mapping

The following diagram bridges the natural language tool concepts to the specific Go structs and interfaces in the codebase.

```mermaid
graph TD
    subgraph "Code Entity Space (backend/pkg/tools/)"
        TerminalStruct["terminal struct<br/>(backend/pkg/tools/terminal.go:48-58)"]
        HandleMethod["Handle() method<br/>(backend/pkg/tools/terminal.go:125-194)"]
        ExecMethod["ExecCommand()<br/>(backend/pkg/tools/terminal.go:196-295)"]
        FileMethods["ReadFile() / WriteFile() / EditFile()<br/>(backend/pkg/tools/terminal.go:356-466)"]
        
        subgraph "Interfaces and Providers"
            DockerCli["docker.DockerClient interface<br/>(backend/pkg/docker/client.go:95-111)"]
            TLP["TermLogProvider interface<br/>(backend/pkg/tools/tools.go:123-133)"]
        end
    end

    subgraph "Natural Language Space"
        TerminalTool["'terminal' tool"]
        FileTool["'file' tool"]
        Docker["Docker Container"]
        Logs["Execution Logs"]
    end

    TerminalTool --> HandleMethod
    FileTool --> HandleMethod
    HandleMethod --> ExecMethod
    HandleMethod --> FileMethods
    
    ExecMethod --> DockerCli
    FileMethods --> DockerCli
    
    ExecMethod --> TLP
    
    DockerCli -.-> Docker
    TLP -.-> Logs
    
    TerminalStruct -- "implements" --> HandleMethod
```

Sources: [backend/pkg/tools/terminal.go:48-58](), [backend/pkg/tools/terminal.go:125-194](), [backend/pkg/tools/tools.go:76-78](), [backend/pkg/tools/tools.go:123-133]()

---

## Terminal Tool Implementation

The `terminal` tool allows agents to interact with a standard Linux shell inside an isolated container [backend/pkg/tools/terminal.go:196-212]().

### Command Execution Logic

Commands are executed via the Docker API's `Exec` functionality. The system supports two modes of execution:
1.  **Blocking (Synchronous):** The tool waits for the command to complete or hit a timeout before returning the output to the agent.
2.  **Detached (Asynchronous):** The command starts in the background. The tool returns immediately after a quick check to confirm the process started [backend/pkg/tools/terminal.go:34]() (500ms).

### Timeout Management
- **Default Timeout:** Configurable via `defaultExecTimeout` in the `terminal` struct [backend/pkg/tools/terminal.go:57]().
- **Hard Limit:** 3 hours (`maxExplicitExecCommandTimeout`) [backend/pkg/tools/terminal.go:32]().
- **Detached Survival:** Detached commands use `context.WithoutCancel(ctx)` to ensure they are not killed if the parent agent delegation times out [backend/pkg/tools/terminal.go:268]().

### Execution Flow Detail

```mermaid
sequenceDiagram
    participant T as terminal.Handle
    participant D as docker.DockerClient
    participant L as TermLogProvider
    
    T->>T: "Unmarshal TerminalAction"
    T->>L: "PutMsg (Stdin with ANSI styling)"
    T->>D: "IsContainerRunning?"
    T->>D: "ContainerExecCreate (sh -c command)"
    
    alt detach == true
        T->>T: "context.WithoutCancel(ctx)"
        Note right of T: "Start goroutine for execution"
        T-->>T: "Wait 500ms (Quick Check)"
        T->>T: "Return Command started in background"
    else detach == false
        T->>D: "ContainerExecAttach"
        D-->>T: "HijackedResponse (Reader)"
        T->>T: "io.Copy output to buffer"
        T->>L: "PutMsg (Stdout/Stderr)"
        T->>T: "Return output string"
    end
```

Sources: [backend/pkg/tools/terminal.go:32](), [backend/pkg/tools/terminal.go:34](), [backend/pkg/tools/terminal.go:57](), [backend/pkg/tools/terminal.go:125-295](), [backend/pkg/tools/terminal_test.go:159-203]()

---

## File Tool Implementation

The `file` tool manages file I/O within the container using the Docker API's `CopyToContainer` and `CopyFromContainer` methods, which utilize `tar` archives for data transfer [backend/pkg/docker/client.go:107-108]().

### Actions Supported
- **`read_file`**: Uses `CopyFromContainer` to retrieve a file, extracts it from the tar stream, and returns the content.
- **`write_file`**: Creates a tar archive containing the new content and uses `CopyToContainer` to write it to the specified path.
- **`edit_file`**: Performs a read-patch-write cycle. It retrieves the current file content, applies a unified diff, and writes the updated content back to the container.

### Intent Inference
If the LLM omits the `action` field, the system infers it based on the presence of other fields: `diff` implies `edit_file`, `content` implies `write_file`, and absence of both defaults to `read_file` [backend/pkg/tools/terminal.go:161-168]().

Sources: [backend/pkg/docker/client.go:107-108](), [backend/pkg/tools/terminal.go:161-168](), [backend/pkg/tools/terminal.go:356-466]()

---

## Docker Container Integration and Sandbox Hardening

PentAGI isolates execution workloads using the Docker engine wrapper defined in `backend/pkg/docker/client.go`. Each flow receives a dedicated primary terminal container and a persistent volume (`WorkerVolumeNameSuffix`) [backend/pkg/docker/client.go:34]() mounted at `/work` (`WorkFolderPathInContainer`) [backend/pkg/docker/client.go:33]().

### Container Integration and Hardening Mapping

The following diagram associates container orchestration components and security boundaries with their respective codebase implementations.

```mermaid
graph TD
    subgraph "Code Entity Space (backend/pkg/docker/)"
        ClientStruct["dockerClient struct<br/>(backend/pkg/docker/client.go:76-93)"]
        NewClient["NewDockerClient()<br/>(backend/pkg/docker/client.go:133)"]
        RunCont["RunContainer()<br/>(backend/pkg/docker/client.go:96)"]
        Ports["GetPrimaryContainerPorts()<br/>(backend/pkg/docker/client.go:121)"]
    end

    subgraph "Natural Language & Architecture Space"
        DockerDaemon["Docker Daemon / DinD"]
        Sandbox["Container Sandbox /work"]
        Security["OPA Authz + Seccomp Isolation"]
        PortAlloc["Deterministic Port Allocation"]
    end

    NewClient --> ClientStruct
    ClientStruct --> RunCont
    Ports --> PortAlloc
    
    RunCont -.-> DockerDaemon
    DockerDaemon -.-> Sandbox
    Sandbox -.-> Security
    PortAlloc -.-> DockerDaemon
```

### Sandbox Hardening & Worker Node Isolation
In distributed deployments, worker nodes can be isolated by pointing worker containers to a hardened Docker-in-Docker (DinD) daemon over TLS (`DOCKER_INSIDE_HOST`, `DOCKER_INSIDE_CERT_PATH`) [examples/guides/worker_node.md:3-44](). Security policies are enforced using:
- **OPA Authorization Plugin:** Gates container creation and execution requests (`authz.rego`) [examples/guides/worker_node.md:9]().
- **Seccomp Profile:** Restricts system calls at the kernel level (`seccomp.json`) [examples/guides/worker_node.md:10]().
- **Deterministic Port Allocation:** Allocates unique host ports per flow within a bounded window starting at `DOCKER_PORTS_BASE` (default `28000`) [backend/pkg/docker/client.go:121-131]() to prevent port conflicts across flows.

Sources: [backend/pkg/docker/client.go:33-131](), [backend/pkg/docker/client.go:76-111](), [backend/pkg/docker/client.go:133](), [examples/guides/worker_node.md:3-44]()

---

## Global Resource Management and Flow Files

Beyond per-flow container files, PentAGI maintains resource and file storage systems.

### Resource Storage Pattern
- **Physical Content:** Stored as `{DATA_DIR}/resources/{md5hash}.blob` for de-duplication across users and flows.
- **Path Sanitization:** Virtual paths are normalized and checked for parent directory traversal (`..`) to prevent escaping storage roots.

### Flow File System
Each flow has a dedicated data directory on the host: `{DATA_DIR}/flow-{id}-data/`, containing subdirectories for uploads, cached container files, and resources.

Sources: [backend/pkg/resources/resources.go:50-170](), [backend/pkg/flowfiles/files.go:81-95]()

---

## Observability and Logging

Every command execution and file modification is recorded via `TermLogProvider` and `ToolCallLogProvider` [backend/pkg/tools/tools.go:123-133]().

### Terminal Log Styling
The system applies ANSI color codes to logs to differentiate between agent input and system output in the UI:
- **Input Commands:** Bright Cyan (`\033[96m`) [backend/pkg/tools/terminal.go:37]().
- **System Messages:** Bright Green (`\033[92m`) [backend/pkg/tools/terminal.go:38]().

### Execution Result Wrapping
The `wrapCommandResult` function intercepts errors from the terminal or file tools. Instead of failing the entire agent loop, it logs the error to Langfuse as a warning and returns a descriptive string to the agent [backend/pkg/tools/terminal.go:101-123](). This allows the LLM to observe execution errors and attempt corrections.

Sources: [backend/pkg/tools/terminal.go:37-38](), [backend/pkg/tools/terminal.go:101-123](), [backend/pkg/tools/tools.go:123-133]()

---

# Page: Web & Browser Tools

# Web & Browser Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/pkg/providers/providers_test.go](backend/pkg/providers/providers_test.go)
- [backend/pkg/server/services/assistants.go](backend/pkg/server/services/assistants.go)
- [backend/pkg/server/services/flows.go](backend/pkg/server/services/flows.go)
- [backend/pkg/templates/prompts/enricher.tmpl](backend/pkg/templates/prompts/enricher.tmpl)
- [backend/pkg/templates/prompts/memorist.tmpl](backend/pkg/templates/prompts/memorist.tmpl)
- [backend/pkg/templates/prompts/pentester.tmpl](backend/pkg/templates/prompts/pentester.tmpl)
- [backend/pkg/templates/templates_test.go](backend/pkg/templates/templates_test.go)
- [backend/pkg/tools/args.go](backend/pkg/tools/args.go)
- [backend/pkg/tools/args_test.go](backend/pkg/tools/args_test.go)
- [backend/pkg/tools/browser.go](backend/pkg/tools/browser.go)
- [backend/pkg/tools/browser_test.go](backend/pkg/tools/browser_test.go)
- [backend/pkg/tools/graphiti_search.go](backend/pkg/tools/graphiti_search.go)
- [backend/pkg/tools/graphiti_search_test.go](backend/pkg/tools/graphiti_search_test.go)
- [examples/proposals/browseros_mcp_browser_backend.md](examples/proposals/browseros_mcp_browser_backend.md)
- [examples/proposals/headless_crawler_integration.md](examples/proposals/headless_crawler_integration.md)

</details>



This page details the web scraping, content extraction, and browser automation tools that enable AI agents to retrieve web page content, capture screenshots, and navigate web applications. The browser tool supports three primary content extraction modes (`markdown`, `html`, `links`) and parallel screenshot capture through a dual-scraper architecture capable of routing requests between public internet targets and private or local networks.

For related search and discovery tools, see [Search & Discovery Tools](8.4). For terminal execution and file manipulation tools, see [Execution Environment Tools](8.2).

## Browser Tool Architecture

The browser tool is implemented as a `Tool` interface handler [backend/pkg/tools/browser.go:71-78]() that processes browser-related function calls from AI agents. It manages flow-level context, executes content extraction and screenshot capture in parallel, and coordinates with external scraper microservices.

### Code Entity Mapping: Browser Tool Components

The following diagram bridges natural language concepts of browser operations to their concrete Go implementations in the codebase.

```mermaid
graph TB
    subgraph "Natural Language Space"
        AgentCall["Agent Browser Request"]
        MarkdownExt["Markdown Extraction"]
        HTMLExt["HTML Source Retrieval"]
        LinkExt["Link Discovery"]
        ScreenCap["Screenshot Capture"]
    end

    subgraph "Code Entity Space (backend/pkg/tools/browser.go)"
        BrowserStruct["struct browser"]
        NewBrowser["func NewBrowserTool()"]
        HandleMethod["func (b *browser) Handle()"]
        ContentMD["func (b *browser) ContentMD()"]
        ContentHTML["func (b *browser) ContentHTML()"]
        LinksMethod["func (b *browser) Links()"]
        GetScreenshot["func (b *browser) getScreenshot()"]
        ResolveURL["func (b *browser) resolveUrl()"]
        WrapResult["func (b *browser) wrapCommandResult()"]
    end

    subgraph "Data & Interface Structures (backend/pkg/tools/args.go & registry.go)"
        BrowserAction["type Browser struct"]
        SCP["interface ScreenshotProvider"]
    end

    AgentCall --> HandleMethod
    HandleMethod --> BrowserAction
    MarkdownExt --> ContentMD
    HTMLExt --> ContentHTML
    LinkExt --> LinksMethod
    ScreenCap --> GetScreenshot

    NewBrowser --> BrowserStruct
    HandleMethod --> ContentMD
    HandleMethod --> ContentHTML
    HandleMethod --> LinksMethod

    ContentMD --> ResolveURL
    ContentMD --> GetScreenshot
    ContentHTML --> ResolveURL
    ContentHTML --> GetScreenshot
    LinksMethod --> ResolveURL
    LinksMethod --> GetScreenshot

    WrapResult --> SCP
    HandleMethod --> WrapResult
```

Sources: `[backend/pkg/tools/browser.go:70-95]`, `[backend/pkg/tools/browser.go:130-186]`, `[backend/pkg/tools/args.go:47-54]()`

### Core Structure

The `browser` struct maintains execution context, data directories, scraper endpoints, and persistence providers:

| Field | Type | Purpose |
|-------|------|---------|
| `flowID` | `int64` | Identifies the penetration test flow serving this tool instance [backend/pkg/tools/browser.go:72]() |
| `taskID` | `*int64` | Optional task identifier for logging and traceability [backend/pkg/tools/browser.go:73]() |
| `subtaskID` | `*int64` | Optional subtask identifier for logging and traceability [backend/pkg/tools/browser.go:74]() |
| `dataDir` | `string` | Base filesystem directory for storing captured screenshots [backend/pkg/tools/browser.go:75]() |
| `scPrvURL` | `string` | Base URL of the private network scraper service [backend/pkg/tools/browser.go:76]() |
| `scPubURL` | `string` | Base URL of the public network scraper service [backend/pkg/tools/browser.go:77]() |
| `scp` | `ScreenshotProvider` | Interface for registering captured screenshots in the database [backend/pkg/tools/browser.go:78]() |

Sources: `[backend/pkg/tools/browser.go:70-78]()`

## Dual-Scraper Architecture

PentAGI uses a dual-scraper system to handle public internet URLs and private network targets (such as internal corporate networks, localhost, CTF environments, and development staging servers). 

### Network Classification Logic & Routing

The system classifies target URLs to determine whether to route requests through the public scraper or the private scraper.

```mermaid
graph TB
    subgraph "Natural Language Space"
        TargetAnalysis["Target URL Analysis"]
        PublicRouting["Public Internet Routing"]
        PrivateRouting["Internal/Local Network Routing"]
    end

    subgraph "Code Entity Space (backend/pkg/tools/browser.go)"
        ResolveURL["func (b *browser) resolveUrl()"]
        ParseURL["url.Parse(targetURL)"]
        SplitHost["net.SplitHostPort(u.Host)"]
        ParseIP["net.ParseIP(host)"]
        ResolveIP["net.ResolveIPAddr('ip', host)"]
        CheckZone["strings.HasSuffix(lowerHost, zone)"]
        LocalZonesList["var localZones []string"]
    end

    TargetAnalysis --> ResolveURL
    ResolveURL --> ParseURL
    ParseURL --> SplitHost
    SplitHost --> ParseIP
    ParseIP -->|"Not IP / Not Private"| ResolveIP
    SplitHost --> CheckZone
    CheckZone --> LocalZonesList

    ResolveIP -->|"Private/Loopback"| PrivateRouting
    ParseIP -->|"IsPrivate / IsLoopback"| PrivateRouting
    CheckZone -->|"Zone Match"| PrivateRouting
    ResolveIP -->|"Public"| PublicRouting
    ParseIP -->|"Public"| PublicRouting
```

Sources: `[backend/pkg/tools/browser.go:57-69]`, `[backend/pkg/tools/browser.go:285-335]()`

### Private Network Detection Details

The URL resolution function determines target network placement through three sequential inspection steps:
1. **Direct IP Parsing**: `net.ParseIP` evaluates the host component and tests `IsPrivate()` or `IsLoopback()`. [backend/pkg/tools/browser.go:299-301]()
2. **DNS Resolution**: If the host is a domain name, `net.ResolveIPAddr` resolves the address and verifies whether the resulting IP resides in private address spaces. [backend/pkg/tools/browser.go:303-305]()
3. **Local Zone Suffix Matching**: The host suffix is checked against predefined internal top-level domain zones (`localZones`). [backend/pkg/tools/browser.go:307-311]()

**Predefined Local Zones (`localZones`)**:
`.localdomain`, `.local`, `.lan`, `.htb`, `.dev`, `.test`, `.corp`, `.example`, `.invalid`, `.internal`, `.home.arpa`. [backend/pkg/tools/browser.go:57-69]()

Sources: `[backend/pkg/tools/browser.go:57-69]`, `[backend/pkg/tools/browser.go:296-313]()`

### Fallback Strategy

If a target classifies to a network tier whose scraper URL is unconfigured, the resolver falls back to the alternate scraper if available, preventing execution failures in partial deployments. [backend/pkg/tools/browser.go:320-335]()

Sources: `[backend/pkg/tools/browser.go:320-335]()`

## Browser Operations

The browser tool supports three extraction formats and concurrent screenshot capture.

### Operation Types

The `Browser` action schema defines valid actions and their outputs:

| Action | Constant | Output Format | Purpose |
|-------|----------|---------------|---------|
| Markdown | `markdown` | Clean Markdown text | Documentation review, text content analysis [backend/pkg/tools/browser.go:45-45]() |
| HTML | `html` | Raw HTML source | DOM inspection, form analysis, vulnerability checks [backend/pkg/tools/browser.go:46-46]() |
| Links | `links` | Markdown link list | Site mapping, target enumeration, path discovery [backend/pkg/tools/browser.go:47-47]() |

Sources: `[backend/pkg/tools/args.go:41-48]`, `[backend/pkg/tools/browser.go:172-185]()`

### Concurrent Execution Flow

Content extraction and screenshot capture execute concurrently using `sync.WaitGroup` to minimize latency.

```mermaid
sequenceDiagram
    participant H as Handle()
    participant M as ContentMD/HTML/Links()
    participant S as getScreenshot()
    participant SC as Scraper Service

    H->>M: Invoke action handler
    Note over M: wg.Add(2)
    par Fetch Content
        M->>SC: GET /{markdown|html|links}?url=...
    and Capture Screenshot
        M->>S: getScreenshot(url)
        S->>SC: GET /screenshot?url=...
    end
    Note over M: wg.Wait()
    M-->>H: Return content, screenshot name, error
```

Sources: `[backend/pkg/tools/browser.go:188-224]`, `[backend/pkg/tools/browser.go:260-275]()`

### Content Validation & Binary Detection

The tool validates content against minimum size thresholds to flag redirects or empty pages, and inspects URL extensions to detect binary resources:

| Constant | Value | Description |
|----------|-------|-------------|
| `minMdContentSize` | 50 bytes | Minimum valid markdown payload size [backend/pkg/tools/browser.go:26-26]() |
| `minHtmlContentSize` | 300 bytes | Minimum valid HTML payload size [backend/pkg/tools/browser.go:27-27]() |
| `minImgContentSize` | 2048 bytes | Minimum valid screenshot PNG size (2 KB) [backend/pkg/tools/browser.go:28-28]() |

Binary URLs (PDFs, archives, images, executables) matching suffixes in `nonHTMLExtensions` return descriptive content hints rather than size error messages. [backend/pkg/tools/browser.go:35-55]()

Sources: `[backend/pkg/tools/browser.go:25-55]()`

## Screenshot Management

Captured screenshots are persisted to disk and registered in the database.

### Storage Layout

Screenshots are saved under flow-specific directories using timestamped filenames:
- **Path Template**: `{dataDir}/screenshots/flow-{flowID}/{timestamp}.png` [backend/pkg/tools/browser.go:341-363]()
- **Filename Format**: `2006-01-02-15-04-05.png` [backend/pkg/tools/browser.go:341-363]()

Sources: `[backend/pkg/tools/browser.go:341-363]()`

## Error Handling & Observability

Errors encountered during browser operations are swallowed and converted into descriptive error strings returned to the agent, ensuring the task execution loop does not crash. Concurrently, warnings are emitted to Langfuse and Logrus. [backend/pkg/tools/browser.go:96-128]()

### Scraper HTTP Client Configuration

The scraper communication client is configured with relaxed TLS settings and extended timeouts for complex rendering:
- **Timeout**: 65 seconds [backend/pkg/tools/browser.go:495-495]()
- **TLS**: `InsecureSkipVerify: true` to support self-signed certificates on test targets [backend/pkg/tools/browser.go:497-497]()

Sources: `[backend/pkg/tools/browser.go:96-128]`, `[backend/pkg/tools/browser.go:494-499]()`

---

# Page: Search & Discovery Tools

# Search & Discovery Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/pkg/providers/assistant.go](backend/pkg/providers/assistant.go)
- [backend/pkg/providers/handlers.go](backend/pkg/providers/handlers.go)
- [backend/pkg/providers/providers_test.go](backend/pkg/providers/providers_test.go)
- [backend/pkg/server/services/assistants.go](backend/pkg/server/services/assistants.go)
- [backend/pkg/server/services/flows.go](backend/pkg/server/services/flows.go)
- [backend/pkg/templates/prompts/assistant.tmpl](backend/pkg/templates/prompts/assistant.tmpl)
- [backend/pkg/templates/prompts/enricher.tmpl](backend/pkg/templates/prompts/enricher.tmpl)
- [backend/pkg/templates/prompts/memorist.tmpl](backend/pkg/templates/prompts/memorist.tmpl)
- [backend/pkg/templates/prompts/pentester.tmpl](backend/pkg/templates/prompts/pentester.tmpl)
- [backend/pkg/templates/prompts/searcher.tmpl](backend/pkg/templates/prompts/searcher.tmpl)
- [backend/pkg/templates/templates.go](backend/pkg/templates/templates.go)
- [backend/pkg/templates/templates_test.go](backend/pkg/templates/templates_test.go)
- [backend/pkg/templates/validator/testdata.go](backend/pkg/templates/validator/testdata.go)
- [backend/pkg/tools/args.go](backend/pkg/tools/args.go)
- [backend/pkg/tools/args_test.go](backend/pkg/tools/args_test.go)
- [backend/pkg/tools/browser.go](backend/pkg/tools/browser.go)
- [backend/pkg/tools/browser_test.go](backend/pkg/tools/browser_test.go)
- [backend/pkg/tools/flow_manager.go](backend/pkg/tools/flow_manager.go)
- [backend/pkg/tools/flow_manager_test.go](backend/pkg/tools/flow_manager_test.go)
- [backend/pkg/tools/graphiti_search.go](backend/pkg/tools/graphiti_search.go)
- [backend/pkg/tools/graphiti_search_test.go](backend/pkg/tools/graphiti_search_test.go)

</details>



This page documents the search and discovery integrations available within PentAGI's tools framework. These components empower AI agents to retrieve intelligence from external web sources, query temporal knowledge graphs, extract web page content via dual-scraper architectures, and record search telemetry for observability and downstream reasoning.

---

## Overview & Available Integrations

PentAGI implements nine distinct search and discovery capabilities. Each tool targets specific information-gathering patterns, ranging from privacy-focused meta-search engines to specialized vulnerability databases and semantic knowledge graphs.

| Tool Name | Integration Type | Primary Use Case | Configuration Requirements |
|-----------|------------------|------------------|---------------------------|
| `duckduckgo` | HTML Scraping | Anonymous, privacy-focused general queries | Enabled flag only |
| `google` | API-based | Fast search queries with snippet extraction | API Key + CX Key |
| `tavily` | AI-optimized | Complex research queries with deep parsing | Tavily API Key |
| `perplexity` | LLM-backed | Deep research with LLM-augmented summaries | Perplexity API Key |
| `firecrawl` | Scraper / Search | Clean markdown extraction from complex web layouts | Firecrawl API Key / URL |
| `searxng` | Meta-search | Aggregated privacy-focused search results | SearXNG Instance URL |
| `sploitus` | Exploit DB | Security exploit research and vulnerability intelligence | Enabled flag only |
| `graphiti_search` | Knowledge Graph | Temporal and entity-relationship search over engagement memory | Graphiti Service URL |
| `browser` | Web Scraping | Direct page rendering and content extraction (Markdown, HTML, Links) | Scraper Service URL (`scPrvURL` / `scPubURL`) |

Sources: [backend/pkg/tools/graphiti_search.go:45-59](), [backend/pkg/tools/browser.go:71-95]()

---

## Architecture & Execution Flow

Search tools are managed by the execution orchestration layer (`flowToolsExecutor`) and bound to specialized agent prompt templates such as `pentester.tmpl`, `memorist.tmpl`, and `enricher.tmpl`.

### Diagram: Natural Language Space to Code Entity Space (Search Tool Dispatch)

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PromptPentester["pentester.tmpl"]
        PromptMemorist["memorist.tmpl"]
        PromptEnricher["enricher.tmpl"]
    end
    
    subgraph "CodeEntitySpace"
        Executor["flowToolsExecutor"]
        GraphitiTool["graphitiSearchTool"]
        BrowserTool["browser"]
        
        subgraph "Interfaces"
            SearcherIface["GraphitiSearcher"]
            ScreenshotIface["ScreenshotProvider"]
        end
    end
    
    subgraph "PersistenceAndExternalSpace"
        GraphitiSvc["Neo4j Graphiti Backend"]
        ScraperSvc["Playwright Scraper Container"]
        SearchLog["searchlogs DB Table"]
    end
    
    PromptPentester -->|"invokes search"| Executor
    PromptMemorist -->|"queries memory"| Executor
    PromptEnricher -->|"gathers context"| Executor
    
    Executor -->|"dispatches"| GraphitiTool
    Executor -->|"dispatches"| BrowserTool
    
    GraphitiTool -->|"implements"| SearcherIface
    SearcherIface -->|"HTTP RPC"| GraphitiSvc
    
    BrowserTool -->|"calls"| ScraperSvc
    BrowserTool -->|"records"| ScreenshotIface
    GraphitiTool -->|"logs"| SearchLog
```

Sources: [backend/pkg/templates/prompts/pentester.tmpl:21-28](), [backend/pkg/templates/prompts/enricher.tmpl:12-16](), [backend/pkg/tools/graphiti_search.go:117-144](), [backend/pkg/tools/browser.go:71-95]()

---

## Graphiti Knowledge Graph Search

The `graphitiSearchTool` provides agents with temporal episodic memory and entity relationship traversal for the active engagement [backend/pkg/tools/graphiti_search.go:117-123]().

### Search Implementation & Interface

The tool interacts with the backend via the `GraphitiSearcher` interface, which defines methods for various retrieval strategies [backend/pkg/tools/graphiti_search.go:34-43]():

- **`RecentContextSearch`**: Retrieves recent operational context within a specified time window (`recency_window`).
- **`SuccessfulToolsSearch`**: Identifies previously successful command executions or exploit patterns (`min_mentions`).
- **`EpisodeContextSearch`**: Pulls full agent reasoning and step logs for complex findings.
- **`EntityRelationshipsSearch`**: Traverses graph connections (e.g., matching IPs to discovered vulnerabilities) using a required `center_node_uuid`.
- **`TemporalWindowSearch`**: Scans records bounded by strict or loose timestamps (`time_start`, `time_end`).

Time parsing is resilient: `parseGraphitiTime` evaluates timestamps against `time.RFC3339` as well as alternative formats to tolerate minor formatting slips from LLM tool calls [backend/pkg/tools/graphiti_search.go:68-88]().

### Diagram: Knowledge Graph Search Flow

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AgentPrompt["Agent Reasoning in pentester.tmpl"]
    end
    
    subgraph "CodeEntitySpace"
        ToolHandle["graphitiSearchTool.Handle()"]
        TimeParser["parseGraphitiTime()"]
        Validator["Argument & State Validator"]
    end
    
    subgraph "CodeEntitySpace"
        ClientCall["GraphitiSearcher Interface"]
    end
    
    subgraph "PersistenceAndExternalSpace"
        GraphitiBackend["Graphiti Temporal Service"]
    end
    
    AgentPrompt -->|"JSON Arguments"| ToolHandle
    ToolHandle -->|"Validate Query"| Validator
    Validator -->|"Parse Timestamps"| TimeParser
    TimeParser -->|"Execute Query"| ClientCall
    ClientCall -->|"REST / gRPC"| GraphitiBackend
```

Sources: [backend/pkg/templates/prompts/pentester.tmpl:58-76](), [backend/pkg/tools/graphiti_search.go:34-88](), [backend/pkg/tools/graphiti_search.go:147-185]()

---

## Browser & Dual-Scraper Architecture

The `browser` tool handles direct webpage inspection, returning markdown-formatted content, raw HTML, or hyperlink collections [backend/pkg/tools/browser.go:71-95]().

### Scraper Selection & URL Resolution

The tool implements URL validation and content filtering:
- **Binary Content Protection**: `isBinaryURL` inspects URL path suffixes against `nonHTMLExtensions` (such as `.pdf`, `.zip`, `.png`, `.exe`) to prevent LLMs from trying to render binary blobs as text [backend/pkg/tools/browser.go:35-55]().
- **Dual-Scraper Infrastructure**: Routes requests between private internal targets (`scPrvURL`) and public internet endpoints (`scPubURL`).

### Screenshot & Logging Integration

Every successful page navigation triggers asynchronous screenshot capture via `ScreenshotProvider` [backend/pkg/tools/browser.go:123-126](). Errors are caught and handled by `wrapCommandResult`, which logs execution state to Langfuse and the database without failing the entire agent loop [backend/pkg/tools/browser.go:97-128]().

Sources: [backend/pkg/tools/browser.go:35-78](), [backend/pkg/tools/browser.go:97-186]()

---

## Search Logging & Observability

All search actions executed by tools like `duckduckgo`, `sploitus`, and `graphiti_search` log activity through the search logging layer [backend/pkg/tools/tools.go:107-118](). 

Key benefits of this subsystem include:
1. **Auditability**: Maintaining a complete record of queries sent to third-party providers.
2. **Cost Management**: Tracking API consumption for metered providers (e.g., Tavily, Perplexity).
3. **Traceability**: Nesting search observations under Langfuse spans via `obs.Observer` to visualize retrieval context during agent execution.

Sources: [backend/pkg/tools/graphiti_search.go:174-183](), [backend/pkg/tools/tools.go:107-118]()

---

# Page: Tool Logging & Observability

# Tool Logging & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/pkg/controller/aslog.go](backend/pkg/controller/aslog.go)
- [backend/pkg/controller/msglog.go](backend/pkg/controller/msglog.go)
- [backend/pkg/observability/langfuse/helpers.go](backend/pkg/observability/langfuse/helpers.go)
- [backend/pkg/observability/langfuse/helpers_test.go](backend/pkg/observability/langfuse/helpers_test.go)

</details>



This page covers tool log providers (`SearchLog`, `VectorStoreLog`, `TermLog`, `ScreenshotLog`), agent context tracking, and Langfuse integration within PentAGI. For information about the tool execution system itself, see [Tool Orchestration System](8.1).

## Overview

The tool logging system captures detailed information about every tool execution, including:
- **Execution parameters**: Tool names, arguments, and configurations.
- **Agent context**: Parent and current agent types executing the tool.
- **Results and errors**: Tool outputs, error messages, and status codes.
- **Performance metrics**: Execution duration, token usage, and costs (via Langfuse).
- **Rich metadata**: Timestamps, flow/task/subtask associations, and custom attributes.

All tool activities are logged to both PostgreSQL (for persistence and querying) and Langfuse (for real-time observability and analytics). The system uses a provider pattern to abstract logging concerns from tool implementations.

## Log Provider Architecture

### Provider Interfaces

The system defines specialized log provider interfaces in `backend/pkg/tools/tools.go`, each handling a specific category of tool operations. These interfaces decouple the tool logic from the database storage layer.

| Provider Interface | Purpose | Database Table | Primary Use Cases |
|-------------------|---------|----------------|-------------------|
| `ScreenshotProvider` | Browser screenshot storage | `screenshots` | Browser tool captures [backend/pkg/tools/tools.go:68-70]() |
| `AgentLogProvider` | Inter-agent delegation logs | `agentlogs` | Agent-to-agent calls [backend/pkg/tools/tools.go:72-79]() |
| `MsgLogProvider` | Message chain events | `msglogs` | LLM interactions, thinking logs [backend/pkg/tools/tools.go:81-95]() |
| `SearchLogProvider` | External search queries | `searchlogs` | Google, DuckDuckGo, Tavily, etc. [backend/pkg/tools/tools.go:97-108]() |
| `TermLogProvider` | Terminal I/O operations | `termlogs` | Command execution, file operations [backend/pkg/tools/tools.go:110-118]() |
| `VectorStoreLogProvider` | Vector database operations | `vecstorelogs` | Memory, code, answer, guide storage/retrieval [backend/pkg/tools/tools.go:120-132]() |

Sources: [backend/pkg/tools/tools.go:68-132]()

### Flow Log Workers

The logging logic is implemented by specialized worker classes that manage the persistence of messages and results. The `flowAssistantLogWorker` handles logs specifically for agent assistants, supporting streaming and caching.

```mermaid
graph TB
    subgraph "Code Entity: flowAssistantLogWorker [backend/pkg/controller/aslog.go]"
        FALW["flowAssistantLogWorker"]
        DB["db: database.Querier"]
        SC["streamCache: LRU"]
        PUB["pub: subscriptions.FlowPublisher"]
    end
    
    subgraph "Operations [backend/pkg/controller/aslog.go]"
        PM["PutMsg()"]
        PFAM["PutFlowAssistantMsg()"]
        SFAM["StreamFlowAssistantMsg()"]
        UMR["UpdateMsgResult()"]
    end
    
    subgraph "Data Storage"
        DB_AL[("Table: assistantlogs")]
    end
    
    FALW --> PM & PFAM & SFAM & UMR
    PM --> DB
    PFAM --> DB
    UMR --> DB
    DB --> DB_AL
    PM -.-> PUB
    UMR -.-> PUB
```

Sources: [backend/pkg/controller/aslog.go:54-76](), [backend/pkg/controller/aslog.go:78-159]()

## Agent Context Tracking

### AgentContext Structure

Every tool execution carries agent context metadata that tracks the delegation hierarchy. The system uses `database.MsgchainType` to identify agents like `coder`, `pentester`, `searcher`, and `memorist` [backend/pkg/tools/tools.go:47-54]().

### Agent Context in Logging

Tools retrieve agent context before logging to capture the delegation chain. When a log is recorded, the `initiator` (parent agent) and `executor` (current agent) are both stored to maintain the trace [backend/pkg/tools/tools.go:75, 100-101, 123-124]().

The `flowMsgLogWorker` manages the association between logs and the task hierarchy (Flow, Task, Subtask).

| Log Level | Function | Association |
|-----------|----------|-------------|
| Flow | `PutFlowMsg` | `FlowID` only [backend/pkg/controller/msglog.go:95-104]() |
| Task | `PutTaskMsg` | `FlowID`, `TaskID` [backend/pkg/controller/msglog.go:118-128]() |
| Subtask | `PutSubtaskMsg` | `FlowID`, `TaskID`, `SubtaskID` [backend/pkg/controller/msglog.go:145-153]() |

Sources: [backend/pkg/controller/msglog.go:82-166](), [backend/pkg/tools/tools.go:47-132]()

## Langfuse Observability Integration

PentAGI integrates with Langfuse for advanced LLM tracing and analytics. The implementation uses structured helpers to map internal data types to Langfuse API requirements.

### Ingestion Event Types

The system supports a wide range of Langfuse ingestion events defined in `backend/pkg/observability/langfuse/helpers.go`.

| Event Constant | Langfuse Action |
|----------------|-----------------|
| `ingestionCreateTrace` | `trace-create` |
| `ingestionCreateGeneration` | `generation-create` |
| `ingestionCreateSpan` | `span-create` |
| `ingestionCreateScore` | `score-create` |
| `ingestionPutLog` | `sdk-log` |
| `ingestionCreateAgent` | `agent-create` |
| `ingestionCreateTool` | `tool-create` |

Sources: [backend/pkg/observability/langfuse/helpers.go:21-37]()

### Usage and Cost Tracking

The `GenerationUsage` struct tracks token counts and costs. It calculates `TotalCost` by summing `InputCost` and `OutputCost` and converts internal units to Langfuse strings.

```mermaid
graph LR
    subgraph "Data Mapping [backend/pkg/observability/langfuse/helpers.go]"
        GU["GenerationUsage struct"]
        GU_IN["Input (int)"]
        GU_OUT["Output (int)"]
        GU_INC["InputCost (*float64)"]
        GU_OUTC["OutputCost (*float64)"]
        GU_UNIT["Unit (GenerationUsageUnit)"]
    end

    subgraph "Langfuse API Entity"
        IU["api.IngestionUsage"]
        IU_TOTAL["Total = Input + Output"]
        IU_TC["TotalCost = Sum(Costs)"]
        IU_U["Unit (e.g., 'TOKENS')"]
    end

    GU -->|ToLangfuse()| IU
    GU_IN & GU_OUT --> IU_TOTAL
    GU_INC & GU_OUTC --> IU_TC
    GU_UNIT --> IU_U
```

Sources: [backend/pkg/observability/langfuse/helpers.go:124-159](), [backend/pkg/observability/langfuse/helpers_test.go:152-213]()

### Model Parameter Mapping

The `ModelParameters` struct captures LLM settings like `Temperature`, `TopP`, and `MaxTokens`. When converting to Langfuse metadata, `MaxTokens` defaults to the string `"inf"` if unset.

| Parameter | Logic | Code Pointer |
|-----------|-------|--------------|
| `MaxTokens` | Returns `inf` if `nil` | [backend/pkg/observability/langfuse/helpers.go:215-217]() |
| `Temperature` | Formatted to 1 decimal place | [backend/pkg/observability/langfuse/helpers.go:201-203]() |
| `JSONMode` | Boolean flag | [backend/pkg/observability/langfuse/helpers.go:192]() |

Sources: [backend/pkg/observability/langfuse/helpers.go:161-242](), [backend/pkg/observability/langfuse/helpers_test.go:215-238]()

## Real-time Updates via Subscriptions

PentAGI uses a GraphQL subscription system to push log updates to the frontend in real-time. The `flowAssistantLogWorker` and `flowMsgLogWorker` trigger these broadcasts immediately after database operations.

| Worker Trigger | Publisher Method | Target Table |
|----------------|------------------|--------------|
| `aslw.putMsg` | `AssistantLogAdded` | `assistantlogs` [backend/pkg/controller/aslog.go:203]() |
| `aslw.UpdateMsgResult` | `AssistantLogUpdated` | `assistantlogs` [backend/pkg/controller/aslog.go:156]() |
| `mlw.putMsg` | `MessageLogAdded` | `msglogs` [backend/pkg/controller/msglog.go:210]() |
| `mlw.UpdateMsgResult` | `MessageLogUpdated` | `msglogs` [backend/pkg/controller/msglog.go:187]() |

Sources: [backend/pkg/controller/aslog.go:119-208](), [backend/pkg/controller/msglog.go:168-212]()

---

# Page: Knowledge Management

# Knowledge Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/pkg/database/knowledge.sql.go](backend/pkg/database/knowledge.sql.go)
- [backend/pkg/database/knowledge/knowledge.go](backend/pkg/database/knowledge/knowledge.go)
- [backend/pkg/database/knowledge/knowledge_test.go](backend/pkg/database/knowledge/knowledge_test.go)
- [backend/pkg/graph/context_test.go](backend/pkg/graph/context_test.go)
- [backend/pkg/graph/schema.resolvers_test.go](backend/pkg/graph/schema.resolvers_test.go)
- [backend/pkg/server/services/knowledge_test.go](backend/pkg/server/services/knowledge_test.go)
- [backend/sqlc/models/knowledge.sql](backend/sqlc/models/knowledge.sql)

</details>



This document provides a high-level overview of PentAGI's knowledge management systems, which empower AI agents to store, retrieve, and leverage persistent institutional memory across penetration testing engagements. The platform implements two complementary systems: **pgvector-backed vector stores** for semantic search of reusable artifacts (guides, code snippets, and technical answers), and **Graphiti knowledge graphs** for episodic and temporal memory of execution traces.

For details on how agents invoke these capabilities during execution, see [Agent Execution & Tool Calling](#7.2). For more on the tool execution layer, see [Tools Framework](#8).

---

## System Architecture

PentAGI coordinates knowledge persistence through a central interface defined as `KnowledgeStore` [backend/pkg/database/knowledge/knowledge.go:37-54](), backed by PostgreSQL tables such as `langchain_pg_embedding` [backend/sqlc/models/knowledge.sql:7-10](). The system separates long-term semantic knowledge from short-term episodic memory, ensuring agents can share learnings globally or scope them to specific users and flows.

### Diagram: Knowledge Store Architecture Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        direction TB
        A["AdminDocumentFilter"]
        B["UserScopedQuery"]
        C["VectorSimilaritySearch"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        D["knowledgeStore (*knowledgeStore)"]
        E["NewKnowledgeStore(db, store, embedder, newKnp, maxBytes)"]
        F["SearchKnowledgeDocuments(ctx, arg)"]
        G["langchain_pg_embedding"]
    end

    A --> D
    B --> D
    C --> F
    D --> E
    F --> G
```
**Sources:** [backend/pkg/database/knowledge/knowledge.go:37-95](), [backend/sqlc/models/knowledge.sql:105-124]()

---

## Vector Store & Embeddings

PentAGI uses PostgreSQL with `pgvector` for vector storage and semantic similarity search. The `knowledgeStore` implementation computes embeddings via configured `embeddings.Embedder` instances and queries the database using cosine distance operators [backend/pkg/database/knowledge/knowledge.go:56-62](). Documents are categorized using a `doc_type` field stored inside the metadata JSON column (`cmetadata`) [backend/pkg/database/knowledge/knowledge.go:96-114]().

For deep technical documentation, including embedding generation, document storage strategies, and metadata filtering, see [Vector Store & Embeddings](#9.1).

### Diagram: Agent Tool Execution to Vector Store Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        direction TB
        NL1["SearchGuideTool"]
        NL2["StoreCodeTool"]
        NL3["SearchAnswerTool"]
    end

    subgraph "CodeEntitySpace"
        direction TB
        CE1["database/knowledge.KnowledgeStore"]
        CE2["database.InsertKnowledgeDocumentParams"]
        CE3["langchain_pg_embedding"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE1
    CE1 --> CE3
    CE2 --> CE3
```
**Sources:** [backend/pkg/database/knowledge/knowledge.go:37-54](), [backend/sqlc/models/knowledge.sql:120-137]()

---

## Memory Tools & Document Types

Agents interact with the semantic memory system via specialized tools (`guide`, `code`, `search`, and `memory`) [backend/pkg/database/knowledge/knowledge.go:96-114](). These tools enforce strict metadata schemas, categorize content by `doc_type`, and perform automatic content anonymization before saving artifacts to the database. The frontend provides a dedicated management UI enabling users to inspect, filter, rename, and delete knowledge documents.

For full details on tool categorization, CRUD APIs, anonymization pipelines, and UI integration, see [Memory Tools & Document Types](#9.2).

**Sources:** [backend/pkg/database/knowledge/knowledge.go:96-114](), [backend/sqlc/models/knowledge.sql:24-34]()

---

## Graphiti Knowledge Graph

In addition to vector-based semantic search, PentAGI integrates **Graphiti** with Neo4j to maintain a temporal knowledge graph. This subsystem records episodic memory, tracking agent reasoning chains, tool execution outcomes, and entity relationships across dynamic penetration testing tasks.

For comprehensive documentation on Graphiti integration, Neo4j configuration, and temporal search patterns (`EpisodeContextSearch`, `SuccessfulToolsSearch`, etc.), see [Graphiti Knowledge Graph](#9.3).

**Sources:** [backend/pkg/database/knowledge/knowledge.go:37-54]()

---

# Page: Vector Store & Embeddings

# Vector Store & Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [backend/cmd/etester/main.go](backend/cmd/etester/main.go)
- [backend/cmd/ftester/main.go](backend/cmd/ftester/main.go)
- [backend/cmd/installer/processor/pg.go](backend/cmd/installer/processor/pg.go)
- [backend/cmd/pentagi/main.go](backend/cmd/pentagi/main.go)
- [backend/docs/database.md](backend/docs/database.md)
- [backend/pkg/database/knowledge.sql.go](backend/pkg/database/knowledge.sql.go)
- [backend/pkg/database/knowledge/knowledge.go](backend/pkg/database/knowledge/knowledge.go)
- [backend/pkg/database/knowledge/knowledge_test.go](backend/pkg/database/knowledge/knowledge_test.go)
- [backend/pkg/graph/context_test.go](backend/pkg/graph/context_test.go)
- [backend/pkg/graph/schema.resolvers_test.go](backend/pkg/graph/schema.resolvers_test.go)
- [backend/pkg/observability/otelclient.go](backend/pkg/observability/otelclient.go)
- [backend/pkg/observability/otelclient_test.go](backend/pkg/observability/otelclient_test.go)
- [backend/pkg/server/services/knowledge_test.go](backend/pkg/server/services/knowledge_test.go)
- [backend/sqlc/models/knowledge.sql](backend/sqlc/models/knowledge.sql)

</details>



## Purpose and Scope

This document describes PentAGI's vector store and embedding system, which provides semantic memory capabilities for AI agents. The system uses PostgreSQL with the `pgvector` extension to store and retrieve embeddings across four document types: memories, code samples, answers, and guides. Agents use similarity search to access relevant information from previous tasks and store new knowledge for future retrieval.

For information about the agent system that uses these memory tools, see [7. AI Agent System](). For details about LLM providers and configuration, see [5. LLM Provider System]().

Sources: [backend/pkg/database/knowledge/knowledge.go:37-67](), [backend/docs/database.md:5-11]()

## System Architecture

The vector store system enables AI agents to maintain persistent, searchable knowledge across flow executions. Each document is embedded using a configured embedding provider and stored in `pgvector` with metadata for filtering and retrieval.

### High-Level Architecture

```mermaid
graph TB
    subgraph "AI Agent Layer"
        Agent["AI Agent<br/>(Flow Provider)"]
        MemoryTool["Memory Tool<br/>backend/pkg/tools/memory.go"]
        CodeTool["Code Tool<br/>backend/pkg/tools/code.go"]
        SearchTool["Search/Answer Tool<br/>backend/pkg/tools/search.go"]
        GuideTool["Guide Tool<br/>backend/pkg/tools/guide.go"]
    end
    
    subgraph "Knowledge Management"
        KStore["KnowledgeStore<br/>backend/pkg/database/knowledge/knowledge.go"]
        KProvider["KnowledgeProvider<br/>interface"]
    end
    
    subgraph "Vector Store Layer"
        PgvectorStore["pgvector.Store<br/>(langchaingo)"]
        Embedder["Embedding Provider<br/>embeddings.New()"]
    end
    
    subgraph "Storage Layer"
        PgVector["PostgreSQL + pgvector<br/>langchain_pg_embedding"]
        Collections["langchain_pg_collection"]
    end
    
    Agent --> MemoryTool
    Agent --> CodeTool
    Agent --> SearchTool
    Agent --> GuideTool
    
    MemoryTool --> PgvectorStore
    CodeTool --> PgvectorStore
    SearchTool --> PgvectorStore
    GuideTool --> PgvectorStore

    MemoryTool --> KProvider
    CodeTool --> KProvider
    SearchTool --> KProvider
    GuideTool --> KProvider

    KProvider --> KStore
    KStore --> PgvectorStore
    
    PgvectorStore --> Embedder
    PgvectorStore --> PgVector
    PgvectorStore --> Collections
```

Sources: [backend/pkg/database/knowledge/knowledge.go:37-67](), [backend/docs/database.md:5-12]()

## pgvector Store Integration

PentAGI uses the `pgvector.Store` from the `langchaingo` library to interface with PostgreSQL's `pgvector` extension. The store manages document embeddings, similarity search, and metadata filtering. A shared `pgxpool.Pool` is initialized at startup and passed to vector stores to reuse database connections efficiently [backend/cmd/pentagi/main.go:143-159]().

### Store Initialization

The vector store is initialized during flow provider creation with the following components:

| Component | Description | Configuration Source |
|-----------|-------------|---------------------|
| Connection Pool | Shared PostgreSQL connection pool | `cfg.PgxPool` via [backend/cmd/pentagi/main.go:143-159]() |
| Embedding Provider | Generates embeddings for text | `embeddings.New(cfg)` via [backend/cmd/etester/main.go:103-106]() |
| Table Names | Database tables for storage | `langchain_pg_embedding`, `langchain_pg_collection` |
| Pre-delete Collection | Cleanup behavior | `false` (preserve data) |

**Database Tables:**
- `langchain_pg_embedding`: Stores vector embeddings, textual content, and JSON metadata (`cmetadata`).
- `langchain_pg_collection`: Groups embeddings into named collections (typically `'langchain'`).

Sources: [backend/cmd/pentagi/main.go:143-159](), [backend/cmd/etester/main.go:25-28]()

## Embedding Generation

Embeddings are generated using a configured embedding provider that supports multiple backends. The embedding system converts text documents into high-dimensional vectors for semantic similarity comparison.

### Embedding Provider Configuration

The embedding provider is configured via environment variables and supports backends such as OpenAI, Ollama, and custom endpoints [backend/cmd/etester/main.go:103-106]().

### Embedding Process Flow

```mermaid
sequenceDiagram
    participant Agent
    participant Tool as "memory.go"
    participant KStore as "knowledgeStore"
    participant Store as "pgvector.Store"
    participant Embedder as "embeddings.Embedder"
    participant DB as "database.Querier"
    
    Agent->>Tool: Store document (question, content)
    Tool->>KStore: CreateDocument(ctx, userID, input)
    KStore->>Embedder: EmbedQuery(text)
    Embedder-->>KStore: Vector embedding
    KStore->>DB: InsertKnowledgeDocument(params)
    DB-->>KStore: UUID
    KStore-->>Tool: KnowledgeDocument
    Tool-->>Agent: "stored successfully"
```

Sources: [backend/pkg/database/knowledge/knowledge.go:51-59](), [backend/sqlc/models/knowledge.sql:1-10]()

## Document Types and Metadata Schema

The vector store categorizes documents using a `doc_type` metadata field, enabling specialized search and retrieval for different knowledge types.

### Document Type Classification

| doc_type | Source File | Purpose | Additional Metadata |
|----------|-------------|---------|---------------------|
| `memory` | `backend/pkg/tools/memory.go` | Agent facts and observations | `tool_name`, `tool_description` |
| `code` | `backend/pkg/tools/code.go` | Code samples and examples | `code_lang`, `question`, `description` |
| `answer` | `backend/pkg/tools/search.go` | Q&A pairs and solutions | `answer_type`, `question` |
| `guide` | `backend/pkg/tools/guide.go` | How-to guides and procedures | `guide_type`, `question` |

### Metadata Schema

The `knowledgeMeta` struct mirrors the flat JSON stored in `langchain_pg_embedding.cmetadata` [backend/pkg/database/knowledge/knowledge.go:100-114]():

```go
type knowledgeMeta struct {
	DocType     string `json:"doc_type,omitempty"`
	UserID      int64  `json:"user_id,omitempty"`
	FlowID      *int64 `json:"flow_id,omitempty"`
	TaskID      *int64 `json:"task_id,omitempty"`
	SubtaskID   *int64 `json:"subtask_id,omitempty"`
	Question    string `json:"question,omitempty"`
	Description string `json:"description,omitempty"`
	GuideType   string `json:"guide_type,omitempty"`
	AnswerType  string `json:"answer_type,omitempty"`
	CodeLang    string `json:"code_lang,omitempty"`
	PartSize    int    `json:"part_size,omitempty"`
	TotalSize   int    `json:"total_size,omitempty"`
	Manual      bool   `json:"manual,omitempty"`
}
```

Sources: [backend/pkg/database/knowledge/knowledge.go:100-114]()

## Similarity Search Operations

Similarity search retrieves documents based on semantic similarity to a query, using cosine similarity on vector embeddings [backend/sqlc/models/knowledge.sql:105-145]().

### Similarity Search Implementation

The backend implements both general and user-scoped vector search via `sqlc` generated queries [backend/sqlc/models/knowledge.sql:105-145]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        Query["Search Query Text"]
    end
    
    subgraph "Vector Space"
        Embedder["embeddings.Embedder"]
        Vec["Float32 Vector"]
    end
    
    subgraph "Code Entity Space"
        SQ["database.SearchKnowledgeDocuments"]
        SUQ["database.SearchUserKnowledgeDocuments"]
        DB["PostgreSQL pgvector langchain_pg_embedding"]
    end
    
    Query --> Embedder
    Embedder --> Vec
    Vec --> SQ
    Vec --> SUQ
    SQ --> DB
    SUQ --> DB
```

Sources: [backend/sqlc/models/knowledge.sql:105-145](), [backend/pkg/database/knowledge/knowledge.go:81-86]()

### Filter Fallback Strategy

For memory searches with specific `task_id` or `subtask_id` filters, the system implements a fallback mechanism:
1. **Primary search**: Search with all filters (`flow_id`, `doc_type`, `task_id`, `subtask_id`).
2. **Fallback search**: If no results, search with only `flow_id` and `doc_type`.

Sources: [backend/pkg/database/knowledge/knowledge.go:44-50]()

## Knowledge Management Store

The `KnowledgeStore` interface in `backend/pkg/database/knowledge/knowledge.go` provides a high-level API for knowledge operations, abstracting the underlying vector store and database.

### Key Methods

- `CreateDocument`: Truncates text to `maxEmbeddingBytes`, generates an embedding via `embeddings.Embedder`, and inserts it into PostgreSQL [backend/pkg/database/knowledge/knowledge.go:52-52]().
- `SearchDocuments`: Executes `SearchKnowledgeDocuments` similarity search and returns documents with scores [backend/pkg/database/knowledge/knowledge.go:44-44]().
- `DeleteDocument`: Removes documents by UUID [backend/pkg/database/knowledge/knowledge.go:57-58]().

Sources: [backend/pkg/database/knowledge/knowledge.go:40-59]()

## Observability and Logging

The vector store system integrates with observability frameworks for LLM tracing and maintains database logs for tool usage tracking.

### Observability Integration

Similarity search operations and retrievers are tracked via observation tools and telemetry clients [backend/pkg/observability/otelclient.go:38-44]().

### Database Logging

All vector store operations are logged to database log tables to track which agents access specific documents and queries [backend/pkg/database/knowledge/knowledge_test.go:117-125]().

Sources: [backend/pkg/observability/otelclient.go:38-44](), [backend/pkg/database/knowledge/knowledge_test.go:117-125]()

## Testing and Utilities

### etester

The embedding tester (`backend/cmd/etester/main.go`) provides several commands for vector store management [backend/cmd/etester/main.go:135-155]():

| Command | Purpose |
|---------|---------|
| `test` | Test embedding provider and pgvector connection |
| `info` | Display statistics about the embedding database |
| `flush` | Delete all documents from the embedding database |
| `reindex` | Recalculate embeddings for all documents |
| `search` | Search for documents in the embedding database |

Sources: [backend/cmd/etester/main.go:135-155]()

### Knowledge Tests

The system includes comprehensive tests for the `KnowledgeStore` implementation (`backend/pkg/database/knowledge/knowledge_test.go`), using mocks for the database and vector store to validate retrieval and storage logic.

Sources: [backend/pkg/database/knowledge/knowledge_test.go:1-125]()

---

# Page: Memory Tools & Document Types

# Memory Tools & Document Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/pkg/database/knowledge.sql.go](backend/pkg/database/knowledge.sql.go)
- [backend/pkg/database/knowledge/knowledge.go](backend/pkg/database/knowledge/knowledge.go)
- [backend/pkg/database/knowledge/knowledge_test.go](backend/pkg/database/knowledge/knowledge_test.go)
- [backend/pkg/graph/context_test.go](backend/pkg/graph/context_test.go)
- [backend/pkg/graph/schema.resolvers_test.go](backend/pkg/graph/schema.resolvers_test.go)
- [backend/pkg/server/services/knowledge_test.go](backend/pkg/server/services/knowledge_test.go)
- [backend/sqlc/models/knowledge.sql](backend/sqlc/models/knowledge.sql)
- [frontend/e2e/fixtures/auth.ts](frontend/e2e/fixtures/auth.ts)
- [frontend/e2e/fixtures/test.ts](frontend/e2e/fixtures/test.ts)
- [frontend/e2e/mocks/cassettes/smoke.ts](frontend/e2e/mocks/cassettes/smoke.ts)
- [frontend/e2e/specs/smoke.spec.ts](frontend/e2e/specs/smoke.spec.ts)
- [frontend/e2e/specs/visual/routes.spec.ts-snapshots/flows-5-dark-visual-linux.png](frontend/e2e/specs/visual/routes.spec.ts-snapshots/flows-5-dark-visual-linux.png)
- [frontend/e2e/specs/visual/routes.spec.ts-snapshots/flows-5-light-visual-linux.png](frontend/e2e/specs/visual/routes.spec.ts-snapshots/flows-5-light-visual-linux.png)
- [frontend/e2e/specs/visual/routes.spec.ts-snapshots/knowledges-light-visual-linux.png](frontend/e2e/specs/visual/routes.spec.ts-snapshots/knowledges-light-visual-linux.png)
- [frontend/src/features/knowledges/knowledge-form-blocker.test.tsx](frontend/src/features/knowledges/knowledge-form-blocker.test.tsx)
- [frontend/src/features/knowledges/knowledge-form-helpers.test.tsx](frontend/src/features/knowledges/knowledge-form-helpers.test.tsx)
- [frontend/src/features/knowledges/knowledge-form.test.tsx](frontend/src/features/knowledges/knowledge-form.test.tsx)
- [frontend/src/features/knowledges/knowledge-layout.tsx](frontend/src/features/knowledges/knowledge-layout.tsx)
- [frontend/src/pages/knowledges/knowledge.tsx](frontend/src/pages/knowledges/knowledge.tsx)
- [frontend/src/pages/settings/settings-provider.test.tsx](frontend/src/pages/settings/settings-provider.test.tsx)

</details>



**Purpose**: This page documents the vector store memory tools (`memory`, `code`, `search`/`answer`, `guide`) that provide semantic search and storage capabilities for AI agents. Each tool implements a distinct document type with specific metadata schemas, CRUD operations, anonymization controls, and storage strategies backed by `pgvector`.

**Scope**: Covers the implementation of each memory tool, their `doc_type` categorization system, metadata schemas, search/store operations, the GraphQL and UI CRUD pipeline, anonymization integration, and vector store integration. For Graphiti knowledge graph integration, see [9.3]().

## Document Type Taxonomy & Storage Strategies

PentAGI implements four distinct document types in the `pgvector` vector store (`langchain_pg_embedding`), each partitioning the vector space for precise agent retrieval.

| Document Type | Tool Name | Primary Use Case | Storage Trigger | Search Context |
|--------------|-----------|------------------|-----------------|----------------|
| `memory` | `search_in_memory` | General execution history and facts | Implicit (via `memorist` agent) | Assistant agents, cross-flow context |
| `code` | `search_code`, `store_code` | Reusable code implementations | `coder` agent discoveries | Code development tasks |
| `answer` | `search_answer`, `store_answer` | Cached search results | `searcher` agent findings | External search queries |
| `guide` | `search_guide`, `store_guide` | Methodologies and procedures | `installer`/`pentester` discoveries | Installation, configuration, pentesting |

**Sources**: [backend/pkg/database/knowledge/knowledge.go:100-114](), [frontend/e2e/fixtures/auth.ts:118-125]()

### Document Type Routing and Filtering

All vector store tools apply a strict `doc_type` filter during `SimilaritySearch` operations to prevent cross-contamination of contexts across domains.

**Natural Language Space to Code Entity Space: Document Routing**
```mermaid
graph TB
    VectorStore["pgvector.Store<br/>(langchain_pg_embedding table)"]
    
    subgraph "Document Type Partitions"
        MemoryDocs["doc_type: 'memory'<br/>General facts and history"]
        CodeDocs["doc_type: 'code'<br/>+ code_lang filter"]
        AnswerDocs["doc_type: 'answer'<br/>+ answer_type filter"]
        GuideDocs["doc_type: 'guide'<br/>+ guide_type filter"]
    end
    
    VectorStore --> MemoryDocs
    VectorStore --> CodeDocs
    VectorStore --> AnswerDocs
    VectorStore --> GuideDocs
    
    MemoryDocs --> SearchInMemory["search_in_memory<br/>(backend/pkg/tools/memory.go)"]
    CodeDocs --> SearchCode["search_code<br/>(backend/pkg/tools/code.go)"]
    AnswerDocs --> SearchAnswer["search_answer<br/>(backend/pkg/tools/search.go)"]
    GuideDocs --> SearchGuide["search_guide<br/>(backend/pkg/tools/guide.go)"]
```
**Sources**: [backend/pkg/database/knowledge/knowledge.go:154-185]()

---

## Memory Tool (`search_in_memory`)

The memory tool provides semantic search across general execution history and facts stored by the `memorist` agent. It is primarily used by `assistant` agents for cross-task context retrieval.

### Memory Search Operation
The memory tool executes hierarchical queries with fallback from task-specific to flow-wide results if specific filters yield no matches.

**Memory Search Data Flow**
```mermaid
graph TB
    SearchRequest["search_in_memory action"]
    BuildFilters["Build filters:<br/>flow_id + doc_type='memory'"]
    AddTaskFilters["Add task_id/subtask_id<br/>if provided in SearchInMemoryAction"]
    SpecificSearch["pgvector.SimilaritySearch<br/>(threshold: 0.2, limit: 3)"]
    SpecificFound{"Results found?"}
    GlobalSearch["Fallback: Remove task/subtask filters"]
    GlobalFound{"Results found?"}
    FormatResults["Format results with<br/>match scores + metadata"]
    NoResults["Return: 'nothing found in memory store'"]
    LogOperation["VectorStoreLogProvider.PutLog"]
    
    SearchRequest --> BuildFilters
    BuildFilters --> AddTaskFilters
    AddTaskFilters --> SpecificSearch
    SpecificSearch --> SpecificFound
    SpecificFound -->|Yes| FormatResults
    SpecificFound -->|No| GlobalSearch
    GlobalSearch --> GlobalFound
    GlobalFound -->|Yes| FormatResults
    GlobalFound -->|No| NoResults
    FormatResults --> LogOperation
    NoResults --> LogOperation
```
**Sources**: [backend/pkg/database/knowledge/knowledge.go:35-60]()

---

## Code, Answer, and Guide Tools

Specialized tools handle domain-specific knowledge retrieval and persistence, enforcing structured metadata tags.

### Code Tool (`search_code`, `store_code`)
The `code` tool handles retrieval and persistence of source code snippets. The `code_lang` metadata parameter acts as both a vector-store partition filter and a markdown formatting tag.

### Answer Tool (`search_answer`, `store_answer`)
The `answer` tool caches search results and external API queries, using `answer_type` categories to organize retrieved data.

### Guide Tool (`search_guide`, `store_guide`)
The `guide` tool stores technical methodologies and deployment guides, filtering via `guide_type` tags for `installer` and `pentester` agents.

**Natural Language Space to Code Entity Space: Tool Execution Mapping**
```mermaid
graph LR
    Agent["AI Agent<br/>(Coder/Pentester/Searcher)"]
    Executor["ContextToolsExecutor<br/>(backend/pkg/tools/tools.go)"]
    CodeTool["code.Handle<br/>(backend/pkg/tools/code.go)"]
    GuideTool["guide.Handle<br/>(backend/pkg/tools/guide.go)"]
    SearchTool["search.Handle<br/>(backend/pkg/tools/search.go)"]
    Store["KnowledgeStore<br/>(backend/pkg/database/knowledge)"]

    Agent --> Executor
    Executor --> CodeTool
    Executor --> GuideTool
    Executor --> SearchTool
    CodeTool --> Store
    GuideTool --> Store
    SearchTool --> Store
```
**Sources**: [backend/pkg/database/knowledge/knowledge.go:78-95]()

---

## Knowledge CRUD UI & GraphQL API

PentAGI provides a frontend interface and GraphQL backend for managing knowledge documents manually.

### Backend `KnowledgeStore` Interface
The backend database layer is managed by the `KnowledgeStore` interface defined in `backend/pkg/database/knowledge/knowledge.go`:

```go
type KnowledgeStore interface {
	ListDocuments(ctx context.Context, filter *model.KnowledgeFilter, withContent bool) ([]*model.KnowledgeDocument, error)
	GetDocument(ctx context.Context, id string) (*model.KnowledgeDocument, error)
	SearchDocuments(ctx context.Context, query string, filter *model.KnowledgeFilter, limit int) ([]*model.KnowledgeDocumentWithScore, error)
	ListUserDocuments(ctx context.Context, userID int64, filter *model.KnowledgeFilter, withContent bool) ([]*model.KnowledgeDocument, error)
	GetUserDocument(ctx context.Context, userID int64, id string) (*model.KnowledgeDocument, error)
	SearchUserDocuments(ctx context.Context, userID int64, query string, filter *model.KnowledgeFilter, limit int) ([]*model.KnowledgeDocumentWithScore, error)
	CreateDocument(ctx context.Context, userID int64, input model.CreateKnowledgeDocumentInput) (*model.KnowledgeDocument, error)
	UpdateDocument(ctx context.Context, userID int64, id string, input model.UpdateKnowledgeDocumentInput) (*model.KnowledgeDocument, error)
	UpdateUserDocument(ctx context.Context, userID int64, id string, input model.UpdateKnowledgeDocumentInput) (*model.KnowledgeDocument, error)
	DeleteDocument(ctx context.Context, userID int64, id string) error
	DeleteUserDocument(ctx context.Context, userID int64, id string) error
}
```
**Sources**: [backend/pkg/database/knowledge/knowledge.go:40-59]()

### Frontend Form & Validation
The React component `Knowledge` (`frontend/src/pages/knowledges/knowledge.tsx`) coordinates fetching and mutation calls using Apollo Client (`KnowledgeDocumentDocument`), while `KnowledgeForm` validates payload values using Zod schemas.

**UI to Database Data Flow**
```mermaid
graph LR
    UI["Knowledge<br/>(frontend/src/pages/knowledges/knowledge.tsx)"]
    Form["KnowledgeForm<br/>(React Hook Form)"]
    Mapper["formValuesToUpdateInput<br/>(Dirty Flags Check)"]
    GraphQL["UpdateKnowledgeDocument<br/>(GraphQL Mutation)"]
    Backend["KnowledgeStore.UpdateDocument<br/>(Go)"]
    DB["langchain_pg_embedding"]

    UI --> Form
    Form --> Mapper
    Mapper --> GraphQL
    GraphQL --> Backend
    Backend --> DB
```
**Sources**: [frontend/src/pages/knowledges/knowledge.tsx:24-90](), [backend/pkg/database/knowledge/knowledge.go:51-54]()

---

## Anonymization Subsystem

Knowledge documents containing sensitive target identifiers can be sanitized before persistence or storage. The frontend UI enforces the `anonymize.call` privilege check, disabling the anonymize action when the user role lacks authorization.

- **Privilege Gate**: `anonymize.call` is verified via `useUser()` hook in frontend components [frontend/src/features/knowledges/knowledge-form.test.tsx:32-34]().
- **Access Control List**: Admin and privileged roles include `anonymize.call` as part of their default permission set [frontend/e2e/fixtures/auth.ts:125-125]().

**Sources**: [frontend/src/features/knowledges/knowledge-form.test.tsx:32-34](), [frontend/e2e/fixtures/auth.ts:125-125]()

---

# Page: Graphiti Knowledge Graph

# Graphiti Knowledge Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/cmd/installer/loader/loader.go](backend/cmd/installer/loader/loader.go)
- [backend/cmd/installer/loader/loader_test.go](backend/cmd/installer/loader/loader_test.go)
- [backend/cmd/installer/wizard/models/graphiti_form.go](backend/cmd/installer/wizard/models/graphiti_form.go)
- [examples/graphiti/custom.yaml](examples/graphiti/custom.yaml)
- [examples/graphiti/gemini.yaml](examples/graphiti/gemini.yaml)
- [examples/graphiti/openai.yaml](examples/graphiti/openai.yaml)
- [examples/neo4j/conf/apoc.conf](examples/neo4j/conf/apoc.conf)

</details>



The Graphiti Temporal Knowledge Graph is PentAGI's institutional memory system that stores complete execution history and discovered entities across all penetration testing engagements. Unlike vector stores that provide semantic similarity search for reusable methodologies (see [9.1]()), Graphiti maintains a temporal graph of what actually happened—every agent response, tool execution, discovered vulnerability, and entity relationship—enabling agents to avoid redundant work and leverage historical context.

## System Architecture & Deployment

The integration utilizes a specialized client to communicate with an external or embedded Graphiti service. The Go backend implements a `GraphitiSearcher` interface and a corresponding tool wrapper to manage communication and specific search patterns required by AI agents.

Deployments can be configured via the installer TUI wizard (`GraphitiFormModel`) [backend/cmd/installer/wizard/models/graphiti_form.go:50-56]() which supports embedded, external, or disabled modes [backend/cmd/installer/wizard/models/graphiti_form.go:70-74](). Neo4j powers the graph backend, configured using static plugin rules such as APOC settings [examples/neo4j/conf/apoc.conf:1-11]().

### Natural Language to Code Entity Space: Search Execution

```mermaid
graph TB
    subgraph "Natural Language Space (LLM Reasoning)"
        Prompt["System Prompt Context<br/>(pentester.tmpl)"]
        SearchQuery["'What was the result of the<br/>nmap scan on 192.168.1.100?'"]
    end

    subgraph "Code Entity Space (backend/pkg/tools/graphiti_search.go)"
        Tool["graphitiSearchTool struct"]
        Handle["Handle(ctx, name, args)"]
        Action["GraphitiSearchAction struct"]
        Client["GraphitiSearcher Interface"]
    end

    subgraph "External Graphiti Service"
        API["REST API Endpoint"]
        Neo4j[("Neo4j Graph Database")]
    end

    Prompt -.->|"Triggers Tool Call"| SearchQuery
    SearchQuery -->|"JSON Args"| Tool
    Tool --> Handle
    Handle -->|"Unmarshal"| Action
    Handle -->|"Method Dispatch"| Client
    Client -->|"HTTP Request"| API
    API --> Neo4j
```
**Sources:** [backend/pkg/tools/graphiti_search.go:116-140](), [backend/pkg/templates/prompts/pentester.tmpl:58-76]()

### Natural Language to Code Entity Space: Configuration & Wizard Management

```mermaid
graph TB
    subgraph "User & Environment Space"
        UserChoice["Wizard Deployment Choice<br/>(Embedded / External / Disabled)"]
        EnvFile[".env Configuration File"]
    end

    subgraph "Code Entity Space (backend/cmd/installer)"
        FormModel["GraphitiFormModel struct<br/>(wizard/models/graphiti_form.go)"]
        Loader["LoadEnvFile function<br/>(loader/loader.go)"]
        Config["Config Struct Parser<br/>(caarlos0/env/v10)"]
    end

    subgraph "Graph Service Runtime"
        Neo4jConf["APOC Configuration<br/>(examples/neo4j/conf/apoc.conf)"]
        GraphitiYAML["Provider Profiles<br/>(examples/graphiti/*.yaml)"]
    end

    UserChoice -->|"Renders Fields"| FormModel
    FormModel -->|"Updates"| EnvFile
    EnvFile -->|"Parsed by"| Loader
    Loader -->|"Maps to"| Config
    Config -->|"Initializes"| GraphitiYAML
    Neo4jConf -->|"Mounts to"| Neo4j[("Neo4j Container")]
```
**Sources:** [backend/cmd/installer/wizard/models/graphiti_form.go:50-86](), [backend/cmd/installer/loader/loader.go:24-49](), [examples/neo4j/conf/apoc.conf:1-11]()

## Implementation Details

### The Graphiti Search Tool
The `graphitiSearchTool` [backend/pkg/tools/graphiti_search.go:117-123]() implements the standard `Tool` interface. It requires a `flowID`, `groupID`, and a `GraphitiSearcher` client implementation.

When an agent calls the tool, the `Handle` function [backend/pkg/tools/graphiti_search.go:147-210]() performs the following:
1.  **Availability Check**: Verifies if the service is enabled via `IsAvailable()` [backend/pkg/tools/graphiti_search.go:142-144]().
2.  **Argument Parsing**: Unmarshals `json.RawMessage` into a `GraphitiSearchAction` [backend/pkg/tools/graphiti_search.go:157-161]().
3.  **Observability**: Creates a new Langfuse observation/retriever trace to track the search performance and cost [backend/pkg/tools/graphiti_search.go:174-192]().
4.  **Error Handling**: Implements graceful degradation. If the Graphiti server returns a 5xx error or a network timeout, the tool returns a descriptive string to the LLM instead of failing the entire agent loop [backend/pkg/tools/graphiti_search.go:212-230]().

**Sources:** [backend/pkg/tools/graphiti_search.go:116-230](), [backend/pkg/tools/graphiti_search_test.go:102-120]()

### Search Types and Parameters
The system supports seven distinct search types, each mapping to a specific retrieval strategy in the knowledge graph [backend/pkg/tools/graphiti_search.go:34-43]():

| Search Type | Code Constant / Method | Description |
| :--- | :--- | :--- |
| `recent_context` | `RecentContextSearch` | Retrieves recent discovery and tool outputs within a `recency_window` (e.g., "6h", "24h") [backend/pkg/tools/graphiti_search.go:91-96](). |
| `successful_tools`| `SuccessfulToolsSearch`| Filters for tool executions that resulted in success, helping agents find working command syntax [backend/pkg/tools/graphiti_search.go:40](). |
| `episode_context` | `EpisodeContextSearch` | Returns the full reasoning and output of a specific agent "episode" or task [backend/pkg/tools/graphiti_search.go:39](). |
| `entity_relationships`| `EntityRelationshipsSearch`| Given a `center_node_uuid`, explores the graph neighbors up to a `max_depth` [backend/pkg/tools/graphiti_search.go:37](). |
| `temporal_window` | `TemporalWindowSearch` | Searches for events between specific `time_start` and `time_end` timestamps [backend/pkg/tools/graphiti_search.go:36](). |
| `entity_by_label` | `EntityByLabelSearch` | Filters entities by specific labels (e.g., "Host", "Vulnerability") [backend/pkg/tools/graphiti_search.go:42](). |
| `diverse_results` | `DiverseResultsSearch` | Uses a `diversity_level` (low/medium/high) to find varied approaches to a problem [backend/pkg/tools/graphiti_search.go:38](). |

**Sources:** [backend/pkg/tools/graphiti_search.go:34-114](), [backend/pkg/templates/prompts/pentester.tmpl:78-111]()

## Data Model & Taxonomy

To ensure consistency in the graph, agents are instructed to use a strict taxonomy for nodes and edges when querying or interpreting results [backend/pkg/templates/prompts/pentester.tmpl:72-76]().

### Node Labels (PascalCase)
*   `Host`, `Port`, `Service`, `WebApp`, `Endpoint`
*   `Account`, `Credential`, `ValidAccess`, `PrivChange`
*   `Vulnerability`, `Misconfiguration`, `Capability`
*   `Tool`, `ToolExecution`, `Artifact`, `Evidence`, `Attempt`, `AttackTechnique`

### Edge Types (UPPER_SNAKE_CASE)
*   `HAS_PORT`, `RUNS_SERVICE`, `HOSTS_APP`, `HAS_ENDPOINT`
*   `DETECTED_VULNERABILITY` -> `CONFIRMED_VULNERABILITY` -> `HAS_VULNERABILITY`
*   `AUTHENTICATES_TO`, `YIELDED_ACCESS`, `ESCALATED_VIA`, `PIVOTED_TO`, `ATTEMPTED_ON`

**Sources:** [backend/pkg/templates/prompts/pentester.tmpl:72-76](), [backend/pkg/templates/prompts/memorist.tmpl:50-54]()

## Agent Integration Flow

The integration is primarily used by the **Pentester**, **Memorist**, and **Enricher** agents.

### Pentester Protocol
The Pentester is instructed to `ALWAYS search Graphiti FIRST` to check execution history and avoid redundant work [backend/pkg/templates/prompts/pentester.tmpl:39]().

```mermaid
sequenceDiagram
    participant Agent as Pentester Agent
    participant Tool as Graphiti Tool
    participant Graph as Graphiti Service

    Agent->>Tool: search(type="recent_context", query="nmap results")
    Tool->>Graph: POST /search/recent-context
    Graph-->>Tool: { "nodes": [...], "episodes": [...] }
    Tool-->>Agent: "Recent discovery shows ports 80, 443 open on..."
    
    Note over Agent: Agent decides to skip scanning and proceed to exploitation
```
**Sources:** [backend/pkg/templates/prompts/pentester.tmpl:37-53]()

### Memorist and Enricher Roles
*   **Memorist**: Acts as the archivist, splitting complex user questions into multiple Graphiti and Vector Store queries to build a comprehensive historical timeline [backend/pkg/templates/prompts/memorist.tmpl:21-30]().
*   **Enricher**: Uses Graphiti to provide supplementary context to the "Adviser" agent, specifically focusing on what agents actually did and discovered during the current engagement [backend/pkg/templates/prompts/enricher.tmpl:27-33]().

**Sources:** [backend/pkg/templates/prompts/memorist.tmpl:32-48](), [backend/pkg/templates/prompts/enricher.tmpl:100-109]()

## Configuration & Testing

### Provider Configuration
Graphiti requires an LLM for graph extraction and query processing. Configuration examples for OpenAI, Gemini, and custom endpoints are provided in the codebase:
*   **OpenAI**: Uses `gpt-5.6-luna` with `json: true` and `reasoning: effort: low` [examples/graphiti/openai.yaml:1-9]().
*   **Gemini**: Uses `gemini-3.5-flash-lite` with `temperature: 1.0` [examples/graphiti/gemini.yaml:1-6]().
*   **Custom**: Uses models like `Qwen/Qwen3.6-27B-FP8` with `extra_body` chat template configurations [examples/graphiti/custom.yaml:1-17]().

### Robustness Features
*   **Time Parsing**: The `parseGraphitiTime` function handles multiple formats (`RFC3339`, `2006-01-02T15:04:05`, etc.) to tolerate LLM hallucinations regarding timestamp formatting [backend/pkg/tools/graphiti_search.go:68-88]().
*   **Payload Capping**: Non-2xx response bodies are truncated to 512 bytes via `maxGraphitiResponsePreviewBytes` to prevent large error pages from exhausting the agent's context window [backend/pkg/tools/graphiti_search.go:22-26]().

**Sources:** [examples/graphiti/openai.yaml:1-17](), [examples/graphiti/gemini.yaml:1-11](), [examples/graphiti/custom.yaml:1-17](), [backend/pkg/tools/graphiti_search.go:22-88](), [backend/pkg/tools/graphiti_search_test.go:122-141]()

---

# Page: Observability & Monitoring

# Observability & Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/pkg/observability/obs.go](backend/pkg/observability/obs.go)
- [backend/pkg/observability/obs_test.go](backend/pkg/observability/obs_test.go)

</details>



## Purpose and Scope

This document provides an overview of PentAGI's comprehensive observability and monitoring infrastructure, which tracks system behavior, LLM interactions, performance metrics, and operational health across all components. The observability stack enables detailed analysis of AI agent execution, cost tracking, performance debugging, and system health monitoring.

For specific implementation details, see:
- **LLM-specific tracing and analytics**: [Langfuse LLM Analytics](#10.1) — Explains the integration with Langfuse for tracing agent chains, retrievers, and token costs.
- **System metrics and distributed tracing**: [OpenTelemetry & Metrics Stack](#10.2) — Documents the OTEL Collector, VictoriaMetrics, and Grafana dashboards for infrastructure monitoring.
- **Usage Analytics & Cost Tracking**: [Usage Analytics & Cost Tracking](#10.3) — Details how token usage and provider costs are aggregated and reported.

Sources: [backend/pkg/observability/obs.go:80-123]()

## Architecture Overview

PentAGI implements a multi-layered observability architecture combining LLM-specific analytics with traditional infrastructure monitoring via OpenTelemetry. The system captures three primary data streams: LLM interactions (prompts, completions, reasoning), application metrics (latency, throughput, resource usage), and system logs (errors, warnings, debug traces).

### Observability Data Flow

The following diagram bridges the high-level observability concepts to the specific code entities responsible for data generation and collection.

```mermaid
graph TB
    subgraph "Application Layer (Code Entity Space)"
        Observer["Observer Instance<br/>backend/pkg/observability/obs.go"]
        InitObs["InitObserver()<br/>backend/pkg/observability/obs.go"]
    end
    
    subgraph "Observability Abstraction"
        ObserverInt["Observability Interface<br/>backend/pkg/observability/obs.go"]
        Tracer["Tracer Interface<br/>backend/pkg/observability/obs.go"]
        Meter["Meter Interface<br/>backend/pkg/observability/obs.go"]
        LangfuseInf["Langfuse Interface<br/>backend/pkg/observability/obs.go"]
    end
    
    subgraph "Export & Collection"
        TelemetryClient["Telemetry Client<br/>backend/pkg/observability/obs.go"]
        LangfuseClient["Langfuse Client<br/>backend/pkg/observability/obs.go"]
    end
    
    InitObs --> Observer
    Observer --> ObserverInt
    ObserverInt --> Tracer
    ObserverInt --> Meter
    ObserverInt --> LangfuseInf
    
    Tracer --> TelemetryClient
    Meter --> TelemetryClient
    LangfuseInf --> LangfuseClient
```

Sources: [backend/pkg/observability/obs.go:80-143]()

## Observability Stack Components

### Core Components

The system relies on a set of specialized backends to handle different telemetry types. The observer orchestrates logging, tracing, and metrics collection through a unified interface definition [backend/pkg/observability/obs.go:80-88]().

| Component | Purpose | Implementation | Default Port |
|-----------|---------|-----------------|--------------|
| **Langfuse** | LLM tracing, prompt versioning, and cost analytics | `Langfuse` interface | 3000, 4000 |
| **OpenTelemetry** | Unified collection of traces, metrics, and logs | `Tracer`, `Meter`, `Collector` | 8148 |
| **VictoriaMetrics** | High-performance storage for time-series metrics | TSDB | - |
| **Grafana** | Centralized dashboard for infrastructure metrics | Visualization | 3000 |
| **Jaeger** | Distributed tracing backend for request flow visualization | Tracing Backend | - |

### Deployment Configuration

The observability stack is modular and managed via Docker Compose profiles. Users can enable specific monitoring profiles for local or production deployments, initializing telemetry sinks through `InitObserver` [backend/pkg/observability/obs.go:149-189]().

Sources: [backend/pkg/observability/obs.go:80-88](), [backend/pkg/observability/obs.go:149-189]()

## Integration Points

### Observer Pattern Implementation

PentAGI uses a unified `Observability` interface in `backend/pkg/observability/obs.go` that combines `Meter`, `Tracer`, `Collector`, and `Langfuse` capabilities [backend/pkg/observability/obs.go:80-88](). This interface is initialized via `InitObserver`, which sets up global OpenTelemetry providers and the Langfuse observer [backend/pkg/observability/obs.go:149-189]().

```mermaid
graph LR
    subgraph "Instrumentation Points"
        Agent["Agent Logic"]
        Tool["Tool Execution"]
        API["API Requests"]
    end

    subgraph "Observability Interface"
        NewSpan["NewSpan()"]
        NewObs["NewObservation()"]
        Meter["Meter Providers"]
    end

    Agent --> NewObs
    Tool --> NewSpan
    API --> NewSpan

    NewObs --> Langfuse["Langfuse Ingestion"]
    NewSpan --> OTEL["OTLP Exporter"]
```

### Context Management

The system tracks observations through Go's `context.Context`. 
- **OTEL Tracing**: Spans are managed via `NewSpan` and `NewSpanWithParent`, allowing distributed tracing across service boundaries [backend/pkg/observability/obs.go:95-103]().
- **Langfuse Tracing**: Observations are instantiated via `NewObservation` to capture agent and tool execution metadata [backend/pkg/observability/obs.go:90-92]().
- **Graceful Shutdown**: The observer provides `Flush`, `Drain`, and `Shutdown` methods to ensure all buffered telemetry is safely exported before process termination [backend/pkg/observability/obs.go:81-83]().

Sources: [backend/pkg/observability/obs.go:80-123](), [backend/pkg/observability/obs.go:149-189]()

## Observability Data Types

### Captured Metrics

PentAGI captures comprehensive observability data across multiple dimensions through its metric and trace interfaces:

**LLM Interaction & Tracing**
- **Observations**: Managed via the `Langfuse` interface supporting custom observation contexts [backend/pkg/observability/obs.go:90-92]().
- **Tracing Spans**: Created using `Tracer` with support for different `SpanKind` values (Internal, Server, Client, Producer, Consumer) [backend/pkg/observability/obs.go:49-76]().

**Application Metrics**
- **Counters, Gauges, and Histograms**: Provided via the `Meter` interface for int64 and float64 metrics [backend/pkg/observability/obs.go:108-123]().
- **Resource Collectors**: System and Go runtime metric collection handled via `Collector` [backend/pkg/observability/obs.go:125-133]().

Sources: [backend/pkg/observability/obs.go:49-133]()

---

# Page: Langfuse LLM Analytics

# Langfuse LLM Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [backend/cmd/installer/wizard/controller/controller.go](backend/cmd/installer/wizard/controller/controller.go)
- [backend/cmd/installer/wizard/locale/locale.go](backend/cmd/installer/wizard/locale/locale.go)
- [backend/cmd/installer/wizard/models/server_settings_form.go](backend/cmd/installer/wizard/models/server_settings_form.go)
- [backend/docs/config.md](backend/docs/config.md)
- [backend/docs/installer/installer-troubleshooting.md](backend/docs/installer/installer-troubleshooting.md)
- [backend/pkg/config/config.go](backend/pkg/config/config.go)
- [backend/pkg/config/config_test.go](backend/pkg/config/config_test.go)
- [backend/pkg/observability/langfuse/helpers.go](backend/pkg/observability/langfuse/helpers.go)
- [backend/pkg/observability/langfuse/helpers_test.go](backend/pkg/observability/langfuse/helpers_test.go)
- [docker-compose-langfuse.yml](docker-compose-langfuse.yml)
- [docker-compose.yml](docker-compose.yml)
- [examples/guides/installation_configuration.md](examples/guides/installation_configuration.md)

</details>



## Purpose and Scope

This document details the Langfuse integration in PentAGI, which provides comprehensive observability and analytics for Large Language Model (LLM) interactions. Langfuse captures token usage, latency metrics, conversation traces, and cost tracking across all LLM providers configured in the system. This page covers the Langfuse deployment architecture, backend integration patterns, and data collection mechanisms.

For general observability infrastructure including metrics, logs, and distributed traces, see [OpenTelemetry & Metrics Stack](). For information about how observability integrates with the Go backend, see [Usage Analytics & Cost Tracking]().

Sources: [backend/pkg/observability/langfuse/noop_test.go:14-23](), [backend/pkg/observability/obs.go:1-735]()

---

## System Overview

Langfuse serves as PentAGI's dedicated LLM analytics platform, tracking every interaction with AI providers (OpenAI, Anthropic, Gemini, Bedrock, Ollama, DeepSeek, and custom providers). The system captures hierarchical traces that mirror the agent execution flow, enabling detailed analysis of:

- Token consumption and associated costs per provider and model
- Response latency and throughput metrics
- Conversation quality and agent behavior patterns
- Error rates and failure modes across different LLM operations
- Usage patterns by agent type and task category

The Langfuse stack is **optional** in PentAGI deployments [docker-compose-langfuse.yml:1-130](). When disabled, the system falls back to a `noopObserver` [backend/pkg/observability/langfuse/noop_test.go:18]() that maintains API compatibility without collecting telemetry.

Sources: [backend/pkg/observability/langfuse/noop_test.go:14-23](), [docker-compose-langfuse.yml:1-130]()

---

## Langfuse Stack Architecture

### Deployment Components

The Langfuse deployment consists of integrated services defined in `docker-compose-langfuse.yml` that provide a complete analytics platform:

Title: Langfuse Infrastructure Deployment
```mermaid
graph TB
    subgraph "PentAGI_Core"
        PA["PentAGI_Backend<br/>Go_Application<br/>Port_8443"]
    end
    
    subgraph "Langfuse_Stack"
        LFWeb["langfuse-web<br/>Next.js_UI<br/>Port_4000<br/>Image:_langfuse/langfuse:3"]
        LFWorker["langfuse-worker<br/>Background_Tasks<br/>Port_3030<br/>Image:_langfuse/langfuse-worker:3"]
        
        LFPG[("langfuse-postgres<br/>Metadata_DB<br/>Port_5432<br/>Image:_postgres:16")]
        LFCH[("langfuse-clickhouse<br/>Analytics_DB<br/>Port_8123/9000<br/>Image:_clickhouse/clickhouse-server:24")]
        LFRedis[("langfuse-redis<br/>Queue_&_Cache<br/>Port_6379<br/>Image:_redis:7")]
        LFMinio[("langfuse-minio<br/>S3_Storage<br/>Port_9000<br/>Image:_minio/minio")]
    end
    
    subgraph "Networks"
        PentNet["pentagi-network"]
        LFNet["langfuse-network"]
    end
    
    PA -->|"OTLP_Traces<br/>LLM_Events"| LFWeb
    LFWeb --> LFPG
    LFWeb --> LFCH
    LFWeb --> LFRedis
    LFWeb --> LFMinio
    
    LFWorker --> LFPG
    LFWorker --> LFCH
    LFWorker --> LFRedis
    LFWorker --> LFMinio
    
    PA -.-> PentNet
    PA -.-> LFNet
    LFWeb -.-> PentNet
    LFWeb -.-> LFNet
    LFWorker -.-> LFNet
    LFPG -.-> LFNet
    LFCH -.-> LFNet
    LFRedis -.-> LFNet
    LFMinio -.-> LFNet
```

**Langfuse Deployment Component Matrix**

| Service | Container Name | Purpose | Ports | Dependencies |
|---------|---------------|---------|-------|--------------|
| **langfuse-web** | `langfuse-web` | Web UI and API server [docker-compose-langfuse.yml:94-103]() | 4000:3000 | postgres, clickhouse, redis, minio [docker-compose-langfuse.yml:99]() |
| **langfuse-worker** | `langfuse-worker` | Background data processing [docker-compose-langfuse.yml:22-26]() | 3030 (internal) | postgres, clickhouse, redis, minio [docker-compose-langfuse.yml:27-35]() |
| **postgres** | `langfuse-postgres` | Metadata, users, projects | 5432 (internal) | None |
| **clickhouse** | `langfuse-clickhouse` | Time-series analytics | 8123, 9000 (internal) | None |
| **redis** | `langfuse-redis` | Job queue, caching [docker-compose-langfuse.yml:74-76]() | 6379 (internal) | None |
| **minio** | `langfuse-minio` | Event & media storage [docker-compose-langfuse.yml:53-58]() | 9000 (internal) | None |

The stack uses two Docker networks for security isolation:
- **langfuse-network**: Internal communication between Langfuse services [docker-compose-langfuse.yml:11-15]().
- **pentagi-network**: Bridge to PentAGI backend for telemetry ingestion [docker-compose-langfuse.yml:16-20]().

Sources: [docker-compose-langfuse.yml:1-130]()

---

## Observation Types and Cost Tracking

PentAGI categorizes LLM activities into specific observation types, defined by internal constants used during ingestion [backend/pkg/observability/langfuse/helpers.go:22-37]().

### Observation Categories

| Ingestion Type | Code Symbol | Description |
|:---|:---|:---|
| **Trace** | `ingestionCreateTrace` | The top-level container for a specific task or flow [backend/pkg/observability/langfuse/helpers.go:22]() |
| **Generation** | `ingestionCreateGeneration` | Records LLM completions, including prompts and completions [backend/pkg/observability/langfuse/helpers.go:23]() |
| **Span** | `ingestionCreateSpan` | Represents a unit of work (e.g., a tool execution) [backend/pkg/observability/langfuse/helpers.go:25]() |
| **Retriever** | `ingestionCreateRetriever` | Specific to vector store or knowledge graph lookups [backend/pkg/observability/langfuse/helpers.go:33]() |
| **Event** | `ingestionCreateEvent` | Point-in-time markers for significant state changes [backend/pkg/observability/langfuse/helpers.go:28]() |
| **Score** | `ingestionCreateScore` | Evaluation metrics (human or AI-based) [backend/pkg/observability/langfuse/helpers.go:27]() |

### Cost and Usage Tracking

Usage data is encapsulated in the `GenerationUsage` struct [backend/pkg/observability/langfuse/helpers.go:124-130](). It supports multiple units including `TOKENS`, `CHARACTERS`, `MILLISECONDS`, `SECONDS`, `IMAGES`, and `REQUESTS` [backend/pkg/observability/langfuse/helpers.go:89-96]().

Cost calculation is performed during the conversion to the Langfuse API format:
- **Input Cost**: Captured via `InputCost` field [backend/pkg/observability/langfuse/helpers.go:127]().
- **Output Cost**: Captured via `OutputCost` field [backend/pkg/observability/langfuse/helpers.go:128]().
- **Total Cost**: Automatically calculated as the sum of input and output costs in `ToLangfuse()` [backend/pkg/observability/langfuse/helpers.go:137-148]().

**Model Parameters Tracking:**
The system tracks LLM hyperparameters via `ModelParameters` [backend/pkg/observability/langfuse/helpers.go:161-193](). Parameters such as `Temperature`, `TopP`, and `MaxTokens` are converted to a map for Langfuse ingestion [backend/pkg/observability/langfuse/helpers.go:195-242](). If `MaxTokens` is not specified, it defaults to the string `"inf"` [backend/pkg/observability/langfuse/helpers.go:216]().

Sources: [backend/pkg/observability/langfuse/helpers.go:22-242](), [backend/pkg/observability/langfuse/helpers_test.go:109-213]()

---

## Backend Integration Architecture

### Observer Initialization Flow

PentAGI's observability system uses a unified `Observer` interface that abstracts both OpenTelemetry and Langfuse integrations. The initialization process establishes dual telemetry pipelines.

Title: Observer Component Relationship
```mermaid
graph TB
    subgraph "Application_Startup"
        Main["main()<br/>backend/cmd/server/main.go"]
        InitObs["InitObserver()<br/>backend/pkg/observability/obs.go"]
    end
    
    subgraph "Client_Initialization"
        LFClient["LangfuseClient<br/>Interface"]
        OTELClient["TelemetryClient<br/>Interface"]
    end
    
    subgraph "Observer_Creation"
        ObsStruct["observer_struct<br/>backend/pkg/observability/obs.go"]
        LFObserver["langfuse.Observer<br/>backend/pkg/observability/langfuse"]
        OTELLogger["otellog.Logger"]
        OTELTracer["oteltrace.Tracer"]
        OTELMeter["otelmetric.Meter"]
    end
    
    subgraph "Global_Registration"
        GlobalObs["Observer<br/>Global_Variable<br/>obs.go"]
        OtelAPI["otel.SetTracerProvider()<br/>otel.SetMeterProvider()"]
        LogrusHook["logrus.AddHook()"]
    end
    
    Main --> InitObs
    InitObs --> LFClient
    InitObs --> OTELClient
    
    LFClient -->|"lfclient.Observer()"| LFObserver
    OTELClient -->|"otelclient.Logger()"| OTELLogger
    OTELClient -->|"otelclient.Tracer()"| OTELTracer
    OTELClient -->|"otelclient.Meter()"| OTELMeter
    
    LFObserver --> ObsStruct
    OTELLogger --> ObsStruct
    OTELTracer --> ObsStruct
    OTELMeter --> ObsStruct
    
    ObsStruct --> GlobalObs
    GlobalObs --> OtelAPI
    GlobalObs --> LogrusHook
```

**Initialization Logic:**

The `InitObserver()` function accepts optional client implementations and falls back to no-op providers when services are unavailable [backend/pkg/observability/obs.go:148-154]().

Sources: [backend/pkg/observability/obs.go:78-201]()

---

### LLM Trace Creation and Context

PentAGI creates Langfuse observations for every LLM interaction through the `NewObservation()` method [backend/pkg/observability/obs.go:347-351]().

#### Trace Inheritance
Observations are linked via `observationContext` [backend/pkg/observability/langfuse/context_test.go:15-18](), which stores `TraceID` and `ObservationID` in the Go `context.Context`.
- **Automatic Inheritance**: New observations automatically inherit the `TraceID` from the parent context [backend/pkg/observability/langfuse/noop_test.go:56-57]().
- **Explicit Overrides**: Traces can be explicitly set using `WithObservationTraceID` [backend/pkg/observability/langfuse/noop_test.go:69]().
- **ID Generation**: The `noopObserver` (and standard observer) generates 32-character lowercase hex strings for Trace IDs [backend/pkg/observability/langfuse/noop_test.go:34-37]().

Title: Langfuse Observation Sequence
```mermaid
sequenceDiagram
    participant Agent as "Agent_Executor"
    participant Obs as "Observer.NewObservation()"
    participant LFObs as "langfuse.Observer"
    participant LFClient as "Langfuse_Client"
    
    Agent->>Obs: "NewObservation(ctx, options...)"
    Obs->>LFObs: "NewObservation(ctx, options...)"
    LFObs->>LFObs: "Generate 32-char hex TraceID"
    Note right of LFObs: "Example: [0-9a-f]{32}"
    LFObs->>LFClient: "Queue ingestion event"
    
    Note over LFClient: "Async batch processing"
    
    Agent->>LFObs: "observation.End()"
```

Sources: [backend/pkg/observability/langfuse/noop_test.go:25-69](), [backend/pkg/observability/langfuse/context_test.go:11-25](), [backend/pkg/observability/obs.go:347-351]()

---

### Logrus Hook Integration

The observer implements `logrus.Hook` to capture application logs and correlate them with distributed traces [backend/pkg/observability/obs.go:517-561]().

**Log Attribute Mapping:**
The `makeAttrs()` function converts log entries to OpenTelemetry attributes [backend/pkg/observability/obs.go:413-458]().

- `log.severity`: Uppercase level string [backend/pkg/observability/obs.go:420]().
- `log.message`: Log message text [backend/pkg/observability/obs.go:421]().
- `code.function`: Calling function name [backend/pkg/observability/obs.go:431]().

Sources: [backend/pkg/observability/obs.go:413-561]()

---

## Integration with PentAGI Backend

### Observer Flush and Shutdown

The PentAGI backend implements graceful telemetry shutdown through the `Observer` interface [backend/pkg/observability/obs.go:203-225]().

**Implementation Details:**

The `Flush()` method ensures all buffered telemetry is sent before shutdown [backend/pkg/observability/obs.go:203-212](). For Langfuse, this calls `ForceFlush(ctx)` [backend/pkg/observability/langfuse/noop_test.go:69]().

The `Shutdown()` method performs cleanup and releases resources [backend/pkg/observability/obs.go:214-225]().

Sources: [backend/pkg/observability/obs.go:203-225](), [backend/pkg/observability/langfuse/noop_test.go:69]()

---

# Page: OpenTelemetry & Metrics Stack

# OpenTelemetry & Metrics Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [backend/cmd/etester/main.go](backend/cmd/etester/main.go)
- [backend/cmd/ftester/main.go](backend/cmd/ftester/main.go)
- [backend/cmd/installer/checker/checker_test.go](backend/cmd/installer/checker/checker_test.go)
- [backend/cmd/installer/processor/fs.go](backend/cmd/installer/processor/fs.go)
- [backend/cmd/installer/processor/fs_test.go](backend/cmd/installer/processor/fs_test.go)
- [backend/cmd/installer/processor/logic.go](backend/cmd/installer/processor/logic.go)
- [backend/cmd/installer/processor/pg.go](backend/cmd/installer/processor/pg.go)
- [backend/cmd/installer/wizard/controller/controller_test.go](backend/cmd/installer/wizard/controller/controller_test.go)
- [backend/cmd/installer/wizard/models/llm_provider_form.go](backend/cmd/installer/wizard/models/llm_provider_form.go)
- [backend/cmd/installer/wizard/models/llm_provider_form_test.go](backend/cmd/installer/wizard/models/llm_provider_form_test.go)
- [backend/cmd/pentagi/main.go](backend/cmd/pentagi/main.go)
- [backend/docs/database.md](backend/docs/database.md)
- [backend/pkg/observability/obs.go](backend/pkg/observability/obs.go)
- [backend/pkg/observability/obs_test.go](backend/pkg/observability/obs_test.go)
- [backend/pkg/observability/otelclient.go](backend/pkg/observability/otelclient.go)
- [backend/pkg/observability/otelclient_test.go](backend/pkg/observability/otelclient_test.go)
- [backend/pkg/providers/bedrock/bedrock_test.go](backend/pkg/providers/bedrock/bedrock_test.go)
- [docker-compose-graphiti.yml](docker-compose-graphiti.yml)
- [docker-compose-observability.yml](docker-compose-observability.yml)

</details>



This document describes PentAGI's OpenTelemetry-based observability infrastructure, including metrics collection, distributed tracing, and log aggregation. This stack provides operational visibility into system performance, API latencies, and resource utilization by leveraging the OpenTelemetry (OTEL) ecosystem and supporting components in the `observability/` directory.

For LLM-specific observability and cost tracking, see [10.1 Langfuse LLM Analytics](). For business-level usage analytics, see [10.3 Usage Analytics & Cost Tracking]().

---

## Architecture Overview

The observability stack is an optional component suite that runs in a dedicated Docker network alongside the core PentAGI services. When enabled, it collects telemetry data from the Go backend via a unified `TelemetryClient` interface [backend/pkg/observability/otelclient.go:38-44](), exporting metrics to VictoriaMetrics, traces to Jaeger, and logs to Loki, with unified visualization through Grafana.

### Data Flow and Code Entities

The following diagram bridges the high-level architecture with specific code entities and configuration parameters used in the implementation.

```mermaid
graph TB
    subgraph "PentAGI Application (Go Backend)"
        Config["config.Config.TelemetryEndpoint"]
        Obs["observability.Observer"]
        Client["observability.TelemetryClient"]
        LogProvider["sdklog.LoggerProvider"]
        TraceProvider["sdktrace.TracerProvider"]
        MeterProvider["sdkmetric.MeterProvider"]
    end
    
    subgraph "Observability Network"
        OTELCol["otelcol (OTEL Collector)"]
        
        subgraph "Storage Layer"
            VM["victoriametrics (TSDB)"]
            Jaeger["jaeger (Tracing)"]
            Loki["loki (Logs)"]
            ClickHouse["clickhouse (Analytics)"]
        end
        
        Grafana["grafana:3000"]
    end
    
    Config -->|"Endpoint Config"| Client
    Client -->|"Initializes"| LogProvider
    Client -->|"Initializes"| TraceProvider
    Client -->|"Initializes"| MeterProvider
    
    LogProvider -->|"OTLP Logs/gRPC"| OTELCol
    TraceProvider -->|"OTLP Traces/gRPC"| OTELCol
    MeterProvider -->|"OTLP Metrics/gRPC"| OTELCol
    
    OTELCol -->|"Prometheus Remote Write"| VM
    OTELCol -->|"OTLP/gRPC"| Jaeger
    OTELCol -->|"Loki Push API"| Loki
    OTELCol -->|"Native"| ClickHouse
    
    Grafana -->|"Queries"| VM
    Grafana -->|"Queries"| Jaeger
    Grafana -->|"Queries"| Loki
    Grafana -->|"SQL"| ClickHouse
```

**Diagram 1: Observability Stack Architecture & Code Mapping**

Sources: [backend/pkg/observability/otelclient.go:38-51](), [backend/pkg/observability/obs.go:135-143](), [backend/cmd/pentagi/main.go:93-107]()

---

## Component Stack

### OpenTelemetry Collector
The OTEL Collector acts as the central telemetry gateway. The backend `telemetryClient` establishes a non-blocking gRPC connection to the collector using the `TelemetryEndpoint` provided in the configuration [backend/pkg/observability/otelclient.go:107-114]().

### VictoriaMetrics
A high-performance time-series database used for metrics. The `sdkmetric.MeterProvider` is configured with a `PeriodicReader` that exports data to this backend via the collector [backend/pkg/observability/otelclient.go:144-151](). It stores API latencies, provider metrics, and system metrics such as Go runtime statistics collected via `StartGoRuntimeMetricCollect` [backend/pkg/observability/obs.go:127]().

### Jaeger
Provides distributed tracing for complex workflows. The `sdktrace.TracerProvider` uses a `BatchSpanProcessor` to send spans to Jaeger [backend/pkg/observability/otelclient.go:153-160](). This allows visualizing the execution flow from primary agent delegation down to individual tool calls.

### Loki & ClickHouse
Loki handles log aggregation by capturing structured logs exported from `logrus` hooks via OTLP log records [backend/pkg/observability/obs.go:188](). ClickHouse is utilized for high-volume structured telemetry data analysis and storage.

Sources: [backend/pkg/observability/otelclient.go:119-160](), [backend/pkg/observability/obs.go:125-133](), [backend/cmd/installer/processor/fs.go:34-63]()

---

## Configuration & Initialization

### Environment Variables
The observability stack is controlled primarily through environment variables parsed into the `config.Config` struct.

| Variable | Code Reference | Description |
|----------|----------------|-------------|
| `TELEMETRY_ENDPOINT` | [backend/pkg/observability/otelclient.go:99]() | Endpoint for the OTEL Collector (e.g., `otelcol:4317`). |
| `INSTALLATION_ID` | [backend/pkg/observability/otelclient.go:183]() | Unique ID for the service instance attribute. |
| `TENANT_ID` | [backend/pkg/observability/otelclient.go:192]() | Used for multi-tenant resource labeling. |

Sources: [backend/pkg/observability/otelclient.go:170-194]()

### Telemetry Client Lifecycle
The `NewTelemetryClient` function initializes the core providers. It uses a single gRPC connection for all telemetry types (Logs, Metrics, Traces) to minimize overhead [backend/pkg/observability/otelclient.go:119-133]().

```mermaid
sequenceDiagram
    participant App as "main.main"
    participant SDK as "observability.NewTelemetryClient"
    participant Conn as "grpc.ClientConn"
    participant Obs as "observability.InitObserver"
    
    App->>SDK: "Context, Config"
    SDK->>Conn: "grpc.NewClient (Non-blocking)"
    SDK->>SDK: "sdklog.NewLoggerProvider"
    SDK->>SDK: "sdkmetric.NewMeterProvider"
    SDK->>SDK: "sdktrace.NewTracerProvider"
    SDK-->>App: "TelemetryClient"
    App->>Obs: "Register Global Providers"
    Note over Obs: "logrus.AddHook(obs)"
```

**Diagram 2: Observability Initialization Sequence**

Sources: [backend/pkg/observability/otelclient.go:98-168](), [backend/pkg/observability/obs.go:149-200](), [backend/cmd/pentagi/main.go:93-104]()

---

## Instrumentation Points

### Distributed Tracing (Spans)
PentAGI instruments several layers of the application:
1. **Global Tracer**: Initialized in `InitObserver` and registered with the global OTEL provider [backend/pkg/observability/obs.go:178-187]().
2. **Span Management**: The `Tracer` interface provides `NewSpan` and `NewSpanWithParent` for manual instrumentation of business logic [backend/pkg/observability/obs.go:94-106]().
3. **Context Propagation**: Uses `CompositeTextMapPropagator` with `TraceContext` and `Baggage` to maintain trace IDs across service boundaries [backend/pkg/observability/obs.go:180-186]().

### Metrics Implementation
The backend exports metrics at regular intervals (default 30 seconds) [backend/pkg/observability/otelclient.go:29-36]().
- **Process Metrics**: CPU and memory usage via `StartProcessMetricCollect` [backend/pkg/observability/obs.go:126]().
- **Custom Dumper Metrics**: Support for custom stats via the `Dumper` interface [backend/pkg/observability/obs.go:131-133]().
- **Attributes**: All metrics are tagged with `service.name`, `service.version`, and `environment` (production/development) [backend/pkg/observability/otelclient.go:170-210]().

Sources: [backend/pkg/observability/otelclient.go:29-36](), [backend/pkg/observability/obs.go:94-133](), [backend/pkg/observability/otelclient.go:196-210]()

---

## Resilience & Testing

### Non-blocking Startup
The telemetry client is designed not to stall application startup if the collector is unreachable. `grpc.NewClient` is non-blocking, and the connection is established lazily in the background [backend/pkg/observability/otelclient.go:103-107](). This behavior is verified in the test suite [backend/pkg/observability/otelclient_test.go:82-108]().

### Graceful Shutdown
The `Shutdown` method ensures all buffered telemetry is flushed to the collector before the process exits. It shuts down the logger, meter, and tracer providers sequentially before closing the gRPC connection [backend/pkg/observability/otelclient.go:65-82]().

Sources: [backend/pkg/observability/otelclient.go:65-82](), [backend/pkg/observability/otelclient_test.go:49-77]()

---

# Page: Usage Analytics & Cost Tracking

# Usage Analytics & Cost Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/pkg/observability/obs.go](backend/pkg/observability/obs.go)
- [backend/pkg/observability/obs_test.go](backend/pkg/observability/obs_test.go)
- [frontend/src/components/dashboard/chart-card.tsx](frontend/src/components/dashboard/chart-card.tsx)
- [frontend/src/components/dashboard/chart-tooltip.tsx](frontend/src/components/dashboard/chart-tooltip.tsx)
- [frontend/src/components/dashboard/index.ts](frontend/src/components/dashboard/index.ts)
- [frontend/src/components/dashboard/metric-card.tsx](frontend/src/components/dashboard/metric-card.tsx)
- [frontend/src/components/icons/flow-status-badge.tsx](frontend/src/components/icons/flow-status-badge.tsx)
- [frontend/src/components/ui/calendar.tsx](frontend/src/components/ui/calendar.tsx)
- [frontend/src/features/flows/dashboard/flow-dashboard-overview.tsx](frontend/src/features/flows/dashboard/flow-dashboard-overview.tsx)
- [frontend/src/lib/storage-keys.ts](frontend/src/lib/storage-keys.ts)
- [frontend/src/lib/utils/format.ts](frontend/src/lib/utils/format.ts)
- [frontend/src/pages/dashboard/dashboard-analytics.tsx](frontend/src/pages/dashboard/dashboard-analytics.tsx)
- [frontend/src/pages/dashboard/dashboard-overview.tsx](frontend/src/pages/dashboard/dashboard-overview.tsx)

</details>



## Purpose and Scope

PentAGI provides a comprehensive usage analytics and cost tracking system that monitors Large Language Model (LLM) consumption, financial expenditures, and operational performance metrics. This system aggregates data across multiple dimensions—including flows, providers, specific models, and specialized agents—to enable granular cost optimization and resource monitoring.

The tracking system captures token counts (input, output, and cached), execution durations, and calculates USD costs based on provider-specific pricing models. It also integrates with external observability and tracing backends via OpenTelemetry and Langfuse to map backend execution traces to financial metrics and metrics dashboards.

---

## Analytics Data Model & GraphQL Queries

The analytics system is built on a structured data model that tracks metrics from individual LLM calls up to system-wide aggregates and time-series periods.

### Core Metrics Structure

Consumption data is queried via Apollo Client hooks using specific GraphQL documents defined in the frontend types. The primary metrics tracked across overview and period-based dashboards include:

*   `totalUsageIn`: Tokens sent to the LLM (prompt + context) [frontend/src/pages/dashboard/dashboard-overview.tsx:58-63]()
*   `totalUsageOut`: Tokens generated by the LLM [frontend/src/pages/dashboard/dashboard-overview.tsx:58-63]()
*   `totalUsageCacheIn`: Tokens served from provider-side caches [frontend/src/pages/dashboard/dashboard-analytics.tsx:111-122]()
*   `totalUsageCostIn` / `totalUsageCostOut`: Calculated input and output costs in USD [frontend/src/pages/dashboard/dashboard-overview.tsx:58-63]()

Sources: [frontend/src/pages/dashboard/dashboard-overview.tsx:58-63](), [frontend/src/pages/dashboard/dashboard-analytics.tsx:111-122]()

### Code Entity Mapping: Analytics Architecture

The following diagram bridges natural language concepts of analytics and reporting to the code entities (GraphQL documents, React components, and storage utility functions) implemented in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        PeriodAnalytics["Time-Series Period Analytics"]
        OverviewTotals["System-Wide Totals"]
        UICharts["Interactive Dashboard Charts"]
        StatePersist["Period State Persistence"]
    end

    subgraph "Code Entity Space (Frontend)"
        F_DashAnalytics["DashboardAnalytics() in dashboard-analytics.tsx"]
        F_DashOverview["DashboardOverview() in dashboard-overview.tsx"]
        F_UsageDoc["UsageStatsByPeriodDocument"]
        F_ToolDoc["ToolcallsStatsByPeriodDocument"]
        F_StorageKey["getPeriodStorageKey() in storage-keys.ts"]
    end

    PeriodAnalytics --> F_DashAnalytics
    OverviewTotals --> F_DashOverview
    F_DashAnalytics --> F_UsageDoc
    F_DashAnalytics --> F_ToolDoc
    StatePersist --> F_StorageKey

    F_DashAnalytics -.-> [frontend/src/pages/dashboard/dashboard-analytics.tsx:64-154]()
    F_DashOverview -.-> [frontend/src/pages/dashboard/dashboard-overview.tsx:21-82]()
    F_UsageDoc -.-> [frontend/src/pages/dashboard/dashboard-analytics.tsx:68-73]()
    F_ToolDoc -.-> [frontend/src/pages/dashboard/dashboard-analytics.tsx:78-80]()
    F_StorageKey -.-> [frontend/src/lib/storage-keys.ts:20-22]()
```

Sources: [frontend/src/pages/dashboard/dashboard-analytics.tsx:64-154](), [frontend/src/pages/dashboard/dashboard-overview.tsx:21-82](), [frontend/src/lib/storage-keys.ts:20-22]()

---

## Cost Calculation & Backend Observability Integration

Costs are computed both in the backend for observability export (via OpenTelemetry and Langfuse integration) and in the frontend for dashboard visualization.

### Backend Observability Pipeline

The backend orchestrates logging, tracing, and metric collection through the `Observability` interface (`backend/pkg/observability/obs.go`). It coordinates telemetry clients and Langfuse observers during initialization and runtime execution.

```mermaid
graph TD
    subgraph "Natural Language Space"
        InitObs["Initialize Observer"]
        TelemetryPipeline["Telemetry Pipeline & Tracing"]
        DrainClients["Drain & Flush Telemetry"]
    end

    subgraph "Code Entity Space (Backend)"
        B_Observer["interface Observability in obs.go"]
        B_InitObs["InitObserver() in obs.go"]
        B_NewTel["NewTelemetryClient() in obs_test.go"]
        B_Flush["Flush() & Shutdown() in obs.go"]
    end

    InitObs --> B_InitObs
    TelemetryPipeline --> B_Observer
    DrainClients --> B_Flush

    B_Observer -.-> [backend/pkg/observability/obs.go:80-88]()
    B_InitObs -.-> [backend/pkg/observability/obs.go:149-189]()
    B_NewTel -.-> [backend/pkg/observability/obs_test.go:164-183]()
    B_Flush -.-> [backend/pkg/observability/obs.go:81-83]()
```

Sources: [backend/pkg/observability/obs.go:80-189](), [backend/pkg/observability/obs_test.go:164-183]()

### Frontend Cost Formatting & Calculation

The dashboard UI aggregates cumulative costs from GraphQL response fragments and formats values using localization helpers:
*   **Total Cost Derivation**: In `DashboardOverview`, `totalCost` is derived as `usageTotal.totalUsageCostIn + usageTotal.totalUsageCostOut` [frontend/src/pages/dashboard/dashboard-overview.tsx:62-62]().
*   **Number & Cost Formatting**: The utility module `frontend/src/lib/utils/format.ts` provides strict formatting rules for costs (`formatCost`), token counts (`formatTokenCount`), and execution durations (`formatDuration`) [frontend/src/lib/utils/format.ts:35-87]().

Sources: [frontend/src/pages/dashboard/dashboard-overview.tsx:58-65](), [frontend/src/lib/utils/format.ts:35-87]()

---

## Analytics Dimensions & Aggregation Strategies

PentAGI indexes and groups usage data across multiple analytical dimensions to provide detailed breakdown reports.

### Grouping Dimensions

1.  **Provider**: LLM token usage and costs grouped by vendor (e.g., OpenAI, Anthropic, Google) [frontend/src/pages/dashboard/dashboard-overview.tsx:65-68]().
2.  **Model**: Granular metrics grouped by specific model identifiers paired with their provider [frontend/src/pages/dashboard/dashboard-overview.tsx:69-72]().
3.  **Agent Type**: Usage metrics grouped by specialized agent roles (e.g., Coder, Pentester) [frontend/src/pages/dashboard/dashboard-overview.tsx:73-76]().
4.  **Flow-Specific Stats**: Dedicated flow execution breakdowns tracking tasks, subtasks, and tool call distributions [frontend/src/features/flows/dashboard/flow-dashboard-overview.tsx:22-60]().

### Tool Call Tracking & Operational Metrics

Beyond token consumption, the system tracks operational tool execution statistics:
*   **Toolcall Counts & Duration**: Aggregates invocation counts and total duration in seconds [frontend/src/pages/dashboard/dashboard-analytics.tsx:127-133]().
*   **Function Distribution**: Groups tool execution by function name (e.g., `toolcallsStatsByFunction`) to identify heavily utilized system capabilities [frontend/src/pages/dashboard/dashboard-overview.tsx:78-80]().

Sources: [frontend/src/pages/dashboard/dashboard-overview.tsx:65-80](), [frontend/src/pages/dashboard/dashboard-analytics.tsx:127-133](), [frontend/src/features/flows/dashboard/flow-dashboard-overview.tsx:22-60]()

---

## Dashboard Reporting Surface & Visualization Components

The frontend reporting surface is composed of modular wrapper components and chart widgets built on top of `recharts` and `lucide-react`.

### Visualization Components

*   **`ChartCard`**: Standardized card container providing responsive container sizing, loading spinners, error boundaries (`DashboardError`), and empty state notices [frontend/src/components/dashboard/chart-card.tsx:11-70]().
*   **`MetricCard`**: High-level KPI card displaying key metrics, loading skeletons, error indicators, and descriptive sub-texts [frontend/src/components/dashboard/metric-card.tsx:8-56]().
*   **`ChartTooltip`**: Synchronized tooltip formatter that renders series color indicators, labels, and formatted metric values [frontend/src/components/dashboard/chart-tooltip.tsx:11-73]().

### Performance Optimization

To maintain smooth interaction when rendering heavy execution tables (130+ rows) alongside charts, period switching utilizes `useDeferredValue` combined with content virtualization strategies [frontend/src/pages/dashboard/dashboard-analytics.tsx:147-152](). Additionally, user-selected periods are persisted via `getPeriodStorageKey` [frontend/src/lib/storage-keys.ts:20-22]().

Sources: [frontend/src/components/dashboard/chart-card.tsx:11-70](), [frontend/src/components/dashboard/metric-card.tsx:8-56](), [frontend/src/components/dashboard/chart-tooltip.tsx:11-73](), [frontend/src/pages/dashboard/dashboard-analytics.tsx:147-152](), [frontend/src/lib/storage-keys.ts:20-22]()

---

# Page: Installation & Deployment

# Installation & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [backend/cmd/installer/checker/checker.go](backend/cmd/installer/checker/checker.go)
- [backend/cmd/installer/checker/helpers.go](backend/cmd/installer/checker/helpers.go)
- [backend/cmd/installer/checker/helpers_test.go](backend/cmd/installer/checker/helpers_test.go)
- [backend/cmd/installer/checker/updates.go](backend/cmd/installer/checker/updates.go)
- [backend/cmd/installer/checker/updates_test.go](backend/cmd/installer/checker/updates_test.go)
- [backend/cmd/installer/wizard/controller/controller.go](backend/cmd/installer/wizard/controller/controller.go)
- [backend/cmd/installer/wizard/locale/locale.go](backend/cmd/installer/wizard/locale/locale.go)
- [backend/cmd/installer/wizard/models/server_settings_form.go](backend/cmd/installer/wizard/models/server_settings_form.go)
- [backend/docs/config.md](backend/docs/config.md)
- [backend/docs/installer/installer-troubleshooting.md](backend/docs/installer/installer-troubleshooting.md)
- [backend/go.mod](backend/go.mod)
- [backend/go.sum](backend/go.sum)
- [backend/pkg/config/config.go](backend/pkg/config/config.go)
- [backend/pkg/config/config_test.go](backend/pkg/config/config_test.go)
- [docker-compose-langfuse.yml](docker-compose-langfuse.yml)
- [docker-compose.yml](docker-compose.yml)
- [examples/guides/installation_configuration.md](examples/guides/installation_configuration.md)

</details>



This page serves as a high-level parent guide for installing, configuring, and deploying PentAGI across various environments. PentAGI is structured around an interactive terminal UI (TUI) installer, environment-based configuration via `pkg/config/config.go`, Docker Compose orchestration, and an automated update system. 

For detailed technical references, please navigate to the respective child pages:
- For the interactive wizard, prerequisite checks, and hardening migrations, see [Installer CLI & System Checks](#11.1).
- For environment variables, `.env` parsing, and provider configurations, see [Configuration Guide](#11.2).
- For container topologies, network isolation, and volume management, see [Docker Deployment & Networking](#11.3).
- For version checking, update channels, and factory reset workflows, see [Update & Maintenance](#11.4).

---

## System Requirements & Fact Validation

PentAGI validates its host environment prior to deployment using the `checker` package [backend/cmd/installer/checker/checker.go:11](). The system checks calculate memory overhead, verify Docker daemon accessibility, and test outbound connectivity against external container registries.

```mermaid
graph TB
    subgraph "Fact Verification Space"
        CH["checker.CheckHandler"]
        GA["checker.Gather()"]
        RES["checker.CheckResult"]
    end

    subgraph "System Targets"
        CPU["CPU/RAM Metrics"]
        DOC["Docker Engine API"]
        NET["Registry DNS & HTTP"]
    end

    CH --> GA
    GA --> CPU
    GA --> DOC
    GA --> NET
    GA --> RES
```

For detailed prerequisite validation, system check implementations, and troubleshooting steps for terminal constraints, see [Installer CLI & System Checks](#11.1).

Sources: [backend/cmd/installer/checker/checker.go:11-45](), [backend/cmd/installer/checker/helpers.go:42-87]()

---

## Configuration Management

Configuration is centralized around environment variables parsed into the `config.Config` struct via `godotenv` [backend/pkg/config/config.go:21](). Operators manage runtime parameters through `.env` files [backend/docs/config.md:101]() or container environment injection (`docker-compose.yml:37`).

```mermaid
graph TB
    subgraph "Configuration Space"
        ENV[".env / Environment Files"]
        NC["config.NewConfig()"]
        CFG["config.Config Struct"]
    end

    subgraph "Application Runtime"
        SRV["API Server"]
        LLM["LLM Controllers"]
        DOC["Sandbox Runtime"]
    end

    ENV --> NC
    NC --> CFG
    CFG --> SRV
    CFG --> LLM
    CFG --> DOC
```

For comprehensive documentation on environment variables, provider setup files under `examples/configs/`, and security settings, see [Configuration Guide](#11.2).

Sources: [backend/docs/config.md:101-125](), [backend/pkg/config/config.go:21-40](), [docker-compose.yml:37-151]()

---

## Docker Deployment & Orchestration

PentAGI relies on Docker Compose to orchestrate its core components, including the main `pentagi` API service, the `pgvector` database container, and optional companion services [docker-compose.yml:25](). Network isolation is maintained through dedicated bridge networks [docker-compose.yml:13]().

For detailed instructions on compose files, network configurations, volume mappings (`pentagi-data`, `pentagi-postgres-data`), and worker node TLS setups, see [Docker Deployment & Networking](#11.3).

Sources: [docker-compose.yml:1-23](), [docker-compose.yml:25-151]()

---

## Update & Maintenance

Component lifecycles and software updates are managed through the checker and installer modules, supporting multiple update channels (`preview`, `stable`, `nightly`) [.env.example:53-57](). The system queries update endpoints to synchronize component image versions [backend/cmd/installer/checker/checker.go:95-100]().

For procedures regarding version verification, component updates, and factory reset workflows, see [Update & Maintenance](#11.4).

Sources: [.env.example:53-57](), [backend/cmd/installer/checker/checker.go:95-100]()

---

## Post-Installation Validation

Once the stack is running, administrators can utilize built-in diagnostic binaries to verify component health [Dockerfile:114]():
- `ctester`: Validates LLM provider connectivity and agent chat behaviors [examples/guides/installation_configuration.md:48]().
- `etester`: Tests vector embedding generation and database storage [examples/guides/installation_configuration.md:63]().
- `ftester`: Executes target tool functions within the sandbox environment [examples/guides/installation_configuration.md:92]().

Sources: [Dockerfile:110-132](), [examples/guides/installation_configuration.md:48-92]()

---

# Page: Installer CLI & System Checks

# Installer CLI & System Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Dockerfile](Dockerfile)
- [backend/cmd/installer/checker/checker.go](backend/cmd/installer/checker/checker.go)
- [backend/cmd/installer/checker/components.go](backend/cmd/installer/checker/components.go)
- [backend/cmd/installer/checker/components_test.go](backend/cmd/installer/checker/components_test.go)
- [backend/cmd/installer/checker/helpers.go](backend/cmd/installer/checker/helpers.go)
- [backend/cmd/installer/checker/helpers_test.go](backend/cmd/installer/checker/helpers_test.go)
- [backend/cmd/installer/checker/product_info.go](backend/cmd/installer/checker/product_info.go)
- [backend/cmd/installer/checker/product_info_test.go](backend/cmd/installer/checker/product_info_test.go)
- [backend/cmd/installer/checker/updates.go](backend/cmd/installer/checker/updates.go)
- [backend/cmd/installer/checker/updates_test.go](backend/cmd/installer/checker/updates_test.go)
- [backend/cmd/installer/files/links/example.bedrock.provider.yml](backend/cmd/installer/files/links/example.bedrock.provider.yml)
- [backend/cmd/installer/hardening/migrations.go](backend/cmd/installer/hardening/migrations.go)
- [backend/cmd/installer/hardening/migrations_test.go](backend/cmd/installer/hardening/migrations_test.go)
- [backend/cmd/installer/processor/compose.go](backend/cmd/installer/processor/compose.go)
- [backend/cmd/installer/processor/compose_test.go](backend/cmd/installer/processor/compose_test.go)
- [backend/cmd/installer/processor/fixtures_test.go](backend/cmd/installer/processor/fixtures_test.go)
- [backend/cmd/installer/processor/locale.go](backend/cmd/installer/processor/locale.go)
- [backend/docs/installer/checker.md](backend/docs/installer/checker.md)
- [backend/docs/installer/processor-implementation.md](backend/docs/installer/processor-implementation.md)
- [backend/docs/installer/processor.md](backend/docs/installer/processor.md)
- [backend/go.mod](backend/go.mod)
- [backend/go.sum](backend/go.sum)

</details>



## Purpose and Scope

This document describes the installer CLI tool (`pentagi`) and the comprehensive system checking framework (`checker`) used to validate prerequisites, monitor component status, and manage the PentAGI deployment lifecycle. The installer is the primary management interface for installing, configuring, starting, stopping, and updating all PentAGI components. It features a Terminal User Interface (TUI) with localized strings and troubleshooting guidance.

For environment variable configuration details, see [Configuration Guide](#11.2). For Docker networking specifics, see [Docker Deployment & Networking](#11.3). For update procedures, see [Update & Maintenance](#11.4).

Sources: [backend/cmd/installer/checker/checker.go:1-68](), [backend/cmd/installer/processor/compose.go:1-36]()

---

## Installer CLI Architecture

The installer manages the complete PentAGI deployment lifecycle through an interactive wizard interface backed by state and system inspection engines.

### Entry Point and Command Line Flags

The installer accepts command-line flags to specify environment configuration paths and display version metadata.

**Diagram: Installer Startup & Checker Code Entities**

```mermaid
flowchart TD
    Main["main() [main.go:26]"]
    Parse["parseFlags() [main.go:75]"]
    State["state.NewState()"]
    Checker["checker.GatherAllInfo() [checker.go]"]
    Wizard["wizard.Run() [wizard/model.go]"]
    
    Main --> Parse
    Parse --> State
    State --> Checker
    Checker --> Wizard

    classDef code fill:#fff,stroke:#333,stroke-width:2px;
    class Main,Parse,State,Checker,Wizard code;
```

Sources: [backend/cmd/installer/checker/checker.go:61-124](), [backend/cmd/installer/checker/helpers.go:21-79]()

### State Management & Locale Integration

The installer uses the `state.State` interface to manage environment variables (`.env`), tracking modifications, and providing transactional updates. The TUI uses localized strings and constants for navigation actions (`NavBack`, `NavExit`) and status reporting.

Sources: [backend/cmd/installer/checker/helpers.go:66-78](), [backend/cmd/installer/state/state.go]()

---

## Testing CLI Tools

PentAGI includes specialized testing tools for validating different subsystems (`ftester`, `etester`).

### Function Tester (`ftester`)

The `ftester` utility validates AI agent functions and tools in isolation without requiring a full flow execution.

**Initialization Sequence Code Map:**

```mermaid
flowchart TD
    FtMain["main() [ftester/main.go]"]
    Cfg["config.NewConfig()"]
    Obs["obs.InitObserver()"]
    Ctl["providers.NewProviderController()"]
    Tester["worker.NewTester()"]
    
    FtMain --> Cfg
    Cfg --> Obs
    Obs --> Ctl
    Ctl --> Tester

    classDef code fill:#fff,stroke:#333,stroke-width:2px;
    class FtMain,Cfg,Obs,Ctl,Tester code;
```

Sources: [backend/cmd/ftester/main.go:30-162](), [backend/cmd/etester/main.go:27-136]()

---

## System Checker Architecture

The `checker` package is responsible for gathering system facts and verifying installation prerequisites (`backend/cmd/installer/checker/checker.go`).

### CheckResult Structure & CheckHandler Interface

The central `CheckResult` struct holds all system check results, covering Docker accessibility, container status, and resource usage [backend/cmd/installer/checker/checker.go:74-118](). The `CheckHandler` interface delegates information gathering:

```go
type CheckHandler interface {
    GatherAllInfo(ctx context.Context, c *CheckResult) error
    GatherDockerInfo(ctx context.Context, c *CheckResult) error
    GatherWorkerInfo(ctx context.Context, c *CheckResult) error
    GatherPentagiInfo(ctx context.Context, c *CheckResult) error
    GatherGraphitiInfo(ctx context.Context, c *CheckResult) error
    GatherLangfuseInfo(ctx context.Context, c *CheckResult) error
    GatherObservabilityInfo(ctx context.Context, c *CheckResult) error
    GatherSystemInfo(ctx context.Context, c *CheckResult) error
    GatherUpdatesInfo(ctx context.Context, c *CheckResult) error
}
```

Sources: [backend/cmd/installer/checker/checker.go:74-131](), [backend/docs/installer/checker.md:1-46]()

---

## Processor-Wizard Integration

The `processor` package implements the operational engine for installer operations, managing system interactions, Docker environments, and file system operations across different product stacks [backend/docs/installer/processor.md:1-10]().

### Core Architecture & Compose Operations

Operations are executed via `composeOperationsImpl` which drives Docker Compose stacks with dependency ordering (`ProductStackObservability` -> `ProductStackLangfuse` -> `ProductStackGraphiti` -> `ProductStackPentagi`) [backend/cmd/installer/processor/compose.go:20-40]().

Sources: [backend/cmd/installer/processor/compose.go:20-40](), [backend/docs/installer/processor.md:1-78]()

---

## Prerequisite Validation & Troubleshooting

The checker validates docker versions, disk space, and memory requirements dynamically based on selected product stacks [backend/docs/installer/checker.md:50-75]().

### Resource Requirements

- **Memory**: Base 0.5GB + PentAGI (0.5GB) + Graphiti (2.0GB) + Langfuse (1.5GB) + Observability (1.5GB) [backend/docs/installer/checker.md:65-70]()
- **CPU**: Minimum 2 cores via `runtime.NumCPU()` [backend/docs/installer/checker/checker.go:8-9]()
- **Disk Space**: Context-aware checks (10GB + 2GB per component or 25GB if worker images are missing) [backend/docs/installer/checker.md:71-76]()

Sources: [backend/cmd/installer/checker/checker.go:1-68](), [backend/docs/installer/checker.md:50-95]()

---

## Component Lifecycle Operations

Lifecycle operations manage container startup, shutdown, and purging through stack abstractions (`ProductStackPentagi`, `ProductStackGraphiti`, `ProductStackLangfuse`, `ProductStackObservability`) [backend/docs/installer/processor.md:79-115]().

Sources: [backend/cmd/installer/processor/compose.go:37-100](), [backend/docs/installer/processor.md:79-130]()

---

## Update System

The update system communicates with the PentAGI Cloud API to verify version currency and pull container images or update binaries [backend/docs/installer/checker.md:98-118](). `GatherUpdatesInfo` evaluates release channels (`preview`, `stable`, `nightly`) and component image hashes without failing core startup flows on network blips [backend/docs/installer/checker.md:98-105]().

Sources: [backend/cmd/installer/checker/checker.go:553-627](), [backend/docs/installer/checker.md:98-118]()

---

# Page: Configuration Guide

# Configuration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [backend/cmd/ctester/main.go](backend/cmd/ctester/main.go)
- [backend/cmd/ctester/report.go](backend/cmd/ctester/report.go)
- [backend/cmd/installer/wizard/controller/controller.go](backend/cmd/installer/wizard/controller/controller.go)
- [backend/cmd/installer/wizard/locale/locale.go](backend/cmd/installer/wizard/locale/locale.go)
- [backend/cmd/installer/wizard/models/server_settings_form.go](backend/cmd/installer/wizard/models/server_settings_form.go)
- [backend/docs/config.md](backend/docs/config.md)
- [backend/docs/installer/installer-troubleshooting.md](backend/docs/installer/installer-troubleshooting.md)
- [backend/docs/llms_how_to.md](backend/docs/llms_how_to.md)
- [backend/pkg/config/config.go](backend/pkg/config/config.go)
- [backend/pkg/config/config_test.go](backend/pkg/config/config_test.go)
- [backend/pkg/database/converter/converter_test.go](backend/pkg/database/converter/converter_test.go)
- [backend/pkg/providers/anthropic/anthropic.go](backend/pkg/providers/anthropic/anthropic.go)
- [backend/pkg/providers/bedrock/bedrock.go](backend/pkg/providers/bedrock/bedrock.go)
- [backend/pkg/providers/pconfig/config.go](backend/pkg/providers/pconfig/config.go)
- [backend/pkg/providers/pconfig/config_test.go](backend/pkg/providers/pconfig/config_test.go)
- [docker-compose-langfuse.yml](docker-compose-langfuse.yml)
- [docker-compose.yml](docker-compose.yml)
- [examples/configs/vllm-qwen3.6-35b-a3b-fp8-no-think.provider.yml](examples/configs/vllm-qwen3.6-35b-a3b-fp8-no-think.provider.yml)
- [examples/configs/vllm-qwen3.6-35b-a3b-fp8.provider.yml](examples/configs/vllm-qwen3.6-35b-a3b-fp8.provider.yml)
- [examples/guides/installation_configuration.md](examples/guides/installation_configuration.md)

</details>



## Purpose and Scope
This document provides a comprehensive reference for configuring PentAGI through environment variables, provider configuration files, and runtime settings. It covers all configuration sources, the complete set of environment variables, provider setup patterns, security hardening options, and links to reference guides in `examples/configs/` and `examples/guides/`.

For installation procedures and system checks, see [Installer CLI & System Checks](#11.1). For Docker-specific deployment configuration, see [Docker Deployment & Networking](#11.3).

Sources: `examples/guides/installation_configuration.md:1-12` [examples/guides/installation_configuration.md:1-12]()

---

## Configuration Architecture

PentAGI uses a multi-layered configuration system combining environment variables parsed via `godotenv` and `caarlos0/env`, YAML provider configuration files, and database-stored settings managed through the `Config` struct [backend/pkg/config/config.go:21-124]().

### Configuration Loading Flow

```mermaid
flowchart TD
    EnvFile[".env File"]
    EnvVars["Environment Variables"]
    YAMLFiles["Provider YAML Files"]
    ConfigStruct["Config struct in pkg/config/config.go"]
    NewConfigFn["NewConfig() function in pkg/config/config.go"]
    ProviderController["ProviderController interface in pkg/providers/pconfig"]
    Runtime["Runtime Execution"]
    
    EnvFile -->|"godotenv.Load()"| EnvVars
    EnvVars -->|"env.ParseWithOptions()"| NewConfigFn
    NewConfigFn --> ConfigStruct
    YAMLFiles -->|"yaml.Unmarshal()"| ProviderController
    ConfigStruct --> ProviderController
    ProviderController --> Runtime
```

Sources: `backend/pkg/config/config.go:96-123` [backend/pkg/config/config.go:96-123](), `backend/docs/config.md:99-127` [backend/docs/config.md:99-127]()

---

## Configuration Loading Process

The configuration system executes the loading sequence through `NewConfig()`:

1. **Environment File Loading**: Parses `.env` via `godotenv.Load()` [backend/pkg/config/config.go:104-105]().
2. **Struct Population**: Maps environment variables into the `Config` struct using `env.ParseWithOptions()` with custom URL parsing support [backend/pkg/config/config.go:107-120]().
3. **Provider Config Loading**: Loads external YAML configurations for providers like Ollama, AWS Bedrock, or custom endpoints [backend/cmd/installer/wizard/controller/controller.go:20-25]().
4. **Tenant Validation**: Validates `TENANT_ID` against `^[a-z][a-z0-9_]{0,31}$` to guarantee safe namespacing for PostgreSQL schemas, Docker resources, and Graphiti groups [.env.example:9-15](), [backend/pkg/config/config.go:27-29]().
5. **Secret Extraction**: Generates regex patterns via `GetSecretPatterns()` for the log anonymizer service [backend/pkg/config/config_test.go:39-44]().

Sources: `backend/pkg/config/config.go:93-124` [backend/pkg/config/config.go:93-124](), `backend/docs/config.md:99-127` [backend/docs/config.md:99-127]()

---

## Environment Variable Categories

The `Config` struct organizes environment variables into logical groups that control server behavior, container sandboxes, LLM integrations, and security settings [backend/pkg/config/config.go:21-141]().

| Category | Environment Prefix | Purpose & Key Fields |
|----------|-------------------|----------------------|
| **Core Runtime** | `DEBUG`, `DATA_DIR`, `TENANT_ID` | Controls debugging verbosity, data storage path, and multi-instance tenancy [backend/pkg/config/config.go:21-29](). |
| **Container Runtime** | `DOCKER_*` | Orchestrates sandbox execution (`DOCKER_INSIDE`, `DOCKER_PORTS_BASE`, `DOCKER_DEFAULT_IMAGE`) [backend/pkg/config/config.go:34-77](). |
| **Server & Network** | `SERVER_*`, `CORS_ORIGINS`, `TRUSTED_PROXIES` | API binding ports, SSL certificates, and proxy trust [backend/pkg/config/config.go:78-91](). |
| **LLM Providers** | `OPEN_AI_*`, `ANTHROPIC_*`, `BEDROCK_*`, etc. | Authentication keys, base URLs, and custom provider routing [backend/pkg/config/config.go:99-164](). |
| **Vector Embedding** | `EMBEDDING_*` | Configures embedding generation provider, model, and batch sizes [backend/pkg/config/config.go:116-124](). |
| **Chain Summarizer** | `SUMMARIZER_*` | Controls message chain compression parameters and window bounds [backend/pkg/config/config.go:125-134](). |

Sources: `backend/pkg/config/config.go:21-141` [backend/pkg/config/config.go:21-141](), `.env.example:1-203` [.env.example:1-203]()

---

## LLM Provider Configuration & Reasoning Matrix

PentAGI supports multiple LLM provider types defined through the `ProviderConfig` and `ModelConfig` structures [backend/pkg/providers/pconfig/config.go:141-195]().

### LLM Provider Architecture

```mermaid
flowchart TD
    EnvConfig["Config struct in pkg/config/config.go"]
    YAMLConfig["YAML File in examples/configs/"]
    ProviderController["ProviderController interface in pkg/providers/pconfig"]
    ProviderConfig["ProviderConfig struct in pkg/providers/pconfig"]
    ModelConfig["ModelConfig struct in pkg/providers/pconfig"]
    CTester["ctester validation command in backend/cmd/ctester"]
    
    EnvConfig --> ProviderController
    YAMLConfig -->|"yaml.Unmarshal()"| ProviderConfig
    ProviderController --> ProviderConfig
    ProviderConfig --> ModelConfig
    ModelConfig --> CTester
```

### Reasoning and Adaptive Thinking Support
Models supporting extended thinking (such as Claude 3.7 or newer reasoning models) utilize structured reasoning modes:
- **Reasoning Modes (`ModelReasoningMode`)**: `adaptive`, `budget`, `adaptive-only`, or `None` [backend/pkg/providers/pconfig/config.go:200-207]().
- **Model Parameters**: Configured via `ModelConfig` and `ModelReasoningInfo` to allow dynamic effort selection (`low`, `medium`, `high`, `max`) without hardcoding vendor names [backend/pkg/providers/pconfig/config.go:186-211]().

### Provider Reference Matrix

| Provider Type | Key Variable | Server URL Variable | Notes / Config Files |
|--------------|--------------|---------------------|----------------------|
| **OpenAI** | `OPEN_AI_KEY` | `OPEN_AI_SERVER_URL` | Standard OpenAI endpoints [backend/pkg/config/config.go:99-101]() |
| **Anthropic** | `ANTHROPIC_API_KEY` | `ANTHROPIC_SERVER_URL` | Supports Anthropic Identity Token / Federation rules [backend/pkg/config/config.go:103-114]() |
| **AWS Bedrock** | `BEDROCK_ACCESS_KEY_ID` | `BEDROCK_SERVER_URL` | Requires `BEDROCK_REGION` and authentication options [backend/pkg/config/config.go:141-150]() |
| **Custom / vLLM** | `LLM_SERVER_KEY` | `LLM_SERVER_URL` | Uses YAML files like `examples/configs/vllm-qwen3.6-35b-a3b-fp8.provider.yml` |

Sources: `backend/pkg/providers/pconfig/config.go:141-211` [backend/pkg/providers/pconfig/config.go:141-211](), `examples/configs/vllm-qwen3.6-35b-a3b-fp8.provider.yml` [examples/configs/vllm-qwen3.6-35b-a3b-fp8.provider.yml:1-1]()

---

## Security & Data Isolation

### Multi-Instance Deployment (`TENANT_ID`)
The `TENANT_ID` environment variable allows multiple isolated PentAGI instances to share underlying infrastructure (PostgreSQL databases, Docker hosts) safely [.env.example:9-15]():
- **Namespaced Artifacts**: Automatically namespaces PostgreSQL schemas, Docker object names, Graphiti group IDs, and telemetry identities [backend/pkg/config/config.go:27-29]().
- **Port Allocation**: Each tenant instance claims a distinct port range starting from `DOCKER_PORTS_BASE` (default `28000`) [.env.example:17-19]().

### Secret Masking System
To prevent credentials from leaking into logs or traces, the `Config` struct implements `GetSecretPatterns()` which scans all configured API keys, tokens, and database URLs, converting them into compiled regular expressions used by the anonymizer service [backend/pkg/config/config_test.go:39-44]().

Sources: `backend/pkg/config/config.go:27-29` [backend/pkg/config/config.go:27-29](), `backend/pkg/config/config_test.go:39-44` [backend/pkg/config/config_test.go:39-44](), `backend/docs/config.md:13-20` [backend/docs/config.md:13-20]()

---

## Docker & Container Runtime Configuration

PentAGI isolates penetration testing tools within sandboxed Docker containers managed via the configuration parameters defined in `backend/pkg/config/config.go:34-77]`:

| Variable | Default | Description |
|----------|---------|-------------|
| `DOCKER_INSIDE` | `false` | Set to `true` when the PentAGI backend runs inside a container [backend/pkg/config/config.go:36]() |
| `DOCKER_INSIDE_HOST` | N/A | Dedicated daemon endpoint for sandboxes, avoiding shared daemon access [backend/pkg/config/config.go:50]() |
| `DOCKER_PORTS_BASE` | `28000` | Base port for publishing sandbox service ports [backend/pkg/config/config.go:65]() |
| `DOCKER_DEFAULT_IMAGE` | `debian:latest` | Default image for standard background worker tasks [backend/pkg/config/config.go:66]() |
| `DOCKER_DEFAULT_IMAGE_FOR_PENTEST` | `vxcontrol/kali-linux` | Default container image for active penetration testing [backend/pkg/config/config.go:67]() |

Sources: `backend/pkg/config/config.go:34-77` [backend/pkg/config/config.go:34-77](), `docker-compose.yml:25-53` [docker-compose.yml:25-53]()

---

## Optional Services & Summarization Settings

### Chain Summarization Engine
To handle lengthy multi-agent execution histories without exceeding context limits, PentAGI configures summarization parameters in `Config` [backend/pkg/config/config.go:125-134]():
- `SUMMARIZER_PRESERVE_LAST`: Retains the most recent message block uncompressed [backend/pkg/config/config.go:126]().
- `SUMMARIZER_USE_QA`: Enables compression of older message blocks into Question-Answer pairs [backend/pkg/config/config.go:127]().
- `SUMMARIZER_MAX_QA_SECTIONS`: Limits the total number of preserved QA history sections [backend/pkg/config/config.go:131]().

### Optional Stacks
Optional integrations are managed via separate Docker Compose files and corresponding environment flags:
- **Graphiti Knowledge Graph**: Enabled via `GRAPHITI_ENABLED=true` alongside `NEO4J_URI`, `NEO4J_USER`, and `NEO4J_PASSWORD` [docker-compose.yml:145-151]().
- **Langfuse & Observability**: Configured via dedicated compose stacks (`docker-compose-langfuse.yml`, `docker-compose-observability.yml`) [.env.example:35-52]().

Sources: `backend/pkg/config/config.go:125-134` [backend/pkg/config/config.go:125-134](), `docker-compose.yml:145-151` [docker-compose.yml:145-151](), `examples/guides/installation_configuration.md:78-86` [examples/guides/installation_configuration.md:78-86]()

---

# Page: Docker Deployment & Networking

# Docker Deployment & Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/cmd/installer/checker/checker_test.go](backend/cmd/installer/checker/checker_test.go)
- [backend/cmd/installer/processor/fs.go](backend/cmd/installer/processor/fs.go)
- [backend/cmd/installer/processor/fs_test.go](backend/cmd/installer/processor/fs_test.go)
- [backend/cmd/installer/processor/logic.go](backend/cmd/installer/processor/logic.go)
- [backend/cmd/installer/wizard/controller/controller_test.go](backend/cmd/installer/wizard/controller/controller_test.go)
- [backend/cmd/installer/wizard/models/llm_provider_form.go](backend/cmd/installer/wizard/models/llm_provider_form.go)
- [backend/cmd/installer/wizard/models/llm_provider_form_test.go](backend/cmd/installer/wizard/models/llm_provider_form_test.go)
- [backend/pkg/providers/bedrock/bedrock_test.go](backend/pkg/providers/bedrock/bedrock_test.go)
- [docker-compose-graphiti.yml](docker-compose-graphiti.yml)
- [docker-compose-observability.yml](docker-compose-observability.yml)
- [examples/guides/worker_node.md](examples/guides/worker_node.md)
- [examples/guides/worker_node/README.md](examples/guides/worker_node/README.md)
- [examples/guides/worker_node/authz.rego](examples/guides/worker_node/authz.rego)
- [examples/guides/worker_node/daemon.json](examples/guides/worker_node/daemon.json)
- [examples/guides/worker_node/dind-cleanup.service](examples/guides/worker_node/dind-cleanup.service)
- [examples/guides/worker_node/dind-cleanup.sh](examples/guides/worker_node/dind-cleanup.sh)
- [examples/guides/worker_node/dind-cleanup.timer](examples/guides/worker_node/dind-cleanup.timer)
- [examples/guides/worker_node/docker-dind-sock.sh](examples/guides/worker_node/docker-dind-sock.sh)
- [examples/guides/worker_node/docker-dind-tls.sh](examples/guides/worker_node/docker-dind-tls.sh)
- [examples/guides/worker_node/dockerd-entrypoint.sh](examples/guides/worker_node/dockerd-entrypoint.sh)
- [examples/guides/worker_node/policy-tests.sh](examples/guides/worker_node/policy-tests.sh)
- [examples/proposals/kubernetes_deployment.md](examples/proposals/kubernetes_deployment.md)

</details>



This page documents PentAGI's container orchestration using Docker Compose, network isolation boundaries, volume management, multi-stage build patterns, secure worker node / Docker-in-Docker (DinD) TLS deployments, and future Kubernetes compatibility proposals.

---

## 1. Docker Compose Architecture & Modular Stacks

PentAGI structures its deployment across a core Compose file and optional modular stacks (`docker-compose-graphiti.yml`, `docker-compose-langfuse.yml`, and `docker-compose-observability.yml`) [backend/cmd/installer/processor/fs.go:65-70](). 

The installer component uses `fileSystemOperationsImpl.ensureStackIntegrity` to extract these compose templates and default provider configuration files into the working directory [backend/cmd/installer/processor/fs.go:80-118]().

```mermaid
graph TB
    subgraph "ProcessorSpace"
        Proc["fileSystemOperationsImpl"]
        Ensure["ensureStackIntegrity()"]
        Verify["verifyStackIntegrity()"]
    end

    subgraph "ComposeTemplates"
        DC["docker-compose.yml"]
        DCG["docker-compose-graphiti.yml"]
        DCL["docker-compose-langfuse.yml"]
        DCO["docker-compose-observability.yml"]
    end

    Proc --> Ensure
    Proc --> Verify
    Ensure -->|"Extracts"| DC
    Ensure -->|"Extracts"| DCG
    Ensure -->|"Extracts"| DCL
    Ensure -->|"Extracts"| DCO

    classDef proc fill:#e1f5fe
    classDef comp fill:#f3e5f5

    class Proc,Ensure,Verify proc
    class DC,DCG,DCL,DCO comp
```

**Sources:** [backend/cmd/installer/processor/fs.go:65-118](), [docker-compose-graphiti.yml:1-10]()

---

## 2. Network Architecture & Port Allocation

PentAGI relies on isolated bridge networks to separate core application traffic, knowledge graph queries, telemetry pipelines, and LLM observability [docker-compose-observability.yml:9-22]().

### Dynamic Flow Port Allocation
When spawning isolated containers for execution flows, the backend calculates unique host-mapped ports deterministically inside `backend/pkg/docker/client.go` using base offsets:

```mermaid
graph LR
    subgraph "backend/pkg/docker/client.go"
        BaseNum["BaseContainerPortsNumber: 28000"]
        LimitNum["limitContainerPortsNumber: 2000"]
        CalcPorts["GetPrimaryContainerPorts()"]
    end

    Flow["FlowID"] --> CalcPorts
    BaseNum --> CalcPorts
    LimitNum --> CalcPorts
    CalcPorts --> AllocatedPorts["Assigned Host Ports Range"]

    classDef pkg fill:#e1f5fe
    classDef dat fill:#e8f5e8

    class BaseNum,LimitNum,CalcPorts pkg
    class Flow,AllocatedPorts dat
```

**Sources:** [backend/pkg/docker/client.go:33-41](), [backend/pkg/docker/client.go:109-118]()

---

## 3. Core Services & Volume Management

The mandatory services declared in `docker-compose.yml` run the primary application runtime and vector database [docker-compose.yml:1-11]().

| Service | Image | Volume Mounts | Purpose |
| :--- | :--- | :--- | :--- |
| `pentagi` | `vxcontrol/pentagi:latest` | `pentagi-data`, `pentagi-ssl`, `/var/run/docker.sock` | Main Go API backend & container orchestrator [Dockerfile:127-193]() |
| `pgvector` | `vxcontrol/pgvector:latest` | `pentagi-postgres-data` | PostgreSQL storage with vector extensions [docker-compose.yml:10-11]() |

**Sources:** [Dockerfile:127-193](), [docker-compose.yml:1-11]()

---

## 4. Network Isolation & Security (`NET_ADMIN`)

Container execution policies are governed by the `DockerClient` abstraction interface defined in `backend/pkg/docker/client.go` [backend/pkg/docker/client.go:56-84]().

```mermaid
classDiagram
    class DockerClient {
        <<interface>>
        +RunContainer(ctx, name, type, flowID, config, hostConfig)
        +StopContainer(ctx, containerID, dbID)
        +RemoveContainer(ctx, containerID, dbID)
        +IsContainerRunning(ctx, containerID)
    }

    class dockerClient {
        -client *client.Client
        -dataDir string
        -hostDir string
        -network string
        +RunContainer(...)
    }

    DockerClient <|.. dockerClient

    classDef intf fill:#e1f5fe
    classDef impl fill:#f3e5f5

    class DockerClient intf
    class dockerClient impl
```

The `DOCKER_NET_ADMIN` environment variable permits privileged network configuration (such as raw socket creation or `iptables` rules) inside agent containers when enabled [backend/docs/docker.md:109]().

**Sources:** [backend/pkg/docker/client.go:56-84](), [backend/docs/docker.md:109-149]()

---

## 5. Advanced Worker Node & DinD TLS Setup

For hardened deployments, PentAGI supports isolating worker operations onto a separate node running both host Docker and a secure Docker-in-DinD daemon protected by Open Policy Agent (OPA) authorization (`authz.rego`) and custom seccomp filtering [examples/guides/worker_node.md:2-58]().

```mermaid
graph TB
    subgraph "MainNode"
        PA["pentagi"]
    end

    subgraph "WorkerNode"
        HD["HostDocker<br/>:2376 TLS"]
        DIND["DockerInDocker<br/>:3376 TLS<br/>OPA authz"]
        
        subgraph "SandboxedContainers"
            WC["pentagi-terminal-1"]
        end
    end

    PA -.->|"TLS :2376"| HD
    HD --> WC
    WC -.->|"TLS :3376<br/>DOCKER_INSIDE_*"| DIND

    classDef main fill:#e1f5fe
    classDef wrk fill:#f3e5f5
    classDef cnt fill:#e8f5e8

    class PA main
    class HD,DIND wrk
    class WC cnt
```

The policy test suite (`policy-tests.sh`) validates positive test cases (penetration testing tools like `nmap` and `masscan`) alongside negative test cases (host-escape blocks) [examples/guides/worker_node/policy-tests.sh:1-74]().

**Sources:** [examples/guides/worker_node.md:2-58](), [examples/guides/worker_node/policy-tests.sh:1-74]()

---

## 6. Kubernetes Deployment Proposal RFC

Issue [#324](https://github.com/vxcontrol/pentagi/issues/324) and the corresponding RFC document outline the design considerations for running PentAGI on Kubernetes [examples/proposals/kubernetes_deployment.md:1-10](). 

The primary challenge lies in the flow executor's dependency on mounting the Docker socket (`/var/run/docker.sock`) to spawn sibling container workspaces dynamically [examples/proposals/kubernetes_deployment.md:91-100](). A future Kubernetes implementation would require mapping Compose concepts (such as named volumes, `.env` config injection, and health probes) to equivalent native Kubernetes objects (PVCs, ConfigMaps/Secrets, and Pod probes) while maintaining strict execution visibility [examples/proposals/kubernetes_deployment.md:31-48]().

**Sources:** [examples/proposals/kubernetes_deployment.md:1-131]()

---

# Page: Update & Maintenance

# Update & Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Dockerfile](Dockerfile)
- [backend/cmd/installer/checker/checker.go](backend/cmd/installer/checker/checker.go)
- [backend/cmd/installer/checker/components.go](backend/cmd/installer/checker/components.go)
- [backend/cmd/installer/checker/components_test.go](backend/cmd/installer/checker/components_test.go)
- [backend/cmd/installer/checker/helpers.go](backend/cmd/installer/checker/helpers.go)
- [backend/cmd/installer/checker/helpers_test.go](backend/cmd/installer/checker/helpers_test.go)
- [backend/cmd/installer/checker/product_info.go](backend/cmd/installer/checker/product_info.go)
- [backend/cmd/installer/checker/product_info_test.go](backend/cmd/installer/checker/product_info_test.go)
- [backend/cmd/installer/checker/updates.go](backend/cmd/installer/checker/updates.go)
- [backend/cmd/installer/checker/updates_test.go](backend/cmd/installer/checker/updates_test.go)
- [backend/go.mod](backend/go.mod)
- [backend/go.sum](backend/go.sum)

</details>



This document describes PentAGI's update and maintenance system, including version checking, component inventory gathering, component updates, and factory reset procedures. The system supports updating individual components (PentAGI, Graphiti, Langfuse, Observability, Worker images) or performing bulk updates. Updates are coordinated through an update server that provides version information, image digests, and update metadata.

For installation procedures, see [Installation & Deployment](#11). For system health checks, see [Installer CLI & System Checks](#11.1). For Docker deployment operations, see [Docker Deployment & Networking](#11.3).

---

## Update System Architecture

The update system coordinates across the installer CLI (which runs checks and handles user interaction via `CheckResult`), the processor (which executes mutations and compose stack operations), and the remote update server.

### Diagram: Update System Components (Code Entity Mapping)
```mermaid
graph TB
    subgraph "Installer CLI Space"
        CR["CheckResult<br/>checker.CheckResult"]
        GUI["GatherUpdatesInfo()<br/>checker.go:553"]
        GC["gatherComponents()<br/>components.go:137"]
        GPI["gatherProductInfo()<br/>product_info.go:53"]
    end
    
    subgraph "Processor Operations Space"
        UO["updateOperations<br/>processor/update.go"]
        CO["composeOperationsImpl<br/>processor/compose.go"]
        PS["purgeStack()<br/>processor/compose.go:75"]
    end
    
    subgraph "Docker & Runtime Space"
        DC["client.Client<br/>helpers.go:107"]
        DI["ContainerInspect / ImageInspect<br/>product_info.go:61"]
    end
    
    subgraph "Remote Update Server"
        UE["POST /api/v1/updates/check<br/>checker.go:44"]
        UR["models.CheckUpdatesResponse<br/>cloud/models"]
    end
    
    CR --> GUI
    GUI --> GC
    GUI --> GPI
    GUI --> UE
    UE --> UR
    UR --> CR
    
    GUI --> UO
    UO --> CO
    CO --> PS
    
    GPI --> DC
    DC --> DI
    GC --> DC
```
Sources: 
- [backend/cmd/installer/checker/checker.go:44-593]()
- [backend/cmd/installer/checker/components.go:137-152]()
- [backend/cmd/installer/checker/product_info.go:53-112]()
- [backend/cmd/installer/processor/compose.go:62-82]()

---

## Version Checking & Component Inventory

The version checking subsystem gathers version metadata from running Docker containers, image registries, and the local file system. It packages these into component inventories before querying the update server.

### CheckResult Structure

The `CheckResult` struct tracks health and update availability flags across all deployed stacks and components:

| Field | Type | Description |
|-------|------|-------------|
| `UpdateServerAccessible` | `bool` | Whether the remote update server can be reached |
| `InstallerIsUpToDate` | `bool` | Installer binary version status |
| `PentagiIsUpToDate` | `bool` | PentAGI stack version status |
| `GraphitiIsUpToDate` | `bool` | Graphiti stack version status |
| `LangfuseIsUpToDate` | `bool` | Langfuse stack version status |
| `ObservabilityIsUpToDate` | `bool` | Observability stack version status |
| `WorkerIsUpToDate` | `bool` | Worker image version status |

Sources:
- [backend/cmd/installer/checker/checker.go:74-118]()

### Component Gathering and Product State Interrogation

The `gatherComponents()` method inspects image components across PentAGI, Graphiti, Langfuse, and Observability stacks [backend/cmd/installer/checker/components.go:137-152](). Concurrently, `gatherProductInfo()` executes an internal introspection command inside the running PentAGI container to gather runtime schema and engine states [backend/cmd/installer/checker/product_info.go:53-112]().

### Diagram: Component and Product Info Gathering Flow
```mermaid
sequenceDiagram
    participant H as "defaultCheckHandler<br/>checker.go"
    participant D as "client.Client<br/>helpers.go"
    participant C as "Container / Image<br/>PentagiContainerName"
    participant P as "productInfoBinary<br/>/opt/pentagi/bin/pentagi"
    participant S as "Update Server<br/>DefaultUpdateServerEndpoint"
    
    H->>D: gatherComponents(ctx, CheckResult)
    D->>C: ContainerList / Inspect
    C-->>D: Image Hash & Reference
    D-->>H: reportedComponents
    
    H->>D: gatherProductInfo(ctx)
    D->>P: ExecCreate("-info")
    P-->>D: Multiplexed Stdout/Stderr
    D-->>H: productInfoFromOutput() JSON
    
    H->>S: POST /api/v1/updates/check
    S-->>H: CheckUpdatesResponse
    H->>H: applyUpdateAnswer()
```
Sources:
- [backend/cmd/installer/checker/checker.go:43-56]()
- [backend/cmd/installer/checker/components.go:137-152]()
- [backend/cmd/installer/checker/product_info.go:53-132]()

---

## Component Update Operations

Updates are managed by the processor package, mapping stack types to specific handlers such as `composeOperationsImpl` for Docker Compose stacks [backend/cmd/installer/processor/compose.go:28-34]() and direct Docker API calls for worker images.

### Stack Update Strategies

1. **Compose Stacks (PentAGI, Graphiti, Langfuse, Observability)**:
   - **Download**: Pulls latest images using `docker compose pull` [backend/cmd/installer/processor/compose.go:67-69]().
   - **Update**: Re-creates containers with `docker compose up -d` [backend/cmd/installer/processor/compose.go:62-65]().
2. **Worker Image Updates**:
   - Pulls the configured penetration testing worker image directly via the Docker daemon API client.
3. **Installer Binary Updates**:
   - Queries the update server for download URLs [backend/cmd/installer/processor/update.go:105-123]()
   - Downloads the binary to a temporary file [backend/cmd/installer/processor/update.go:157-202]()
   - Verifies the SHA256 checksum [backend/cmd/installer/processor/update.go:204-226]()
   - Atomically replaces the current binary and restarts [backend/cmd/installer/processor/update.go:68-95]()

Sources:
- [backend/cmd/installer/processor/compose.go:62-125]()
- [backend/cmd/installer/processor/update.go:68-226]()

---

## Factory Reset Procedures

Factory reset performs a full system teardown, purging containers, networks, and associated persistent volumes [backend/cmd/installer/processor/logic.go:143-200]().

### Reset vs Purge Operations

| Operation | Containers | Volumes | Images | Networks |
|-----------|------------|---------|--------|----------|
| **Remove** | Stops & removes | Preserved | Preserved | Preserved |
| **Purge** | Stops & removes | Removed (`-v`) | Preserved | Preserved |
| **Purge Images** | Stops & removes | Removed (`-v`) | Removed (`--rmi all`) | Preserved |

The `purgeStack()` method uses `docker compose down -v` to tear down volumes [backend/cmd/installer/processor/compose.go:75-77](), while `purgeImagesStack()` purges both volumes and container images [backend/cmd/installer/processor/compose.go:80-82](). Factory reset is permitted when `CanFactoryReset()` evaluates to true [backend/cmd/installer/checker/checker.go:268-270]().

Sources:
- [backend/cmd/installer/checker/checker.go:268-270]()
- [backend/cmd/installer/processor/logic.go:143-200]()
- [backend/cmd/installer/processor/compose.go:71-82]()

---

## Update Server Protocol & Configuration

Communication with the update server relies on structured request payloads sent to `https://update.pentagi.com` [backend/cmd/installer/checker/checker.go:56]().

### Configuration Reference

| Environment Variable / Constant | Default | Description |
|---------------------------------|---------|-------------|
| `UPDATE_SERVER_URL` | `https://update.pentagi.com` | Base endpoint for update checks |
| `HTTP_PROXY` | _(empty)_ | Proxy routing for external update requests |

Sources:
- [backend/cmd/installer/checker/checker.go:43-57]()
- [backend/cmd/installer/processor/update.go:228-241]()

---

# Page: Development & Testing

# Development & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [backend/cmd/etester/main.go](backend/cmd/etester/main.go)
- [backend/cmd/ftester/main.go](backend/cmd/ftester/main.go)
- [backend/cmd/installer/processor/pg.go](backend/cmd/installer/processor/pg.go)
- [backend/cmd/pentagi/main.go](backend/cmd/pentagi/main.go)
- [backend/docs/database.md](backend/docs/database.md)
- [backend/pkg/observability/otelclient.go](backend/pkg/observability/otelclient.go)
- [backend/pkg/observability/otelclient_test.go](backend/pkg/observability/otelclient_test.go)
- [docker-compose.e2e.yml](docker-compose.e2e.yml)
- [frontend/docs/e2e.md](frontend/docs/e2e.md)
- [licenses/README.md](licenses/README.md)
- [scripts/generate-licenses.sh](scripts/generate-licenses.sh)

</details>



This page provides a high-level guide for developers working on PentAGI, covering the dual-stack development architecture, integrated debugging workflows, backend/frontend testing tools, CI/CD pipelines, and contribution workflows.

## Development Environment Setup

Local development requires Go 1.24, Node.js 23, and a running PostgreSQL instance [backend/cmd/pentagi/main.go:120-123](). VS Code is the recommended IDE, utilizing provided launch configurations to manage service lifecycles and debugging sessions. The backend is managed via Go modules, while the frontend uses `pnpm` [frontend/docs/e2e.md:14-17]().

For VSCode launch configurations, running local development without Docker, hot reloading, and live debugging, see **[Development Environment Setup (#12.1)]()**.

### Integrated Development Stack

```mermaid
graph TB
    subgraph "VS Code Workspace"
        Launch["launch.json"]
        Env[".env"]
    end
    
    subgraph "Frontend Stack (Node.js 23)"
        Vite["Vite Dev Server"]
        TS["TypeScript"]
        Apollo["Apollo Client"]
    end
    
    subgraph "Backend Stack (Go 1.24)"
        Gin["Gin Gonic Router"]
        GQLGen["gqlgen Schema Gen"]
        GORM["GORM + lib/pq"]
        OTEL["NewTelemetryClient"]
    end
    
    Launch --> Vite
    Launch --> Gin
    
    Vite -.-> Apollo
    Apollo -- "GraphQL" --> Gin
    Gin -.-> GQLGen
    Gin --> GORM
    Gin -.-> OTEL

    style Launch stroke-dasharray: 5 5
    style OTEL stroke-width:2px
```
Sources: [backend/cmd/pentagi/main.go:28-37](), [backend/pkg/observability/otelclient.go:98-114]()

---

## Backend Testing Tools & Framework

PentAGI includes specialized CLI test utilities located in `backend/cmd/` (`ftester`, `etester`, `ctester`) to validate AI agent behavior, database schemas, and embedding stores [backend/cmd/etester/main.go:30-156](), [backend/cmd/ftester/main.go:30-169](). Go unit tests are organized alongside packages to verify service logic.

For details on `ftester` (function testing), `etester` (embedding testing), `ctester` (provider testing), and benchmark reports, see **[Backend Testing Tools & Framework (#12.2)]()**.

### Backend Testing Architecture

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserCmd["'Run embedding test'"]
        AgentExec["'Execute tool call'"]
    end

    subgraph "Code Entity Space (Backend Tools)"
        ETesterMain["backend/cmd/etester/main.go"]
        FTesterMain["backend/cmd/ftester/main.go"]
        DBSetup["backend/pkg/database/tenant.go"]
        Embedder["backend/pkg/providers/embeddings/"]
    end

    UserCmd --> ETesterMain
    ETesterMain --> DBSetup
    ETesterMain --> Embedder

    AgentExec --> FTesterMain
    FTesterMain --> DBSetup

    style ETesterMain stroke-width:2px
    style FTesterMain stroke-width:2px
    style DBSetup stroke-width:2px
```
Sources: [backend/cmd/etester/main.go:30-116](), [backend/cmd/ftester/main.go:30-150]()

---

## Frontend E2E Testing (Playwright)

The frontend test suite uses Playwright to run end-to-end scenarios across different tiers (mock, local stack, and live stand) [frontend/docs/e2e.md:28-56](). The default tier runs fully offline against network mocks, enabling rapid validation without external keys.

For configuration tiers, route manifests, GraphQL/WS mock cassettes, mock-LLM servers, and visual snapshots, see **[Frontend E2E Testing (Playwright) (#12.3)]()**.

### Frontend Testing Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        UIRender["'Render settings page'"]
        A11yCheck["'Verify accessibility'"]
    end

    subgraph "Code Entity Space (Frontend E2E)"
        PlaywrightConfig["frontend/e2e/playwright.config.ts"]
        LocalScript["frontend/e2e/tools/run-local-tier.sh"]
        ComposeE2E["docker-compose.e2e.yml"]
    end

    UIRender --> PlaywrightConfig
    PlaywrightConfig --> LocalScript
    LocalScript --> ComposeE2E

    style PlaywrightConfig stroke-width:2px
    style LocalScript stroke-width:2px
    style ComposeE2E stroke-width:2px
```
Sources: [frontend/docs/e2e.md:28-63](), [docker-compose.e2e.yml:1-89]()

---

## CI/CD Pipeline

Automated workflows in GitHub Actions handle continuous integration, testing, cross-platform builds, and Docker image publishing (`vxcontrol/pentagi`) [CONTRIBUTING.md:55-64](). The pipeline enforces strict license checks and vulnerability scans using `osv-scanner` [CONTRIBUTING.md:41-45]().

For detailed workflows (`ci`, `e2e`, `e2e-report`, `e2e-stand`), release automation, and license generation scripts, see **[CI/CD Pipeline (#12.4)]()**.

---

## Contributing Guide

Contributions follow strict coding and license compliance guidelines [CONTRIBUTING.md:1-25](). All new dependencies must use MIT-compatible licenses, and contributors are required to update dependency manifests and run license generation scripts prior to pull request submission [CONTRIBUTING.md:26-39]().

For code style rules, pull request workflows, and the `proposals/` directory guidelines, see **[Contributing Guide (#12.5)]()**.

---
**Sources:**
- [frontend/docs/e2e.md:1-111]()
- [backend/cmd/pentagi/main.go:1-197]()
- [backend/pkg/observability/otelclient_test.go:1-108]()
- [CLAUDE.md:1-63]()
- [backend/pkg/observability/otelclient.go:1-210]()
- [.gitignore:1-46]()
- [backend/cmd/etester/main.go:1-156]()
- [docker-compose.e2e.yml:1-89]()
- [backend/docs/database.md:1-129]()
- [backend/cmd/ftester/main.go:1-169]()
- [CONTRIBUTING.md:1-74]()
- [backend/cmd/installer/processor/pg.go:1-184]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/launch.json](.vscode/launch.json)
- [backend/pkg/graph/context.go](backend/pkg/graph/context.go)
- [backend/pkg/providers/glm/models.yml](backend/pkg/providers/glm/models.yml)
- [backend/pkg/providers/kimi/models.yml](backend/pkg/providers/kimi/models.yml)
- [backend/pkg/providers/openai/models.yml](backend/pkg/providers/openai/models.yml)
- [backend/pkg/providers/qwen/config.yml](backend/pkg/providers/qwen/config.yml)
- [backend/pkg/providers/qwen/models.yml](backend/pkg/providers/qwen/models.yml)
- [examples/tests/qwen-cloud-report.md](examples/tests/qwen-cloud-report.md)
- [examples/tests/qwen-report.md](examples/tests/qwen-report.md)
- [frontend/docs/live-testing.md](frontend/docs/live-testing.md)
- [frontend/src/components/shared/markdown-editor/markdown-editor-heading-autoformat.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-heading-autoformat.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-heading-autoformat.ts](frontend/src/components/shared/markdown-editor/markdown-editor-heading-autoformat.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-marked.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-marked.test.ts)

</details>



This document explains how to configure a local development environment for PentAGI without Docker, enabling hot reloading, debugging, and rapid iteration. For information about Docker-based deployment and the installer CLI, see [Installation & Deployment](#11). For testing tools and CI/CD workflows, see [Backend Testing Tools & Framework](#12.2) and [Frontend E2E Testing (Playwright)](#12.3).

## Purpose and Scope

The scope of this document covers setting up, configuring, running, and debugging the PentAGI backend (`backend/cmd/pentagi/main.go` [/.vscode/launch.json:8]()) and frontend (`frontend/` [/.vscode/launch.json:43]()) locally using VSCode launch configurations [/.vscode/launch.json:3-117](), live testing workflows [/[frontend/docs/live-testing.md:1-1208]()], hot-reloading mechanisms, and specialized developer utilities (`ctester`, `ftester`, `etester`).

Sources: [/.vscode/launch.json:1-117](), [frontend/docs/live-testing.md:1-25]()

## Repository Structure & Code Entity Mapping

The PentAGI repository is partitioned into distinct Go and TypeScript/React packages. The following diagram maps the high-level system components and developer tools to their underlying code entities and entrypoints.

"Codebase Directory Structure"
```mermaid
graph TB
    subgraph "PentAGI Repository"
        Root["/"]
        Backend["backend/"]
        Frontend["frontend/"]
        VSCode[".vscode/"]
        Env[".env"]
        
        Root --> Backend
        Root --> Frontend
        Root --> VSCode
        Root --> Env
        
        Backend --> BackendCmd["cmd/"]
        Backend --> BackendPkg["pkg/"]
        Backend --> GoMod["go.mod"]
        
        BackendCmd --> MainApp["pentagi/main.go"]
        BackendCmd --> Installer["installer/"]
        BackendCmd --> Ftester["ftester/"]
        BackendCmd --> Ctester["ctester/"]
        BackendCmd --> Etester["etester/"]
        
        Frontend --> FrontendSrc["src/"]
        Frontend --> PackageJSON["package.json"]
        Frontend --> ViteConfig["vite.config.ts"]
        
        VSCode --> LaunchJSON["launch.json"]
    end
```

Sources: [frontend/package.json:1-142](), [backend/go.mod:1-74](), [/.vscode/launch.json:1-117]()

## Prerequisites and System Requirements

The following dependencies must be installed locally to execute the backend and frontend components without Docker:

| Tool | Version | Purpose | Code Reference / Workflow |
| :--- | :--- | :--- | :--- |
| Go | 1.24+ | Backend compilation and execution | `backend/go.mod` [backend/go.mod:3]() |
| Node.js | 23+ | Frontend build system and package management | `frontend/package.json` [frontend/package.json:75]() |
| pnpm | 10+ | Frontend dependency resolution | `frontend/package.json` [frontend/package.json:142]() |
| PostgreSQL | 15+ | Relational data persistence and `pgvector` store | `backend/pkg/database/` |

Sources: [frontend/package.json:142](), [/.github/workflows/ci.yml:24, 49](), [backend/go.mod:3]()

## Backend Development Setup

### Go Module Initialization and Dependencies

The backend manages dependencies via Go modules [backend/go.mod:1-74]() utilizing `Gin` for HTTP/GraphQL routing, `sqlc` for type-safe SQL operations, and LangChain components for LLM interactions.

To initialize modules and download dependencies:
```bash
cd backend
go mod download
```

Sources: [backend/go.mod:1-74](), [/.github/workflows/ci.yny:77]()

### Environment Configuration & Runtime Flags

The backend expects specific environment variables for database connectivity, CORS allowances, and service endpoints. These are predefined in VSCode launch profiles [/.vscode/launch.json:11-26]() or read from the root `.env` file [/.vscode/launch.json:10]():

- `DATABASE_URL`: PostgreSQL connection string (e.g., `postgres://postgres:postgres@localhost:5432/pentagidb?sslmode=disable`) [/.vscode/launch.json:15]()
- `SERVER_PORT`: Port binding for the Go API server (default `8080`) [/.vscode/launch.json:13]()
- `CORS_ORIGINS`: Allowed cross-origin policies [/.vscode/launch.json:12]()
- `STATIC_URL`: Static file server URL [/.vscode/launch.json:17]()

Sources: [/.vscode/launch.json:10-26]()

## Frontend Development Setup

### Dependencies & Build Pipeline

The frontend is a React 19 application bundled with Vite and written in TypeScript [frontend/package.json:75, 137](). Package management is handled through `pnpm` [frontend/package.json:142]().

```bash
cd frontend
pnpm install
```

### Vite Proxy Configuration

Vite proxies `/api` and GraphQL WebSocket requests to the local Go backend running on port `8080` [/.vscode/launch.json:13](), supporting HMR during local UI development [frontend/package.json:9]().

Sources: [frontend/package.json:5-142](), [/.vscode/launch.json:13]()

## VSCode Launch Configurations & Integrated Debugging

The repository provides `.vscode/launch.json` [/.vscode/launch.json:1-117]() containing orchestration profiles for debugging both backend and frontend components simultaneously.

The relationship between VSCode launch configurations, background runtime processes, and underlying code entities is illustrated below:

"VSCode Debugging Flow"
```mermaid
graph LR
    subgraph "VSCode Launch Profiles (.vscode/launch.json)"
        LaunchBackend["Launch Go Backend<br/>program: backend/cmd/pentagi/"]
        LaunchFrontend["Launch Frontend<br/>runtimeExecutable: pnpm run dev"]
        LaunchBrowser["Launch Browser<br/>url: http://localhost:8000"]
        LaunchAgents["Launch Agents Tests<br/>program: backend/cmd/ctester/"]
    end
    
    subgraph "Runtime Code Entities"
        BackendMain["pentagi/main.go<br/>Port: 8080"]
        ViteDevServer["vite.config.ts<br/>Port: 8000"]
        ChromeBrowser["Chrome DevTools<br/>webRoot: frontend/src"]
        CtesterMain["ctester/main.go<br/>LLM Validation Suite"]
    end
    
    LaunchBackend -.-> BackendMain
    LaunchFrontend -.-> ViteDevServer
    LaunchBrowser -.-> ChromeBrowser
    LaunchAgents -.-> CtesterMain
    
    BackendMain -.-> PostgreSQL["PostgreSQL DB<br/>localhost:5432"]
    ViteDevServer -.-> Proxy["Proxy /api to 8080"]
    Proxy -.-> BackendMain
```

Sources: [/.vscode/launch.json:1-117](), [frontend/vite.config.ts:37-49]()

### Specialized Testing Utilities in Launch Configs

The launch configuration file defines commands for invoking core CLI diagnostic and test harnesses:
- **Launch Agents Tests (`ctester`)**: Invokes `backend/cmd/ctester/` using configuration files like `examples/configs/moonshot.provider.yml` [/.vscode/launch.json:56-73]() and outputting markdown test logs (`examples/tests/moonshot-report.md`) [/.vscode/launch.json:106]().
- **Model Configurations**: Test profiles validate LLM providers such as Qwen (`backend/pkg/providers/qwen/models.yml`, `backend/pkg/providers/qwen/config.yml`) [backend/pkg/providers/qwen/models.yml:1-149](), [backend/pkg/providers/qwen/config.yml:1-136](), GLM (`backend/pkg/providers/glm/models.yml`) [backend/pkg/providers/glm/models.yml:1-186](), and OpenAI (`backend/pkg/providers/openai/models.yml`) [backend/pkg/providers/openai/models.yml:1-129]().

Sources: [/.vscode/launch.json:52-117](), [backend/pkg/providers/qwen/models.yml:1-149](), [backend/pkg/providers/qwen/config.yml:1-136](), [backend/pkg/providers/glm/models.yml:1-186]()

## Development Workflow Patterns

### GraphQL Type Generation
Modifications to `backend/pkg/graph/schema.graphqls` require regenerating frontend TypeScript types via `graphql-codegen` [frontend/package.json:103](). Execute:
```bash
pnpm run graphql:generate
```
This updates generated hooks and types in `frontend/src/graphql/`.

### Live Testing & Stack Selection
When validating changes against a running stack (as opposed to pure UI work via `pnpm dev`), developers must build and deploy container images reflecting local changes rather than relying solely on proxy targets, avoiding configuration discrepancies regarding `COOKIE_SIGNING_SALT` and provider keys [frontend/docs/live-testing.md:1-127]().

Sources: [frontend/package.json:103](), [frontend/docs/live-testing.md:1-127]()

---

# Page: Backend Testing Tools & Framework

# Backend Testing Tools & Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/cmd/ftester/worker/args_test.go](backend/cmd/ftester/worker/args_test.go)
- [backend/cmd/ftester/worker/interactive.go](backend/cmd/ftester/worker/interactive.go)
- [backend/cmd/ftester/worker/interactive_test.go](backend/cmd/ftester/worker/interactive_test.go)
- [backend/cmd/installer/wizard/models/main_menu.go](backend/cmd/installer/wizard/models/main_menu.go)
- [backend/cmd/installer/wizard/models/main_menu_test.go](backend/cmd/installer/wizard/models/main_menu_test.go)
- [backend/pkg/controller/prompter.go](backend/pkg/controller/prompter.go)
- [backend/pkg/controller/prompter_test.go](backend/pkg/controller/prompter_test.go)
- [backend/pkg/docker/fixtures_test.go](backend/pkg/docker/fixtures_test.go)
- [backend/pkg/docker/flow_commands_test.go](backend/pkg/docker/flow_commands_test.go)
- [backend/pkg/providers/anthropic/config.yml](backend/pkg/providers/anthropic/config.yml)
- [backend/pkg/providers/anthropic/models.yml](backend/pkg/providers/anthropic/models.yml)
- [backend/pkg/providers/minimax/config.yml](backend/pkg/providers/minimax/config.yml)
- [backend/pkg/providers/provider/failover.go](backend/pkg/providers/provider/failover.go)
- [backend/pkg/providers/provider/failover_test.go](backend/pkg/providers/provider/failover_test.go)
- [backend/pkg/server/auth/auth_middleware.go](backend/pkg/server/auth/auth_middleware.go)
- [backend/pkg/server/models/api_tokens_test.go](backend/pkg/server/models/api_tokens_test.go)
- [backend/pkg/server/models/assistants_test.go](backend/pkg/server/models/assistants_test.go)
- [backend/pkg/server/models/flows.go](backend/pkg/server/models/flows.go)
- [backend/pkg/server/models/flows_test.go](backend/pkg/server/models/flows_test.go)
- [backend/pkg/server/models/init.go](backend/pkg/server/models/init.go)
- [backend/pkg/server/models/init_test.go](backend/pkg/server/models/init_test.go)
- [backend/pkg/server/models/prompts_test.go](backend/pkg/server/models/prompts_test.go)
- [backend/pkg/server/models/providers_test.go](backend/pkg/server/models/providers_test.go)
- [backend/pkg/server/models/users.go](backend/pkg/server/models/users.go)
- [backend/pkg/server/models/users_test.go](backend/pkg/server/models/users_test.go)
- [backend/pkg/server/response/http.go](backend/pkg/server/response/http.go)
- [backend/pkg/server/response/http_test.go](backend/pkg/server/response/http_test.go)
- [backend/pkg/server/services/flows_test.go](backend/pkg/server/services/flows_test.go)
- [backend/pkg/server/services/users.go](backend/pkg/server/services/users.go)
- [backend/pkg/server/services/users_test.go](backend/pkg/server/services/users_test.go)
- [backend/pkg/tools/memory_utils.go](backend/pkg/tools/memory_utils.go)
- [examples/configs/deepinfra.provider.yml](examples/configs/deepinfra.provider.yml)
- [examples/configs/hcnsec.provider.yml](examples/configs/hcnsec.provider.yml)
- [examples/tests/anthropic-report.md](examples/tests/anthropic-report.md)
- [examples/tests/bedrock-report.md](examples/tests/bedrock-report.md)
- [examples/tests/custom-openai-report.md](examples/tests/custom-openai-report.md)
- [examples/tests/deepinfra-report.md](examples/tests/deepinfra-report.md)
- [examples/tests/hcnsec-report.md](examples/tests/hcnsec-report.md)

</details>



PentAGI provides a dedicated suite of command-line testing tools and unit test frameworks for validating backend subsystems: `ctester` for LLM provider and agent configuration testing, `ftester` for function and tool execution testing, and `etester` for vector embedding and pgvector validation. Additionally, the Go codebase maintains an extensive unit test suite covering API services, database models, validators, and failover mechanics.

This document details the implementation, architecture, and organization of these backend testing tools. For frontend testing, see [page 12.3](). For development environment configuration, see [page 12.1]().

---

## 1. Provider Tester (`ctester`) & Benchmark Reports

The `ctester` utility validates LLM provider integrations and agent parameter mappings across all 13 specialized agent types [examples/tests/anthropic-report.md:9-21](). It evaluates success rates, response latencies, structured JSON output capabilities, and reasoning modes for built-in providers (OpenAI, Anthropic, Gemini, Bedrock, Ollama, Custom, DeepSeek, GLM, Kimi, Qwen) and custom configurations [backend/cmd/ctester/main.go:35]().

### Architecture & Execution Flow

The `ctester` tool uses a worker pool to execute test suites in parallel, orchestrated via `tester.TestProvider()` [backend/cmd/ctester/main.go:33-123]().

**Diagram: ctester Execution and Code Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["CLI Command Execution"] --> ProviderInit["Initialize Provider Client"]
        ProviderInit --> RunTests["Execute Agent Test Matrix"]
        RunTests --> GenerateReport["Generate Markdown Report"]
    end

    subgraph "Code Entity Space"
        main["main.go:33-123"] --> createProvider["main.go:125-243"]
        createProvider --> testProvider["tester.TestProvider()"]
        testProvider --> workerPool["workerPool()"]
        workerPool --> convertResults["convertToAgentResults()"]
        convertResults --> printReport["PrintSummaryReport()"]
    end

    CLI -.-> main
    ProviderInit -.-> createProvider
    RunTests -.-> testProvider
    GenerateReport -.-> printReport

    style main fill:#f9f,stroke:#333,stroke-width:2px
    style createProvider fill:#bbf,stroke:#333,stroke-width:2px
    style testProvider fill:#ccf,stroke:#333,stroke-width:2px
```
Sources: [backend/cmd/ctester/main.go:33-123](), [backend/cmd/ctester/main.go:125-243]()

### Benchmark Reports (`examples/tests/`)

Benchmark results are serialized into markdown reports under `examples/tests/` (e.g., `anthropic-report.md`, `deepseek-report.md`, `bedrock-report.md`). These reports capture model-specific latencies and success rates for every agent role.

**Summary from Anthropic Benchmark (`examples/tests/anthropic-report.md`):**

| Agent Role | Model | Reasoning Mode | Success Rate | Average Latency | Source |
|------------|-------|----------------|--------------|-----------------|--------|
| `simple` | `claude-haiku-4-5` | `false` | 25/25 (100.00%) | 1.981s | [examples/tests/anthropic-report.md:9]() |
| `primary_agent` | `claude-sonnet-5` | `true` (adaptive) | 26/26 (100.00%) | 2.799s | [examples/tests/anthropic-report.md:11]() |
| `generator` | `claude-opus-4-8` | `true` (adaptive) | 26/26 (100.00%) | 4.156s | [examples/tests/anthropic-report.md:13]() |
| `pentester` | `claude-sonnet-5` | `true` (adaptive) | 26/26 (100.00%) | 3.007s | [examples/tests/anthropic-report.md:21]() |

Sources: [examples/tests/anthropic-report.md:1-24]()

---

## 2. Function Tester (`ftester`)

The `ftester` tool validates individual tool implementations, terminal commands, and filesystem interactions. It ensures that agent tool calls conform to strict JSON schemas before being dispatched to sandbox environments.

### Schema Validation & Tool Testing

The `schema` package underpins `ftester` by ensuring argument and response structures are validated prior to execution.

- **`Valid()`**: Verifies internal schema syntax and structure [backend/pkg/schema/schema_test.go:11-78]().
- **`ValidateGo()`**: Validates native Go maps against schema constraints, including required fields [backend/pkg/schema/schema_test.go:185-222]().
- **`GetValidator()`**: Instantiates the underlying `gojsonschema` validator wrapper [backend/pkg/schema/schema_test.go:80-113]().

Sources: [backend/pkg/schema/schema_test.go:11-222]()

---

## 3. Embedding Tester (`etester`)

The `etester` CLI tool validates the pgvector embedding subsystem. It initializes PostgreSQL connection pools configured with the `pgvector` extension, testing vector generation, storage persistence, and similarity search accuracy.

**Diagram: etester System Integration**

```mermaid
graph TD
    subgraph "Execution Entry"
        main["backend/cmd/etester/main.go"] --> initDeps["Initialize CLI Commands"]
    end

    subgraph "Command Subsystems"
        initDeps --> testCmd["test: Validate Embedding Generation"]
        initDeps --> infoCmd["info: Retrieve Vector Stats"]
        initDeps --> flushCmd["flush: Clear Vector Store"]
        initDeps --> searchCmd["search: Run Similarity Query"]
    end

    subgraph "Database & Embeddings"
        testCmd --> connPool["pgxpool.NewWithConfig()"]
        searchCmd --> embedder["embeddings.New()"]
        connPool --> pgvector["PostgreSQL pgvector Extension"]
        embedder --> pgvector
    end
```
Sources: [backend/cmd/etester/main.go:27-112]()

---

## 4. Go Unit Test Organization & Model Suite

The Go backend organizes unit tests alongside implementation packages (e.g., `services`, `models`, `controller`, `provider`). 

### Model Validation Test Suite

The `models` package utilizes `github.com/go-playground/validator/v10` to enforce domain constraints. These rules are tested extensively in `backend/pkg/server/models/init_test.go`.

| Validator Tag | Purpose | Validation Rule | Source |
|---------------|---------|-----------------|--------|
| `stpass` | Strong Password | Minimum 8 chars, mixed letter cases, special characters | [backend/pkg/server/models/init_test.go:17-49]() |
| `vmail` | Email / Login | Valid email format or `admin` special case | [backend/pkg/server/models/init_test.go:51-80]() |
| `solid` | Identifiers | Alphanumeric, underscores, and dashes only | [backend/pkg/server/models/init_test.go:112-114]() |
| `semver` | Versioning | Standard Semantic Versioning (`1.2.3`) | [backend/pkg/server/models/init_test.go:114]() |
| `oauth_min_scope` | OAuth Scopes | Must include `openid` and `email` | [backend/pkg/server/models/init_test.go:82-110]() |

Sources: [backend/pkg/server/models/init_test.go:10-114]()

### Entity Testing Matrix

Every database model and controller service implements comprehensive unit tests covering CRUD operations, error handling, and transaction rollbacks.

**Diagram: Unit Test Organization and Service Testing Flow**

```mermaid
graph TD
    subgraph "Test Suite Entry"
        goTest["go test ./pkg/..."] --> packageSelection["Select Package"]
    end

    subgraph "Test Packages & Files"
        packageSelection --> modelsPkg["backend/pkg/server/models/"]
        packageSelection --> servicesPkg["backend/pkg/server/services/"]
        packageSelection --> providerPkg["backend/pkg/providers/provider/"]
    end

    subgraph "Specific Test Files"
        modelsPkg --> flowTest["flows_test.go: TestFlows_Valid_RefusesExactlyTheInvalidField"]
        modelsPkg --> providerTest["providers_test.go: TestProviders_Valid_RefusesExactlyTheInvalidField"]
        servicesPkg --> userTest["users_test.go: TestUsers_CreateUser_StoresTheUser"]
        providerTest --> failoverTest["failover_test.go: TestFailover_SwitchesToTheBackupOnlyWhenPrimaryFails"]
    end

    style goTest fill:#f9f,stroke:#333,stroke-width:2px
    style modelsPkg fill:#bbf,stroke:#333,stroke-width:2px
    style servicesPkg fill:#ccf,stroke:#333,stroke-width:2px
```
Sources: [backend/pkg/server/models/flows_test.go:11-70](), [backend/pkg/server/models/providers_test.go:11-47](), [backend/pkg/server/services/users_test.go:41-139](), [backend/pkg/providers/provider/failover_test.go:115-191]()

- **`Provider` Model Validation**: Tests required name, config presence, and type validity [backend/pkg/server/models/providers_test.go:11-47]().
- **`Flow` Status Transitions**: Validates flow states (`created`, `running`, `waiting`, `finished`, `failed`) and patch action payloads [backend/pkg/server/models/flows_test.go:11-70]().
- **`UserService`**: Tests user creation, transaction rollbacks on missing preference tables, and password updates [backend/pkg/server/services/users_test.go:41-139]().
- **Provider Failover**: Verifies that `WithFailover` correctly routes calls to backup providers when primary endpoints return vendor errors while ignoring context cancellations [backend/pkg/providers/provider/failover_test.go:115-191]().

Sources: [backend/pkg/server/models/flows_test.go:11-70](), [backend/pkg/server/models/providers_test.go:11-47](), [backend/pkg/server/services/users_test.go:41-139](), [backend/pkg/providers/provider/failover_test.go:115-191]()

---

# Page: Frontend E2E Testing (Playwright)

# Frontend E2E Testing (Playwright)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e-report.yml](.github/workflows/e2e-report.yml)
- [.github/workflows/e2e-stand.yml](.github/workflows/e2e-stand.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docker-compose.e2e.yml](docker-compose.e2e.yml)
- [frontend/.gitignore](frontend/.gitignore)
- [frontend/docs/e2e.md](frontend/docs/e2e.md)
- [frontend/e2e/fixtures/backend.ts](frontend/e2e/fixtures/backend.ts)
- [frontend/e2e/helpers/a11y.ts](frontend/e2e/helpers/a11y.ts)
- [frontend/e2e/helpers/contrast.ts](frontend/e2e/helpers/contrast.ts)
- [frontend/e2e/helpers/editor.ts](frontend/e2e/helpers/editor.ts)
- [frontend/e2e/helpers/reconnect.ts](frontend/e2e/helpers/reconnect.ts)
- [frontend/e2e/helpers/subscriptions.ts](frontend/e2e/helpers/subscriptions.ts)
- [frontend/e2e/helpers/terminal.ts](frontend/e2e/helpers/terminal.ts)
- [frontend/e2e/mock-llm/scenario.mjs](frontend/e2e/mock-llm/scenario.mjs)
- [frontend/e2e/mock-llm/server.mjs](frontend/e2e/mock-llm/server.mjs)
- [frontend/e2e/mocks/cassette.ts](frontend/e2e/mocks/cassette.ts)
- [frontend/e2e/mocks/cassettes/api-tokens.ts](frontend/e2e/mocks/cassettes/api-tokens.ts)
- [frontend/e2e/mocks/cassettes/base.ts](frontend/e2e/mocks/cassettes/base.ts)
- [frontend/e2e/mocks/cassettes/dashboard.ts](frontend/e2e/mocks/cassettes/dashboard.ts)
- [frontend/e2e/mocks/cassettes/flows.ts](frontend/e2e/mocks/cassettes/flows.ts)
- [frontend/e2e/mocks/cassettes/knowledges.ts](frontend/e2e/mocks/cassettes/knowledges.ts)
- [frontend/e2e/mocks/cassettes/resources.ts](frontend/e2e/mocks/cassettes/resources.ts)
- [frontend/e2e/mocks/cassettes/settings-prompts.ts](frontend/e2e/mocks/cassettes/settings-prompts.ts)
- [frontend/e2e/mocks/cassettes/templates.ts](frontend/e2e/mocks/cassettes/templates.ts)
- [frontend/e2e/mocks/install.ts](frontend/e2e/mocks/install.ts)
- [frontend/e2e/mocks/world.ts](frontend/e2e/mocks/world.ts)
- [frontend/e2e/mocks/world.unit.test.ts](frontend/e2e/mocks/world.unit.test.ts)
- [frontend/e2e/mocks/ws-graphql.ts](frontend/e2e/mocks/ws-graphql.ts)
- [frontend/e2e/mocks/ws-graphql.unit.test.ts](frontend/e2e/mocks/ws-graphql.unit.test.ts)
- [frontend/e2e/playwright.config.ts](frontend/e2e/playwright.config.ts)
- [frontend/e2e/route-manifest.unit.test.ts](frontend/e2e/route-manifest.unit.test.ts)
- [frontend/e2e/routes.ts](frontend/e2e/routes.ts)
- [frontend/e2e/specs/auth.setup.ts](frontend/e2e/specs/auth.setup.ts)
- [frontend/e2e/specs/cross/a11y.spec.ts](frontend/e2e/specs/cross/a11y.spec.ts)
- [frontend/e2e/specs/cross/contrast.spec.ts](frontend/e2e/specs/cross/contrast.spec.ts)
- [frontend/e2e/specs/cross/nav.spec.ts](frontend/e2e/specs/cross/nav.spec.ts)
- [frontend/e2e/specs/cross/palette.spec.ts](frontend/e2e/specs/cross/palette.spec.ts)
- [frontend/e2e/specs/cross/themes.spec.ts](frontend/e2e/specs/cross/themes.spec.ts)
- [frontend/e2e/specs/crud/api-tokens.spec.ts](frontend/e2e/specs/crud/api-tokens.spec.ts)
- [frontend/e2e/specs/crud/knowledges.spec.ts](frontend/e2e/specs/crud/knowledges.spec.ts)
- [frontend/e2e/specs/crud/resources.spec.ts](frontend/e2e/specs/crud/resources.spec.ts)
- [frontend/e2e/specs/crud/template-detail.spec.ts](frontend/e2e/specs/crud/template-detail.spec.ts)
- [frontend/e2e/specs/crud/templates.spec.ts](frontend/e2e/specs/crud/templates.spec.ts)
- [frontend/e2e/specs/dashboard/dashboard.spec.ts](frontend/e2e/specs/dashboard/dashboard.spec.ts)
- [frontend/e2e/specs/flows/create.spec.ts](frontend/e2e/specs/flows/create.spec.ts)
- [frontend/e2e/specs/flows/lifecycle.spec.ts](frontend/e2e/specs/flows/lifecycle.spec.ts)
- [frontend/e2e/specs/flows/messages.spec.ts](frontend/e2e/specs/flows/messages.spec.ts)
- [frontend/e2e/specs/flows/reconnect.spec.ts](frontend/e2e/specs/flows/reconnect.spec.ts)
- [frontend/e2e/specs/flows/tabs.spec.ts](frontend/e2e/specs/flows/tabs.spec.ts)
- [frontend/e2e/specs/real/flow-run.spec.ts](frontend/e2e/specs/real/flow-run.spec.ts)
- [frontend/e2e/specs/real/stand-smoke.spec.ts](frontend/e2e/specs/real/stand-smoke.spec.ts)
- [frontend/e2e/specs/settings/prompt-detail.spec.ts](frontend/e2e/specs/settings/prompt-detail.spec.ts)
- [frontend/e2e/specs/settings/prompts.spec.ts](frontend/e2e/specs/settings/prompts.spec.ts)
- [frontend/e2e/specs/settings/providers.spec.ts](frontend/e2e/specs/settings/providers.spec.ts)
- [frontend/e2e/specs/visual/settings-providers-populated.spec.ts-snapshots/settings-providers-populated-dark-visual-linux.png](frontend/e2e/specs/visual/settings-providers-populated.spec.ts-snapshots/settings-providers-populated-dark-visual-linux.png)
- [frontend/e2e/specs/visual/settings-providers-populated.spec.ts-snapshots/settings-providers-populated-light-visual-linux.png](frontend/e2e/specs/visual/settings-providers-populated.spec.ts-snapshots/settings-providers-populated-light-visual-linux.png)
- [frontend/e2e/tools/run-local-tier.sh](frontend/e2e/tools/run-local-tier.sh)
- [frontend/e2e/tools/run-visual.sh](frontend/e2e/tools/run-visual.sh)
- [frontend/e2e/tools/serve-dist.mjs](frontend/e2e/tools/serve-dist.mjs)
- [frontend/e2e/tsconfig.json](frontend/e2e/tsconfig.json)
- [frontend/src/styles/index.css](frontend/src/styles/index.css)
- [licenses/README.md](licenses/README.md)
- [scripts/generate-licenses.sh](scripts/generate-licenses.sh)

</details>



## Purpose and Scope
This page documents the end-to-end (E2E) testing suite for PentAGI's React-based frontend, implemented using Playwright [frontend/docs/e2e.md:1-10](). The testing infrastructure is designed around three execution tiers (`mock`, `local`, and `stand`) [frontend/e2e/playwright.config.ts:28-32](), a deterministic mock world model for GraphQL and WebSocket traffic [frontend/e2e/mocks/world.ts:68-84](), automated route-manifest coverage [frontend/e2e/routes.ts:62-136](), a mock-LLM server for containerized agent runs [frontend/e2e/mock-llm/server.mjs](), and comprehensive accessibility/contrast compliance suites [frontend/e2e/specs/cross/a11y.spec.ts](), [frontend/e2e/specs/cross/contrast.spec.ts]().

---

## 1. Test Tiers and Configuration

The Playwright test suite is controlled by the `E2E_TIER` environment variable and defined in `frontend/e2e/playwright.config.ts` [frontend/e2e/playwright.config.ts:6-32](). 

### Execution Tiers
* **`mock` (Default)**: Runs fully offline against Playwright route and WebSocket mocks replaying cassettes against the production frontend bundle (`vite preview`) [frontend/e2e/playwright.config.ts:28-32](), [frontend/docs/e2e.md:51-53](). It uses `retries: 0` to catch timing regressions [frontend/e2e/playwright.config.ts:99-102]().
* **`local`**: Drives a branch-built Docker Compose stack (`pentagi-e2e`) combined with an OpenAI-compatible mock LLM (`frontend/e2e/mock-llm/server.mjs`) executing real GraphQL, WebSocket, and pub-sub flows end-to-end (`specs/real/**`) [frontend/docs/e2e.md:54]().
* **`stand`**: Targets a live deployment using authenticated storage states to run smoke suites (`@stand`) against version-skew changes [frontend/e2e/playwright.config.ts:31](), [frontend/docs/e2e.md:55]().

```mermaid
graph TD
    subgraph "Execution Spaces"
        Config["playwright.config.ts"] -->|E2E_TIER=mock| MockProj["mock-chromium / visual"]
        Config -->|E2E_TIER=local| LocalProj["setup & real-chromium"]
        Config -->|E2E_TIER=stand| StandProj["stand-chromium"]
    end

    subgraph "Code Entities"
        MockProj -->|Uses| MW["MockWorld (frontend/e2e/mocks/world.ts)"]
        LocalProj -->|Hits| Compose["Docker Stack & server.mjs"]
        StandProj -->|Auth state| AuthSetup["auth.setup.ts"]
    end

    style Config fill:none,stroke:#000,stroke-width:2px
    style MW fill:none,stroke:#000,stroke-width:2px
```

*Sources: [frontend/e2e/playwright.config.ts:1-140](), [frontend/docs/e2e.md:49-56]()*

---

## 2. Route Manifest and Affected-Route Selection

The test harness maintains a declarative route manifest (`ROUTE_MANIFEST`) in `frontend/e2e/routes.ts` that enumerates core pages, accessibility waivers, ready indicators, and underlying source files [frontend/e2e/routes.ts:17-31]().

```typescript
export interface RouteManifestEntry {
    a11yWaivers?: A11yWaiver[];
    cassette: () => Cassette;
    path: string;
    ready: (page: Page) => Locator;
    sources: string[];
    tabs?: RouteTab[];
}
```

This mapping associates UI routes with specific source directories (`src/pages/...`, `src/features/...`, `src/components/...`), allowing CI pipelines to perform targeted test selection based on changed files.

```mermaid
graph TD
    GitDiff["Git Changed Files"] -->|Mapped against| Manifest["ROUTE_MANIFEST (frontend/e2e/routes.ts)"]
    Manifest -->|Identifies| Routes["Affected Routes e.g., routes.flows"]
    Routes -->|Executes| Playwright["Playwright Runner with Cassette"]

    style Manifest fill:none,stroke:#000,stroke-width:2px
    style Routes fill:none,stroke:#000,stroke-width:2px
```

*Sources: [frontend/e2e/routes.ts:17-104](), [frontend/route-manifest.unit.test.ts]()*

---

## 3. GraphQL/WS Mock Cassettes and World Model

To eliminate backend dependencies in the `mock` tier, PentAGI intercepts network calls using `MockWorld` (`frontend/e2e/mocks/world.ts`) [frontend/e2e/mocks/world.ts:68-84](). 

### World Model (`MockWorld`)
`MockWorld` evaluates incoming REST requests, GraphQL operations, and WebSocket subscriptions against predefined cassettes (`frontend/e2e/mocks/cassettes/flows.ts`) [frontend/e2e/mocks/world.ts:106-165](). It handles:
* **Subset Matching (`isSubsetMatch`)**: Validates that query variables and REST payloads conform to expected structures [frontend/e2e/mocks/world.ts:30-38]().
* **Cursor State & Sequence Tracking**: Tracks pagination and multi-step mutations without fragmenting cursors when volatile timestamps or idempotency keys are injected [frontend/e2e/mocks/world.ts:115-120], [frontend/e2e/mocks/world.ts:147-151]().
* **WebSocket Multiplexing**: Manages subscription streams and replays frames over `graphql-ws` connections [frontend/e2e/mocks/ws-graphql.ts]().

```mermaid
graph TD
    Client["React Frontend Apollo Client"] -->|GraphQL/WS/REST| Interceptor["Mock Interceptor"]
    Interceptor -->|Evaluates| MW["MockWorld (frontend/e2e/mocks/world.ts)"]
    MW -->|Matches subset| Cassette["Cassette (frontend/e2e/mocks/cassettes/flows.ts)"]
    Cassette -->|Returns payload| MW
    MW -->|Streams frames| Client

    style MW fill:none,stroke:#000,stroke-width:2px
    style Cassette fill:none,stroke:#000,stroke-width:2px
```

*Sources: [frontend/e2e/mocks/world.ts:1-165](), [frontend/e2e/mocks/cassettes/flows.ts:1-199]()*

---

## 4. Mock-LLM Server and Local Tier Integration

For the `local` execution tier, PentAGI spins up a dedicated containerized environment using `docker-compose.e2e.yml` [docker-compose.e2e.yml](). 

* **Mock-LLM Server (`frontend/e2e/mock-llm/server.mjs`)**: Mimics OpenAI chat-completion endpoints, returning deterministic agent transcripts, tool calls, and completion tokens.
* **Sandbox Isolation**: Containers are seeded starting from ID `90001` (`pentagi-terminal-<id>`) to prevent collisions with active developer stacks, and are automatically purged upon test completion [frontend/docs/e2e.md:57-63]().

*Sources: [frontend/e2e/mock-llm/server.mjs](), [docker-compose.e2e.yml](), [frontend/docs/e2e.md:57-64]()*

---

## 5. Authentication Fixtures and State Management

Authenticated test runs leverage global setup scripts to acquire tokens and persist storage state:
* **`frontend/e2e/specs/auth.setup.ts`**: Performs login against the backend or mock provider, saving session cookies and local storage tokens to `frontend/e2e/.auth/user.json` [frontend/e2e/playwright.config.ts:26](), [frontend/e2e/specs/auth.setup.ts]().
* **Test Fixtures (`frontend/e2e/fixtures/test.ts`)**: Injects custom test options, backend parameters, and error log monitors (`pageErrorLog`) into test contexts [frontend/e2e/specs/cross/a11y.spec.ts:1](), [frontend/e2e/specs/dashboard/dashboard.spec.ts:3]().

*Sources: [frontend/e2e/specs/auth.setup.ts](), [frontend/e2e/playwright.config.ts:26]()*

---

## 6. Visual Snapshots and Accessibility/Contrast Specs

PentAGI enforces strict UI regression guardrails through automated visual, accessibility (`axe-core`), and contrast checking suites [frontend/e2e/specs/cross/a11y.spec.ts:1-73](), [frontend/e2e/specs/cross/contrast.spec.ts:1-174]().

### Accessibility & Contrast Testing
* **A11y Scanning (`frontend/e2e/helpers/a11y.ts`)**: Sweeps routes across both `light` and `dark` themes for `axe-core` violations, utilizing waiver exemptions for known edge cases [frontend/e2e/specs/cross/a11y.spec.ts:11-54]().
* **Contrast Probing (`frontend/e2e/helpers/contrast.ts`)**: Dynamically mounts DOM probes for buttons, badge variants, and syntax highlighting tokens (e.g., Highlight.js tokens `.hljs-keyword`, `.hljs-string`), asserting compliance with WCAG AA normal contrast thresholds ($\ge 4.5:1$) [frontend/e2e/helpers/contrast.ts:3-83](), [frontend/e2e/specs/cross/contrast.spec.ts:23-44](), [frontend/e2e/specs/cross/contrast.spec.ts:117-173]().
* **Visual Regression Guardrails (`frontend/e2e/playwright.config.ts`)**: Configured with strict pixel thresholds (`maxDiffPixels: 200`, `threshold: 0.02`) and restricted to run inside pinned Docker containers (`e2e/tools/run-visual.sh`) to prevent host-font and anti-aliasing discrepancies [frontend/e2e/playwright.config.ts:10-18](), [frontend/e2e/playwright.config.ts:52-54]().

```mermaid
graph TD
    Theme["Theme Context (light / dark)"] -->|Mounts Probes| ContrastHelper["contrast.ts / a11y.ts"]
    ContrastHelper -->|Measures color values| DOM["DOM Probes / ProseMirror Editor"]
    DOM -->|Evaluates ratio >= 4.5| Assertion["Expect AA Normal Pass"]

    style ContrastHelper fill:none,stroke:#000,stroke-width:2px
    style DOM fill:none,stroke:#000,stroke-width:2px
```

*Sources: [frontend/e2e/specs/cross/a11y.spec.ts:1-73](), [frontend/e2e/helpers/contrast.ts:1-184](), [frontend/e2e/specs/cross/contrast.spec.ts:1-174](), [frontend/e2e/playwright.config.ts:10-54]()*

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/e2e-report.yml](.github/workflows/e2e-report.yml)
- [.github/workflows/e2e-stand.yml](.github/workflows/e2e-stand.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [backend/cmd/installer/checker/checker.go](backend/cmd/installer/checker/checker.go)
- [backend/cmd/installer/checker/helpers.go](backend/cmd/installer/checker/helpers.go)
- [backend/cmd/installer/checker/helpers_test.go](backend/cmd/installer/checker/helpers_test.go)
- [backend/cmd/installer/checker/updates.go](backend/cmd/installer/checker/updates.go)
- [backend/cmd/installer/checker/updates_test.go](backend/cmd/installer/checker/updates_test.go)
- [backend/go.mod](backend/go.mod)
- [backend/go.sum](backend/go.sum)
- [docker-compose.e2e.yml](docker-compose.e2e.yml)
- [frontend/docs/e2e.md](frontend/docs/e2e.md)
- [frontend/e2e/playwright.config.ts](frontend/e2e/playwright.config.ts)
- [frontend/e2e/specs/visual/settings-providers-populated.spec.ts-snapshots/settings-providers-populated-dark-visual-linux.png](frontend/e2e/specs/visual/settings-providers-populated.spec.ts-snapshots/settings-providers-populated-dark-visual-linux.png)
- [frontend/e2e/specs/visual/settings-providers-populated.spec.ts-snapshots/settings-providers-populated-light-visual-linux.png](frontend/e2e/specs/visual/settings-providers-populated.spec.ts-snapshots/settings-providers-populated-light-visual-linux.png)
- [frontend/e2e/tools/run-local-tier.sh](frontend/e2e/tools/run-local-tier.sh)
- [frontend/e2e/tools/run-visual.sh](frontend/e2e/tools/run-visual.sh)
- [frontend/e2e/tools/serve-dist.mjs](frontend/e2e/tools/serve-dist.mjs)
- [licenses/README.md](licenses/README.md)
- [scripts/generate-licenses.sh](scripts/generate-licenses.sh)

</details>



This document describes the continuous integration and continuous deployment (CI/CD) infrastructure for PentAGI. It covers the GitHub Actions workflows, build processes, multi-platform Docker image publishing, E2E testing gates, license generation scripts, and release automation.

---

## 1. Workflow Triggers and Concurrency

PentAGI's CI/CD pipeline is orchestrated via GitHub Actions workflows defined in `.github/workflows/ci.yml`, `.github/workflows/e2e.yml`, and `.github/workflows/e2e-report.yml`. 

### Triggers and Isolation
- **Pull Requests (`pull_request`)**: Triggers linting, codegen checks, and unit/E2E tests on `opened`, `synchronize`, and `reopened` events [.github/workflows/ci.yml:8-9](). Fork PRs are fully supported as validation steps run without secrets.
- **Pushes (`push`)**: Targets the `main` branch and semantic version tags matching `v[0-9]+.[0-9]+.[0-9]+` [.github/workflows/ci.yml:10-14]().
- **Concurrency Control**: Cancels in-progress jobs for PRs when a new commit is pushed, preventing wasted runner minutes [.github/workflows/ci.yml:17-19]().

```mermaid
graph TD
    PR["pull_request / push / workflow_dispatch"] --> CI_YML[".github/workflows/ci.yml"]
    CI_YML --> LintTest["job: lint-and-test"]
    LintTest --> DockerBuild["job: docker-build (main / tags only)"]
    
    PR --> E2E_YML[".github/workflows/e2e.yml"]
    E2E_YML --> E2EMock["job: e2e-mock"]
    E2E_YML --> E2EVisual["job: e2e-visual"]
    E2EMock --> E2EReport[".github/workflows/e2e-report.yml"]

    Sources: [.github/workflows/ci.yml:1-24](), [.github/workflows/e2e.yml:1-43]()
```

**Sources:** [.github/workflows/ci.yml:1-24](), [.github/workflows/e2e.yml:1-43]()

---

## 2. Lint and Test Job (`lint-and-test`)

The `lint-and-test` job in `.github/workflows/ci.yml` validates code integrity across both frontend and backend modules before any build or deploy operation proceeds.

### Key Validation Steps
1. **Node Version Verification**: Asserts that version pins match `frontend/.nvmrc` and `Dockerfile` [.github/workflows/ci.yml:33-38]().
2. **Go & pnpm Setup**: Configures Go with caching on `backend/go.sum` and sets up Node.js with `pnpm` caching [.github/workflows/ci.yml:39-62]().
3. **Frontend Validation**: Executes `pnpm install --frozen-lockfile` [frontend/package.json](), Prettier formatting, linting, and TypeScript compilation [frontend/e2e/playwright.config.ts](). It checks GraphQL codegen freshness by diffing `src/graphql/types.ts` against schema definitions [.github/workflows/ci.yml:83-103]().
4. **Backend Validation**: Generates embedded installer assets (`go run generate.go` in `backend/cmd/installer/files`) [backend/cmd/installer/checker/checker.go](), executes static analysis via `golangci-lint`, and runs unit tests using `go test ./... -race -v` [.github/workflows/ci.yml:127-141]().

**Sources:** [.github/workflows/ci.yml:25-141](), [backend/cmd/installer/checker/checker.go:1-50]()

---

## 3. Multi-Architecture Build Process

The project builds production artifacts and multi-platform Docker images utilizing a multi-stage `Dockerfile`.

### Build Pipeline Architecture

```mermaid
graph TD
    subgraph "Docker Build Stages (Dockerfile)"
        Stage1["FROM node:24.17.0-slim AS frontend-compiler"] --> FE_Build["pnpm run build (dist)"]
        Stage2["FROM golang:1.26-bookworm AS api-builder"] --> GO_Build["go build -ldflags (pentagi, ctester, ftester, etester)"]
        Stage3["FROM alpine:3.23.5"] --> FinalRuntime["Production Runtime Environment"]
        
        FE_Build --> FinalRuntime
        GO_Build --> FinalRuntime
    end

    subgraph "Code Entities"
        FE_Build --> |"frontend/src/"| Vite["Vite Bundler"]
        GO_Build --> |"backend/cmd/pentagi"| MainBin["pentagi binary"]
        GO_Build --> |"backend/cmd/ctester"| CtesterBin["ctester utility"]
    end

    Sources: [Dockerfile:1-187]()
```

### Build Targets
The `api-builder` stage compiles binaries with embedded version metadata using Go linker flags (`ldflags`):
- `pentagi`: `backend/cmd/pentagi` — Main AI penetration testing engine and API server [Dockerfile:97-104]().
- `ctester`: `backend/cmd/ctester` — Provider and agent connectivity testing tool [Dockerfile:106-113]().
- `ftester`: `backend/cmd/ftester` — Function and tool execution testing tool [Dockerfile:115-122]().
- `etester`: `backend/cmd/etester` — Embedding testing tool [Dockerfile:124-131]().

**Sources:** [Dockerfile:1-187](), [.github/workflows/ci.yml:142-172]()

---

## 4. E2E Testing Pipelines

End-to-end testing runs via Playwright (`.github/workflows/e2e.yml`) across multiple tiers as defined in `frontend/e2e/playwright.config.ts`.

### Test Tiers
- **`mock` Tier**: Runs fully offline against network mocks using the production bundle built via `vite preview` [frontend/e2e/playwright.config.ts:28-32](). No backend or LLM keys required.
- **`local` Tier**: Runs real GraphQL/WS/pub-sub end-to-end flows using an isolated docker-compose stack (`docker-compose.e2e.yml`) and a mock LLM server [frontend/e2e/tools/run-local-tier.sh:37-41]().
- **`stand` Tier**: Executes smoke tests against a live deployment stand [frontend/e2e/playwright.config.ts:31-31]().

**Sources:** [.github/workflows/e2e.yml:40-106](), [frontend/e2e/playwright.config.ts:1-140](), [frontend/docs/e2e.md:1-56]()

---

## 5. Release Automation & Version Injection

Version metadata is calculated dynamically based on Git tags and commit hashes, injected at compile-time via Go linker flags.

### Version Calculation and Injection

```mermaid
graph TD
    subgraph "Version Logic (.github/workflows/ci.yml)"
        GitTag["git describe --tags --abbrev=0"] --> CheckTag{"Commit == Tag Commit?"}
        CheckTag -- "Yes" --> RelVer["PACKAGE_VER = Tag Version"]
        CheckTag -- "No" --> DevVer["PACKAGE_VER = Latest Tag + REV Hash"]
    end

    subgraph "Linker Injection (Dockerfile / ci.yml)"
        RelVer --> LDF["-X pentagi/pkg/version.PackageVer=${PACKAGE_VER}"]
        DevVer --> LDF
        LDF --> GoCmd["go build -ldflags"]
    end

    GoCmd --> Binaries["Generated Binaries"]

    Sources: [.github/workflows/ci.yml:148-162](), [Dockerfile:57-65]()
```

**Sources:** [.github/workflows/ci.yml:148-162](), [Dockerfile:57-65]()

---

## 6. License Auditing and Compliance

Automated scripts generate Software Bill of Materials (SBOM) and license reports for dependencies to ensure compliance.

- **Backend Audit**: Uses `go list -m all` and `go-licenses` to output CSV reports for Go modules [Dockerfile:92-95]().
- **Frontend Audit**: Uses `license-checker` to produce production dependency JSON and CSV reports [Dockerfile:37-41]().
- **Bundle Inclusion**: Reports are packaged inside the runtime container under `/opt/pentagi/licenses/` [Dockerfile:167-168]().

**Sources:** [Dockerfile:37-41](), [Dockerfile:92-95](), [Dockerfile:167-168]()

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docker-compose.e2e.yml](docker-compose.e2e.yml)
- [examples/proposals/tool_model_fallback.md](examples/proposals/tool_model_fallback.md)
- [examples/proposals/vertex_ai_provider.md](examples/proposals/vertex_ai_provider.md)
- [frontend/README.md](frontend/README.md)
- [frontend/docs/e2e.md](frontend/docs/e2e.md)
- [frontend/src/components/ui/badge.tsx](frontend/src/components/ui/badge.tsx)
- [frontend/src/components/ui/button.tsx](frontend/src/components/ui/button.tsx)
- [frontend/src/components/ui/context-menu.tsx](frontend/src/components/ui/context-menu.tsx)
- [frontend/src/components/ui/dropdown-menu.tsx](frontend/src/components/ui/dropdown-menu.tsx)
- [licenses/README.md](licenses/README.md)
- [scripts/generate-licenses.sh](scripts/generate-licenses.sh)

</details>



This document establishes the guidelines, coding standards, license requirements, proposal review procedures, and testing workflows for contributing to PentAGI.

---

## 1. Purpose and Scope

PentAGI is an automated security testing platform powered by AI agents, structured as a monorepo combining a Go backend and a React/TypeScript frontend [CONTRIBUTING.md:1-5](). This guide defines the exact processes, toolchains, and quality standards required for patches, feature proposals, and pull requests to be accepted into the repository.

Sources: [CONTRIBUTING.md:1-5]()

---

## 2. Development Prerequisites & Environment

Contributions require a standardized local development setup matching the production and CI runtime constraints.

**Required Toolchains:**
- **Go**: Version 1.24 (`backend/go.mod:3`, [.github/workflows/ci.yml:24]())
- **Node.js**: Version 23 (`frontend/package.json:1-122`, [.github/workflows/ci.yml:49]())
- **pnpm**: Version 10+ (`frontend/README.md:98`, [.github/workflows/ci.yml:41]())
- **Docker & Docker Compose**: For containerized execution and integration tests (`docker-compose.e2e.yml:1-90`)
- **PostgreSQL**: Version 14+ with the `pgvector` extension enabled.

Sources: [backend/go.mod:1-3](), [frontend/package.json:1-122](), [.github/workflows/ci.yml:20-52](), [docker-compose.e2e.yml:1-89]()

---

## 3. Code Style Guidelines & Lint Rules

Code style is strictly enforced via automated linters in CI.

### Frontend Code Style (TypeScript / React)
The frontend relies on ESLint, Prettier, and Tailwind CSS (`frontend/src/components/ui/badge.tsx:7-30`, `frontend/src/components/ui/button.tsx:7-36`).
- **Variants Configuration**: Component variants must be defined using `class-variance-authority` (`cva`) as seen in `badgeVariants` (`[frontend/src/components/ui/badge.tsx:7-30]()`) and `buttonVariants` (`[frontend/src/components/ui/button.tsx:7-36]()`).
- **Commands**: 
  - `pnpm run lint` executes ESLint across the codebase.
  - `pnpm run prettier:fix` formats TypeScript and CSS files.

### Backend Code Style (Go)
The Go backend follows standard idioms and is checked via `golangci-lint` [.github/workflows/ci.yml:74-85]().
- Run `go fmt ./...` and `go vet ./...` prior to commit.
- Binary builds must incorporate `-trimpath` flags and versioning link flags [.github/workflows/ci.yml:111-116]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        MainGo["backend/cmd/pentagi/main.go"]
        ConfigPkg["pkg/config/config.go"]
        ServerRouter["pkg/server/router.go"]
        BadgeComp["frontend/src/components/ui/badge.tsx"]
        ButtonComp["frontend/src/components/ui/button.tsx"]
        CIWorkflow[".github/workflows/ci.yml"]
    end

    subgraph "Validation Layer"
        GoVet["go vet ./..."]
        GoLint["golangci-lint run"]
        ESLint["pnpm run lint"]
        Prettier["pnpm run prettier:fix"]
    end

    MainGo --> ConfigPkg
    MainGo --> ServerRouter
    BadgeComp --> ESLint
    ButtonComp --> ESLint
    CIWorkflow --> GoLint
    CIWorkflow --> ESLint
```
**Code Style & Lint Validation Flow**

Sources: [frontend/src/components/ui/badge.tsx:7-30](), [frontend/src/components/ui/button.tsx:7-36](), [.github/workflows/ci.yml:74-122]()

---

## 4. License Compliance & Dependency Management

PentAGI is distributed under the **MIT License** [CONTRIBUTING.md:5](). All added dependencies must use MIT-compatible licenses [CONTRIBUTING.md:11]().

**Approved Dependency Licenses:**
- MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause, ISC, MPL-2.0 (unmodified), 0BSD [CONTRIBUTING.md:13-19]()

**Mandatory License Verification Steps:**
1. Update dependency trees:
   ```bash
   cd backend && go mod tidy
   cd ../frontend && pnpm install
   ```
   [CONTRIBUTING.md:28-32]()
2. Generate license reports using the project script [CONTRIBUTING.md:34-37](), [scripts/generate-licenses.sh:1-50]():
   ```bash
   ./scripts/generate-licenses.sh
   ```
   This populates `licenses/` with `backend-dependencies.txt`, `backend-licenses.csv`, `frontend-dependencies.json`, and `frontend-licenses.csv` [licenses/README.md:13-23]().
3. Scan using `osv-scanner` [CONTRIBUTING.md:41-45]():
   ```bash
   osv-scanner scan --experimental-licenses="MIT,Apache-2.0,BSD-2-Clause,BSD-3-Clause,ISC,MPL-2.0" backend
   ```

Sources: [CONTRIBUTING.md:1-53](), [licenses/README.md:1-43](), [scripts/generate-licenses.sh:1-50]()

---

## 5. Proposals Directory & Design RFCs

Major architecture changes or new runtime subsystems must first be introduced as a Markdown Request for Comments (RFC) proposal inside the `examples/proposals/` directory.

- **Examples**: 
  - `examples/proposals/tool_model_fallback.md` details fallback policies for tool failures and missing CLI executables `[examples/proposals/tool_model_fallback.md:1-94]()`.
  - `examples/proposals/vertex_ai_provider.md` outlines native GCP Vertex AI authentication architectures `[examples/proposals/vertex_ai_provider.md:1-138]()`.
- **Review Policy**: Proposals must clearly delineate Goals, Non-Goals, and Proposed v1 Designs before any code implementation begins `[examples/proposals/tool_model_fallback.md:9-29]()`.

Sources: [examples/proposals/tool_model_fallback.md:1-94](), [examples/proposals/vertex_ai_provider.md:1-138]()

---

## 6. Pull Request Process & CI/CD Workflow

All code contributions must be submitted via pull requests using `.github/PULL_REQUEST_TEMPLATE.md` [.github/PULL_REQUEST_TEMPLATE.md:1-120]().

**Checklist Requirements:**
- Complete the Description (Problem and Solution) [.github/PULL_REQUEST_TEMPLATE.md:6-18]().
- Fill out the Testing and Verification section with reproduction steps [.github/PULL_REQUEST_TEMPLATE.md:44-64]().
- Ensure all CI checks pass [.github/PULL_REQUEST_TEMPLATE.md:93-103]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        PRTemplate[".github/PULL_REQUEST_TEMPLATE.md"]
        CIYaml[".github/workflows/ci.yml"]
        GenLicenses["scripts/generate-licenses.sh"]
    end

    PRTemplate --> Submit["Open Pull Request"]
    Submit --> LintJob["golangci-lint & pnpm lint"]
    LintJob --> TestJob["go test ./... & Vitest"]
    TestJob --> LicenseCheck["osv-scanner & GenLicenses"]
    LicenseCheck --> MergeAllowed{"All Checks Pass?"}
    MergeAllowed -- Yes --> DockerBuild["Docker Build & Publish"]
```
**Pull Request & CI Validation Pipeline**

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-120](), [.github/workflows/ci.yml:1-206](), [scripts/generate-licenses.sh:1-50]()

---

## 7. Frontend E2E Testing & Test Tiers

Frontend changes are verified using Playwright across multiple isolation tiers (`frontend/docs/e2e.md:1-111`, `docker-compose.e2e.yml:1-90`).

**Test Tiers:**
1. **`mock` tier (Default)**: Runs offline against network mocks, replaying cassettes against the production bundle (`frontend/docs/e2e.md:28-53`).
2. **`local` tier**: Uses `docker-compose.e2e.yml` to spin up an isolated backend stack (`pentagi-e2e`) combined with an OpenAI-compatible mock LLM (`frontend/docs/e2e.md:54-56`, `docker-compose.e2e.yml:26-90`).
3. **`stand` tier**: Runs smoke tests against a live staging deployment (`frontend/docs/e2e.md:55`).

```mermaid
graph TD
    subgraph "Test Execution Space"
        PlaywrightConfig["frontend/playwright.config.ts"]
        MockTier["pnpm e2e (Mock Tier)"]
        LocalTier["run-local-tier.sh"]
        ComposeE2E["docker-compose.e2e.yml"]
        MockLLMService["mock-llm service"]
        PentagiService["pentagi service"]
    end

    subgraph "Verification Artifacts"
        LastRun["frontend/e2e/test-results/.last-run.json"]
        ComposeLog["e2e/test-results/compose.log"]
    end

    PlaywrightConfig --> MockTier
    PlaywrightConfig --> LocalTier
    LocalTier --> ComposeE2E
    ComposeE2E --> MockLLMService
    ComposeE2E --> PentagiService
    MockTier --> LastRun
    LocalTier --> ComposeLog
```
**Frontend E2E Execution & Mock Infrastructure**

Sources: [frontend/docs/e2e.md:1-111](), [docker-compose.e2e.yml:1-89]()

---

## 8. Security Requirements

Any contributions touching authentication, passwords, or cryptographic material must abide by strict security rules:
- **Password Policies**: Minimum length of 12 characters, requiring uppercase, lowercase, numbers, and special characters.
- **Validation**: Must be enforced symmetrically on both frontend inputs and backend validation handlers.
- **Cleanup**: Entrypoint scripts must ensure sensitive temporary assets (such as CA private keys) are purged upon shutdown.

Sources: [CONTRIBUTING.md:1-53]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [backend/cmd/installer/processor/docker.go](backend/cmd/installer/processor/docker.go)
- [backend/cmd/installer/wizard/controller/controller.go](backend/cmd/installer/wizard/controller/controller.go)
- [backend/cmd/installer/wizard/locale/locale.go](backend/cmd/installer/wizard/locale/locale.go)
- [backend/cmd/installer/wizard/models/docker_form.go](backend/cmd/installer/wizard/models/docker_form.go)
- [backend/cmd/installer/wizard/models/server_settings_form.go](backend/cmd/installer/wizard/models/server_settings_form.go)
- [backend/docs/config.md](backend/docs/config.md)
- [backend/docs/docker.md](backend/docs/docker.md)
- [backend/docs/installer/installer-troubleshooting.md](backend/docs/installer/installer-troubleshooting.md)
- [backend/pkg/config/config.go](backend/pkg/config/config.go)
- [backend/pkg/config/config_test.go](backend/pkg/config/config_test.go)
- [backend/pkg/controller/assistant.go](backend/pkg/controller/assistant.go)
- [backend/pkg/controller/flow.go](backend/pkg/controller/flow.go)
- [backend/pkg/database/converter/converter.go](backend/pkg/database/converter/converter.go)
- [backend/pkg/database/querier.go](backend/pkg/database/querier.go)
- [backend/pkg/docker/client.go](backend/pkg/docker/client.go)
- [backend/pkg/docker/client_test.go](backend/pkg/docker/client_test.go)
- [backend/pkg/graph/generated.go](backend/pkg/graph/generated.go)
- [backend/pkg/graph/model/models_gen.go](backend/pkg/graph/model/models_gen.go)
- [backend/pkg/graph/resolver.go](backend/pkg/graph/resolver.go)
- [backend/pkg/graph/schema.graphqls](backend/pkg/graph/schema.graphqls)
- [backend/pkg/graph/schema.resolvers.go](backend/pkg/graph/schema.resolvers.go)
- [backend/pkg/server/services/graphql.go](backend/pkg/server/services/graphql.go)
- [backend/pkg/tools/terminal.go](backend/pkg/tools/terminal.go)
- [backend/pkg/tools/terminal_test.go](backend/pkg/tools/terminal_test.go)
- [backend/pkg/tools/tools.go](backend/pkg/tools/tools.go)
- [docker-compose-langfuse.yml](docker-compose-langfuse.yml)
- [docker-compose.yml](docker-compose.yml)
- [examples/guides/installation_configuration.md](examples/guides/installation_configuration.md)
- [frontend/graphql-schema.graphql](frontend/graphql-schema.graphql)
- [frontend/src/components/shared/markdown-editor/markdown-editor-code-fence.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-code-fence.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-content-integrity.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-content-integrity.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-extensions.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-extensions.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-extensions.ts](frontend/src/components/shared/markdown-editor/markdown-editor-extensions.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-inline-scan.ts](frontend/src/components/shared/markdown-editor/markdown-editor-inline-scan.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-marked.ts](frontend/src/components/shared/markdown-editor/markdown-editor-marked.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-paste.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-paste.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-paste.ts](frontend/src/components/shared/markdown-editor/markdown-editor-paste.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-table-pipes.test.ts](frontend/src/components/shared/markdown-editor/markdown-editor-table-pipes.test.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-table-pipes.ts](frontend/src/components/shared/markdown-editor/markdown-editor-table-pipes.ts)
- [frontend/src/components/shared/markdown-editor/markdown-editor-test-setup.ts](frontend/src/components/shared/markdown-editor/markdown-editor-test-setup.ts)
- [frontend/src/graphql/types.ts](frontend/src/graphql/types.ts)

</details>



## Purpose and Scope
This glossary defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the PentAGI platform. It serves as a technical reference linking the high-level penetration testing domain concepts to their concrete implementations in Go packages, database schemas, React components, and container configurations.

---

## Core Domain Concepts

### Flow
A **Flow** represents a complete penetration testing campaign, execution session, or target engagement managed by PentAGI. It acts as the root container for all tasks, subtasks, agent interactions, container instances, and execution logs.
*   **Implementation**: Coordinated by the flow worker and managed via database persistence queries [backend/pkg/graph/schema.resolvers.go:35-89]().
*   **Lifecycle State**: Flows progress through states such as created, running, finished, and stopped [backend/pkg/graph/schema.resolvers.go:148-184]().
*   **Data Flow**: Initialized via the `CreateFlow` GraphQL mutation which provisions workspace resources and assigns LLM provider contexts [backend/pkg/graph/schema.resolvers.go:35-89]().

Sources: [backend/pkg/graph/schema.resolvers.go:35-89]()

### Task & Subtask
A **Task** is a high-level operational objective within a Flow (e.g., service enumeration or vulnerability assessment). A **Subtask** is a granular, atomic step executed sequentially by specialized AI agents to fulfill a Task.
*   **Hierarchy**: Flows contain Tasks, which are further broken down into ordered Subtasks.
*   **Execution**: Handled through the tool execution engines and monitored by execution limits and detectors defined in configuration [backend/docs/config.md:195-202]().

Sources: [backend/docs/config.md:195-202]()

### Provider
A **Provider** is the modular abstraction layer connecting PentAGI to external or local Large Language Model (LLM) backends (such as OpenAI, Anthropic, Ollama, Bedrock, and custom endpoints).
*   **Configuration**: Configured via environment variables [,.env.example:75-166]() and runtime provider settings managed in the database [backend/docs/config.md:130-132]().
*   **Lifecycle**: Managed by provider controller structures that handle initialization, failover, and model selection.

Sources: [.env.example:75-166](), [backend/docs/config.md:130-132]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **AGI** | Penetration Testing Artificial General Intelligence. | [README.md:1-5]() |
| **Embedder** | Service translating text strings into numerical vectors for vector database storage and retrieval. | [.env.example:167-174]() |
| **Barrier Tool** | Control tools (such as completion or user prompt hooks) that govern agent loop continuation. | [backend/pkg/tools/tools.go:198-202]() |
| **ChainAST** | Abstract Syntax Tree representation used for parsing and summarizing message conversation chains. | [backend/docs/config.md:55-60]() |
| **Graphiti** | Knowledge graph client integration supporting Neo4j temporal and semantic relationship tracking. | [backend/docs/config.md:85-89]() |
| **Langfuse** | Observability and analytics platform for LLM trace collection, cost tracking, and observation scoring. | [backend/docs/config.md:94-98]() |
| **OTEL** | OpenTelemetry collector stack used for system-wide metrics, logging, and distributed tracing. | [.env.example:43-52]() |
| **PGVector** | PostgreSQL extension enabling vector similarity searches for long-term agent memory and document retrieval. | [.env.example:27-28]() |
| **Reflector** | Specialized validation routine or agent behavior pattern ensuring LLM tool calls adhere strictly to required schemas. | [backend/pkg/tools/tools.go:194-203]() |

Sources: [README.md:1-5](), [.env.example:27-52](), [.env.example:167-174](), [backend/docs/config.md:55-60](), [backend/docs/config.md:85-98](), [backend/pkg/tools/tools.go:194-203]()

---

## System Architecture Mapping

The following diagram bridges the high-level penetration testing domain concepts to their corresponding backend Go entity structures and execution executors.

### Workflow Entity Mapping
"Mapping penetration testing domains to backend Go structures"

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserGoal["UserObjective"]
        Campaign["PenetrationTestingCampaign"]
        Step["ActionableStep"]
    end

    subgraph "Code_Entity_Space"
        FlowEntity["database.Flow"]
        TaskEntity["database.Task"]
        SubtaskEntity["database.Subtask"]
    end

    subgraph "Execution_Logic"
        FlowExec["tools.flowToolsExecutor"]
        ContextExec["tools.ContextToolsExecutor"]
    end

    UserGoal -->|"Initiates"| FlowEntity
    Campaign -->|"Orchestrates"| TaskEntity
    Step -->|"ExecutedBy"| SubtaskEntity

    FlowEntity -->|"Uses"| FlowExec
    SubtaskEntity -->|"ContextVia"| ContextExec
```

Sources: [backend/pkg/graph/schema.resolvers.go:35-89](), [backend/pkg/tools/tools.go:166-204]()

---

## Security & Identity Terms

### API Token
A cryptographically secure Bearer token used for programmatic access to the REST and GraphQL APIs, decoupled from browser session authentication.
*   **Creation & Scope**: Governed by permission checks and user role assignments [backend/pkg/graph/schema.resolvers.go:35-62]().

Sources: [backend/pkg/graph/schema.resolvers.go:35-62]()

### Agent Types
Specialized AI behavioral roles configured via the agent matrix, including primary orchestrators, pentesters, coders, memorists, and searchers [backend/pkg/tools/tools.go:58-61]().

Sources: [backend/pkg/tools/tools.go:58-61]()

### Identity & Permission Mapping
"Verification flow for security identities and permissions"

```mermaid
graph LR
    subgraph "Identity_Entities"
        User["UserID"]
        Token["ApiToken"]
    end

    subgraph "Verification_Logic"
        PermCheck["validatePermission"]
        FlowCheck["validatePermissionWithFlowID"]
    end

    subgraph "Action_Execution"
        CreateFlow["CreateFlowResolver"]
        StopFlow["StopFlowResolver"]
    end

    User --> PermCheck
    Token --> PermCheck
    PermCheck --> CreateFlow
    FlowCheck --> StopFlow
```

Sources: [backend/pkg/graph/schema.resolvers.go:35-164]()

---

## Infrastructure & Observability Components

### Pentest Docker Image
The sandboxed container environment (defaulting to Kali Linux or Debian-based images) where security tools (`nmap`, `sqlmap`, `metasploit`) execute [backend/pkg/docker/client.go:33-40]().
*   **Isolation**: Managed via the Docker API client supporting container exec attachments, volume mounts, and port forwarding ranges [backend/pkg/docker/client.go:95-111]().

Sources: [backend/pkg/docker/client.go:33-111]()

### Terminal Tooling
*   **Terminal Client**: Executes containerized shell commands with strict timeout guardrails and stream logging [backend/pkg/docker/client.go:100-108]().
*   **Anonymization**: Intercepts command inputs and outputs via the `anonymizer` package to strip sensitive strings before logging or transmission [backend/pkg/tools/tools.go:188-192]().

Sources: [backend/pkg/docker/client.go:100-108](), [backend/pkg/tools/tools.go:188-192]()

### Log Providers
Specialized persistence interfaces capturing system events:
*   **TermLogProvider**: Records terminal input/output and container state changes [backend/pkg/tools/tools.go:123-133]().
*   **SearchLogProvider**: Captures external web and vulnerability search queries and engine results [backend/pkg/tools/tools.go:110-121]().
*   **ToolCallLogProvider**: Tracks execution duration, input arguments, and success/failure states for every tool invocation [backend/pkg/tools/tools.go:149-160]().

Sources: [backend/pkg/tools/tools.go:110-160]()