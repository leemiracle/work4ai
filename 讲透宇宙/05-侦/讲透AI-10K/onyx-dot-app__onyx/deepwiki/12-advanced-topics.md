<!-- source: DeepWiki mcp.deepwiki.com · repo onyx-dot-app/onyx · page 12 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/feature-map/PATHS.md](.agents/feature-map/PATHS.md)
- [.agents/feature-map/components/mcp-server.md](.agents/feature-map/components/mcp-server.md)
- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.github/workflows/release-agent-plugin.yml](.github/workflows/release-agent-plugin.yml)
- [backend/onyx/mcp_server/api.py](backend/onyx/mcp_server/api.py)
- [documentation/overview/onyx_anywhere/mcp_server.mdx](documentation/overview/onyx_anywhere/mcp_server.mdx)
- [extensions/agent-plugin/.claude-plugin/marketplace.json](extensions/agent-plugin/.claude-plugin/marketplace.json)
- [extensions/agent-plugin/.claude-plugin/plugin.json](extensions/agent-plugin/.claude-plugin/plugin.json)
- [extensions/agent-plugin/.codex-plugin/plugin.json](extensions/agent-plugin/.codex-plugin/plugin.json)
- [extensions/agent-plugin/.mcp.json](extensions/agent-plugin/.mcp.json)
- [extensions/agent-plugin/README.md](extensions/agent-plugin/README.md)
- [extensions/agent-plugin/hooks/codex.json](extensions/agent-plugin/hooks/codex.json)

</details>



## Purpose and Scope

This document provides a high-level overview of advanced features and implementation details designed for power users, contributors, and operators deploying Onyx in production or enterprise environments. Topics covered include Enterprise Edition capabilities, LiteLLM integration workarounds, observability infrastructure, the Craft build system, Model Context Protocol (MCP) servers, and LLM tracing and evaluation frameworks.

