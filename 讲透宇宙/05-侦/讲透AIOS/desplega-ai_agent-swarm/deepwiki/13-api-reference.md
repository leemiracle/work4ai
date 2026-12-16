<!-- source: DeepWiki mcp.deepwiki.com · repo desplega-ai/agent-swarm · page 13 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [MCP.md](MCP.md)
- [README.md](README.md)
- [charts/agent-swarm/Chart.yaml](charts/agent-swarm/Chart.yaml)
- [docs-site/content/docs/(documentation)/guides/harness-configuration.mdx](docs-site/content/docs/(documentation)/guides/harness-configuration.mdx)
- [docs-site/content/docs/(documentation)/index.mdx](docs-site/content/docs/(documentation)/index.mdx)
- [docs-site/content/docs/(documentation)/reference/environment-variables.mdx](docs-site/content/docs/(documentation)/reference/environment-variables.mdx)
- [docs-site/content/docs/(documentation)/reference/mcp-tools.mdx](docs-site/content/docs/(documentation)/reference/mcp-tools.mdx)
- [docs-site/content/docs/api-reference/index.mdx](docs-site/content/docs/api-reference/index.mdx)
- [docs-site/content/docs/api-reference/meta.json](docs-site/content/docs/api-reference/meta.json)
- [openapi.json](openapi.json)
- [package.json](package.json)
- [scripts/generate-openapi.ts](scripts/generate-openapi.ts)
- [src/http/index.ts](src/http/index.ts)
- [src/server.ts](src/server.ts)
- [src/tests/tool-annotations.test.ts](src/tests/tool-annotations.test.ts)
- [src/tools/tool-config.ts](src/tools/tool-config.ts)
- [src/tools/workflows/index.ts](src/tools/workflows/index.ts)

</details>



This document provides comprehensive reference documentation for all HTTP endpoints and protocols exposed by the agent-swarm system. The API is organized into three layers: REST endpoints for dashboard and management operations, a specialized polling API for agent runtime operations, and the MCP (Model Context Protocol) interface for tool execution.

