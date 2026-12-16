<!-- source: DeepWiki mcp.deepwiki.com · repo transitive-bullshit/agentic · page 3 Agentic Platform · fetched 2026-11-19 -->

# Agentic Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierignore](.prettierignore)
- [apps/api/package.json](apps/api/package.json)
- [apps/e2e/package.json](apps/e2e/package.json)
- [apps/gateway/package.json](apps/gateway/package.json)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/src/app/about/page.tsx](apps/web/src/app/about/page.tsx)
- [apps/web/src/app/page.tsx](apps/web/src/app/page.tsx)
- [apps/web/src/app/publishing/page.tsx](apps/web/src/app/publishing/page.tsx)
- [apps/web/src/components/demand-side-cta.tsx](apps/web/src/components/demand-side-cta.tsx)
- [apps/web/src/components/dots-section.tsx](apps/web/src/components/dots-section.tsx)
- [apps/web/src/components/mcp-gateway-features.tsx](apps/web/src/components/mcp-gateway-features.tsx)
- [apps/web/src/components/supply-side-cta.tsx](apps/web/src/components/supply-side-cta.tsx)
- [apps/web/src/lib/config.ts](apps/web/src/lib/config.ts)
- [eslint.config.js](eslint.config.js)
- [package.json](package.json)
- [packages/api-client/package.json](packages/api-client/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/lib/utils.ts](packages/cli/src/lib/utils.ts)
- [packages/emails/package.json](packages/emails/package.json)
- [packages/hono/package.json](packages/hono/package.json)
- [packages/json-schema/package.json](packages/json-schema/package.json)
- [packages/openapi-utils/package.json](packages/openapi-utils/package.json)
- [packages/platform/package.json](packages/platform/package.json)
- [packages/tool-client/package.json](packages/tool-client/package.json)
- [packages/types/package.json](packages/types/package.json)
- [packages/validators/package.json](packages/validators/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [stdlib/core/src/message.ts](stdlib/core/src/message.ts)
- [todo.md](todo.md)

</details>



The Agentic Platform is a marketplace and gateway system for publishing, monetizing, and consuming LLM tools. It enables tool publishers to deploy MCP servers or OpenAPI services as paid products that can be consumed by AI agents and LLM applications through both MCP clients and HTTP APIs.

This document covers the new marketplace platform architecture. For information about the legacy standard library of pre-built AI tools, see [Standard Library (Legacy)](#2).

## Architecture Overview

The Agentic Platform operates as a three-tier system with a Next.js frontend, Hono-based API backend, and Cloudflare Workers gateway for high-performance tool execution.

### Platform Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        WebApp["@agentic/web<br/>Next.js Application"]
        Landing["Landing Pages"]
        Marketplace["Marketplace Browser"]
        Dashboard["User Dashboard"]
        Publishing["Publishing Interface"]
    end
    
    subgraph "API Layer"
        APIApp["@agentic/api<br/>Hono Server"]
        Auth["Authentication Middleware"]
        ProjectsAPI["Projects API (v1/projects)"]
        DeploymentsAPI["Deployments API (v1/deployments)"]
        ConsumersAPI["Consumers API (v1/consumers)"]
        StripeAPI["Stripe Integration (v1/webhooks/stripe)"]
    end
    
    subgraph "Gateway Layer"
        GatewayApp["@agentic/gateway<br/>Cloudflare Worker"]
        MCPProxy["MCP Proxy (@/{username}/{project}/mcp)"]
        HTTPProxy["HTTP Proxy (@/{username}/{project}/{tool})"]
        RateLimit["DurableObject Rate Limiter"]
        UsageTracker["Analytics Engine"]
    end
    
    subgraph "Data Layer"
        PostgresDB[("PostgreSQL<br/>Projects, Users, Deployments")]
        StripeDB[("Stripe<br/>Subscriptions, Usage")]
        CFAnalytics[("Cloudflare Analytics<br/>Request Metrics")]
    end
    
    subgraph "External Services"
        Publishers["Tool Publishers<br/>MCP Servers & OpenAPI"]
        Consumers["AI Agents<br/>MCP Clients & HTTP"]
    end
    
    WebApp --> APIApp
    APIApp --> PostgresDB
    APIApp --> StripeDB
    
    GatewayApp --> APIApp
    GatewayApp --> Publishers
    GatewayApp --> CFAnalytics
    GatewayApp --> RateLimit
    
    Consumers --> GatewayApp
    
    Landing --> WebApp
    Marketplace --> WebApp
    Dashboard --> WebApp
    Publishing --> WebApp
```

Sources: [apps/web/package.json:1-90](), [apps/api/package.json:1-68](), [apps/gateway/package.json:1-52](), [todo.md:1-138]()

### Request Lifecycle

```mermaid
sequenceDiagram
    participant Consumer as "AI Agent/LLM App"
    participant Gateway as "gateway.agentic.so"
    participant API as "api.agentic.so"
    participant Publisher as "Origin Tool Server"
    participant Stripe as "Stripe API"
    participant DB as "PostgreSQL"
    
    Note over Consumer, DB: Tool Consumption Flow
    Consumer->>Gateway: "POST /@username/project/tool-name<br/>Authorization: Bearer api_key"
    Gateway->>API: "Validate consumer & get config"
    API->>DB: "Query consumer, project, deployment"
    DB-->>API: "Consumer config & rate limits"
    API-->>Gateway: "Validation response"
    
    Gateway->>Gateway: "Check rate limits (DurableObject)"
    Gateway->>Gateway: "Check cache (EdgeCache)"
    
    alt Cache Miss
        Gateway->>Publisher: "Forward tool call"
        Publisher-->>Gateway: "Tool response"
        Gateway->>Gateway: "Cache response"
    end
    
    Gateway->>Stripe: "Record usage event"
    Gateway->>Gateway: "Analytics Engine tracking"
    Gateway-->>Consumer: "Tool response + _meta"
```

Sources: [todo.md:3-4](), [apps/gateway/package.json:27-44]()

## Core Components

### Web Application (`apps/web`)

The Next.js frontend provides the user interface for the marketplace, including tool discovery, project management, and publishing workflows.

**Key Routes:**
- `/` - Landing page describing platform as "The App Store for LLM Tools"
- `/marketplace` - Public tool discovery interface  
- `/publishing` - Publisher onboarding and documentation
- `/dashboard` - User project management
- `/[username]/[projectSlug]` - Public project pages

**Technology Stack:**
- Next.js 15 with React 19
- TailwindCSS for styling
- Radix UI components
- TanStack Query for data fetching
- Stripe integration for billing UI

Sources: [apps/web/src/app/page.tsx:1-140](), [apps/web/src/app/publishing/page.tsx:1-118](), [apps/web/package.json:23-76]()

### API Server (`apps/api`)

The Hono-based backend provides REST APIs for project management, user authentication, and integration with external services.

**Core API Endpoints:**
- `POST /v1/auth/*` - Authentication endpoints
- `GET|POST /v1/projects` - Project CRUD operations
- `GET|POST /v1/deployments` - Deployment management
- `GET|POST /v1/consumers` - Consumer API key management
- `POST /v1/webhooks/stripe` - Stripe webhook handling

**Key Features:**
- GitHub OAuth integration
- PostgreSQL with Drizzle ORM
- Stripe billing automation
- File upload to S3
- Email notifications via Resend

Sources: [apps/api/package.json:31-61](), [todo.md:19-26]()

### Gateway Service (`apps/gateway`) 

The Cloudflare Workers-based gateway handles high-performance tool execution with built-in caching, rate limiting, and usage tracking.

**Gateway Endpoints:**
- `GET|POST /@{username}/{project}/mcp` - MCP server proxy
- `GET|POST /@{username}/{project}/{tool}` - HTTP tool proxy

**Core Capabilities:**
- Durable Objects for stateful rate limiting
- Edge caching with cache-control headers
- Usage tracking via Analytics Engine
- Request/response transformation for MCP compatibility
- Stripe usage reporting

Sources: [apps/gateway/package.json:27-44](), [todo.md:3-4](), [todo.md:58-73]()

### CLI Tool (`packages/cli`)

The `@agentic/cli` package provides commands for tool publishers to deploy and manage their products.

**Core Commands:**
- `agentic login` - Authenticate with platform
- `agentic deploy` - Deploy MCP server or OpenAPI service
- `agentic publish` - Make deployment publicly available
- `agentic rollback` - Revert to previous deployment

Sources: [packages/cli/package.json:1-55]()

## Data Architecture

### Database Schema

```mermaid
erDiagram
    User {
        string id PK
        string email
        string name
        string avatarUrl
        timestamp createdAt
        timestamp updatedAt
    }
    
    Project {
        string id PK
        string userId FK
        string slug
        string name
        string description
        boolean private
        timestamp createdAt
        timestamp updatedAt
    }
    
    Deployment {
        string id PK
        string projectId FK
        string version
        string status
        json config
        json tools
        timestamp createdAt
    }
    
    Consumer {
        string id PK
        string projectId FK
        string apiKey
        string stripeCustomerId
        json rateLimit
        timestamp createdAt
    }
    
    User ||--o{ Project : owns
    Project ||--o{ Deployment : has
    Project ||--o{ Consumer : serves
```

**Key Tables:**
- `users` - Platform user accounts with GitHub OAuth
- `projects` - Tool collections with versioning
- `deployments` - Immutable deployment artifacts 
- `consumers` - API key holders with billing profiles

Sources: [todo.md:92-96](), [packages/types/package.json:23-25]()

### Configuration Schema

Projects are configured via `agentic.config.ts` files that define tool specifications, pricing, and deployment settings.

**Core Configuration Types:**
- `ProjectConfig` - Root configuration object
- `ToolConfig` - Individual tool definitions
- `PricingConfig` - Stripe pricing integration
- `AuthConfig` - Authentication requirements
- `RateLimitConfig` - Rate limiting policies

Sources: [packages/platform/package.json:29-37](), [packages/types/package.json:32-38]()

## Integration Points

### MCP Protocol Support

The platform implements the Model Context Protocol (MCP) specification for tool discovery and execution.

**MCP Features:**
- Server discovery via `list_tools`
- Tool schema validation
- Resource and prompt support
- Transport over HTTP with SSE fallbacks

**Gateway MCP Endpoints:**
- `GET /@{username}/{project}/mcp` - MCP server discovery
- `POST /@{username}/{project}/mcp` - MCP RPC calls

Sources: [apps/gateway/package.json:35](), [todo.md:71-88]()

### Stripe Billing Integration

Usage-based billing is implemented through Stripe's metered billing APIs.

**Billing Features:**
- Automatic usage tracking per tool call
- Flexible pricing models (per-call, per-token, custom metrics)
- Subscription management
- Webhook-based event processing

**Stripe Integration Points:**
- `apps/api` - Webhook handling and customer management
- `apps/gateway` - Usage event reporting
- `apps/web` - Billing UI and subscription flows

Sources: [todo.md:33-50](), [apps/api/package.json:59](), [apps/web/package.json:72]()

### OpenAPI Service Support

The platform can proxy existing OpenAPI services as MCP tools through automatic schema conversion.

**OpenAPI Features:**
- Automatic tool generation from OpenAPI specs
- Request/response transformation
- Authentication passthrough
- Schema validation

Sources: [packages/openapi-utils/package.json:1-59](), [todo.md:69-70]()

This architecture enables the platform to serve as a production-ready marketplace for LLM tools while maintaining compatibility with both legacy HTTP APIs and modern MCP clients.

---