For basic deployment and configuration, see [Setup and Deployment](#2). For core authentication and multi-tenancy architecture, see [Authentication and Multi-Tenancy](#9). For LLM provider configuration, see [LLM Provider Management](#6).

---

## Enterprise Edition Features

Onyx supports an Enterprise Edition (EE) with additional features enabled by the `ENABLE_PAID_ENTERPRISE_EDITION_FEATURES` flag and implemented in the `ee/` directory. The EE extends the base platform with advanced capabilities such as multi-tenant cloud authentication, SCIM provisioning, license enforcement, billing, query history analytics, and enriched administration APIs.

These features integrate tightly with the existing backend via EE-specific database models and API routers, augmenting user and tenant management. License enforcement is applied with middleware that restricts access for unlicensed or over-seat-count tenants.

### Licensing and Billing Architecture

- License metadata is stored in dedicated PostgreSQL tables managing seat usage, seat counts, and expiration.
- Product gating restricts tenant access by updating a Redis key (`GATED_TENANTS_KEY`) that tracks gated tenants.
- A billing service layer communicates with the cloud control plane, handling seat synchronization and tier updates.
- Unified EE API endpoints provide managed access to license status and billing operations in self-hosted deployments.

### Diagram: Licensing and Gating Integration

Title: Licensing and Gating Integration

```mermaid
graph TB
    subgraph NaturalLanguage ["License and Billing in User Experience"]
        UA["User Access Denied"] --> GS["Gated Status (seat limits, expiration)"]
        AR["Admin Renewal"] --> SC["Stripe Checkout & License Claim"]
    end

    subgraph CodeEntitySpace ["Code Entities & Data Stores"]
        LicenseAPI["/license API Endpoints"] --> GetLicense["get_license_metadata()"]
        LicenseAPI --> ClaimLicense["claim_license()"]
        BillingService["/admin/billing API"] --> BillingOps["seat sync, plan updates"]
        ProductGating["Product Gating"] --> Redis["Redis: GATED_TENANTS_KEY"]
        Postgres["PostgreSQL: EE License & Seat Tables"]
    end

    UA --> LicenseAPI
    GS --> ProductGating
    AR --> BillingService

    LicenseAPI --> Postgres
    ProductGating --> Redis
```

Sources:
- [backend/ee/onyx/server/license/api.py:1-185]()
- [backend/ee/onyx/server/settings/api.py:31-92]()
- [backend/ee/onyx/db/community_downgrade.py:1-193]()
- [backend/ee/onyx/server/enterprise_settings/store.py:1-56]()

For comprehensive details, see the child page: [Enterprise Edition Features](#12.1).

---

## LiteLLM Integration and Monkey Patches

Onyx uses LiteLLM as a unified abstraction over multiple LLM providers. Due to various upstream bugs and behavioral limitations, Onyx applies runtime monkey patches with `apply_monkey_patches()` to address common issues including:

- Correct processing of Ollama LLM streaming content, especially fields used for reasoning "thinking" annotations.
- Insertion of newline separators in reasoning summary text to improve output readability.
- Forcing native streaming modes on Azure deployments to prevent artificial buffering delays.
- Fixing usage format mismatches that can cause serialization warnings and incorrect token usage reporting.

These patches ensure consistent streaming and token usage behavior across providers. The implementation and rationale are discussed in detail on the child page.

For details, see the child page: [LiteLLM Integration and Monkey Patches](#12.2).

---

## Observability and Monitoring

Onyx includes a comprehensive observability stack that integrates:

- **Sentry** for error monitoring and environment-aware instrumentation.
- **PostHog** for detailed user analytics and event reporting.
- **Prometheus** metrics exposing internal state from the API servers, Celery workers (e.g., task queue status, DB pool usage), and model servers.
- **Grafana** dashboards built on top of Prometheus data for operational insight, including API usage, latency, indexing pipeline health, and system resource utilization.

Additional features include structured audit logging, usage and cost accounting, fleet telemetry to central reporting, and outbound webhooks.

### Diagram: Telemetry Event Flow and Observability Components

Title: Telemetry Event Flow and Observability Components

```mermaid
graph LR
    subgraph NaturalLanguageUserFlow ["Usage and Monitoring in User Flow"]
        UserQuery["User Query"] --> SearchAnalytics["Search Analytics Capture"]
        AdminConfig["Admin Configuration"] --> AuditLog["Audit Logging"]
    end

    subgraph CodeEntitySpace ["Observability Code Components"]
        FE["Next.js Frontend"] --> Middleware["API Server Middleware"]
        Middleware --> Telemetry["event_telemetry()"]
        Telemetry --> PostHog["PostHog Client"]
        API_Metrics["API Server /metrics"] --> Prometheus["Prometheus Server"]
        Celery_Metrics["Celery Worker /metrics"] --> Prometheus
    end

    subgraph ExternalSystem ["External Observability Systems"]
        PostHogAPI["PostHog SaaS"]
        SentryAPI["Sentry SaaS"]
        GrafanaDash["Grafana Dashboards"]
    end

    PostHog --> PostHogAPI
    Sentry --> SentryAPI
    Prometheus --> GrafanaDash
```

Sources:
- [backend/ee/onyx/utils/telemetry.py:29-63]()
- [backend/ee/onyx/utils/posthog_client.py:22-35]()

For full detail, see the child page: [Observability and Monitoring](#12.3).

---

## Craft Feature

The Craft feature enables AI-assisted app building with isolated sandboxes, allowing code execution and debugging in scoped, secure environments.

- Craft is guarded behind the `ENABLE_CRAFT` feature flag.
- Sandboxes are managed via an abstract `SandboxManager` interface, implemented for Kubernetes and Docker platforms.
- The `KubernetesSandboxManager` provisions pod-based isolated containers, while `DockerSandboxManager` uses Docker Engine APIs, supporting both cloud and self-hosted deployments.
- Sandboxes are configured by parsing `opencode.json` policies for file access and resource permissions.
- Craft integrates with the chat UI, managing session lifecycles, streaming data, and live previews.

### Diagram: Craft Architecture and Sandbox Management

Title: Craft Architecture and Sandbox Management

```mermaid
graph TD
    subgraph NaturalLanguage ["User Interactions in Craft"]
        UserChat["User Chat Input"] --> AgentExecution["Agent Code Execution"]
        LivePreview["Live Preview Output"] --> NextjsDevServer["Next.js Dev Server"]
    end

    subgraph CodeEntitySpace ["Core Craft Server Components"]
        SessionMgr["SessionManager"] --> SandboxMgr["SandboxManager"]
        SandboxMgr -- "provision()" --> K8sPod["Kubernetes Pod Sandbox"]
        SandboxMgr -- "setup_workspace()" --> WorkspaceDir["Session Workspace Directory"]
        K8sPod --> OpencodeClient["Opencode Serve Client"]
    end

    subgraph Config ["Sandbox Permissions"]
        OpencodeJSON["opencode.json"] --> SandboxPolicy["Sandbox Policy Enforcement"]
    end
```

Key modules include `SessionManager` orchestrating user sessions and lifecycle, and sandbox managers handling container startup and environment configuration.

Sources:
- [backend/onyx/server/features/build/sandbox/base.py:87-123]()
- [backend/onyx/server/features/build/sandbox/kubernetes/kubernetes_sandbox_manager.py:3-37]()
- [backend/onyx/server/features/build/sandbox/util/opencode_config.py:26-82,126-152]()
- [backend/onyx/server/features/build/session/manager.py:1-157]()
- [backend/onyx/server/features/build/session/streaming.py:1-96]()

For a comprehensive explanation, see the child page: [Craft Feature](#12.4).

---

## MCP Server and External Integrations

Onyx implements a Model Context Protocol (MCP) server (`backend/onyx/mcp_server/api.py`) that allows external clients (such as Claude Code, Codex, and Claude Desktop) to query Onyx’s knowledge base and external resources securely using standard FastMCP ASGI wrappers.

- The MCP server has no independent database state; every request delegates through an shared `httpx.AsyncClient` (`mcp_server/utils.py`) to the main API server using the caller's bearer token (`OnyxTokenVerifier`).
- Supported tools include `search_indexed_documents`, `search_web`, and `open_urls`, accompanied by resource definitions for indexed sources, document sets, and personas.
- Client integrations are supported via the Onyx agent plugin (`extensions/agent-plugin/`) which provides steering hooks (`UserPromptSubmit`), strict retrieval guards, and optional result prefetching.

### Diagram: MCP Server Integration Flow

Title: MCP Server Integration Flow

```mermaid
graph LR
    subgraph NaturalLanguageSpace ["Client & User Interactions"]
        UserQuery["AI Client Prompt"] --> MCPClient["MCP Client /mcp"]
    end

    subgraph CodeEntitySpace ["Onyx MCP Server & API Bridge"]
        MCPClient -- "Bearer Token" --> FastMCPApp["mcp_app /mcp"]
        FastMCPApp --> TokenVerifier["OnyxTokenVerifier.verify_token"]
        TokenVerifier --> APIServer["API Server /me or /search"]
        APIServer --> SearchTool["SearchTool() Pipeline"]
    end

    subgraph ExternalSources ["Underlying Services"]
        SearchTool --> VespaIndex["Vespa Knowledge Index"]
    end
```

Sources:
- [backend/onyx/mcp_server/api.py:1-148]()
- [.agents/feature-map/components/mcp-server.md:1-133]()
- [documentation/overview/onyx_anywhere/mcp_server.mdx:1-166]()
- [extensions/agent-plugin/README.md:1-81]()

For detailed architecture and configuration, see the child page: [MCP Server and External Integrations](#12.5).

---

## LLM Tracing and Evaluation

Onyx provides an extensible tracing framework that instruments LLM calls and chat/retrieval operations to enable:

- Full event-level tracing with tag-based processors for systems like Braintrust and Langfuse.
- Detailed token usage, prompt/response capture, and error classification.
- An evaluation system that supports search-quality regression harnesses and developer CLI tooling (`eval_cli.py`).
- Rich admin UI components for tracing provider configuration and trace exploration.

For full details, see the child page: [LLM Tracing and Evaluation](#12.6).

---