For information about the Web Dashboard UI that consumes these APIs, see [Web Dashboard](#9). For details on how agents execute tasks using the MCP tools, see [MCP Server and Tools](#2.4).

---

## Overview of API Layers

The agent-swarm HTTP server (defined in `src/http.ts`) exposes three distinct API surfaces, each optimized for different use cases:

**API Topology**
```mermaid
graph TB
    subgraph "HTTP Server [src/http/index.ts]"
        HealthCheck["/health<br/>Public health endpoint"]
        RestAPI["REST API<br/>/api/*<br/>Dashboard queries"]
        PollingAPI["Polling API<br/>/api/poll, /api/agents<br/>Agent runtime"]
        MCPAPI["MCP Endpoint<br/>/mcp<br/>Tool invocation"]
        GitHubWebhook["/api/github/webhook<br/>GitHub events"]
    end
    
    subgraph "Clients"
        Dashboard["Web Dashboard<br/>ui/ React app"]
        AgentRunner["Agent Runner<br/>src/cli.tsx worker"]
        ClaudeCLI["Claude CLI Process<br/>MCP client"]
        GitHub["GitHub Webhooks"]
    end
    
    Dashboard -->|"GET /api/agents<br/>GET /api/tasks<br/>GET /api/stats"| RestAPI
    AgentRunner -->|"POST /api/agents<br/>GET /api/poll<br/>POST /ping"| PollingAPI
    AgentRunner -->|"POST /api/session-logs<br/>POST /api/session-costs"| RestAPI
    ClaudeCLI -->|"MCP protocol<br/>StreamableHTTPServerTransport"| MCPAPI
    GitHub -->|"POST /api/github/webhook<br/>PR/Issue events"| GitHubWebhook
```

**API Layer Purposes**

| Layer | Purpose | Authentication | Primary Clients |
|-------|---------|----------------|-----------------|
| **REST API** | Dashboard queries, task management, agent administration | Bearer Auth | Web Dashboard, external tools |
| **Polling API** | Agent registration, work assignment, heartbeat tracking | Agent ID header | Agent Runner processes |
| **MCP Protocol** | Tool execution during Claude CLI sessions | Session-based | Claude CLI processes |
| **GitHub Webhook** | Event ingestion from GitHub App | HMAC signature | GitHub platform |

Sources: [src/http/index.ts:32-92](), [openapi.json:1-30]()

---

## Authentication and Headers

### API Key Authentication

The HTTP server supports API key authentication via the `AGENT_SWARM_API_KEY` (preferred) or `API_KEY` environment variables. All endpoints except `/health` and webhooks require authentication.

**Authorization Header Format**
```
Authorization: Bearer <API_KEY>
```

### Standard Request Headers

| Header | Required | Purpose | Used By |
|--------|----------|---------|---------|
| `X-Agent-ID` | Conditional | Identifies the agent making the request | Polling API, session endpoints |
| `MCP-Session-ID` | Conditional | Identifies the MCP protocol session | MCP endpoint |
| `Authorization` | Conditional | Bearer token for API key auth | All endpoints |
| `Content-Type` | POST/PUT | Should be `application/json` | Write operations |

Sources: [docs-site/content/docs/(documentation)/reference/environment-variables.mdx:13-14](), [openapi.json:15-27]()

---

## REST API Endpoints

The system exposes 265 endpoints across 38 categories, documented in the OpenAPI specification.

For details, see [REST API Endpoints](#13.1).

### Core REST Domains
- **Agents**: Registration and profile management.
- **Tasks**: Lifecycle management (create, finish, pause, resume).
- **Workflows**: DAG-based automation control.
- **Memory**: Vector search and retrieval management.
- **Stats**: Real-time metrics and dashboard data.

Sources: [docs-site/content/docs/api-reference/index.mdx:8-53](), [openapi.json:31-279]()

---

## Polling API

The Polling API implements a push-pull model for work assignment. Agents poll the `/api/poll` endpoint to receive work triggers like `task_assigned` or `unread_mentions`.

For details, see [Polling API](#13.2).

**Polling Sequence**
```mermaid
sequenceDiagram
    participant Runner as "Agent Runner [src/cli.tsx]"
    participant HTTP as "HTTP Server [src/http/index.ts]"
    participant DB as "Database [src/be/db.ts]"
    
    Runner->>HTTP: "POST /api/agents (Registration)"
    HTTP->>DB: "upsertAgent()"
    
    loop Every Interval
        Runner->>HTTP: "POST /ping (Heartbeat)"
        Runner->>HTTP: "GET /api/poll (Work Request)"
        HTTP->>DB: "Transaction: Check for available tasks"
        DB-->>HTTP: "Trigger: task_assigned"
        HTTP-->>Runner: "200 OK { trigger }"
    end
```

Sources: [src/http/index.ts:65](), [MCP.md:128-135]()

---

## MCP Protocol

The MCP endpoint (`/mcp`) provides tool execution capabilities for AI assistants like Claude Code. It uses `StreamableHTTPServerTransport` to maintain a stateful session for tool calls.

For details, see [MCP Protocol](#13.3).

### Tool Tiering
- **Core Tools**: Always available (e.g., `poll-task`, `send-task`, `store-progress`).
- **Deferred Tools**: Discovered via Tool Search (e.g., `create-schedule`, `trigger-workflow`).

**MCP Session Interaction**
```mermaid
graph LR
    subgraph "Agent Container"
        Claude["Claude Code CLI"]
        Harness["Harness Hook"]
    end
    
    subgraph "API Server"
        Transport["StreamableHTTPServerTransport"]
        MCPServer["MCP Server [src/server.ts]"]
        Registry["Tool Registry [src/tools/index.ts]"]
    end
    
    Claude -->|HTTP POST| Transport
    Transport --> MCPServer
    MCPServer --> Registry
    Registry -->|Tool Result| Claude
```

Sources: [docs-site/content/docs/(documentation)/reference/mcp-tools.mdx:8-15](), [src/http/index.ts:51-54]()

---

## Service Discovery & External Webhooks

### Service Registry
Agents can register long-running background services (via `register-service` tool). These are exposed via:
- `GET /api/services`: List active services.
- `GET /ecosystem`: Fetch PM2-compatible configuration for the agent.

### GitHub Webhooks
The `/api/github/webhook` endpoint translates GitHub events (Issues, PRs, Comments) into swarm tasks. It uses HMAC verification via `GITHUB_WEBHOOK_SECRET`.

Sources: [src/http/index.ts:41-46](), [MCP.md:66-69]()

---

## Reference Child Pages
- [REST API Endpoints](#13.1) — Detailed documentation of the OpenAPI spec and endpoint handlers.
- [Polling API](#13.2) — Deep dive into the agent-side polling loop and atomic work claiming.
- [MCP Protocol](#13.3) — Technical details on the MCP bridge, transports, and tool discovery.

---

