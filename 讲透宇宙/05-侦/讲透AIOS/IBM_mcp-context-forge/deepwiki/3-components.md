<!-- source: DeepWiki mcp.deepwiki.com · repo IBM/mcp-context-forge · page 3 Components · fetched 2026-11-16 -->

# Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [mcpgateway/middleware/observability_middleware.py](mcpgateway/middleware/observability_middleware.py)
- [mcpgateway/services/observability_service.py](mcpgateway/services/observability_service.py)
- [tests/integration/test_observability_session_lifecycle.py](tests/integration/test_observability_session_lifecycle.py)
- [tests/live_gateway/e2e/test_observability_metrics_e2e.py](tests/live_gateway/e2e/test_observability_metrics_e2e.py)
- [tests/unit/mcpgateway/middleware/test_observability_middleware.py](tests/unit/mcpgateway/middleware/test_observability_middleware.py)
- [tests/unit/mcpgateway/services/test_observability_session_reuse.py](tests/unit/mcpgateway/services/test_observability_session_reuse.py)

</details>



## Purpose and Scope

This document provides a high-level overview of specialized subsystems and components that extend the core functionality of the ContextForge MCP Gateway. These components handle cross-cutting concerns such as protocol translation, authentication, observability, tool operations (ToolOps), export/import pipelines, identity propagation, the plugin framework, and the Agent-to-Agent (A2A) gateway.

