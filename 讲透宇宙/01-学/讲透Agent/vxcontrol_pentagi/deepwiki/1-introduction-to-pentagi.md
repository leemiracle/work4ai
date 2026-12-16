<!-- source: DeepWiki mcp.deepwiki.com · repo vxcontrol/pentagi · page 1 Introduction to PentAGI · fetched 2026-11-13 -->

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