For core application architecture including service layer and transport implementations, see [Architecture](#2). For deployment configuration and scaling, see [Deployment](#5).

---

## Component Architecture Overview

The ContextForge Gateway integrates several specialized subsystems to manage protocols, security, telemetry, and agent interactions. 

```mermaid
graph TB
    subgraph "TransportLayer"
        StreamableHTTP["streamable_http_transport"]
        SessionRegistry["SessionRegistry"]
        EventStore["InMemoryEventStore"]
    end
    
    subgraph "SecurityLayer"
        RBAC["rbac.py"]
        AuthService["auth.py"]
        OAuthManager["OAuthManager"]
    end
    
    subgraph "SpecializedServices"
        ToolOps["ToolService"]
        A2AGateway["A2AAgentService"]
        ExportImport["ExportService"]
    end
    
    subgraph "ObservabilityLayer"
        OTEL["ObservabilityService"]
        Metrics["ObservabilityMetric"]
        Logging["ObservabilityTrace"]
    end
    
    StreamableHTTP --> SessionRegistry
    StreamableHTTP --> EventStore
    StreamableHTTP --> RBAC
    A2AGateway --> AuthService
    ToolOps --> OTEL
```
Sources: [mcpgateway/services/observability_service.py:1-52](), [mcpgateway/middleware/observability_middleware.py:96-120]()

---

## Observability & Monitoring

ContextForge incorporates OpenTelemetry-style instrumentation for distributed tracing, enabling performance monitoring and request flow analysis across gateway instances. The subsystem manages spans, traces, events, and metrics via `ObservabilityService` and integrates seamlessly with FastAPI through `ObservabilityMiddleware` [mcpgateway/services/observability_service.py:1-52](), [mcpgateway/middleware/observability_middleware.py:96-120]().

**Key Capabilities:**
- **Distributed Tracing**: Captures tool executions, prompt rendering, and resource fetches using W3C Trace Context standards [mcpgateway/services/observability_service.py:75-160]().
- **Session Reuse Optimization**: Minimizes connection pool pressure by reusing database sessions across trace and span lifecycles [mcpgateway/services/observability_service.py:18-44]().
- **Prometheus Metrics & Structured Logging**: Tracks request latencies, error frequencies, and system throughput independently from main request transactions.

For details, see [Observability & Monitoring](#3.1).

Sources: [mcpgateway/services/observability_service.py:1-52](), [mcpgateway/middleware/observability_middleware.py:96-120]()

---

## Tool Operations (ToolOps)

The ToolOps subsystem manages the broader lifecycle of MCP tools beyond simple execution. This includes automated test case generation, tool enrichment, validation, and schema inspection [tests/unit/mcpgateway/services/test_server_service.py:25-30]().

**Key Components:**
- **ToolService**: Manages database persistence and state transitions for tool entities [tests/unit/mcpgateway/services/test_server_service.py:25-30]().
- **Tool Enrichment**: Automated metadata injection and schema refinement.
- **Testing Framework**: Diagnostic utilities to verify upstream tool connectivity and response conformance.

For details, see [Tool Operations (ToolOps)](#3.2).

Sources: [tests/unit/mcpgateway/services/test_server_service.py:25-30]()

---

## Export & Import

ContextForge provides robust functionality for migrating configurations between environments. This includes exporting and importing gateways, servers, tools, prompts, and associated metadata [docs/docs/architecture/index.md:78-82]().

**Key Features:**
- **Selective Export**: Ability to target specific entity types or complete system states.
- **Conflict Management**: Resolves naming or structural conflicts via configurable strategies (e.g., overwrite or skip).
- **Batch Processing**: Tracks asynchronous import tasks and validation pipelines under cross-tenant ownership rules.

For details, see [Export & Import](#3.3).

Sources: [docs/docs/architecture/index.md:78-82]()

---

## SSO & OAuth

The gateway supports modern identity standards for both user authentication and machine-to-machine (M2M) authorization [docs/docs/architecture/index.md:85-89]().

**Key Components:**
- **OAuth 2.0 Flows**: Managed via token exchange, PKCE, client credentials, and token revocation [mcpgateway/services/resource_service.py:75]().
- **Dynamic Client Registration (DCR)**: Automated onboarding of compliant MCP clients.
- **SSO Integration**: Configurable OIDC providers (Keycloak, Entra ID, generic OIDC), domain allowlists, and role mapping [docs/docs/architecture/index.md:85-89]().

For details, see [SSO & OAuth](#3.4).

Sources: [docs/docs/architecture/index.md:85-89](), [mcpgateway/services/resource_service.py:75]()

---

## Built-in Plugins Catalog

The plugin system allows extensible request and response processing through a comprehensive catalog of built-in filters, guards, and policy hooks [docs/docs/architecture/plugins.md:7-15](). Both native Python plugins and external MCP/gRPC service plugins are supported via the `cpex` framework [AGENTS.md:29]().

**Catalog Highlights:**
- **Security & Content**: PII filtering, secret detection, input sanitization, and output validation [docs/docs/using/plugins/index.md:13-20]().
- **Policy Enforcement**: Integration with Open Policy Agent (OPA), Cedar, and unified policy decision points (PDP) [docs/docs/using/plugins/index.md:13-20]().
- **Execution Lifecycle**: Interception via pre- and post-hooks for prompts, tools, and resources [docs/docs/using/plugins/index.md:79-95]().

For details, see [Built-in Plugins Catalog](#3.5).

Sources: [AGENTS.md:29](), [docs/docs/architecture/plugins.md:7-15](), [docs/docs/using/plugins/index.md:13-95]()

---

## A2A Agent Gateway

The Agent-to-Agent (A2A) component facilitates communication between autonomous agents using standardized protocols [docs/docs/architecture/index.md:105-111]().

**Key Components:**
- **A2AAgentService**: Manages registration, discovery, and lifecycle tasks for A2A agent entities [mcpgateway/services/a2a_service.py:7-12]().
- **Agent Cards & Task Routes**: Standardized protocol routing and v1 protocol migration support.
- **Invocation Routing**: Handles secure transport execution and metrics collection for agent interactions [docs/docs/architecture/index.md:105-111]().

For details, see [A2A Agent Gateway](#3.6).

Sources: [docs/docs/architecture/index.md:105-111](), [mcpgateway/services/a2a_service.py:7-12]()

---

## Identity Propagation & Token Exchange

ContextForge supports advanced identity propagation to securely forward user context and credentials across upstream service calls. 

**Key Components:**
- **RFC 8693 Token Exchange**: Standardized mechanism for exchanging incoming tokens for downstream-scoped tokens.
- **Token Exchange Cache & HMAC Claims**: Caching layer for performance and HMAC-signed claims ensuring tamper-evident credential isolation.
- **Propagation Modes**: Configurable propagation strategies ensuring strict tenant boundaries and credential isolation guarantees.

For details, see [Identity Propagation & Token Exchange](#3.7).

Sources: [AGENTS.md:109-138]()

---

## Component Interaction: Observability and Request Flow

This diagram bridges the Natural Language space to the Code Entity space by illustrating how incoming HTTP requests interact with `ObservabilityMiddleware`, `ObservabilityService`, and persistence models (`ObservabilityTrace`, `ObservabilitySpan`) during telemetry collection.

```mermaid
sequenceDiagram
    participant User as "ClientApp"
    participant Route as "FastAPIApp"
    participant ObsMiddleware as "ObservabilityMiddleware"
    participant ObsSvc as "ObservabilityService"
    participant DB as "SessionLocal"
    
    User->>Route: "SendHTTPRequest"
    Route->>ObsMiddleware: "dispatch(request, call_next)"
    ObsMiddleware->>ObsSvc: "start_trace(http_method, http_url)"
    ObsSvc->>DB: "session.add(ObservabilityTrace)"
    DB-->>ObsSvc: "TraceCommitted"
    ObsSvc-->>ObsMiddleware: "trace_id"
    ObsMiddleware->>ObsSvc: "start_span(trace_id, name)"
    ObsSvc->>DB: "session.add(ObservabilitySpan)"
    DB-->>ObsSvc: "SpanCommitted"
    ObsSvc-->>ObsMiddleware: "span_id"
    ObsMiddleware-->>Route: "HTTPResponse"
```
Sources: [mcpgateway/services/observability_service.py:46-52](), [mcpgateway/middleware/observability_middleware.py:96-120](), [tests/integration/test_observability_session_lifecycle.py:90-108]()

---

